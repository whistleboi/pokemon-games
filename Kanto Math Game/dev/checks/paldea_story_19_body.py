# Paldea's walked story, part 19 (12-09): batch 11, the post-game. First the seas: Jordan's "coastal ring" - every unowned
# water tile within 300 m of the coast and the islands, in twelve pieces (East 1-2, North 1-4, West 1-2, South 1-4),
# joined to each other and to the coast's maps by sea (surf ways out, each with its partner tile) and on land where a beach
# runs on. From part 18's save (Paldea done: beat_paldea_champion).
# Maps: dev/builders/town_maps/paldea.py ("Batch 11"); helpers: dev/checks/paldea_b8_lib.py, paldea_b9_lib.py.
# Glue after harness_head.py:  bash dev/checks/run.sh paldea_story_19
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


print("65) the seas: twelve sea maps round Paldea, joined by water to each other and the coast, swum as one ring")
check(all(k in _tm for k in SEAS), "the twelve sea maps built")
for k in SEAS:
    a = SP.get(k) or {}
    sea = _tm[k].get("surf_exits") or []
    bad = [c for c in sea if not tiles_of(k, c) or any("%d,%d" % t not in (_tm[k].get("edge_to") or {}) for t in tiles_of(k, c))]
    menu = {o.get("target_area") for o in a.get("route_menu") or [] if o.get("action") == "EXIT"}
    back = [_tm[k]["exits"][c] for c in sea if k not in {v for v in _tm[_tm[k]["exits"][c]]["exits"].values()}]
    check(a.get("area_type") == "wild_route" and a.get("battle_type") == "water" and a.get("level")
          and "PALDEAN_SEA" in str(a.get("surf_pool_percentages")) and sea and not bad and not back
          and {_tm[k]["exits"][c] for c in sea} <= menu,
          f"{k[7:]}: {a.get('route_name')} Lv{a.get('level')}, sea ways out {sea} to "
          f"{sorted({_tm[k]['exits'][c][7:] for c in sea})}, each with its partner and its way back {bad or ''}{back or ''}")
ring = sea_reach("PALDEA_SOUTH_SEA_3")
check(all(len(ring[k]) > 1000 for k in SEAS), f"the whole ring swum from off Cabo Poco: {[len(ring[k]) for k in SEAS]}")
coast = {v for k in SEAS for c, v in _tm[k]["exits"].items() if c in (_tm[k].get("surf_exits") or ()) and v not in SEAS}
check(len(coast) >= 15 and all(any(v in SEAS for c, v in _tm[m]["exits"].items() if c in (_tm[m].get("surf_exits") or ()))
                               for m in coast), f"{len(coast)} coast maps with a sea way out of their own: {sorted(c[7:] for c in coast)}")
check(any(o.get("target_area") == "PALDEA_SOUTH_SEA_3" for o in SP["CABO_POCO"].get("travel_options") or []),
      "Cabo Poco's beach onto the South Sea")
from src.states.overworld.dungeon import recipe_for as _recipe
_r = _recipe(g, "PALDEA_SOUTH_SEA_3")
check(set(_tm["PALDEA_SOUTH_SEA_3"]["surf_exits"]) <= set(((_r.get("art") or {}).get("surf_exits")) or ()),
      "the game walks South Sea 3 with its sea letters as surf ways out")
_S3 = "PALDEA_SOUTH_SEA_3"
_w = next(c for c in _tm[_S3]["surf_exits"] if _tm[_S3]["exits"][c] == "PALDEA_SOUTH_SEA_2")
_wt = tiles_of(_S3, _w)
_by = next(((x + dx, y + dy) for x, y in _wt for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
            if 0 <= y + dy < len(_tm[_S3]["art"]) and 0 <= x + dx < len(_tm[_S3]["art"][0]) and _tm[_S3]["art"][y + dy][x + dx] == "o"), _wt[0])
st = walked(_S3, _by)   # (a route: walked as the game does, a DungeonState)
check(getattr(st, "area_key", None) == _S3 and hasattr(st, "run")
      and "PALDEA_SOUTH_SEA_2" in set(st.run.floor.exits.values()), f"South Sea 3 walks as a route, its way on to South Sea 2 ({type(st).__name__})")
check(left_to(st, "PALDEA_SOUTH_SEA_2")[0] == "PALDEA_SOUTH_SEA_2", f"and swims on into South Sea 2 ({getattr(g.current_state, 'area_key', None)})")
shot("p46_south_sea")
lap("the seas")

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


for _k, _area in COURTS.items():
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

