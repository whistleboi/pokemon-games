"""The day's weather drawn on the map, every region (12-01, Jordan: "add the falling snow", then "a global system that checks
for route weather ... overworld weather effects ... it would also change with the weather rocks").

seasons.area_weather says an area's weather today: a fixed weather (Hoenn's Route 119 and 120 rain, Route 111's sandstorm),
a season's (Unova's Route 7 snow in winter), a climate's daily roll on the routes, the Weather Dial (its weather rocks:
Damp, Heat, Smooth, Icy - states/weather.py, seasons.set_weather), Hoenn's Primal crisis, a story's weather. When you are
outdoors it is drawn over the map, in towns (walk_town) and on routes (dungeon): RAIN streaks under a grey sky, SUN a warm
glare with light shafts, SAND a tan haze with grains blowing across, SNOW drifting flakes. Rooms, towers and caves stay
clear. A story's own storm with "show" keeps its heavier look (walk_town._draw_story_weather).

A place's own look, whatever the day (Hoenn G5, 12-13: Emerald's own map weather, read from its map headers): an area's
"map_fx" [{"fx": "ASH" | "FOG", "floors": [route map floors], "rooms": [town rooms, None = outdoors], "zone": [[x0, y0,
x1, y1], ...]}] - ash falling on Route 113 (the stretch its script covers) and Mt. Chimney, fog in Lavaridge Gym's steam,
Rusturf Tunnel, Mt. Pyre's summit, Seafloor Cavern's last chamber, Marine and Terra Caves. Drawn indoors too: the place
says so. No battle weather comes of it (Emerald's fog and ash have none).
"""
import math

import pygame

OUTDOOR_STYLES = {"field", "forest", "sea", "snow", "desert"}   # (dungeon.STYLE_OF's looks under the sky: not "cave" or "building")
FLAKES = 150
DRAWN = ("RAIN", "SUN", "SAND", "SNOW")


def today(game, area_key):
    """Today's weather in area_key (RAIN, SUN, SAND, SNOW) or None."""
    from src.world import seasons
    try:
        return seasons.area_weather(game, area_key)
    except Exception:
        return None


def snowing(game, area_key):
    """True when today's weather in area_key is Snow."""
    return today(game, area_key) == "SNOW"


def outdoor_area(game, area_key):
    """True for a place under the sky by its battle look (a cave's or a building's isn't)."""
    from src.world import seasons
    from src.states.overworld.dungeon import STYLE_OF
    area = seasons._areas(game).get(area_key) or {}
    return STYLE_OF.get(str(area.get("battle_type") or "").lower(), "field") in OUTDOOR_STYLES


def seasons_area(game, area_key):
    """area_key's story entry ({} when it has none)."""
    from src.world import seasons
    return seasons._areas(game).get(area_key) or {}


def shown(game, area_key):
    """The weather to draw over area_key's map now, or None (clear, or not under the sky; or game.weather_fx False - the
    checks' switch, so a pixel-exact map check doesn't hang on the day's weather)."""
    if getattr(game, "weather_fx", True) is False:
        return None
    w = today(game, area_key)
    open_floor = bool(seasons_area(game, area_key).get("weather_floors"))   # (a cave's open floors with their own weather - Mt.
    #  Coronet's snowy mountainsides: seasons.area_weather's "weather_floors", 12-14)
    return w if w in DRAWN and (outdoor_area(game, area_key) or open_floor) else None


def draw(screen, view, weather, t=None):
    """weather's effect over view (a rect on screen) at time t (ms)."""
    {"RAIN": draw_rain, "SUN": draw_sun, "SAND": draw_sand, "SNOW": draw_snow}.get(weather, lambda *a, **k: None)(screen, view, t)


def _t(t):
    return pygame.time.get_ticks() if t is None else t


