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

story.story_flags.clear(); story.story_flags.update(_sv)
g.walk_towns = False
print(f"##### {fails} failures")
