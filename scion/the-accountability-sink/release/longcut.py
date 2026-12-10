#!/usr/bin/env python3
"""THE ACCOUNTABILITY SINK: the long continuous cut (album film).

    python3 longcut.py            # build out/accountability-sink-album.mp4 + out/chapters.txt
    python3 longcut.py --cards    # render the cards only (out/cards/*.png)
    python3 longcut.py --verify   # checks: duration vs formula, join frames, A/V sync
    python3 longcut.py --layout   # print the layout / chapter table only

Layout (deterministic, see LONGCUT.md):
    4.0 s album card, then the 13 films in PLAYLIST order; after each film a 2.0 s
    interstitial card (next track number + title, silent); after the last film a 6.0 s end card.
    Chapter start T_k = 4.0 + sum_{j<k} (D_j + 2.0), D = ffprobe format duration of final.mp4.

Frame/sample exactness:
    film k's first video frame is frame F_k = round(T_k * 24) and its audio starts at sample
    F_k * 2000 (48 kHz), so every film keeps its own A/V alignment bit-for-bit in time; the
    card after a film fills exactly the frames up to F_{k+1}. Total = round(T_total * 24) frames.
    Each film's audio is its own master decoded and placed unaltered (no gain, no resample,
    no fade); silence on the cards. One AAC 192k encode of the whole track.
Video: every segment is encoded with identical libx264 settings (same SPS/PPS, checked) to its
own MP4, then joined with the concat demuxer as a stream copy -> no re-encode at the joins.
"""
import json
import os
import shutil
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(HERE, "out")
TMP = os.path.join(OUT, "tmp")
CARDS = os.path.join(OUT, "cards")
FINAL = os.path.join(OUT, "accountability-sink-album.mp4")

W, H, FPS, SR = 1280, 720, 24, 48000
SPF = SR // FPS  # 2000 samples per frame
OPEN_S, GAP_S, END_S = 4.0, 2.0, 6.0
CRF, PRESET = 25, "slow"  # crf 23 measured ~1.2 GB; 25 lands in the 600-900 MB target
X264 = "keyint=96:min-keyint=24:scenecut=40:bframes=3:ref=4"

# (folder id, title shown on cards/chapters). Director-approved playlist order.
# Titles are the lyrics-of-record titles; the record's "(1)" version suffixes are dropped on
# screen (the number on the card disambiguates). Edit here to sync with release titles.
ORDER = [
    ("03-annual-report", "The Oracle's Annual Report"),
    ("01-oracle-of-omaha", "The Oracle of Omaha"),
    ("02-warren-buffett-1", "Warren Buffett"),
    ("08-camel-through-the-needle", "Camel Through the Needle"),
    ("07-charitable-trust", "The Charitable Trust"),
    ("04-oracles-moat", "The Oracle's Moat"),
    ("09-golden-calf", "The Gospel of the Golden Calf"),
    ("05-unaccountability-machine", "The Unaccountability Machine"),
    ("10-unaccountability-machine-1", "The Unaccountability Machine (Full Size)"),
    ("06-buck-stops-nowhere", "The Buck Stops Nowhere"),
    ("11-empty-plate", "The Oracle's Empty Plate"),
    ("12-warren-buffett", "Warren Buffett (Who's Responsible?)"),
    ("13-eulogy", "Eulogy for Warren Buffett"),
]

# Song titles of record, used for chapters.txt (must match RELEASE.md / chapters.py).
RECORD_TITLE = {
    "10-unaccountability-machine-1": "The Unaccountability Machine (1)",
    "02-warren-buffett-1": "Warren Buffett (1)",
    "12-warren-buffett": "Warren Buffett",
    "13-eulogy": "Eulogy For Warren Buffett",
}

FONT_SLAB = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
FONT_ENGR = "/usr/share/fonts/X11/Type1/c0632bt_.pfb"  # Bitstream Charter Bold
FONT_ITAL = "/usr/share/fonts/truetype/crosextra/Caladea-Italic.ttf"
FONT_ROM = "/usr/share/fonts/truetype/crosextra/Caladea-Regular.ttf"