def draw_snow(screen, view, t=None):
    """Snowflakes drifting down over view, each wrapping round it; a faint grey cast to the light."""
    t = _t(t)
    veil = pygame.Surface(view.size, pygame.SRCALPHA)
    veil.fill((200, 210, 230, 28))
    for i in range(FLAKES):
        sp = 0.035 + (i % 5) * 0.011                       # (fall speed, px per ms: near flakes fall faster)
        sway = int(5 * ((t // 450 + i) % 3) - 5)          # (a little side to side)
        x = (i * 137 + int(t * sp * 0.35) + sway) % view.w
        y = (i * 89 + int(t * sp)) % view.h
        r = 4 if i % 4 == 0 else 3
        pygame.draw.circle(veil, (250, 252, 255, 235 if r == 4 else 200), (x, y), r)
    screen.blit(veil, view.topleft)


def draw_rain(screen, view, t=None):
    """Rain: a grey sky over everything and streaks slanting down fast, a few splashes where they land."""
    t = _t(t)
    veil = pygame.Surface(view.size, pygame.SRCALPHA)
    veil.fill((40, 52, 74, 70))
    for i in range(170):
        sp = 0.75 + (i % 4) * 0.12
        x = (i * 97 + int(t * 0.22)) % (view.w + 40) - 20
        y = (i * 61 + int(t * sp)) % (view.h + 30) - 15
        long_ = 14 if i % 3 else 20
        pygame.draw.line(veil, (190, 208, 236, 150), (x, y), (x - 5, y + long_), 2 if i % 4 == 0 else 1)
    for i in range(24):   # (splash rings, each for a moment at its own spot)
        k = (t // 120 + i * 7) % 24
        if k < 4:
            x, y = (i * 173 + (t // 2880) * 61) % view.w, (i * 131 + (t // 2880) * 37) % view.h
            pygame.draw.ellipse(veil, (210, 225, 245, 150 - k * 30), (x - 3 - k * 2, y - 1 - k, 6 + k * 4, 3 + k * 2), 1)
    screen.blit(veil, view.topleft)


def draw_sun(screen, view, t=None):
    """Harsh sunlight: a warm wash over the map, brightest in the top corner the sun shines from, slow light shafts."""
    t = _t(t)
    veil = pygame.Surface(view.size, pygame.SRCALPHA)
    veil.fill((255, 206, 110, 52))
    cx, cy = view.w - 40, -30
    for r, a in ((view.w * 2 // 3, 34), (view.w // 2, 40), (view.w // 4, 60), (view.w // 9, 90)):   # (the glare round the sun, off the top corner)
        pygame.draw.circle(veil, (255, 244, 200, a), (cx, cy), r)
    pulse = 0.5 + 0.5 * math.sin(t / 900.0)
    for k in range(5):   # (shafts of light from it, swaying a little)
        ang = math.radians(118 + k * 11 + 3 * math.sin(t / 1500.0 + k))
        ex, ey = cx + math.cos(ang) * view.w * 1.4, cy + math.sin(ang) * view.w * 1.4
        w = 26 + 10 * k
        pts = [(cx, cy), (ex - w, ey), (ex + w, ey)]
        pygame.draw.polygon(veil, (255, 250, 215, int(24 + 16 * pulse)), pts)
    screen.blit(veil, view.topleft)


def draw_sand(screen, view, t=None):
    """A sandstorm: a tan haze and grains and gusts blowing across from the left."""
    t = _t(t)
    veil = pygame.Surface(view.size, pygame.SRCALPHA)
    veil.fill((196, 160, 104, 78))
    for i in range(10):   # (gusts: long pale streaks of blown sand)
        y = (i * 71 + int(t * 0.03)) % view.h
        x = (i * 211 + int(t * (0.5 + 0.08 * (i % 3)))) % (view.w + 200) - 200
        pygame.draw.line(veil, (230, 204, 150, 70), (x, y), (x + 160, y + 10), 6)
    for i in range(220):   # (grains, fast and low)
        sp = 0.45 + (i % 5) * 0.09
        x = (i * 131 + int(t * sp)) % (view.w + 20) - 10
        y = (i * 53 + int(t * 0.05) + int(4 * math.sin(t / 300.0 + i))) % view.h
        pygame.draw.line(veil, (238, 214, 164, 190), (x, y), (x + 4, y + 1), 2)
    screen.blit(veil, view.topleft)


MAP_FX = ("ASH", "FOG")


def map_fx(game, area_key, floor=None, room=None, pos=None):
    """The place's own look here ("ASH" / "FOG") or None: its "map_fx" entry for this floor (route maps), room (towns:
    None outdoors) and spot. Off in the checks like the day's weather (game.weather_fx False)."""
    if getattr(game, "weather_fx", True) is False:
        return None
    from src.world import seasons
    for e in (seasons._areas(game).get(area_key) or {}).get("map_fx") or []:
        if "floors" in e and floor not in e["floors"]:
            continue
        if "rooms" in e and room not in e["rooms"]:
            continue
        if "floors" not in e and "rooms" not in e and (floor or room):
            continue
        if e.get("zone") and not (pos and any(x0 <= pos[0] <= x1 and y0 <= pos[1] <= y1 for x0, y0, x1, y1 in e["zone"])):
            continue
        if e.get("fx") in MAP_FX:
            return e["fx"]
    return None


def draw_fx(screen, view, fx, t=None):
    {"ASH": draw_ash, "FOG": draw_fog}.get(fx, lambda *a, **k: None)(screen, view, t)


def draw_ash(screen, view, t=None):
    """Volcanic ash: a dull grey cast and soft grey flakes drifting down and a little sideways (Emerald's Route 113)."""
    t = _t(t)
    veil = pygame.Surface(view.size, pygame.SRCALPHA)
    veil.fill((120, 118, 116, 34))
    for i in range(130):
        sp = 0.022 + (i % 4) * 0.007
        sway = int(6 * math.sin(t / 700.0 + i))
        x = (i * 149 + int(t * sp * 0.6) + sway) % view.w
        y = (i * 83 + int(t * sp)) % view.h
        r = 3 if i % 3 == 0 else 2
        pygame.draw.circle(veil, (96, 94, 92, 200) if i % 2 else (150, 148, 146, 190), (x, y), r)
    screen.blit(veil, view.topleft)


def draw_fog(screen, view, t=None):
    """Fog: a pale veil and soft bands of mist drifting slowly across (Emerald's horizontal fog)."""
    t = _t(t)
    veil = pygame.Surface(view.size, pygame.SRCALPHA)
    veil.fill((236, 238, 244, 120))
    bands = pygame.Surface(view.size, pygame.SRCALPHA)
    bw, bh = view.w * 3 // 4, max(24, view.h // 6)
    for i in range(7):
        y = (i * view.h) // 7 + int(10 * math.sin(t / 2400.0 + i)) - bh // 4
        x = int(t * (0.012 + 0.004 * (i % 3)) + i * 137) % (view.w + bw) - bw
        for k in (0, 1):
            pygame.draw.ellipse(bands, (250, 251, 254, 60), (x + k * (view.w + bw) // 2 - (view.w + bw) // 2 * k * 0, y, bw, bh))
            x += (view.w + bw) // 2
    veil.blit(bands, (0, 0))
    screen.blit(veil, view.topleft)
