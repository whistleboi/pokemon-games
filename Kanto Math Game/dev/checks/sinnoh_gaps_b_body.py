# Sinnoh's canon gaps, part B (12-14: sinnoh_gaps neared 90 s alone; new gap batches go here). ROADMAP_SINNOH.md "Canon gaps".
#   bash dev/checks/run.sh sinnoh_gaps_b
from src.states.overworld import PlayState

fails = 0
g.dungeon_routes = True
g.walk_towns = True


def check(c, m):
    global fails
    print(("   ok  " if c else "   FAIL ") + m)
    fails += 0 if c else 1


def route(area, came, flags):
    story.story_flags.clear(); story.story_flags.update(flags)
    story.story_flags["received_starter_sinnoh"] = True
    story.current_area_key, story.last_area_key = area, came
    story.player_team = [mk(387)]
    story.player_team[0].level = 60
    p = PlayState(g); g.states["play"] = p; g.change_state(p)
    for _ in range(3):
        p.update(); p.draw()
    return p


_TMJ = __import__("json").load(open("assets/data/town_maps.json", encoding="utf-8"))
_SAD = __import__("json").load(open("assets/data/sinnoh_area_data.json", encoding="utf-8"))
_sv = dict(story.story_flags)

# ---- the Manaphy Egg (12-14, Jordan's pick: Pokemon Ranger's "Recover the Precious Egg!" in Eterna Forest, in place of the
# old SEA TEMPLE button and its Manaphy battle)
_ch = "sinnoh_egg_chase"
_G = [f"sinnoh_egg_g{i}" for i in range(1, 8)]


def _who(p, name):
    return [m for m in p.run.floor.movers if m.kind == "figure" and m.payload.get("text") == name]


_r0 = route("ETERNA_FOREST", "SINNOH_ROUTE_205", {})
_before = len(_who(_r0, "Pokemon Ranger")) + len(_who(_r0, "Galactic Grunt"))
r = route("ETERNA_FOREST", "SINNOH_ROUTE_205", {"beat_sinnoh_champion": True})
_rg = _who(r, "Pokemon Ranger")
_said = []
r.say = lambda lines, then=None: (_said.extend(lines), then and then())
if _rg:
    r._use_figure(_rg[0])
check(_before == 0 and len(_rg) == 1 and story.story_flags.get(_ch) and any("Egg" in s for s in _said),
      f"Eterna Forest: after the Hall of Fame a Ranger by the south way in says Team Galactic's leftovers took the Egg ({_before}, {len(_rg)}, {_said[:1]})")
r = route("ETERNA_FOREST", "SINNOH_ROUTE_205", {"beat_sinnoh_champion": True, _ch: True})
_gr = _who(r, "Galactic Grunt")
_gv = _who(r, "Graveler")
_teams = []
for m in _gr:
    r._use_figure(m)
    st = g.current_state
    _teams.append((type(st).__name__, [m.id for m in getattr(getattr(st, 'next_state', st), 'opponent_team', None) or []]))
    g.change_state(r)
check(len(_gr) == 7 and len(_gv) == 2 and all(t[0] == "TrainerIntroState" and len(t[1]) == 2 for t in _teams) and [186, 75] in [t[1] for t in _teams],
      f"seven grunts stand along the way to Eterna, each a battle (Ranger's Politoed and Graveler among them); two Graveler sit in a narrow pass ({_teams})")
_fl = {"beat_sinnoh_champion": True, _ch: True, **{f: True for f in _G}}
r = route("ETERNA_FOREST", "SINNOH_ROUTE_205", _fl)
_ps = _who(r, "Parasect")
_gone = (len(_who(r, "Graveler")), len(_who(r, "Galactic Grunt")))
r.say = lambda lines, then=None: then and then()
if _ps:
    r._use_figure(_ps[0])
    for _ in range(30):
        g.current_state.update(); g.current_state.draw()