GOLD = (201, 158, 82)
COPPER = (176, 104, 58)
CREAM = (232, 222, 200)
DIM = (128, 116, 98)
GROUND = (12, 10, 8)


def run(cmd, **kw):
    r = subprocess.run(cmd, **kw)
    if r.returncode:
        sys.exit("FAILED: " + " ".join(map(str, cmd)))
    return r


def probe(path):
    j = json.loads(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries",
         "format=duration:stream=codec_type,codec_name,nb_frames,duration,sample_rate,channels,r_frame_rate,width,height",
         "-of", "json", path]))
    v = next(s for s in j["streams"] if s["codec_type"] == "video")
    a = next(s for s in j["streams"] if s["codec_type"] == "audio")
    assert (int(v["width"]), int(v["height"]), v["r_frame_rate"]) == (W, H, "24/1"), (path, v)
    assert (int(a["sample_rate"]), int(a["channels"])) == (SR, 2), (path, a)
    return dict(D=float(j["format"]["duration"]), nb=int(v["nb_frames"]),
                vdur=float(v["duration"]), adur=float(a["duration"]), acodec=a["codec_name"])


def layout():
    films, t = [], OPEN_S
    for i, (folder, title) in enumerate(ORDER):
        src = os.path.join(ROOT, folder, "final", "out", "final.mp4")
        p = probe(src)
        films.append(dict(n=i + 1, folder=folder, title=title, src=src, T=t, F=round(t * FPS), **p))
        t += p["D"] + GAP_S
    total = films[-1]["T"] + films[-1]["D"] + END_S
    return films, total, round(total * FPS)


def fmt_tc(s, frac=True):
    h, m = int(s // 3600), int(s % 3600 // 60)
    sec = s - h * 3600 - m * 60
    if frac:
        return f"{h}:{m:02d}:{sec:06.3f}"
    sec = int(sec)
    return f"{h}:{m:02d}:{sec:02d}" if h else f"{m}:{sec:02d}"


# ----------------------------------------------------------------------------- cards
def ground(seed, warm=1.0):
    rng = np.random.default_rng(seed)
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((x - W / 2) / (W / 2)) ** 2 + ((y - H / 2) / (H / 2)) ** 2)
    vig = np.clip(1.15 - 0.55 * r ** 1.6, 0.25, 1.0)
    base = np.array(GROUND, np.float32) * warm
    img = base[None, None, :] * vig[..., None] + 9 * vig[..., None] * np.array([1.0, .8, .55])
    grain = rng.normal(0, 4.0, (H // 2, W // 2)).astype(np.float32)
    grain = np.kron(grain, np.ones((2, 2), np.float32))
    img = img + grain[..., None]
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))


def text_w(font, s, track=0):
    if not s:
        return 0
    return sum(font.getlength(c) for c in s) + track * (len(s) - 1)


def draw_tracked(d, xy, s, font, fill, track=0, anchor_center=True):
    x, y = xy
    if anchor_center:
        x -= text_w(font, s, track) / 2
    for c in s:
        d.text((x, y), c, font=font, fill=fill)
        x += font.getlength(c) + track


def engraved(img, cy, s, size, track, col=GOLD, hatch=3):
    """Heavy slab caps with engraving hatch + hairline shadow; centred at cy."""
    font = ImageFont.truetype(FONT_SLAB, size)
    while text_w(font, s, track) > W - 140:
        size -= 2
        font = ImageFont.truetype(FONT_SLAB, size)
    mask = Image.new("L", (W, H), 0)
    draw_tracked(ImageDraw.Draw(mask), (W / 2, cy - size * 0.62), s, font, 255, track)
    m = np.asarray(mask).astype(np.float32) / 255
    yy = np.arange(H)[:, None]
    hatch_rows = ((yy % hatch) == 0).astype(np.float32)
    # engraving: lines darker toward the bottom of each glyph band
    ys = np.where(m.max(1) > 0)[0]
    y0, y1 = (ys.min(), ys.max()) if len(ys) else (0, H)
    grad = np.clip((yy - y0) / max(1, y1 - y0), 0, 1)
    shade = 1.0 - hatch_rows * (0.25 + 0.45 * grad)
    arr = np.asarray(img).astype(np.float32)
    sh = np.roll(np.roll(m, 3, 0), 3, 1) * (1 - m)
    arr = arr * (1 - 0.85 * sh[..., None])
    c = np.array(col, np.float32)
    top = np.array(CREAM, np.float32)
    colmap = (top[None, None] * (1 - grad[..., None]) * 0.35 + c[None, None] * (0.65 + 0.35 * grad[..., None]))
    fill = colmap * shade[..., None]
    arr = arr * (1 - m[..., None]) + fill * m[..., None]
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))


