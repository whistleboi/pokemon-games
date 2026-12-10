# Orre's content against its discs (R3b, 11-29; the Region Checklist's canon row): Jordan's Colosseum + XD disc dumps
# against our Orre data. The checker is kanto_handoff/orre_rom_tools/ocanon.py (it rewrites kanto_handoff/orre_check/
# CANON.md); this suite runs it and reads the report back. Orre blends the two games in a reworked story (Colosseum's half
# first, XD's after), so two kinds of difference are the rework's own and pass with their reason shown:
#   - a disc trainer missing from one area whom we have in another (moved by the rework; their Shadows go with them),
#   - a team species that is an earlier stage of the disc's at our lower level (Voltorb for Electrode at Lv 26 not 37).
# Gaps agreed one by one are in kanto_handoff/orre_check/ocanon_decisions.json; anything else fails as [call] (Jordan's
# answer needed) or [bug] (ours carries a later stage than the disc at no higher level - a plain mistake).
# Every disc Shadow must be in the game. It only reads the game's data. Glue after harness_head.py:
#   bash dev/checks/run.sh orre_canon
import contextlib as _cl
import json as _json
import re as _re
import runpy as _runpy

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


def _handoff():
    """kanto_handoff sits beside the game's folders: found by walking up from here (the main folder or a worktree)."""
    d = os.getcwd()
    for _ in range(8):
        cand = os.path.join(d, "kanto_handoff")
        if os.path.isdir(cand):
            return cand
        d = os.path.dirname(d)
    return os.path.join(os.getcwd(), "..", "..", "kanto_handoff")


_H = _handoff()
_tool = os.path.join(_H, "orre_rom_tools", "ocanon.py")
_md = os.path.join(_H, "orre_check", "CANON.md")
check(os.path.exists(_tool) and os.path.isdir(os.path.join(_H, "orre_rom_tools", "out")),
      f"the checker and the disc dumps are in the handoff folder ({_tool})")
_argv = sys.argv[:]
sys.argv = [_tool, os.getcwd()]   # (this checkout's data, not the one ocanon would look up)
_buf = open(os.devnull, "w", encoding="utf-8")   # (ocanon reconfigures stdout: a real file, not a StringIO)
try:
    with _cl.redirect_stdout(_buf):
        _runpy.run_path(_tool, run_name="__main__")
finally:
    sys.argv = _argv
    _buf.close()
_text = open(_md, encoding="utf-8").read()
check("## Summary" in _text and os.getcwd().replace("\\", "/").split("/")[-1] in _text.replace("\\", "/"),
      "CANON.md rewritten from this checkout's data")
_dec = _json.load(open(os.path.join(_H, "orre_check", "ocanon_decisions.json"), encoding="utf-8"))

# ---- species: the evolution lines, to tell an earlier stage from another Pokemon
_evo = _json.load(open("assets/data/pokemon_evolutions.json", encoding="utf-8-sig"))
_key = lambda s: _re.sub(r"[^A-Z0-9]", "", s.upper())
_up = {}   # a species -> the ones it evolves into, all the way up
for _a, _bs in _evo.items():
    for _b in _bs:
        _up.setdefault(_key(_a), set()).add(_key(_b))


def _later(a, b):
    """b is a later stage of a's line."""
    seen, todo = set(), [_key(a)]
    while todo:
        for n in _up.get(todo.pop(), ()):
            if n not in seen:
                seen.add(n)
                todo.append(n)
    return _key(b) in seen


def _team(s):
    """(species, level, a Shadow on the disc) for each Pokemon of a team written as CANON.md writes it."""
    out = []
    for part in s.split(","):
        part = part.strip()
        sh = part.startswith("Shadow ")
        m = _re.match(r"(.+?) (\d+)$", part.replace("Shadow ", "", 1))
        if m:
            out.append((m.group(1), int(m.group(2)), sh))
    return out


# ---- who holds which disc Shadow in ours (the Shadow section): a trainer met twice is snagged from at the first battle
_held = set()   # (the trainer's personal name, the Shadow's species), where ours has that trainer holding it
for _ln in _text.split("## Shadow Pokemon")[1].split("## Items")[0].splitlines():
    _m = _re.match(r"- Shadow (.+?) \(.*?\) - disc: (.+?) in [A-Z_, ]+ - (ok|\*\*)", _ln)
    if _m:
        for _n in _m.group(2).split(" / "):
            if _m.group(3) == "ok" or _n.split()[-1] in _ln.split("ours: ", 1)[-1]:
                _held.add((_n.split()[-1], _key(_m.group(1))))


