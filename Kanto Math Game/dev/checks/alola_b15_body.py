# Alola batch 15 (alola-ahead, 12-01): Episode RR (USUM part 31) - Lillie at your door, Aether's courtyard with Team
# Rocket's Castle (Ultra Moon's zones 337-379), Faba twice, Guzma beside you, the four wings' leaders by side, Ghetsis
# through the mirror, Giovanni at the heart.
# Screenshots: dev/checks/out/alola_b15_*.png. Glue after harness_head.py:
#   bash dev/checks/run.sh alola_b15
import json
from src.states.overworld import CityState, PlayState   # noqa: F401 (unova_lib uses them)
from src.states.overworld import common as _cm

fails = []
said = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())
g.live3d_headless = True; g.dungeon_routes = True; g.walk_towns = True
story.starting_region = "ALOLA"
_tm = json.load(open("assets/town_maps.json", encoding="utf-8"))
_sp = json.load(open("assets/alola_area_data.json", encoding="utf-8"))["STORY_PROGRESSION"]
C = _tm["ROCKET_CASTLE"]
R = C["rooms"]
SUN = "world:alola_story:version_sun"


def _opts_of(people):
    return [c for o in people for c in (o if isinstance(o, list) else [o]) if isinstance(c, dict)]


def _evs(people, flag):
    return [c for c in _opts_of(people) if (c.get("event") or {}).get("flag") == flag]


def _team(battle, flag):
    try:
        st = _cm._start_event_battle(g, "ROCKET_CASTLE", dict(battle), flag)
        nxt = getattr(st, "next_state", None) or st
        return [p.id for p in (getattr(nxt, "opponent_team", None) or [])], nxt
    except Exception as e:
        return repr(e), None


print("1) the start and the maps")
_home = _evs(_tm["HAUOLI_OUTSKIRTS"]["rooms"]["home"]["people"], "al_rr_start")
check(len(_home) == 1 and _home[0]["condition"][0] == "beat_alola_champion" and _home[0]["event"]["travel"] == "ROCKET_CASTLE",
      "after the title: Lillie at your door, off to Aether Paradise")
_want = {"hall", "bedroom", "giovanni"} | {"a%d" % i for i in range(7)} | {w + str(i) for w in "bcd" for i in range(6)}
_want |= {"bs%d" % z for z in (352, 353, 354, 355, 357, 358, 359, 360, 361, 362, 363, 364, 365, 366)}   # (12-01 after closing: the West Wing's side rooms, alola_open)
check(set(R) == _want, f"the courtyard walked, the castle's rooms from Ultra Moon's zones ({len(R)} rooms)")
check(not _sp["ROCKET_CASTLE"]["trainer_pool"], "the old menu's trainers gone: everyone stands in the castle")

print("2) the battles (Ultra Moon's teams)")
f1 = _evs(C["people"], "al_rr_faba1")[0]["event"]["battle"]
t, b = _team(f1, "al_rr_faba1")
check(type(b).__name__ == "DoubleBattleState" and getattr(b, "partner_name", None) == "Pokemon Trainer Lillie" and 344 in t and 210 in t,
      f"Faba and an Employee, Lillie beside you ({type(b).__name__}, {getattr(b, 'partner_name', None)}, {t})")
f2 = _evs(C["people"], "al_rr_faba2")[0]
check("al_rr_faba1" in f2["condition"] and len(f2["event"]["battle"]["team"]) == 5, "then Faba alone: five Pokemon")
gz = _evs(R["hall"]["people"], "al_rr_guzma")[0]["event"]["battle"]
t, b = _team(gz, "al_rr_guzma")
check(type(b).__name__ == "DoubleBattleState" and "Guzma" in str(getattr(b, "partner_name", "")) and sorted(t) == [20, 22],
      f"two grunts, Guzma beside you ({t})")
for room, flag, sun, moon in (("a6", "al_rr_archie", 382, 382), ("b5", "al_rr_maxie", 383, 383), ("c5", "al_rr_cyrus", 483, 484),
                              ("d5", "al_rr_lysandre", 716, 717), ("bedroom", "al_rr_ghetsis", 644, 643), ("giovanni", "al_rr_done", 150, 150)):
    ev = _evs(R[room]["people"], flag)
    ts = {(SUN in e["condition"]) or not any(SUN in c for c in e["condition"]): e["event"]["battle"]["team"][-1] for e in ev}
    check(ts.get(True) == sun and ts.get(False, moon) == moon, f"{flag}: the side's legend ({ts})")
