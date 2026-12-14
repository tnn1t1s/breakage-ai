#!/usr/bin/env python3
"""Check a drum loop before placing it: where its downbeat is, and whether it has pitched hits.

Two mistakes this catches (both made on Sweet Avenue, 2026-12-10, and both found by the user's ear
hours later): a one-bar "Think" file that began on beat 2 of its bar, so every copy was a beat off;
and the same file carrying two pitched hits (926 Hz, 1168 Hz: horns/voices from the record) that had
to be tuned around and finally got the break replaced.

    uv run --python 3.11 --with numpy --with librosa --with soundfile --with scipy loop_check.py LOOP.wav [BARS]

Prints, per sixteenth: low (<150 Hz), mid (180 to 1200 Hz) and high (>6 kHz) level; the sixteenth with
the most low energy (the likely "1": if it is not sixteenth 0, the file is rotated); sustained pitched
runs (time, frequency, level); and the tempo if the file is BARS bars long (default 1).
"""
import sys

import librosa
import numpy as np
from scipy.signal import butter, sosfilt

path = sys.argv[1]
bars = int(sys.argv[2]) if len(sys.argv) > 2 else 1
y, sr = librosa.load(path, sr=44100, mono=True)
dur = len(y) / sr
print("%s  %.3f s  = %.2f BPM as %d bar(s)" % (path.split("/")[-1], dur, 240.0 * bars / dur, bars))

lo = sosfilt(butter(4, 150, "lp", fs=sr, output="sos"), y)
mid = sosfilt(butter(4, [180, 1200], "bp", fs=sr, output="sos"), y)
hi = sosfilt(butter(4, 6000, "hp", fs=sr, output="sos"), y)
n = 16 * bars
s = len(y) / n
low = []
for i in range(n):
    a, b = int(i * s), int((i + 1) * s)
    f = lambda x: 10 * np.log10((x[a:b] ** 2).mean() + 1e-12)
    low.append(f(lo))
    print("%d.%2d  low %6.1f  mid %6.1f  high %6.1f  %s %s" % (
        i // 16 + 1, i % 16, f(lo), f(mid), f(hi), "K" * max(0, int((f(lo) + 42) / 3)), "S" * max(0, int((f(mid) + 38) / 3))))
k = int(np.argmax(low[:16]))
print("heaviest low hit: sixteenth %d of bar 1%s" % (k, "" if k == 0 else "  <-- the file probably starts %g beats after its downbeat" % ((16 - k) / 4.0)))

S = np.abs(librosa.stft(y, n_fft=4096, hop_length=1024))
fr = librosa.fft_frequencies(sr=sr, n_fft=4096)
band = (fr > 350) & (fr < 2500)
B = S[band]
lvl = 20 * np.log10(B.max(0) + 1e-9)
pk = B.max(0) / (np.median(B, 0) + 1e-9)
pf = fr[band][B.argmax(0)]
m = (pk > 25) & (lvl > lvl.max() - 14)
t = np.arange(S.shape[1]) * 1024 / sr
runs, i = [], 0
while i < len(m):
    if m[i]:
        j = i
        while j < len(m) and m[j]:
            j += 1
        if (j - i) * 1024 / sr > 0.08:
            runs.append((t[i], t[j - 1], float(np.median(pf[i:j]))))
        i = j
    else:
        i += 1
print("pitched hits: %d" % len(runs))
for a, b, f in runs:
    print("   %.2f to %.2f s  %.0f Hz (%s)" % (a, b, f, librosa.hz_to_note(f)))
