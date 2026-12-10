"""Measure the untimed defining passage of track 10 ("Here lies Warren Buffett" x3, "Ev-ev-everybody needs a
puppet show").  Prints ASR word starts (faster-whisper small.en, CPU int8) and the harmonic-band onset curve.
Results are copied into genome.py (H, P) by hand and labelled 'measured, low confidence'.
usage: python3 -I src/measure_defining.py"""
import os, numpy as np, librosa
from faster_whisper import WhisperModel
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MASTER = os.path.join(ROOT, '.masters', '10.ogg')
m = WhisperModel('small.en', device='cpu', compute_type='int8', cpu_threads=2)
for off, d in [(206.0, 30), (216.0, 16), (222.0, 10)]:
    y, _ = librosa.load(MASTER, sr=16000, offset=off, duration=d)
    segs, _ = m.transcribe(y, word_timestamps=True, beam_size=5, condition_on_previous_text=False,
                           no_speech_threshold=0.9, log_prob_threshold=-3)
    for s in segs:
        for w in s.words:
            print(f'{off:6.1f} {w.start + off:8.2f} {w.end + off:8.2f} {w.probability:4.2f} {w.word}')
y, sr = librosa.load(MASTER, sr=22050, offset=212, duration=16)
Hm, _ = librosa.effects.hpss(y)
S = np.abs(librosa.stft(Hm, n_fft=2048, hop_length=512)); f = librosa.fft_frequencies(sr=sr)
band = S[(f > 300) & (f < 3500)].sum(0); band /= band.max()
t = librosa.frames_to_time(np.arange(len(band)), sr=sr, hop_length=512) + 212
for i in range(0, len(band), 2):
    print(f'{t[i]:7.2f} ' + '#' * int(band[i] * 60))
