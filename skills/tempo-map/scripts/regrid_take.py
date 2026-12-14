"""Put a recorded take (an FM-1 render, any drum loop recording) on an exact DAW grid.

A take recorded from hardware runs at the hardware's clock, not the DAW's: "PF Dub Neuro v2" played at 160.078 BPM
against the audio interface's 48 kHz (the grid drifted about 0.5 ms per second) and its first downbeat was 0.25 s in. This:
1. fits the 16th period and phase on the hats (onset strength above 2 kHz, the sharpest timing reference),
2. finds which 16th is the "1" from the snare (beats 2 and 4) and the kick,
3. trims to that downbeat and varispeeds (soxr, very high quality) to the exact target tempo,
4. checks the result: the 16th phase must stay within about 1 ms of the grid over the whole file.

  uv run --with numpy --with soundfile --with scipy --with librosa --with soxr python regrid_take.py IN.wav OUT.wav --bpm 160

Options: --snare 4,12 (16ths where the snare sits in the bar when the "1" is right; default 4,12),
--kick 0,10 (the kick's 16ths; default 0,10, the Pulp Fiction / Amen-style pattern), --span 60:130 (seconds of
the take with the plain break playing, for the downbeat vote), --dry (report only).
The varispeed changes pitch by 12*log2(target/actual) semitones (0.008 st for 160.078 -> 160): inaudible.
"""
import argparse, json, sys
import numpy as np, soundfile as sf, scipy.signal as ss, librosa, soxr

ap = argparse.ArgumentParser()
ap.add_argument("inp"); ap.add_argument("out")
ap.add_argument("--bpm", type=float, required=True)
ap.add_argument("--search", type=float, default=0.15, help="+/- BPM around --bpm to search")
ap.add_argument("--snare", default="4,12"); ap.add_argument("--kick", default="0,10")
ap.add_argument("--span", default="", help="start:end seconds for the downbeat vote (default: middle half)")
ap.add_argument("--dry", action="store_true")
a = ap.parse_args()

x, sr = sf.read(a.inp, dtype="float32", always_2d=True); m = x.mean(1).astype(float)
hop = 64
def env(lo, hi):
    y = ss.sosfilt(ss.butter(4, [lo, hi] if hi else lo, "bp" if hi else "hp", fs=sr, output="sos"), m)
    return librosa.onset.onset_strength(y=y, sr=sr, hop_length=hop)
hi = env(2000, None); t = np.arange(len(hi)) * hop / sr

# 1. period and phase on the hats
best = None
for bpm in np.arange(a.bpm - a.search, a.bpm + a.search, 0.001):
    p = 60 / bpm / 4; z = (hi * np.exp(2j * np.pi * t / p)).sum()
    if best is None or abs(z) > best[0]: best = (abs(z), bpm, (np.angle(z) / (2 * np.pi) * p) % p)
_, actual, ph = best; p = 60 / actual / 4

# 2. which 16th is the downbeat
dur = len(m) / sr
s0, s1 = (map(float, a.span.split(":")) if a.span else (dur * 0.25, dur * 0.75))
kick, snr = env(40, 110), env(150, 1200)
k = (t >= s0) & (t < s1); n = np.round((t[k] - ph) / p).astype(int) % 16
K = np.array([kick[k][n == i].mean() for i in range(16)]); S = np.array([snr[k][n == i].mean() for i in range(16)])
SN = [int(v) for v in a.snare.split(",")]; KI = [int(v) for v in a.kick.split(",")]
score = [sum(S[(r + s) % 16] for s in SN) / S.max() + 0.5 * sum(K[(r + q) % 16] for q in KI) / K.max() for r in range(16)]
r = int(np.argmax(score)); d0 = ph + r * p
runner = sorted(range(16), key=lambda i: -score[i])[1]
rep = dict(actual_bpm=round(actual, 4), first_downbeat_s=round(d0, 4), downbeat_16th=r,
           runner_up_16th=runner, margin=round(score[r] - score[runner], 3),
           pitch_change_st=round(12 * np.log2(a.bpm / actual), 4))
if a.dry:
    print(json.dumps(rep, indent=1)); sys.exit()

# 3. trim and varispeed (longer if the take ran fast)
y = soxr.resample(x[int(round(d0 * sr)):], sr * a.bpm / actual, sr, quality="VHQ")
f = int(0.003 * sr); y[:f] *= np.linspace(0, 1, f)[:, None]
sf.write(a.out, y, sr, subtype="PCM_24")

# 4. check the grid
ym = y.mean(1).astype(float)
o = librosa.onset.onset_strength(y=ss.sosfilt(ss.butter(4, 2000, "hp", fs=sr, output="sos"), ym), sr=sr, hop_length=hop)
tt = np.arange(len(o)) * hop / sr; q = 60 / a.bpm / 4; drift = []
for s in np.arange(0, len(ym) / sr - 30, 30):
    w = (tt >= s) & (tt < s + 30); z = (o[w] * np.exp(2j * np.pi * tt[w] / q)).sum()
    drift.append(round(float(np.angle(z) / (2 * np.pi) * q * 1000), 1))
rep.update(out=a.out, length_s=round(len(y) / sr, 2), bars=round(len(y) / sr / (16 * q), 2),
           phase_ms_per_30s=drift, on_grid=bool(max(abs(v) for v in drift) < 3))
print(json.dumps(rep, indent=1))
