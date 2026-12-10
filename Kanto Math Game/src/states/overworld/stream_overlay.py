"""A livestream over the walked map (Paldea 12-07, Jordan: "build the overlay now"): Iono's Gym Test in Levincia, where she
streams your hide-and-seek and her chat gives hints. A town map's key

    "stream": {"while": [flags], "until": flag,        on while every "while" flag is set and "until" isn't
               "title": "...", "host": "Iono", "host_sprite": "iono.png" (assets/graphics/sprites/trainers),
               "flags": [flag per hidden one], "need": n,  found = how many of "flags" are set (need: default all)
               "hints": [line per stage],                   hints[found] shows while you look (the last one past the end)
               "chat": [[name, line], ...],                 the chat, a line every CHAT_EVERY frames, round and round
               "found_chat": [[name, line], ...],           the chat after each find (one per find, round and round)
               "done": "line"}                              shown once everything's found

draws a stream window in the map's top-right corner: LIVE and the viewers, the host, FOUND n/need, the hint and the
last chat lines. A tap on it folds it to its top bar (and back). On the town itself, not in its rooms."""
import math
import pygame

from src.ui import theme

CHAT_EVERY = 150      # (frames between chat lines)
CHAT_SHOWN = 3
WIDE = 300
LIVE_RED = (226, 40, 60)
STREAM_ACCENT = (250, 210, 40)


def spec(state):
    s = (getattr(state, "town_map", None) or {}).get("stream")
    if not s or getattr(state, "room", None):
        return None
    fl = state.game.story_manager.story_flags
    if not all(fl.get(f) for f in s.get("while") or []) or (s.get("until") and fl.get(s["until"])):
        return None
    return s


def found(state, s):
    fl = state.game.story_manager.story_flags
    return sum(1 for f in s.get("flags") or [] if fl.get(f))


def need(s):
    return int(s.get("need") or len(s.get("flags") or []) or 1)


def hint(state, s):
    n = found(state, s)
    if n >= need(s):
        return s.get("done") or ""
    hs = s.get("hints") or []
    return hs[min(n, len(hs) - 1)] if hs else ""


def tick(state):
    """Each frame: the chat moves on, and a find puts the chat's cheer in."""
    s = spec(state)
    if s is None:
        return
    st = state.__dict__.setdefault("_stream", {"t": 0, "chat": [], "seen": None, "flash": 0, "ci": 0, "fi": 0})
    n = found(state, s)
    if st["seen"] is None:
        st["seen"] = n
    if n > st["seen"]:
        fc = s.get("found_chat") or []
        for _ in range(n - st["seen"]):
            if fc:
                st["chat"].append(list(fc[st["fi"] % len(fc)]))
                st["fi"] += 1
        st["seen"], st["flash"] = n, 90
    st["t"] += 1
    st["flash"] = max(0, st["flash"] - 1)
    ch = s.get("chat") or []
    if ch and st["t"] % CHAT_EVERY == 1:
        st["chat"].append(list(ch[st["ci"] % len(ch)]))
        st["ci"] += 1
    del st["chat"][:-CHAT_SHOWN]


def rect(state, view, s=None):
    s = s or spec(state)
    small = getattr(state, "_stream_small", False)
    return pygame.Rect(view.right - WIDE - 12, view.top + 12, WIDE, 34 if small else 236)


def tap(state, view, pos):
    """True when the tap was on the stream window (it folds or opens)."""
    s = spec(state)
    if s is None or not rect(state, view, s).collidepoint(pos):
        return False
    state._stream_small = not getattr(state, "_stream_small", False)
    return True


def _fit(text, font, w):
    """text, cut with "..." to fit w."""
    text = str(text)
    if font.size(text)[0] <= w:
        return text
    while text and font.size(text + "...")[0] > w:
        text = text[:-1]
    return text.rstrip() + "..."


def _wrap(text, font, w):
    out, line = [], ""
    for word in str(text).split():
        t = (line + " " + word).strip()
        if font.size(t)[0] <= w or not line:
            line = t
        else:
            out.append(line)
            line = word
    if line:
        out.append(line)
    return out


_HOST = {}


def _host_img(name, size):
    k = (name, size)
    if k not in _HOST:
        try:
            img = pygame.image.load(f"assets/graphics/sprites/trainers/{name}").convert_alpha()
            box = img.get_bounding_rect()
            img = img.subsurface(box) if box.w and box.h else img
            sc = size / max(img.get_width(), img.get_height())
            _HOST[k] = pygame.transform.smoothscale(img, (max(1, int(img.get_width() * sc)), max(1, int(img.get_height() * sc))))
        except (pygame.error, FileNotFoundError, ValueError):
            _HOST[k] = None
    return _HOST[k]


