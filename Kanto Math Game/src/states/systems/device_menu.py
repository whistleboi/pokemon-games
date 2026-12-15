"""The MENU on the region's own device (12-15, Systems 2; Jordan's mockups in pokemon-games/sources/devices, cut out by
kanto_handoff/device_tools/cut_device.py): you look down, and the device comes up from the bottom of the screen. Everything
the MENU has is on its screen; what the device itself does (map, radio, phone) has a live card of its own there.

A region's device comes once you carry it ("item": the Bag's, or "flag" / "when"); without it, the pop-up list (home_menu.py).
A device is an entry of DEVICES: its picture (1280 x 720), its screen (or screens: the Pokedex has two), its own printed buttons
(tapping one opens what it says), its colours, and its cards: label -> (x, y, w, h[, drawing]) from the screen's corner, the
drawing being _card_<name>. "extra": entries only the device has (EXTRA below: the C-Gear, the Holo Caster, the P*DA's mail...).
Check: dev/checks/device_menu_body.py (bash dev/checks/run.sh device_menu)."""
import datetime
import os
from math import pi as math_pi

import pygame

from src.config import FPS
from src.states.systems.home_menu import HomeMenuState
from src.ui import theme
from src.ui.panels import CommandButton

RISE, SINK = int(FPS * 0.45), int(FPS * 0.25)   # (frames up, and down again)
LOOK = 0.24                                     # (how far you look down: this much of the view's top is out of sight)
_PICS = {}

BLUE = {"back": (16, 32, 52), "card": (26, 48, 76), "line": (72, 118, 166), "lit": (110, 200, 255), "ink": (236, 242, 250), "dim": (150, 176, 206)}
KANTO = {"pic": "pokedex.png", "title": "POKEDEX", "screen": (160, 115, 407, 527), "screens": [(713, 115, 409, 527)], "keys": {},
         "cards": {"MAP": (8, 50, 391, 224), "POKEDEX": (8, 282, 391, 237, "dex")}, "grid": (561, 52, 393, 467),
         **BLUE, "back": (14, 38, 54), "card": (20, 56, 78), "line": (70, 150, 176)}
PHONE = {"pic": "rotom_phone.png", "title": "ROTOM PHONE", "screen": (280, 166, 798, 458), "under": (198, 161, 886, 469), "corner": 20, "keys": {}}

