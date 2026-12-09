"""Word-timed ASR of the masters (faster-whisper small.en, int8, CPU), used only to TIME the
transcribed lyrics in lyrics.md; the text of record is lyrics.md, not the ASR.
usage: python3 -I src/transcribe.py AUDIO_DIR OUT.json"""
import json, sys, librosa
from faster_whisper import WhisperModel
d, out = sys.argv[1], sys.argv[2]
m = WhisperModel("small.en", device="cpu", compute_type="int8", cpu_threads=4)
res = {}
for n in range(1, 14):
    y, _ = librosa.load(f"{d}/{n:02d}.ogg", sr=16000)
    segs, _ = m.transcribe(y, word_timestamps=True, beam_size=5, condition_on_previous_text=False)
    res[f"{n:02d}"] = [{"t0": round(s.start, 2), "t1": round(s.end, 2), "text": s.text.strip(),
                        "words": [[w.word.strip(), round(w.start, 2), round(w.end, 2)] for w in s.words]} for s in segs]
    print(n, len(res[f"{n:02d}"]), flush=True)
    json.dump(res, open(out, "w"), indent=0)
