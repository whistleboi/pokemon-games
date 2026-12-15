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
_k, _c, _s = next(o for o in _st[0])
story.story_flags[_sph4.POUCH] = [["BLUE", 2], [_c, _s], ["RED", 30], ["PRISM", 15]]   # (the day's own price: some days' first trap wanted a colour not here, 12-15)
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
r.run.player = next((x, y) for y, row in enumerate(_ua) for x in range(1, len(row) - 6)   # (always the same open spot: the day's trap may face a wall)
                    if _size.get(_lab.get((x, y)), 0) >= 1000 and all(r.run.floor.walkable(x + k, y) and r.run.floor.mover_at(x + k, y) is None for k in range(6)))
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

# ---- G8-1, Platinum's Super Contest (12-14): Hearthome's hall, the Acting round, ranks and ribbons
import random as _rnd8
from src.world import super_contest as _sc
from src.pokemon.contest import ribbon_label as _rl8
_d8 = _sc.data()
check(len(_d8["moves"]) == 467 and {v[1] for v in _d8["moves"].values()} <= set(_d8["effects"])
      and _d8["moves"]["POUND"] == ["TOUGH", "BASIC"] and _sc.move_info("ICE-BEAM")[:3] == ("BEAUTY", "FIRST_PERFORMANCE_ADVANTAGE", 2)
      and _sc.move_info("QUICK-ATTACK")[1] == "FIRST_NEXT_TURN" and _sc.move_info("TERA-BLAST", "NORMAL")[:3] == ("CUTE", "BASIC", 3),
      "every Platinum move has its own Super Contest category and effect, from the game's move table (467); newer moves go by type")


def _e8(i, moves, cond=0):
    return _sc.Entry(f"P{i}", None, moves, cond, i == 0)


_es = [_e8(i, ["POUND", "CUT"]) for i in range(4)]
_c8 = _sc.Contest("COOL", "NORMAL", _es, _rnd8.Random(3))
_c8.visual_round()
_, _h8 = _c8.play_turn([(_es[0], "POUND", 0, True), (_es[1], "POUND", 0, True), (_es[2], "POUND", 0, True), (_es[3], "POUND", 1, True)])
check([_h8[e] for e in _es] == [4, 4, 4, 6] and _es[3].acting == 60 and _c8.voltage == [0, 0, 0] and _c8.order[-1] is _es[3],
      f"Acting: 3 hearts for a basic move, +3 from a Judge picked alone, +1 each for three; 10 points a heart; the best goes last ({[_h8[e] for e in _es]})")
_es = [_e8(i, ["CUT", "AQUA-TAIL", "QUICK-ATTACK", "DOUBLE-KICK"]) for i in range(4)]
_c8 = _sc.Contest("COOL", "NORMAL", _es, _rnd8.Random(3))
_c8.visual_round()
_c8.voltage = [0, 3, 2]
_l8, _h8 = _c8.play_turn([(_es[0], "CUT", 1, True), (_es[1], "CUT", 1, True), (_es[2], "AQUA-TAIL", 2, True), (_es[3], "QUICK-ATTACK", 0, False)])
check(_h8[_es[1]] == 3 + 8 + 2 and _c8.voltage == [0, 0, 1] and _h8[_es[3]] == 3 and "Dexter is thrilled! +8!" in _l8
      and any("nervous" in x for x in _l8),
      f"Voltage: a Cool move in a Cool contest raises it; Dexter's fifth star gives +8 and starts over; a Cute move lowers it; a wrong answer flops ({_c8.voltage}, {[_h8[e] for e in _es]})")
_es = [_e8(i, ["CUT", "QUICK-ATTACK", "DOUBLE-KICK"]) for i in range(4)]
_c8 = _sc.Contest("COOL", "NORMAL", _es, _rnd8.Random(3))
_c8.visual_round()
_c8.play_turn([(_es[0], "CUT", 0, True), (_es[1], "CUT", 1, True), (_es[2], "DOUBLE-KICK", 2, True), (_es[3], "QUICK-ATTACK", 2, True)])
_u1 = (_es[0].usable("CUT"), _es[2].usable("DOUBLE-KICK"))
_c8.play_turn([(e, m, j, True) for e, m, j in zip(_c8.order, ["QUICK-ATTACK", "CUT", "DOUBLE-KICK", "CUT"], [0, 1, 2, 0])])
check(_c8.order and _u1 == (False, True) and _c8.turn == 2 and (_es[2].last_move != "DOUBLE-KICK" or not _es[2].usable("DOUBLE-KICK")),
      "a move can't be used two turns running - one with the 'twice in a row' effect may, but not a third time")