print("67) the Academy Ace Tournament: Nemona on the front steps; Arven, Jacq, Dendra, Geeta in a row; then the front desk")
AC = "PALDEA_ACADEMY"
k = talk_event(AC, "paldea_ace_done", at=(47, 96))
check(flags.get("pd_ace_told") and "tournament" in heard().lower(), f"Nemona tells you of the tournament ({k}) {said[:1]}")
st = town(AC, (47, 96)); settle(30)
nk = next((p for p, o in st.people.items() for c in _opts(o) if isinstance(c, dict) and (c.get("event") or {}).get("first")), None)
check(nk is not None, "Nemona starts the first tournament")
from src.world import paldea_ace as _ace
if nk is not None:
    st = town(AC, beside(st, nk)); settle(30)
    said.clear(); st._talk(nk); settle(60)
    for _i, _who in enumerate(PG["first"]):
        heal()
        fight_ids(_ace.entry(g, _who)["team"], f"round {_i + 1}: {PG['trainers'][_who]['name']}", n=1500)
check(flags.get("pd_ace_won") and not flags.get("pd_ace_run"), f"the first tournament won ({flags.get('pd_ace_wins')} wins) {said[-2:]}")
_hall = _tm[AC]["rooms"]["entrance"]
_desk = [c for o in _hall["people"] for c in (o if isinstance(o, list) else [o])
         if isinstance(c, dict) and (c.get("event") or {}).get("desk") and (c.get("event") or {}).get("world") == "paldea_ace"]
check(_desk, "the Entrance Hall's front desk enters you again")
_runs = [_ace.draw(g) for _ in range(40)]
check(all(len(r) == 4 and len(set(r)) == 4 and set(r[:3]) <= set(PG["early"]) and r[3] in PG["final"] for r in _runs)
      and {r[3] for r in _runs} == set(PG["final"]), "a later tournament: three of the students and teachers, then a final from"
      " Nemona, Geeta, Hassel or Clavell")
check(all(_ace.entry(g, w)["team"] for w in PG["trainers"]) and
      _ace.entry(g, "nemona")["team"][-1] in (908, 911, 914), f"every entrant's team; Nemona's by your partner ({_ace.entry(g, 'nemona')['team'][-1]})")
lap("the tournament")

import os as _os
print("68) the Ruin stakes and shrines: eight stakes of a colour round each shrine; all out, its chains fall; inside, a Treasure of Ruin at Lv60")
RUIN = (("se", "PALDEA_AREA_ONE_EAST", "Wo-Chien", 1001, "purple"), ("sw", "PALDEA_WEST_ONE_NORTH", "Chien-Pao", 1002, "yellow"),
        ("nw", "PALDEA_SOCARRAT_TRAIL", "Ting-Lu", 1003, "green"), ("ne", "PALDEA_NORTH_TWO", "Chi-Yu", 1004, "blue"))
VF = {sk: "pd_ruin_" + nm.lower().replace("-", "") for sk, _a, nm, _p, _c in RUIN}


def stakes_of(sk):
    """{flag: (map, picture)} - the stakes of one shrine, on whatever maps they stand."""
    out = {}
    for a, m in _tm.items():
        if not a.startswith("PALDEA_"):
            continue
        for o in m.get("people") or []:
            for c in _opts([o]) if not isinstance(o, list) else o:
                if isinstance(c, dict) and c.get("text") == "Stake" and str(c.get("flag_condition", "")).startswith("not pd_stake_" + sk):
                    out[c["flag_condition"][4:]] = (a, c.get("_look"))
    return out


def shown_opt(st, pred):
    """(spot, option) of the first option on the map that pred likes - and whether it's shown now."""
    for k, o in st.people.items():
        for c in _opts([o]) if "any" not in o else o["any"]:
            if isinstance(c, dict) and pred(c):
                return k, c, st._shown(c)
    return None, None, False


SHRINE_AT = {sk: next((a for a, m in _tm.items() if a.startswith("PALDEA_") and "shrine_" + sk in (m.get("rooms") or {})), None)
             for sk, *_r in RUIN}
check(all(SHRINE_AT.values()), f"the four shrines' maps: {SHRINE_AT}")
RUIN = tuple((sk, SHRINE_AT[sk] or a, nm, pid, col) for sk, a, nm, pid, col in RUIN)
for sk, area, nm, pid, col in RUIN:
    STK = stakes_of(sk)
    check(len(STK) == 8 and all(lk == "img:tiles/paldea/stake_%s.png" % col for _a, lk in STK.values())
          and _os.path.exists("assets/graphics/tiles/paldea/stake_%s.png" % col),
          f"{nm}: eight {col} stakes on {sorted({a[7:] for a, _l in STK.values()})}")
    rk = "shrine_" + sk
    rm = (_tm[area].get("rooms") or {}).get(rk)
    door = next((tuple(map(int, t.split(","))) for t, r in (_tm[area].get("inside") or {}).items() if r == rk), None)
    bar = next((b for b in _tm[area].get("barred") or [] if door and [door[0], door[1]] in b.get("tiles", [])), None)
    leg = [c for o in (rm or {}).get("people", []) for c in (o if isinstance(o, list) else [o])
           if isinstance(c, dict) and (c.get("event") or {}).get("legend")]
    check(rm and door and bar and sorted(bar["until"]["condition"]) == sorted(STK) and rm.get("theme") == "cave"
          and leg and leg[0]["event"]["legend"] == {"id": pid, "name": nm, "level": 60, "victory_flag": VF[sk]},
          f"{nm}: the shrine's door ({door}) shut till its stakes are out; inside, {nm} Lv60 ({rm and rm.get('title')})")

