"""A Hisui Pokemon's research tasks (canon gaps G11, 12-15), drawn with Legends: Arceus's own task-page pieces
(assets/graphics/hisui_research/, from the game's pokedex_detail*.arc by dev/builders/hisui_research_ui.py): the
research level banner, then one cream task bar a task - the game's own wording, its goals with the ones reached ticked,
the count so far, the game's double-arrow mark on a 20-point task and its check once every goal is met. Opened from the
Pokedex entry's TASKS button (Hisui's view); up / down scroll, ESC or BACK goes back. The rules are
src/world/hisui_research.py's."""
import pygame

from src.states.base import GameState
from src.ui import theme
from src.ui.panels import CommandButton
from src.world import hisui_research as R

INK = (58, 52, 40)
DIM = (150, 140, 120)
GOLD = (196, 150, 52)
LIGHT = (240, 236, 222)
ROW_H, ROWS = 74, 7
TOP = 140


def _tint(img, rgb):
    if img is None:
        return None
    out = img.copy()
    out.fill(rgb + (255,), special_flags=pygame.BLEND_RGBA_MULT)
    return out


class HisuiResearchState(GameState):
    def __init__(self, game, previous_state, sid, name):
        super().__init__(game)
        self.previous_state = previous_state
        self.sid, self.name = int(sid), str(name)
        self.top = 0
        f = game.assets.fonts
        self.btn_back = CommandButton((16, 14, 140, 56), "BACK", f["button"], self.go_back, bg_color=theme.BACK,
                                      autosize=False)
        self.bar = R.icon("task_base_unknown")
        self.arrows = _tint(R.icon("task_icon_b", 30), INK)
        self.key = _tint(R.icon("task_icon_imp", 30), INK)
        self.check = _tint(R.icon("task_icon_check", 30), GOLD)

    def start(self):
        if self.btn_back not in self.game.ui_manager.elements:
            self.game.ui_manager.add_element(self.btn_back)

    def go_back(self):
        self.game.change_state(self.previous_state)

    def rows(self):
        story = self.game.story_manager
        out = []
        for i, t in enumerate(R.tasks(self.sid)):
            out.append((t, R.count(story, self.sid, i), R.label(t, self.game, self.sid)))
        return out

    def handle_events(self, events):
        n = len(self.rows())
        for e in events:
            if e.type == pygame.KEYDOWN:
                if e.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE):
                    self.go_back()
                elif e.key == pygame.K_UP:
                    self.top = max(0, self.top - 1)
                elif e.key == pygame.K_DOWN:
                    self.top = max(0, min(n - ROWS, self.top + 1))
            elif e.type == pygame.MOUSEWHEEL:
                self.top = max(0, min(max(0, n - ROWS), self.top - e.y))
            elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 3:
                self.go_back()

    def update(self):
        pass

    def draw(self):
        screen = self.game.screen
        W, H = screen.get_size()
        screen.fill((26, 28, 36))
        fonts = self.game.assets.fonts
        f, big, small = fonts["button"], fonts["dialog"], fonts.get("label", fonts["button"])
        story = self.game.story_manager
        # the banner: name, research level, the game's Complete / Perfect ball
        if self.bar is not None:
            screen.blit(pygame.transform.smoothscale(self.bar, (W - 360, 120)), (180, 12))
        lv = R.level_of(story, self.sid, paid=True)
        screen.blit(big.render(self.name, True, INK), (220, 26))
        m = R.mark(story, self.sid)
        tag = "Research Level %d%s" % (lv, {"perfect": "  Perfect!", "complete": "  Complete!"}.get(m, ""))
        screen.blit(f.render(tag, True, INK), (220, 70))
        ball = R.icon("icon_list_" + m, 64) if m else None
        if ball is not None:
            screen.blit(ball, (W - 270, 40))
        # the tasks
        rows = self.rows()
        for k, (t, c, text) in enumerate(rows[self.top:self.top + ROWS]):
            y = TOP + k * ROW_H
            if self.bar is not None:
                screen.blit(pygame.transform.smoothscale(self.bar, (W - 200, ROW_H - 4)), (100, y))
            met = R.goals_met(t, c)
            done = met >= len(t[2])
            kind = self.key if t[0] in ("species_quest", "part_of_arceus") else (self.arrows if int(t[3]) > 10 else None)
            if kind is not None:
                screen.blit(kind, (122, y + (ROW_H - 10 - kind.get_height()) // 2))
            if done and self.check is not None:
                screen.blit(self.check, (W - 150, y + (ROW_H - 10 - self.check.get_height()) // 2))
            colour = DIM if t[0] in R.FIELD_ONLY else INK
            screen.blit(small.render(text, True, colour), (166, y + 11))
            if t[0] in ("species_quest", "part_of_arceus"):
                shown = "Done" if c else ("Method unknown" if t[0] == "species_quest" else "-")
            else:
                shown = "So far: %d" % c
            screen.blit(small.render(shown, True, DIM if not c else INK), (166, y + 33))
            gx = W - 170 - 58 * len(t[2])
            for j, g in enumerate(t[2]):
                reached = c >= g
                s = small.render(str(g), True, GOLD if reached else DIM)
                screen.blit(s, (gx + 58 * j + (44 - s.get_width()) // 2, y + 33))
        if len(rows) > ROWS:
            more = small.render("%d-%d of %d  (up / down)" % (self.top + 1, min(len(rows), self.top + ROWS), len(rows)),
                                True, LIGHT)
            screen.blit(more, (W - 100 - more.get_width(), TOP - 22))
        # the points and the rank
        pts = R.points(story)
        from src.world import hisui_story
        r = hisui_story.rank(story)
        nxt = R.ranks()[r + 1] if R.STORY_TOP <= r < len(R.ranks()) - 1 else None   # (stars 1-6: the story's)
        line = "Research points: %d   Rank: %d star%s%s" % (pts, r, "" if r == 1 else "s",
                                                          ("   Next rank at %d" % nxt) if nxt else "")
        s = f.render(line, True, LIGHT)
        screen.blit(s, (W // 2 - s.get_width() // 2, H - 38))
        self.game.ui_manager.draw(screen)
