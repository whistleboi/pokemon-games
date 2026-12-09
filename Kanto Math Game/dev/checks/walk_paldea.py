# ---- Paldea's walked world (12-09, Batch 11; rewritten as walk_galar.py was on 566ac9b9c): the old menu areas are gone
# (the squad bases, the Paldean seas, the Great Crater...), so this walks the PALDEA_* maps from Cabo Poco through the
# walked story's own gates - each map's "gated_exits" flags (assets/town_maps.json), then the post-game - and checks every
# walked Paldea map is reached, the seas among them, with no dangling ways out. Kitakami and the Terarium are left out
# till their batches are built (dev/paldea/SKIPPED_TO_VERIFY.md).
import json as _json

story.badges = {"PALDEA": []}
story.inventory = {}
story.story_flags = {"visited_CABO_POCO": True}
story.defeated_trainers = {}
story.starting_region = "PALDEA"
R, S = "PALDEA", "CABO_POCO"
_TM = _json.load(open("assets/town_maps.json", encoding="utf-8"))
_TM = _TM.get("maps", _TM)
WALKED = sorted(k for k in _TM if k in PROG and str(PROG[k].get("region", "")).upper() == R
                and (k.startswith("PALDEA_") or k == S))
GATES = {}   # (flag -> the ways out it opens)
for _k in WALKED:
    for _t, _fs in ((_TM[_k].get("gated_exits") or {}).items()):
        for _f in _fs:
            if not str(_f).startswith("not:"):
                GATES.setdefault(_f, set()).add(_t)
seen = report("start", S, set())
for _f in sorted(GATES):   # (each gate shut while its flag is unset)
    gate_check("gate " + _f, sorted(t for t in GATES[_f] if not any(
        t in _walk_exits(k) for k in WALKED if t not in (_TM[k].get("gated_exits") or {}))), S, _f)
story.story_flags.update({f: True for f in GATES})
for b in ["BUG", "GRASS", "ELECTRIC", "WATER", "NORMAL", "GHOST", "PSYCHIC", "ICE"]:
    badge(R, b)
seen = report("the story's gates and the eight badges", S, seen)
story.story_flags.update({"beat_paldea_champion": True, "pd_ace_won": True})
seen = report("the post-game", S, seen)


# Pass / fail by the maps' own ways out (each gated by its "gated_exits" flags, as in play): Paldea's places are walked
# on the open-world walker, where a map's exit leads on without a town travel button - reach_lib's town rule (and the old
# menu EXIT buttons left in the area data) would call the Academy unreached and the towns one-way.
def map_reach(start):
    seen, todo = {start}, [start]
    while todo:
        for t in _walk_exits(todo.pop(), gated=True):
            if t not in seen and t in WALKED:
                seen.add(t); todo.append(t)
    return seen


ONE_WAY = {("PALDEA_ZERO_LAB", "PALDEA_ACADEMY")}   # (the ending's way home: the lab's lift up to the Academy)
_got = map_reach(S)
SEAS = [k for k in WALKED if "_SEA_" in k]
print("   OK" if len(SEAS) == 12 else "   FAIL", f"the twelve seas are walked maps ({len(SEAS)})")
for k in WALKED:
    if k not in _got:
        print(f"   FAIL paldea walked world: {k} unreachable from {S}")
for k in WALKED:
    for t in dict.fromkeys(_walk_exits(k)):
        if t in WALKED and k not in _walk_exits(t) and (k, t) not in ONE_WAY:
            print(f"   FAIL paldea walked world: {k} -> {t} has no way back")
print(f"--- paldea walked world: {len(_got)} of {len(WALKED)} walked maps reached from {S}")
