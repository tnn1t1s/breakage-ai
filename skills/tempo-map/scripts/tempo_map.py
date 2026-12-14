#!/usr/bin/env python3
"""Tempo-map a piece of audio: the BPM, the bar grid, and how well each stem sits on it.

    uv run --python 3.11 --with demucs --with torchaudio --with librosa --with soundfile --with matplotlib \
        python tempo_map.py IN.wav OUT_DIR [--downbeat SEC] [--bpm-range 70:180] [--no-stems]

1. Separates IN into stems with Demucs (htdemucs: vocals, drums, bass, other) unless --no-stems.
2. Estimates the tempo on every stem by autocorrelating its onset envelope over the range, refined to 0.01 BPM by a
   comb search, and reports which stems agree (a free-time vocal won't; a riff or the drums will).
3. Fits the phase: the grid that puts the most rhythmic stem's onsets nearest its 16ths; --downbeat (a time the
   listener knows is a bar line, like "the kick comes in at 0:57") picks which 16th is beat 1.
4. Writes OUT_DIR/tempo_map.json (bpm, bar_s, bar1_s, bar_starts_s, per-stem off-grid ms) and tempo_map.png
   (spectrogram, onsets, the bar lines) to check by eye.
"""
import argparse, json, os, subprocess, sys
import numpy as np, librosa, soundfile as sf

def onset_env(y, sr, hop=128):
    return librosa.onset.onset_strength(y=y, sr=sr, hop_length=hop), hop

def tempo_of(env, sr, hop, lo, hi):
    """the best BPM in lo..hi by a comb over the onset envelope (beats and their halves), to 0.01"""
    t = np.arange(len(env)) * hop / sr
    def score(bpm):
        p = 60.0 / bpm
        ph = np.exp(2j * np.pi * t / p)
        return np.abs((env * ph).sum()) + 0.5 * np.abs((env * ph ** 2).sum())
    coarse = np.arange(lo, hi, 0.25)
    s = np.array([score(b) for b in coarse])
    b0 = coarse[int(s.argmax())]
    fine = np.arange(b0 - 0.5, b0 + 0.5, 0.01)
    sf_ = np.array([score(b) for b in fine])
    b1 = float(fine[int(sf_.argmax())])
    return b1, float(sf_.max() / (np.median(s) + 1e-9))      # the tempo, and how clearly it stands out

def onsets(y, sr):
    env, hop = onset_env(y, sr)
    on = librosa.onset.onset_detect(onset_envelope=env, sr=sr, hop_length=hop, units="time")
    st = env[librosa.time_to_frames(on, sr=sr, hop_length=hop)] if len(on) else np.array([])
    return np.array([t for t, s in zip(on, st) if s > 0.25 * st.max()]) if len(on) else np.array([])

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("inp"); ap.add_argument("out")
    ap.add_argument("--downbeat", type=float); ap.add_argument("--bpm-range", default="70:180")
    ap.add_argument("--no-stems", action="store_true")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    lo, hi = (float(x) for x in a.bpm_range.split(":"))
    stems = {"mix": a.inp}
    if not a.no_stems:
        sd = os.path.join(a.out, "stems")
        name = os.path.splitext(os.path.basename(a.inp))[0]
        if not os.path.isdir(os.path.join(sd, "htdemucs", name)):
            subprocess.run([sys.executable, "-m", "demucs", "-n", "htdemucs", "-o", sd, a.inp], check=True)
        for s in ("drums", "bass", "other", "vocals"):
            stems[s] = os.path.join(sd, "htdemucs", name, s + ".wav")
    sr = 22050
    res = {}
    for s, p in stems.items():
        y, _ = librosa.load(p, sr=sr, mono=True)
        if np.sqrt((y ** 2).mean()) < 1e-3:
            continue
        env, hop = onset_env(y, sr)
        bpm, clarity = tempo_of(env, sr, hop, lo, hi)
        res[s] = {"bpm": round(bpm, 2), "clarity": round(clarity, 2), "onsets": onsets(y, sr)}
    best = max((s for s in res if s != "vocals"), key=lambda s: res[s]["clarity"], default="mix")
    bpm = res[best]["bpm"]
    agree = [s for s in res if abs(res[s]["bpm"] - bpm) < 0.6 or abs(res[s]["bpm"] * 2 - bpm) < 1 or abs(res[s]["bpm"] - 2 * bpm) < 1]
    if abs(bpm - round(bpm)) < 0.35 and len(agree) > 1:
        bpm = float(round(bpm))                          # productions sit on whole tempos; keep the fit if not close
    beat = 60.0 / bpm; s16 = beat / 4; bar = 4 * beat
    on = res[best]["onsets"]
    # the phase: the offset (in a 16th) that puts the onsets nearest the grid
    phs = np.linspace(0, s16, 200, endpoint=False)
    cost = [np.abs(((on - p) / s16 + 0.5) % 1 - 0.5).mean() for p in phs]
    p16 = float(phs[int(np.argmin(cost))])
    if a.downbeat is not None:                           # the bar line the listener gave, moved onto the 16th grid
        db = p16 + round((a.downbeat - p16) / s16) * s16
    else:                                                # no bar line given: the strongest onset's 16th
        db = p16 + round((on[0] - p16) / s16) * s16 if len(on) else p16
    bar1 = db - np.floor(db / bar) * bar
    dur = librosa.get_duration(path=a.inp)
    bars = [round(bar1 + i * bar, 4) for i in range(int((dur - bar1) / bar) + 2)]
    off = {s: round(float(np.mean(np.abs(((r["onsets"] - bar1) / s16 + 0.5) % 1 - 0.5)) * s16 * 1000), 1)
           for s, r in res.items() if len(r["onsets"])}
    out = {"bpm": bpm, "beat_s": round(beat, 5), "bar_s": round(bar, 5), "bar1_s": round(float(bar1), 4),
           "downbeat_given_s": a.downbeat, "phase_from": best,
           "per_stem": {s: {"bpm": r["bpm"], "clarity": r["clarity"], "mean_off_grid_ms": off.get(s)} for s, r in res.items()},
           "bar_starts_s": bars}
    json.dump(out, open(os.path.join(a.out, "tempo_map.json"), "w"), indent=1)
    try:
        import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt; from librosa import display as ldisp
        y, _ = librosa.load(a.inp, sr=sr, mono=True)
        fig, ax = plt.subplots(2, 1, figsize=(22, 8), sharex=True)
        S = librosa.amplitude_to_db(np.abs(librosa.stft(y, n_fft=2048, hop_length=256)), ref=np.max)
        ldisp.specshow(S, sr=sr, hop_length=256, x_axis="time", y_axis="log", ax=ax[0])
        e, h = onset_env(y, sr); ax[1].plot(librosa.times_like(e, sr=sr, hop_length=h), e, lw=.6)
        for i, b in enumerate(bars):
            for x in ax: x.axvline(b, color="w" if x is ax[0] else "r", alpha=.5, lw=.8)
            ax[1].text(b, ax[1].get_ylim()[1] * .9, str(i + 1), fontsize=8)
        plt.tight_layout(); plt.savefig(os.path.join(a.out, "tempo_map.png"), dpi=60)
    except Exception as ex:
        print("no plot:", ex)
    print(f"{bpm} BPM (from {best}); bar 1 at {bar1:.3f} s; {len(bars) - 1} bars")
    for s, r in out["per_stem"].items():
        print(f"  {s:7s} {r['bpm']:7.2f} BPM  clarity {r['clarity']:5.2f}  off the grid {r['mean_off_grid_ms']} ms")

if __name__ == "__main__":
    main()