gv = _evs(R["giovanni"]["people"], "al_rr_done")
check(all(e["event"]["battle"]["held"][-1] in ("MEWTWONITE_X", "MEWTWONITE_Y") for e in gv)
      and {e["event"]["battle"]["held"][-1] for e in gv} == {"MEWTWONITE_X", "MEWTWONITE_Y"}, "Giovanni's Mega Mewtwo X (Sun) / Y (Moon)")
_cy = _evs(R["c5"]["people"], "al_rr_cyrus")
check(all(e["event"].get("gift_item") == {"GALACTIC_KEY": 1} for e in _cy), "Cyrus hands over the Galactic Key")
_gr = [c for r in R.values() for c in _opts_of(r.get("people") or []) if str((c.get("event") or {}).get("flag", "")).startswith("al_rr_g")]
check(len(_gr) >= 20, f"the wings' grunts ({len(_gr)})")

print("3) the gates")
_hb = {tuple(b["until"]["condition"]) for b in R["hall"].get("barred", [])}
check(("al_rr_guzma",) in _hb and ("al_rr_archie", "al_rr_maxie") in _hb, f"the southern wings after Guzma, the northern after Archie and Maxie ({_hb})")
check(any(b["until"]["condition"] == ["al_rr_ghetsis"] for b in R["bedroom"].get("barred", [])), "the mirror's panel to the heart: after Ghetsis")
check(all(any(b["until"]["condition"] == [f] for b in R[r].get("barred", [])) for r, f in
          (("a6", "al_rr_archie"), ("b5", "al_rr_maxie"), ("c5", "al_rr_cyrus"), ("d5", "al_rr_lysandre"))),
      "each leader's warp panel home, lit once they're beaten")
check(any(b["until"]["condition"] == ["al_rr_faba2"] for b in C.get("barred", [])), "the castle's door: past Faba")

print("4) walking it: every room a floor, the wings joined room to room")
story.story_flags.update({"beat_alola_champion": True, "al_rr_start": True})
_d = next((x, y) for y, r in enumerate(C["art"]) for x, c in enumerate(r) if c == "e")
st = walked("ROCKET_CASTLE", _d)
_art = st.run.recipe.get("art") or {}
_rf = _art.get("room_floors") or {}
check(set(_rf) == _want, f"all {len(_want)} rooms are floors ({len(_rf)})")
_fl = _art.get("floors") or []
_chain_ok = True
for w, n in (("a", 7), ("b", 6), ("c", 6), ("d", 6)):
    for i in range(n - 1):
        a, b_ = _rf.get(w + str(i)), _rf.get(w + str(i + 1))
        if a is None or b_ is None:
            _chain_ok = False
            continue
        on = any(v[0] == b_ for v in (_fl[a].get("links") or {}).values()) or any(v[0] == a for v in (_fl[b_].get("links") or {}).values())
        _chain_ok = _chain_ok and on
check(_chain_ok, "each wing: room to room by its pads (or the file's own door)")
check(any(v[0] == _rf["giovanni"] for v in (_fl[_rf["bedroom"]].get("links") or {}).values()), "the bedroom's mirror panel to the heart")
st.draw(); pygame.image.save(pygame.display.get_surface(), f"{S}/alola_b15_01_court.png")
st = walked("ROCKET_CASTLE", tuple(next((x, y) for y, r in enumerate(R["hall"]["art"]) for x, c in enumerate(r) if c == ".")), floor=_rf["hall"])
st.draw(); pygame.image.save(pygame.display.get_surface(), f"{S}/alola_b15_02_hall.png")

print("5) every place draws live")
from src.dungeon import live3d as _l3
for _k, _m in [("ROCKET_CASTLE", C)] + [("ROCKET_CASTLE/" + r, v) for r, v in R.items()]:
    _p = (_m.get("roofs") or {}).get("_picture") or {}
    _sc = _l3.scene_of(g, _p.get("f"), _p.get("at"))
    _h = _sc.holes([(x, y) for y, r in enumerate(_m["art"]) for x, c in enumerate(r) if c in '.",s1']) if _sc else ["no scene"]
    check(not _h, f"{_k}: its scene covers every walked tile ({_h[:4]})")

print(f"\n##### {len(fails)} failures")
