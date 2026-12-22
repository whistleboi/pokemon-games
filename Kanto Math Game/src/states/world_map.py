"""The world map: the last page of the Town Map (Jordan 12-21: "Yes put it in"). Every region painted together as an old
adventure map (dev/builders/painted_world.py, assets/graphics/region_maps/world_painted.jpg); map_points.json's "world"
gives each region's boxes on it and how a spot on the region's own Town Map carries over. You're shown where you are;
a tap on a region you've been to opens its own map."""
import os

import pygame

VIEW = "WORLD"
NAMES = {"SEVII": "Sevii Islands", "ORANGE": "Orange Islands", "DECOLORE": "Decolore Islands"}


def entry(game):
    from src.states.region_map import map_data
    return map_data(game).get("world")


def ready(game):
    e = entry(game)
    return bool(e) and os.path.exists(os.path.join(game.assets.assets_dir, e["file"]))


def name(region):
    return NAMES.get(region, region.title())


def region_at(game, x, y):
    """The region whose land is under (x, y) on the world picture, or None."""
    for region, boxes in (entry(game) or {}).get("boxes", {}).items():
        if any(b[0] <= x <= b[2] and b[1] <= y <= b[3] for b in boxes):
            return region
    return None


def middle(game, region):
    """The middle of a region's biggest box on the world picture."""
    region = (entry(game) or {}).get("same", {}).get(region, region)
    boxes = (entry(game) or {}).get("boxes", {}).get(region)
    if not boxes:
        return None
    b = max(boxes, key=lambda b: (b[2] - b[0]) * (b[3] - b[1]))
    return (b[0] + b[2]) / 2, (b[1] + b[3]) / 2


def spot(game, region, at):
    """A spot on a region's own Town Map, on the world picture: its own place there when the region's map is the one
    the world was painted from, else the region's middle."""
    e = entry(game) or {}
    from src.states.region_map import map_data
    own = (map_data(game).get("region_maps") or {}).get(region) or {}
    p = e.get("parts", {}).get(region)
    if at is None or not p or own.get("file") != p.get("file"):
        return middle(game, region)
    for box, s, a, to in p["parts"]:
        if box is None or box[0] <= at[0] < box[2] and box[1] <= at[1] < box[3]:
            return to[0] + (at[0] - a[0]) * s, to[1] + (at[1] - a[1]) * s
    return middle(game, region)


def here(m):
    """Where you are on the world picture (m: the Town Map), or None."""
    from src.states.region_map import view_of, map_data, all_points
    key = m.here_at
    region = view_of(m.game, m.game.story_manager.current_area_key)
    if not region:
        return None
    own = (map_data(m.game).get("region_maps") or {}).get(region) or {}
    return spot(m.game, region, all_points(own).get(key))


def to_screen(m, x, y):
    return int(m.map_rect.x + x * m.scale), int(m.map_rect.y + y * m.scale)


def under(m, pos):
    """The region under a point of the screen, or None."""
    if not m.map_rect.collidepoint(pos):
        return None
    return region_at(m.game, (pos[0] - m.map_rect.x) / m.scale, (pos[1] - m.map_rect.y) / m.scale)


def been(m, region):
    """A page of the Town Map you can turn to: a region you've been to (Hisui opens from Sinnoh's land too)."""
    return region in m.views or region == "SINNOH" and "HISUI" in m.views


def tap(m, pos):
    """A tap on the world: the region under it opens, if you've been there."""
    region = under(m, pos)
    if region == "SINNOH" and "SINNOH" not in m.views and "HISUI" in m.views:
        region = "HISUI"
    if region and region in m.views:
        m.view_idx = m.views.index(region)
        m.selected = m.hover = m.hover_region = None
        m._layout()
        return True
    return False


def picked(m):
    """(name, screen spot, None) for the panel: the region pointed at, else yours."""
    region = m.hover_region
    if region:
        at = middle(m.game, region)
    else:
        at = here(m)
        from src.states.region_map import view_of
        region = view_of(m.game, m.game.story_manager.current_area_key)
    if not region or not at:
        return None
    return name(region), to_screen(m, *at), None


def draw(m, screen):
    """You on the world, and the name of the region pointed at."""
    from src.ui import rpg
    beat = (m.frame // 15) % 2 == 0
    at = here(m)
    if at:
        x, y = to_screen(m, *at)
        face = m._you(40)
        pygame.draw.polygon(screen, rpg.GOLD, [(x - 8, y - 14), (x + 8, y - 14), (x, y - 2)])
        screen.blit(face, face.get_rect(midbottom=(x, y - 9 - (3 if beat else 0))))
    if m.goal:
        from src.states.region_map import view_of
        g = view_of(m.game, m.goal)
        if g and g != view_of(m.game, m.game.story_manager.current_area_key):
            gx, gy = to_screen(m, *(middle(m.game, g) or (0, 0)))
            pygame.draw.circle(screen, rpg.LEATHER_DARK, (gx, gy), 17 + 2 * beat, 6)
            pygame.draw.circle(screen, rpg.GOLD, (gx, gy), 16 + 2 * beat, 4)
    region = m.hover_region
    if region:   # (the region you point at lights up; its name is in the panel - no pop-up, Jordan 12-21)
        for b in (entry(m.game) or {}).get("boxes", {}).get(region) or []:
            (x0, y0), (x1, y1) = to_screen(m, b[0], b[1]), to_screen(m, b[2], b[3])
            r = pygame.Rect(x0, y0, x1 - x0, y1 - y0).clip(m.map_rect)
            glow = pygame.Surface(r.size, pygame.SRCALPHA)
            glow.fill((255, 240, 200, 40))
            screen.blit(glow, r)
            pygame.draw.rect(screen, rpg.GOLD_LIGHT if been(m, region) else (176, 160, 130), r, 3, border_radius=6)


def rows(m):
    """The panel's rows: you and your goal, by region."""
    from src.states.region_map import view_of
    out, story = [], m.game.story_manager
    region = view_of(m.game, story.current_area_key)
    if region:
        out.append((m._you(38), "YOU", f"{m.names.get(story.current_area_key, story.current_area_key)}, {name(region)}"))
    g = view_of(m.game, m.goal) if m.goal else None
    if g:
        out.append((None, "GOAL", f"{m.names.get(m.goal, m.goal)}, {name(g)}"))
    thumb = pygame.transform.smoothscale(m.map_img, (44, 25)) if m.map_img else None
    out.append((thumb, "REGIONS", f"{sum(been(m, r) for r in entry(m.game)['boxes'])} of {len(entry(m.game)['boxes'])} visited"))
    return out


def hint(m):
    if m.hover_region:
        return f"{name(m.hover_region)}  -  tap to open its map" if been(m, m.hover_region) else f"{name(m.hover_region)}  -  not visited yet"
    return "The world. Tap a region you've visited to open its map."
