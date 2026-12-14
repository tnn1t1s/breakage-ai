#!/usr/bin/env python3
"""Build a Breakage track JSON (for tools/track.py) from phrase-level calls.

    import sys; sys.path.insert(0, "~/.claude/skills/breakage-track/scripts")
    from compose import Track
    t = Track("Title", "liquid", base="demo_01_night_roller", bpm=172)
    t.set({"global.break_tight": 100})            # the whole track
    t.at(0, "intro", {"parts.bass.mute": True})   # changes build up from section to section
    t.fills(64, 128, every=8, var=9)              # bar 8 of each phrase: a roll, then back to the groove
    t.save("work/tracks/x.json")

Paths are dotted into the BRG1 IR (tools/brg1.py decode). track.py refuses a path that the base preset lacks.
"""
import json


def V(n, part="break"):
    """a part's variation n (0: the original)"""
    return {f"parts.{part}.var_set": [n] if n else [], f"parts.{part}.var_now": n}


def P(n, part="break"):
    """a part's pattern (key) n"""
    return {f"parts.{part}.pat_set": [n], f"parts.{part}.pat_now": n}


class Track:
    def __init__(self, title, persona, base, bpm):
        self.t = {"title": title, "persona": persona, "base": base, "bpm": bpm, "set": {}, "sections": [], "end": 0}
        self.fill_bars = []

    def set(self, ch):
        self.t["set"].update(ch)

    def at(self, bar, name, ch):
        self.t["sections"].append([bar, name, dict(ch)])

    def imports(self, *pairs):
        """("demo_02_sub_pressure", "bass.reese"): a whole sound slot from another preset (the base's own fields on top)"""
        self.t.setdefault("import", []).extend([list(x) for x in pairs])

    def pattern(self, start, stop, seq, default=None, name="pattern"):
        """a cycle of bars: seq[i] (a dict or None) on bar i of each len(seq)-bar phrase, on top of default.
        Only bars that differ from the bar before are sent. e.g. 1,1,1,2,1,1,1,3:
        t.pattern(48, 112, [None, None, None, V(5), None, None, None, V(9)], default=V(0))"""
        prev = None
        for b in range(start, stop):
            i = (b - start) % len(seq)
            ch = {**(default or {}), **(seq[i] or {})}
            if ch != prev:
                self.at(b, f"{name} bar {i + 1}/{len(seq)}", ch)
            prev = ch

    def end(self, bar):
        self.t["end"] = bar

    def fill(self, bar, var, part="break", bars=1):
        """one edit for `bars` bars, then the part's variations as they were"""
        self.fill_bars.append((bar, var, part, bars))

    def fills(self, start, stop, every=8, var=9, part="break", bars=1):
        for b in range(start + every - bars, stop, every):
            self.fill(b, var, part, bars)

    def _state_at(self, bar, part):
        st = self.t["set"]
        vs, vn = st.get(f"parts.{part}.var_set"), st.get(f"parts.{part}.var_now")
        for b, _, ch in sorted(self.t["sections"], key=lambda s: s[0]):
            if b > bar:
                break
            vs = ch.get(f"parts.{part}.var_set", vs)
            vn = ch.get(f"parts.{part}.var_now", vn)
        return vs, vn

    def save(self, path):
        secs = [s + [1] for s in self.t["sections"]]       # 1: written sections win over fill returns
        for bar, var, part, bars in self.fill_bars:
            vs, vn = self._state_at(bar, part)
            secs.append([bar, f"fill: {part} var {var}", {f"parts.{part}.var_set": [var], f"parts.{part}.var_now": var}, 0])
            back = {}
            if vs is not None:
                back[f"parts.{part}.var_set"] = vs
            if vn is not None:
                back[f"parts.{part}.var_now"] = vn
            if back:
                secs.append([bar + bars, "back to the groove", back, 0])
        merged = {}
        for b, n, ch, _ in sorted(secs, key=lambda s: (s[0], s[3])):
            if b in merged:
                merged[b][1] += " + " + n
                merged[b][2].update(ch)
            else:
                merged[b] = [b, n, dict(ch)]
        self.t["sections"] = [merged[b] for b in sorted(merged)]
        if not self.t["end"]:
            self.t["end"] = max(merged) + 8
        json.dump(self.t, open(path, "w"), indent=1)
        return self.t