_es = [_e8(i, ["CUT", "QUICK-ATTACK"]) for i in range(4)]
_c8 = _sc.Contest("COOL", "NORMAL", _es, _rnd8.Random(3))
_c8.visual_round()
_c8.play_turn([(_es[0], "CUT", 0, True), (_es[1], "CUT", 0, True), (_es[2], "CUT", 0, True), (_es[3], "QUICK-ATTACK", 1, True)])
check(_c8.order[0] is _es[3], "Quick Attack's effect puts its Pokemon first next turn")
_es = [_e8(i, ["CUT", "POUND"], cond) for i, cond in enumerate((80, 40, 20, 0))]
for _x in _es:
    _x.dress = []
_c8 = _sc.Contest("COOL", "NORMAL", _es, _rnd8.Random(3))
_c8.visual_round()
_es[0].acting, _es[1].acting, _es[2].acting = 150, 200, 50
_es[0].dance, _es[2].dance = 40, 60
_r8 = _c8.results()
check(_c8.order[-1] is _es[0] and _r8[0][0] is _es[0] and _r8[0][1:] == (33, 22, 25, 80) and max(r[2] for r in _r8) == 33,
      f"results: each round scaled so its best scores 33, then added ({[r[1:] for r in _r8]})")
story.story_flags.clear(); story.story_flags["sc_won_COOL_NORMAL"] = True
check(_sc.rank_open(story, "COOL", "GREAT") and not _sc.rank_open(story, "COOL", "ULTRA") and not _sc.rank_open(story, "CUTE", "GREAT")
      and _rl8("SC_COOL_NORMAL") == "Cool Ribbon" and _rl8("SC_BEAUTY_MASTER") == "Beauty Ribbon Master",
      "ranks Normal, Great, Ultra, Master: winning one opens the next in that category; Platinum's ribbon names")
# The hall in Hearthome, and a whole contest played on the screen.
story.story_flags.clear(); story.story_flags["received_starter_sinnoh"] = True
story.current_area_key = "HEARTHOME_CITY"   # (no map needed: the hall only needs the region)
from src.states.overworld.town import CityState as _City8
_City8.visit_contest_hall(type("_P8", (), {"game": g})())
_hall = g.current_state
_mon8 = mk(392); _mon8.level = 50
from src.pokemon import moves as _mv8
_m8 = list(_mv8.ensure_moves(g, _mon8))
from src.states.super_contest import SuperContestState as _SCS
_st = _SCS(g, _hall, _mon8, _m8, "COOL", "NORMAL", _rnd8.Random(5))
g.change_state(_st)
_seen8, _guard = [], 0
_clk8 = [0]


def _dance8(st):
    """Dance phases, played perfectly on a made-up clock (the real one would take minutes)."""
    st._now = lambda: _clk8[0]
    if st.phase == "MATH" and getattr(st.after_math, "__name__", "") == "_dance_math":
        st.on_answer(st.options.index(st.answer))
        return True
    if st.phase == "DANCE":
        half = st.beats / 2
        steps = [(k * 2, s) for k, s in enumerate(_sc.STEPS[:_sc.dance_steps(st.rank)])] if st.lead.is_player else \
                [(at + half, s) for at, s in st.pattern]
        for at, s in steps:
            _clk8[0] = st.t0 + at * st.beat_ms
            st.tap(s)
        _clk8[0] = st.t0 + st.beats * st.beat_ms
        st.update()
        return True
    if st.phase == "DANCE_SCORE":
        _clk8[0] += 1500
        st.update()
        return True
    return False


