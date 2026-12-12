"""A look at a Snow Slope Run course before you ride it (Scarlet's preview; F10 12-13): the course from above on its own
map - the open snow, the gates in order, the Glalie - with its time to beat and your best. GO starts, BACK doesn't.
SlopePreviewState(game, back, key, then): then(go) runs after back is put back."""
import pygame

from src.states.base import GameState
from src.ui import theme
from src.ui.panels import CommandButton
from src.utils import Utils

SNOW, ROCK, WATER = (232, 240, 250), (120, 130, 152), (96, 150, 206)


class SlopePreviewState(GameState):
    def __init__(self, game, back, key, then):
        super().__init__(game)
        from src.world import slope_run as sr
        self.back, self.key, self.then, self.sr = back, key, then, sr
        self.info, self.course = sr.COURSES[key], sr.course(key)
        self.backdrop = getattr(back, "_menu_backdrop", None) or game.screen.copy()
        w, h = game.width, game.height
        self.panel = pygame.Rect(0, 0, min(w - 24, 640), min(h - 24, 560))
        self.panel.center = (w // 2, h // 2)
        f = game.assets.fonts["button"]
        y = self.panel.bottom - 62
        self.btn_go = CommandButton((self.panel.centerx + 10, y, 170, 46), "GO!", f, lambda: self.pick(True), bg_color=theme.RUN, autosize=False)
        self.btn_back = CommandButton((self.panel.centerx - 180, y, 170, 46), "BACK", f, lambda: self.pick(False), bg_color=theme.BACK, autosize=False)
        self.picture, self.to = self._picture()
        self.shown = 0.0

    def _picture(self):
        """The course's part of its map, small; and a tile's place on it."""
        c = self.course
        pts = [c["start"], c["goal"]] + [g[:2] for g in c["gates"]]
        x0, x1 = int(min(p[0] for p in pts)) - 8, int(max(p[0] for p in pts)) + 9
        y0, y1 = int(min(p[1] for p in pts)) - 8, int(max(p[1] for p in pts)) + 9
        from src.states.overworld.walk_town import custom
        art = custom(self.game)[c["area"]]["art"]
        small = pygame.Surface((x1 - x0, y1 - y0))
        small.fill(ROCK)
        for y in range(max(0, y0), min(len(art), y1)):
            row = art[y]
            for x in range(max(0, x0), min(len(row), x1)):
                if row[x] != "c":
                    small.set_at((x - x0, y - y0), WATER if row[x] in "wW~" else SNOW)
        room = pygame.Rect(self.panel.x + 20, self.panel.y + 96, self.panel.w - 40, self.panel.h - 176)
        k = min(room.w / small.get_width(), room.h / small.get_height())
        img = pygame.transform.scale(small, (max(1, int(small.get_width() * k)), max(1, int(small.get_height() * k))))
        at = img.get_rect(center=room.center)
        return (img, at), (lambda p: (int(at.x + (p[0] - x0 + 0.5) * k), int(at.y + (p[1] - y0 + 0.5) * k)))

    def start(self):
        self.game.ui_manager.add_element(self.btn_back)
        self.game.ui_manager.add_element(self.btn_go)

    def pick(self, go):
        if hasattr(self.back, "is_resuming"):
            self.back.is_resuming = True
        self.game.change_state(self.back)
        self.then(go)

    def handle_events(self, events):
        for e in events:
            if e.type == pygame.KEYDOWN:
                if e.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE):
                    return self.pick(False)
                if e.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE, pygame.K_x, pygame.K_z):
                    return self.pick(True)

    def update(self):
        self.shown = min(1.0, self.shown + 0.02)   # (the way down draws itself in, gate by gate)
        els = self.game.ui_manager.elements
        if self.game.current_state is self:
            for b in (self.btn_back, self.btn_go):
                if b not in els:
                    els.append(b)

    def draw(self):
        screen, f, c, sr = self.game.screen, self.game.assets.fonts, self.course, self.sr
        screen.blit(self.backdrop, (0, 0))
        theme.draw_panel(screen, self.panel, radius=12)

        def words(text, y, col=(255, 255, 255), font="label"):
            Utils.draw_text_outline(screen, text, f[font], col, self.panel.x + 22, y, align="left", outline_color=(14, 14, 18), thickness=2)
        words(self.info["name"].upper(), self.panel.y + 16, (255, 214, 64))
        best = (self.game.story_manager.story_flags.get(sr.BEST) or {}).get("powder" if self.key == "gym" else self.key)
        words("{} gates   Time to beat: {}{}".format(len(c["gates"]), sr.clock(self.info["limit"]),
                                                     "   Your best: " + sr.clock(best) if best else ""), self.panel.y + 52)
        img, at = self.picture
        screen.blit(img, at.topleft)
        pygame.draw.rect(screen, (30, 34, 48), at, 2)
        way = [self.to(p) for p in [c["start"]] + [g[:2] for g in c["gates"]] + [c["goal"]]]
        n = max(2, int(round(self.shown * len(way))))
        pygame.draw.lines(screen, (90, 140, 210), False, way[:n], 2)
        for g in c["gates"][:max(0, n - 1)]:
            h = g[4]
            pygame.draw.line(screen, (214, 50, 50), self.to((g[0] - g[3] * h, g[1] + g[2] * h)), self.to((g[0] + g[3] * h, g[1] - g[2] * h)), 3)
        for a, b in c["glalie"]:
            pygame.draw.line(screen, (60, 60, 90), self.to(a), self.to(b), 1)
            pygame.draw.circle(screen, (60, 60, 90), self.to(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)), 4)
        for p, col, name in ((way[0], (70, 180, 90), "START"), (way[-1], (230, 150, 40), "GOAL")):
            pygame.draw.circle(screen, (20, 20, 30), p, 7)
            pygame.draw.circle(screen, col, p, 5)
            right = p[0] < self.panel.centerx
            Utils.draw_text_outline(screen, name, f.get("caption") or f["label"], (255, 255, 255), p[0] + (12 if right else -12), p[1] - 10,
                                    align="left" if right else "right", outline_color=(14, 14, 18), thickness=2)
        self.btn_back.draw(screen)
        self.btn_go.draw(screen)
