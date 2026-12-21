# Every healer standing on a route, in a cave or in one of their rooms heals your team when you talk to them (12-21, the hub:
# Decolore's lane found the nurse of Unova's Victory Road doing nothing). Each healer in town_maps.json that a route's own map
# (DungeonState) holds is given to that map the way talking to them does it.
#       bash dev/checks/run.sh route_healers
import json
from src.states.overworld.dungeon import DungeonState as _PS

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


g.dungeon_routes = True; g.walk_towns = True
g.start_new_game(); g.player_name = "ASH"
story = g.story_manager
g.data.save = lambda *a, **k: None
_mon = Pokemon(g.loader.fetch_specific(25), g.assets, size_mult=2.5); _mon.level = 50
story.player_team = [_mon]
_tm = json.load(open("assets/data/town_maps.json", encoding="utf-8")); _tm = _tm.get("maps", _tm)
_area = g.loader.area_data["STORY_PROGRESSION"]


def healers(o):
    if isinstance(o, dict):
        if str(o.get("action") or "").upper() == "HEAL":
            yield o
        for v in o.values():
            yield from healers(v)
    elif isinstance(o, list):
        for v in o:
            yield from healers(v)


places = {k: list(healers(m)) for k, m in _tm.items() if isinstance(m, dict) and (_area.get(k) or {}).get("area_type") in ("wild_route", "dungeon")}
places = {k: v for k, v in places.items() if v}
check(len(places) >= 50, f"{len(places)} routes and caves with {sum(map(len, places.values()))} healers")
st = None


class Mover:
    kind, motion, facing = "figure", None, (0, 1)

    def __init__(self, payload):
        self.payload = payload


# one route's map does for them all: the same talk (DungeonState._use_figure) serves every route
story.starting_region = "KANTO"
story.current_area_key = "ROUTE_1"
st = _PS(g); g.change_state(st)
check(hasattr(st, "_use_figure") and hasattr(st, "run"), f"a route's walked map ({type(st).__name__})")
bad, silent = [], []
for key, them in places.items():
    for o in them:
        _mon.current_hp = 1
        story.last_center = None
        said = []
        st.say = lambda lines, then=None: said.extend(lines if isinstance(lines, list) else [lines])
        st.show_dialogue = lambda lines, callback=None: said.extend(lines if isinstance(lines, list) else [lines])
        story.current_area_key = key
        story.player_team = [_mon]   # (another region is another team)
        story.story_flags['pd_tera_orb_empty'] = True
        st._use_figure(Mover(o))
        if _mon.current_hp != _mon.get_max_hp():
            bad.append((key, o.get("text")))
        elif story.story_flags.get('pd_tera_orb_empty'):
            bad.append((key, 'the Tera Orb stays empty'))
        elif not said:
            silent.append((key, o.get("text")))
        if o.get("lines") and said and said[0] != o["lines"][0]:
            silent.append((key, "not their own words", said[0]))
        if g.current_state is not st:
            g.change_state(st)
check(not bad, f"every one of them heals your team ({len(bad)} don't: {bad[:8]})")
check(not silent, f"and says so ({silent[:6]})")
from src.states.overworld.walk_town import WalkTownState as _WT
story.starting_region = "KANTO"; story.current_area_key = "VIRIDIAN_CITY"
t = _WT(g); g.change_state(t)
story.player_team = [_mon]; _mon.current_hp = 1; story.story_flags["pd_tera_orb_empty"] = True
t._heal_here()
check(_mon.current_hp == _mon.get_max_hp() and not story.story_flags.get("pd_tera_orb_empty"), "a town's nurse heals and charges the Tera Orb")
print("##### %d failures" % len(fails))