_drawn8 = set()
while g.current_state is _st and _guard < 300:
    _guard += 1
    if _dance8(_st):
        _seen8.append(_st.phase)
        continue
    _st.update()
    if _st.phase not in _drawn8:   # (one frame per phase: catches a drawing crash in any of them)
        _drawn8.add(_st.phase)
        _st.draw()
    if _st.phase == "MOVE" and not _st.dialogue_box.visible:
        _st.pick_move(next(m for m in _st.player.moves if _st.player.usable(m)))
        _st.pick_judge(_guard % 3)
        _seen8.append(_st.phase)
        _st.math_ui.set_visibility(False)
        _st.player_pick(True)
    else:
        _cb = _st.dialogue_box.callback; _st.dialogue_box.callback = None
        _seen8.append(_st.phase)
        _cb()
_won8 = bool(story.story_flags.get("sc_won_COOL_NORMAL"))
_rib8 = "SC_COOL_NORMAL" in _mon8.ribbons
if not _won8:
    _rw8 = _st.rewards()
    _won8 = _rib8 = "SC_COOL_NORMAL" in _mon8.ribbons and any("Great Rank Cool is now open" in x for x in _rw8)
check(type(_hall).__name__ == "SuperContestHallState" and _c8 and _st.contest.turn == 4 and "MATH" in _seen8
      and type(g.current_state).__name__ == "SuperContestHallState" and _won8 == _rib8 and len(_mon8.ribbons) <= 1,
      f"Hearthome's Contest Hall is the Super Contest: a whole Normal contest plays - 4 Acting turns, each a move, a Judge and a sum; a win gives the ribbon ({_st.player.acting} pts, won {bool(_won8)}; {type(_hall).__name__}, {type(g.current_state).__name__}, {_st.contest.turn}, {sorted(set(_seen8))}, {_mon8.ribbons})")
_hc = _TMJ["HEARTHOME_CITY"]["rooms"]["contest"]["people"]
check(not any("five appeals" in str(x) for x in _hc), "the hall's people talk about Platinum's rounds, not the old five appeals")

# ---- G8-2, Platinum's Visual round and Accessories (12-14): src/world/accessories.py, the Fashion Case and its givers
from src.world import accessories as _ac
_ad = _ac.data()
_rng9 = _rnd8.Random(9)
_th = {_sc.pick_theme("NORMAL", _rng9) for _ in range(60)}
_thm = {_sc.pick_theme("MASTER", _rng9) for _ in range(300)}
check(len(_ad["accessories"]) == 100 and len(_ad["themes"]) == 12 and _th == {"Colorful", "Natural", "Created"} and _thm == set(_ad["themes"])
      and [_sc.slots(r) for r in _sc.RANKS] == [5, 10, 15, 20] and _ad["accessories"]["Flag"]["scores"]["Shapely"] == 2,
      "100 Accessories, each scored 0-2 against 12 themes; Normal draws its theme from 3, each rank adds 3; 5 Accessories at Normal up to 20 at Master")


class _M9:
    def __init__(self, cond, sheen=0, item=None):
        self.condition, self.sheen, self.held_item = cond, sheen, item


check(_sc.condition_score(_M9({"COOL": 40, "BEAUTY": 20, "TOUGH": 10, "CUTE": 99}, 10), "COOL") == 60
      and _sc.condition_score(_M9({"COOL": 100}, 0, "RED_SCARF"), "COOL") == 110 and _sc.condition_score(_M9({"COOL": 100}, 0, "BLUE_SCARF"), "COOL") == 105
      and _sc.condition_hearts(45, "NORMAL") == 4 and _sc.condition_hearts(600, "MASTER") == 8 and _sc.condition_hearts(85, "GREAT") == 0
      and _sc.dress_points(["Flag"] * 5, "Shapely") == 10 and _sc.dress_hearts(10, "NORMAL") == 4 and _sc.dress_hearts(10, "MASTER") == 2,
      "Visual: condition = the contest's + half of the two beside it + half the sheen (scarf +10% / +5%); red hearts and pink hearts by the rank's tables")
