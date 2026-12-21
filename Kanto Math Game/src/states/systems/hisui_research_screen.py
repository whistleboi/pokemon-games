"""A Hisui Pokemon's research tasks (canon gaps G11, 12-15), in the Royal RPG look with Legends: Arceus's own marks
(assets/graphics/hisui_research/, from the game's pokedex_detail*.arc by dev/builders/hisui_research_ui.py): the
research level, then one row a task - the game's own wording, its goals with the ones reached ticked,
the count so far, the game's double-arrow mark on a 20-point task and its check once every goal is met. Opened from the
Pokedex entry's TASKS button (Hisui's view); up / down scroll, ESC or BACK goes back. The rules are
src/world/hisui_research.py's."""
import pygame

from src.states.base import GameState
from src.ui import rpg, theme
from src.world import hisui_research as R

GOLD = (196, 150, 52)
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
        self.btn_back = rpg.RpgButton((24, 16, 140, 50), "BACK", f["button"], self.go_back)
        self.arrows = _tint(R.icon("task_icon_b", 30), rpg.INK)
        self.key = _tint(R.icon("task_icon_imp", 30), rpg.INK)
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
        accent = rpg.region_color("HISUI")
        rpg.leather_background(screen, accent)
        fonts = self.game.assets.fonts
        f, small = fonts["button"], fonts.get("label", fonts["button"])
        story = self.game.story_manager
        rpg.ribbon(screen, W // 2, 10, self.name, f, accent, min_w=440)
        # its level, and the game's Complete / Perfect ball
        m = R.mark(story, self.sid)
        tag = "Research Level %d%s" % (R.level_of(story, self.sid, paid=True),
                                       {"perfect": "  Perfect!", "complete": "  Complete!"}.get(m, ""))
        rpg.gold_text(screen, tag, small, W // 2, 92, align="center")
        ball = R.icon("icon_list_" + m, 48) if m else None
        if ball is not None:
            screen.blit(ball, ball.get_rect(midright=(W // 2 - small.size(tag)[0] // 2 - 14, 92)))
        # the tasks
        rows = self.rows()
        rpg.gilded_frame(screen, pygame.Rect(64, TOP - 20, W - 128, ROWS * ROW_H + 36), accent)
        for k, (t, c, text) in enumerate(rows[self.top:self.top + ROWS]):
            r = pygame.Rect(86, TOP + k * ROW_H, W - 172, ROW_H - 6)
            done = R.goals_met(t, c) >= len(t[2])
            rpg.inset(screen, r, fill=theme.mix(accent, rpg.LEATHER, 0.6) if done else rpg.LEATHER, line=rpg.GOLD if done else rpg.GOLD_DARK)
            kind = self.key if t[0] in ("species_quest", "part_of_arceus") else (self.arrows if int(t[3]) > 10 else None)
            if kind is not None:
                screen.blit(kind, kind.get_rect(center=(r.x + 32, r.centery)))
            if done and self.check is not None:
                screen.blit(self.check, self.check.get_rect(center=(r.right - 32, r.centery)))
            rpg.ink_text(screen, text, small, r.x + 64, r.y + r.h * 3 // 10)
            if t[0] in ("species_quest", "part_of_arceus"):
                shown = "Done" if c else ("Method unknown" if t[0] == "species_quest" else "-")
            else:
                shown = "So far: %d" % c
            rpg.ink_text(screen, shown, small, r.x + 64, r.y + r.h * 7 // 10, color=rpg.INK if c else rpg.INK_DIM)
            gx = r.right - 64 - 58 * len(t[2])
            for j, g in enumerate(t[2]):
                rpg.gold_text(screen, str(g), small, gx + 58 * j + 22, r.y + r.h * 7 // 10, align="center",
                              color=rpg.GOLD if c >= g else (120, 106, 88))
        if len(rows) > ROWS:
            rpg.ink_text(screen, "%d-%d of %d  (up / down)" % (self.top + 1, min(len(rows), self.top + ROWS), len(rows)),
                         fonts["caption"], W - 80, 92, align="right", color=rpg.INK_DIM)
        # the points and the rank
        pts = R.points(story)
        from src.world import hisui_story
        r = hisui_story.rank(story)
        nxt = R.ranks()[r + 1] if R.STORY_TOP <= r < len(R.ranks()) - 1 else None   # (stars 1-6: the story's)
        line = "Research points: %d   Rank: %d star%s%s" % (pts, r, "" if r == 1 else "s",
                                                          ("   Next rank at %d" % nxt) if nxt else "")
        rpg.gold_text(screen, line, small, W // 2, H - 22, align="center", color=rpg.GOLD_LIGHT)
        self.game.ui_manager.draw(screen)
