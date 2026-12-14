---
name: tempo-map
description: Tempo-map a piece of audio (find its BPM and bar grid, check every stem against it), separate it into stems, and cut its elements (vocal phrases, riffs, one-shots, loops) on the grid, optionally as rcy kits. Use when asked to tempo map, beat grid, find the BPM, lock a sample to bars, chop an acapella or a riff, or prepare remix parts from a track.
---

# Tempo map and cut a sample

The work the user would otherwise do in Logic (Smart Tempo, Flex, Strip Silence), done from the command line.

## Steps

1. **Get only what is needed.** For a YouTube source, take just the section with `yt-dlp --download-sections
   "*0:00-0:57"` (run the current version: `uvx --from yt-dlp yt-dlp`; the Homebrew one can be too old and get 403s).
   Convert to WAV: `ffmpeg -i src.webm -ar 44100 -ac 2 src.wav`.
2. **Map it:** `scripts/tempo_map.py IN.wav OUT_DIR --downbeat SEC` (the uv line is in its docstring). Give
   `--downbeat` whenever the user knows a bar line ("the kick comes in at :57"). It separates stems with Demucs,
   finds the tempo on every stem, fits the phase, and writes `tempo_map.json` and `tempo_map.png`. Look at the PNG.
3. **Check it, don't trust it:**
   - All rhythmic stems should agree on the BPM within about 0.5. A free-time vocal may not.
   - A whole number is likely (127, not 126.7) when the fits straddle it.
   - Confirm with a repeat: a chant or riff that repeats every 2 bars gives the tempo by autocorrelation.
   - Look at `mean_off_grid_ms` per stem. If a clean tonal riff sits 20 to 30 ms off while the drums are flammed
     (claps often are), move the phase onto the riff: its onsets are sharper.
   - Phrases starting a few 16ths after a bar line are normal in toasting and riffs. Don't move the grid to them.
4. **Find the elements:**
   - Per-second levels of each stem show where things enter (an "other" stem that wakes at 40 s is a new riff).
   - Words: faster-whisper with `word_timestamps=True` on the vocal stem
     (`uv run --python 3.11 --with faster-whisper`). It hallucinates repeats on looped chants and mishears sung
     vowels; trust its times only where the text is plausible.
   - Sung bits (an "oh oh ok"): `librosa.pyin` pitch plus RMS dips to find each syllable; cut at the quietest
     5 ms near each boundary.
   - Tones (bleeps, rings): the peak frequency per 0.25 s in the "other" stem.
5. **Cut:**
   - Loops go exactly bar line to bar line, with 2 to 4 ms fades.
   - One-shots start about 40 ms before the first word, with a 20 ms fade out.
   - Keep everything at the source rate, 24-bit, and an `index.json` of every cut's times.
6. **rcy kits (optional):** rcy (github.com/abrilstudios/rcy) makes WAV slices, SFZ, EXS
   (Logic) and MIDI from a manifest:
   - Write `{rcy: 1, source, sample_rate, channels, bpm, measures, region, boundaries (frames), slices}` next to a
     **16-bit** source WAV (it refuses 24-bit).
   - Then run `node export/rcy-export --from-manifest M.rcy.json --out DIR --exs`.
   - For a person to move the cuts by ear, `workflows/recut DIR/NAME.rcy.json NEWDIR` opens its window (run it in
     the background; it exits 0 on Save). Its Electron runtime is installed (`tools/window-runtime`, `npm ci`); if
     it is missing, install it without asking: it is part of using rcy, which the user asked for.

## Check a loop before placing it (loop_check.py)

`scripts/loop_check.py LOOP.wav [BARS]` (the uv line is in its docstring) prints the level per sixteenth in three
bands, the sixteenth with the heaviest low hit, and any sustained pitched hits.
- If the heaviest low hit is not sixteenth 0, the file does not start on its downbeat: re-cut it, or start it late.
  A one-bar "Think" that began on beat 2 sat a beat off under a whole remix until the user heard it against
  programmed drums.
- Pitched hits (horns, shouts, bass in alternate bars) mean the loop has a key and may clash: pick a clean bar or
  another source before building on it. Run it on every candidate.

## Put a hardware take on an exact grid (regrid_take.py)

A recording of the FM-1 (or any hardware) runs at the hardware's clock, not the DAW's, and rarely starts on a bar
line. "PF Dub Neuro v2" ran at 160.078 BPM against the audio interface (about 15 ms of drift every 30 s) and its
first downbeat was 0.25 s in, so in Live everything placed on the grid sounded off. Before a take goes into a DAW:

`scripts/regrid_take.py IN.wav OUT.wav --bpm 160` (the uv line is in its docstring; `--dry` reports only).
- It fits the 16th period and phase on the hats, picks the "1" from the snare on 2 and 4 (`--snare`, `--kick` for
  other patterns), trims to it and varispeeds to the exact tempo (a pitch change of under 0.01 semitone).
- Read the report: `margin` is how clearly the downbeat won (a half-bar runner-up, 16th r+8, is the usual
  rival); `phase_ms_per_30s` must stay within a few ms (`on_grid`).
- Then find the sections by ear or by energy (drum drop-outs every 16 bars) to know which bar of the arrangement
  the file starts on; a take that lost its first bars to the recorder starts mid-phrase.
- Anything that was aligned to the old file (a vocal, cue points) keeps its relation to the beat, not to the clock:
  re-place it against the new bar lines.
