"""Kanto on the Town Map, as FireRed shows it (Jordan 12-17: every region's Town Map in its own game's look, as Hisui's):
the game's own map, its grid of which place each square is (a route, a town, the dungeon drawn over it), your head on
your own square, the Fly wing on the towns you can fly to and the dungeon squares the game draws. The pictures and the
grid are the game's: kanto_handoff/frlg_map_tools/fregion_map.py, dev/builders/frlg_map.py. RegionMapState
(src/states/region_map.py) holds the screen; this fills its map, with the notes beside it as Hisui's.

FireRed shows every place from the start, so nothing is hidden; Cerulean Cave's square shows once you've been in."""
import os

import pygame

from src.config import GOLD, GREEN, WHITE

LOOK = "frlg"
HIDDEN = {"CERULEAN_CAVE", "NAVEL_ROCK", "BIRTH_ISLAND", "XD_CITADARK_ISLE"}   # (places the map shows only once you've been: Sevii's secret two, Orre's fortress)
_PICS = {}


def entry(m):
    """The view's own map entry if it is FireRed's, else None."""
    from src.states.region_map import map_data
    e = (map_data(m.game).get("region_maps") or {}).get(m.view) if m.view else None
    return e if e and e.get("look") == LOOK else None


def icon(game, name, scale):
    """One of the map's own icons (assets/graphics/region_maps/frlg), grown by a whole number, or None."""
    k = (name, scale)
    if k not in _PICS:
        try:
            img = pygame.image.load(os.path.join(game.assets.assets_dir, "graphics", "region_maps", "frlg", name + ".png")).convert_alpha()
            _PICS[k] = pygame.transform.scale(img, (img.get_width() * scale, img.get_height() * scale))
        except (pygame.error, FileNotFoundError):
            _PICS[k] = None
    return _PICS[k]


