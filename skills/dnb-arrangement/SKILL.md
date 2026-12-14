---
name: dnb-arrangement
description: Arrange a drum and bass or jungle track from 16-bar blocks that each tell a story (call and response between bass sounds, a reese or other answer closing bars 8 and 16, percussion taken out to point at the end, a riser to seal it), then build the whole track (intro, body, break, second body, outro) from those blocks. Use when arranging or re-arranging a track on Breakage, in Ableton, or anywhere, when a track sounds repetitive or aimless, or when asked about Stranjah's arrangement method.
---

# Arranging from 16-bar blocks (after Stranjah)

The source is Stranjah's video "drum and bass arrangement, part 1" on his YouTube channel; this skill summarises
it in our own words, so watch the video for the reasoning in his. The section
template (bar counts per section) is in the `breakage-track` skill, after Kan Samples; this skill is about what
goes *inside* the sections.

## The structure

Intro, body, break, second body, outro.
- **Intro:** establish the sounds and themes, build tension; often drums only, so a DJ can mix in.
- **Body (the drop):** drums and bass all the way through; the dancers rock out. It builds tension too.
- **Break:** release, "like coming up for air": drums and bass removed. Tension builds again inside it.
- **Second body:** rock out again, but the track develops (not a copy).
- **Outro:** elements removed, usually the bass, for the DJ. Optional today.

A formula is a canvas, not a cage: it gives you something to be creative against.

## The block

- A body is 1 to 4 **blocks** of 16 bars. Get good at one block and the arrangement becomes easy.
- A block is made of **phrases** (2 and 4 bars), and it tells a small story: by bar 16 a musical idea should
  feel **complete**.
- **Call and response:** write the main bassline with space in it (a bar on, a bar of room). Fill the rooms
  with answers in *other* bass sounds: response 1 one sound, response 2 another. Repeat the 4-bar call/answer
  unit across the 16.
- **Vary the answers:** alternate two versions of the same response (gnarly 1, gnarly 2) so the repeats differ.
- **The closing answer:** a 2-bar phrase in a distinct sound (his reese) on bars 15 and 16, with the call and the
  other answers *removed* under it. Use it at bars 7 and 8 too, so the half-block also closes.
- **Mark the closing answer with the drums:** a top percussion element (his ride) only plays under the closing
  answer; the shakers drop out there.
- **The last two bars:** take out more percussion (shakers and ride) and put a **riser** on the end of bar 16 to
  "seal the deal".
- Other tools: a triple call and response; movement inside one bass patch (filter, envelope) instead of swapping
  sounds.

## A 16-bar block template

| Bars | Call (main bass) | Answer | Tops | Other |
|---|---|---|---|---|
| 1, 3, 5 | main line | (room) | shakers | |
| 2 | | answer A (v1) | shakers | |
| 4 | | answer B | shakers | |
| 6 | | answer A (v2) | shakers | |
| 7 to 8 | out | closing answer (2 bars) | ride in, shakers out | |
| 9, 11, 13 | main line | (room) | shakers | |
| 10 | | answer A (v1) | shakers | |
| 12 | | answer B | shakers | |
| 14 | | answer A (v2) | shakers | |
| 15 to 16 | out | closing answer (2 bars) | shakers and ride out | riser on bar 16 |

## On Breakage

The FM-1 has one bass part, so a "different bass sound" is a different bass pattern (each pattern plays its own
sound slot; the 808 lines are 3, 4, 8, 10, 12, the reese lines 1, 9, 15) or a bass variation:
- **Call and answer:** `parts.bass.pat_set` changed bar by bar (the composer's `pattern()` with `P(n, "bass")`), or
  a two-key chain `[call, answer]`, which advances a key every bar line by itself.
- **Room for the answer:** a bass variation that drops bar 2 (`V(3, "bass")` on several lines), or the bass muted
  for the bar.
- **A second voice to answer:** SFX pitched to the key (see breakage-track's SFX tuning table), or a pad stab.
- **The closing answer:** a different bass slot (keep the reese ducked and rare, per the user), the bass
  turnaround `V(9, "bass")`, or an SFX phrase. Under it, the layer break (`parts.layer`) plays as the "ride", and
  comes out for bars 15 and 16.
- **Percussion out:** mute the layer, raise `global.break_hpf_hz`, or mute the break for the last beat.
- **Riser:** `parts.sfx` pattern 7 (riser) on bar 16, or the delay feedback climbing.
- In Ableton: the same plan as clips on tracks (one track per bass sound, a ride track, a riser), which is what
  Stranjah did.

## Checking a block

Play or read the 16 bars and ask: is there room in the call? Do the answers differ? Does bar 8 close a half and
bar 16 close the whole? Is something taken *away* at the end, not only added? If it still sounds repetitive, the
answers are too alike or the closing answer is missing.