# Grasswither (Wo-Chien) played through: every stake pulled, the cry, the door, the battle - beaten, back next day, caught
sk, area, nm, pid, col = RUIN[0]
STK = stakes_of(sk)
st = town(area, open_tile(area)); settle(20)
_d = next(tuple(map(int, t.split(","))) for t, r in _tm[area]["inside"].items() if r == "shrine_se")
check(_d in st.barred, "Grasswither's door: shut at first")
st.player = beside(st, _d); settle(10); shot("p19_grasswither_door")
said.clear(); st._go_to_door = None
_pulled = 0
for f, (a, _lk) in sorted(STK.items(), key=lambda kv: kv[1][0]):
    if getattr(g.current_state, "area_key", None) != a:
        town(a, open_tile(a)); settle(10)
    st = g.current_state
    k, c, on = shown_opt(st, lambda c, f=f: c.get("flag_condition") == "not " + f)
    if k is None or not on:
        continue
    st.player = beside(st, k); st._talk(k); settle(30)
    _pulled += bool(flags.get(f))
    settle(30)
check(_pulled == 8 and all(flags.get(f) for f in STK), f"all eight purple stakes pulled ({_pulled}) {said[-1:]}")
for _ in range(3):
    if flags.get("pd_ruin_open_se"):
        break
    go(0, 1); go(0, -1); settle(60)
check(flags.get("pd_ruin_open_se") and "cry" in heard(), f"a cry from far off: the chains fall {said[-2:]}")
st = town(area, beside(town(area, open_tile(area)), _d)); settle(20)
check(_d not in st.barred, "Grasswither's door opens")
st = town(area, (5, 7), room="shrine_se"); settle(20)
k, c, on = shown_opt(st, lambda c: (c.get("event") or {}).get("legend"))
check(on, f"Wo-Chien waits in the shrine ({type(st).__name__} {getattr(st, 'room', None)})")
shot("p19_grasswither_shrine")
if k is not None:
    st.player = beside(st, k); said.clear(); st._talk(k)
    cur = until(BATTLES + ("WildBattleState",), 600)
    b = getattr(cur, "next_state", None) or cur
    _o = getattr(b, "opponent_pokemon", None)
    check(type(b).__name__ == "WildBattleState" and _o is not None and int(_o.id) == pid and int(_o.level) == 60
          and b.victory_flag == VF[sk], f"a wild battle with Wo-Chien Lv60 ({type(b).__name__} {_o and (_o.id, _o.level)})")
    if type(b).__name__ == "WildBattleState":
        b._record_boss_win()   # (beaten, not caught)
        b.player_won = True; b.exit_battle(); settle(300)
    check(flags.get(VF[sk]) and flags.get("legend_rematch_" + VF[sk]), "beaten, not caught: it's back another day")
    st = town(area, (5, 7), room="shrine_se"); settle(20)
    k, c, on = shown_opt(st, lambda c: (c.get("event") or {}).get("legend"))
    _q = shown_opt(st, lambda c: c.get("text") == "Shrine")
    check(not on and _q[2], "today the shrine is quiet")
    flags["legend_rematch_" + VF[sk]] = flags["legend_rematch_" + VF[sk]] - 1   # (the next day)
    st = town(area, (5, 7), room="shrine_se"); settle(20)
    k, c, on = shown_opt(st, lambda c: (c.get("event") or {}).get("legend"))
    check(on, "the next day, Wo-Chien is back")
    flags.pop("legend_rematch_" + VF[sk], None)   # (caught: the battle's catch takes its rematch away - battle.py)
for f in VF.values():   # (the other three caught as well)
    flags[f] = True
    flags.pop("legend_rematch_" + f, None)
st = town(area, (5, 7), room="shrine_se"); settle(20)
for _ in range(3):
    if flags.get("pd_ruin_legends_caught"):
        break
    go(0, -1); go(0, 1); settle(60)
check(flags.get("pd_ruin_legends_caught"), f"all four caught: The Ruin Legendaries done (pd_ruin_legends_caught) {said[-1:]}")
lap("the stakes and shrines")
gs_write_save(19)
if not GS_MAKING:
    print(f"##### {len(fails)} failures")
