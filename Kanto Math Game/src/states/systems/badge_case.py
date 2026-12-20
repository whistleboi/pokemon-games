"""The Badge Case."""

import pygame
import os
from src.states.base import GameState
from src.ui import theme
from src.utils import Utils
from src.config import WHITE


# [REF-0040: Badge Case UI]
class BadgeCaseState(GameState):
    def __init__(self, game, previous_state):
        super().__init__(game)
        self.previous_state = previous_state
        self.earned_badges = dict(game.story_manager.badges)   # (a copy: extra pages add their own lists)
        self.page_titles = {}   # (an extra page's title: Unova two years ago)

        story = game.story_manager
        starts = story.get_region_starts()
        self.unlocked_regions = [
            r for r, cfg in starts
            if (story.story_flags.get(f"unlocked_{r.lower()}_badges") or story.badges.get(r))
            and not cfg.get("no_badges")  # Orre has no Gyms
        ] or [story.starting_region]

        home = game.story_manager.starting_region
        self.unlocked_regions.sort(key=lambda r: 0 if r == home else 1)

        self.current_page_idx = 0

        f = game.assets.fonts
        # The Royal RPG frame (Jordan 12-20, src/ui/rpg.py): BACK and the BADGES / CARD tabs along the top, the region tabs
        # under the title, the case in the middle, the bar along the bottom with the region arrows.
        from src.ui import rpg
        W, H = game.width, game.height
        self.mode = "badges"    # or "card": the Trainer Card, one page per region you've been to
        self.btn_back = rpg.RpgButton((20, 16, 132, 48), "BACK", f["button"], self.go_back, accent=rpg.GOLD, gem=False)
        self.btn_badges = rpg.RpgButton((W - 330, 16, 150, 48), "BADGES", f["label"], lambda: self.set_mode("badges"))
        self.btn_card = rpg.RpgButton((W - 172, 16, 152, 48), "CARD", f["label"], lambda: self.set_mode("card"))
        self.bar_rect = pygame.Rect(60, H - 112, W - 120, 74)
        self.case_rect = pygame.Rect(60, 128, W - 120, self.bar_rect.top - 14 - 128)
        bh = self.bar_rect.h - 26
        self.btn_prev = rpg.RpgButton((self.bar_rect.right - 18 - 150, self.bar_rect.y + 13, 70, bh), "<",
                                      f["button"], self.prev_page, gem=False)
        self.btn_next = rpg.RpgButton((self.bar_rect.right - 18 - 70, self.bar_rect.y + 13, 70, bh), ">",
                                      f["button"], self.next_page, gem=False)
        self.tab_rects = []
        self.card_page = 0
        self._cards = {}
        self.leaders = {}   # badge name -> (leader, place): the bar names who gave it

        self.region_maps = {
            "KANTO": {
                "BOULDER": 1, "CASCADE": 2, "THUNDER": 3, "RAINBOW": 4,
                "SOUL": 5, "MARSH": 6, "VOLCANO": 7, "EARTH": 8
            },
            "JOHTO": {
                "ZEPHYR": 1, "HIVE": 2, "PLAIN": 3, "FOG": 4,
                "STORMBADGE": 5, "MINERAL": 6, "GLACIER": 7, "RISING": 8
            },
            "HOENN": {
                "STONE": 1, "KNUCKLE": 2, "DYNAMO": 3, "HEAT": 4,
                "BALANCE": 5, "FEATHER": 6, "MIND": 7, "RAIN": 8
            }
        }

        self.badge_sprites = {"KANTO": {}, "JOHTO": {}, "HOENN": {}}
        for i in range(1, 9):
            k_img = game.assets.get_badge_image(i, "kanto")
            if k_img:
                self.badge_sprites["KANTO"][i] = pygame.transform.scale(k_img, (100, 100))

            j_img = game.assets.get_badge_image(i, "johto")
            if j_img:
                self.badge_sprites["JOHTO"][i] = pygame.transform.scale(j_img, (100, 100))

            h_img = game.assets.get_badge_image(i, "hoenn")
            if h_img:
                self.badge_sprites["HOENN"][i] = pygame.transform.scale(h_img, (100, 100))

        self.rank_regions = set()   # (regions ranked by stars instead of badges: Hisui's Galaxy Team ranks, REGION_START "ranks")
        for region, cfg in starts:
            if region in self.region_maps:
                continue
            if cfg.get("ranks"):
                self.rank_regions.add(region)
                self.region_maps[region] = {b: i + 1 for i, b in enumerate(cfg["ranks"])}
                self.badge_sprites[region] = {i + 1: self._rank_sprite(i + 1) for i in range(len(cfg["ranks"]))}
                continue
            badges = story.get_region_gym_badges(region)
            order = cfg.get("badge_order") or []   # (the games' order, when the areas' order isn't it: Unova's Humilau)
            badges = [b for b in order if b in badges] + [b for b in badges if b not in order]
            self.region_maps[region] = {b: i + 1 for i, b in enumerate(badges)}
            numbered = cfg.get("badge_images", [])
            sprites = {}
            for i, badge in enumerate(badges, start=1):
                img = None
                if i <= len(numbered):
                    path = Utils.get_actual_path(game.assets.badges_dir, f"{numbered[i - 1]}.png")
                    if os.path.exists(path):
                        img = pygame.image.load(path).convert_alpha()
                sprites[i] = (pygame.transform.scale(img, (100, 100)) if img
                              else self._placeholder_badge(badge))
            self.badge_sprites[region] = sprites

        # A region's extra pages ("badge_pages" in its REGION_START): Unova two years ago, open from the first trip back
        # by the Memory Link and kept into today - each badge earned by its flag, after the region's own page.
        for region, cfg in starts:
            for page in cfg.get("badge_pages", []):
                if not story.story_flags.get(page.get("unlock_flag", "")):
                    continue
                key = page["key"]
                rows = page.get("badges", [])
                self.region_maps[key] = {name: i for i, (name, _flag, _img) in enumerate(rows, start=1)}
                self.earned_badges[key] = [name for name, flag, _img in rows if story.story_flags.get(flag)]
                sprites = {}
                for i, (name, _flag, img_id) in enumerate(rows, start=1):
                    path = Utils.get_actual_path(game.assets.badges_dir, f"{img_id}.png")
                    sprites[i] = (pygame.transform.scale(pygame.image.load(path).convert_alpha(), (100, 100))
                                  if os.path.exists(path) else self._placeholder_badge(name))
                self.badge_sprites[key] = sprites
                self.page_titles[key] = page.get("title", key)
                if page.get("color"):
                    self.REGION_COLORS = dict(self.REGION_COLORS, **{key: tuple(page["color"])})
                at = self.unlocked_regions.index(region) + 1 if region in self.unlocked_regions else len(self.unlocked_regions)
                self.unlocked_regions.insert(at, key)

        try:
            for akey, area in game.loader.area_data.get("STORY_PROGRESSION", {}).items():
                for gk in ["gym"] + [k for k in area if k.startswith("gym_")]:
                    gym = area.get(gk)
                    leader = gym.get("leader") if isinstance(gym, dict) else None
                    if isinstance(leader, dict) and leader.get("badge_reward"):
                        self.leaders.setdefault(leader["badge_reward"], (str(leader.get("name") or "").title(),
                                                                         area.get("route_name") or akey.replace("_", " ").title()))
        except Exception:
            pass
        self.card_regions = self._card_regions()

    def _card_regions(self):
        """The Trainer Card's pages: every region you've been to, in story order (Orre and Hisui too)."""
        story = self.game.story_manager
        try:
            seen = story.visited_regions()
        except Exception:
            seen = set()
        out = [r for r, cfg in story.get_region_starts() if r in seen or r in self.unlocked_regions]
        cur = str(story.get_current_region() or "").upper()
        if cur and cur not in out and cur in dict(story.get_region_starts()):
            out.append(cur)
        return out or [story.starting_region]

    def set_mode(self, mode):
        """BADGES / CARD: keep to the same region where the other has it."""
        if mode == self.mode:
            return
        here = self.page_region()
        self.mode = mode
        pages = self.pages()
        if here in pages:
            self.set_page(pages.index(here))

    def pages(self):
        return self.card_regions if self.mode == "card" else self.unlocked_regions

    def page_index(self):
        return self.card_page if self.mode == "card" else self.current_page_idx

    def set_page(self, i):
        n = len(self.pages())
        if not n:
            return
        if self.mode == "card":
            self.card_page = i % n
        else:
            self.current_page_idx = i % n

    def page_region(self):
        pages = self.pages()
        return pages[self.page_index() % len(pages)] if pages else "KANTO"

    def _rank_sprite(self, n):
        """A star rank's pocket: a gold star with its number (Legends: Arceus's Galaxy Team ranks)."""
        surf = pygame.Surface((100, 100), pygame.SRCALPHA)
        BadgeCaseState._draw_star(surf, (50, 50), 44)
        Utils.draw_text_outline(surf, str(n), self.game.assets.fonts["button"], WHITE, 50, 54)
        return surf

    def _placeholder_badge(self, badge_name):
        surf = pygame.Surface((100, 100), pygame.SRCALPHA)
        pygame.draw.circle(surf, (200, 170, 60), (50, 50), 46)
        pygame.draw.circle(surf, (120, 90, 20), (50, 50), 46, 4)
        label = badge_name.replace("_", " ")[:8]
        Utils.draw_text_outline(surf, label, self.game.assets.fonts["tiny"], WHITE, 50, 50)
        return surf

    def prev_page(self):
        if len(self.pages()) > 1:
            self.set_page(self.page_index() - 1)

    def next_page(self):
        if len(self.pages()) > 1:
            self.set_page(self.page_index() + 1)

    def go_back(self):
        from src.states.overworld import PlayState
        if isinstance(self.previous_state, PlayState):
            self.previous_state.is_resuming = True
        self.game.change_state(self.previous_state)

    def start(self):
        for b in (self.btn_back, self.btn_badges, self.btn_card, self.btn_prev, self.btn_next):
            self.game.ui_manager.add_element(b)

    def handle_events(self, events):
        for e in events:
            if e.type == pygame.KEYDOWN and e.key in (pygame.K_PAGEUP, pygame.K_q):   # (L / R on a controller)
                self.prev_page()
            elif e.type == pygame.KEYDOWN and e.key in (pygame.K_PAGEDOWN, pygame.K_e):
                self.next_page()
            elif e.type == pygame.KEYDOWN and e.key == pygame.K_TAB:
                self.set_mode("card" if self.mode == "badges" else "badges")
            elif e.type == pygame.MOUSEBUTTONDOWN and getattr(e, "button", 1) == 1:
                for i, (_r, rect) in enumerate(self.tab_rects):
                    if rect.collidepoint(e.pos):
                        self.set_page(i)

    def update(self):
        pass

    REGION_COLORS = {"KANTO": (196, 58, 52), "JOHTO": (52, 84, 170), "HOENN": (44, 140, 84),
                     "SINNOH": (110, 78, 168), "UNOVA": (70, 74, 86), "KALOS": (40, 112, 178),
                     "ALOLA": (214, 128, 40), "GALAR": (168, 44, 92), "PALDEA": (200, 82, 44),
                     "ORANGE": (226, 132, 30), "HISUI": (46, 70, 120)}

    def _badge_name(self, region, i):
        """The badge in pocket i ("Boulder Badge"), from the region's own list; a star rank's name ("3-Star Rank")."""
        if region in getattr(self, "rank_regions", ()):
            return f"{i}-Star Rank"
        for name, n in self.region_maps.get(region, {}).items():
            if n == i:
                words = name.replace("_", " ").title().replace("Badge", "").strip()
                return f"{words} Badge"
        return f"Badge {i}"

    def _starred(self, region, i):
        """Pocket i's badge won again in the League Redo (src/world/league_redo.py)."""
        from src.world import league_redo
        if region in self.page_titles:   # (an extra page has no League Redo)
            return False
        names = [n for n, k in self.region_maps.get(region, {}).items() if k == i]
        return any(league_redo.has_badge(self.game.story_manager, region, n) for n in names)

    @staticmethod
    def _draw_star(screen, center, r):
        import math
        pts = [(center[0] + (r if k % 2 == 0 else r * 0.45) * math.sin(math.pi * k / 5),
                center[1] - (r if k % 2 == 0 else r * 0.45) * math.cos(math.pi * k / 5)) for k in range(10)]
        pygame.draw.polygon(screen, (255, 214, 64), pts)
        pygame.draw.polygon(screen, (150, 100, 10), pts, 3)


    # ---------------------------------------------------------------- the look (Jordan 12-20: a case of its own per region)
    # region -> (material, its colour, pocket shape, lid emblem, the case's name). Materials and shapes: src/ui/rpg.py.
    THEMES = {
        "KANTO": ("velvet", (128, 26, 30), None, "ball", "INDIGO LEAGUE CASE"),
        "JOHTO": ("wood", (96, 44, 26), "square", "bell", "JOHTO LACQUER BOX"),
        "HOENN": ("silk", (22, 86, 112), "hex", "wave", "HOENN TIDE CASE"),
        "SINNOH": ("crystal", (70, 52, 124), "diamond", "gem", "SINNOH CRYSTAL CASE"),
        "UNOVA": ("steel", (64, 68, 78), "octagon", "yinyang", "UNOVA STEEL CASE"),
        "UNOVA_PAST": ("steel", (50, 54, 70), "octagon", "yinyang", "UNOVA STEEL CASE  -  TWO YEARS AGO"),
        "KALOS": ("silk", (30, 58, 122), None, "fleur", "KALOS JEWEL BOX"),
        "ALOLA": ("sand", (176, 124, 70), None, "flower", "ALOLA TRIAL CHARMS"),
        "GALAR": ("carbon", (74, 26, 62), "shield", "crown", "GALAR LEAGUE PINS"),
        "PALDEA": ("canvas", (150, 72, 42), "hex", "sun", "PALDEA GYM PATCHES"),
        "HISUI": ("wood", (78, 56, 38), "star", "star", "GALAXY TEAM RANKS"),
        "ORANGE": ("sand", (190, 140, 80), None, "shell", "ORANGE CREW CASE"),
    }

    @staticmethod
    def _emblem(screen, kind, c, r, col):
        """The lid's small emblem, drawn in gold."""
        import math
        from src.ui import rpg
        x, y = c
        dark = rpg.GOLD_DARK
        if kind == "ball":
            pygame.draw.circle(screen, col, c, r)
            pygame.draw.rect(screen, dark, (x - r, y - 2, 2 * r, 4))
            pygame.draw.circle(screen, dark, c, r // 3 + 2)
            pygame.draw.circle(screen, rpg.GOLD_LIGHT, c, r // 3 - 1)
        elif kind == "bell":
            pygame.draw.polygon(screen, col, [(x - r * .5, y - r * .7), (x + r * .5, y - r * .7), (x + r * .9, y + r * .6), (x - r * .9, y + r * .6)])
            pygame.draw.circle(screen, col, (x, y + int(r * .75)), r // 4)
            pygame.draw.line(screen, dark, (x - r * .8, y + r * .45), (x + r * .8, y + r * .45), 2)
        elif kind == "wave":
            for k in range(3):
                pts = [(x - r + i, y - r * .5 + k * r * .5 + r * .22 * math.sin(i / r * 6.3)) for i in range(0, 2 * r + 1, 2)]
                pygame.draw.lines(screen, col, False, pts, 3)
        elif kind == "gem":
            pts = [(x, y - r), (x + r * .8, y - r * .2), (x, y + r), (x - r * .8, y - r * .2)]
            pygame.draw.polygon(screen, col, pts)
            pygame.draw.line(screen, dark, (x - r * .8, y - r * .2), (x + r * .8, y - r * .2), 2)
            pygame.draw.line(screen, dark, (x, y - r), (x, y + r), 1)
        elif kind == "yinyang":   # (Black and White: a circle half black, half white)
            pygame.draw.circle(screen, (30, 30, 36), c, r)
            half = [(x + r * math.cos(a / 20.0 * math.pi + math.pi / 2), y + r * math.sin(a / 20.0 * math.pi + math.pi / 2)) for a in range(21)]
            pygame.draw.polygon(screen, (240, 240, 244), half)
            pygame.draw.circle(screen, col, c, r, 2)
        elif kind == "fleur":
            pygame.draw.ellipse(screen, col, (x - r * .25, y - r, r * .5, r * 1.3))
            pygame.draw.ellipse(screen, col, (x - r, y - r * .3, r * .7, r * .5))
            pygame.draw.ellipse(screen, col, (x + r * .3, y - r * .3, r * .7, r * .5))
            pygame.draw.rect(screen, col, (x - r * .6, y + r * .3, r * 1.2, r * .18))
        elif kind == "flower":
            for k in range(5):
                a = k * 1.2566
                pygame.draw.circle(screen, col, (int(x + r * .55 * math.cos(a)), int(y + r * .55 * math.sin(a))), int(r * .45))
            pygame.draw.circle(screen, dark, c, r // 4)
        elif kind == "crown":
            pygame.draw.polygon(screen, col, [(x - r, y + r * .6), (x - r, y - r * .4), (x - r * .5, y), (x, y - r * .8),
                                              (x + r * .5, y), (x + r, y - r * .4), (x + r, y + r * .6)])
            pygame.draw.line(screen, dark, (x - r, y + r * .3), (x + r, y + r * .3), 2)
        elif kind == "sun":
            for k in range(12):
                a = k * math.pi / 6
                pygame.draw.line(screen, col, (x + r * .55 * math.cos(a), y + r * .55 * math.sin(a)), (x + r * math.cos(a), y + r * math.sin(a)), 3)
            pygame.draw.circle(screen, col, c, int(r * .45))
        elif kind == "star":
            from src.ui.rpg import shape_points
            pygame.draw.polygon(screen, col, shape_points("star", c, r))
        elif kind == "shell":
            for k in range(-3, 4):
                pygame.draw.line(screen, col, (x, y + r * .7), (x + k * r * .3, y - r * .7), 3)
            pygame.draw.arc(screen, col, (x - r, y - r, 2 * r, 2 * r), 0.3, 2.84, 3)
        else:
            pygame.draw.circle(screen, col, c, r, 3)

    def draw(self):
        from src.ui import rpg
        screen = self.game.screen
        f = self.game.assets.fonts
        W = self.game.width
        region = self.page_region()
        accent = tuple(self.REGION_COLORS.get(region, rpg.region_color(region)))[:3]
        rpg.leather_background(screen, accent)
        self.btn_badges.active, self.btn_card.active = self.mode == "badges", self.mode == "card"
        for b in (self.btn_badges, self.btn_card):
            b.accent = accent
        pages = self.pages()
        many = len(pages) > 1
        self.btn_prev.visible = self.btn_next.visible = many
        if self.mode == "card":
            title = "TRAINER CARD"
        else:
            ranked = region in self.rank_regions
            title = self.page_titles.get(region, f"{region} STAR RANKS" if ranked else f"{region} BADGES")
        rpg.ribbon(screen, W // 2, 14, title, f["button"], accent, min_w=360)
        labels = {k: ("UNOVA (PAST)" if k == "UNOVA_PAST" else k) for k in pages}
        cols = {k: self.REGION_COLORS.get(k) for k in pages}
        self.tab_rects = rpg.region_tabs(screen, [labels[k] for k in pages], labels[region], f["caption"], 84, 70, W - 70,
                                         colors={labels[k]: cols[k] for k in pages if cols[k]}) if many else []
        if self.mode == "card":
            self._draw_card(screen, f, region, accent)
        else:
            self._draw_case(screen, f, region, accent)
        hints = ([("L/R", "Region")] if many else []) + [("TAB", "Card" if self.mode == "badges" else "Badges"), ("ESC", "Back")]
        rpg.hint_chips(screen, hints, f["caption"], y=self.game.height - 18)
        self.game.ui_manager.draw(screen)

    def _bar(self, screen, f, line, accent):
        from src.ui import rpg
        bar = self.bar_rect
        rpg.gilded_frame(screen, bar, accent, fill=rpg.LEATHER_DARK, radius=8)
        bf = f["s_med"]
        room = (self.btn_prev.rect.x - 20 if self.btn_prev.visible else bar.right - 20) - (bar.x + 34)
        if bf.size(line)[0] > room:
            bf = f["label"]
        rpg.ink_text(screen, line, bf, bar.x + 34, bar.centery)

    def _draw_card(self, screen, f, region, accent):
        from src.ui import rpg
        from src.ui.trainer_card import TrainerCard, facts_region
        card = self._cards.get(region)
        if card is None:
            card = self._cards[region] = TrainerCard(self.game, facts_region(self.game, region))
        r = pygame.Rect(0, 0, 900, self.case_rect.h + 4)
        r.midtop = (self.game.width // 2, self.case_rect.y - 2)
        card.draw(screen, r)
        bar = self.bar_rect
        self._bar(screen, f, "", accent)
        rpg.gold_text(screen, "PARTY", f["label"], bar.x + 34, bar.centery)
        card.draw_party(screen, bar.x + 120, bar.y + 10, 6 * 60)
        place = card.facts.get("place") if region == str(self.game.story_manager.get_current_region()).upper() else ""
        where = f"Now in {place}" if place else ("Party kept in the " + region.title() + " PC" if card.party_icons else "No party here yet")
        rpg.ink_text(screen, where, f["label"], bar.x + 510, bar.centery, color=rpg.INK_DIM)

    def _draw_case(self, screen, f, region, accent):
        from src.ui import rpg
        ranked = region in self.rank_regions
        mat, base, shape, emblem, case_name = self.THEMES.get(region, ("velvet", theme.shade(accent, 0.6), None, "ball",
                                                                         f"{region.replace('_', ' ')} BADGE CASE"))
        badge_map = self.region_maps.get(region, {})
        earned_list = self.earned_badges.get(region, [])
        count = max(badge_map.values(), default=8)
        earned_n = sum(1 for i in range(1, count + 1) if any(badge_map.get(b) == i for b in earned_list))

        # The case: a gilded rim, the lid's strip with its name plate, the lined tray with a pocket per badge.
        case = self.case_rect
        rpg.gilded_frame(screen, case, accent, fill=None, radius=12)
        inner = case.inflate(-16, -16)
        screen.blit(rpg.material(inner.size, mat, base), inner.topleft)
        lid = pygame.Rect(inner.x, inner.y, inner.w, 56)
        shade = pygame.Surface(lid.size, pygame.SRCALPHA)
        shade.fill((0, 0, 0, 90))
        screen.blit(shade, lid.topleft)
        pygame.draw.line(screen, rpg.GOLD_DARK, (lid.x, lid.bottom), (lid.right, lid.bottom), 2)
        plate = pygame.Rect(0, 0, max(360, f["label"].size(case_name)[0] + 120), 38)
        plate.center = lid.center
        pygame.draw.rect(screen, rpg.LEATHER_DARK, plate, border_radius=8)
        pygame.draw.rect(screen, rpg.GOLD, plate, 2, border_radius=8)
        rpg.gold_text(screen, case_name, f["label"], plate.centerx, plate.centery,
                      align="center", color=rpg.GOLD_LIGHT)
        for x in (plate.x - 34, plate.right + 34):
            self._emblem(screen, emblem, (x, plate.centery), 15, rpg.GOLD)
        rpg.gold_text(screen, f"{earned_n} / {count}", f["s_med"], lid.right - 22, lid.centery,
                      align="right", color=rpg.GOLD_LIGHT)

        tray = pygame.Rect(inner.x + 26, lid.bottom + 14, inner.w - 52, inner.bottom - lid.bottom - 24)
        cols = 5 if count > 8 else (4 if count > 5 else count)
        rows = (count + cols - 1) // cols
        cw, ch = tray.w / cols, tray.h / rows
        rr = int(min(cw * 0.5 - 18, (ch - 40) * 0.5))
        lining = theme.shade(base, 0.55)
        mouse = pygame.mouse.get_pos()
        hovered, stars = None, 0
        t = pygame.time.get_ticks()
        for i in range(1, count + 1):
            c, r = (i - 1) % cols, (i - 1) // cols
            row_n = min(cols, count - r * cols)   # (a short last row is centred)
            x0 = tray.x + (tray.w - row_n * cw) / 2
            cx, cy = int(x0 + c * cw + cw / 2), int(tray.y + r * ch + (ch - 34) / 2 + 4)
            earned = any(badge_map.get(b) == i for b in earned_list)
            rpg.pocket(screen, shape, (cx, cy), rr, lining, rpg.GOLD, earned, accent)
            sprite = self.badge_sprites.get(region, {}).get(i)
            if sprite:
                size = int(rr * 1.45) if shape not in ("diamond", "star") else int(rr * 1.15)
                img = pygame.transform.smoothscale(sprite, (size, size))
                if earned:
                    rpg.shine(screen, (cx, cy), rr + 6, t=t)
                else:   # the badge's shape pressed into the lining, where it will go
                    img.fill((0, 0, 0, 255), special_flags=pygame.BLEND_RGBA_MIN)
                    img.set_alpha(70)
                screen.blit(img, img.get_rect(center=(cx, cy)))
                if earned and (t // 90 + i * 7) % 40 == 0:
                    rpg.sparkle(screen, cx + rr // 2, cy - rr // 2, 7)
            name = self._badge_name(region, i) if earned else f"No. {i}"
            nf = f["label"] if f["label"].size(name)[0] <= cw - 26 else f["caption"]
            tag = pygame.Rect(0, 0, min(int(cw) - 14, nf.size(name)[0] + 26), 26)
            tag.midtop = (cx, cy + rr + 10)
            pygame.draw.rect(screen, rpg.LEATHER_DARK, tag, border_radius=6)
            pygame.draw.rect(screen, rpg.GOLD if earned else rpg.GOLD_DARK, tag, 1, border_radius=6)
            rpg.ink_text(screen, name, nf, tag.centerx, tag.centery, align="center",
                         color=rpg.INK if earned else rpg.INK_DIM)
            starred = earned and not ranked and self._starred(region, i)
            if starred:  # won again in the League Redo
                self._draw_star(screen, (cx + rr - 4, cy - rr + 4), 16)
                stars += 1
            if (pygame.Vector2(mouse) - (cx, cy)).length() <= rr + 8:
                hovered = (i, earned, starred)

        # The bar: the badge under the pointer (and who gave it), else how many.
        if hovered:
            i, earned, starred = hovered
            name = self._badge_name(region, i)
            who = next((self.leaders.get(b) for b, n in badge_map.items() if n == i and b in self.leaders), None)
            by = f" - from {who[0]}, {who[1]}" if who and who[0] and earned else ""
            line = (f"{name} - won again in the League Redo!" if starred
                    else f"{name}{by}" if earned
                    else f"{i}-Star Rank: not yet reached." if ranked else f"Badge No. {i}: not yet earned.")
        else:
            line = (f"{earned_n} of {count} badges from two years ago." if region in self.page_titles
                    else f"Galaxy Team rank: {earned_n} of {count} stars." if ranked
                    else f"{earned_n} of {count} {region.title()} badges.")
            if stars:
                line += f"  League Redo: {stars} of {count}."
        self._bar(screen, f, line, accent)
