"""Hisui on the Town Map and the Arc Phone (Jordan 12-15), as Legends: Arceus shows it: the painting of the whole region,
clouds over the lands you haven't been let into yet, and each land's own survey map, with you on your own tile, the
goal of your mission and today's mass outbreaks (src/world/hisui_outbreaks.py). The pictures and points are the game's
own: dev/builders/hisui_map.py. RegionMapState (src/states/region_map.py) holds the screen; this fills its map.

A land is 0 Jubilife Village .. 5 Alabaster Icelands, 6 Ancient Retreat; None is the whole of Hisui."""
import math
import os

import pygame

from src.config import GOLD, GREEN, WHITE
from src.states import map_names

VIEW = "HISUI"
INK, PAPER = (70, 52, 38), (250, 240, 214)
_PICS = {}


def lands(game):
    from src.states.region_map import map_data
    return (map_data(game).get("lands") or {}).get(VIEW) or []


def land_of(game, key):
    """The land an area is in, or None."""
    return next((i for i, l in enumerate(lands(game)) if key in l["points"]), None)


def pic(game, name):
    """One of the map's own pictures (assets/graphics/region_maps/hisui), or None."""
    if name not in _PICS:
        try:
            img = pygame.image.load(os.path.join(game.assets.assets_dir, "graphics", "region_maps", "hisui", name))
            _PICS[name] = img.convert_alpha() if name.startswith(("icon", "cover")) else img.convert()
        except (pygame.error, FileNotFoundError):
            _PICS[name] = None
    return _PICS[name]


def icon(game, name, size):
    """A map icon of the game's, this many pixels tall."""
    k = f"{name}@{size}"
    if k not in _PICS:
        img = pic(game, name)
        _PICS[k] = img and pygame.transform.smoothscale(img, (max(1, round(img.get_width() * size / img.get_height())), size))
    return _PICS[k]


def is_open(game, i):
    """Are the clouds off this land: you've been there, or your Survey Corps rank lets you in."""
    from src.world import hisui_outbreaks as ob
    story = game.story_manager
    if i == 0 or any(story.story_flags.get(f"visited_{k}") for k in lands(game)[i]["points"]) or land_of(game, story.current_area_key) == i:
        return True
    area = f"ha_area0{i}"
    return area in ob.STEP and ob._area_open(story, area)


def whole(game):
    """The painting of all Hisui, its closed lands under the game's own clouds."""
    shut = tuple(i for i in range(len(lands(game))) if not is_open(game, i))
    if _PICS.get("whole", (None,))[0] != shut:
        base = pic(game, "hisui.jpg")
        if base is None:
            return None
        img = base.copy()
        for i in shut:
            cover = pic(game, f"cover{i}.png") if "cover" in lands(game)[i] else None
            if cover is not None:
                img.blit(cover, lands(game)[i]["cover"])
        _PICS["whole"] = (shut, img)
    return _PICS["whole"][1]


def outline(game, i):
    """A land's edge on the painting, a quarter of its size (the game's own outlines): [(x, y)]."""
    k = f"outline{i}"
    if k not in _PICS:
        look = pic(game, "lands.png")
        pts = []
        if look is not None:
            m = pygame.mask.from_threshold(look, (i + 1,) * 3, (1, 1, 1, 255))
            m = max(m.connected_components(20) or [m], key=lambda c: c.count())
            pts = m.outline(3)
        _PICS[k] = pts
    return _PICS[k]


def land_at(game, x, y):
    """The land under a point of the painting, or None."""
    look = pic(game, "lands.png")
    x, y = int(x) // 4, int(y) // 4
    if look is None or not look.get_rect().collidepoint(x, y):
        return None
    i = look.get_at((x, y))[0] - 1
    return i if i >= 0 else None


def walker(state):
    """The walked map a screen was opened from, through any menu in between."""
    for _ in range(6):
        if state is None or hasattr(state, "town_map") or hasattr(state, "run"):
            return state
        state = getattr(state, "previous_state", None)
    return None


def here(game, opened_from=None):
    """(land, (x, y) on its map) where you are: your own tile on a map out of doors, else the area's place; or None."""
    key = game.story_manager.current_area_key
    i = land_of(game, key)
    if i is None:
        return None
    land = lands(game)[i]
    w = walker(opened_from)
    tile = getattr(getattr(w, "run", None) or w, "player", None)   # (a route's walker is its run's)
    if tile and key in land["maps"] and getattr(w, "area_key", None) == key and not getattr(w, "room", None):
        x, y, k = land["maps"][key]
        return i, (x + (tile[0] + .5) * k, y + (tile[1] + .5) * k)
    return i, tuple(land["points"][key])


