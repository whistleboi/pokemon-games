"""The names on the painted Town Maps (Jordan 12-20: "match our font with the font on the hisui map ... more fancy but
still legible" -> "Use Fondamento"): one pen-lettered font for every region's, Hisui's too, written by the game over the
picture, so they stay sharp at any size and a secret place's name waits till you've been there.

map_points.json region_maps[<REGION>]["labels"]: [text, x, y, kind, area key or None], (x, y) the middle of the name's top
in the picture's pixels; kind "city" / "town" / "land" (a neighbour) / "spot". dev/builders/painted_map.py --wire writes them."""
import pygame

INK, PAPER = (60, 38, 24), (246, 236, 208)
SIZE = {"city": 21, "town": 20, "land": 25, "spot": 16}
_WORDS = {}   # (text, size, colours) -> its picture
NAMED = {}   # (each name's place, as last laid out)
_PLACED = {}   # one map as last laid out: its key -> [(picture, rect)]


def font(game, size):
    from src.ui import book
    return book._font(game, "Fondamento-Regular.ttf", size, "caption" if size < 20 else "label")


def word(game, text, size, ink=INK, edge=PAPER):
    """A name in ink with a paper edge all round."""
    k = (text, size, tuple(ink), tuple(edge))
    if k not in _WORDS:
        f = font(game, size)
        t, e = f.render(text, True, ink), f.render(text, True, edge)
        s = pygame.Surface((t.get_width() + 6, t.get_height() + 6), pygame.SRCALPHA)
        for dx in range(-3, 4):
            for dy in range(-3, 4):
                if dx * dx + dy * dy <= 8:
                    s.blit(e, (3 + dx, 3 + dy))
        s.blit(t, (3, 3))
        _WORDS[k] = s
    return _WORDS[k]


def home(label, rect, scale):
    """Where a town's name belongs: the middle of its houses on the screen (its name is set 24 of the picture's pixels under it)."""
    return round(rect.x + label[1] * scale), round(rect.y + (label[2] - 24) * scale)


def far(r, spot):
    return ((r.centerx - spot[0]) ** 2 + (r.centery - spot[1]) ** 2) ** .5


def place(game, entry, rect, scale, shrink=1.0):
    """[(picture, rect)] of every name that shows, none over another where there's room (towns first)."""
    flags = game.story_manager.story_flags
    labels = [l for l in entry.get("labels") or [] if not l[4] or flags.get(f"visited_{l[4]}")]
    from src.world import alola_version, unova_city
    labels = [[alola_version.map_name(game.story_manager, unova_city.map_name(game.story_manager, l[0]))] + l[1:] for l in labels]   # (Black City or White Forest, whichever stands)
    points = dict(entry.get("points") or {})
    for then in (entry.get("eras") or {}).values():   # (Unova two years ago: the same spots, under that time's own keys)
        points.update(then)
    tight = entry.get("name_size")   # (a crowded region, Sinnoh: smaller names, kept off other towns' houses)
    shrink *= tight or 1
    towns = [l for l in labels if l[3] in ("city", "town")]
    pinned = [p for q, p in points.items() if flags.get(f"visited_{q}") or any(abs(l[1] - p[0]) < 90 and 0 < l[2] - p[1] < 50 for l in towns)]
    k = (entry["file"], tuple(rect), shrink, tuple(l[0] for l in labels), len(pinned))
    if _PLACED.get("key") != k:
        order = {"city": 0, "town": 1, "land": 2, "spot": 3}
        pins = [pygame.Rect(round(rect.x + x * scale) - 6, round(rect.y + y * scale) - 6, 12, 12) for x, y in pinned]   # (the markers)
        pics = [pygame.Rect(round(rect.x + a * scale), round(rect.y + b * scale), round((c - a) * scale), round((d - b) * scale))
                for a, b, c, d in entry.get("pictures") or []]   # (the landmarks a region keeps its names off: Kalos on)
        homes = [home(l, rect, scale) for l in towns]
        taken, out = [], []
        for text, x, y, kind, _key in sorted(labels, key=lambda l: order.get(l[3], 3)):
            img = word(game, text, max(11, round(SIZE.get(kind, 17) * shrink)))
            w, h = img.get_size()
            best, town = None, kind in ("city", "town")
            own = home((text, x, y), rect, scale)
            for step in range(-5, 6):   # (the nearest room round its place: under it best, then over it, then aside)
                for dy in range(-h - 34, 43 if tight else 27, 4):
                    dx = step * w * .16
                    r = img.get_rect(midtop=(round(rect.x + x * scale + dx), round(rect.y + y * scale + dy - 4)))
                    r.clamp_ip(rect)
                    body = r.inflate(-6, -8)
                    cost = abs(dx) * (1.7 if town else 1) + abs(dy) * 1.2 + (24 if -h - 14 < dy < -3 and abs(dx) < w * .6 else 0)
                    cost += sum(200 + c.w * c.h for c in (body.clip(t) for t in taken) if c.w and c.h) * 10
                    cost += sum(c.w * c.h for c in (body.clip(t) for t in pins)) * (.15 if town else .6)
                    cost += sum(c.w * c.h for c in (body.clip(t) for t in pics)) * .35
                    if tight:
                        cost += sum(4 for t in homes if t != own and body.inflate(16, 12).collidepoint(t)) * 60
                    if town and any(far(r, t) < far(r, own) + 8 for t in homes if t != own):   # (nearest its own town, never another)
                        cost += 4000
                    if best is None or cost < best[0]:
                        best = (cost, r, body)
            taken.append(best[2])
            out.append((img, best[1]))
            NAMED[text] = best[1]
        _PLACED.update(key=k, names=out)
    return _PLACED["names"]


def draw(game, screen, entry, rect, scale, shrink=1.0):
    for img, r in place(game, entry, rect, scale, shrink):
        screen.blit(img, r)