story.story_flags.clear(); story.story_flags["received_starter_sinnoh"] = True
_lines9 = []
_P9 = type("_P9", (), {"game": g})()
_ac.event(_P9, {"fashion_case": True}, [], _lines9.extend)
_n9 = [_ac.give(story, "White Fluff", 20), _ac.give(story, "Flag", 3)]
story.region_rivals.setdefault("SINNOH", {})["starter_id"] = 390
_ac.event(_P9, {"mask": "jubilife"}, [], _lines9.extend)
_ac.event(_P9, {"mask": "veilstone"}, [], _lines9.extend)
check(_ac.has_case(story) and story.inventory.get("FASHION_CASE") and _n9 == [8, 1] and _ac.case(story)["White Fluff"] == 9
      and _ac.case(story).get("Turtwig Mask") == 1 and _ac.case(story).get("Piplup Mask") == 1 and _ac.condition(story, "case"),
      f"the Fashion Case (a few Accessories inside); up to 9 of each, 1 of the big ones; the masks follow your first partner ({_lines9[-1]})")
story.player_team = [mk(25)]
_f0 = story.player_team[0].friendship
_m1, _m2 = _ac.massage(story, _rng9), _ac.massage(story, _rng9)
_got9 = [a for a in _ad["massage"] if _ac.case(story).get(a)]
check(len(_got9) == 1 and story.player_team[0].friendship == _f0 + 3 and "tomorrow" in _m2[0],
      f"Veilstone's Massage Girl: once a day your lead gets friendlier, and she finds one of her 16 Accessories ({_got9})")
story.inventory["CHERI_BERRY"] = 3; story.inventory.pop("PAMTRE_BERRY", None)
_t1 = _ac.trade(story, "Red Flower"); _t2 = _ac.trade(story, "Cape")
check(story.inventory["CHERI_BERRY"] == 2 and _ac.case(story).get("Red Flower") == 1 and "Cape" not in _ac.case(story)
      and any(r[1] == "Cape" for r in _ac.flower_rows(story)),
      "Floaroma's flower shop: Accessories for Berries at Platinum's prices (a Red Flower for a Cheri Berry; a Cape costs 100 Pamtre)")
_picks = {_ac.pickup(story, 390, _rnd8.Random(s))[1] for s in range(80)}
_grp = next(x for x in _ad["amity_pickup"]["groups"] if 390 in x["species"])["items"]
_ds9 = type("_D9", (), {})(); _ds9.game = g; _ds9.run = type("_R9", (), {"recipe": {"art": {"title": "Amity Square"}}})()
_said9 = []; _ds9.flash = _said9.append
story.story_flags[_ac.STEPS] = 0
for _ in range(400):
    _ac.on_step(_ds9)
_ds9.run.recipe = {"art": {"title": "Hearthome City"}}
for _ in range(400):
    _ac.on_step(_ds9)
check(_picks <= set(_grp) | {r[0] for r in _ad["amity_man"]} and len(_said9) == 2 and story.story_flags[_ac.STEPS] == 400,
      f"Amity Square: every 200 steps your lead picks up an Accessory from its species' table (or a Berry); not outside ({_said9})")
_gv = []
for _ak, _av in _TMJ.items():
    for _o in [_av] + list((_av.get("rooms") or {}).values()):
        for _p in _o.get("people") or []:
            for _q in (_p if isinstance(_p, list) else [_p]):
                _e = _q.get("event") if isinstance(_q, dict) else None
                if isinstance(_e, dict) and _e.get("world") == "accessories":
                    _gv.append(_q["text"])
check(sorted(_gv) == sorted(["Jubilife TV man", "TV producer", "Mask maker", "Massage Girl", "Parasol Lady", "Accessory clerk",
                             "Gardener girl", "Berry collector", "Amity man"]),
      f"the givers stand where Platinum has them: Jubilife TV, Veilstone, Pastoria, Floaroma, Route 206's gate, Eterna Forest, Amity Square ({len(_gv)})")
