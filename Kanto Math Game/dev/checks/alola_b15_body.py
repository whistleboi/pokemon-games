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
_tm = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
_sp = json.load(open("assets/data/alola_area_data.json", encoding="utf-8"))["STORY_PROGRESSION"]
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
_want |= {"bs%d" % z for z in (352, 353, 354, 355, 357, 358, 359, 360, 361, 362, 363, 364, 365, 366)}   # (12-01 after closing: the West Wing's side rooms, the builder's alola_open.py)
check(set(R) == _want, f"the courtyard walked, the castle's rooms from Ultra Moon's zones ({len(R)} rooms)")
check(not _sp["ROCKET_CASTLE"]["trainer_pool"], "the old menu's trainers gone: everyone stands in the castle")

_back = [c for p in _tm["AETHER_PARADISE"]["people"] for c in (p if isinstance(p, list) else [p])
         if (c.get("event") or {}).get("travel") == "ROCKET_CASTLE"]
check(len(_back) == 1 and _back[0]["condition"] == ["al_rr_start", "not:al_rr_done"] and not _back[0]["event"].get("flag"),
      "left the castle early: Lillie on Aether's docks takes you back, as often as you need")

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

# (12-06, Checks' review: the live-scene test is one loop over every Alola place in alola_pilot section 1)