def drain(d, cx, cy, r, col):
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=col, width=2)
    d.ellipse((cx - r * 0.72, cy - r * 0.72, cx + r * 0.72, cy + r * 0.72), outline=col, width=1)
    for k in range(-2, 3):
        y = cy + k * r * 0.22
        half = np.sqrt(max(0.0, (r * 0.62) ** 2 - (k * r * 0.22) ** 2))
        d.line((cx - half * 0.8, y, cx + half * 0.8, y), fill=col, width=3)


def rule(d, cy, half, col, gap=0, cx=W / 2):
    if gap:
        d.line((cx - half, cy, cx - gap, cy), fill=col, width=1)
        d.line((cx + gap, cy, cx + half, cy), fill=col, width=1)
    else:
        d.line((cx - half, cy, cx + half, cy), fill=col, width=1)


def card_album():
    img = ground(1)
    d = ImageDraw.Draw(img)
    draw_tracked(d, (W / 2, 118), "COOL RADIO", ImageFont.truetype(FONT_ENGR, 26), GOLD, track=14)
    rule(d, 168, 230, DIM)
    draw_tracked(d, (W / 2, 205), "THE", ImageFont.truetype(FONT_ENGR, 34), CREAM, track=18)
    img = engraved(img, 318, "ACCOUNTABILITY", 112, 6)
    img = engraved(img, 438, "SINK", 132, 26, col=COPPER)
    d = ImageDraw.Draw(img)
    rule(d, 528, 230, DIM, gap=34)
    drain(d, W / 2, 528, 22, GOLD)
    draw_tracked(d, (W / 2, 572), "a film in 13 songs", ImageFont.truetype(FONT_ITAL, 30), CREAM, track=1)
    return img


def card_gap(n, title):
    img = ground(100 + n, warm=0.35)
    d = ImageDraw.Draw(img)
    num = ImageFont.truetype(FONT_ENGR, 30)
    draw_tracked(d, (W / 2, 296), f"{n:02d}", num, GOLD, track=6)
    rule(d, 314, 120, DIM, gap=44)
    f = ImageFont.truetype(FONT_SLAB, 30)
    s = title.upper()
    tr = 5
    while text_w(f, s, tr) > W - 200:
        tr -= 1
    draw_tracked(d, (W / 2, 350), s, f, CREAM, track=tr)
    return img


def card_end():
    img = ground(999)
    d = ImageDraw.Draw(img)
    img = engraved(img, 218, "THE ACCOUNTABILITY SINK", 64, 4)
    d = ImageDraw.Draw(img)
    drain(d, W / 2, 292, 16, GOLD)
    rule(d, 292, 200, DIM, gap=26)
    draw_tracked(d, (W / 2, 330), "songs by Cool Radio", ImageFont.truetype(FONT_ITAL, 34), CREAM, track=1)
    sm = ImageFont.truetype(FONT_ROM, 22)
    lines = [
        "archival footage: Internet Archive / Moving Image Archive collections",
        "the Oracle is a drawn caricature · this is a satire",
        "no real footage of Warren Buffett appears, and no words are put in his mouth",
    ]
    for i, s in enumerate(lines):
        draw_tracked(d, (W / 2, 432 + i * 36), s, sm, DIM, track=0.5)
    return img