# a whole contest with dress-up
story.story_flags.pop("sc_won_COOL_NORMAL", None)
_mon9 = mk(392); _mon9.level = 50
_st9 = _SCS(g, _hall, _mon9, list(_mv8.ensure_moves(g, _mon9)), "COOL", "NORMAL", _rnd8.Random(7))
g.change_state(_st9)
_guard, _wore, _drawn8 = 0, None, set()
while g.current_state is _st9 and _guard < 300:
    _guard += 1
    if _st9.phase not in _drawn8:
        _drawn8.add(_st9.phase)
        _st9.draw()
    if _dance8(_st9):
        continue
    _st9.update()
    if _st9.phase not in _drawn8:
        _drawn8.add(_st9.phase)
        _st9.draw()
    if _st9.phase == "DRESS" and not _st9.dialogue_box.visible:
        for _ in range(6):
            _st9.wear("Flag")
            _st9.wear("White Fluff")
        _wore = list(_st9.player.dress)
        _st9.draw()
        _st9.visual()
    elif _st9.phase == "MOVE" and not _st9.dialogue_box.visible:
        _st9.pick_move(next(m for m in _st9.player.moves if _st9.player.usable(m)))
        _st9.pick_judge(0)
        _st9.math_ui.set_visibility(False)
        _st9.player_pick(True)
    else:
        _cb = _st9.dialogue_box.callback; _st9.dialogue_box.callback = None
        _cb()
_th9 = _st9.contest.theme
check(_wore and len(_wore) == 5 and _wore.count("Flag") == 1 and _st9.player.pink == _sc.dress_hearts(_sc.dress_points(_wore, _th9), "NORMAL")
      and all(len(e.dress) == 5 for e in _st9.contest.entries) and _st9.contest.turn == 4,
      f"the Visual round: dress up with what's in your Fashion Case (5 at Normal; a Flag only once - you have one); scored against the theme ({_th9}, {_wore})")
story.story_flags.pop("sc_won_COOL_NORMAL", None); _ac.case(story).pop("Red Barrette", None)
_rw9 = _st9.rewards()
check(_ac.case(story).get("Red Barrette") == 1 and any("Red Barrette" in x for x in _rw9) and _sc.prize("TOUGH", "MASTER") == "Award Podium",
      "a first win gives that rank's Accessory: Cool Normal the Red Barrette ... Tough Master the Award Podium")

# ---- G8-3, Platinum's Dance round (12-14): each Pokemon leads two measures; the others copy its steps
_rng10 = _rnd8.Random(10)
_pats = [_sc.lead_pattern("COOL", r, _rng10) for r in _sc.RANKS for _ in range(20)]
check([_sc.dance_steps(r) for r in _sc.RANKS] == [3, 4, 4, 4] and _sc.dance_beats("COOL", "ULTRA") == 12
      and _sc.dance_beats("BEAUTY", "MASTER") == 12 and _sc.dance_beats("COOL", "GREAT") == 16 and _sc.dance_beats("CUTE", "MASTER") == 16
      and all(len(p) == _sc.dance_steps(r) and all(0 <= a < _sc.dance_beats("COOL", r) / 2 for a, _ in p)
              for p, r in zip(_pats, [r for r in _sc.RANKS for _ in range(20)])),
      "the Dance round: 3 steps at Normal, 4 above; 16 beats a measure, 12 in Cool and Beauty at Ultra and Master; rival leads always use every step, in the first half")
check([_sc.grade(x) for x in (0.1, -0.3, 0.5)] == [2, 1, 0]
      and _sc.follow_grades([(1, "JUMP"), (3, "LEFT")], [(1.05, "JUMP"), (3, "RIGHT")]) == [2, 0]
      and _sc.follow_grades([(1, "JUMP"), (2, "JUMP")], [(1.0, "JUMP")]) == [2, 0]
      and [x[:2] for x in _sc.lead_from_taps([(0.4, "JUMP"), (2.05, "LEFT"), (2.6, "FRONT"), (5, "RIGHT"), (9, "JUMP")], "COOL", "NORMAL")]
      == [(0.5, "JUMP"), (2.0, "LEFT"), (2.5, "FRONT")],
      "a step on the beat is Excellent (2), near it Good (1), off it or the wrong castanet a Miss; your lead takes your first taps in the first half")
_c10 = _sc.Contest("COOL", "NORMAL", [_e8(i, ["CUT"], 50) for i in range(4)], _rnd8.Random(1))
_got10 = _sc.score_measure(_c10, _c10.entries[0], [], [], {})
check(len(_sc.dance_order(_c10)) == 8 and all(v == 0 for v in _got10.values()) and _st9.player.dance == 48
      and max(e.dance for e in _st9.contest.entries if not e.is_player) < 48,
      f"each Pokemon leads two measures (8 in all); a lead with no steps scores nobody anything; a perfect dance at Normal is 48 ({[e.dance for e in _st9.contest.entries]})")