def outbreaks(game):
    """[(land, (x, y), species, area key)]: today's mass outbreaks, at their own spot."""
    from src.world import hisui_outbreaks as ob
    out = []
    for o in ob.mo_today(game).values():
        i = land_of(game, o["map"])
        if i is None:
            continue
        land = lands(game)[i]
        at = tuple(land["points"][o["map"]])
        if o.get("at") and o["map"] in land["maps"]:
            x, y, k = land["maps"][o["map"]]
            at = (x + (o["at"][0] + .5) * k, y + (o["at"][1] + .5) * k)
        out.append((i, at, int(o["species"]), o["map"]))
    return out


def mon_icon(game, pid, size):
    """A Pokemon's party icon in a round map badge."""
    k = f"mon{pid}@{size}"
    if k not in _PICS:
        from src.minigames.base import icon_frames
        badge = pygame.Surface((size * 2, size * 2), pygame.SRCALPHA)
        pygame.draw.circle(badge, (38, 52, 78), (size, size), size)
        pygame.draw.circle(badge, PAPER, (size, size), size, 5)
        badge = pygame.transform.smoothscale(badge, (size, size))
        img = icon_frames(game, pid, size)[0]
        badge.blit(img, img.get_rect(center=(size // 2, size // 2 - 2)))
        _PICS[k] = badge
    return _PICS[k]


def name_of(game, key):
    a = game.loader.area_data.get("STORY_PROGRESSION", {}).get(key) or {}
    return (a.get("route_name") or key.replace("_", " ").title()).replace("\u2019", "'")


def write(to, font, text, x, y, ink=INK, edge=PAPER):
    """A place's name on the map, in ink with a paper edge, its middle at (x, y)."""
    k = f"word{text}{font.size(text)}{ink}{edge}"
    if k not in _PICS:
        t, e = font.render(text, True, ink), font.render(text, True, edge)
        s = pygame.Surface((t.get_width() + 4, t.get_height() + 4), pygame.SRCALPHA)
        for dx, dy in [(a, b) for a in range(5) for b in range(5) if (a - 2) ** 2 + (b - 2) ** 2 <= 5]:
            s.blit(e, (dx, dy))
        s.blit(t, (2, 2))
        _PICS[k] = s
    r = _PICS[k].get_rect(center=(round(x), round(y)))
    to.blit(_PICS[k], r)
    return r


def spots(game, i):
    """[(area key, (x, y))]: a land's places, one for each spot (the floors of one temple are one place)."""
    out, taken = [], []
    for key, (x, y) in lands(game)[i]["points"].items():
        if all(abs(x - a) + abs(y - b) > 24 for a, b in taken):
            taken.append((x, y))
            out.append((key, (x, y)))
    return out


def draw(m, screen):
    """The land's (or all Hisui's) marks on RegionMapState m's map, and the notes beside it."""
    game, beat = m.game, (m.frame // 15) % 2 == 0
    fonts = game.assets.fonts
    all_ = lands(game)
    at = lambda p: (m.map_rect.x + p[0] * m.scale, m.map_rect.y + p[1] * m.scale)
    me, out = here(game, m.previous_state), outbreaks(game)
    goal = land_of(game, m.goal) if m.goal else None
    clip = screen.get_clip()
    screen.set_clip(m.map_rect)
    if m.land is None:
        over = m.hover_land
        if over is not None and is_open(game, over):
            edge = [at((x * 4, y * 4)) for x, y in outline(game, over)]
            if len(edge) > 2:
                pygame.draw.aalines(screen, WHITE, True, edge)
                pygame.draw.lines(screen, WHITE, True, edge, 3)
        for i, land in enumerate(all_):
            if is_open(game, i):
                x, y = at(land["mid"])
                write(screen, map_names.font(game, 27), land["name"], x, y, GOLD if i == goal else INK, INK if i == goal else PAPER)
        n = {}
        for i, _p, pid, _k in out:
            x, y = at(all_[i]["mid"])
            screen.blit(mon_icon(game, pid, 44), (x - 22 + 48 * n.get(i, 0), y + 14))
            n[i] = n.get(i, 0) + 1
        if me and beat:
            x, y = at(all_[me[0]]["mid"])
            img = icon(game, "icon_you_far.png", 34)
            if img:
                screen.blit(img, img.get_rect(midbottom=(x, y - 12)))
    else:
        land = all_[m.land]
        points = spots(game, m.land)
        shown = m.selected or m.hover
        for key, p in points:
            x, y = at(p)
            gold = key == m.goal
            if gold:
                pygame.draw.circle(screen, GOLD, (int(x), int(y)), 15 + 2 * beat, 4)
            pygame.draw.circle(screen, INK, (int(x), int(y)), 6)
            pygame.draw.circle(screen, GREEN if key == shown else WHITE if key in m.visited else (176, 160, 130), (int(x), int(y)), 4)
        mine = [pygame.Rect(0, 0, 44, 44).move(at(q)[0] - 22, at(q)[1] - 22) for q in [o[1] for o in out if o[0] == m.land] + [me[1] for _ in (1,) if me and me[0] == m.land]]   # (the names: none over another; the one you point at and your goal's come first)
        for key, p in sorted(points, key=lambda t: (t[0] != shown, t[0] != m.goal, t[0] not in m.visited)):
            text, f = name_of(game, key).replace(" 1F", ""), map_names.font(game, 23 if key == shown else 19)
            if getattr(m, "fly", False) and key in m.visited:   # (Fly: the camp's own name - src/world/hisui_travel.py, 12-17)
                text = __import__("src.world.hisui_travel", fromlist=["spots"]).spots(game).get(key, (text,))[0]
            w, h = f.size(text)
            x, y = at(p)
            side = w * .5 + 11
            for dx, dy in ((0, -h * .5 - 8), (0, h * .5 + 8), (side, 0), (-side, 0), (0, -h * .5 - 26), (0, h * .5 + 26)):
                r = pygame.Rect(0, 0, w + 2, h - 4)
                r.center = (x + dx, y + dy)
                r.clamp_ip(m.map_rect)
                if key == shown or r.collidelist(mine) < 0:
                    write(screen, f, text, r.centerx, r.centery)
                    mine.append(r)
                    break
        for i, p, pid, _k in out:
            if i == m.land:
                x, y = at(p)
                pygame.draw.circle(screen, GOLD, (int(x), int(y)), 25 + 2 * beat, 2)
                img = mon_icon(game, pid, 46)
                screen.blit(img, img.get_rect(center=(int(x), int(y))))
        if me and me[0] == m.land:
            x, y = at(me[1])
            w = walker(m.previous_state)
            face = getattr(w, "facing", (0, -1)) if w is not None else (0, -1)
            k = f"you{face}"
            if k not in _PICS:
                img = icon(game, "icon_you.png", 40)
                _PICS[k] = img and pygame.transform.rotate(img, math.degrees(math.atan2(-face[0], -face[1])))
            if _PICS[k]:
                if beat:
                    pygame.draw.circle(screen, WHITE, (int(x), int(y)), 24, 2)
                screen.blit(_PICS[k], _PICS[k].get_rect(center=(int(x), int(y))))
    screen.set_clip(clip)
    _notes(m, screen, me, goal, out)


def _notes(m, screen, me, goal, out):
    """Beside a land's map: where you are, your goal and the outbreaks, in words."""
    if m.land is None:
        return
    from src.ui import theme
    from src.ui.dialogue import wrap_text
    game, fonts = m.game, m.game.assets.fonts
    x, w = m.map_rect.right + 26, m.game.width - 16 - m.map_rect.right - 26
    if w < 160:
        return
    rows = []
    if me:
        rows.append((icon(game, "icon_you.png", 30), "YOU", name_of(game, game.story_manager.current_area_key)
                     + ("" if me[0] == m.land else ", " + lands(game)[me[0]]["name"])))
    if goal is not None:
        rows.append((None, "GOAL", name_of(game, m.goal) + ("" if goal == m.land else ", " + lands(game)[goal]["name"])))
    for i, _p, pid, key in out:
        rows.append((mon_icon(game, pid, 40), "OUTBREAK", f"{mon_name(game, pid)}: " + (name_of(game, key) if i == m.land else lands(game)[i]["name"])))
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


def mon_name(game, pid):
    from src.world import hisui_outbreaks as ob
    return ob._name(game, pid)


def hint(m):
    """The words under the map."""
    game = m.game
    if m.land is None:
        i = m.hover_land
        if i is None:
            return "Tap a land to see its map."
        return lands(game)[i]["name"] if is_open(game, i) else "Nobody has surveyed this land yet."
    key = m.selected or m.hover
    return name_of(game, key) if key else lands(game)[m.land]["name"]