_st = g.current_state
_op = getattr(_st, "opponent_pokemon", None)
check(len(_ps) == 1 and _gone == (0, 0) and "Wild" in type(_st).__name__ and _op and (_op.id, _op.level) == (47, 50)
      and story.story_flags.get("sinnoh_egg_parasect"),
      f"with the grunts beaten their Graveler roll away, and the dug-up Parasect jumps out: a wild Lv 50 battle ({len(_ps)}, {_gone}, {type(_st).__name__}, {_op and (_op.id, _op.level)})")
r = route("ETERNA_FOREST", "SINNOH_ROUTE_205", dict(_fl, sinnoh_egg_parasect=True))
_last = _who(r, "Galactic Grunt")
_lt = None
if _last:
    r._use_figure(_last[0])
    _lt = [m.id for m in getattr(getattr(g.current_state, 'next_state', g.current_state), 'opponent_team', None) or []]
r = route("ETERNA_FOREST", "SINNOH_ROUTE_205", dict(_fl, sinnoh_egg_parasect=True, sinnoh_egg_last=True))
_rg = _who(r, "Pokemon Ranger")
_said = []
r.say = lambda lines, then=None: (_said.extend(lines), then and then())
if _rg:
    r._use_figure(_rg[0])
    for _ in range(10):
        g.current_state.update(); g.current_state.draw()
_eggs = [(m.id, bool(getattr(m, "is_egg", False))) for m in story.player_team[1:]]
check(len(_last) == 1 and _lt == [3, 123, 123] and len(_rg) == 1 and _eggs == [(490, True)] and story.story_flags.get("sinnoh_got_manaphy_egg"),
      f"then the last grunt by the Eterna exit (Venusaur and two Scyther, as Ranger's), and the Ranger hands you the Manaphy Egg ({_lt}, {_eggs})")
_m223 = [o.get("text") for o in _SAD["STORY_PROGRESSION"]["SINNOH_ROUTE_223"]["route_menu"]]
check("SEA TEMPLE" not in _m223 and "SEA_TEMPLE" not in _SAD["STORY_PROGRESSION"] and "SEA_TEMPLE" not in g.loader.area_data["STORY_PROGRESSION"],
      "Route 223's SEA TEMPLE button and the Manaphy battle are gone (the Egg comes from the forest now)")

# ---- G7 part 4 (12-14): traps, as Platinum's (src/world/traps.py) - the 8 trap vendors, setting your own, the day's buried ones
from src.world import traps as _trp, spheres as _sph4, underground as _ug4
_ua = _TMJ["GRAND_UNDERGROUND"]["art"]
_tv = [p for p in _TMJ["GRAND_UNDERGROUND"]["people"] if (p.get("event") or {}).get("trap_vendor") is not None]
_tvs = sorted((x, y) for y, row in enumerate(_ua) for x, c in enumerate(row) if c == "N")
_st = [_trp.stock(i) for i in range(8)]
_ok_stock = all(len({k for k, _c, _s in st}) == 4 and all(_trp.PRICES[k][0] == c and _trp.PRICES[k][1] <= s < _trp.PRICES[k][2] for k, c, s in st)
                for st in _st) and _st == [_trp.stock(i) for i in range(8)] and _trp.stock(0, 1) != _trp.stock(0, 2)
check(len(_tv) == 8 and {p["event"]["trap_vendor"] for p in _tv} == set(range(8)) and set(_trp.TRAP_VENDORS) <= set(_tvs) and _ok_stock,
      f"eight trap vendors at Platinum's spots; each sells 4 traps a day (the Digger Drill's slot left out with the bases), priced in trap_prices.c's colour and size ({_st[0]})")
r = route("GRAND_UNDERGROUND", "ETERNA_CITY", {})
story.story_flags[_sph4.POUCH] = [["BLUE", 2], ["BLUE", 20], ["RED", 30], ["PRISM", 15]]
_k, _c, _s = next(o for o in _st[0])
_pay = _trp.payers(story, _c, _s)
_b1 = _trp.buy(story, _k, _pay[0][0]) if _pay else None
_left = len(_sph4.pouch(story))
_trp.bag(story).append("HURL_UP")
_sl = _trp.sell(story, len(_trp.bag(story)) - 1)
check(_pay and _b1 and _trp.bag(story) == [_k] and _left == 3 and ["BLUE", 6] in _sph4.pouch(story),
      f"buy a trap with a big enough sphere of its colour; sell one back for a sphere of its colour, half its price ({_b1}, {_sl})")