def draw(state, screen, fonts, view):
    s = spec(state)
    if s is None:
        return
    st = getattr(state, "_stream", None) or {"t": 0, "chat": [], "flash": 0}
    r = rect(state, view, s)
    panel = pygame.Surface(r.size, pygame.SRCALPHA)
    pygame.draw.polygon(panel, (16, 18, 28, 228), theme.chamfer(pygame.Rect(0, 0, *r.size), 10, tl=False))
    screen.blit(panel, r.topleft)
    pygame.draw.polygon(screen, STREAM_ACCENT if st["flash"] % 20 < 10 and st["flash"] else (70, 76, 100),
                        theme.chamfer(r, 10, tl=False), 2)
    cap, lab = fonts["caption"], fonts["label"]
    # the top bar: LIVE (it blinks), the title, the viewers
    live = cap.render("LIVE", True, (255, 255, 255))
    lr = live.get_rect(topleft=(r.x + 10, r.y + 8)).inflate(12, 4)
    pygame.draw.rect(screen, LIVE_RED if (st["t"] // 30) % 2 == 0 else theme.shade(LIVE_RED, 0.75), lr, border_radius=6)
    screen.blit(live, live.get_rect(center=lr.center))
    n, want = found(state, s), need(s)
    viewers = 1200 + n * 537 + int(40 * math.sin(st["t"] / 47.0))
    eye = cap.render(f"{viewers:,}", True, theme.TEXT_DIM)   # (the viewers, a little eye before them)
    er = screen.blit(eye, eye.get_rect(topright=(r.right - 10, r.y + 9)))
    pygame.draw.ellipse(screen, theme.TEXT_DIM, (er.x - 18, er.centery - 4, 13, 8), 1)
    pygame.draw.circle(screen, theme.TEXT_DIM, (er.x - 12, er.centery), 2)
    room = (r.right - 10 - eye.get_width() - 26) - (lr.right + 8)
    screen.blit(cap.render(_fit(s.get("title") or "LIVE", cap, room), True, theme.TEXT), (lr.right + 8, r.y + 9))
    if getattr(state, "_stream_small", False):
        return
    # the host, and how many you've found
    y = r.y + 36
    host = _host_img(s["host_sprite"], 52) if s.get("host_sprite") else None
    x = r.x + 10
    if host is not None:
        hb = pygame.Rect(x, y, 56, 56)
        pygame.draw.rect(screen, (40, 44, 64), hb, border_radius=8)
        screen.blit(host, host.get_rect(center=hb.center))
        x = hb.right + 10
    theme.shadow_text(screen, s.get("host") or "", lab, x, y + 2, color=STREAM_ACCENT)
    theme.shadow_text(screen, f"FOUND {min(n, want)}/{want}", lab, x, y + 28,
                      color=theme.POKEMON if n >= want else theme.TEXT)
    dots_x = x + lab.size(f"FOUND {want}/{want}")[0] + 12
    per = max(1, min(want, (r.right - 12 - dots_x) // 12))
    for i in range(min(want, per)):
        c = theme.POKEMON if i < n else (70, 76, 100)
        pygame.draw.circle(screen, c, (dots_x + i * 12 + 4, y + 40), 4)
    # the hint
    y += 64
    for ln in _wrap(hint(state, s), cap, r.w - 20)[:2]:
        theme.shadow_text(screen, ln, cap, r.x + 10, y, color=(255, 236, 150))
        y += cap.get_height() + 1
    # the chat (below the hint)
    y = max(y + 10, r.bottom - 10 - CHAT_SHOWN * (cap.get_height() + 2))
    pygame.draw.line(screen, (60, 64, 86), (r.x + 10, y - 5), (r.right - 10, y - 5), 1)
    for who, line in st["chat"][-CHAT_SHOWN:]:
        nm = cap.render(f"{who}:", True, theme.TEXT_LABEL)
        screen.blit(nm, (r.x + 10, y))
        rest = r.w - 26 - nm.get_width()
        screen.blit(cap.render(_fit(line, cap, rest), True, theme.TEXT), (r.x + 16 + nm.get_width(), y))
        y += cap.get_height() + 2