def render_cards(films):
    os.makedirs(CARDS, exist_ok=True)
    paths = {"album": os.path.join(CARDS, "00-album.png"), "end": os.path.join(CARDS, "99-end.png")}
    card_album().save(paths["album"])
    card_end().save(paths["end"])
    for f in films[1:]:
        p = os.path.join(CARDS, f"gap-{f['n']:02d}.png")
        card_gap(f["n"], f["title"]).save(p)
        paths[f["n"]] = p
    return paths


# ----------------------------------------------------------------------------- build
def x264_args():
    return ["-c:v", "libx264", "-preset", PRESET, "-crf", str(CRF), "-pix_fmt", "yuv420p",
            "-profile:v", "high", "-level", "4.0", "-x264-params", X264, "-an",
            "-video_track_timescale", "12288", "-f", "mp4"]


def extradata_md5(seg):
    return subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_data_hash", "MD5",
                                    "-show_entries", "stream=extradata_hash", "-of", "csv=p=0", seg]).decode().strip()


def count_frames(seg):
    out = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_packets",
                                   "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", seg])
    return int(out.strip())


def enc_card(png, nframes, out, fade_in=0, fade_out=0):
    vf = ["format=yuv420p", "setsar=1"]  # same SAR/VUI as the films -> identical SPS
    if fade_in:
        vf.append(f"fade=t=in:s=0:n={fade_in}")
    if fade_out:
        vf.append(f"fade=t=out:s={nframes - fade_out}:n={fade_out}")
    run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-framerate", str(FPS), "-i", png,
         "-vf", ",".join(vf), "-frames:v", str(nframes)] + x264_args() + [out])


def enc_film(src, nframes, out):
    run(["ffmpeg", "-v", "error", "-y", "-i", src, "-map", "0:v:0", "-vf", f"fps={FPS},format=yuv420p,setsar=1",
         "-frames:v", str(nframes)] + x264_args() + [out])


def segments(films, total_frames):
    """[(kind, key, nframes)] in timeline order."""
    seg = [("card", "album", films[0]["F"])]
    for i, f in enumerate(films):
        seg.append(("film", f["n"], f["nb"]))
        nxt = films[i + 1]["F"] if i + 1 < len(films) else total_frames
        gap = nxt - f["F"] - f["nb"]
        assert gap > 0
        seg.append(("card", films[i + 1]["n"] if i + 1 < len(films) else "end", gap))
    assert sum(s[2] for s in seg) == total_frames
    return seg


def build():
    films, total, total_frames = layout()
    os.makedirs(TMP, exist_ok=True)
    cards = render_cards(films)
    seg = segments(films, total_frames)
    byn = {f["n"]: f for f in films}
    parts = []
    for i, (kind, key, n) in enumerate(seg):
        out = os.path.join(TMP, f"seg{i:02d}-{kind}-{key}.mp4")
        parts.append(out)
        if os.path.exists(out) and os.path.exists(out + ".ok"):
            continue
        print(f"[{i + 1}/{len(seg)}] {kind} {key} {n} frames", flush=True)
        if kind == "film":
            enc_film(byn[key]["src"], n, out)
        elif key == "album":
            enc_card(cards["album"], n, out, fade_in=12)
        elif key == "end":
            enc_card(cards["end"], n, out, fade_out=24)
        else:
            enc_card(cards[key], n, out)
        got = count_frames(out)
        assert got == n, (out, got, n)
        open(out + ".ok", "w").write(str(n))
    # stream-copy concat is only glitch-free if every segment carries the same SPS/PPS
    hashes = {p: extradata_md5(p) for p in parts}
    with open(os.path.join(OUT, "sps-hashes.txt"), "w") as w:
        for p, h in hashes.items():
            w.write(f"{os.path.basename(p)} {h}\n")
    assert len(set(hashes.values())) == 1, "segments differ in SPS/PPS: " + str(set(hashes.values()))
    video = os.path.join(TMP, "concat.txt")
    with open(video, "w") as w:
        for p in parts:
            w.write(f"file '{p}'\n")

    # audio: float32 stereo, each master decoded and placed at its film's first frame
    audio = os.path.join(TMP, "audio.f32")
    nsamp = total_frames * SPF
    with open(audio, "wb") as w:
        w.truncate(nsamp * 8)
    with open(audio, "r+b") as w:
        for i, f in enumerate(films):
            pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", f["src"], "-map", "0:a:0", "-f", "f32le",
                                  "-acodec", "pcm_f32le", "-"], capture_output=True, check=True).stdout
            start = f["F"] * SPF
            limit = (films[i + 1]["F"] if i + 1 < len(films) else total_frames) * SPF - start
            n = len(pcm) // 8
            f["pcm_samples"] = n
            assert n <= limit, (f["folder"], n, limit)
            w.seek(start * 8)
            w.write(pcm)
            print(f"audio {f['folder']}: {n} samples ({n / SR:.3f} s) at {start}", flush=True)

    run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", video,
         "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", audio,
         "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
         "-metadata", "title=The Accountability Sink", "-metadata", "artist=Cool Radio",
         "-movflags", "+faststart", FINAL])
    write_meta(films, total, total_frames)
    shutil.rmtree(TMP)
    print("wrote", FINAL, os.path.getsize(FINAL) / 1e6, "MB")


