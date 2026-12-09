"""Render the film. usage: python3 -I src/render.py MASTER.ogg OUT_BASENAME [--procs N]
Frames are piped raw to ffmpeg; the master is muxed unaltered in content (encoded once to AAC 256k),
starting at frame 0 and ending at the master's last sample (-shortest is not used: NFR = floor(dur*fps))."""
import sys, os, subprocess
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import film

def render(i):
    return film.frame(i).tobytes()

if __name__ == '__main__':
    master, out = sys.argv[1], sys.argv[2]
    procs = int(sys.argv[sys.argv.index('--procs') + 1]) if '--procs' in sys.argv else 2
    cmd = ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{film.W}x{film.H}',
           '-r', str(film.FPS), '-i', '-', '-i', master, '-map', '0:v', '-map', '1:a',
           '-c:v', 'libx264', '-preset', 'slow', '-crf', '27', '-maxrate', '3M', '-bufsize', '6M', '-pix_fmt', 'yuv420p', '-movflags', '+faststart',
           '-c:a', 'aac', '-b:a', '256k', f'{out}.mp4']
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    with Pool(procs) as pool:
        for k, b in enumerate(pool.imap(render, range(film.NFR), chunksize=8)):
            p.stdin.write(b)
            if k % 120 == 0:
                print(k, '/', film.NFR, flush=True)
    p.stdin.close(); p.wait()
    film.frame(int((film.SLAMS[-1] - 1.5) * film.FPS)).save(f'{os.path.dirname(out) or "."}/poster.jpg', quality=88)
