# Paldea's walked story, part 19b (12-09): a side part from part 18's save, writing none - Geeta's Gym Inspections, Katy, Brassius, Iono and Kofu
# (the eight took 102 s: split from part 19 in two - 19b, 19c; part 19 marks them done to reach the Ace Tournament).
# Glue after harness_head.py:  bash dev/checks/run.sh paldea_story_19b
exec(open("dev/checks/paldea_story_lib.py", encoding="utf-8").read())
from collections import deque
_gs_from = gs_load_save(18)
if not GS_MAKING:
    print("== " + _gs_from, flush=True)
exec(open("dev/checks/paldea_b8_lib.py", encoding="utf-8").read())
exec(open("dev/checks/paldea_b9_lib.py", encoding="utf-8").read())
import time as _clock_b11


def lap(name):
    if not GS_MAKING:
        print(f"   ({name}: {_clock_b11.time() - _t0_b11[0]:.0f} s)", flush=True)
    _t0_b11[0] = _clock_b11.time()


_t0_b11 = [_clock_b11.time()]
SEAS = ["PALDEA_%s_SEA_%d" % (s, n) for s, k in (("EAST", 2), ("NORTH", 4), ("WEST", 2), ("SOUTH", 4)) for n in range(1, k + 1)]
SP = g.loader.area_data["STORY_PROGRESSION"]
SWIMS = set('o.",s')


def sea_reach(start):
    """The ring travelled from start (a sea map) as a player would: swimming its water and walking its beaches and
    islands, over each sea way out to its partner tile (edge_to) - into another sea, or a coast map's water (swum only
    there: not across the mainland) - and over the seas' own land joins. -> {sea map: tiles}."""
    seen = {}
    todo = [(start, next((x, y) for y, r in enumerate(_tm[start]["art"]) for x, c in enumerate(r) if c == "o"))]
    while todo:
        k, t0 = todo.pop()
        S = seen.setdefault(k, set())
        if t0 in S:
            continue
        art, ex, eto = _tm[k]["art"], _tm[k]["exits"], _tm[k].get("edge_to") or {}
        sea = set(_tm[k].get("surf_exits") or ())
        ok = SWIMS if k in SEAS else {"o"}
        q = deque([t0]); S.add(t0)
        while q:
            x, y = q.popleft()
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                n = (x + dx, y + dy)
                if 0 <= n[1] < len(art) and 0 <= n[0] < len(art[n[1]]) and n not in S:
                    c = art[n[1]][n[0]]
                    if c in ok:
                        S.add(n); q.append(n)
                    elif "%d,%d" % n in eto and c in ex and ex[c] in _tm and (c in sea or (k in SEAS and ex[c] in SEAS)):
                        todo.append((ex[c], tuple(eto["%d,%d" % n])))
    return {k: seen.get(k, set()) for k in SEAS}


flags["move_offer_paldea"] = True   # (Mom's call after the ending - "move to a new region?" - heard: a player says no)


print("66) Geeta's Gym Inspections: each Leader again on their court, Scarlet's rematch teams (Lv65-66, the ace Terastallized)")
import json as _json
PG = _json.load(open("assets/data/paldea_postgame.json", encoding="utf-8"))
COURTS = {"katy": "PALDEA_AREA_TWO", "brassius": "PALDEA_ARTAZON", "iono": "PALDEA_LEVINCIA", "kofu": "PALDEA_CASCARRAFA",
          "larry": "PALDEA_MEDALI", "ryme": "PALDEA_MONTENEVERA", "tulip": "PALDEA_ALFORNADA", "grusha": "PALDEA_GLASEADO"}
check(flags.get("beat_paldea_champion") and not any(flags.get("pd_insp_" + k) for k in COURTS), "Paldea done, no Gym inspected yet")


def fight_ids(want, label, n=900):
    """A battle whose foe's team is want (species; post-game levels follow the cap) - won."""
    cur = until(BATTLES, n)
    got = [int(p.id) for p in (getattr(getattr(cur, "next_state", None) or cur, "opponent_team", None) or [])]
    check(type(cur).__name__ in BATTLES and got == list(want), f"{label}: {list(want)} ({type(cur).__name__} {got}) {said[-2:]}")
    if type(cur).__name__ in BATTLES:
        win(cur)
    no_evolve()
    settle(200)


for _k, _area in list(COURTS.items())[:4]:   # (Katy, Brassius, Iono and Kofu)
    heal()
    _ev = "paldea_insp_" + _k
    _room = "lunch" if _k == "larry" else None
    _at = None
    if _k == "larry":
        _room = next(r for r, v in (_tm[_area].get("rooms") or {}).items()
                     if any(isinstance(o, list) and any(isinstance(c, dict) and c.get("_from_event") == _ev for c in o) for o in v["people"]))
        _at = open_tile_room = next((x, y) for y, r in enumerate(_tm[_area]["rooms"][_room]["art"]) for x, c in enumerate(r) if c == ".")
    k = talk_event(_area, _ev, room=_room, at=_at)
    check(k is not None, f"{PG['gyms'][_k]['name']} on their court has the inspection ({_area[7:]}{' ' + _room if _room else ''})")
    if k is None:
        continue
    fight_ids(PG["gyms"][_k]["team"], f"{PG['gyms'][_k]['name']}'s inspection")
    check(flags.get("pd_insp_" + _k), f"inspected: pd_insp_{_k}")
lap("the inspections")
if not GS_MAKING:
    print(f"##### {len(fails)} failures")