DEVICES = {
    "KANTO": KANTO, "SEVII": KANTO, "ORANGE": KANTO, "DECOLORE": KANTO,
    "JOHTO": {"item": "POKEGEAR", "pic": "pokegear.png", "title": "POKEGEAR",
              "screen": (265, 143, 750, 448),
              "keys": {"MAP": (436, 611, 95, 29), "RADIO": (540, 611, 95, 29), "PHONE": (644, 611, 95, 29), "CLOCK": (748, 611, 95, 29)},
              "cards": {"MAP": (10, 52, 312, 226), "RADIO": (10, 286, 312, 60), "PHONE": (10, 354, 312, 84)},
              "grid": (332, 52, 408, 386), **BLUE},
    "HOENN": {"item": "POKE_NAV", "pic": "pokenav.png", "title": "POKENAV PLUS", "screen": (247, 147, 786, 430), "keys": {},
              "cards": {"MAP": (10, 52, 240, 240), "PHONE": (10, 300, 240, 120), "POKEMON": (258, 52, 206, 368, "condition")},
              "grid": (472, 52, 304, 368), **BLUE, "back": (16, 34, 42), "card": (24, 54, 64), "line": (64, 138, 148), "lit": (112, 232, 214)},
    "SINNOH": {"flag": "got_poketch", "pic": "poketch.png", "title": "POKETCH", "screen": (271, 151, 738, 444),
               "keys": {"POKETCH": (1066, 326, 36, 78)},
               "cards": {"POKETCH": (10, 52, 300, 122, "watch"), "POKEMON": (10, 182, 300, 118, "party"), "JOURNAL": (10, 308, 300, 126, "goal")},
               "grid": (320, 52, 408, 382), "back": (22, 62, 60), "card": (170, 228, 208), "line": (84, 158, 142), "lit": (244, 255, 250),
               "ink": (14, 48, 46), "dim": (48, 96, 88)},
    "UNOVA": {"item": "C_GEAR", "pic": "cgear.png", "title": "C-GEAR", "screen": (101, 67, 1078, 596), "keys": {}, "extra": ["C-GEAR"], "season": True,
              "cards": {"C-GEAR": (14, 56, 392, 142, "cgear"), "MAP": (14, 208, 392, 230), "JOURNAL": (14, 448, 392, 134, "goal")},
              "tint": {"C-GEAR": (38, 190, 178), "MAP": (64, 140, 226), "JOURNAL": (226, 86, 62)},
              "grid": (418, 56, 646, 526), "cols": 3, "row": 68, **BLUE, "back": (20, 26, 38), "card": (36, 46, 64), "line": (88, 106, 136)},
    "KALOS": {"item": "HOLO_CASTER", "pic": "kalos.png", "title": "PSS", "screen": (180, 126, 920, 497), "keys": {"HOME": (1134, 340, 38, 38)},
              "extra": ["HOLO CASTER", "O-POWERS"],
              "cards": {"HOLO CASTER": (10, 52, 294, 214, "holo"), "AMIE": (313, 52, 294, 214), "TRAINING": (616, 52, 294, 214)},
              "tint": {"HOLO CASTER": (58, 134, 214), "AMIE": (222, 92, 134), "TRAINING": (218, 152, 48)},
              "grid": (10, 276, 900, 212), "cols": 5, **BLUE, "back": (22, 28, 46), "card": (38, 48, 78), "line": (92, 112, 160)},
    "ALOLA": {"flag": "sm_rotom_dex", "pic": "rotom_dex.png", "title": "ROTOM DEX", "screen": (404, 238, 474, 474), "bar": 30, "keys": {},
              "cards": {"MAP": (8, 36, 280, 152), "JOURNAL": (296, 36, 170, 152, "goal")}, "grid": (8, 196, 458, 272), "cols": 3, "small": True, "foot": 16, **BLUE},
    "GALAR": {**PHONE, "cards": {"MAP": (10, 52, 300, 186), "POKEMON": (10, 246, 300, 98, "party"), "BADGES": (10, 352, 300, 96, "trainer")},
              "grid": (320, 52, 468, 396), **BLUE, "back": (20, 28, 42), "card": (34, 46, 66), "line": (84, 104, 136)},
    "PALDEA": {**PHONE, "item": "ROTOM_PHONE", "extra": ["ROTOM PHONE"],
               "cards": {"MAP": (10, 52, 300, 186), "POKEMON": (10, 246, 300, 98, "party"), "ROTOM PHONE": (10, 352, 300, 96, "trainer")},
               "grid": (320, 52, 468, 396), "back": (34, 22, 46), "card": (56, 38, 74), "line": (124, 92, 158), "lit": (255, 190, 90),
               "ink": (246, 238, 250), "dim": (190, 168, 208)},
    "HISUI": {"pic": "arc_phone.png", "title": "ARC PHONE", "screen": (467, 59, 346, 611), "bar": 30, "keys": {},
              "cards": {"MAP": (8, 36, 330, 196, "land"), "JOURNAL": (8, 238, 330, 78, "goal")}, "grid": (8, 322, 330, 284), "small": True, "foot": 12,
              "back": (18, 34, 56), "card": (30, 52, 80), "line": (176, 146, 84), "lit": (250, 220, 140), "ink": (246, 236, 210), "dim": (196, 182, 146)},
    "ORRE": {"pic": "pda.png", "title": "P*DA", "screen": (202, 134, 877, 498), "extra": ["SNAG LIST", "MAIL"],
             "keys": {"POKEDEX": (98, 204, 60, 38), "SNAG LIST": (98, 251, 60, 38), "MAIL": (98, 298, 60, 38), "JOURNAL": (98, 345, 60, 38)},
             "cards": {"SNAG LIST": (10, 52, 400, 284, "shadows"), "MAIL": (10, 344, 400, 144)}, "grid": (420, 52, 447, 436),
             "back": (6, 26, 16), "card": (14, 46, 30), "line": (52, 124, 80), "lit": (124, 246, 160), "ink": (214, 250, 224), "dim": (120, 186, 142)},
}


def _cgear(menu):
    from src.world import funfest
    funfest.cgear(menu, menu._back_to_bag)


def _holo(menu):
    from src.world import kalos_story
    kalos_story.holo_caster(menu, menu._back_to_bag)


def _opowers(menu):
    from src.world import kalos_opowers
    kalos_opowers.use_item(menu, menu._back_to_bag)


def _rotom_phone(menu):
    from src.world import paldea_phone
    paldea_phone.use(menu)


def _pda(tab):
    def go(menu):
        from src.states.systems.journal import JournalState
        menu.game.change_state(JournalState(menu.game, menu, tab))
    return go


# label: (what it opens, the item it needs if not always yours, the colour of its stripe)
EXTRA = {"C-GEAR": (_cgear, "C_GEAR", theme.RUN), "HOLO CASTER": (_holo, "HOLO_CASTER", theme.RUN), "O-POWERS": (_opowers, "O_POWERS", theme.MEGA),
         "ROTOM PHONE": (_rotom_phone, "ROTOM_PHONE", theme.FIGHT), "MAIL": (_pda("mail"), "MAIL", theme.RUN), "SNAG LIST": (_pda("snag"), "SNAG_MACHINE", theme.MEGA)}


