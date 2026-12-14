# Breakage AI

Skills that let a coding agent (Claude Code, Codex) work an M-VAVE FM-1 running
[Breakage](https://github.com/tnn1t1s/breakage): install it, build and load break banks, design presets, and
compose, play and record whole tracks.

The firmware is the instrument. These skills are how an agent plays it.

## What you need

- An FM-1 on USB with a data cable.
- A checkout of the firmware repo, which holds the tools the skills call:
  `git clone --recursive https://github.com/tnn1t1s/breakage`
- [uv](https://docs.astral.sh/uv/) for Python.
- For recording tracks: an audio interface on the FM-1's line out.

## Install

The easy way: open https://tnn1t1s.github.io/breakage-ai/, copy the line there into your agent, and it sets
everything up and asks what you want to do.

By hand, in Claude Code (2.1.275 or later), install the plugin:

```
/plugin install breakage --marketplace tnn1t1s/breakage-ai
```

Its skills are named `breakage:breakage-install`, `breakage:breakage-track` and so on. Run `/reload-plugins` (or
start a new session) to load them.

For Codex, or to copy the skills into a project instead:

```sh
git clone https://github.com/tnn1t1s/breakage-ai
cd breakage-ai
./install.sh                    # into ~/.claude/skills and ~/.codex/skills
./install.sh ~/path/to/breakage # or into one project only
```

Skills you already have are left alone; `--force` replaces them.

Then start your agent in the breakage checkout and ask, for example:

- "Install Breakage on my FM-1."
- "Build me a bank from these breaks" (a folder of WAVs), or "load the gen2 pack".
- "Make a dark rolling preset and push it to slot 3."
- "Write a 5-minute jungle track in 16-bar blocks and record it."

## The skills

| Skill | For |
|---|---|
| breakage-install | flashing Breakage and a first break bank |
| breakage-breaks | building and uploading 16-break banks (.brkb) |
| breakage-presets | reading, designing and pushing presets (BRG1) |
| breakage-track | composing, playing and recording tracks and mixes |
| breakage-mix | the kick, snare and bass on the master; gain staging |
| breakage-signal-graph | auditing the firmware's audio and control graph |
| dnb-arrangement | arranging in 16-bar blocks |
| tempo-map | BPM and bar grids, regridding hardware takes, cutting samples |

The agent asks before it flashes firmware, writes to the FM-1's flash, downloads third-party breaks, or plays
anything out loud.

## License

MPL-2.0, like Breakage.
