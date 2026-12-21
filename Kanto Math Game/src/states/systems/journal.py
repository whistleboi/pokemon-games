"""The Journal as a Quest Book (Jordan, 11-22; kanto_handoff/QUEST_BOOK_DESIGN.md): STORY (arcs and chapters), SIDE
(errands and events), FEATS (tiered achievements)."""

import math
import pygame
from src.states.base import GameState
from src.ui.panels import CommandButton
from src.ui import theme
from src.utils import Utils
from src.config import WHITE

TABS = ("STORY", "SIDE", "FEATS")
GOLD = (232, 176, 40)
MEDALS = ((205, 127, 50), (192, 196, 206), (240, 196, 40), (120, 220, 230), (200, 120, 240))


# [REF-0060: Journal System]
class JournalState(GameState):
    """A list at the left (the tab's arcs and chapters, errands or feats), the row picked in full at the right (its
    page, GUIDE ME), the mission being guided in the bar at the bottom."""

    ROWS = 11  # list rows on show (the P*DA's: 7)

    def __init__(self, game, previous_state, tab=None, pick=None):
        super().__init__(game)
        self.previous_state = previous_state
        self.pick = pick   # (the news it's opened at: a mission's id, or "<feat>:<tier>" - src/world/journal_news.py)
        self.entries = game.story_manager.get_all_journal_entries()
        from src.world import guide
        tracked = guide.tracked_mission(game)
        self.tab = tab or ("SIDE" if tracked and str(tracked.get("type", "")).upper() != "MAIN" else "STORY")

        f = game.assets.fonts
        H = theme.HEADER_H
        self.tab_buttons = {}
        # Orre: the book is the P*DA (its look, plus MAIL / SNAG LIST / MONITOR: src/states/systems/pda.py; Orre batch 8d)
        self.pda = str(game.story_manager.get_current_region() or "").upper() == "ORRE"
        self.pda_scroll = 0
        if not self.pda:   # the leather notebook (Jordan's pick of the mockups, 12-13: src/ui/book.py)
            self._book_layout(game)
            self._build_rows()
            return
        self.ROWS = 7
        self.btn_back = CommandButton((16, 14, 140, 56), "BACK", f["button"], self.go_back, bg_color=theme.BACK,
                                      autosize=False)
        from src.states.systems import pda
        tabs = [(t, t) for t in TABS] + [(k, label) for k, label in pda.tabs(game) if k != "journal"]
        x = game.width - 24
        for key, label in reversed(tabs):
            w = max(120, f["label"].size(label)[0] + 30)
            x -= w
            self.tab_buttons[key] = CommandButton((x, 18, w - 8, 48), label, f["label"], (lambda k=key: self.set_tab(k)),
                                                  bg_color=pda.ACCENT, autosize=False)
            x -= 4
        self.tab_buttons = dict(reversed(list(self.tab_buttons.items())))   # (left to right)
        self.bar_rect = pygame.Rect(16, game.height - 86, game.width - 32, 78)
        top = H + 16
        self.list_rect = pygame.Rect(24, top, 470, self.bar_rect.top - 12 - top)
        self.detail_rect = pygame.Rect(self.list_rect.right + 16, top, game.width - 24 - self.list_rect.right - 16,
                                       self.list_rect.h)
        arrow_y = self.list_rect.bottom - 52
        self.btn_up = CommandButton((self.list_rect.x + 12, arrow_y, 110, 42), "UP", f["label"],
                                    lambda: self.scroll(-1), bg_color=theme.ACCENT["journal"], autosize=False)
        self.btn_down = CommandButton((self.list_rect.right - 12 - 110, arrow_y, 110, 42), "DOWN", f["label"],
                                      lambda: self.scroll(1), bg_color=theme.ACCENT["journal"], autosize=False)
        d = self.detail_rect
        self.btn_guide = CommandButton((d.right - 24 - 240, d.bottom - 24 - 62, 240, 62), "GUIDE ME", f["button"],
                                       self.toggle_guide, bg_color=theme.RUN, autosize=False)
        self.guide_buttons = [self.btn_guide]
        self._build_rows()

    def _book_layout(self, game):
        from src.ui import book
        self.book_rect = pygame.Rect(60, 30, 1060, 612)
        self.list_rect = pygame.Rect(90, 52, 490, 568)     # the left page
        self.detail_rect = pygame.Rect(600, 52, 490, 568)  # the right page
        self.bar_rect = pygame.Rect(150, 664, 940, 44)     # the note along the bottom
        self.cover = book.COVERS.get(str(game.story_manager.get_current_region() or "").upper(), book.COVERS["KANTO"])
        self.btn_back = book.CloseButton(pygame.Rect(game.width - 136, 12, 124, 44), game, self.go_back)
        from src.world import fame_checker   # (Kanto and Sevii: FireRed's Fame Checker as a fourth tab - Kanto G10, 12-14)
        for i, name in enumerate(TABS + (("FAME",) if fame_checker.on(game) else ())):
            self.tab_buttons[name] = book.TabButton(pygame.Rect(1120, 96 + i * 76, 150, 62), name, game,
                                                    lambda n=name: self.set_tab(n), book.TABS[name])
        lp, d = self.list_rect, self.detail_rect
        self.btn_up = book.PageButton(pygame.Rect(lp.x + 34, lp.bottom - 58, 130, 44), "Earlier", game,
                                      lambda: self.scroll(-self.ROWS + 1), book.MUTED, -1)
        self.btn_down = book.PageButton(pygame.Rect(lp.right - 40 - 130, lp.bottom - 58, 130, 44), "Later", game,
                                        lambda: self.scroll(self.ROWS - 1), book.MUTED, 1)
        self.btn_guide = book.SealButton(pygame.Rect(d.right - 40 - 118, d.bottom - 22 - 118, 118, 118), game,
                                         self.toggle_guide)
        self.guide_buttons = [self.btn_guide]

    # ------------------------------------------------------------------ rows
    def _build_rows(self):
        """self.rows: what the list shows; self.missions: the mission behind each row (None for a feat)."""
        from src.world import guide, quest_book, feats
        story = self.game.story_manager
        tracked = guide.tracked_mission(self.game)
        rows = []
        pick, best = 0, 0
        if self.tab == "STORY":
            for n, arc in enumerate(quest_book.arcs(self.game), 1):
                if arc["state"] == "later":
                    continue   # (arcs still to come: not in the book yet)
                now = next((c for c in arc["chapters"] if c["state"] == "now"), None)
                rows.append({"kind": "arc", "n": n, "arc": arc, "title": arc["title"], "done": arc["state"] == "done",
                             "mission": (now or {}).get("mission")})
                if arc["state"] == "now":   # the arc being played: its chapters under it
                    if best < 2:   # (the chapter being played is picked; the main story's before a side story's - 12-12)
                        pick, best = len(rows) - 1, 1
                    for k, c in enumerate(arc["chapters"], 1):
                        rows.append({"kind": "chapter", "n": k, "arc_n": n, "mission": c["mission"], "chapter": c,
                                     "title": c["title"] if c["state"] != "later" else "???", "done": c["state"] == "done"})
                        if c["state"] == "now" and (3 if not arc.get("side") else 2) >= best:
                            pick, best = len(rows) - 1, 3 if not arc.get("side") else 2
        elif self.tab == "SIDE":
            side = [m for m in self.entries if str(m.get("type", "")).upper() != "MAIN"]
            side.sort(key=lambda m: 0 if m["status"] == "ACTIVE" else 1)
            for m in side:
                rows.append({"kind": "side", "mission": m, "title": m["text"], "done": m["status"] != "ACTIVE"})
                if tracked and tracked.get("id") == m["id"]:
                    pick = len(rows) - 1
        elif self.tab == "FAME":   # (FireRed's Fame Checker: src/world/fame_checker.py)
            from src.world import fame_checker
            for p in fame_checker.rows(self.game):
                rows.append({"kind": "fame", "mission": None, "person": p, "title": p["name"], "done": False})
        else:
            feats.reach(story)
            for r in feats.rows(story):
                rows.append(dict(r, kind="feat", mission=None, title=r["feat"].get("name", r["feat"]["id"]),
                                 done=r["next"] is None))
        want = getattr(self, "pick", None)   # (opened at a piece of news: that row; else a Feat with something to collect)
        for i, r in enumerate(rows):
            if want and r["kind"] != "arc" and (r["mission"] or {}).get("id") == want or r["kind"] == "feat" and want and str(want).split(":")[0] == r["feat"]["id"]:
                pick = i
                break
            if r["kind"] == "feat" and r["ready"] and not want and not (rows[pick].get("ready")):
                pick = i
        self.pick = None
        self.rows = rows
        self.missions = [r["mission"] for r in rows]   # (the mission behind each row: GUIDE ME)
        self.selected = pick if rows else 0
        self.scroll_idx = max(0, min(self.selected - 2, len(rows) - self.ROWS))
        self._tab_colours()

    def _pda_tab(self):
        """On one of the P*DA's own tabs (MAIL, SNAG LIST, MONITOR), not the book's."""
        return self.pda and self.tab not in TABS

    def _tab_colours(self):
        if self.pda:
            from src.states.systems import pda
            for name, b in self.tab_buttons.items():
                b.bg_color = theme.BAG if name == self.tab else pda.ACCENT
        else:
            for name, b in self.tab_buttons.items():
                b.on = name == self.tab

    def set_tab(self, name):
        self.tab = "STORY" if name == "journal" else name   # ("journal": the P*DA's old first tab)
        self.pda_scroll = 0
        self._look()
        if self._pda_tab():
            self._tab_colours()
        else:
            self._build_rows()
        self._guide_layout()

    def row_rect(self, k):
        r = self.list_rect
        if not self.pda:   # a line of the left page
            return pygame.Rect(r.x + 34, r.y + 82 + k * 38, r.w - 34, 38)
        h = (r.h - 12 - 64 - (self.ROWS - 1) * 8) // self.ROWS
        return pygame.Rect(r.x + 12, r.y + 12 + k * (h + 8), r.w - 24, h)

    def scroll(self, step):
        if self._pda_tab():
            from src.states.systems import pda
            self.pda_scroll = max(0, min(max(0, len(pda.rows(self.game, self.tab)) - 1), self.pda_scroll + step))
            return
        self.scroll_idx = max(0, min(max(0, len(self.rows) - self.ROWS), self.scroll_idx + step))

    def go_back(self):
        from src.states.overworld import PlayState
        if isinstance(self.previous_state, PlayState):
            self.previous_state.is_resuming = True
        self.game.change_state(self.previous_state)

    def start(self):
        for btn in [self.btn_back, self.btn_up, self.btn_down, self.btn_guide] + list(self.tab_buttons.values()):
            self.game.ui_manager.add_element(btn)
        self._look()
        self._guide_layout()

    def _look(self):
        """The tab opened: what's new in it is read, and marked "new" on its row this once; the tabs' own counts."""
        from src.world import journal_news
        found = journal_news.look(self.game)
        self.fresh = getattr(self, "fresh", set()) | {i for k, i, _n in found if k in ("story", "side", "done") and journal_news.TAB[k] == self.tab}
        journal_news.looked(self.game, self.tab)
        for name, b in self.tab_buttons.items():
            b.news = sum(1 for k, _i, _n in found if journal_news.TAB[k] == name and (k == "feat" or name != self.tab))

    def _ready(self):
        """The picked Feat's tiers to collect."""
        return (self._row() or {}).get("ready") or []

    def collect(self):
        """COLLECT: the picked Feat's lowest tier waiting; then on to the next Feat with one."""
        from src.world import feats, journal_news
        g, row = self.game, self._row()
        lines = feats.collect(g.story_manager, row["feat"], self._ready()[0])
        fid = row["feat"]["id"]
        self._build_rows()
        same = next((i for i, r in enumerate(self.rows) if r["feat"]["id"] == fid), 0)
        if self.rows[same]["ready"] or not any(r["ready"] for r in self.rows):   # (else the next one waiting: _build_rows picked it)
            self.selected = same
            self.scroll_idx = max(0, min(max(0, len(self.rows) - self.ROWS), max(same - self.ROWS + 1, min(self.scroll_idx, same))))
        g.__dict__.pop("_journal_news", None)
        self._look()
        self._guide_layout()
        if lines:
            g.show_dialogue(lines)

    def _row(self):
        return self.rows[self.selected] if 0 <= self.selected < len(self.rows) else None

    def _mission(self):
        r = self._row()
        return r and r["mission"]

    def _guide_layout(self):
        """GUIDE ME on the picked row's mission (when it's active): the route guide and the Town Map point to it
        (src/world/guide.py); GUIDING turns it off."""
        from src.world import guide
        if self._pda_tab():
            self.btn_guide.set_visibility(False)
            return
        if self._ready():   # (a Feat's reward waiting: the seal hands it over)
            self.btn_guide.text, self.btn_guide.bg_color = "COLLECT", theme.POKEMON
            self.btn_guide.set_visibility(True)
            return
        m = self._mission()
        tracked = guide.tracked_mission(self.game)
        on = bool(m and tracked and tracked.get("id") == m["id"])
        self.btn_guide.text = "GUIDING" if on else "GUIDE ME"
        self.btn_guide.bg_color = theme.BAG if on else theme.RUN
        row = self._row() or {}
        live = not row.get("chapter") or row["chapter"]["state"] == "now"
        self.btn_guide.set_visibility(bool(m) and m["status"] == "ACTIVE" and live)

    def toggle_guide(self):
        from src.world import guide
        if self._ready():
            return self.collect()
        m = self._mission()
        if m:
            tracked = guide.tracked_mission(self.game)
            self.track(m, bool(tracked) and tracked.get("id") == m["id"])

    def track(self, mission, on):
        from src.world import guide
        story = self.game.story_manager
        story.tracked_mission = "off" if on else mission["id"]
        guide._CACHE.clear()
        self._guide_layout()
        if not on:
            goal = guide.mission_target(self.game, mission)
            prog = self.game.loader.area_data.get("STORY_PROGRESSION", {})
            where = prog.get(goal, {}).get("route_name") if goal else None
            self.game.show_dialogue([f"Guiding you to {where}! Follow the gold buttons." if where
                                     else "This one doesn't point to one place. Explore to find it!"])

    def handle_events(self, events):
        for event in events:
            if event.type == pygame.MOUSEBUTTONDOWN and event.button in (4, 5):
                self.scroll(-1 if event.button == 4 else 1)
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and not self._pda_tab():
                for k in range(self.ROWS):
                    i = self.scroll_idx + k
                    if i < len(self.rows) and self.row_rect(k).collidepoint(event.pos):
                        self.selected = i
                        self._guide_layout()
                        return

    def update(self):
        pass

    # ------------------------------------------------------------------ drawing
    def _chip(self, screen, rect, text, color, font):
        pygame.draw.rect(screen, color, rect, border_radius=rect.h // 2)
        tc, oc = theme.text_on(color)
        Utils.draw_text_outline(screen, text, font, tc, rect.centerx, rect.centery, outline_color=oc, thickness=1)

    def _where(self, mission, chapter=None):
        from src.world import guide
        prog = self.game.loader.area_data.get("STORY_PROGRESSION", {})
        area = None
        if chapter and chapter.get("state") == "now":
            area = guide.mission_target(self.game, mission)
        elif chapter:
            area = None
        elif mission:
            area = guide.mission_target(self.game, mission) if mission["status"] == "ACTIVE" else None
        return prog.get(area, {}).get("route_name") if area else None

    def draw(self):
        if self.pda:
            return self._draw_classic()
        return self._draw_turning()

    # ------------------------------------------------------------------------------- page turns (12-14)
    FLIP_MS, FADE_MS = 420, 200

    def _draw_turning(self):
        """The book, with a page turn when the tab or the page of the list changes (forward for a later tab or
        "Later", back for an earlier one) and the right page fading across when another row is picked."""
        screen = self.game.screen
        now = pygame.time.get_ticks()
        view, sel = (self.tab, self.scroll_idx), (self.tab, self.selected)
        old = getattr(self, "_spread_last", None)
        if old is not None and view != getattr(self, "_shown_view", view):
            order = ("STORY", "SIDE", "FEATS", "FAME")
            a, b = self._shown_view, view
            step = (order.index(b[0]) - order.index(a[0])) if a[0] != b[0] else (b[1] - a[1])
            self._anim = ("flip", now, 1 if step > 0 else -1, old)
            snd = getattr(self.game.assets, "page_sfx", None)
            if snd:
                snd.play()
        elif old is not None and sel != getattr(self, "_shown_sel", sel) and not getattr(self, "_anim", None):
            self._anim = ("fade", now, 0, old)
        self._shown_view, self._shown_sel = view, sel
        self._draw_book()
        spread = self._spread()
        anim = getattr(self, "_anim", None)
        if anim:
            kind, start, dirn, before = anim
            t = (now - start) / (self.FLIP_MS if kind == "flip" else self.FADE_MS)
            if t >= 1:
                self._anim = None
            elif kind == "flip":
                self._flip(screen, spread, before, screen.subsurface(spread).copy(), dirn, t)
            else:
                d = self.detail_rect.move(-spread.x, -spread.y)
                part = before.subsurface(d).copy()
                part.set_alpha(int(255 * (1 - t) ** 2))
                screen.blit(part, self.detail_rect)
        self._spread_last = screen.subsurface(spread).copy()

    def _spread(self):
        lp, d = self.list_rect, self.detail_rect
        return pygame.Rect(lp.x, lp.y, d.right - lp.x, lp.h)

    def _flip(self, screen, spread, old, new, dirn, t):
        """One frame of a page turning about the spine: the leaf narrows to the spine showing the page it leaves,
        then opens on the other side showing the page it brings, shaded as it stands up."""
        t = t * t * (3 - 2 * t)   # (eased)
        sp = (self.list_rect.right + self.detail_rect.x) // 2 - spread.x
        h = spread.h
        left_w, right_w = sp, spread.w - sp
        if dirn > 0:   # forward: the right page turns over to the left
            screen.blit(old, spread.topleft, pygame.Rect(0, 0, left_w, h))
            if t < 0.5:
                src, full, side = old.subsurface((sp, 0, right_w, h)), right_w, 1
            else:
                src, full, side = new.subsurface((0, 0, left_w, h)), left_w, -1
        else:          # back: the left page turns over to the right
            screen.blit(old, (spread.x + sp, spread.y), pygame.Rect(sp, 0, right_w, h))
            if t < 0.5:
                src, full, side = old.subsurface((0, 0, left_w, h)), left_w, -1
            else:
                src, full, side = new.subsurface((sp, 0, right_w, h)), right_w, 1
        w = max(1, int(full * abs(math.cos(math.pi * t))))
        up = math.sin(math.pi * t)   # (how far the leaf stands up: 0 flat, 1 upright)
        spx = spread.x + sp
        cast = int(46 * up)   # the leaf's shadow on the page beneath
        if cast > 1:
            sh = pygame.Surface((cast, h), pygame.SRCALPHA)
            for i in range(cast):
                pygame.draw.line(sh, (30, 18, 8, int(70 * (1 - i / cast) ** 2)), (i if side > 0 else cast - 1 - i, 0),
                                 (i if side > 0 else cast - 1 - i, h))
            screen.blit(sh, (spx + w, spread.y) if side > 0 else (spx - w - cast, spread.y))
        self._bent_leaf(screen, src, full, w, side, spx, spread.y, h, up)

    def _bent_leaf(self, screen, src, full, w, side, spx, y, h, up):
        """The turning leaf, bent: drawn in thin strips from the spine out. The paper curves (strips crowd toward the
        free edge), the free edge rises and looks taller (nearer you), and the curve is shaded darker where it
        faces away from the light with a pale glint along the bend."""
        phi = 0.25 + 1.15 * up            # (the bend: most when the leaf stands up)
        lift = h * 0.07 * up
        def g(u):
            return math.sin(u * phi) / math.sin(phi)
        n = max(1, w // 4)
        edge = []
        for k in range(n):
            u0, u1 = k / n, (k + 1) / n
            sx0 = int(full * (u0 if side > 0 else 1 - u1))
            sx1 = max(sx0 + 1, int(full * (u1 if side > 0 else 1 - u0)))
            px0, px1 = w * g(u0), w * g(u1)
            dw = max(1, int(math.ceil(px1 - px0)))
            um = (u0 + u1) / 2
            top, bottom = lift * um ** 1.5, lift * 0.55 * um ** 1.5
            col = pygame.transform.scale(src.subsurface((sx0, 0, sx1 - sx0, h)), (dw, int(h + top + bottom)))
            slope = (px1 - px0) / max(1e-6, w / n)       # (narrow strips: the curve turned away, so darker)
            m = int(255 - 120 * up * (1 - min(1, slope)) - 40 * up * (1 - um))
            glint = max(0, 1 - abs(um - 0.62) / 0.1) * up
            m = max(70, min(255, m + int(50 * glint)))
            col.fill((m, m, m), special_flags=pygame.BLEND_RGB_MULT)
            x = spx + px0 if side > 0 else spx - px0 - dw
            screen.blit(col, (int(x), int(y - top)))
            if k == n - 1:
                edge = [(int(spx + side * (w - 1)), int(y - top)), (int(spx + side * (w - 1)), int(y + h + bottom))]
        if edge:
            pygame.draw.line(screen, (150, 120, 80), edge[0], edge[1], 2)

    def _draw_classic(self):
        from src.ui.dialogue import wrap_text
        from src.ui.slot_list import fit
        from src.world import guide, feats
        screen = self.game.screen
        f = self.game.assets.fonts
        accent = theme.ACCENT["journal"]
        if self.pda:
            from src.states.systems import pda
            accent = pda.ACCENT
            theme.menu_background(screen, accent, "P  DA", f["button"], title_x=176)
            sx = 176 + f["button"].size("P ")[0] - f["button"].size(" ")[0] // 2   # (the font has no star: drawn between P and DA)
            sy, r = theme.HEADER_H // 2, 9
            import math as _m
            pts = [(sx + (r if k % 2 == 0 else r * 0.45) * _m.cos(_m.pi / 2 + k * _m.pi / 5),
                    sy - (r if k % 2 == 0 else r * 0.45) * _m.sin(_m.pi / 2 + k * _m.pi / 5)) for k in range(10)]
            pygame.draw.polygon(screen, (255, 232, 120), pts)
            if self._pda_tab():
                full = self.list_rect.union(self.detail_rect)
                total, shown = pda.draw(self, screen, full, self.pda_scroll)
                self.btn_up.set_visibility(self.pda_scroll > 0)
                self.btn_down.set_visibility(self.pda_scroll + shown < total)
                self.btn_guide.set_visibility(False)
                bf = f["s_med"]
                theme.draw_textbox(screen, self.bar_rect)
                hint = {"mail": "Your e-mail, newest first.", "snag": "Every Shadow Pokemon in Orre, and where it is.",
                        "monitor": "Snacks on a Poke Spot's tray bring visitors."}[self.tab]
                theme.shadow_text(screen, hint, bf, self.bar_rect.x + 32, self.bar_rect.centery - bf.get_height() // 2 - 2)
                self.game.ui_manager.draw(screen)
                self._pda_news(screen)
                return
        else:
            theme.menu_background(screen, accent, "QUEST BOOK", f["button"], title_x=176)
        tracked = guide.tracked_mission(self.game)
        mouse = pygame.mouse.get_pos()

        # The list.
        theme.draw_panel(screen, self.list_rect)
        if not self.rows:
            empty = {"STORY": "No story yet.", "SIDE": "No errands yet.", "FEATS": "No feats here."}[self.tab]
            theme.shadow_text(screen, empty, f["label"], self.list_rect.centerx, self.list_rect.y + 60,
                              color=(220, 226, 244), shadow=theme.MENU_BG, align="center")
        for k in range(self.ROWS):
            i = self.scroll_idx + k
            if i >= len(self.rows):
                break
            row, r = self.rows[i], self.row_rect(k)
            done = row["done"]
            indent = 28 if row["kind"] == "chapter" else 0
            rr = pygame.Rect(r.x + indent, r.y, r.w - indent, r.h)
            now = row["kind"] == "chapter" and row["chapter"]["state"] == "now"
            theme.card(screen, rr, hover=rr.collidepoint(mouse), selected=i == self.selected, accent=accent,
                       fill=(220, 224, 234) if done and row["kind"] != "chapter" else theme.TEXTBOX, radius=10)
            if row["kind"] == "arc":
                tag, col = f"ARC {row['n']}", theme.FIGHT
            elif row["kind"] == "chapter":
                tag, col = f"CH. {row['n']}", GOLD if now else (theme.POKEMON if done else theme.TAB_OFF)
            elif row["kind"] == "side":
                tag, col = "SIDE", theme.RUN
            else:
                nxt = row["next"]
                tag = "COLLECT" if row["ready"] else "DONE" if nxt is None else feats.TIER_NAMES[min(nxt, 4)].upper()
                col = MEDALS[min((len(row["tiers"]) - 1) if nxt is None else nxt, 4)]
            chip = pygame.Rect(rr.x + 10, rr.centery - 12, 84, 24)
            self._chip(screen, chip, tag, col, f["caption"])
            tw = rr.right - 40 - chip.right - 12
            title = row["title"]
            if row["kind"] == "feat" and row["next"] is not None:
                title = f"{title}  {min(row['value'], row['tiers'][row['next']][0])}/{row['tiers'][row['next']][0]}"
            dim = done and row["kind"] != "chapter"
            theme.shadow_text(screen, fit(f["label"], title, tw), f["label"], chip.right + 12,
                              rr.centery - f["label"].get_height() // 2, color=(120, 126, 146) if dim else theme.TEXT)
            if row["kind"] == "chapter":
                dot = theme.POKEMON if done else (GOLD if now else theme.TAB_OFF)
            elif row["mission"] is not None:
                dot = theme.POKEMON if done else (theme.BAG if tracked and tracked.get("id") == row["mission"]["id"] else theme.RUN)
            else:
                dot = theme.POKEMON if done else theme.TAB_OFF
            pygame.draw.circle(screen, dot, (rr.right - 20, rr.centery), 8)
        if len(self.rows) > self.ROWS:
            first, last = self.scroll_idx + 1, min(len(self.rows), self.scroll_idx + self.ROWS)
            Utils.draw_text_outline(screen, f"{first}-{last} of {len(self.rows)}", f["label"], WHITE,
                                    self.list_rect.centerx, self.btn_up.rect.centery)
        self.btn_up.set_visibility(self.scroll_idx > 0)
        self.btn_down.set_visibility(self.scroll_idx + self.ROWS < len(self.rows))

        # The row picked, in full.
        d = self.detail_rect
        row = self._row()
        theme.card(screen, d, radius=16)
        if row and row["kind"] == "feat":
            self._draw_feat(screen, d, row)
        elif row:
            m, ch = row["mission"], row.get("chapter")
            hidden = ch is not None and ch["state"] == "later"
            if row["kind"] == "chapter":
                top = f"ARC {row['arc_n']}  -  CHAPTER {row['n']}"
                head = "???" if hidden else ch["title"]
                body = "This part of the story hasn't happened yet..." if hidden else ch.get("say") or ""
                status = {"done": "DONE", "now": "NOW", "open": "OPEN"}.get(ch["state"], "LATER")
            elif row["kind"] == "arc":
                top = f"ARC {row['n']}"
                head = row["title"]
                arc = row["arc"]
                if arc["state"] == "done":   # a finished arc: its chapters, as a short "previously..."
                    body = "Previously: " + "  /  ".join(c["title"] for c in arc["chapters"])
                    status = "DONE"
                else:
                    now = next((c for c in arc["chapters"] if c["state"] == "now"), None)
                    body = (now or {}).get("say") or ""
                    status = "NOW"
            else:
                top, head = "SIDE", row["title"]
                body = m.get("desc", "")
                status = "DONE" if m["status"] == "COMPLETED" else "NOW"
            chip = pygame.Rect(d.x + 24, d.y + 22, f["caption"].size(top)[0] + 28, 30)
            self._chip(screen, chip, top, theme.FIGHT if row["kind"] != "side" else theme.RUN, f["caption"])
            st = pygame.Rect(chip.right + 10, chip.y, f["caption"].size(status)[0] + 24, 30)
            self._chip(screen, st, status, theme.POKEMON if status == "DONE" else (GOLD if status == "NOW" else theme.TAB_OFF),
                       f["caption"])
            y = chip.bottom + 18
            for line in wrap_text(head, f["s_med"], d.w - 48)[:2]:
                theme.shadow_text(screen, line, f["s_med"], d.x + 24, y)
                y += 34
            y += 10
            pygame.draw.line(screen, (214, 218, 228), (d.x + 24, y), (d.right - 24, y), 2)
            y += 16
            for line in wrap_text(body, f["label"], d.w - 48)[:7]:
                theme.shadow_text(screen, line, f["label"], d.x + 24, y)
                y += 28
            ry = d.bottom - 24 - 62 - 58
            where = None if hidden or not m else self._where(m, ch)
            if where and status != "DONE":
                theme.shadow_text(screen, "Where", f["caption"], d.x + 24, ry, color=(110, 116, 136))
                theme.shadow_text(screen, where, f["label"], d.x + 24, ry + 22, color=(40, 110, 170))
            elif row["kind"] == "side" and m.get("reward") and m.get("reward") != "None":
                theme.shadow_text(screen, "Reward", f["caption"], d.x + 24, ry, color=(110, 116, 136))
                theme.shadow_text(screen, str(m["reward"]), f["label"], d.x + 24, ry + 22, color=(40, 110, 170))
        else:
            theme.shadow_text(screen, "Explore to find more!", f["s_med"], d.centerx, d.centery, align="center")

        # The bar: who's being guided.
        line = f"Guiding: {tracked['text']}" if tracked else "Pick a chapter or errand, then GUIDE ME to follow it."
        bf = f["s_med"]
        theme.draw_textbox(screen, self.bar_rect)
        theme.shadow_text(screen, fit(bf, line, self.bar_rect.w - 64), bf, self.bar_rect.x + 32,
                          self.bar_rect.centery - bf.get_height() // 2 - 2)
        self.game.ui_manager.draw(screen)
        self._pda_news(screen)

    def _pda_news(self, screen):
        """How many new things wait on each of the P*DA's tabs."""
        for b in self.tab_buttons.values():
            n = getattr(b, "news", 0)
            if n:
                at = (b.rect.right - 8, b.rect.y + 6)
                pygame.draw.circle(screen, (206, 48, 44), at, 13)
                pygame.draw.circle(screen, WHITE, at, 13, 2)
                w = self.game.assets.fonts["caption"].render(str(n) if n < 10 else "9+", True, WHITE)
                screen.blit(w, w.get_rect(center=at))

    def _draw_feat(self, screen, d, row):
        from src.ui.dialogue import wrap_text
        from src.world import feats
        f = self.game.assets.fonts
        feat = row["feat"]
        chip = pygame.Rect(d.x + 24, d.y + 22, 96, 30)
        self._chip(screen, chip, "FEAT", theme.MEGA, f["caption"])
        y = chip.bottom + 18
        theme.shadow_text(screen, row["title"], f["s_med"], d.x + 24, y)
        y += 40
        for line in wrap_text(feat.get("desc", ""), f["label"], d.w - 48)[:2]:
            theme.shadow_text(screen, line, f["label"], d.x + 24, y)
            y += 28
        y += 8
        theme.shadow_text(screen, f"So far: {row['value']:,}", f["label"], d.x + 24, y, color=(40, 110, 170))
        y += 40
        for i, (goal, reward, paid) in enumerate(row["tiers"]):
            name = feats.TIER_NAMES[min(i, 4)]
            pygame.draw.circle(screen, MEDALS[min(i, 4)] if paid or row["value"] >= goal else theme.TAB_OFF,
                               (d.x + 40, y + 14), 12)
            theme.shadow_text(screen, f"{name}: {goal:,}", f["label"], d.x + 62, y + 2,
                              color=theme.TEXT if not paid else (120, 126, 146))
            theme.shadow_text(screen, feats.reward_words(self.game, reward) + ("  (received)" if paid else "  (collect it)" if i in row["ready"] else ""),
                              f["caption"], d.x + 260, y + 6, color=(110, 116, 136))
            y += 40
            if y > d.bottom - 40:
                break

    # ------------------------------------------------------------------ the notebook (src/ui/book.py)
    def _draw_book(self):
        from src.ui import book
        from src.ui.dialogue import wrap_text
        from src.ui.slot_list import fit
        from src.world import guide, feats
        g, screen = self.game, self.game.screen
        tracked = guide.tracked_mission(g)
        mouse = pygame.mouse.get_pos()
        tab_c = book.TABS[self.tab]
        book.desk(screen)
        book.cover(screen, self.book_rect, self.cover)
        lp, d = self.list_rect, self.detail_rect
        here = str(g.story_manager.get_current_region() or "").upper()
        book.page(screen, lp, True, here)   # (the region's two games as woodcuts behind the writing, 12-14)
        book.page(screen, d, False, here)
        gut = pygame.Rect(lp.right, lp.y, d.x - lp.right, lp.h)
        for i in range(gut.w):
            t = abs(i - gut.w / 2) / (gut.w / 2)
            pygame.draw.line(screen, book.mix(book.PARCH, (201, 180, 138), t), (gut.x + i, gut.y), (gut.x + i, gut.bottom - 1))
        book.ribbon(screen, gut.x + 2, self.book_rect.y - 20, 16, self.book_rect.h + 12, tab_c)

        # The left page: the tab's list.
        region = str(g.story_manager.get_current_region() or "").title()
        title = {"STORY": "Story", "SIDE": "Errands", "FEATS": "Feats", "FAME": "Fame Checker"}[self.tab]
        hf, cf = book.hand(g, 23), book.caps(g, 16)
        text_c = book.mix(tab_c, (0, 0, 0), 0.35)
        book.initial(screen, f"{region} \u00b7 {title}" if region else title, lp.x + 40, lp.y + 22, text_c, g)   # (illuminated, 12-14)
        if self.tab == "STORY":
            note = f"{sum(1 for r in self.rows if r['kind'] == 'arc')} arcs"
        elif self.tab == "SIDE":
            n_open = sum(1 for r in self.rows if not r["done"])
            note = f"{n_open} open \u00b7 {len(self.rows) - n_open} done"
        elif self.tab == "FAME":
            note = f"{sum(sum(1 for k, _t in r['person']['facts'] if k) for r in self.rows)} notes"
        else:
            note = f"{sum(sum(1 for t in r['tiers'] if t[2]) for r in self.rows)} medals"
        book.text(screen, note, book.hand(g, 19), lp.right - 34, lp.y + 34, book.MUTED, align="right")
        book.orn_rule(screen, lp.x + 40, lp.right - 34, lp.y + 68, book.BRASS)
        book.ruled(screen, lp.x + 40, lp.right - 20, lp.y + 82, lp.y + 82 + self.ROWS * 38, 38)
        if not self.rows:
            empty = {"STORY": "No story yet.", "SIDE": "No errands yet.", "FEATS": "No feats here.",
                     "FAME": "No one famous met yet."}[self.tab]
            book.text(screen, empty, hf, lp.x + 44, lp.y + 90, book.FADED)
        for k in range(self.ROWS):
            i = self.scroll_idx + k
            if i >= len(self.rows):
                break
            row, r = self.rows[i], self.row_rect(k)
            kind, done = row["kind"], row["done"]
            picked = i == self.selected
            if picked or r.collidepoint(mouse):
                hl = pygame.Surface((r.w, r.h - 4), pygame.SRCALPHA)
                hl.fill((*(book.GOLD if kind == "chapter" or self.tab == "STORY" else tab_c), 80 if picked else 34))
                screen.blit(hl, (r.x, r.y + 1))
            cy = r.centery
            x = r.x + 6
            colour = book.FADED if done else book.INK
            if kind == "chapter":
                x += 34
                st = row["chapter"]["state"]
                book.dot(screen, x + 9, cy, "done" if done else ("now" if st == "now" else "later"))
                colour = book.FADED if done else (book.FADED if st == "later" else book.INK)
            elif kind == "fame":   # (a star: all their notes in)
                facts = row["person"]["facts"]
                full = all(k for k, _t in facts)
                book.medal(screen, x + 9, cy, 9, book.GOLD if full else book.FADED, full, dashed=not full)
                colour = book.INK
            elif kind == "feat":
                nxt = row["next"]
                got = len(row["tiers"]) if nxt is None else nxt
                if got:
                    book.medal(screen, x + 9, cy, 10, MEDALS[min(got - 1, 4)], True)
                else:
                    book.medal(screen, x + 9, cy, 9, book.FADED, False, dashed=True)
                colour = book.INK
            else:
                book.box(screen, x, cy - 9, done, book.FADED if done else (text_c if kind == "arc" else book.INK))
            x += 30
            if kind == "arc":
                lab = book.text(screen, f"Arc {row['n']}", cf, x, cy - cf.get_height() // 2, colour if done else text_c)
                x = lab.right + 10
            right = r.right - 40
            if kind == "feat":
                nxt = row["next"]
                count = "collect!" if row["ready"] else "done" if nxt is None else f"{min(row['value'], row['tiers'][nxt][0]):,} / {row['tiers'][nxt][0]:,}"
                right = book.text(screen, count, book.hand(g, 20), r.right - 38, cy - 12, text_c if row["ready"] else (94, 74, 46), align="right").x - 12
            elif row["mission"] and row["mission"]["id"] in getattr(self, "fresh", ()) and kind != "arc":   # (new since you last looked)
                right = book.text(screen, "done!" if done else "new!", cf, r.right - 40, cy - cf.get_height() // 2, (190, 46, 40), align="right").x - 12
            elif kind == "side" and tracked and row["mission"] and tracked.get("id") == row["mission"]["id"]:
                self._clip(screen, r.right - 46, cy)
                right = r.right - 60
            elif kind == "chapter" and row["chapter"]["state"] == "now":
                right = book.text(screen, "now", cf, r.right - 40, cy - cf.get_height() // 2, text_c, align="right").x - 12
            f = book.hand(g, 25 if kind == "arc" and not done else 23)
            words = fit(f, "? ? ?" if row["title"] == "???" else row["title"], right - x)
            tr = book.text(screen, words, f, x, cy - f.get_height() // 2 - 1, colour)
            if done and kind in ("chapter", "side"):
                book.strike(screen, tr, book.FADED)
        if len(self.rows) > self.ROWS:
            first, last = self.scroll_idx + 1, min(len(self.rows), self.scroll_idx + self.ROWS)
            book.text(screen, f"{first}-{last} of {len(self.rows)}", book.hand(g, 19), lp.centerx + 6,
                      lp.bottom - 48, book.MUTED, align="center")
        self.btn_up.set_visibility(self.scroll_idx > 0)
        self.btn_down.set_visibility(self.scroll_idx + self.ROWS < len(self.rows))

        # The right page: the row picked.
        row = self._row()
        if row and row["kind"] == "fame":
            self._book_fame(screen, d, row)
        elif row and row["kind"] == "feat":
            self._book_feat(screen, d, row)
        elif row and row["kind"] == "side":
            self._book_side(screen, d, row, tracked)
        elif row:
            self._book_story(screen, d, row)
        else:
            book.text(screen, "Explore to find more!", book.hand(g, 30), d.centerx, d.centery - 20, book.FADED,
                      align="center")

        # The note along the bottom: who's being guided.
        if tracked:
            book.strip(screen, self.bar_rect, "Guiding:", tracked["text"], g, book.TABS["STORY"])
        else:
            book.strip(screen, self.bar_rect, None, "Pick a chapter or errand, then GUIDE ME to follow it.", g,
                       book.FADED)
        g.ui_manager.draw(screen)

    def _clip(self, screen, x, cy):
        """A paperclip: the errand being guided."""
        c = (92, 102, 112)
        pygame.draw.line(screen, c, (x, cy + 10), (x, cy - 8), 2)
        pygame.draw.arc(screen, c, (x, cy - 14, 8, 10), 0, 3.15, 2)
        pygame.draw.line(screen, c, (x + 8, cy - 9), (x + 8, cy + 8), 2)
        pygame.draw.arc(screen, c, (x - 3, cy + 3, 14, 12), 3.14, 6.29, 2)

    def _book_body(self, screen, rect, words, f, lines, colour=None):
        from src.ui import book
        from src.ui.dialogue import wrap_text
        lh = f.get_linesize() + 6
        book.ruled(screen, rect.x, rect.right, rect.y, rect.y + lines * lh, lh)
        y = rect.y
        for line in wrap_text(words, f, rect.w)[:lines]:
            book.text(screen, line, f, rect.x, y + lh - f.get_linesize() - 4, colour or book.INK)
            y += lh
        return rect.y + lines * lh

    def _book_story(self, screen, d, row):
        from src.ui import book
        from src.ui.dialogue import wrap_text
        g = self.game
        m, ch = row["mission"], row.get("chapter")
        hidden = ch is not None and ch["state"] == "later"
        if row["kind"] == "chapter":
            top = f"Arc {row['arc_n']} \u00b7 Chapter {row['n']}"
            head = "? ? ?" if hidden else ch["title"]
            body = "This part of the story hasn't happened yet..." if hidden else ch.get("say") or ""
            status = {"done": "Done", "now": "Now", "open": "Open"}.get(ch["state"], "Later")
        else:
            arc = row["arc"]
            top, head = f"Arc {row['n']}", row["title"]
            if arc["state"] == "done":   # a finished arc: its chapters, as a short "previously..."
                body = "Previously: " + "  /  ".join(c["title"] for c in arc["chapters"])
                status = "Done"
            else:
                now = next((c for c in arc["chapters"] if c["state"] == "now"), None)
                body = (now or {}).get("say") or ""
                status = "Now"
        x, w = d.x + 36, d.w - 76
        book.text(screen, top, book.caps(g, 18), x, d.y + 28, book.MUTED)
        book.stamp(screen, d.right - 86, d.y + 40, status, g,
                   book.DONE if status == "Done" else (book.TABS["STORY"] if status == "Now" else book.FADED))
        hf = book.hand(g, 40)
        y = d.y + 64
        for line in wrap_text(head, hf, w)[:2]:
            book.text(screen, line, hf, x, y)
            y += 44
        y = self._book_body(screen, pygame.Rect(x, y + 8, w, 0), body, book.hand(g, 23), 5) + 14
        where = None if hidden or not m else self._where(m, ch)
        if where and status != "Done":
            box = pygame.Rect(x, y, w, 58)
            tint = pygame.Surface(box.size, pygame.SRCALPHA)
            tint.fill((*book.GOLD, 46))
            screen.blit(tint, box)
            book.dashed_rect(screen, box, book.BRASS)
            book.pin(screen, box.x + 24, box.centery, book.TABS["STORY"])
            book.text(screen, "Where", book.caps(g, 15), box.x + 48, box.y + 6, book.MUTED)
            book.text(screen, where, book.hand(g, 24), box.x + 48, box.y + 24)

    SIDE_LINES = 7   # (an errand's card: its page's lines at most)

    def _book_side(self, screen, d, row, tracked):
        from src.ui import book
        from src.ui.dialogue import wrap_text
        g = self.game
        m = row["mission"]
        bf = book.hand(g, 22)
        said = wrap_text(m.get("desc", ""), bf, d.w - 136)[:self.SIDE_LINES]
        c = pygame.Rect(d.x + 44, d.y + 40, d.w - 88, 124 + 28 * max(4, len(said)))   # (the card as long as its words: J14 12-15)
        book.card(screen, c, book.TABS["SIDE"])
        cf = book.caps(g, 16)
        chip = pygame.Rect(c.x + 24, c.y + 22, cf.size("Side")[0] + 22, 26)
        pygame.draw.rect(screen, book.TABS["SIDE"], chip, border_radius=13)
        book.text(screen, "Side", cf, chip.centerx, chip.centery - cf.get_height() // 2, (255, 255, 255), align="center")
        status = "Done" if m["status"] == "COMPLETED" else ("Guiding" if tracked and tracked.get("id") == m["id"] else "")
        if status:
            book.text(screen, status, cf, chip.right + 12, chip.centery - cf.get_height() // 2, book.MUTED)
        hf = book.hand(g, 36)
        y = c.y + 70
        for line in wrap_text(row["title"], hf, c.w - 48)[:1]:
            book.text(screen, line, hf, c.x + 24, y)
        y += 46
        for line in said:
            book.text(screen, line, bf, c.x + 24, y)
            y += 28
        y = c.bottom + 24
        where = self._where(m) if m["status"] == "ACTIVE" else None
        if where:
            book.pin(screen, d.x + 56, y + 20, book.TABS["SIDE"])
            book.text(screen, "Where", book.caps(g, 15), d.x + 78, y, book.MUTED)
            book.text(screen, where, book.hand(g, 24), d.x + 78, y + 16)
            y += 60
        reward = m.get("reward")
        if reward and reward != "None":
            from src.ui.slot_list import fit
            f = book.hand(g, 23)
            words = fit(f, str(reward).replace("_", " ").title() if str(reward).isupper() else str(reward), 260 if len(said) < 6 else 190)
            book.tag(screen, pygame.Rect(d.x + 44, y, max(150, f.size(words)[0] + 50), 54), "Reward", words, g)

    def _book_fame(self, screen, d, row):
        """A famous person's notes (FireRed's Fame Checker): known ones written in, the rest still '? ? ?'."""
        from src.ui import book
        from src.ui.dialogue import wrap_text
        g, p = self.game, row["person"]
        x, w = d.x + 36, d.w - 76
        book.text(screen, p["role"], book.caps(g, 18), x, d.y + 28, book.MUTED)
        book.text(screen, p["name"], book.hand(g, 40), x, d.y + 52)
        y = d.y + 112
        bf = book.hand(g, 22)
        for known, text in p["facts"]:
            book.medal(screen, x + 8, y + 12, 7, book.GOLD if known else book.FADED, known, dashed=not known)
            for line in (wrap_text(text, bf, w - 30) if known else ["? ? ?"])[:3]:
                book.text(screen, line, bf, x + 28, y, book.INK if known else book.FADED)
                y += 28
            y += 14
            if y > d.bottom - 40:
                break

    def _book_feat(self, screen, d, row):
        from src.ui import book
        from src.ui.dialogue import wrap_text
        from src.world import feats
        g = self.game
        feat = row["feat"]
        x, w = d.x + 36, d.w - 76
        book.text(screen, "Feat", book.caps(g, 18), x, d.y + 28, book.MUTED)
        hf = book.hand(g, 40)
        book.text(screen, row["title"], hf, x, d.y + 52)
        y = d.y + 104
        bf = book.hand(g, 22)
        for line in wrap_text(feat.get("desc", ""), bf, w)[:2]:
            book.text(screen, line, bf, x, y)
            y += 28
        y += 10
        nxt = row["next"]
        goal = row["tiers"][nxt if nxt is not None else -1][0]
        bar = pygame.Rect(x, y + 4, w - 130, 16)
        pygame.draw.rect(screen, (226, 211, 176), bar, border_radius=8)
        share = 1 if nxt is None else max(0.0, min(1.0, row["value"] / max(1, goal)))
        if share > 0:
            pygame.draw.rect(screen, book.DONE, (bar.x, bar.y, max(16, int(bar.w * share)), bar.h), border_radius=8)
        book.text(screen, "done" if nxt is None else f"{min(row['value'], goal):,} / {goal:,}", book.hand(g, 22),
                  d.right - 40, y - 2, align="right")
        y += 40
        tf, rf = book.hand(g, 21), book.hand(g, 19)
        for i, (goal_i, reward, paid) in enumerate(row["tiers"]):
            got = paid or i in row["ready"] or row["value"] >= goal_i
            col = MEDALS[min(i, 4)]
            if i in row["ready"]:   # (waiting to be collected)
                hl = pygame.Surface((w + 8, 42), pygame.SRCALPHA)
                hl.fill((*book.GOLD, 40 + int(30 * math.sin(pygame.time.get_ticks() / 260))))
                screen.blit(hl, (x - 6, y - 3))
            book.medal(screen, x + 18, y + 18, 17, col if got else book.mix(col, (120, 100, 80), 0.35), got,
                       dashed=not got)
            if got:
                pygame.draw.lines(screen, (255, 246, 224), False, [(x + 10, y + 18), (x + 16, y + 24), (x + 26, y + 12)], 3)
            name = f"{feats.TIER_NAMES[min(i, 4)]} \u00b7 {goal_i:,}"
            book.text(screen, name, tf, x + 48, y + 6, book.FADED if paid else book.INK)
            words = feats.reward_words(g, reward)
            rr = book.text(screen, words, rf, x + 190, y + 8, book.FADED if paid else book.MUTED)
            if paid:
                book.strike(screen, rr, book.FADED)
            y += 46
            if y > d.bottom - 60:
                break
