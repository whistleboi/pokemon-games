"""Falling snow on the map when an area's weather is Snow (12-01, Jordan: "add the falling snow").

seasons.area_weather says an area's weather today (its season_weather - Unova's Route 7 in winter -, a climate's roll on
the routes, the Weather Dial, a story's weather). When it is SNOW and you are outdoors, flakes drift down over the map, in
towns (walk_town) and on routes (dungeon); rooms, caves and buildings stay clear. A story's own weather with "show" keeps
its heavier storm (walk_town._draw_story_weather).
"""
import pygame

OUTDOOR_STYLES = {"field", "forest", "sea"}   # (dungeon.STYLE_OF's outdoor looks: not "cave" or "building")
FLAKES = 150


def snowing(game, area_key):
    """True when today's weather in area_key is Snow."""
    from src.world import seasons
    try:
        return seasons.area_weather(game, area_key) == "SNOW"
    except Exception:
        return False


def outdoor_area(game, area_key):
    """True for a place under the sky by its battle look (a cave's or a building's isn't)."""
    from src.world import seasons
    from src.states.overworld.dungeon import STYLE_OF
    area = seasons._areas(game).get(area_key) or {}
    return STYLE_OF.get(str(area.get("battle_type") or "").lower(), "field") in OUTDOOR_STYLES


def draw_snow(screen, view, t=None):
    """Snowflakes drifting down over view (a rect on screen), each wrapping round it; a faint grey cast to the light."""
    t = pygame.time.get_ticks() if t is None else t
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