def write_meta(films, total, total_frames):
    # YouTube: first chapter must be 00:00 and >= 10 s, so the 4 s album card heads chapter 1;
    # others are floored to the second, i.e. they land inside the card that names the track.
    lines = []
    for f in films:
        t = 0 if f["n"] == 1 else int(f["T"])
        title = RECORD_TITLE.get(f["folder"], f["title"])
        label = f"Album card + 1. {title}" if f["n"] == 1 else f"{f['n']}. {title}"
        lines.append(f"{t // 60:02d}:{t % 60:02d} {label}")
    open(os.path.join(OUT, "chapters.txt"), "w").write("\n".join(lines) + "\n")
    json.dump(dict(total_formula_s=total, total_frames=total_frames, total_s=total_frames / FPS,
                   films=[{k: v for k, v in f.items()} for f in films]),
              open(os.path.join(OUT, "layout.json"), "w"), indent=1)


# ----------------------------------------------------------------------------- verify
def grab(path, t, size="320x180"):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.4f}", "-i", path, "-frames:v", "1",
                          "-s", size, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         capture_output=True, check=True).stdout
    w, h = map(int, size.split("x"))
    return np.frombuffer(raw, np.uint8).reshape(h, w, 3)


def pcm(path, t, dur):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.4f}", "-i", path, "-t", f"{dur:.4f}",
                          "-map", "0:a:0", "-ac", "1", "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32)


def frames_exact(path, t0, n):
    """decode n frames starting at frame-accurate time t0 (accurate seek, small)."""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t0:.5f}", "-i", path, "-frames:v", str(n),
                          "-s", "160x90", "-f", "rawvideo", "-pix_fmt", "gray", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, 90, 160).astype(np.float32)


