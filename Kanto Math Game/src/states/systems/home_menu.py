"""The MENU (Jordan, 11-08): a trainer's home screen. Your party on the left, your journey in the middle, everything you
can open on the right. Math Stats and Journal progress are here too.

12-06, Jordan: "could it open up as a pop up menu on screen like the games" (FireRed's start menu as the picture): the
MENU is a list that pops up over the map - the arrows move its cursor, ENTER / X / SPACE open, ESC / M close (EXIT too),
a tap opens a row, a tap off it closes. The party and journey cards are left to POKEMON and STATS."""
import types

import pygame

from src.states.base import GameState
from src.states.menu_grid import MenuGridState, _glyph
from src.ui import rpg, theme


def journal_progress(story, region=None):
    """(missions done, missions in all) for a region (the current one if None)."""
    keep = None
    try:
        if region is not None:
            keep = story.__dict__.get("get_current_region")
            story.get_current_region = lambda *a: region
        total = len(story.region_missions())
        done = sum(1 for m in story.get_all_journal_entries() if m.get("status") == "COMPLETED")
        return min(done, total), total
    except Exception:
        return 0, 0
    finally:
        if region is not None:
            del story.get_current_region
            if keep is not None:
                story.get_current_region = keep


def entries_for(state):
    """What the MENU offers on a town or route: by the order Jordan picked, what's unlocked only."""
    game, by_name = state.game, {b.text: b.callback for b in state.menu_entries}

    def phone_open():
        from src.states.systems.phone import PhoneState
        game.change_state(PhoneState(game, game.current_state))
    from src.world import phone as _phone
    if not _phone.has_phone(game.story_manager):
        phone_open = None

    def radio_open():
        from src.states.systems.radio import RadioState
        game.change_state(RadioState(game, game.current_state))
    from src.world import radio as _radio
    if not _radio.has_radio(game.story_manager):
        radio_open = None

    def amie_open():   # (12-13: Pokemon-Amie from the MENU in every region, as on X / Y's and ORAS's lower screen)
        from src.states.amie import AmieState
        game.change_state(AmieState(game, game.current_state))
    if not any(p is not None and not getattr(p, "is_egg", False) for p in game.story_manager.player_team):
        amie_open = None

    def training_open():   # (12-13: Super Training, as on X / Y's lower screen - src/states/super_training.py)
        from src.states.super_training import SuperTrainingState
        game.change_state(SuperTrainingState(game, game.current_state))
    if amie_open is None:
        training_open = None

    def stoutland():   # (12-14, Alola gap G6: Stoutland Search on / off, as USUM's Ride Pager - src/world/rides.py)
        from src.world import rides
        line = rides.toggle_stoutland(game.story_manager)
        if hasattr(state, "is_resuming"):
            state.is_resuming = True
        game.change_state(state)
        if hasattr(state, "flash"):
            state.flash(line, 150)
    try:
        _al = str(game.story_manager.get_current_region()).upper() == "ALOLA"
    except Exception:
        _al = False
    if not (_al and (game.story_manager.story_flags or {}).get("al_ride_stoutland")):
        stoutland = None

    def roto_loto():   # (12-14, Alola gap G3: the Rotom Dex's daily spin - src/world/roto_loto.py)
        from src.world import roto_loto as _rl
        _rl.open_loto(game, state)
    if not __import__("src.world.roto_loto", fromlist=["unlocked"]).unlocked(game.story_manager):
        roto_loto = None

    def pelago():   # (12-14, Alola gap G10: Poke Pelago's islands - src/world/pelago.py)
        from src.states.pelago import PelagoState
        game.change_state(PelagoState(game, state))
    if not __import__("src.world.pelago", fromlist=["unlocked"]).unlocked(game.story_manager):
        pelago = None

    def plaza():   # (12-14, Alola gap G11: Festival Plaza and back - src/world/festival_plaza.py)
        __import__("src.world.festival_plaza", fromlist=["menu"]).menu(game, state)
    if not (__import__("src.world.festival_plaza", fromlist=["unlocked"]).unlocked(game.story_manager)
            and hasattr(state, "go_to_area")):
        plaza = None

    camp = __import__("src.world.galar_curry", fromlist=["menu_camp"]).menu_camp(state)   # (12-15, Galar G15: Shield's X-menu Camp on a walked route)

    def coop():
        from src.states.coop_lobby import CoopState
        game.change_state(CoopState(game, state, "host"))
    out = [("POKEMON", getattr(state, "_open_party", None), theme.POKEMON), ("BAG", by_name.get("BAG"), theme.BAG),
           ("POKEDEX", getattr(state, "_open_pokedex", None), theme.FIGHT), ("MAP", by_name.get("MAP"), theme.RUN),
           ("JOURNAL", by_name.get("JOURNAL"), theme.RUN), ("BADGES", by_name.get("BADGES"), theme.BAG), ("PC", by_name.get("PC"), theme.POKEMON),
           ("CAMP", camp, theme.BAG),   # (no FLY: MAP is the one map you fly from, every region's device - Jordan 12-21)
           ("NAV", by_name.get("NAV"), theme.POKEMON),
           ("PHONE", phone_open, theme.FIGHT), ("RADIO", radio_open, theme.RUN),
           ("POKETCH", __import__("src.world.poketch", fromlist=["opener"]).opener(game), theme.POKEMON),   # (Platinum's watch: src/world/poketch.py)
           ("STATS", lambda: game.change_state(StatsState(game, game.current_state)), theme.MEGA), ("AMIE", amie_open, theme.FIGHT),
           ("TRAINING", training_open, theme.POKEMON), ("STOUTLAND", stoutland, theme.RUN), ("ROTO LOTO", roto_loto, theme.MEGA), ("PELAGO", pelago, theme.RUN), ("PLAZA", plaza, theme.MEGA),
           ("TRADE", __import__("src.world.trading", fromlist=["opener"]).opener(game, state), theme.RUN),   # (12-15: the region's Wonder Trade)
           ("SAVE", by_name.get("SAVE"), theme.POKEMON), ("LOAD", by_name.get("LOAD"), theme.BAG), ("CO-OP", coop, theme.MEGA),
           ("OPTIONS", by_name.get("OPTIONS"), theme.BACK), ("QUIT", "quit", theme.FIGHT)]
    return [e for e in out if e[1]]