# label: a Pokemon's number (its party icon), a device's picture or an item's
ICONS = {"PHONE": "pokegear.png", "RADIO": "pokegear.png", "POKETCH": "poketch.png", "C-GEAR": "cgear.png", "HOLO CASTER": "kalos.png", "ROTOM PHONE": "rotom_phone.png",
         "O-POWERS": "AUX_POWER", "ROTO LOTO": 479, "STOUTLAND": 508, "PELAGO": "PLUMP_BEANS", "PLAZA": 741, "CAMP": "TIN_OF_BEANS", "MAIL": "WAVE_MAIL"}


def device_for(game):
    """The device you open the MENU on here, or None (the pop-up list)."""
    story = game.story_manager
    d = DEVICES.get(str(story.get_current_region() or "").upper())
    if not d or (d.get("item") and story.inventory.get(d["item"], 0) <= 0) or (d.get("flag") and not story.story_flags.get(d["flag"])):
        return None
    return d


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
        entries = list(entries)
        at = next((i for i, e in enumerate(entries) if e[0] == "SAVE"), len(entries))
        for label in device.get("extra", ()):   # (what only the device does)
            go, item, col = EXTRA[label]
            if label != "O-POWERS" or game.story_manager.inventory.get(item, 0) > 0:
                entries.insert(at, (label, (lambda go=go: go(self)), col))
        super().__init__(game, previous_state, entries, mission)
        self.dev = device
        self.body = _pic(game, device["pic"])
        self.t, self.closing = 0, None
        sx, sy, sw, sh = device["screen"]
        self.glass = pygame.Rect(sx, sy, sw, sh)
        self.glasses = [self.glass] + [pygame.Rect(r) for r in device.get("screens", ())]
        self.bar_h = device.get("bar", 42)
        self.panel = self.body.get_bounding_rect()
        put = lambda r: pygame.Rect(r[:4]).move(sx, sy)
        self.kinds = {k: (r[4] if len(r) > 4 else k.lower()) for k, r in device["cards"].items()}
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
        cols, gap = device.get("cols", 2), 6
        rows = -(-len(rest) // cols)
        rh = min(device.get("row", 52), (grid.h - (rows - 1) * gap) // rows)
        cw = (grid.w - 8 * (cols - 1)) // cols
        for i, b in enumerate(rest):
            b.rect = pygame.Rect(grid.x + (i % cols) * (cw + 8), grid.y + (i // cols) * (rh + gap), cw, rh)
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

    def _back_to_bag(self, lines=None):
        """Back from something opened off the device (the C-Gear, the Holo Caster...: the Bag's own way, so they work from either)."""
        self.game.change_state(self)
        if lines:
            self.game.show_dialogue(lines)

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
                if word == "HOME":
                    return self.close()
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
        if self.dev.get("under"):   # (a see-through screen: its colour shows from behind)
            pygame.draw.rect(to, self.dev["back"], self.dev["under"])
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
        story = self.game.story_manager
        font, head = (f["caption"] if self.bar_h < 40 else f["label"]), theme.shade(d["card"], 1.15)
        for r in self.glasses:
            if not d.get("under"):
                pygame.draw.rect(to, d["back"], r, border_bottom_left_radius=d.get("foot", 0), border_bottom_right_radius=d.get("foot", 0))
        for r in self.glasses:
            bar = pygame.Rect(r.x, r.y, r.w, self.bar_h)
            pygame.draw.rect(to, head, bar, border_top_right_radius=d.get("corner", 0))
            pygame.draw.line(to, d["line"], bar.bottomleft, (bar.right - 1, bar.bottom), 2)
        ty = lambda ft: g.y + (self.bar_h - ft.get_height()) // 2
        x = g.x + 14 + self._text(to, d["title"], font, g.x + 14, ty(font), d["ink"])
        now = datetime.datetime.now()
        hour = ("%d:%02d" % (now.hour, now.minute) if story.story_flags.get("clock_24h") else
                "%d:%02d %s" % (now.hour % 12 or 12, now.minute, "AM" if now.hour < 12 else "PM"))
        if d.get("season"):   # (Unova's: the C-Gear tells the season)
            from src.world import seasons
            hour += "   " + seasons.season_name().upper()
        last = self.glasses[-1]
        w = self._text(to, now.strftime("%a ").upper() + hour, font, last.right - 14, ty(font), d["ink"], right=True)
        area = story.get_current_area_data() or {}
        place = theme.pokemon_word(area.get("route_name") or str(story.current_area_key).replace("_", " ").title())
        room = min(300, last.right - 34 - w - (x + 14 if last is g else last.x + 14))
        if f["caption"].size(place)[0] <= room or room > 150:   # (a small screen: only a name that fits)
            self._text(to, place, f["caption"], last.right - 34 - w, ty(f["caption"]), d["dim"], w=room, right=True)
        for word, r in self.empty.items():
            pygame.draw.rect(to, theme.shade(d["card"], 0.8), r, border_radius=6)
            self._text(to, word + " - not yet", f["caption"], r.x + 12, r.y + 8, d["dim"])
        mouse = pygame.mouse.get_pos()
        for b in self.tiles:
            if b.label in self.cards:
                self._panel(to, b.rect, b.rect.collidepoint(mouse))
                tint = d.get("tint", {}).get(b.label)
                if tint:   # (the mockup's coloured cards)
                    pygame.draw.rect(to, theme.shade(tint, 0.42), b.rect.inflate(-4, -4), border_radius=5)
                    pygame.draw.rect(to, tint, b.rect, 2, border_radius=6)
                getattr(self, "_card_" + self.kinds[b.label])(to, b.rect)
        for b in self.rest:
            self._panel(to, b.rect, b.rect.collidepoint(mouse))
            col = (196, 78, 78) if b is self.btn_close else theme.theme_color(b.bg_color)
            pygame.draw.rect(to, col, (b.rect.x + 2, b.rect.y + 2, 5, b.rect.h - 4), border_radius=2)
            tx = b.rect.x + 14
            if b is not self.btn_close:
                ic = self._icon(b, b.rect.h - 12)
                to.blit(ic, ic.get_rect(center=(b.rect.x + 14 + (b.rect.h - 12) // 2, b.rect.centery)))
                tx += b.rect.h - 4
            font = f["label"] if not d.get("small") and f["label"].size(b.label)[0] <= b.rect.right - tx - 4 else f["caption"]
            self._text(to, b.label, font, tx, b.rect.centery - font.get_height() // 2, d["ink"])

    def _panel(self, to, r, hot):
        d = self.dev
        pygame.draw.rect(to, theme.shade(d["card"], 1.35) if hot else d["card"], r, border_radius=6)
        pygame.draw.rect(to, d["lit"] if hot else d["line"], r, 2, border_radius=6)

    def _icon(self, b, size):
        key = ("icon", b.label, size)
        if key not in self._parts:
            from src.states.menu_grid import _glyph
            ic = self._own_icon(b.label) or _glyph(b.label, 56, self.game)
            if b.label == "STATS":   # (its bars' ink is too dark on the device)
                ic.fill((70, 70, 70, 0), special_flags=pygame.BLEND_RGBA_ADD)
            ic = ic.subsurface(ic.get_bounding_rect())
            k = size / max(ic.get_size())
            self._parts[key] = pygame.transform.smoothscale(ic, (max(1, int(ic.get_width() * k)), max(1, int(ic.get_height() * k))))
        return self._parts[key]

    def _own_icon(self, label):
        """A picture from the game for what the MENU's drawn icons leave out, or None."""
        how = ICONS.get(label)
        if isinstance(how, int):   # (a Pokemon's party icon)
            from src.minigames.base import icon_frames
            return icon_frames(self.game, how, 56)[0].copy()
        if str(how).endswith(".png"):   # (the device itself)
            pic = _pic(self.game, how)
            return pygame.transform.smoothscale(pic.subsurface(pic.get_bounding_rect()), (56, 36))
        img = self.game.assets.get_item_image(how) if how else None
        return img.copy() if img else None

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

    def _card_land(self, to, r):
        """Hisui: the ground around you on the land's own survey map, with today's outbreaks (src/states/hisui_map.py)."""
        from src.states import hisui_map as hm
        inner = r.inflate(-6, -6)
        if "land" not in self._parts:
            got = None
            me = hm.here(self.game, self.previous_state)
            img = me and hm.pic(self.game, f"land{me[0]}.jpg")
            if img:
                k = .66
                w, h = round(inner.w / k), round(inner.h / k)
                box = pygame.Rect(0, 0, w, h)
                box.center = me[1]
                box.clamp_ip(img.get_rect())
                view = pygame.transform.smoothscale(img.subsurface(box), inner.size)
                at = lambda p: (round((p[0] - box.x) * k), round((p[1] - box.y) * k))
                f = self.game.assets.fonts["caption"]
                for key, p in hm.spots(self.game, me[0]):
                    if box.collidepoint(p):
                        x, y = at(p)
                        pygame.draw.circle(view, hm.INK, (x, y), 4)
                        text = hm.name_of(self.game, key)
                        half = f.size(text)[0] // 2 + 4
                        if abs(x - at(me[1])[0]) + abs(y - at(me[1])[1]) > 30 and 30 < y < inner.h - 24:
                            hm.write(view, f, text, max(half, min(inner.w - half, x)), y + 14)
                for i, p, pid, _key in hm.outbreaks(self.game):
                    if i == me[0] and box.collidepoint(p):
                        badge = hm.mon_icon(self.game, pid, 38)
                        view.blit(badge, badge.get_rect(center=at(p)))
                got = view, at(me[1])
            self._parts["land"] = got
        if self._parts["land"] is None:
            return self._card_map(to, r)
        view, (x, y) = self._parts["land"]
        to.blit(view, inner)
        x, y = inner.x + x, inner.y + y
        you = hm.icon(self.game, "icon_you.png", 32)
        if (pygame.time.get_ticks() // 400) % 2:
            pygame.draw.circle(to, (255, 255, 255), (x, y), 19, 2)
        if you:
            to.blit(you, you.get_rect(center=(x, y)))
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

    def _lead(self):
        return next((p for p in self.game.story_manager.player_team if p is not None and not getattr(p, "is_egg", False)), None)

    def _mon(self, p, size):
        """A Pokemon's picture, fitted to size."""
        key = ("mon", id(p), size)
        if key not in self._parts:
            from src.ui.mon_tags import fit_sprite
            img = self.game.assets.get_pokemon_image(p.id, "normal", bool(getattr(p, "is_shiny", False)))
            self._parts[key] = fit_sprite(img, size, size) if img else pygame.Surface((1, 1), pygame.SRCALPHA)
        return self._parts[key]

    def _lines(self, to, text, font, x, y, color, w, n):
        from src.ui.dialogue import wrap_text
        rows = wrap_text(text, font, w)
        for i, row in enumerate(rows[:n]):
            if i == n - 1 and len(rows) > n:
                row = self._fit(row, font, w - font.size("...")[0]).rstrip(" ,.") + "..."
            self._text(to, row, font, x, y + i * (font.get_height() + 3), color, w=w)

    def _bar(self, to, r, part, color):
        pygame.draw.rect(to, theme.shade(self.dev["card"], 0.55), r, border_radius=3)
        if part > 0:
            pygame.draw.rect(to, color, (r.x, r.y, max(3, int(r.w * min(1, part))), r.h), border_radius=3)

    def _card_dex(self, to, r):
        """The region's Pokedex: how many seen and caught; your first Pokemon in its scanner."""
        f, d = self.game.assets.fonts, self.dev
        if "dex" not in self._parts:
            from src.states.systems.pokedex import region_dex
            story, data = self.game.story_manager, self.game.data.data
            cfg = story.get_region_start(story.get_current_region()) or story.get_region_start()
            ids = set(region_dex(cfg))
            seen = {int(i) for i in data.get("seen_pokemon") or [] if str(i).isdigit()}
            have = {int(v["id"]) for v in (data.get("pokedex") or {}).values() if isinstance(v, dict) and str(v.get("id")).isdigit()}
            self._parts["dex"] = len(ids & (seen | have)), len(ids & have), len(ids)
        seen, have, n = self._parts["dex"]
        c, p = (r.x + 112, r.centery + 12), self._lead()
        t = pygame.time.get_ticks() / 900
        for k, rad in enumerate((84, 62)):
            pygame.draw.circle(to, d["line"], c, rad, 2)
            a = t * (1 if k else -1)
            pygame.draw.arc(to, d["lit"], (c[0] - rad, c[1] - rad, rad * 2, rad * 2), a, a + 1.2, 4)
        if p:
            img = self._mon(p, 110)
            to.blit(img, img.get_rect(center=c))
        x = r.x + 218
        for i, (word, val) in enumerate((("SEEN", seen), ("CAUGHT", have))):
            self._text(to, word, f["caption"], x, r.y + 50 + i * 66, d["dim"])
            self._text(to, "%d" % val, f["button"], x, r.y + 70 + i * 66, d["ink"])
        self._bar(to, pygame.Rect(x, r.bottom - 40, r.right - x - 16, 10), have / max(1, n), d["lit"])
        self._tag(to, r, "POKEDEX")

    def _card_condition(self, to, r):
        """Your first Pokemon's Contest condition."""
        import math
        from src.pokemon.contest import CATEGORIES, CATEGORY_COLOR, MAX_CONDITION
        f, d, p = self.game.assets.fonts, self.dev, self._lead()
        self._tag(to, r, "CONDITION")
        if p is None:
            return
        img = self._mon(p, 96)
        to.blit(img, img.get_rect(center=(r.centerx, r.y + 78)))
        name = self._fit(p.display_name, f["label"], r.w - 20)
        self._text(to, name, f["label"], r.centerx - f["label"].size(name)[0] // 2, r.y + 130, d["ink"])
        cond = getattr(p, "condition", None) or {}
        c, rad = (r.centerx, r.y + 264), 60
        spot = lambda i, k: (c[0] + math.sin(i * math.tau / 5) * rad * k, c[1] - math.cos(i * math.tau / 5) * rad * k)
        for k in (1, 0.66, 0.33):
            pygame.draw.polygon(to, d["line"], [spot(i, k) for i in range(5)], 2 if k == 1 else 1)
        pts = [spot(i, max(0.06, min(1, cond.get(w, 0) / MAX_CONDITION))) for i, w in enumerate(CATEGORIES)]
        pygame.draw.polygon(to, theme.shade(d["lit"], 0.6), pts)
        pygame.draw.polygon(to, d["lit"], pts, 2)
        for i, w in enumerate(CATEGORIES):
            at, sz = spot(i, 1.28), f["caption"].size(w)
            x = max(r.x + 6, min(r.right - 6 - sz[0], at[0] - sz[0] / 2))
            self._text(to, w, f["caption"], x, at[1] - sz[1] / 2, theme.shade(CATEGORY_COLOR[w], 1.3))

    def _card_party(self, to, r):
        """Your team and its HP."""
        from src.minigames.base import icon
        d = self.dev
        self._tag(to, r, "POKEMON")
        team = [p for p in self.game.story_manager.player_team if p is not None][:6]
        w = (r.w - 16) // 6
        for i in range(6):
            box = pygame.Rect(r.x + 8 + i * w, r.y + 28, w - 4, r.h - 36)
            pygame.draw.rect(to, d["line"], box, 1, border_radius=5)
            if i >= len(team):
                continue
            p = team[i]
            egg = getattr(p, "is_egg", False)
            side = min(box.w - 2, box.h - 14)
            if egg:
                pygame.draw.ellipse(to, (240, 232, 208), (box.centerx - 9, box.y + 8, 18, 24))
            else:
                img = icon(self.game, p.id, side)
                to.blit(img, img.get_rect(center=(box.centerx, box.y + side // 2 + 1)))
                k = p.current_hp / max(1, p.get_max_hp())
                self._bar(to, pygame.Rect(box.x + 4, box.bottom - 10, box.w - 8, 6), k, (70, 190, 90) if k > 0.5 else (226, 176, 50) if k > 0.2 else (214, 70, 60))

    def _card_goal(self, to, r):
        """The Journal: what's next."""
        f, d = self.game.assets.fonts, self.dev
        if "goal" not in self._parts:
            from src.world import guide
            m = guide.tracked_mission(self.game)
            self._parts["goal"] = (str(m.get("text") or m.get("title") or ""), str(m.get("desc") or "").split("\n")[0]) if m else ("All done here!", "")
        title, desc = self._parts["goal"]
        self._tag(to, r, "JOURNAL")
        room, lh = r.bottom - 8 - (r.y + 30), f["caption"].get_height() + 3
        big = f["label"] if f["label"].size(title)[0] <= r.w - 24 else f["caption"]
        rows = 2 if big.size(title)[0] > r.w - 24 else 1
        self._lines(to, title, big, r.x + 12, r.y + 28, d["ink"], r.w - 24, rows)
        left = (room - rows * (big.get_height() + 3)) // lh
        if desc and left > 0:
            self._lines(to, desc, f["caption"], r.x + 12, r.y + 30 + rows * (big.get_height() + 3), d["dim"], r.w - 24, left)

    def _card_watch(self, to, r):
        """The Poketch's digital watch, and the steps you've walked."""
        from src.world import poketch
        f, d, story = self.game.assets.fonts, self.dev, self.game.story_manager
        key = ("watch", poketch.clock_text())
        if key not in self._parts:
            img = f["button"].render(key[1], False, d["ink"])
            self._parts[key] = pygame.transform.scale(img, (img.get_width() * 2, img.get_height() * 2))
        img = self._parts[key]
        to.blit(img, img.get_rect(center=(r.centerx, r.y + 62)))
        self._tag(to, r, "POKETCH")
        steps = sum(int((c or {}).get("steps", 0)) for c in (getattr(story, "feat_counts", None) or {}).values())
        self._text(to, f"{steps:,} steps", f["caption"], r.right - 12, r.bottom - 24, d["dim"], right=True)

    def _card_cgear(self, to, r):
        """The C-Gear: the Entralink, the Pass Power that's on, a Funfest Mission."""
        from src.world import funfest
        f, d, story = self.game.assets.fonts, self.dev, self.game.story_manager
        c, t = (r.x + 70, r.centery + 8), pygame.time.get_ticks() / 500
        pygame.draw.circle(to, (230, 250, 248), c, 6)
        for k in range(1, 4):   # (its wireless waves)
            on = int(t) % 4 >= k
            for a in (-0.7, math_pi - 0.7):
                pygame.draw.arc(to, (124, 240, 226) if on else (44, 120, 114), (c[0] - k * 14, c[1] - k * 14, k * 28, k * 28), a, a + 1.4, 4)
        on = story.story_flags.get("pp_on") or {}
        lines = ["Entralink"]
        if funfest.power(story, on.get("kind", "")) is not None:
            lines.append(f"{on.get('label')} is on")
        held = len(story.story_flags.get("pp_held") or [])
        lines.append(f"{held} Pass Power{'' if held == 1 else 's'} to use" if held else "No Pass Powers yet")
        if funfest.active(story):
            lines.append("Funfest Mission under way")
        self._tag(to, r, "C-GEAR")
        for i, ln in enumerate(lines[:4]):
            self._text(to, ln, f["label"] if i == 0 else f["caption"], r.x + 138, r.y + 34 + i * 25, d["ink"] if i == 0 else d["dim"], w=r.w - 150)

    def _card_holo(self, to, r):
        """The Holo Caster's newest clip."""
        from src.world.kalos_story import HOLO_CLIPS
        f, d, flags = self.game.assets.fonts, self.dev, self.game.story_manager.story_flags
        have = [title for flag, title, _own in HOLO_CLIPS if flags.get(flag)]
        if "holo" not in self._parts:   # (Professor Sycamore, in light)
            sheet = pygame.image.load(os.path.join(self.game.assets.assets_dir, "graphics", "dungeon", "characters", "kalos", "kx_sycamore.png")).convert_alpha()
            img = sheet.subsurface((0, 0, sheet.get_width() // 4, sheet.get_height() // 4))
            img = pygame.transform.scale(img.subsurface(img.get_bounding_rect()), [2 * v for v in img.get_bounding_rect().size])
            img.fill((90, 190, 255, 210), special_flags=pygame.BLEND_RGBA_MULT)
            img.fill((30, 60, 80, 0), special_flags=pygame.BLEND_RGBA_ADD)
            self._parts["holo"] = img
        img, c = self._parts["holo"], (r.centerx, r.y + 92)
        for k in range(3):   # (its light)
            rad = 34 + k * 14 + (pygame.time.get_ticks() // 60) % 14
            pygame.draw.circle(to, theme.shade(self.dev["tint"]["HOLO CASTER"], 1 - k * 0.2), c, rad, 2)
        if have:
            to.blit(img, img.get_rect(center=c))
        self._tag(to, r, "HOLO CASTER")
        self._text(to, f"{len(have)} Holo Clip{'' if len(have) == 1 else 's'}", f["caption"], r.x + 14, r.bottom - 48, d["ink"])
        self._text(to, have[-1] if have else "Nobody has called yet", f["caption"], r.x + 14, r.bottom - 26, d["dim"], w=r.w - 28)

    def _card_amie(self, to, r):
        """Your first Pokemon, and how much it likes you."""
        from src.pokemon import affection
        f, d, p = self.game.assets.fonts, self.dev, self._lead()
        self._tag(to, r, "AMIE")
        if p is None:
            return
        img = self._mon(p, 124)
        to.blit(img, img.get_rect(center=(r.centerx, r.y + 92)))
        self._text(to, p.display_name, f["caption"], r.x + 14, r.bottom - 38, d["ink"], w=110)
        n = affection.hearts(p)
        for i in range(5):
            x, y, col = r.right - 130 + i * 24, r.bottom - 32, (250, 110, 150) if i < n else theme.shade(self.dev["tint"]["AMIE"], 0.7)
            pygame.draw.circle(to, col, (x + 5, y + 5), 6)
            pygame.draw.circle(to, col, (x + 14, y + 5), 6)
            pygame.draw.polygon(to, col, [(x - 1, y + 7), (x + 20, y + 7), (x + 9, y + 18)])

    def _card_training(self, to, r):
        """Your first Pokemon's effort, stat by stat."""
        f, d, p = self.game.assets.fonts, self.dev, self._lead()
        self._tag(to, r, "SUPER TRAINING")
        rows = (("HP", "HP"), ("ATTACK", "ATK"), ("DEFENSE", "DEF"), ("SP_ATK", "SP. ATK"), ("SP_DEF", "SP. DEF"), ("SPEED", "SPEED"))
        for i, (stat, word) in enumerate(rows):
            y = r.y + 38 + i * 28
            self._text(to, word, f["caption"], r.x + 14, y, d["ink"])
            self._bar(to, pygame.Rect(r.x + 96, y + 5, r.w - 112, 11), (p.ev(stat) / 252) if p else 0, (250, 190, 70))

    def _card_trainer(self, to, r):
        """You: the League Card's facts."""
        f, d, story = self.game.assets.fonts, self.dev, self.game.story_manager
        if "you" not in self._parts:
            try:
                from src.ui.mon_tags import fit_sprite
                from src.ui.trainer_card import TrainerCard, facts_live
                img = fit_sprite(TrainerCard(self.game, facts_live(self.game)).trainer_img, 84, r.h - 12)
            except Exception:
                img = None
            self._parts["you"] = img
        img, x = self._parts["you"], r.x + 14
        if img:
            to.blit(img, img.get_rect(midbottom=(r.x + 50, r.bottom - 4)))
            x = r.x + 100
        region = story.get_current_region()
        self._text(to, str(getattr(self.game, "player_name", "") or "You"), f["label"], x, r.y + 12, d["ink"], w=r.right - x - 10)
        n = len(story.badges.get(region, []))
        self._text(to, f"{n} badge{'' if n == 1 else 's'}", f["caption"], x, r.y + 40, d["dim"])
        self._text(to, "Camera, League Card" if "ROTOM PHONE" in self.kinds else "LEAGUE CARD", f["caption"], x, r.y + 64, d["lit"])

    def _card_mail(self, to, r):
        """The P*DA's newest mail."""
        from src.states.systems import pda
        f, d = self.game.assets.fonts, self.dev
        if "mail" not in self._parts:
            self._parts["mail"] = list(reversed(pda.mail(self.game)))
        got = self._parts["mail"]
        self._tag(to, r, "MAIL")
        for i, (frm, sub, _body) in enumerate(got[:3]):
            y = r.y + 34 + i * 34
            pygame.draw.rect(to, d["line"], (r.x + 14, y + 2, 22, 15), 2)
            pygame.draw.lines(to, d["line"], False, [(r.x + 14, y + 2), (r.x + 25, y + 11), (r.x + 35, y + 2)], 2)
            self._text(to, f"{frm}: {sub}", f["caption"], r.x + 46, y, d["ink"], w=r.w - 60)
        if not got:
            self._text(to, "No mail yet", f["caption"], r.x + 14, r.y + 34, d["ink"])

    def _card_shadows(self, to, r):
        """Orre's Shadow Pokemon: how many you've snagged and purified; the ones with you on the radar."""
        import math
        from src.minigames.base import icon
        from src.states.systems import pda
        f, d, story = self.game.assets.fonts, self.dev, self.game.story_manager
        if "shadows" not in self._parts:
            lst = pda.snag_list(self.game)
            self._parts["shadows"] = (sum(1 for x in lst if x[3] != "-"), sum(1 for x in lst if x[3] == "PURIFIED"), len(lst),
                                      [p for p in story.player_team if p is not None and story.is_shadow(p)][:6])
        got, pure, n, mine = self._parts["shadows"]
        c, rad = (r.x + 142, r.centery + 10), 116
        a = pygame.time.get_ticks() / 900
        for k in range(12):   # (the sweep)
            b = a - k * 0.05
            pygame.draw.line(to, theme.shade(d["lit"], 0.55 - k * 0.035), c, (c[0] + math.cos(b) * rad, c[1] + math.sin(b) * rad), 4)
        for k in (1, 0.66, 0.33):
            pygame.draw.circle(to, d["line"], c, int(rad * k), 2)
        pygame.draw.line(to, d["line"], (c[0] - rad, c[1]), (c[0] + rad, c[1]))
        pygame.draw.line(to, d["line"], (c[0], c[1] - rad), (c[0], c[1] + rad))
        for i, p in enumerate(mine):
            t = i * math.tau / max(1, len(mine)) - 0.8
            img = icon(self.game, story.game.loader.area_data.get("FORM_MAP", {}).get(str(p.id), {}).get("id", p.id), 44)
            to.blit(img, img.get_rect(center=(c[0] + math.cos(t) * rad * 0.6, c[1] + math.sin(t) * rad * 0.6)))
        self._tag(to, r, "SNAG LIST")
        for i, (word, val) in enumerate((("SNAGGED", f"{got} of {n}"), ("PURIFIED", str(pure)), ("WITH YOU", str(len(mine))))):
            self._text(to, word, f["caption"], r.x + 276, r.y + 52 + i * 70, d["dim"])
            self._text(to, val, f["label"], r.x + 276, r.y + 74 + i * 70, d["ink"])
