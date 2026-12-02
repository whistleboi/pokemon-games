"""The Badge Case."""

import pygame
import os
from src.states.base import GameState
from src.ui.panels import CommandButton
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
        # The menu frame in the region's colour: the case (8 pockets) and the bar along the bottom
        # with the count and the region arrows.
        self.btn_back = CommandButton((16, 14, 140, 56), "BACK", f["button"], self.go_back, bg_color=theme.BACK,
                                      autosize=False)
        self.bar_rect = pygame.Rect(16, game.height - 86, game.width - 32, 78)
        self.case_rect = pygame.Rect(24, theme.HEADER_H + 16, game.width - 48,
                                     self.bar_rect.top - 12 - theme.HEADER_H - 16)
        bh = self.bar_rect.h - 28
        self.btn_prev = CommandButton((self.bar_rect.right - 18 - 230, self.bar_rect.y + 12, 110, bh), "<",
                                      f["button"], self.prev_page, bg_color=theme.TAB_OFF, autosize=False)
        self.btn_next = CommandButton((self.bar_rect.right - 18 - 110, self.bar_rect.y + 12, 110, bh), ">",
                                      f["button"], self.next_page, bg_color=theme.TAB_OFF, autosize=False)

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
        if len(self.unlocked_regions) > 1:
            self.current_page_idx = (self.current_page_idx - 1) % len(self.unlocked_regions)

    def next_page(self):
        if len(self.unlocked_regions) > 1:
            self.current_page_idx = (self.current_page_idx + 1) % len(self.unlocked_regions)

    def go_back(self):
        from src.states.overworld import PlayState
        if isinstance(self.previous_state, PlayState):
            self.previous_state.is_resuming = True
        self.game.change_state(self.previous_state)

    def start(self):
        self.game.ui_manager.add_element(self.btn_back)
        if len(self.unlocked_regions) > 1:
            self.game.ui_manager.add_element(self.btn_prev)
            self.game.ui_manager.add_element(self.btn_next)

    def handle_events(self, events):
        pass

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

    def draw(self):
        screen = self.game.screen
        f = self.game.assets.fonts
        region = self.unlocked_regions[self.current_page_idx] if self.unlocked_regions else "KANTO"
        accent = self.REGION_COLORS.get(region, theme.ACCENT["journal"])
        ranked = region in self.rank_regions
        theme.menu_background(screen, accent, self.page_titles.get(region, f"{region} STAR RANKS" if ranked else f"{region} BADGES"),
                              f["button"], title_x=176)

        badge_map = self.region_maps.get(region, {})
        earned_list = self.earned_badges.get(region, [])
        count = max(badge_map.values(), default=8)
        earned_n = sum(1 for i in range(1, count + 1) if any(badge_map.get(b) == i for b in earned_list))
        Utils.draw_text_outline(screen, f"{earned_n} / {count}", f["button"], WHITE, self.game.width - 24,
                                theme.HEADER_H // 2 - 4, align="right", outline_color=theme.shade(accent, 0.45),
                                thickness=3)

        # The case: a panel with a velvet pocket for each badge.
        theme.draw_panel(screen, self.case_rect)
        inner = self.case_rect.inflate(-32, -32)
        cols = 5 if count > 8 else 4
        rows = (count + cols - 1) // cols
        gap = 16
        cw = (inner.w - gap * (cols - 1)) // cols
        ch = (inner.h - gap * (rows - 1)) // rows
        mouse = pygame.mouse.get_pos()
        hovered = None
        stars = 0
        for i in range(1, count + 1):
            c, r = (i - 1) % cols, (i - 1) // cols
            pocket = pygame.Rect(inner.x + c * (cw + gap), inner.y + r * (ch + gap), cw, ch)
            earned = any(badge_map.get(b) == i for b in earned_list)
            velvet = (26, 26, 32)  # (Solar Eclipse's black badge case; earned pockets edged in the region's colour)
            pts = theme.chamfer(pocket, 12, tl=False)
            pygame.draw.polygon(screen, velvet, pts)
            pygame.draw.polygon(screen, accent if earned else (58, 58, 68), pts, 3 if earned else 2)
            spot = (pocket.centerx, pocket.y + (pocket.h - 34) // 2)
            pygame.draw.circle(screen, (38, 38, 46), spot, min(cw, ch - 34) // 2 - 6)
            if earned:
                pygame.draw.circle(screen, theme.shade(accent, 0.7), spot, min(cw, ch - 34) // 2 - 6, 2)
            sprite = self.badge_sprites.get(region, {}).get(i)
            if sprite:
                img = sprite.copy()
                if not earned:  # a faint outline where it will go
                    img.fill((60, 60, 70), special_flags=pygame.BLEND_RGB_MULT)
                    img.set_alpha(110)
                screen.blit(img, img.get_rect(center=spot))
            name = self._badge_name(region, i) if earned else f"#{i}"
            Utils.draw_text_outline(screen, name, f["label"] if f["label"].size(name)[0] <= cw - 12 else f["caption"],
                                    WHITE if earned else (150, 154, 170), pocket.centerx, pocket.bottom - 20,
                                    outline_color=theme.shade(velvet, 0.6), thickness=2)
            starred = earned and not ranked and self._starred(region, i)
            if starred:  # won again in the League Redo
                self._draw_star(screen, (pocket.right - 30, pocket.y + 30), 20)
                stars += 1
            if pocket.collidepoint(mouse):
                hovered = (i, earned, starred)

        # The bar: the badge under the pointer, else how many; the region arrows.
        if hovered:
            i, earned, starred = hovered
            line = (f"{self._badge_name(region, i)} - won again in the League Redo!" if starred
                    else f"{self._badge_name(region, i)} - earned!" if earned
                    else f"{i}-Star Rank: not yet reached." if ranked else f"Badge #{i}: not yet earned.")
        else:
            line = (f"{earned_n} of {count} badges from two years ago." if region in self.page_titles
                    else f"Galaxy Team rank: {earned_n} of {count} stars." if ranked
                    else f"{earned_n} of {count} {region.title()} badges.")
            if stars:
                line += f"  League Redo: {stars} of {count}."
        theme.draw_textbox(screen, self.bar_rect)
        bf = f["s_med"]
        theme.shadow_text(screen, line, bf, self.bar_rect.x + 32, self.bar_rect.centery - bf.get_height() // 2 - 2)
        if len(self.unlocked_regions) > 1:
            theme.shadow_text(screen, "Region", f["label"], self.btn_prev.rect.x - 16, self.bar_rect.centery - 12,
                              align="right")
        self.game.ui_manager.draw(screen)
