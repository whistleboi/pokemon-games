"""The Pokétch screen (Platinum's Pokémon Watch; Sinnoh G5, 12-14; the rules in src/world/poketch.py). The watch drawn
in code (no decoded Pokétch pictures in our sources): a dark case, its green four-shade screen at the DS lower screen's
256 x 192 (scaled up), the red button on the right for the next app. Tap the screen to use the app showing.
Keys: Left / Right the app before / after, Esc back.

12-20 (UI polish, Jordan: "have the poketch screen play on the pokenav plus screen"): the watch now plays on the PokeNav
Plus (assets/graphics/devices/pokenav.png, the device picture the device menus already use): the green Pokétch screen on the
left of its glass, the apps listed on the right with NEXT (the old red button), the hints along the bottom."""
import os

import pygame

from src.states.base import GameState
from src.ui import rpg, theme
from src.world import poketch as pk

# (the screen's four greens, darkest first: Platinum's Pokétch look)
INK, MID, LIGHT, PAPER = (40, 64, 40), (82, 120, 70), (138, 178, 112), (184, 214, 156)
CASE, CASE_EDGE, BUTTON = (58, 58, 66), (24, 24, 30), (214, 52, 48)
ACCENT = (82, 120, 70)
_cache = {}


def lcd(img, keep=True):
    """A picture in the screen's greens (kept for next time, by the picture)."""
    key = id(img)
    if not keep or key not in _cache or _cache[key][0] is not img:
        g = pygame.transform.grayscale(img)
        g.fill((PAPER[0], PAPER[1], PAPER[2], 255), special_flags=pygame.BLEND_RGBA_MULT)
        dark = pygame.Surface(g.get_size(), pygame.SRCALPHA)
        dark.fill((INK[0] // 2, INK[1] // 2, INK[2] // 2, 0))
        g.blit(dark, (0, 0), special_flags=pygame.BLEND_RGBA_ADD)
        if not keep:
            return g
        _cache[key] = (img, g)
    return _cache[key][1]


class PoketchState(GameState):
    def __init__(self, game, previous_state):
        super().__init__(game)
        self.previous_state = previous_state
        self.story = game.story_manager
        self.world = pk.world_of(previous_state)
        f = game.assets.fonts
        w, h = game.width, game.height
        self.btn_back = rpg.RpgButton((20, 12, 132, 48), "BACK", f["button"], self.go_back, gem=False)
        self.screen_rect = pygame.Rect(0, 0, 576, 432)   # (the app's own screen: the DS lower screen's 256 x 192, 2.25 times)
        # The PokeNav Plus: its picture fills the window; its glass (246, 150)-(1034, 576) at 1280 x 720.
        kx, ky = w / 1280, h / 720
        self.glass = pygame.Rect(int(246 * kx), int(150 * ky), int(788 * kx), int(426 * ky))
        lh = self.glass.h - 20
        self.lcd = pygame.Rect(self.glass.x + 12, self.glass.y + 10, lh * 4 // 3, lh)   # (where the screen shows, scaled)
        self.side = pygame.Rect(self.lcd.right + 12, self.glass.y + 10, self.glass.right - 12 - self.lcd.right - 12, lh)
        self.button = pygame.Rect(self.side.x + 8, self.side.bottom - 60, self.side.w - 16, 52)   # (NEXT: the next app)
        self.case = self.glass
        self.bar = pygame.Rect(16, h - 74, w - 32, 66)
        self._device = None
        self.apps = pk.unlocked(self.story)
        want = self.story.story_flags.get("poketch_app")
        self.app = want if want in self.apps else self.apps[0]
        self.notes = [pk.FROM[k] for k in pk.new_apps(self.story)]
        self.line = ""
        self.t = 0
        self.ripple = None    # (the Dowsing Machine: (screen point, frame tapped, [items found]))
        self.picked = None    # (the Friendship Checker: the Pokemon tapped)
        self.mark = pk.MARKS[0]

    # ---- the watch
    def go_back(self):
        from src.states.overworld import PlayState
        if isinstance(self.previous_state, PlayState) or hasattr(self.previous_state, "is_resuming"):
            self.previous_state.is_resuming = True
        self.game.change_state(self.previous_state)

    def switch(self, step=1):
        i = (self.apps.index(self.app) + step) % len(self.apps)
        self.app = self.apps[i]
        self.story.story_flags["poketch_app"] = self.app
        self.ripple, self.picked, self.line = None, None, ""

    def start(self):
        self.game.ui_manager.elements.clear()
        self.game.ui_manager.add_element(self.btn_back)

    def handle_events(self, events):
        for e in events:
            if e.type == pygame.KEYDOWN:
                if e.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE):
                    self.go_back()
                    return
                if e.key == pygame.K_RIGHT:
                    self.switch(1)
                elif e.key == pygame.K_LEFT:
                    self.switch(-1)
                elif e.key in (pygame.K_RETURN, pygame.K_SPACE) and self.notes:
                    self.notes.pop(0)
            elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                if self.notes:
                    self.notes.pop(0)
                elif self.button.collidepoint(e.pos):
                    self.switch(1)
                elif self.lcd.collidepoint(e.pos):
                    k = self.screen_rect.w / self.lcd.w
                    self.tap(int((e.pos[0] - self.lcd.x) * k), int((e.pos[1] - self.lcd.y) * k))
                else:
                    for key, r in self._app_rows():
                        if r.collidepoint(e.pos):
                            self.switch(self.apps.index(key) - self.apps.index(self.app))

    def update(self):
        self.t += 1

    # ---- the apps
    def _view(self):
        """(origin tile, tile size) of the 16 x 12 tiles around you on the screen."""
        me = pk.here(self.world) or (0, 0)
        return (me[0] - pk.VIEW_W // 2, me[1] - pk.VIEW_H // 2), self.screen_rect.w // pk.VIEW_W

    def tap(self, x, y):
        if self.app == "DOWSING":
            (ox, oy), ts = self._view()
            spot = (ox + x // ts, oy + y // ts)
            found = pk.dowse(pk.hidden_items(self.story, self.world), spot)
            self.ripple = ((x, y), self.t, found)
            self.line = "Something's buried near there!" if found else "Nothing buried near there."
        elif self.app == "FRIENDSHIP":
            for mon, rect in self._party_spots():
                if rect.collidepoint(x, y):
                    self.picked = mon
                    self.line = f"{getattr(mon, 'display_name', '')}: {pk.FRIEND_LINES[pk.friendship(mon)]}"
        elif self.app == "MARKING":
            strip = self._mark_spots()
            for m, rect in strip:
                if rect.collidepoint(x, y):
                    self.mark = m
                    return
            mp = self._map()
            if mp and mp[1].collidepoint(x, y):
                img, rect, scale, _pts = mp
                pk.put_mark(self.story, self.mark, ((x - rect.x) / scale, (y - rect.y) / scale))

    def _party_spots(self):
        team = [p for p in self.story.player_team if p is not None][:6]
        out = []
        for i, mon in enumerate(team):
            r, c = divmod(i, 3)
            out.append((mon, pygame.Rect(28 + c * 180, 60 + r * 180, 160, 160)))
        return out

    def _mark_spots(self):
        w = self.screen_rect.w // len(pk.MARKS)
        return [(m, pygame.Rect(i * w + 6, self.screen_rect.h - 58, w - 12, 52)) for i, m in enumerate(pk.MARKS)]

    def _map(self):
        """(the Sinnoh map in greens, its rect on the screen, scale, {area: [x, y]}), or None."""
        if "map" not in _cache:   # (once: Journeys' Sinnoh town map, as the Town Map's)
            from src.states.region_map import map_data
            entry = (map_data(self.game).get("region_maps") or {}).get("SINNOH")
            if entry and entry.get("pixel_file"):   # (a painted Town Map: the Poketch keeps the game's own pixel map)
                entry = {"file": entry["pixel_file"], "points": entry.get("pixel_points") or {}}
            got = None
            if entry:
                try:
                    img = pygame.image.load(os.path.join(self.game.assets.assets_dir, entry["file"])).convert_alpha()
                    room = pygame.Rect(0, 0, self.screen_rect.w - 16, self.screen_rect.h - 76)
                    s = min(room.w / img.get_width(), room.h / img.get_height())
                    img = lcd(pygame.transform.scale(img, (int(img.get_width() * s), int(img.get_height() * s))), keep=False)
                    got = (img, img.get_rect(midtop=(self.screen_rect.w // 2, 8)), s, entry.get("points") or {})
                except (pygame.error, FileNotFoundError, OSError):
                    got = None
            _cache["map"] = got
        return _cache["map"]

    def _icon(self, pid, size):
        from src.minigames.base import icon
        return lcd(icon(self.game, pid, size))

    @staticmethod
    def _shape(s, kind, c, r, color):
        x, y = c
        if kind == "circle":
            pygame.draw.circle(s, color, c, r, 4)
        elif kind == "triangle":
            pygame.draw.polygon(s, color, [(x, y - r), (x - r, y + r - 2), (x + r, y + r - 2)], 4)
        elif kind == "square":
            pygame.draw.rect(s, color, (x - r + 2, y - r + 2, 2 * r - 4, 2 * r - 4), 4)
        elif kind == "heart":
            pygame.draw.circle(s, color, (x - r // 2, y - r // 3), r // 2)
            pygame.draw.circle(s, color, (x + r // 2, y - r // 3), r // 2)
            pygame.draw.polygon(s, color, [(x - r, y - r // 4), (x + r, y - r // 4), (x, y + r)])
        elif kind == "star":
            import math
            pts = [(x + math.cos(-math.pi / 2 + k * math.pi / 5) * (r if k % 2 == 0 else r * 0.45),
                    y + math.sin(-math.pi / 2 + k * math.pi / 5) * (r if k % 2 == 0 else r * 0.45)) for k in range(10)]
            pygame.draw.polygon(s, color, pts)
        else:
            pygame.draw.polygon(s, color, [(x, y - r), (x + r, y), (x, y + r), (x - r, y)], 4)

    def _text(self, s, text, size, center, color=INK):
        f = self.game.assets.fonts[size]
        img = f.render(str(text), False, color)
        s.blit(img, img.get_rect(center=center))

    def _draw_tiles(self, s, marks):
        """The map around you, faintly, with `marks` [(x, y, kind)] on it."""
        (ox, oy), ts = self._view()
        walk = pk.ground(self.world)
        if walk:
            for ty in range(pk.VIEW_H):
                for tx in range(pk.VIEW_W):
                    if not walk(ox + tx, oy + ty):
                        pygame.draw.rect(s, LIGHT, (tx * ts, ty * ts, ts, ts))
        for tx in range(pk.VIEW_W + 1):
            pygame.draw.line(s, LIGHT, (tx * ts, 0), (tx * ts, s.get_height()), 1)
        for ty in range(pk.VIEW_H + 1):
            pygame.draw.line(s, LIGHT, (0, ty * ts), (s.get_width(), ty * ts), 1)
        for x, y, kind in marks:
            c = ((x - ox) * ts + ts // 2, (y - oy) * ts + ts // 2)
            if kind == "item":
                pygame.draw.circle(s, INK, c, ts // 3)
            elif kind == "ripe":   # (Berries to pick: a round Berry and its leaf)
                pygame.draw.circle(s, INK, (c[0], c[1] + 3), ts // 3)
                pygame.draw.ellipse(s, MID, (c[0] - 2, c[1] - ts // 2 + 2, ts // 3, ts // 5))
            elif kind == "growing":
                pygame.draw.line(s, INK, (c[0], c[1] + ts // 3), (c[0], c[1] - ts // 6), 3)
                pygame.draw.ellipse(s, INK, (c[0] - ts // 4, c[1] - ts // 4, ts // 4, ts // 6))
                pygame.draw.ellipse(s, INK, (c[0], c[1] - ts // 4, ts // 4, ts // 6))
            else:   # (empty soil)
                pygame.draw.rect(s, MID, (c[0] - ts // 3, c[1] - ts // 4, 2 * ts // 3, ts // 2), 3)
        me = (pk.VIEW_W // 2 * ts + ts // 2, pk.VIEW_H // 2 * ts + ts // 2)   # (you, in the middle)
        pygame.draw.polygon(s, INK, [(me[0], me[1] - ts // 3), (me[0] - ts // 3, me[1] + ts // 3), (me[0] + ts // 3, me[1] + ts // 3)])

    def draw_app(self, s):
        W, H = s.get_size()
        story = self.story
        if self.app == "WATCH":
            f = self.game.assets.fonts["button"]
            img = f.render(pk.clock_text(), False, INK)
            img = pygame.transform.scale(img, (img.get_width() * 5, img.get_height() * 5))
            s.blit(img, img.get_rect(center=(W // 2, H // 2)))
        elif self.app == "DOWSING":
            if self.world is None:
                self._text(s, "No map to dowse here.", "label", (W // 2, H // 2))
                return
            blips = []
            if self.ripple:
                (x, y), t0, found = self.ripple
                age = self.t - t0
                for k in range(3):   # (the ripple)
                    r = (age * 6 - k * 30)
                    if 0 < r < 200:
                        pygame.draw.circle(s, MID, (x, y), r, 3)
                if age < 240 and (age // 10) % 2 == 0:
                    blips = [(ix, iy, "item") for ix, iy in found]
            self._draw_tiles(s, blips)
        elif self.app == "BERRY":
            if self.world is None:
                self._text(s, "No map here.", "label", (W // 2, H // 2))
                return
            patches = pk.soil(story, self.world)
            kinds = [(x, y, "ripe" if st == 4 else "growing" if st is not None else "empty") for x, y, st in patches]
            self._draw_tiles(s, kinds)
            if not patches:
                self._text(s, "No soft soil on this map.", "label", (W // 2, 24))
        elif self.app == "FRIENDSHIP":
            spots = self._party_spots()
            if not spots:
                self._text(s, "No Pokemon with you.", "label", (W // 2, H // 2))
            for mon, rect in spots:
                if getattr(mon, "is_egg", False):
                    pygame.draw.ellipse(s, INK, rect.inflate(-70, -50), 4)
                    continue
                img = self._icon(mon.id, 120)
                s.blit(img, img.get_rect(center=rect.center))
                if mon is self.picked:
                    n = pk.friendship(mon)
                    for k in range(n):   # (its hearts, bobbing)
                        hx = rect.centerx + (k - (n - 1) / 2) * 34
                        hy = rect.y + 6 - 4 * ((self.t // 12 + k) % 2)
                        self._shape(s, "heart", (int(hx), int(hy)), 13, INK)
                    if n == 0:
                        self._text(s, "...", "button", (rect.centerx, rect.y + 4))
        elif self.app == "DAYCARE":
            mons, egg = pk.daycare(story)
            if not mons:
                self._text(s, "Nobody at the Day Care.", "label", (W // 2, H // 2))
            for i, mon in enumerate(mons[:2]):
                cx = W // 4 + i * W // 2
                img = self._icon(mon.id, 150)
                s.blit(img, img.get_rect(center=(cx, H // 2 - 30)))
                self._text(s, f"Lv. {getattr(mon, 'level', '?')}", "button", (cx, H // 2 + 80))
            if egg:   # (an Egg waiting)
                pygame.draw.ellipse(s, INK, (W // 2 - 26, 30, 52, 66), 5)
                pygame.draw.ellipse(s, MID, (W // 2 - 14, 46, 18, 22))
        elif self.app == "MARKING":
            mp = self._map()
            if not mp:
                self._text(s, "No map.", "label", (W // 2, H // 2))
            else:
                img, rect, scale, pts = mp
                s.blit(img, rect)
                at = lambda p: (int(rect.x + p[0] * scale), int(rect.y + p[1] * scale))
                area = story.current_area_key
                if area in pts and (self.t // 15) % 2 == 0:   # (you, blinking)
                    pygame.draw.circle(s, INK, at(pts[area]), 9)
                    pygame.draw.circle(s, PAPER, at(pts[area]), 4)
                for pid, p in pk.roamers_on_map(story):   # (the roaming Pokemon)
                    ico = self._icon(pid, 44)
                    s.blit(ico, ico.get_rect(center=at(p)))
                for m, p in pk.marks(story).items():
                    self._shape(s, m, at(p), 11, INK)
            for m, r in self._mark_spots():
                if m == self.mark:
                    pygame.draw.rect(s, MID, r, border_radius=8)
                pygame.draw.rect(s, INK, r, 2, border_radius=8)
                self._shape(s, m, r.center, 16, INK)

    def _app_rows(self):
        top = self.side.y + 54
        rh = min(44, (self.button.y - 10 - top) // max(1, len(self.apps)))
        return [(k, pygame.Rect(self.side.x + 6, top + i * rh, self.side.w - 12, rh - 4)) for i, k in enumerate(self.apps)]

    def draw(self):
        screen = self.game.screen
        f = self.game.assets.fonts
        W, H = self.game.width, self.game.height
        rpg.leather_background(screen, (30, 140, 140))
        if self._device is None:
            path = os.path.join(self.game.assets.assets_dir, "graphics", "devices", "pokenav.png")
            try:
                self._device = pygame.transform.smoothscale(pygame.image.load(path).convert_alpha(), (W, H))
            except (pygame.error, FileNotFoundError):
                self._device = False
        if self._device:
            screen.blit(self._device, (0, 0))
        g = self.glass   # (the glass, cleared of the picture's own screens)
        pygame.draw.rect(screen, (14, 28, 36), g, border_radius=10)
        sheen = pygame.Surface(g.size, pygame.SRCALPHA)
        for y in range(g.h):
            pygame.draw.line(sheen, (60, 170, 180, int(30 * (1 - y / g.h))), (0, y), (g.w, y))
        screen.blit(sheen, g.topleft)
        s = pygame.Surface(self.screen_rect.size)
        s.fill(PAPER)
        self.draw_app(s)
        pygame.draw.rect(screen, (4, 10, 14), self.lcd.inflate(8, 8), border_radius=8)
        screen.blit(pygame.transform.scale(s, self.lcd.size), self.lcd)
        text = self.notes[0] if self.notes else self.line
        if text:   # (a message along the bottom of the screen)
            from src.ui.dialogue import wrap_text
            lines = wrap_text(text, f["label"], self.lcd.w - 32)[:2]
            strip = pygame.Rect(self.lcd.x, self.lcd.bottom - 18 - 30 * len(lines), self.lcd.w, 18 + 30 * len(lines))
            lay = pygame.Surface(strip.size, pygame.SRCALPHA)
            lay.fill((*INK, 225))
            screen.blit(lay, strip)
            for k, ln in enumerate(lines):
                theme.shadow_text(screen, ln, f["label"], strip.x + 16, strip.y + 9 + k * 30, color=PAPER)
        # the side: POKETCH, the apps, NEXT
        sd = self.side
        pygame.draw.rect(screen, (20, 44, 54), sd, border_radius=8)
        pygame.draw.rect(screen, (60, 170, 180), sd, 1, border_radius=8)
        theme.shadow_text(screen, "POKETCH", f["button"], sd.centerx, sd.y + 26, align="center", color=(150, 235, 230))
        for key, r in self._app_rows():
            on = key == self.app
            if on:
                pygame.draw.rect(screen, (40, 120, 120), r, border_radius=6)
                pygame.draw.rect(screen, (150, 235, 230), r, 1, border_radius=6)
            name = pk.NAMES.get(key, key)
            font = f["caption"] if f["caption"].size(name)[0] < r.w - 14 else f["tiny"]
            theme.shadow_text(screen, name, font, r.x + 10, r.centery - font.get_height() // 2,
                              color=(240, 255, 250) if on else (150, 190, 190))
        b = self.button
        lit = b.collidepoint(pygame.mouse.get_pos())
        pygame.draw.rect(screen, (0, 0, 0), b.move(0, 4), border_radius=10)
        pygame.draw.rect(screen, (232, 74, 64) if lit else BUTTON, b, border_radius=10)
        pygame.draw.rect(screen, (255, 200, 190), b, 2, border_radius=10)
        theme.shadow_text(screen, "NEXT  >", f["button"], b.centerx, b.centery, align="center")
        rpg.hint_chips(screen, [("TAP", "Use"), ("<  >", "App"), ("ESC", "Back")], f["caption"], y=H - 11)
        self.game.ui_manager.draw(screen)