_px, _py = r.run.player
r.facing = next((dx, dy) for dx, dy in ((0, -1), (1, 0), (-1, 0), (0, 1)) if _ua[_py + dy][_px + dx] == ".")
_t4 = (_px + r.facing[0], _py + r.facing[1])
_lab = _ug4.act(r)[0]
_set = _trp.set_trap(story, _t4, 0)
_lab2 = _ug4.act(r)[0]
_tb = _ug4.act(r)[1]
_said4 = []
r.say = lambda lines, then=None: _said4.extend(lines)
_tb()
_back = list(_trp.bag(story))
for i in range(17):
    _trp.bag(story).append("SMOKE")
    _trp.set_trap(story, (i, 0), len(_trp.bag(story)) - 1)
check(_lab == "BURY" and "set" in _set[0] and _lab2 == "TAKE TRAP" and _back == [_k] and not _trp.mine_at(story, _t4)
      and len(_trp.placed(story)) == 16 and _trp.placed(story)[0][0] == "1,0",
      f"BURY sets a trap of yours on the tile ahead; TAKE TRAP picks it back up; 16 set at most, the first one pushed out ({_set}, {_said4})")
del r.say
story.story_flags[_trp.PLACED] = []


def _go(p, dx, dy):
    for _ in range(30):
        if p._ready():
            break
        p.update(); p.draw()
    p.step(dx, dy)


_lab, _size = _ug4._nets(_ua)
_sp = _trp.spawned(_ug4.UG, _ua, lambda t: _size.get(_lab.get(t), 0) >= 1000)
_tr = next(((t, k) for t, k in sorted(_sp.items()) for dx, dy in ((1, 0),) if _ua[t[1]][t[0] - 1] == "."), None)
_trp.sprung(story).clear()
_said4 = []
r.say = lambda lines, then=None: _said4.extend(lines)
r._ug_trap = None
r.run.player = (_tr[0][0] - 1, _tr[0][1])
_go(r, 1, 0)
_first = (list(_said4), r.run.player)
r._ug_trap = None
r.run.player = (_tr[0][0] - 1, _tr[0][1])
_said4.clear()
_go(r, 1, 0)
check(len(_sp) == 24 and all(_size[_lab[t]] >= 1000 for t in _sp) and _tr and _first[0] and _trp.name(_tr[1]) in _first[0][0]
      and not _said4 and [_tr[0][0], _tr[0][1]] in _trp.sprung(story),
      f"each day 24 traps lie buried in the tunnels; step on one and it springs, once ({_tr}, {_first[0][:1]})")
# the effects: a move trap slides you up to 27 tiles (to the wall), a hurl trap 45; a hole holds you 8 steps; reverse turns them
_x0 = r.run.player
_trp.spring(r, "MOVE_RIGHT")
_mv = r.run.player[0] - _x0[0]
_wall = not r.run.floor.walkable(r.run.player[0] + 1, r.run.player[1])
r.run.player = _x0
_trp.spring(r, "HURL_RIGHT")
_hl = r.run.player[0] - _x0[0]
r.run.player = _x0
_trp.spring(r, "HOLE")
_held = []
r.flash = lambda text, frames=90: None
for _ in range(9):
    _p0 = r.run.player
    _go(r, -1, 0) if r.run.floor.walkable(_p0[0] - 1, _p0[1]) else _go(r, 1, 0)
    _held.append(r.run.player != _p0)