def verify():
    films, total, total_frames = layout()
    rep = {}
    p = json.loads(subprocess.check_output(
        ["ffprobe", "-v", "error", "-count_packets", "-show_entries",
         "format=duration,size:stream=codec_name,width,height,r_frame_rate,nb_read_packets,duration,sample_rate,bit_rate",
         "-of", "json", FINAL]))
    rep["probe"] = p
    rep["formula_total_s"] = total
    rep["frames_expected"] = total_frames
    v = next(s for s in p["streams"] if s["codec_name"] == "h264")
    a = next(s for s in p["streams"] if s["codec_name"] == "aac")
    rep["video_frames"] = int(v["nb_read_packets"])
    rep["video_dur"] = float(v["duration"])
    rep["audio_dur"] = float(a["duration"])
    rep["dur_err_vs_formula_s"] = float(p["format"]["duration"]) - total

    # join sheet: frames 0.5 s either side of every join (film start / film end)
    joins = []
    for i, f in enumerate(films):
        s0 = f["F"] / FPS
        e0 = (f["F"] + f["nb"]) / FPS
        joins.append((f"card->{f['n']:02d} {f['folder']}", s0))
        joins.append((f"{f['n']:02d} end->card", e0))
    jd = os.path.join(OUT, "joincheck")
    os.makedirs(jd, exist_ok=True)
    tiles = []
    font = ImageFont.truetype(FONT_ROM, 14)
    for label, t in joins:
        a_ = grab(FINAL, max(0, t - 0.5))
        b_ = grab(FINAL, min(total_frames / FPS - 0.05, t + 0.5))
        tile = Image.new("RGB", (650, 200), (30, 30, 30))
        tile.paste(Image.fromarray(a_), (0, 18))
        tile.paste(Image.fromarray(b_), (330, 18))
        ImageDraw.Draw(tile).text((4, 1), f"{label} @ {t:.3f}s  (-0.5 | +0.5)", font=font, fill=(255, 220, 120))
        tiles.append(tile)
    for sheet in range(0, len(tiles), 13):
        chunk = tiles[sheet:sheet + 13]
        S = Image.new("RGB", (1300, 200 * ((len(chunk) + 1) // 2)), (0, 0, 0))
        for k, tl in enumerate(chunk):
            S.paste(tl, ((k % 2) * 650, (k // 2) * 200))
        S.save(os.path.join(jd, f"joins-{sheet // 13 + 1}.jpg"), quality=82)

    # A/V sync: for films at start / middle / end, find best video-frame lag and audio-sample lag
    # of the album against the film's own final.mp4 at two points inside the film.
    sync = []
    for f in (films[0], films[1], films[6], films[11], films[12]):
        base = f["F"] / FPS
        for frac in (0.25, 0.75):
            t = round(f["D"] * frac * FPS) / FPS
            src_fr = frames_exact(f["src"], t, 1)[0]
            cand = frames_exact(FINAL, base + t - 2 / FPS, 5)
            diffs = [float(np.abs(c - src_fr).mean()) for c in cand]
            vlag = int(np.argmin(diffs)) - 2
            sa = pcm(f["src"], t, 2.0)
            oa = pcm(FINAL, base + t - 0.05, 2.1)
            # FFT cross-correlation; lag 0 == album audio exactly where the formula puts it
            n = len(sa)
            X = np.fft.rfft(oa, 2 * len(oa))
            Y = np.fft.rfft(sa, 2 * len(oa))
            xc = np.fft.irfft(X * np.conj(Y))[:len(oa) - n + 1]
            blag = int(np.argmax(xc)) - int(0.05 * SR)
            corr = float(np.corrcoef(oa[blag + int(0.05 * SR): blag + int(0.05 * SR) + n], sa)[0, 1])
            sync.append(dict(film=f["folder"], t_in_film=t, album_t=base + t, video_lag_frames=vlag,
                             video_mad=[round(x, 2) for x in diffs], audio_lag_samples=blag,
                             audio_lag_ms=blag / SR * 1000, audio_corr=round(corr, 5)))
            print(sync[-1], flush=True)
    rep["sync"] = sync
    json.dump(rep, open(os.path.join(OUT, "verify.json"), "w"), indent=1)
    print(json.dumps({k: rep[k] for k in rep if k not in ("probe", "sync")}, indent=1))


def show_layout():
    films, total, total_frames = layout()
    for f in films:
        print(f"{f['n']:2d} {f['folder']:32s} D={f['D']:9.4f} T={f['T']:9.4f} {fmt_tc(f['T'])} F={f['F']} nb={f['nb']}")
    print("total", total, fmt_tc(total), "frames", total_frames)


if __name__ == "__main__":
    if "--meta" in sys.argv:
        write_meta(*layout())
    elif "--layout" in sys.argv:
        show_layout()
    elif "--cards" in sys.argv:
        films, _, _ = layout()
        print(render_cards(films))
    elif "--verify" in sys.argv:
        verify()
    else:
        build()