# your lead after a wrong answer, and a copy with one wrong castanet, on the screen
_st9._now = lambda: _clk8[0]
_st9.lead, _st9.dance_ok = _st9.player, False
_st9.begin_measure()
_clk8[0] = _st9.t0; _st9.tap("JUMP")
_clk8[0] = _st9.t0 + _st9.beats * _st9.beat_ms; _st9.update()
_g1 = list(_st9.my_grades)
_riv = _st9.contest.entries[1]
_st9.lead = _riv
_st9.begin_measure()
_st9.pattern = [(1, "JUMP"), (3, "LEFT")]
for _at, _s in ((9.05, "JUMP"), (11, "RIGHT")):
    _clk8[0] = _st9.t0 + _at * _st9.beat_ms; _st9.tap(_s)
_st9.draw()
_clk8[0] = _st9.t0 + _st9.beats * _st9.beat_ms; _st9.update()
_st9.draw()
check(_g1 == [1] and _st9.my_grades == [2, 0] and _st9.measure_got[_riv] == 4 and _st9.phase == "DANCE_SCORE",
      f"on the stage: a wrong sum before you lead leaves your steps Good; copying, the right castanet on the beat is Excellent and the wrong one a Miss ({_g1}, {_st9.my_grades})")

# ---- G8-4, Master Rank guests, Johanna's outfit, and the Ribbon Case (12-14)
story.story_flags.pop("beat_sinnoh_champion", None)
_rv = [None, None, None]
_none = _sc.add_guests(g, "COOL", "MASTER", list(_rv), _rnd8.Random(1))
story.story_flags["beat_sinnoh_champion"] = True
_rv11 = list(_rv); _gs = _sc.add_guests(g, "COOL", "MASTER", _rv11, _rnd8.Random(1))
_cute = {e.name for s in range(30) for e in _sc.add_guests(g, "CUTE", "MASTER", [None] * 3, _rnd8.Random(s))}
_smart = {e.name for s in range(30) for e in _sc.add_guests(g, "SMART", "MASTER", [None] * 3, _rnd8.Random(s))}
check(_none == [] and _sc.add_guests(g, "COOL", "ULTRA", [None] * 3, _rnd8.Random(1)) == [] and len(_gs) == 1
      and _gs[0].name in ("Fantina", "Johanna") and _rv11[0] is _gs[0] and _gs[0].mon.nickname in ("Loony", "Jumpy")
      and _cute == {"Johanna", "Jasmine", "Nurse Casey"} and _smart == {"Fantina", "Jasmine", "Reporter Kristin"},
      f"after Sinnoh's Hall of Fame, every Master contest has Fantina, Johanna or Jasmine (by category), and Kristin or Casey may come too ({sorted(_cute)}, {sorted(_smart)})")
_gst = _SCS(g, _hall, _mon9, list(_mv8.ensure_moves(g, _mon9)), "COOL", "MASTER", _rnd8.Random(2))
g.player_character = "dawn"; _o1 = _hall._outfit()
g.player_character = "red"; _o2 = _hall._outfit()
check(any(e.name in ("Fantina", "Johanna") and e.mon.nickname for e in _gst.contest.entries)
      and _o1 == "dress" and _o2 == "tuxedo" and story.story_flags.get("sc_outfit"),
      f"the guests play in the contest with their own Pokemon; Johanna gives a dress or a tuxedo before your first contest ({_o1}, {_o2})")
story.story_flags.pop("beat_sinnoh_champion", None)
from src.states.contest import RibbonCaseState as _RCS
_mon9.ribbons = ["SC_COOL_NORMAL", "SC_COOL_GREAT"]
story.player_team = [_mon9]
_rc = _RCS(g, None)
_v1 = _rc.super_view; _rc.draw(); _rc.flip_page(); _v2 = _rc.super_view; _rc.draw()
check(_v1 and not _v2 and _rc.btn_page.text == "SUPER CONTEST",
      "the Ribbon Case has a page for Super Contest ribbons (Normal, Great, Ultra, Master), open first when a Pokemon has one")

story.story_flags.clear(); story.story_flags.update(_sv)
g.walk_towns = False
print(f"##### {fails} failures")