# (12-06, Checks' review: folded in from alola_open, the after-close cards' suite, now gone - each place's checks
#  in the suite that owns it)
def _fold_a2_castle():
    import json
    import pygame
    T = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
    FIG = json.load(open("assets/data/dungeon_sprites.json", encoding="utf-8"))["figures"]


    def opts(m):
        for o in m.get("people") or []:
            for c in (o if isinstance(o, list) else [o]):
                if isinstance(c, dict):
                    yield c


    def gifts(m):
        return [k for o in opts(m) for k in ((o.get("event") or {}).get("gift_item") or {})]
    print("A2) Rainbow Rocket's castle")
    rc = T["ROCKET_CASTLE"]["rooms"]
    side = [k for k in rc if k.startswith("bs")]
    got = sorted(k for r in side for k in gifts(rc[r]))
    check(all(i in got for i in ("IRON_BALL", "GUARD_SPEC", "MAX_POTION", "RARE_CANDY", "REVIVE")), f"their items: {got}")
    elec = [r for r in rc if any("al_rr_electrode" in json.dumps(o.get("event") or {}) for o in opts(rc[r]))]
    check(sorted(elec) == ["a4", "bs353", "bs363"], f"three Electrode posing as items ({elec})")


    def linked(frm, to):
        return any(v[0] == to for v in (rc[frm].get("links") or {}).values())


    check(all(linked(k, v[0]) for k in side for v in rc[k]["links"].values()), "every side room's panels lead somewhere real")
    check(all(any(v[0] == "b1" or v[0].startswith("bs") or v[0] in ("b2", "b3") for v in rc[k]["links"].values()) for k in side),
          "every side room has a panel back")
    for rk in ("a1", "a2", "a3"):
        b = [x for x in rc[rk].get("barred") or [] if x["tiles"] == [[9, 3]]]
        check(len(b) == 1 and sum(1 for o in opts(rc[rk]) if "memory_panel" in json.dumps(o)) == 4,
              f"{rk}: four panels, the way on shut till the run is done")
    check(all(sum(r.count(c) for r in rc[k]["art"] for c in "3456") >= 9 for k in ("c1", "c2", "c3", "c4")),
          "the Northwest Wing's spin tiles")
    check(all(len(rc[k].get("scenes") or []) == 2 and len(rc[k].get("moves") or {}) == 2 for k in ("d1", "d2", "d3", "d4")),
          "the Northeast Wing's Meowth statues: two a room, each with its gaze")
    _rr = {w: FIG.get("ROCKET_CASTLE:" + w, {}).get("sheet") for w in ("Team Plasma Ghetsis", "Team Rainbow Rocket Giovanni", "Team Aqua Archie",
                                                                        "Team Magma Maxie", "Team Galactic Cyrus", "Team Flare Lysandre")}
    check(all(str(v).startswith("g5_rr_") for v in _rr.values()), f"Rainbow Rocket's bosses walk as Jordan's Gemini sheets (12-09) {_rr}")

    ent = T["AETHER_PARADISE"]["rooms"]["entrance"]
    jan = next((o for o in opts(ent) if o.get("text") == "Janitor" and (o.get("event") or {}).get("janitor_items")), None)
    check(jan is not None and len(jan["event"]["janitor_items"]["items"]) >= 17, "the Janitor outside the mansion keeps the castle's missed items")
    lus = [o for o in opts(T["AETHER_PARADISE"]["rooms"]["mansion_room"]) if (o.get("event") or {}).get("flag") == "al_rr_lusamine"]
    check(lus and lus[0]["event"]["battle"]["levels"] == [68] * 5, "Lusamine battles you after the castle (Lv. 68)")
    print("A2) the memory panels and statues, played")
    from src.world import alola_side


    class _S:
        pass


    st = _S(); st.game = g
    said = []
    show = lambda ls: said.append(list(ls))   # noqa: E731
    f = story.story_flags
    alola_side.event(st, {"memory": {"key": "t_mem", "n": 4, "flag": "t_mem_done"}}, [], show)
    run = list(f["t_mem"])
    check(len(run) == 4, f"the button lights a run of four ({run})")
    wrong = next(c for c in alola_side.MEMORY_COLOURS if c != run[0])
    alola_side.event(st, {"memory_panel": {"key": "t_mem", "colour": wrong, "flag": "t_mem_done"}}, [], show)
    check(not f.get("t_mem") and not f.get("t_mem_done"), "a wrong panel starts it over")
    alola_side.event(st, {"memory": {"key": "t_mem", "n": 4, "flag": "t_mem_done"}}, [], show)
    for c in list(f["t_mem"]):
        alola_side.event(st, {"memory_panel": {"key": "t_mem", "colour": c, "flag": "t_mem_done"}}, [], show)
    check(f.get("t_mem_done") is True, "the right order opens the way")
    _its = jan["event"]["janitor_items"]["items"]
    f[_its[0][0]] = True
    _bag0 = dict(story.inventory)
    alola_side.event(st, {"janitor_items": {"items": _its[:3]}}, [], show)
    check(all(f.get(x[0]) for x in _its[:3]) and sum(story.inventory.values()) == sum(_bag0.values()) + 2,
          "he gives only the ones you missed")
    for x in _its[:3]:
        f.pop(x[0], None)
    for _k, _v in list(story.inventory.items()):
        if _bag0.get(_k, 0) != _v:
            story.inventory[_k] = _bag0.get(_k, 0)

    from src.dungeon import npc


    class _H:
        def npc_flagged(self, n):
            return bool(f.get(n))

        def npc_open(self, t):
            return 0 <= t[0] < 10 and 0 <= t[1] < 10

        def npc_player(self):
            return (2, 5)


    mo = npc.Motion((5, 5), {"m": "face", "d": "l", "s": 8, "turn": {"t_st_1": "u", "t_st_2": "r", "t_st_3": "d"}})
    h = _H()
    check(npc.sees(mo, (2, 5), h.npc_open, reach=8), "a statue looking your way sees you")
    alola_side.event(st, {"statue_turn": {"key": "t_st"}}, [], show)
    sc = npc.Scenes([{"who": "x", "trigger": "sight", "every": True}], h)
    h.npc_person = lambda w: mo
    h.npc_shown = lambda s: True
    sc.pending = lambda s: True
    sc.start = lambda s, m: None
    sc.check()
    check(mo.facing == (0, -1) and not npc.sees(mo, (2, 5), h.npc_open, reach=8), "its button turns it: now it looks up")
    for k in ("t_mem", "t_mem_at", "t_mem_done", "t_st", "t_st_1", "t_st_2", "t_st_3"):
        f.pop(k, None)



_fold_a2_castle()

print(f"\n##### {len(fails)} failures")