def cell_at(m, pos):
    """(cx, cy) of the map's square under a point of the screen, or None."""
    e = entry(m)
    if not e or not m.map_rect.collidepoint(pos):
        return None
    x0, y0, size = e["grid"]
    cx = int(((pos[0] - m.map_rect.x) / m.scale - x0) // size)
    cy = int(((pos[1] - m.map_rect.y) / m.scale - y0) // size)
    return (cx, cy) if f"{cx},{cy}" in e["cells"] else None


def key_at(m, pos):
    """The area under a point: the dungeon drawn on a square first, then the square's place."""
    c = cell_at(m, pos)
    if c is None:
        return None
    place, dungeon = entry(m)["cells"][f"{c[0]},{c[1]}"]
    return dungeon if dungeon and shown(m, dungeon) else place


def shown(m, key):
    return key not in HIDDEN or key in m.visited or m.game.story_manager.story_flags.get(f"visited_{key}")


def squares(e, key):
    return [tuple(map(int, c.split(","))) for c, v in e["cells"].items() if key in v]


def middle(m, e, c):
    """The screen point of a square's middle."""
    x0, y0, size = e["grid"]
    return (m.map_rect.x + (x0 + c[0] * size + size / 2) * m.scale, m.map_rect.y + (y0 + c[1] * size + size / 2) * m.scale)


def here(m, e):
    """The screen point you're at: your own square of a route (by your tile on its walked map), else the place's."""
    from src.states.hisui_map import walker
    key = m.game.story_manager.current_area_key
    if key not in e["points"]:
        return None
    own = squares(e, key)
    w = walker(m.previous_state)
    tile = getattr(getattr(w, "run", None) or w, "player", None)
    size = (getattr(w, "w", 0), getattr(w, "h", 0))
    if len(own) > 1 and tile and all(size) and getattr(w, "area_key", None) == key and not getattr(w, "room", None):
        xs, ys = [c[0] for c in own], [c[1] for c in own]
        tx = min(xs) + (tile[0] + .5) / size[0] * (max(xs) - min(xs) + 1) - .5
        ty = min(ys) + (tile[1] + .5) / size[1] * (max(ys) - min(ys) + 1) - .5
        return middle(m, e, min(own, key=lambda c: (c[0] - tx) ** 2 + (c[1] - ty) ** 2))
    x, y = e["points"][key]
    return (m.map_rect.x + x * m.scale, m.map_rect.y + y * m.scale)


def fly_spots(m, e):
    """The towns you can fly to on this map (visited, with a Pokemon Center)."""
    from src.states.systems.fly_map import fly_ok
    story = m.game.story_manager
    out = []
    for key in e["points"]:
        if story.story_flags.get(f"visited_{key}") and squares(e, key) and fly_ok(m.game, key):
            out.append(key)
    return out


def name_of(m, key):
    e = entry(m)
    return (e or {}).get("names", {}).get(key) or m.names.get(key, key)


def draw(m, screen):
    """The marks on RegionMapState m's FireRed map, and the notes beside it."""
    e = entry(m)
    game = m.game
    k = max(1, int(m.scale))
    beat = (m.frame // 15) % 2 == 0
    clip = screen.get_clip()
    screen.set_clip(m.map_rect)
    sq = icon(game, "icon_dungeon", k)
    for key in {v[1] for v in e["cells"].values() if v[1]}:   # (the game's dungeon squares)
        if sq and shown(m, key):
            for c in squares(e, key):
                screen.blit(sq, sq.get_rect(center=[round(v) for v in middle(m, e, c)]))
    wing = icon(game, "icon_fly", max(1, k - 1))
    if wing:
        for key in fly_spots(m, e):   # (the wing at the town's corner: its own square stays in sight)
            x, y = middle(m, e, (e.get("fly") or {}).get(key) or squares(e, key)[0])
            screen.blit(wing, wing.get_rect(center=(round(x + 5 * k), round(y - 5 * k))))
    if m.goal in e["points"]:
        x, y = e["points"][m.goal]
        at = (round(m.map_rect.x + x * m.scale), round(m.map_rect.y + y * m.scale))
        pygame.draw.circle(screen, (60, 40, 0), at, 7 * k + 2 * beat + 2, 3)
        pygame.draw.circle(screen, GOLD, at, 7 * k + 2 * beat, 4)
    me = here(m, e)
    if me:
        from src.world.unova_story import female
        head = icon(game, "icon_leaf" if female(game.story_manager) else "icon_red", k)
        if head:
            screen.blit(head, head.get_rect(center=(round(me[0]), round(me[1] - (2 * k if beat else 0)))))
    for key, frame in ((m.hover, "icon_cursor2"), (m.selected, "icon_cursor")):
        cur = icon(game, frame, k)
        if key and cur and key in e["points"]:
            own = squares(e, key) or []
            c = min(own, key=lambda c: (middle(m, e, c)[0] - m.hover_pos[0]) ** 2 + (middle(m, e, c)[1] - m.hover_pos[1]) ** 2) \
                if own and key == m.hover and getattr(m, "hover_pos", None) else None
            x, y = middle(m, e, c) if c else (m.map_rect.x + e["points"][key][0] * m.scale, m.map_rect.y + e["points"][key][1] * m.scale)
            img = cur.copy()
            if key == m.selected:
                img.fill(GREEN + (255,), special_flags=pygame.BLEND_RGBA_MULT)
            screen.blit(img, img.get_rect(center=(round(x), round(y))))
    screen.set_clip(clip)
    shown_key = m.selected or m.hover
    if shown_key and shown_key in e["points"]:
        x, y = e["points"][shown_key]
        m._label(screen, name_of(m, shown_key).upper(), (m.map_rect.x + x * m.scale, m.map_rect.y + y * m.scale - 4 * k),
                 GREEN if shown_key == m.selected else WHITE)
    elif m.goal in e["points"]:
        x, y = e["points"][m.goal]
        m._label(screen, "GOAL: " + name_of(m, m.goal).upper(), (m.map_rect.x + x * m.scale, m.map_rect.y + y * m.scale - 4 * k), GOLD)
    _notes(m, screen, e, me)


def place_line(m, e, key):
    """A place's name, with the town or route it's in when it's inside one (Silph Co., Saffron City)."""
    name = name_of(m, key)
    own = squares(e, key)
    if not own and key in e["points"]:
        x0, y0, size = e["grid"]
        x, y = e["points"][key]
        c = f"{int((x - x0) // size)},{int((y - y0) // size)}"
        if c in e["cells"] and e["cells"][c][0]:
            name += ", " + name_of(m, e["cells"][c][0])
    return name


def _notes(m, screen, e, me):
    """Beside the map: where you are, your goal and the square you point at (its place and its dungeon), in words."""
    from src.ui import theme
    from src.ui.dialogue import wrap_text
    from src.world.unova_story import female
    game, fonts = m.game, m.game.assets.fonts
    x, w = m.map_rect.right + 26, m.game.width - 16 - m.map_rect.right - 26
    if w < 160:
        return
    rows = []
    here_key = game.story_manager.current_area_key
    if here_key in e["points"]:
        rows.append((icon(game, "icon_leaf" if female(game.story_manager) else "icon_red", 2), "YOU", place_line(m, e, here_key)))
    if m.goal in e["points"]:
        rows.append((None, "GOAL", place_line(m, e, m.goal)))
    c = cell_at(m, getattr(m, "hover_pos", None) or (-1, -1))
    if c is not None:
        place, dungeon = e["cells"][f"{c[0]},{c[1]}"]
        text = name_of(m, place) if place else ""
        if dungeon and shown(m, dungeon):
            text = (text + " - " if text else "") + name_of(m, dungeon)
        rows.append((icon(game, "icon_cursor", 2), "MAP", text))
    if m.fly:
        n = len(fly_spots(m, e))
        rows.append((icon(game, "icon_fly", 2), "FLY", f"{n} town{'s' if n != 1 else ''} to fly to"))
    y, f, lh = m.map_rect.y, fonts["caption"], fonts["caption"].get_height()
    for img, word, text in rows:
        lines = wrap_text(text, f, w - 72)[:3]
        r = pygame.Rect(x, y, w, max(58, lh * (1 + len(lines)) + 16))
        if r.bottom > m.map_rect.bottom + 8:
            break
        theme.card(screen, r, radius=10)
        if img:
            screen.blit(img, img.get_rect(center=(r.x + 32, r.centery)))
        else:
            pygame.draw.circle(screen, GOLD, (r.x + 32, r.centery), 13, 4)
        theme.shadow_text(screen, word, f, r.x + 62, r.y + 7, color=GOLD)
        for n, line in enumerate(lines):
            theme.shadow_text(screen, line, f, r.x + 62, r.y + 7 + lh * (n + 1))
        y = r.bottom + 8
