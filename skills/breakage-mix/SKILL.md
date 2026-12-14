---
name: breakage-mix
description: Mix a track on the FM-1 running Breakage, on the box: make the kick and snare cut through the bass (the master COMP and its sidechain high-pass, PUMP and its sources KICK>BASS, HITS>BASS, SPLIT>BASS, the SOFTEN transient control), gain staging, and what has failed before. Use when a Breakage track's drums sound squashed, the bass masks the break, or the user asks how to mix on the FM-1. Also the index of the Breakage skills.
---

# Mixing on Breakage

Breakage tracks show what the FM-1 can do. Mix on the box first; an
outside layer is the last resort and gets labelled. Trust the user's ear over meters.

## The Breakage skills (inventory)

| Skill | For |
|---|---|
| breakage-install | flashing Breakage and a first break bank |
| breakage-breaks | building and uploading 16-break banks (.brkb), Rhythm-Lab downloads |
| breakage-presets | reading, designing and pushing BRG1 presets |
| breakage-track | composing and recording whole tracks and mixes (bar-line changes) |
| breakage-mix (this) | the kick, snare and bass on the master; gain staging; failed ideas |
| breakage-signal-graph | auditing the firmware's audio and control graph |
| dnb-arrangement | arranging in 16-bar blocks |
| tempo-map | BPM and bar grids, regridding hardware takes, cutting samples on the grid |

## The master's dynamics (FX > MASTER, FX > DUCK)

Signal order: the groups meet (the PUMP ducks the melodic group there), EQ, color, **COMP**, LEVEL, limiter.

- **COMP** (one knob): threshold -4 to -32 dB and ratio 1.5:1 to 6:1 rise together; attack 2.6 ms, release 106 ms.
  At 54: about -16 dB. At 70: -19 dB at 3:1.
- **SC HPF** (DUCK page, issue #12): the COMP's detector high-passed, 30 to 300 Hz (OFF by default). The audio is
  untouched. Use it when the bass pulls the snare down: the bus comps' sidechain filter (API 2500, SSL). Start at
  about 100 to 150 Hz.
- **PUMP / RELEASE** and the **source** (SEL on MASTER or DUCK cycles it):
  - KICK>BASS: Break 1's kick (110 Hz detector, snares ignored) ducks the bass only.
  - HITS>BASS (#13): the kick and the snare (1.5 to 5 kHz detector) duck the bass; **SNARE** sets the snare's share.
  - SPLIT>BASS (#14): the kick ducks only the bass below **SPLIT** (60 to 300 Hz), the snare only above it: the bass
    keeps its body and growl except where each drum lives (the dynamic-EQ approach).
  - KICK>ALL: the kick ducks the whole melodic group. BEAT>ALL: the clock's beat, not audio.
  - Depth 24 dB x PUMP/127; release 10 x 2^(v x 7.229/127) ms. The kick detector hears Break 1 after its high-pass:
    above about 62 Hz it weakens.
- **SOFTEN** (#15): only the bass's own attacks are pulled down (up to 6 dB, about 25 ms) where a kick or snare lands.
  Works with any source. Subtler than ducking; reach for it when the duck makes the bass pump audibly.

Preset paths (tools/brg1.py): `master.comp`, `master.pump`, `master.pump_by` (0 kick>bass, 1 kick>all, 2 hits>bass,
3 split>bass, 9 beat>all), `master.pump_rel`, `master.sc_hpf`, `master.snare`, `master.split`, `master.soften`.
Firmware older than the DUCK page ignores the four new fields.

## What to reach for

| Symptom | First try | Then |
|---|---|---|
| Snare squashed when the bass comes in | SC HPF 100-150 Hz | HITS>BASS, SNARE about 60 % |
| Kick lost under the sub | KICK>BASS deeper (PUMP), shorter RELEASE | SPLIT>BASS, SPLIT about 120 Hz |
| Bass pumps audibly | lower PUMP, SOFTEN 2-3 dB instead | SPLIT>BASS (only the sub moves) |
| Whole mix flat, dull | COMP lower | color off, LEVEL down |

## Tried and failed (keep)

- **An 808 layered under the break's kicks in the bank** (Ships, 2026-12-07): it cancelled the kick's low end; even
  phase-aligned (each kick's 808 delayed 20-24 ms, polarity chosen) "it still doesn't really work". Don't layer subs
  into break slots.
- **A synthesized 909 crash and offset clap as a break slot** (Ships intro): "couldn't even tell it was a crash or a
  clap". Synth cymbals at 22 kHz ADPCM don't read; use real samples if this comes back.
- **The bass line gapped under the snares** (the dub roll cut before 16ths 4 and 20): the user preferred the original
  line. Fix the snare in the dynamics, not by rewriting the bass.
- The master settings the user dialled on Ships: COMP 70, PUMP 71, PUMP REL 83 (KICK>BASS), from the bass's entry;
  COMP 54 in the intro (70 washed the high-passed intro break out).

## References

- iZotope, How to Mix Kick and Bass (frequency-specific sidechain, dynamic EQ):
  https://www.izotope.com/community/blog/how-to-mix-kick-and-bass
- Waves, How to Mix Kick and Bass Together (sidechain transient shaper, about 3 dB over 20-30 ms):
  https://www.waves.com/how-to-mix-kick-bass-together-5-tips
- KVR forum, Drum and bass mixing (kick keys the lows, snare the mids and highs):
  https://www.kvraudio.com/forum/viewtopic.php?p=8957114
- MusicRadar, How to make your kick fit without ducking:
  https://www.musicradar.com/tuition/tech/how-to-make-your-kick-fit-without-ducking-643685
- Sound On Sound, Mix tips, kick and bass: https://www.soundonsound.com/techniques/mix-tips-kick-bass
