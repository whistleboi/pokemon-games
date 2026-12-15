"""The MENU on the region's own device (12-15, Systems 2; Jordan's mockups in pokemon-games/sources/devices, cut out by
kanto_handoff/device_tools/cut_device.py): you look down, and the device comes up from the bottom of the screen. Everything
the MENU has is on its screen; what the device itself does (map, radio, phone) has a live card of its own there.

Built region by region. Now: Johto's Pokegear, once you carry it (without it, and in the other regions, the pop-up list:
home_menu.py). A device is an entry of DEVICES: its picture (1280 x 720), where its screen is, its own printed buttons
(tapping one opens what it says), its colours, which entries get a card, and where.
Check: dev/checks/device_menu_body.py (bash dev/checks/run.sh device_menu)."""
import datetime
import os

import pygame

from src.config import FPS
from src.states.systems.home_menu import HomeMenuState
from src.ui import theme
from src.ui.panels import CommandButton

RISE, SINK = int(FPS * 0.45), int(FPS * 0.25)   # (frames up, and down again)
LOOK = 0.24                                     # (how far you look down: this much of the view's top is out of sight)
_PICS = {}

DEVICES = {
    "JOHTO": {"item": "POKEGEAR", "pic": "pokegear.png", "title": "POKEGEAR",
              "screen": (265, 143, 750, 448),
              "keys": {"MAP": (436, 611, 95, 29), "RADIO": (540, 611, 95, 29), "PHONE": (644, 611, 95, 29), "CLOCK": (748, 611, 95, 29)},
              "cards": {"MAP": (10, 52, 312, 226), "RADIO": (10, 286, 312, 60), "PHONE": (10, 354, 312, 84)},
              "grid": (332, 52, 408, 386),
              "back": (16, 32, 52), "card": (26, 48, 76), "line": (72, 118, 166), "lit": (110, 200, 255), "ink": (236, 242, 250),
              "dim": (150, 176, 206)},
}


def device_for(game):
    """The device you open the MENU on here, or None (the pop-up list)."""
    story = game.story_manager
    d = DEVICES.get(str(story.get_current_region() or "").upper())
    return d if d and story.inventory.get(d["item"], 0) > 0 else None


def menu_for(game, state, entries, mission=None):
    """The MENU: on the region's device if you carry it, else the pop-up list."""
    d = device_for(game)
    return DeviceMenuState(game, state, entries, d, mission) if d else HomeMenuState(game, state, entries, mission=mission)


def _pic(game, name):
    if name not in _PICS:
        _PICS[name] = pygame.image.load(os.path.join(game.assets.assets_dir, "graphics", "devices", name)).convert_alpha()
    return _PICS[name]