class HomeMenuState(MenuGridState):
    def __init__(self, game, previous_state, entries, mission=None):
        self.mission_fn = mission
        rows = [types.SimpleNamespace(text=t, callback=(self.ask_quit if c == "quit" else self._and_back(c)), bg_color=b) for t, c, b in entries]
        super().__init__(game, previous_state, rows)
        w, h = game.width, game.height
        self.quitting = False
        f = game.assets.fonts
        self._parts = {}
        # (the pop-up: a column of rows over the map's right side, the map itself behind it, not dimmed)
        self.backdrop = getattr(previous_state, "_menu_backdrop", None) or game.screen.copy()
        n = len(self.tiles) + 1
        row_h = min(36 if n <= 16 else 34, (h - 24 - 40) // n)
        pw = 300
        ph = n * row_h + 40
        self.panel = pygame.Rect(w - 176 - pw, max(12, min(84, h - ph - 12)), pw, ph)
        for i, b in enumerate(self.tiles + [self.btn_close]):   # (EXIT below a gold line)
            b.rect = pygame.Rect(self.panel.x + 14, self.panel.y + 14 + i * row_h + (12 if b is self.btn_close else 0), pw - 28, row_h)
        self.row_h = row_h
        self.cursor = 0
        self.quit_box = pygame.Rect(w // 2 - 250, 178, 500, 330)
        self.quit_buttons = [
            rpg.RpgButton((w // 2 - 200, 270, 400, 62), "SAVE & QUIT TO TITLE", f["label"], lambda: self._quit(True), accent=(60, 150, 90)),
            rpg.RpgButton((w // 2 - 200, 344, 400, 62), "QUIT TO TITLE (NO SAVE)", f["label"], lambda: self._quit(False), accent=(190, 66, 58)),
            rpg.RpgButton((w // 2 - 200, 418, 400, 62), "CANCEL", f["label"], self.cancel_quit, accent=(120, 110, 100))]
        self._nav()

    def _and_back(self, callback):
        """Open a screen so that its BACK / CANCEL comes back to this menu, not the map."""
        def run():
            callback()
            screen = self.game.current_state
            if screen is self:
                return
            for attr in ("previous_state", "back", "return_state"):
                if getattr(screen, attr, None) is self.previous_state:
                    setattr(screen, attr, self)
            if type(screen).__name__ == "OptionsState":
                screen.on_close = self._options_closed
        return run

    def _options_closed(self):
        self.game.update_save_data()
        self.game.change_state(self)

    def ask_quit(self):
        self.quitting = True
        self._nav()

    def cancel_quit(self):
        self.quitting = False
        self._nav()

    def _nav(self):
        """The cursor goes over the menu, or over the quit box while it's up, never both (12-15)."""
        for b in self.tiles + [self.btn_close]:
            b.nav_hidden = self.quitting
        for b in self.quit_buttons:
            b.nav_hidden = not self.quitting

    def _quit(self, save):
        from src.states.menus import MainMenuState
        if save:
            self.game.update_save_data()
            self.game.data.save()
        self.game.change_state(MainMenuState(self.game))

    def start(self):
        ui = self.game.ui_manager
        ui.elements.clear()
        for b in self.tiles + [self.btn_close]:
            ui.add_element(b)

    def _rows(self):
        return self.tiles + [self.btn_close]

    def _party_screen(self):
        tile = next((b for b in self.tiles if b.label == "POKEMON"), None)
        if tile is not None:
            tile.callback()

    def handle_events(self, events):
        for e in events:
            if self.quitting:
                if e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE:
                    self.cancel_quit()
                elif any(b.handle_event(e) for b in self.quit_buttons):
                    return
                continue
            rows = self._rows()
            if e.type == pygame.KEYDOWN:
                if e.key in (pygame.K_ESCAPE, pygame.K_m):
                    return self.close()
                if e.key in (pygame.K_UP, pygame.K_w):
                    self.cursor = (self.cursor - 1) % len(rows)
                elif e.key in (pygame.K_DOWN, pygame.K_s):
                    self.cursor = (self.cursor + 1) % len(rows)
                elif e.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE, pygame.K_x, pygame.K_z):
                    return rows[self.cursor].callback()
            elif e.type == pygame.MOUSEMOTION:
                hit = next((i for i, b in enumerate(rows) if b.rect.collidepoint(e.pos)), None)
                if hit is not None:
                    self.cursor = hit
            elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1 and not self.panel.collidepoint(e.pos):
                return self.close()   # (a tap off the menu closes it, as before)

    def _mission(self):
        if self.mission_fn:
            return self.mission_fn()
        from src.world import guide
        return guide.tracked_mission(self.game)

    def _icon(self, b, size):
        """A row's picture: the game's own where it has one, else the MENU's drawn one."""
        key = ("icon", b.label, size)
        if key not in self._parts:
            ic = self._own_icon(b.label) or _glyph(b.label, 56, self.game)
            if b.label == "STATS":   # (its bars' ink is too dark on a dark menu)
                ic.fill((70, 70, 70, 0), special_flags=pygame.BLEND_RGBA_ADD)
            ic = ic.subsurface(ic.get_bounding_rect())
            k = size / max(ic.get_size())
            self._parts[key] = pygame.transform.smoothscale(ic, (max(1, int(ic.get_width() * k)), max(1, int(ic.get_height() * k))))
        return self._parts[key]

    def _own_icon(self, label):
        """A picture from the game for what the MENU's drawn icons leave out, or None."""
        from src.states.systems.device_menu import ICONS, _pic
        how = ICONS.get(label)
        if isinstance(how, int):   # (a Pokemon's party icon)
            from src.minigames.base import icon_frames
            return icon_frames(self.game, how, 56)[0].copy()
        if str(how).endswith(".png"):   # (the device itself)
            pic = _pic(self.game, how)
            return pygame.transform.smoothscale(pic.subsurface(pic.get_bounding_rect()), (56, 36))
        img = self.game.assets.get_item_image(how) if how else None
        return img.copy() if img else None

    def draw(self):
        """The pop-up over the map (12-06; the Royal RPG look 12-20): a gilded panel of rows, the one picked lit."""
        screen, f = self.game.screen, self.game.assets.fonts
        accent = rpg.region_color(self.game.story_manager.get_current_region())
        screen.blit(self.backdrop, (0, 0))
        rpg.gilded_frame(screen, self.panel, accent, radius=12)
        for i, b in enumerate(self._rows()):
            r, last = b.rect, b is self.btn_close
            if last:
                rpg.divider(screen, r.x + 10, r.y - 5, r.w - 20, gem=accent)
            on = i == self.cursor
            if on:
                bar = r.inflate(0, -2)
                pygame.draw.rect(screen, theme.mix(accent, rpg.LEATHER, 0.35), bar, border_radius=6)
                pygame.draw.rect(screen, rpg.GOLD, bar, 1, border_radius=6)
                rpg.corner_gem(screen, r.x + 14, r.centery, accent, 7)
            size = min(26, r.h - 8)
            if last:
                c, k = (r.x + 44, r.centery), size // 3
                for a in (1, -1):
                    pygame.draw.line(screen, (226, 110, 96), (c[0] - k, c[1] - k * a), (c[0] + k, c[1] + k * a), 4)
            else:
                ic = self._icon(b, size)
                screen.blit(ic, ic.get_rect(center=(r.x + 44, r.centery)))
            rpg.ink_text(screen, "EXIT" if last else b.label, f["label"], r.x + 70, r.centery,
                         color=rpg.GOLD_LIGHT if on else rpg.INK)
        if self.quitting:
            self._draw_quit()

    def _draw_quit(self):
        f = self.game.assets.fonts
        rpg.ask_box(self.game.screen, self.quit_box, "BACK TO THE TITLE SCREEN?", f["label"],
                    rpg.region_color(self.game.story_manager.get_current_region()))
        for b in self.quit_buttons:
            b.draw(self.game.screen)


# The records the Stats screen keeps (12-20, UI polish, Jordan: "I don't want to have math stats in the stats screen"): what
# the Quest Book's Feats count as you play (src/world/feats.py), every region added up - like the games' own record pages.
RECORDS = (("trainers", "Trainers beaten"), ("caught", "Pokemon caught"), ("eggs", "Eggs hatched"), ("evolved", "Pokemon evolved"),
           ("steps", "Steps walked"), ("fish", "Pokemon fished"), ("finds", "Items found"), ("berries", "Berries picked"),
           ("contest_wins", "Contests won"))


class StatsState(GameState):
    """Trainer records and each region's progress (the Royal RPG look, src/ui/rpg.py)."""

    def __init__(self, game, back):
        super().__init__(game)
        from src.ui import rpg
        self.back = back
        f = game.assets.fonts
        self.btn_back = rpg.RpgButton((20, 16, 132, 48), "BACK", f["button"], lambda: game.change_state(back), gem=False)

    def handle_events(self, events):
        for e in events:
            if self.btn_back.handle_event(e):
                return
            if e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE:
                return self.game.change_state(self.back)

    def update(self):
        pass

    def _regions(self, story):
        seen = [r for r, b in story.badges.items() if b]
        here = story.get_current_region()
        return ([here] if here not in seen else []) + seen

    def records(self):
        """[(name, total)]: each record added up over every region."""
        counts = getattr(self.game.story_manager, "feat_counts", None) or {}
        return [(name, sum(int((c or {}).get(key, 0) or 0) for c in counts.values())) for key, name in RECORDS]

    def draw(self):
        from src.ui import rpg
        from src.ui.trainer_card import facts_live
        screen, f, story = self.game.screen, self.game.assets.fonts, self.game.story_manager
        W, H = self.game.width, self.game.height
        accent = (150, 110, 190)
        rpg.leather_background(screen, accent)
        rpg.ribbon(screen, W // 2, 14, "TRAINER RECORDS", f["button"], accent, min_w=400)
        self.btn_back.draw(screen)
        left = pygame.Rect(32, 96, 600, H - 96 - 32)
        right = pygame.Rect(left.right + 16, 96, W - 32 - left.right - 16, H - 96 - 32)
        facts = facts_live(self.game)
        # the big four: play time, Pokedex, badges, money
        secs = int(facts.get("seconds", 0))
        tiles = (("PLAY TIME", f"{secs // 3600}:{secs // 60 % 60:02d}"), ("POKEDEX", f"{facts.get('dex', 0):,}"),
                 ("BADGES", str(story.get_total_badges())), ("MONEY", f"${story.money:,}"))
        tw = (left.w - 3 * 12) // 4
        for k, (label, value) in enumerate(tiles):
            r = pygame.Rect(left.x + k * (tw + 12), left.y, tw, 96)
            rpg.gilded_frame(screen, r, accent, fill=rpg.LEATHER, gems=False, radius=10)
            rpg.gold_text(screen, label, f["caption"], r.centerx, r.y + 26, align="center", color=rpg.GOLD_LIGHT)
            vf = f["s_med"] if f["s_med"].size(value)[0] < r.w - 16 else f["label"]
            rpg.ink_text(screen, value, vf, r.centerx, r.y + 64, align="center")
        book = pygame.Rect(left.x, left.y + 112, left.w, left.bottom - left.y - 112)
        rpg.gilded_frame(screen, book, accent, fill=rpg.LEATHER)
        rpg.gold_text(screen, "RECORDS", f["label"], book.x + 24, book.y + 28, color=rpg.GOLD_LIGHT)
        titles = facts.get("titles", 0)
        rpg.ink_text(screen, f"Champion titles  {titles}", f["caption"], book.right - 24, book.y + 28, align="right",
                     color=rpg.INK_DIM)
        rpg.divider(screen, book.x + 20, book.y + 50, book.w - 40, gem=accent)
        rows = self.records()
        rh = (book.h - 70) // len(rows)
        for k, (name, n) in enumerate(rows):
            cy = book.y + 64 + k * rh + rh // 2
            if k % 2 == 0:
                band = pygame.Surface((book.w - 40, rh - 4), pygame.SRCALPHA)
                band.fill((255, 255, 255, 10))
                screen.blit(band, (book.x + 20, cy - rh // 2 + 2))
            rpg.corner_gem(screen, book.x + 34, cy, accent if n else rpg.BRONZE, 5)
            rpg.ink_text(screen, name, f["label"], book.x + 52, cy)
            rpg.gold_text(screen, f"{n:,}", f["label"], book.right - 32, cy, align="right", color=rpg.GOLD_LIGHT if n else rpg.INK_DIM)
        # each region: its badges, its Journal
        rpg.gilded_frame(screen, right, accent, fill=rpg.LEATHER)
        rpg.gold_text(screen, "REGIONS", f["label"], right.x + 24, right.y + 28, color=rpg.GOLD_LIGHT)
        rpg.divider(screen, right.x + 20, right.y + 50, right.w - 40, gem=accent)
        from src.ui.trainer_card import _earned
        regions = self._regions(story)   # (more than eight: slimmer rows, everything on one line)
        rh = min(76, (right.h - 70) // max(1, len(regions)))
        for k, region in enumerate(regions):
            col = rpg.region_color(region)
            y = right.y + 62 + k * rh
            row = pygame.Rect(right.x + 18, y, right.w - 36, rh - 8)
            pygame.draw.rect(screen, rpg.LEATHER_DARK, row, border_radius=8)
            pygame.draw.rect(screen, col, (row.x, row.y, 6, row.h), border_top_left_radius=8, border_bottom_left_radius=8)
            slim = rh < 60
            top = row.y + (row.h - 6) // 2 if slim else row.y + 20
            rpg.ink_text(screen, region.title(), f["label"], row.x + 20, top)
            earned = len(_earned(story.badges, story.story_flags, region) or [])
            real = (story.get_region_start(region) or {}).get("ranks") or story.get_region_gym_badges(region)
            gems = max(earned, len(real or []) or 8)   # (as the Badge Case counts them; Hisui its ranks)
            for b in range(gems):
                rpg.corner_gem(screen, row.right - 20 - (gems - 1 - b) * 18, top, col if b < earned else rpg.BRONZE, 6)
            done, n = journal_progress(story, region)
            bar = pygame.Rect(row.x + 20, row.bottom - 8, row.w - 34, 5) if slim else pygame.Rect(row.x + 20, row.bottom - 22, row.w - 120, 10)
            pygame.draw.rect(screen, rpg.LEATHER, bar, border_radius=4)
            if n:
                pygame.draw.rect(screen, col, (bar.x, bar.y, int(bar.w * done / n), bar.h), border_radius=4)
            rpg.ink_text(screen, f"Journal {done}/{n}", f["tiny"], row.right - (26 + max(8, gems) * 18 if slim else 14), top if slim else bar.centery,
                         align="right", color=rpg.INK_DIM)
