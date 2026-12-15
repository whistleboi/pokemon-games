# ---- Paldea's walked world (12-09, Batch 11; rewritten as walk_galar.py was on 566ac9b9c): the old menu areas are gone
# (the squad bases, the Paldean seas, the Great Crater...), so this walks the PALDEA_* maps from Cabo Poco through the
# walked story's own gates - each map's "gated_exits" flags (assets/data/town_maps.json), then the post-game - and checks every
# walked Paldea map is reached, the seas among them, with no dangling ways out. Kitakami's walked maps (all 16 from D1-B) are
# in too, reached by the school-trip bus (Briar in the Academy, the driver back): the people's rides count as ways out. The
# Terarium is left out till its batch is built (dev/paldea/SKIPPED_TO_VERIFY.md).
import json as _json

story.badges = {"PALDEA": []}
story.inventory = {}
story.story_flags = {"visited_CABO_POCO": True}
story.defeated_trainers = {}
story.starting_region = "PALDEA"
R, S = "PALDEA", "CABO_POCO"
KITAKAMI = ("KITAKAMI", "MOSSUI_TOWN", "APPLE_HILLS", "KITAKAMI_HALL", "KITAKAMI_REVELERS_ROAD",   # (D1-A, 12-09)
            "INFERNAL_PASS", "ONI_MOUNTAIN", "WISTFUL_FIELDS", "MOSSFELL_CONFLUENCE", "FELLHORN_GORGE",   # (D1-B: all of it,
            "KITAKAMI_PARADISE_BARRENS", "KITAKAMI_TIMELESS_WOODS",                                       #  and its four caves)
            "ONI_MOUNTAIN_CAVE", "ONI_MOUNTAIN_CAVE_MIDDLE", "ONI_MOUNTAIN_CAVE_TOP", "CHILLING_WATERHEAD", "ONIS_MAW", "DREADED_DEN")
_TM = _json.load(open("assets/data/town_maps.json", encoding="utf-8"))
_TM = _TM.get("maps", _TM)
WALKED = sorted(k for k in _TM if k in PROG and str(PROG[k].get("region", "")).upper() == R
                and (k.startswith("PALDEA_") or k == S or k in KITAKAMI))
GATES = {}   # (flag -> the ways out it opens)
for _k in WALKED:
    for _t, _fs in ((_TM[_k].get("gated_exits") or {}).items()):
        for _f in _fs:
            if not str(_f).startswith("not:"):
                GATES.setdefault(_f, set()).add(_t)
_KT = ("pd_treasure_hunt", "pd_kt_trip", "pd_kt_carmine2")   # (the bus: Briar once the Treasure Hunt's on, the driver after Carmine)


def _ways(k, gated):
    """A map's ways out: its exits, and the rides its people give now (gated) or ever."""
    return _walk_exits(k, gated=gated) + _rides(k, _ST if gated else None)


class _St:   # (the story state _rides' conditions read)
    pass


_ST = _St(); _ST.game = g
seen = report("start", S, set())
for _f in sorted(GATES):   # (each gate shut while its flag is unset)
    gate_check("gate " + _f, sorted(t for t in GATES[_f] if not any(
        t in _walk_exits(k) for k in WALKED if t not in (_TM[k].get("gated_exits") or {}))), S, _f)
story.story_flags.update({f: True for f in GATES})
for b in ["BUG", "GRASS", "ELECTRIC", "WATER", "NORMAL", "GHOST", "PSYCHIC", "ICE"]:
    badge(R, b)
seen = report("the story's gates and the eight badges", S, seen)
story.story_flags.update({"beat_paldea_champion": True, "pd_ace_won": True, **{f: True for f in _KT}})
seen = report("the post-game", S, seen)


# Pass / fail by the maps' own ways out (each gated by its "gated_exits" flags, as in play): Paldea's places are walked
# on the open-world walker, where a map's exit leads on without a town travel button - reach_lib's town rule (and the old
# menu EXIT buttons left in the area data) would call the Academy unreached and the towns one-way.
def map_reach(start):
    seen, todo = {start}, [start]
    while todo:
        for t in _ways(todo.pop(), True):
            if t not in seen and t in WALKED:
                seen.add(t); todo.append(t)
    return seen


ONE_WAY = {("PALDEA_ZERO_LAB", "PALDEA_ACADEMY"), ("KITAKAMI_HALL", "MOSSUI_TOWN"),
           ("PALDEA_MESAGOZA", "KITAKAMI")}   # (D5-A: Arven's bus from the south gate; the way back is the usual Kitakami bus)   # (the ending's way home: the lab's lift up to the Academy;
#  D1-C: home to bed after the Mask Festival, with Kieran)
_got = map_reach(S)
_kt = [k for k in KITAKAMI if k in WALKED]
print("   OK" if len(_kt) == len(KITAKAMI) and set(_kt) <= _got else "   FAIL", f"Kitakami's {len(KITAKAMI)} walked maps, by the bus ({len(_kt)}, {sorted(set(_kt) - _got)})")
SEAS = [k for k in WALKED if "_SEA_" in k]
print("   OK" if len(SEAS) == 12 else "   FAIL", f"the twelve seas are walked maps ({len(SEAS)})")
for k in WALKED:
    if k not in _got:
        print(f"   FAIL paldea walked world: {k} unreachable from {S}")
for k in WALKED:
    for t in dict.fromkeys(_ways(k, False)):
        if t in WALKED and k not in _ways(t, False) and (k, t) not in ONE_WAY:
            print(f"   FAIL paldea walked world: {k} -> {t} has no way back")
print(f"--- paldea walked world: {len(_got)} of {len(WALKED)} walked maps reached from {S}")
