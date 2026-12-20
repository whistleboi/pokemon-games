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
        self._paldea_setup()

    # Paldea (Jordan 12-20): three tracks for Scarlet / Violet's three stories, each won by its flags (src/world/paldea_story.py
    # GYM_FLAGS, the Titans' and Team Star's flags). A stop's picture is the game's own: the Leader's or boss's portrait, the
    # Titan's sprite (Great Tusk in Scarlet, Iron Treads in Violet). (flag, name, place, picture: trainer file or dex id)
    PALDEA_TRACKS = (
        ("VICTORY ROAD", (214, 120, 36), [
            ("pd_katy", "Katy", "Cortondo Gym", "katy"), ("pd_brassius", "Brassius", "Artazon Gym", "brassius"),
            ("pd_iono", "Iono", "Levincia Gym", "iono"), ("pd_kofu", "Kofu", "Cascarrafa Gym", "kofu"),
            ("pd_larry", "Larry", "Medali Gym", "larry"), ("pd_ryme", "Ryme", "Montenevera Gym", "ryme"),
            ("pd_tulip", "Tulip", "Alfornada Gym", "tulip"), ("pd_grusha", "Grusha", "Glaseado Gym", "grusha")],
         ("pd_champion", "Champion", "the Pokemon League", "geeta")),
        ("PATH OF LEGENDS", (60, 150, 96), [
            ("pd_klawf", "Klawf", "Stony Cliff Titan, South Province (Area Three)", 950),
            ("pd_bombirdier", "Bombirdier", "Open Sky Titan, West Province (Area One)", 962),
            ("pd_orthworm", "Orthworm", "Lurking Steel Titan, East Province (Area Three)", 968),
            ("pd_dondozo", "Dondozo", "False Dragon Titan, Casseroya Lake", 977),
            ("pd_tusk", "Great Tusk", "Quaking Earth Titan, Asado Desert", 984)], None),
        ("STARFALL STREET", (150, 64, 170), [
            ("pd_giacomo", "Giacomo", "Segin Squad's base, West Province (Area One)", "giacomo"),
            ("pd_mela", "Mela", "Schedar Squad's base, East Province (Area One)", "mela"),
            ("pd_atticus", "Atticus", "Navi Squad's base, Tagtree Thicket", "atticus"),
            ("pd_ortega", "Ortega", "Ruchbah Squad's base, North Province (Area Three)", "ortega"),
            ("pd_eri", "Eri", "Caph Squad's base, North Province (Area One)", "eri")],
         ("pd_star_done", "Cassiopeia", "Team Star's last stand", "penny")),
    )

    def _medal(self, pic, size=100):
        """A round medal of a trainer's portrait (file under sprites/trainers) or a Pokemon's sprite (a dex id)."""
        surf = pygame.Surface((size, size), pygame.SRCALPHA)
        img = None
        try:
            if isinstance(pic, int):
                img = self.game.assets.get_pokemon_image(pic, "normal", False)
            else:
                path = Utils.get_actual_path(os.path.join(self.game.assets.trainers_dir), f"{pic}.png")
                img = pygame.image.load(path).convert_alpha() if os.path.exists(path) else None
        except Exception:
            img = None
        pygame.draw.circle(surf, (40, 32, 28), (size // 2, size // 2), size // 2)
        if img is not None:
            box = img.get_bounding_rect()
            img = img.subsurface(box) if box.w and box.h else img
            k = (size * (0.92 if isinstance(pic, int) else 1.25)) / max(img.get_width(), img.get_height())
            if not isinstance(pic, int):   # (a portrait: the head and shoulders)
                k = size * 1.15 / img.get_width() if img.get_width() > img.get_height() * 0.6 else size * 1.5 / img.get_width()
            img = pygame.transform.scale(img, (max(1, int(img.get_width() * k)), max(1, int(img.get_height() * k))))
            layer = pygame.Surface((size, size), pygame.SRCALPHA)
            layer.blit(img, img.get_rect(midtop=(size // 2, 4)) if not isinstance(pic, int) else img.get_rect(center=(size // 2, size // 2)))
            mask = pygame.Surface((size, size), pygame.SRCALPHA)
            pygame.draw.circle(mask, (255, 255, 255, 255), (size // 2, size // 2), size // 2 - 2)
            layer.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
            surf.blit(layer, (0, 0))
        return surf

    def _paldea_setup(self):
        """Paldea's page: the Gym badges are the Leaders' flags (the card's badge row too), and the three tracks' medals."""
        story = self.game.story_manager
        flags = story.story_flags
        try:
            from src.world import paldea_version as pv
            violet = pv.version(story) == "VIOLET"
        except Exception:
            violet = False
        self.paldea_rows = []
        for title, col, stops, last in self.PALDEA_TRACKS:
            row = []
            for flag, name, place, pic in list(stops) + ([last] if last else []):
                if flag == "pd_tusk" and violet:
                    name, pic = "Iron Treads", 990
                row.append((flag, name, place, self._medal(pic), bool(flags.get(flag)), last is not None and flag == last[0]))
            self.paldea_rows.append((title, col, row))
        gyms = self.PALDEA_TRACKS[0][2]
        self.region_maps["PALDEA"] = {flag: i for i, (flag, *_r) in enumerate(gyms, start=1)}
        self.badge_sprites["PALDEA"] = {i: self.paldea_rows[0][2][i - 1][3] for i in range(1, len(gyms) + 1)}
        self.earned_badges["PALDEA"] = [f for f, *_r in gyms if flags.get(f)] + list(self.earned_badges.get("PALDEA", []))
        for flag, name, place, _p in gyms:
            self.leaders.setdefault(flag, (name, place))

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
        if region == "PALDEA" and 1 <= i <= len(self.PALDEA_TRACKS[0][2]):
            return f"{self.PALDEA_TRACKS[0][2][i - 1][1]}'s Badge"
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
        "GALAR": ("carbon", (74, 26, 62), None, "crown", "GALAR LEAGUE BADGE CASE"),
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
            title = self.page_titles.get(region, f"{region} STAR RANKS" if ranked else "PALDEA STORIES" if region == "PALDEA" else f"{region} BADGES")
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
        if region == "PALDEA" and getattr(self, "paldea_rows", None):
            return self._draw_paldea(screen, f, accent)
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
        ring = region == "GALAR"   # (Jordan 12-20: Sword / Shield's round case - the badges in a ring round the League's crest)
        if ring:
            import math
            R = tray.h // 2 + 2
            hub = (tray.centerx, tray.centery)
            rp, rr = R - 54, 40
            disc = pygame.Surface((2 * R, 2 * R), pygame.SRCALPHA)
            disc.blit(rpg.material((2 * R, 2 * R), mat, theme.shade(base, 0.8), seed=11), (0, 0))
            m = pygame.Surface((2 * R, 2 * R), pygame.SRCALPHA)
            pygame.draw.circle(m, (255, 255, 255, 255), (R, R), R)
            disc.blit(m, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
            pygame.draw.circle(screen, (0, 0, 0), (hub[0] + 5, hub[1] + 7), R + 6)
            screen.blit(disc, (hub[0] - R, hub[1] - R))
            pygame.draw.circle(screen, rpg.GOLD_DARK, hub, R + 6, 6)
            pygame.draw.circle(screen, rpg.GOLD, hub, R + 2, 2)
            pygame.draw.circle(screen, rpg.BRONZE, hub, R - 10, 1)
            pygame.draw.circle(screen, theme.shade(base, 0.5), hub, rp - rr - 14)
            pygame.draw.circle(screen, rpg.GOLD, hub, rp - rr - 14, 2)
            done = earned_n / max(1, count)   # (a gold arc round the crest: how far round the ring you are)
            if done:
                pygame.draw.arc(screen, rpg.GOLD_LIGHT, pygame.Rect(0, 0, 2 * (rp - rr - 6), 2 * (rp - rr - 6)).move(
                    hub[0] - (rp - rr - 6), hub[1] - (rp - rr - 6)), math.pi / 2 - 2 * math.pi * done, math.pi / 2, 4)
            self._emblem(screen, "crown", (hub[0], hub[1] - 22), 24, rpg.GOLD)
            rpg.gold_text(screen, "GALAR", f["label"], hub[0], hub[1] + 16, align="center", color=rpg.GOLD_LIGHT)
            rpg.ink_text(screen, f"{earned_n} / {count}", f["caption"], hub[0], hub[1] + 40, align="center", color=rpg.INK_DIM)
            spots = [(int(hub[0] + rp * math.cos(-math.pi / 2 + 2 * math.pi * (i - 1) / count)),
                      int(hub[1] + rp * math.sin(-math.pi / 2 + 2 * math.pi * (i - 1) / count))) for i in range(1, count + 1)]
            # the Gyms listed down both sides, as the League Card does
            half = (count + 1) // 2
            for i in range(1, count + 1):
                left = i <= half
                k = (i - 1) if left else (i - 1 - half)
                rowh = min(64, (tray.h - 10) // half)
                y = tray.y + 10 + k * rowh + rowh // 2
                x0 = tray.x + 10 if left else hub[0] + R + 40
                x1 = hub[0] - R - 40 if left else tray.right - 10
                earned = any(badge_map.get(b) == i for b in earned_list)
                plate = pygame.Rect(x0, y - rowh // 2 + 4, x1 - x0, rowh - 8)
                pygame.draw.rect(screen, rpg.LEATHER_DARK, plate, border_radius=8)
                pygame.draw.rect(screen, rpg.GOLD if earned else rpg.GOLD_DARK, plate, 1, border_radius=8)
                rpg.gold_text(screen, f"{i}", f["s_med"], plate.x + 22, plate.centery, align="center",
                              color=rpg.GOLD_LIGHT if earned else rpg.GOLD_DARK)
                who = next((self.leaders.get(b) for b, n in badge_map.items() if n == i and b in self.leaders), None)
                nm = self._badge_name(region, i) if earned else "???"
                rpg.ink_text(screen, nm, f["label"], plate.x + 44, plate.centery - (9 if who and earned else 0),
                             color=rpg.INK if earned else rpg.INK_DIM)
                if who and earned:
                    rpg.ink_text(screen, f"{who[0]} - {who[1]}", f["caption"], plate.x + 44, plate.centery + 12, color=rpg.INK_DIM)
        for i in range(1, count + 1):
            c, r = (i - 1) % cols, (i - 1) // cols
            row_n = min(cols, count - r * cols)   # (a short last row is centred)
            x0 = tray.x + (tray.w - row_n * cw) / 2
            cx, cy = int(x0 + c * cw + cw / 2), int(tray.y + r * ch + (ch - 34) / 2 + 4)
            if ring:
                cx, cy = spots[i - 1]
            earned = any(badge_map.get(b) == i for b in earned_list)
            rpg.pocket(screen, shape, (cx, cy), rr, lining, rpg.GOLD, earned, accent)
            sprite = self.badge_sprites.get(region, {}).get(i)
            if sprite:
                size = int(rr * (1.75 if ring else 1.45)) if shape not in ("diamond", "star") else int(rr * 1.15)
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
            if not ring:   # (the ring's names are in the lists at its sides)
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

    def _draw_paldea(self, screen, f, accent):
        """Paldea (Jordan 12-20): Scarlet / Violet's three stories as three tracks - Victory Road's eight Gyms to the
        Champion, the Path of Legends' five Titans, Starfall Street's five Team Star bases to Cassiopeia - each stop a
        medal with the game's own portrait or sprite, the road lit as far as you've come."""
        from src.ui import rpg
        mat, base = self.THEMES["PALDEA"][0], self.THEMES["PALDEA"][1]
        case = self.case_rect
        rpg.gilded_frame(screen, case, accent, fill=None, radius=12)
        inner = case.inflate(-16, -16)
        screen.blit(rpg.material(inner.size, mat, base), inner.topleft)
        lid = pygame.Rect(inner.x, inner.y, inner.w, 50)
        shade = pygame.Surface(lid.size, pygame.SRCALPHA)
        shade.fill((0, 0, 0, 100))
        screen.blit(shade, lid.topleft)
        pygame.draw.line(screen, rpg.GOLD_DARK, (lid.x, lid.bottom), (lid.right, lid.bottom), 2)
        name = "THE TREASURE HUNT"
        plate = pygame.Rect(0, 0, max(360, f["label"].size(name)[0] + 120), 34)
        plate.center = lid.center
        pygame.draw.rect(screen, rpg.LEATHER_DARK, plate, border_radius=8)
        pygame.draw.rect(screen, rpg.GOLD, plate, 2, border_radius=8)
        rpg.gold_text(screen, name, f["label"], plate.centerx, plate.centery, align="center", color=rpg.GOLD_LIGHT)
        for x in (plate.x - 30, plate.right + 30):
            self._emblem(screen, "sun", (x, plate.centery), 14, rpg.GOLD)
        total = sum(len(r) for _t, _c, r in self.paldea_rows)
        got = sum(1 for _t, _c, r in self.paldea_rows for s in r if s[4])
        rpg.gold_text(screen, f"{got} / {total}", f["s_med"], lid.right - 22, lid.centery, align="right", color=rpg.GOLD_LIGHT)

        area = pygame.Rect(inner.x + 14, lid.bottom + 8, inner.w - 28, inner.bottom - lid.bottom - 14)
        rh = area.h / len(self.paldea_rows)
        mouse = pygame.mouse.get_pos()
        hovered = None
        t = pygame.time.get_ticks()
        for k, (title, col, stops) in enumerate(self.paldea_rows):
            row = pygame.Rect(area.x, int(area.y + k * rh) + 4, area.w, int(rh) - 8)
            band = pygame.Surface(row.size, pygame.SRCALPHA)
            pygame.draw.rect(band, (*theme.shade(col, 0.35), 150), band.get_rect(), border_radius=10)
            screen.blit(band, row.topleft)
            pygame.draw.rect(screen, theme.shade(col, 0.8), row, 1, border_radius=10)
            # the track's label: its colour, its name, how far
            lab = pygame.Rect(row.x + 8, row.y + 8, 214, row.h - 16)
            pygame.draw.rect(screen, col, lab, border_radius=8)
            hi = pygame.Surface((lab.w, lab.h // 2), pygame.SRCALPHA)
            hi.fill((255, 255, 255, 26))
            screen.blit(hi, lab.topleft)
            pygame.draw.rect(screen, rpg.GOLD, lab, 2, border_radius=8)
            done = sum(1 for s in stops if s[4])
            rpg.ink_text(screen, title, f["label"] if f["label"].size(title)[0] < lab.w - 16 else f["caption"], lab.centerx,
                         lab.centery - 12, align="center")
            rpg.ink_text(screen, f"{done} / {len(stops)}", f["s_med"], lab.centerx, lab.centery + 14, align="center",
                         color=rpg.GOLD_LIGHT)
            # the road and its stops
            x0, x1 = lab.right + 50, row.right - 62
            n = len(stops)
            step = (x1 - x0) / max(1, n - 1)
            cy = row.centery - 4
            r = int(min(step * 0.42, (row.h - 56) * 0.5, 34))
            far = max((i for i, s in enumerate(stops) if s[4]), default=-1)
            pygame.draw.line(screen, theme.shade(col, 0.45), (x0, cy), (x1, cy), 8)
            if far >= 0:
                pygame.draw.line(screen, col, (x0, cy), (int(x0 + far * step), cy), 8)
                pygame.draw.line(screen, theme.mix(col, (255, 255, 255), 0.5), (x0, cy - 2), (int(x0 + far * step), cy - 2), 2)
            for i, (flag, nm, place, medal, won, last) in enumerate(stops):
                cx = int(x0 + i * step)
                rr = r + (6 if last else 0)
                if won:
                    rpg.shine(screen, (cx, cy), rr + 10, color=col, t=t)
                pygame.draw.circle(screen, (0, 0, 0), (cx + 2, cy + 3), rr + 3)
                img = pygame.transform.smoothscale(medal, (2 * rr, 2 * rr))
                if not won:
                    img.fill((0, 0, 0, 255), special_flags=pygame.BLEND_RGBA_MIN)
                    img.set_alpha(150)
                    pygame.draw.circle(screen, theme.shade(col, 0.3), (cx, cy), rr)
                screen.blit(img, img.get_rect(center=(cx, cy)))
                pygame.draw.circle(screen, rpg.GOLD if won else rpg.GOLD_DARK, (cx, cy), rr + 2, 3 if won or last else 2)
                if last:
                    self._emblem(screen, "crown" if flag == "pd_champion" else "star", (cx, cy - rr - 4), 10,
                                 rpg.GOLD if won else rpg.GOLD_DARK)
                if not won:
                    rpg.ink_text(screen, "?", f["s_med"], cx, cy, align="center", color=rpg.INK_DIM)
                label = nm if won else ("Champion" if last and flag == "pd_champion" else "???")
                lf = f["caption"]
                rpg.ink_text(screen, label, lf, cx, cy + rr + 14, align="center", color=rpg.INK if won else rpg.INK_DIM)
                if (pygame.Vector2(mouse) - (cx, cy)).length() <= rr + 4:
                    hovered = (title, nm, place, won)
        if hovered:
            title, nm, place, won = hovered
            line = f"{nm} - {place} - done!" if won else f"{title.title().replace(' Of ', ' of ')}: {place} - not yet."
        else:
            parts = [f"{t_.title().replace(' Of ', ' of ')} {sum(1 for s in r_ if s[4])}/{len(r_)}" for t_, _c, r_ in self.paldea_rows]
            line = "   ".join(parts)
        self._bar(screen, f, line, accent)