_trp.spring(r, "REVERSE")
_p0 = r.run.player
_d = (-1, 0) if r.run.floor.walkable(_p0[0] + 1, _p0[1]) else (1, 0)
_go(r, *_d)
_rev = (r.run.player[0] - _p0[0]) == -_d[0]
del r.say, r.flash
r._ug_trap = None
check(0 < _mv <= 27 and (_mv == 27 or _wall) and _mv <= _hl <= 45 and _held == [False] * 8 + [True] and _rev,
      f"a Move Trap slides you up to 27 steps (stopped by a wall), a Hurl Trap 45; a Hole Trap holds you 8 steps; a Reverse Trap turns your steps round ({_mv}, {_hl}, {_held})")

# ---- G7 part 5 (12-14): the touch radar, the day's floor spheres and traps dug up, vendor talks toward Spiritomb
r = route("GRAND_UNDERGROUND", "ETERNA_CITY", {})
r._ug_trap = None
_tr5, _sp5 = _ug4._hidden(r)
_ts = next(t for t in sorted(_sp5) if _ua[t[1] - 1][t[0]] == ".")
_tt = next(t for t in sorted(_tr5) if _ua[t[1] - 1][t[0]] == "." and t not in _sp5)
_said5 = []
r.say = lambda lines, then=None: _said5.extend(lines)
r.flash = lambda text, frames=90: _said5.append(text)
r.run.player, r.facing = (_ts[0], _ts[1] - 1), (0, 1)
_a1 = _ug4.act(r)
_a1[1]()
_got_s = _sp5[_ts] in _sph4.pouch(story) and not _ug4.hidden_at(r, _ts)[1]
r.run.player = (_tt[0], _tt[1] - 1)
_a2 = _ug4.act(r)
_a2[1]()
_got_t = _tr5[_tt] in _trp.bag(story) and not _ug4.hidden_at(r, _tt)[0]
check(len(_sp5) == 16 and all(_size[_lab[t]] >= 1000 for t in _sp5) and _a1[0] == "DIG UP" and _got_s and _a2[0] == "DIG UP" and _got_t,
      f"each day 16 spheres and 24 traps lie in the tunnel floors; face one and DIG UP takes it ({_said5[:2]})")
_wt = next((x, y) for (x, y) in sorted(_lab) if _ua[y][x] == "." and _lab[(x, y)] == _lab[_tt] and _ua[y - 1][x] == "c")
r.run.player, r.facing = _wt, (0, -1)
_a3 = _ug4.act(r)
_near5 = next(t for t in sorted(_tr5) if t != _tt)
r.run.player = _near5
_said5.clear()
_ug4.ping(r)
_hits = r._ug_ping[1]
for _ in range(3):
    r.update(); r.draw()
check(_a3[0] == "RADAR" and (_near5, "trap") in _hits and len(_hits) <= 10 and all((t[0] - _near5[0]) ** 2 + (t[1] - _near5[1]) ** 2 <= 25 for t, _w in _hits)
      and "pinged" in _said5[0],
      f"RADAR when there's nothing to do ahead: a pulse shows what's within 5 tiles - traps, spheres, dig spots - at most 10 ({len(_hits)}, {_said5[:1]})")
del r.say, r.flash
story.story_flags.pop(_ug4.TALKS, None)
story.story_flags.pop(_ug4.TALKED, None)
_said5 = []
for ev in ({"world": "underground", "vendor": 0}, {"world": "underground", "vendor": 0}, {"world": "underground", "trap_vendor": 3}):
    _ug4._count_talk(story, ("p%d" % ev["trap_vendor"]) if "trap_vendor" in ev else ("t%d" % ev["vendor"]))
_n5 = _ug4.talks(story)
story.story_flags[_ug4.TALKED]["day"] = 0
_ug4._count_talk(story, "t0")
check(_n5 == 2 and _ug4.talks(story) == 3 and not _ug4.condition(story, "talks:32") and (story.story_flags.__setitem__(_ug4.TALKS, 32) or _ug4.condition(story, "talks:32")),
      "talking with a vendor counts toward Spiritomb's 32 Underground talks - each vendor once a day (Platinum's are other players; ours)")

story.story_flags.clear(); story.story_flags.update(_sv)
g.walk_towns = False
print(f"##### {fails} failures")
