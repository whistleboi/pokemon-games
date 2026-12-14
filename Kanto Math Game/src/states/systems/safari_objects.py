"""OBJECT SETUP: the Johto Safari Zone's objects (HGSS; Johto gaps 12-14) - from the gatehouse receptionist.
Left: the six areas of the layout now, with their day counts. Middle: the objects you can place (tap - / +), 30 an area at most.
Right: the area's points of each type (objects x the area's multiplier, which grows with its days) and the Pokemon its object
slots bring, ticked when the points reach them. The rules: src/world/johto_safari.py."""
import pygame

from src.states.base import GameState
from src.ui import theme
from src.ui.panels import CommandButton
from src.utils import Utils
from src.config import WHITE

ACCENT = (150, 130, 70)
INK = (40, 36, 24)
TYPE_COL = {"plains": (120, 190, 80), "forest": (50, 130, 60), "peak": (150, 130, 110), "water": (80, 150, 220), None: (120, 120, 130)}


def _left(screen, text, font, col, x, y):
    """Text whose left edge is at x (draw_text_outline centres it)."""
    Utils.draw_text_outline(screen, text, font, col, x + font.size(text)[0] // 2, y, outline_color=INK)


def _nice(key):
    return key.replace("_", " ").title().replace("Guidepost R", "Guidepost R").replace("Short Fence ", "Short Fence ")


class SafariObjectsState(GameState):
    def __init__(self, game, back):
        super().__init__(game)
        from src.world import johto_safari as js
        self.back = back
        self.js = js
        js.tick(game.story_manager)
        self.areas = js.layout(game.story_manager)
        self.sel = 0
        f = game.assets.fonts
        self.btn_back = CommandButton((16, 14, 140, 56), "BACK", f["button"], self.leave, bg_color=theme.BACK, autosize=False)

    def area(self):
        return self.areas[self.sel]

    def leave(self):
        self.game.data.save()
        if hasattr(self.back, "is_resuming"):
            self.back.is_resuming = True
        self.game.change_state(self.back)

    # ---- where things are
    def area_rects(self):
        return [(pygame.Rect(16, theme.HEADER_H + 12 + i * 78, 224, 70), i) for i in range(len(self.areas))]

    def object_rects(self):
        """[(minus rect, plus rect, row rect, key)] for the objects open now."""
        out = []
        for i, k in enumerate(self.js.objects_open(self.game.story_manager)):
            x = 252 + (i // 12) * 336
            y = theme.HEADER_H + 12 + (i % 12) * 46
            row = pygame.Rect(x, y, 326, 40)
            out.append((pygame.Rect(row.right - 82, y + 3, 36, 34), pygame.Rect(row.right - 40, y + 3, 36, 34), row, k))
        return out

    def tap(self, pos):
        for r, i in self.area_rects():
            if r.collidepoint(pos):
                self.sel = i
                return
        for mi, pl, _row, k in self.object_rects():
            if mi.collidepoint(pos):
                self.js.place(self.game.story_manager, self.area(), k, -1)
                return
            if pl.collidepoint(pos):
                self.js.place(self.game.story_manager, self.area(), k, 1)
                return

    # ---- the state
    def start(self):
        self.game.ui_manager.add_element(self.btn_back)

    def handle_events(self, events):
        for e in events:
            if e.type == pygame.MOUSEBUTTONDOWN and getattr(e, "button", 1) == 1:
                self.tap(e.pos)
            elif e.type == pygame.KEYDOWN and e.key in (pygame.K_UP, pygame.K_DOWN):
                self.sel = (self.sel + (1 if e.key == pygame.K_DOWN else -1)) % len(self.areas)

    def update(self):
        pass

    def draw(self):
        js, story = self.js, self.game.story_manager
        screen, f = self.game.screen, self.game.assets.fonts
        theme.menu_background(screen, ACCENT, "OBJECT SETUP", f["button"], title_x=176)
        names = {z: z.replace("_", " ").title() for z in js.data()["areas"]}
        for r, i in self.area_rects():
            a = self.areas[i]
            pygame.draw.rect(screen, ACCENT if i == self.sel else theme.TAB_OFF, r, border_radius=10)
            Utils.draw_text_outline(screen, names[a].upper(), f["button"], WHITE, r.centerx, r.y + 22, outline_color=INK)
            Utils.draw_text_outline(screen, f"Day {js.days(story, a)}   {js.total_placed(story, a)}/30 objects", f["caption"],
                                    WHITE, r.centerx, r.y + 52, outline_color=INK)
        a = self.area()
        types = {o["key"]: o["type"] for o in js.data()["objects"]}
        have = js.placed(story, a)
        for mi, pl, row, k in self.object_rects():
            pygame.draw.rect(screen, (34, 38, 50), row, border_radius=8)
            pygame.draw.rect(screen, TYPE_COL[types[k]], (row.x, row.y, 8, row.h), border_radius=4)
            _left(screen, _nice(k), f["label"], WHITE, row.x + 16, row.centery)
            Utils.draw_text_outline(screen, str(have.get(k, 0)), f["label"], (255, 230, 120), row.right - 104, row.centery, outline_color=INK)
            for b, t in ((mi, "-"), (pl, "+")):
                pygame.draw.rect(screen, ACCENT, b, border_radius=6)
                Utils.draw_text_outline(screen, t, f["label"], WHITE, b.centerx, b.centery, outline_color=INK)
        # the points and what they bring
        x0 = 932
        pts = js.points(story, a)
        y = theme.HEADER_H + 22
        _left(screen, f"{names[a].upper()}: POINTS", f["label"], (255, 230, 120), x0, y)
        y += 28
        for t, label in js.TYPE_NAMES.items():
            n = sum(c for k, c in have.items() if types.get(k) == t)
            _left(screen, f"{label}: {n} x {js.multiplier(story, a, t)} = {pts[t]}", f["label"], TYPE_COL[t], x0, y)
            y += 26
        y += 10
        _left(screen, "POKEMON THEY BRING", f["label"], (255, 230, 120), x0, y)
        y += 26
        from src.minigames.base import species_name
        for sp, need, ok in js.next_unlocks(story, a):
            want = " + ".join(f"{js.TYPE_NAMES[t]} {c}" for t, c in need.items())
            _left(screen, f"{'* ' if ok else ''}{species_name(self.game, sp)}", f["label"], (255, 230, 120) if ok else WHITE, x0, y)
            _left(screen, want, f["caption"], (190, 190, 200), x0 + 170, y + 1)
            y += 25
        self.game.ui_manager.draw(screen)


def open_objects(game, back):
    game.change_state(SafariObjectsState(game, back))