class DeviceMenuState(HomeMenuState):
    def __init__(self, game, previous_state, entries, device, mission=None):
        super().__init__(game, previous_state, entries, mission)
        self.dev = device
        self.body = _pic(game, device["pic"])
        self.t, self.closing = 0, None
        sx, sy, sw, sh = device["screen"]
        self.glass = pygame.Rect(sx, sy, sw, sh)
        self.panel = self.body.get_bounding_rect()
        put = lambda r: pygame.Rect(r).move(sx, sy)
        self.cards = {k: put(r) for k, r in device["cards"].items()}
        grid, rest = put(device["grid"]), []
        for b in self.tiles:
            if b.label in self.cards:
                b.rect = pygame.Rect(self.cards[b.label])
            else:
                rest.append(b)
        self.empty = {k: r for k, r in self.cards.items() if not any(b.label == k for b in self.tiles)}   # (not yours yet)
        self.cards = {k: r for k, r in self.cards.items() if k not in self.empty}
        rest.append(self.btn_close)
        self.btn_close.label = "CLOSE"
        rows, gap = (len(rest) + 1) // 2, 6
        rh = min(52, (grid.h - (rows - 1) * gap) // rows)
        cw = (grid.w - 8) // 2
        for i, b in enumerate(rest):
            b.rect = pygame.Rect(grid.x + (i % 2) * (cw + 8), grid.y + (i // 2) * (rh + gap), cw, rh)
        self.rest = rest
        self._look = {}
        self._parts = {}

    # ---------------------------------------------------------------- up and down
    def start(self):
        super().start()
        kb = getattr(self.game, "keyboard", None)
        if kb is not None and kb.active:   # (arrows or a pad: the cursor waits on POKEMON)
            kb.focus = (id(self.tiles[0]), pygame.Rect(self.tiles[0].rect))
        self._parts = {}   # (the cards as things are now: a new station, a new number)

    def close(self):
        """Down again, then the map. Pressed twice: at once."""
        if self.closing is None and self.t >= RISE // 2:
            self.closing = 0
            return
        super().close()

    def update(self):
        if self.closing is not None:
            self.closing += 1
            if self.closing >= SINK:
                self.closing = SINK
                super().close()
            return
        self.t = min(RISE, self.t + 1)

    def up(self):
        """How far up it is, 0 to 1."""
        if self.closing is not None:
            return (1 - self.closing / SINK) ** 2
        return 1 - (1 - self.t / RISE) ** 3

    # ---------------------------------------------------------------- keys and taps
    def handle_events(self, events):
        for e in events:
            if self.quitting:
                if e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE:
                    self.cancel_quit()
                elif any(b.handle_event(e) for b in self.quit_buttons):
                    return
                continue
            if self.closing is not None:
                continue
            if e.type == pygame.KEYDOWN and e.key in (pygame.K_ESCAPE, pygame.K_m):
                return self.close()
            if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                word = next((k for k, r in self.dev["keys"].items() if pygame.Rect(r).collidepoint(e.pos)), None)
                if word == "CLOCK":   # (a 12 or 24 hour clock)
                    flags = self.game.story_manager.story_flags
                    flags["clock_24h"] = not flags.get("clock_24h")
                    return
                tile = next((b for b in self.tiles if b.label == word), None)
                if tile is not None:
                    return tile.callback()
                if not self.panel.collidepoint(e.pos):
                    return self.close()

    # ---------------------------------------------------------------- drawing
    def _ground(self, k):
        """The map as you look down at it: nearer, and darker."""
        step = round(k * 20)
        if step not in self._look:
            w, h = self.backdrop.get_size()
            s = 1 - LOOK * step / 20
            cut = self.backdrop.subsurface((int(w * (1 - s) / 2), int(h * (1 - s)), int(w * s), int(h * s)))
            img = pygame.transform.smoothscale(cut, (w, h))
            img.fill((255 - 130 * step // 20,) * 3, special_flags=pygame.BLEND_MULT)
            self._look = {step: img}
        return self._look[step]

    def draw(self):
        screen, k = self.game.screen, self.up()
        screen.blit(self._ground(k), (0, 0))
        full = k >= 1
        to = screen if full else pygame.Surface(screen.get_size(), pygame.SRCALPHA)
        to.blit(self.body, (0, 0))
        self._draw_screen(to)
        if not full:
            screen.blit(to, (0, int(screen.get_height() * (1 - k))))
        if self.quitting:
            shade = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
            shade.fill((0, 0, 0, 170))
            screen.blit(shade, (0, 0))
            for b in self.quit_buttons:
                b.draw(screen)

    def _fit(self, text, font, w):
        text = str(text)
        while text and font.size(text)[0] > w:
            text = text[:-1]
        return text

    def _text(self, to, text, font, x, y, color, w=None, right=False):
        img = font.render(self._fit(text, font, w) if w else str(text), True, color)
        to.blit(img, (x - img.get_width() if right else x, y))
        return img.get_width()

    def _draw_screen(self, to):
        d, f, g = self.dev, self.game.assets.fonts, self.glass
        pygame.draw.rect(to, d["back"], g)
        bar = pygame.Rect(g.x, g.y, g.w, 42)
        pygame.draw.rect(to, theme.shade(d["card"], 1.15), bar)
        pygame.draw.line(to, d["line"], bar.bottomleft, (bar.right - 1, bar.bottom), 2)
        self._text(to, d["title"], f["label"], g.x + 14, g.y + 10, d["ink"])
        now = datetime.datetime.now()
        day = now.strftime("%a ").upper() + ("%d:%02d" % (now.hour, now.minute) if self.game.story_manager.story_flags.get("clock_24h") else
                                             "%d:%02d %s" % (now.hour % 12 or 12, now.minute, "AM" if now.hour < 12 else "PM"))
        w = self._text(to, day, f["label"], g.right - 14, g.y + 10, d["ink"], right=True)
        area = self.game.story_manager.get_current_area_data() or {}
        place = theme.pokemon_word(area.get("route_name") or str(self.game.story_manager.current_area_key).replace("_", " ").title())
        self._text(to, place, f["caption"], g.right - 34 - w, g.y + 13, d["dim"], w=300, right=True)
        for word, r in self.empty.items():
            pygame.draw.rect(to, theme.shade(d["card"], 0.8), r, border_radius=6)
            self._text(to, word + " - not yet", f["caption"], r.x + 12, r.y + 8, d["dim"])
        mouse = pygame.mouse.get_pos()
        for b in self.tiles:
            if b.label in self.cards:
                self._panel(to, b.rect, b.rect.collidepoint(mouse))
                getattr(self, "_card_" + b.label.lower())(to, b.rect)
        for b in self.rest:
            self._panel(to, b.rect, b.rect.collidepoint(mouse))
            col = (196, 78, 78) if b is self.btn_close else theme.theme_color(b.bg_color)
            pygame.draw.rect(to, col, (b.rect.x + 2, b.rect.y + 2, 5, b.rect.h - 4), border_radius=2)
            tx = b.rect.x + 14
            if b is not self.btn_close:
                ic = self._icon(b, b.rect.h - 12)
                to.blit(ic, ic.get_rect(center=(b.rect.x + 14 + (b.rect.h - 12) // 2, b.rect.centery)))
                tx += b.rect.h - 4
            font = f["label"] if f["label"].size(b.label)[0] <= b.rect.right - tx - 4 else f["caption"]
            self._text(to, b.label, font, tx, b.rect.centery - font.get_height() // 2, d["ink"])

    def _panel(self, to, r, hot):
        d = self.dev
        pygame.draw.rect(to, theme.shade(d["card"], 1.35) if hot else d["card"], r, border_radius=6)
        pygame.draw.rect(to, d["lit"] if hot else d["line"], r, 2, border_radius=6)

    def _icon(self, b, size):
        key = ("icon", b.label, size)
        if key not in self._parts:
            from src.states.menu_grid import _glyph
            ic = _glyph(b.label, 56, self.game)
            if b.label == "STATS":   # (its bars' ink is too dark on the device)
                ic.fill((70, 70, 70, 0), special_flags=pygame.BLEND_RGBA_ADD)
            ic = ic.subsurface(ic.get_bounding_rect())
            k = size / max(ic.get_size())
            self._parts[key] = pygame.transform.smoothscale(ic, (max(1, int(ic.get_width() * k)), max(1, int(ic.get_height() * k))))
        return self._parts[key]

    # ---------------------------------------------------------------- what the device does
    def _card_map(self, to, r):
        """The region's own town map, and where you are on it."""
        if "map" not in self._parts:
            from src.states.region_map import RegionMapState
            m = RegionMapState(self.game, self)
            inner = r.inflate(-8, -8)
            img = spot = None
            if m.map_img:
                k = min(inner.w / m.map_rect.w, inner.h / m.map_rect.h)
                img = pygame.transform.smoothscale(m.map_img, (int(m.map_rect.w * k), int(m.map_rect.h * k)))
                at = dict(m.towns()).get(self.game.story_manager.current_area_key)
                if at:
                    spot = ((at[0] - m.map_rect.x) * k, (at[1] - m.map_rect.y) * k)
            self._parts["map"] = img, spot
        img, spot = self._parts["map"]
        f = self.game.assets.fonts
        if img is None:
            self._text(to, "MAP", f["label"], r.x + 14, r.y + 10, self.dev["ink"])
            return
        box = img.get_rect(center=r.center)
        to.blit(img, box)
        if spot and (pygame.time.get_ticks() // 400) % 2:
            at = (int(box.x + spot[0]), int(box.y + spot[1]))
            pygame.draw.circle(to, (226, 60, 60), at, 7)
            pygame.draw.circle(to, (255, 255, 255), at, 7, 2)
        self._tag(to, r, "MAP")

    def _tag(self, to, r, word):
        f = self.game.assets.fonts["caption"]
        tag = pygame.Rect(r.x + 2, r.y + 2, f.size(word)[0] + 16, f.get_height() + 4)
        pygame.draw.rect(to, theme.shade(self.dev["card"], 1.15), tag, border_bottom_right_radius=8, border_top_left_radius=5)
        self._text(to, word, f, tag.x + 8, tag.y + 2, self.dev["ink"])

    def _card_radio(self, to, r):
        """The station that's on, and its wave."""
        import math
        from src.world import radio
        f, d, story = self.game.assets.fonts, self.dev, self.game.story_manager
        on = story.story_flags.get("radio_station")
        names = dict(radio.channels(self.game))
        names.update({"march": "POKEMON MARCH", "lullaby": "POKEMON LULLABY"})
        self._text(to, "RADIO", f["caption"], r.x + 12, r.y + 8, d["dim"])
        self._text(to, names.get(on, "OFF"), f["label"], r.x + 12, r.y + 30, d["ink"], w=190)
        t, x0, w = pygame.time.get_ticks() / 260, r.right - 98, 84
        pts = [(x0 + i, r.centery + (math.sin(i / 5 + t) * 12 * math.sin(math.pi * i / w) if names.get(on) else 0)) for i in range(0, w, 2)]
        pygame.draw.lines(to, d["lit"], False, pts, 2)

    def _card_phone(self, to, r):
        """Whose numbers you have: anyone ready for a rematch first."""
        from src.world import phone
        f, d = self.game.assets.fonts, self.dev
        if "phone" not in self._parts:
            book = phone.book(self.game)
            ready = [b for b in book if "rematch" in b[2].lower() and "ready" in b[2].lower()]
            self._parts["phone"] = (ready + [b for b in book if b not in ready], len(ready), len(book))
        book, ready, n = self._parts["phone"]
        self._text(to, "PHONE", f["caption"], r.x + 12, r.y + 7, d["dim"])
        self._text(to, "%d number%s" % (n, "" if n == 1 else "s"), f["caption"], r.right - 12, r.y + 7, d["dim"], right=True)
        for i, (name, where, _line) in enumerate(book[:2]):
            y = r.y + 30 + i * 24
            w = self._text(to, "READY" if i < ready else where, f["caption"], r.right - 12, y, d["lit"] if i < ready else d["dim"], w=150, right=True)
            self._text(to, name, f["caption"], r.x + 12, y, d["ink"], w=r.w - 36 - w)
        if not book:
            self._text(to, "No numbers yet", f["caption"], r.x + 12, r.y + 30, d["ink"])
