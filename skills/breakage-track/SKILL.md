---
name: breakage-track
description: Compose, play and record whole tracks and DJ mixes on a real FM-1 running Breakage (jungle, drum and bass, dub and beyond), arranging presets over time in phrases, optionally in the voice of a producer persona. Use when asked to make a track, a tune, a mix or a set on Breakage, or to arrange presets over time.
---

# Breakage tracks and mixes

A track is a preset plus changes at bar lines, played on the FM-1 over USB and recorded through an audio interface
from its line out. This skill is the method and the machine. What a record should sound like comes from the user:
keep their taste and what they said about each record in notes you read before composing. Records should differ.

## Tools (in a checkout of github.com/tnn1t1s/breakage)

- `tools/track.py TRACK.json OUT.wav [--dry]` plays a track or a mix and records it (format in its docstring).
  Known issue: takes can lose their first bars, and the recording runs at the hardware clock (regrid it with
  `tempo-map/scripts/regrid_take.py` before using it in a DAW).
- `scripts/compose.py` (this skill) builds the track JSON from phrase-level calls: `Track.set`, `Track.fills`,
  `Track.pattern(start, stop, seq, default)` with `V(n)` (a variation) and `P(n)` (a pattern/key) on any part.
- `tools/brg1_persona.py` holds persona briefs (goldie, dillinja, alexreece, bukem, raykeith, photek): read the
  persona's entry before composing in their voice. Compose yourself; don't call its LLM path (it needs a key).
- Base presets: `app/presets/*.json` (the unit runs the gen2 bank). A path is only settable if the base preset has
  it: a preset carries only the bass sound slot it edited. A user's own saved patch is often the best base.
- Keep a list of the user's reference tracks (for example `work/tracks/REFERENCES.md`) and read it before composing.

## Before and after every run on the unit

1. Save what is on the unit: `uv run --with mido --with python-rtmidi python tools/breakage_preset.py save before_<date>`.
2. `--dry` first and read the plan back (times, section names).
3. Tell the user it will play out loud for N minutes, then run it. If the user says stop, send
   `tools/breakage_ctl.py stop` at once.
4. Afterwards offer to load the saved preset back.
5. Report the peak level, the length and the WAV's full path, and ask the user to listen. Don't judge the music from
   numbers. Write down what they say for the next record.

## The machine: facts that matter when arranging

- **No continuous automation**: a move is a field stepped at a bar line. Sweeps are steps every 2 or 4 bars
  (`global.break_hpf_hz` 1200, 600, 250, 40; `pad.cut`; `fx.*.knobs`).
- **The kick duck** (`master.pump_by`: 0 KICK>BASS ducks only bass and pads, 1 KICK>ALL, 9 BEAT>ALL):
  depth 24 dB x `pump`/127; release 10 x 2^(v x 7.229/127) ms (8 = 14 ms, 54 = 84 ms, 56 = 90 ms, 64 = 125 ms).
  It listens to the break **after** its high-pass: a break high-pass above about 62 Hz weakens it and a Tubby
  high-pass switches it off.
- **`global.break_tight`**: below 100 each 16th is gated short (thinner drums); 100 is full-length hits.
- **Break pitch**: the bank stores one bar at 170. A break from a slower record should be pre-rendered at its
  record's tempo and sliced  or it plays chipmunked.
- **The S950 pitch lane**: `parts.break.pitch_steps` [[16],[16]] semitones -12..12, `pitch_bars` per bar (set both
  lane bars alike). tools/brg1.py writes a lane even when all zero (fixed 2026-11-30), so a lane can be cleared.
- **SFX pitch**: every voice is tuned in semitones from F3 (app/sfx_data.h tune column: sonar 36, bleeps 29, pew 31,
  wail 17, dub siren 19, air horn 7, laser 24, riser 12, wheel up 22, alarm 22, gunshot 0). To sound note N of
  F minor (F0 G2 Ab3 Bb5 C7 Db8 Eb10) set `global.sfx_pitch` = N - tune % 12 (range -24..24). SFX patterns run over
  two bars: change pitch on even bars to keep a riff aligned.
- **SFX patterns**: 7 is a riser, 8 a bomb drop.
- **Mixes**: `{"title", "bpm", "tracks": [...]}` plays tracks back to back at one tempo; the handover is a whole
  preset at a bar line (drums to drums works: end on an outro, start on an intro).
- New break variations in firmware are possible (a build and an install: ask first, install only on a yes).

## Arrangement conventions (a vocabulary, not a template)

Dance music moves in 8, 16, 32 and 64 bar phrases. One conventional DnB shape (after Kan Samples,
https://kansamples.com/blogs/learn/dnb-track-arrangement), useful as a reference point, not a requirement:

| Section | Bars | Typically |
|---|---|---|
| Intro | 32 | Drums and atmosphere, mids empty so a DJ can overlap it. |
| Build | 8 / 16 / 32 | Rising energy: the layer coming in, a high-pass opening, a riser. 8 surprises, 32 is long tension. |
| Drop 1 | 64 | The main idea, often in two varied 32-bar halves. |
| Breakdown | 16 to 32 | Space: often no drums. A long sparse one makes the next drop land harder. |
| Drop 2 | 64 | Usually a payoff rather than a repeat. |
| Outro | 32 | Mixable drums. |

Records have broken this shape on purpose (a 12-minute treadmill run with drums never stopping; a remix that is
2:20 of vocal then dub for a DJ to mix out; a dub piece built around space). Decide the shape per record with the
user.

## Craft concerns (general)

- A groove needs room to establish itself: heavy variation (cycling variations, swapping breaks every bar) can
  stop it rolling, though rapid change can be exactly right for a passage. Edits tend to mean more at phrase ends.
- Kick and bass need their own time or frequency (gaps, ducking, sound choice).
- Whatever leads the record (a vocal, a strong break) sets how little everything else should do.
- Wet and dry are tools for contrast: dry drums for punch, sends opened for space and throws.