# ---- trainers, area by area
_area = None
_mode = None
moved = earlier = agreed = snagged = 0
for ln in _text.split("## Shadow Pokemon")[0].splitlines():
    m = _re.match(r"### ([A-Z0-9_]+) - ", ln)
    if m:
        _area, _mode = m.group(1), None
        continue
    if ln.startswith("On the disc here, missing"):
        _mode = "missing"
        continue
    if ln.startswith("Mismatched species"):
        _mode = "mism"
        continue
    if not ln.strip() or not ln.startswith("- "):
        if not ln.strip():
            _mode = None
        continue
    if _mode == "missing":
        name = ln[2:].split(" [")[0]
        if " - ours has this name in " in ln:
            moved += 1
            continue
        why = _dec.get(f"{_area}|{name}")
        if why:
            agreed += 1
            continue
        check(False, f"{_area}: on the disc, not in ours: {ln[2:][:150]}  [call]")
    elif _mode == "mism":
        name = _re.match(r"- \*\*(.+?)\*\*", ln).group(1)
        ours = _team(_re.search(r"ours: ([^|]*)", ln).group(1))
        disc = _team(_re.search(r"disc: ([^|]*)", ln).group(1))
        left = [(o, ol) for o, ol, _ in ours]   # (ours not yet matched: each of ours stands for one of the disc's)
        rest = []
        for s_, lv, sh in disc:
            hit = next((x for x in left if _key(x[0]) == _key(s_)), None)
            if hit:
                left.remove(hit)
            else:
                rest.append((s_, lv, sh))
        odd = []
        for s_, lv, sh in rest:
            pre = next((x for x in left if _later(x[0], s_) and x[1] < lv), None)
            if pre:
                left.remove(pre)
                earlier += 1
                continue
            if sh and (name.split()[-1], _key(s_)) in _held:
                snagged += 1   # (their Shadow is snagged at their first battle; this later one has another in its place)
                continue
            post = next((x for x in left if _later(s_, x[0]) and x[1] > lv), None)
            if post:   # (a later stage at the rework's higher level: XD's Agate trainers at Agate's Lv 22, not 8)
                left.remove(post)
                earlier += 1
                continue
            post = [x for x in left if _later(s_, x[0])]
            odd.append((s_, lv, "bug" if post and any(ol <= lv for _, ol in post) else "call"))
        why = _dec.get(f"{_area}|{name}")
        if odd and not why:
            tag = "bug" if any(k == "bug" for *_, k in odd) else "call"
            check(False, f"{_area}: {name} - the disc's {', '.join(f'{a} {lv}' for a, lv, _ in odd)} not in ours "
                         f"({', '.join(f'{a} {lv}' for a, lv, _ in ours)})  [{tag}]")
        elif odd:
            agreed += 1
print(f"   ..  agreed by the rework: {moved} trainers moved to another area, {earlier} earlier or later stages at its levels; "
      f"{snagged} Shadows already snagged at an earlier battle; {agreed} gaps agreed in ocanon_decisions.json")

# ---- Shadow Pokemon: every disc Shadow in the game, with the disc's own trainer
m = _re.search(r"Shadows: (\d+) ok, (\d+) right area but another trainer, (\d+) in another area, (\d+) missing", _text)
check(bool(m) and m.group(4) == "0", f"every disc Shadow Pokemon is in the game ({m.group(4) if m else '?'} missing)")
for ln in _text.split("## Shadow Pokemon")[1].split("## Items")[0].splitlines():
    if "**misplaced**" not in ln and "**wrong trainer**" not in ln:
        continue
    t = _re.search(r"disc: (.+?) in [A-Z_, ]+ - \*\*", ln)
    who = t.group(1) if t else ""
    ours_part = ln.split("ours: ", 1)[-1]
    same = any(n.split()[-1] in ours_part for n in who.split(" / ") if n)
    if same or _dec.get(f"SHADOW|{who}"):
        continue
    check(False, f"Shadow held by another trainer than the disc's: {ln[2:][:170]}  [call]")
print(f"   ..  Shadows: {m.group(1) if m else '?'} where the disc has them; the rest moved with their trainer")

print(f"##### {len(fails)} failures")
