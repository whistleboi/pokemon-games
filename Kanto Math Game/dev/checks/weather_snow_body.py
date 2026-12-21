# The day's weather on the map (12-01, Jordan: "add the falling snow", then "a global system that checks for route weather
# ... it would also change with the weather rocks"; src/world/weather_fx.py): snow, rain, harsh sun, sandstorm outdoors in
# towns and on routes, following the Weather Dial; never in a room, a tower or a cave.
#   bash dev/checks/run.sh weather_snow
exec(open("dev/checks/dungeon_lib.py", encoding="utf-8").read())
import datetime as _dt
import numpy as _np
from src.states.overworld import CityState as _CS
from src.world import seasons as _se, weather_fx as _wf

g.live3d_headless = True; g.dungeon_routes = True; g.walk_towns = True
g.weather_fx = True   # (on here: the harness turns it off for every other suite)
story.story_flags["unova_version"] = "BLACK_2"
story.enter_region("UNOVA")
_WINTER = _dt.date(2026, 12, 1)
_se.today = lambda: _WINTER   # (Unova's winter: Route 7's season_weather is Snow)


def _force(area, weather):
    story.story_flags.setdefault("weather_override", {})[area] = {"weather": weather, "date": _WINTER.isoformat()}


def _shot(area, snow_on=True):
    """The map's view in area, drawn at a fixed moment, with the snow drawer on or off."""
    story.current_area_key = area; story.story_flags["visited_" + area] = True
    g.walk_town_room = None; g.walk_town_pos = None
    g.change_state(_CS(g)); t = g.current_state
    for _ in range(6):
        if getattr(t, "npc_active", False):
            t.handle_events([pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(640, 600))])
        t.update()
    real = _wf.draw_snow
    _calls.clear()

    def _count(*a, **k):
        _calls.append(1)
        if snow_on:
            real(*a, **k)
    _wf.draw_snow = _count
    _ticks = pygame.time.get_ticks
    pygame.time.get_ticks = lambda: 123456
    try:
        t.draw()
    finally:
        _wf.draw_snow = real
        pygame.time.get_ticks = _ticks
    v = t._view()
    return _np.asarray(pygame.surfarray.array3d(g.screen.subsurface(v)), dtype=int)


_calls = []


def _flakes(area):
    """(share of the view the snow changed, whether the snow was drawn at all)."""
    a = _shot(area, True)
    drawn = bool(_calls)
    b = _shot(area, False)
    return float((_np.abs(a - b).sum(2) > 30).mean()) if drawn else 0.0


print("0) the Decolore Islands: warm seas")
_dc = {k: a for k, a in g.loader.area_data["STORY_PROGRESSION"].items() if a.get("subregion") == "DECOLORE"}
_got = {_se.area_weather(g, k, _dt.date(2026, 1, 1) + _dt.timedelta(d)) for k in _dc for d in range(730)}
check(len(_dc) > 20 and _got == {None, "RAIN", "SUN"}, f"no Decolore area rolls snow or sand on any day of two years, all four seasons: {len(_dc)} areas, {sorted(map(str, _got))}")

print("1) the weather")
check(_se.area_weather(g, "UNOVA_ROUTE_7") == "SNOW", "Route 7 in winter: Snow (its season_weather)")
check(_wf.snowing(g, "UNOVA_ROUTE_7") and _wf.outdoor_area(g, "UNOVA_ROUTE_7"), "...snowing, and under the sky")
check(not _wf.outdoor_area(g, "CELESTIAL_TOWER") and not _wf.outdoor_area(g, "TWIST_MOUNTAIN_MIDDLE"),
      "Celestial Tower (indoor) and Twist Mountain (a cave): no sky")

print("2) flakes on the map")
f7 = _flakes("UNOVA_ROUTE_7")
check(f7 > 0.01, f"Route 7: snow falls over the map ({f7:.1%} of the view changed)")
_force("ASPERTIA_CITY", "SNOW")
fa = _flakes("ASPERTIA_CITY")
check(fa > 0.01, f"a town with the day's Snow (Weather Dial): it falls there too ({fa:.1%})")
_force("ASPERTIA_CITY", "RAIN")
check(_flakes("ASPERTIA_CITY") == 0.0, "...and not on a day of rain")
for _a in ("CELESTIAL_TOWER", "TWIST_MOUNTAIN_MIDDLE"):
    _force(_a, "SNOW")
    check(_flakes(_a) == 0.0, f"{_a}: no snow indoors or in a cave, whatever the weather")

print("3) on a route walked by the route walker")
from src.states.overworld import PlayState as _PS
_force("UNOVA_ROUTE_20", "SNOW")
story.current_area_key = "UNOVA_ROUTE_20"; story.story_flags["visited_UNOVA_ROUTE_20"] = True
g.walk_town_pos = g.walk_town_room = None
g.change_state(_PS(g))
for _ in range(6):
    g.current_state.update()
_d = g.current_state
_real, _calls2 = _wf.draw_snow, []
_wf.draw_snow = lambda *a, **k: (_calls2.append(1), _real(*a, **k))
try:
    _d.draw()
finally:
    _wf.draw_snow = _real
check(type(_d).__name__ == "DungeonState" and _calls2, f"Route 20 ({type(_d).__name__}) with the day's Snow: it falls there")

print("4) every weather, every region: Hoenn's routes and the Weather Dial's rocks")
_hits = []
_orig = {n: getattr(_wf, "draw_" + n) for n in ("rain", "sun", "sand", "snow")}


def _route(area):
    """What weather_fx drew over area's map, entered as in play (a route walker or a town)."""
    for n, f in _orig.items():
        setattr(_wf, "draw_" + n, (lambda *a, _n=n, _f=f, **k: (_hits.append(_n), _f(*a, **k))))
    _hits.clear()
    try:
        story.current_area_key = area; story.story_flags["visited_" + area] = True
        g.walk_town_pos = g.walk_town_room = None
        g.change_state(_PS(g))
        for _ in range(4):
            g.current_state.update()
        g.current_state.draw()
    finally:
        for n, f in _orig.items():
            setattr(_wf, "draw_" + n, f)
    return sorted(set(_hits))


story.enter_region("HOENN")
for _a, _w in (("HOENN_ROUTE_119", "rain"), ("HOENN_ROUTE_111", "sand")):
    story.story_flags.get("weather_override", {}).pop(_a, None)
    check(_route(_a) == [_w], f"{_a}: its own weather on the map ({_route(_a)}, {_se.area_weather(g, _a)})")
_se.set_weather(g, "HOENN_ROUTE_119", "SUN", _WINTER)   # (the Weather Dial with the Heat Rock)
check(_route("HOENN_ROUTE_119") == ["sun"], f"the Heat Rock on Route 119: harsh sun instead ({_route('HOENN_ROUTE_119')})")
_se.set_weather(g, "HOENN_ROUTE_119", "SNOW", _WINTER)   # (the Icy Rock)
check(_route("HOENN_ROUTE_119") == ["snow"], "the Icy Rock: snow")
_se.set_weather(g, "HOENN_ROUTE_119", None, _WINTER)
check(_route("HOENN_ROUTE_119") == [], "cleared: nothing")
check(_route("HOENN_CAVE_OF_ORIGIN") == [], f"the Cave of Origin (Sun inside): no sky, nothing drawn ({_se.area_weather(g, 'HOENN_CAVE_OF_ORIGIN')})")
print(f"##### {fails} failures")
