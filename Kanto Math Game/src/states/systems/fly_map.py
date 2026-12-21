"""Fly, the Town Map and the PokeNav."""

import pygame
import os
from src.states.base import GameState
from src.ui.widgets import Button
from src.ui import rpg, theme
from src.ui.dialogue import ClassicDialogueBox
from src.utils import Utils
from src.config import BLACK, RED
from src.ui.mon_tags import fit_sprite


def has_center(game, key):
    """A place with a Pokemon Center: a walked map with a "center" room or Center building (a route's too: Route 10,
    Desert Town), or a menu-era place with a Heal option."""
    data = (game.loader.area_data.get("STORY_PROGRESSION", {}) or {}).get(key) or {}
    from src.states.overworld import walk_town
    m = walk_town.custom(game).get(key)
    if isinstance(m, dict) and ("center" in (m.get("rooms") or {}) or "center" in (m.get("buildings") or {}).values()
                                or "center" in (m.get("inside") or {}).values()):
        return True
    if isinstance(m, dict) and any(isinstance(o, dict) and str(o.get("action") or "").upper() == "HEAL"
                                   for p in m.get("people") or [] for o in (p if isinstance(p, list) else [p])):
        return True   # (12-17: Paldea's Centers stand outdoors, a nurse at a counter on the town's own map)
    return any(str(o.get("action") or "").upper() == "HEAL" for o in data.get("explore_options") or [])


def fly_ok(game, key):
    """Can Fly take you there (Jordan 11-17, set during Orange; every region 11-18): a place with a Pokemon Center, or
    the region's home town (every game lets you fly home), or a Fly island (Navel Rock, Birth Island). Hisui (12-17):
    shut both ways until its title and a second one, then its camps, settlements and Jubilife (src/world/hisui_travel.py)."""
    from src.world import hisui_travel
    _hisui = hisui_travel.fly_ok(game, key)
    if _hisui is not None:
        return _hisui
    data = (game.loader.area_data.get("STORY_PROGRESSION", {}) or {}).get(key) or {}
    here = (game.loader.area_data.get("STORY_PROGRESSION", {}) or {}).get(game.story_manager.current_area_key) or {}
    if (data.get("era") or "") != (here.get("era") or ""):   # (Unova two years ago, the Memory Link: Fly stays in the era you're
        return False                                        #  in - you go back the way you came; 11-25)
    from src.world import unova_city
    if not unova_city.standing(game.story_manager, key):   # (Black City or White Forest, whichever is away now)
        return False
    if data.get("fly_island"):
        return True
    region = str(data.get("region") or "KANTO").upper()
    if key == (game.story_manager.get_region_start(region) or {}).get("start_area"):
        return True
    return has_center(game, key)


def fly_name(game, key):
    """The name Fly shows for a place: a route's own town its "fly_point" name (Desert Town on Route 64), else the area's."""
    from src.world import hisui_travel
    if key in hisui_travel.spots(game):   # (Hisui: the camp's own name, as Legends: Arceus lists them)
        return hisui_travel.spots(game)[key][0]
    data = (game.loader.area_data.get("STORY_PROGRESSION", {}) or {}).get(key) or {}
    return (data.get("fly_point") or {}).get("name") or data.get("route_name") or key


def fly_land(game, key):
    """Fly's landing: the place itself (on a walked Orange island, outside its Center's door: walk_town._arrive; on a
    route with a town of its own, its "fly_point" (Desert Town on Route 64, Jordan 11-17): outside that Center's door)."""
    from src.states.overworld import AreaTransitionState
    game.fly_landing, game.walk_town_pos = key, None
    data = (game.loader.area_data.get("STORY_PROGRESSION", {}) or {}).get(key) or {}
    if data.get("area_type") != "town":   # (a route with a Center: Route 10, Desert Town on Route 64: outside its door)
        from src.states.overworld import walk_town
        m = walk_town.custom(game).get(key) or {}
        door = next((d for d, r in (m.get("inside") or {}).items() if r == (data.get("fly_point") or {}).get("room", "center")), None)
        if door:
            x, y = (int(v) for v in door.split(","))
            game.arrive_floor = (key, 0, [x, y + 1])
    from src.world import hisui_travel
    hisui_travel.land(game, key)   # (Hisui: at the camp, by its guard; outside Galaxy Hall - 12-17)
    from src.vfx import area_changes   # (Fly's fade, as this region's game: Jordan 11-24)
    area_changes.note_leave(game, game.story_manager.current_area_key, kind="fly")
    from src.world import feats as _feats
    _feats.note(game.story_manager, "fly")   # (Black 2's Ace Pilot Medal, 12-13)
    game.change_state(AreaTransitionState(game, key))


def flight(game, go, key):
    """The trip's scene: the carrier's flight, or into / out of Hisui the space-time rift (src/states/systems/rift_scene.py)."""
    from src.world import hisui_travel
    if hisui_travel.crosses(game, key):
        from src.states.systems.rift_scene import RiftScene
        return RiftScene(game, go)
    from src.states.systems.fly_scene import FlyScene
    return FlyScene(game, go)


class FlyState(GameState):
    """Fly: every town you've visited, three columns, grouped by region (the
    region you're in first). The list scrolls like the PC: the mouse wheel, plus the arrow
    buttons and Page Up / Page Down."""

    COLS = 3
    ROW_H = 74      # a row of towns (or a region heading)
    CELL_H = 60
    LEFT, RIGHT = 40, 90     # margins (the arrows sit in the right one)
    TOP = 104                # first row of the list (under the menu frame's header)
    BOTTOM_PAD = 20

    def __init__(self, game, previous_state):
        super().__init__(game)
        self.previous_state = previous_state
        story = game.story_manager
        fonts = game.assets.fonts
        self.btn_back = rpg.RpgButton((16, 14, 140, 52), "BACK", fonts["label"], self.go_back)
        x = game.width - self.RIGHT + 15
        self.btn_up = rpg.RpgButton((x, self.TOP, 60, 60), "UP", fonts["label"], lambda: self.scroll_by(-1), gem=False)
        self.btn_down = rpg.RpgButton((x, game.height - self.BOTTOM_PAD - 60, 60, 60), "DN", fonts["label"],
                                      lambda: self.scroll_by(1), gem=False)

        cities = []
        prog = game.loader.area_data.get("STORY_PROGRESSION", {})
        from src.world import hisui_travel
        _hisui_spots = hisui_travel.spots(game)   # (Hisui's camps: Center-like, 12-17)
        for key, data in prog.items():
            if (data.get("area_type") == "town" or data.get("fly_island") or data.get("fly_point") or has_center(game, key)
                    or key in _hisui_spots) \
                    and story.story_flags.get(f"visited_{key}") and fly_ok(game, key):   # (fly_island: Navel Rock, Birth Island;
                cities.append((key, fly_name(game, key)))                              #  fly_point: Desert Town, Route 64)
        if story.inventory.get("MT_SILVER_MAP", 0) > 0:
            silver_key = "SILVER_LEAGUE_PLATEAU"
            silver_name = prog.get(silver_key, {}).get("route_name", "Silver League")
            if not any(c[0] == silver_key for c in cities):
                cities.append((silver_key, silver_name))
        self.cities = cities

        # Rows: a heading for each region, then its towns three to a row.
        here = story.get_current_region()
        order = {r: i for i, (r, _) in enumerate(story.get_region_starts())}
        group = lambda k: str(prog.get(k, {}).get("fly_group") or story.area_region(k)).upper()   # (islands two regions share: their own heading)
        regions = sorted({group(k) for k, _ in cities},
                         key=lambda r: (r != here, order.get(r, 99), r))
        self.rows = []
        for region in regions:
            towns = [c for c in cities if group(c[0]) == region]
            self.rows.append(("heading", region.title()))
            for i in range(0, len(towns), self.COLS):
                self.rows.append(("towns", towns[i:i + self.COLS]))
        self.visible_rows = max(1, (game.height - self.TOP - self.BOTTOM_PAD) // self.ROW_H)
        self.first_row = 0
        self.cell_buttons = []

    @property
    def max_first_row(self):
        return max(0, len(self.rows) - self.visible_rows)

    def go_back(self):
        from src.states.overworld import PlayState
        if isinstance(self.previous_state, PlayState):
            self.previous_state.is_resuming = True
        self.game.change_state(self.previous_state)

    def fly_to(self, key):
        from src.states.overworld import AreaTransitionState
        from src.coop import travel
        if travel.held(self.game, travel.area_name(self.game, key), lambda: self.fly_to(key)):
            return
        self.game.change_state(flight(self.game, lambda: fly_land(self.game, key), key))

    def start(self):
        for btn in (self.btn_back, self.btn_up, self.btn_down):
            self.game.ui_manager.add_element(btn)
        self._layout()

    def scroll_by(self, rows):
        first = min(self.max_first_row, max(0, self.first_row + rows))
        if first != self.first_row:
            self.first_row = first
            self._layout()

    def _layout(self):
        """Buttons for the towns on the rows in view (rebuilt when the list scrolls)."""
        ui = self.game.ui_manager
        for btn in self.cell_buttons:
            if btn in ui.elements:
                ui.elements.remove(btn)
        self.cell_buttons = []
        width = self.game.width - self.LEFT - self.RIGHT
        cell_w = (width - (self.COLS - 1) * 16) // self.COLS
        color = next((rpg.region_color(d) for k, d in reversed(self.rows[:self.first_row + 1]) if k == "heading"), rpg.GOLD)
        for n, (kind, data) in enumerate(self.rows[self.first_row:self.first_row + self.visible_rows]):
            if kind != "towns":
                color = rpg.region_color(data)
                continue
            y = self.TOP + n * self.ROW_H
            for i, (key, name) in enumerate(data):
                rect = (self.LEFT + i * (cell_w + 16), y, cell_w, self.CELL_H)
                btn = rpg.RpgButton(rect, name.upper(), self.game.assets.fonts["label"],
                                    lambda k=key: self.fly_to(k), accent=color)
                self.cell_buttons.append(btn)
                ui.add_element(btn)
        self.btn_up.set_visibility(self.first_row > 0)
        self.btn_down.set_visibility(self.first_row < self.max_first_row)

    def handle_events(self, events):
        for event in events:
            if event.type == pygame.MOUSEBUTTONDOWN and event.button in (4, 5):  # the wheel, as in the PC
                self.scroll_by(-1 if event.button == 4 else 1)
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_PAGEDOWN:
                self.scroll_by(self.visible_rows - 1)
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_PAGEUP:
                self.scroll_by(-(self.visible_rows - 1))

    def update(self):
        pass

    def draw(self):
        screen = self.game.screen
        fonts = self.game.assets.fonts
        accent = rpg.here()
        rpg.leather_background(screen, accent)
        rpg.ribbon(screen, self.game.width // 2, 12, "FLY", fonts["button"], accent, min_w=300, h=50)
        if not self.cities:
            rpg.gilded_frame(screen, (self.game.width // 2 - 300, self.game.height // 2 - 60, 600, 120), accent)
            rpg.ink_text(screen, "You haven't visited any towns yet.", fonts["s_med"], self.game.width // 2,
                         self.game.height // 2, align="center")
        for n, (kind, data) in enumerate(self.rows[self.first_row:self.first_row + self.visible_rows]):
            if kind == "heading":
                y = self.TOP + n * self.ROW_H + self.CELL_H // 2 + 6
                color = rpg.region_color(data)
                rpg.corner_gem(screen, self.LEFT + 10, y, color, 10)
                rpg.gold_text(screen, data.upper(), fonts["button"], self.LEFT + 32, y, color=rpg.GOLD_LIGHT)
                x = self.LEFT + 32 + fonts["button"].size(data.upper())[0] + 24
                rpg.divider(screen, x, y, self.game.width - self.RIGHT - x, gem=color)
        if self.max_first_row:  # where you are in the list
            track = pygame.Rect(self.game.width - self.RIGHT + 40, self.TOP + 75, 10,
                                self.game.height - self.TOP - self.BOTTOM_PAD - 150)
            pygame.draw.rect(screen, rpg.LEATHER_DARK, track.inflate(4, 4), border_radius=7)
            pygame.draw.rect(screen, rpg.GOLD_DARK, track.inflate(4, 4), 1, border_radius=7)
            share = self.visible_rows / len(self.rows)
            h = max(30, int(track.height * share))
            y = track.y + int((track.height - h) * self.first_row / self.max_first_row)
            pygame.draw.rect(screen, rpg.GOLD, (track.x, y, track.width, h), border_radius=5)
        self.game.ui_manager.draw(screen)


class MapState(GameState):
    def __init__(self, game, previous_state, initial_message=None):
        super().__init__(game)
        self.previous_state = previous_state

        self.map_list = []
        inv = self.game.story_manager.inventory
        if inv.get("TOWN_MAP", 0) > 0:
            self.map_list.append((os.path.join(self.game.assets.assets_dir, "graphics", "region_maps", "kanto_fly.png"), "Kanto Region"))
        if inv.get("JOHTO_MAP", 0) > 0:
            self.map_list.append((os.path.join(self.game.assets.assets_dir, "graphics", "region_maps", "johto_fly.png"), "Johto Region"))

        if not self.map_list:
            self.map_list.append((os.path.join(self.game.assets.assets_dir, "graphics", "region_maps", "kanto_fly.png"), "World Map"))

        self.current_idx = 0
        self.map_img = None
        self._load_current_map()

        msg = initial_message if initial_message else [f"TOWN MAP: Exploring the {self.map_list[self.current_idx][1]}!"]
        self.dialogue_box = ClassicDialogueBox(
            Utils.get_full_dialogue_rect(game), msg, self.game.assets.fonts["med"]
        )

        self.btn_back = Button(
            (20, 20, 120, 50), "EXIT", game.assets.fonts["tiny"],
            self.go_back, bg_color=RED
        )

        cy = game.height // 2
        show_arrows = len(self.map_list) > 1
        self.btn_prev = Button((20, cy - 30, 60, 60), "<", game.assets.fonts["med"], self.prev_map, visible=show_arrows)
        self.btn_next = Button((game.width - 80, cy - 30, 60, 60), ">", game.assets.fonts["med"], self.next_map, visible=show_arrows)

    def _load_current_map(self):
        path, label = self.map_list[self.current_idx]
        if os.path.exists(path):
            try:
                raw = pygame.image.load(path).convert()
                box_top = Utils.get_full_dialogue_rect(self.game).top
                self.map_img = pygame.transform.scale(raw, (self.game.width, box_top))
            except pygame.error:
                self.map_img = None
        else:
            self.map_img = None

    def prev_map(self):
        self.current_idx = (self.current_idx - 1) % len(self.map_list)
        self._load_current_map()
        self.dialogue_box.reset([f"Now viewing: {self.map_list[self.current_idx][1]}"])

    def next_map(self):
        self.current_idx = (self.current_idx + 1) % len(self.map_list)
        self._load_current_map()
        self.dialogue_box.reset([f"Now viewing: {self.map_list[self.current_idx][1]}"])

    def go_back(self):
        from src.states.overworld import PlayState
        if isinstance(self.previous_state, PlayState):
            self.previous_state.is_resuming = True
        self.game.change_state(self.previous_state)

    def start(self):
        self.game.ui_manager.elements.clear()
        self.game.ui_manager.add_element(self.btn_back)
        self.game.ui_manager.add_element(self.btn_prev)
        self.game.ui_manager.add_element(self.btn_next)
        self.game.ui_manager.add_element(self.dialogue_box)

    def handle_events(self, events):
        for event in events:
            self.dialogue_box.handle_event(event)

    def update(self):
        self.dialogue_box.update()

    def draw(self):
        self.game.screen.fill(BLACK)
        if self.map_img:
            self.game.screen.blit(self.map_img, (0, 0))
        self.dialogue_box.draw(self.game.screen)
        self.game.ui_manager.draw(self.game.screen)


def types_of(game, pid):
    """A species' types."""
    sets = game.assets.movesets
    return [t.upper() for t in (sets.get(str(pid)) or {}).get("types", [])]


class PokeNavState(GameState):
    """HUD extension that displays exact route encounter rates and completion status."""
    def __init__(self, game, previous_state):
        super().__init__(game)
        self.previous_state = previous_state
        self.area_data = game.story_manager.get_current_area_data()
        self.pool_key = self.area_data.get("wild_pool_percentages")
        self.pool = game.loader.area_data.get(self.pool_key, {}) if self.pool_key else {}
        
        self.btn_back = rpg.RpgButton((16, 14, 140, 52), "BACK", game.assets.fonts["label"], self.go_back)

    def go_back(self):
        from src.states.overworld import PlayState
        if isinstance(self.previous_state, PlayState):
            self.previous_state.is_resuming = True
        self.game.change_state(self.previous_state)

    def start(self):
        self.game.ui_manager.add_element(self.btn_back)

    def handle_events(self, events):
        pass

    def update(self):
        pass

    def draw(self):
        """The area's wild Pokemon as gilded rows (sprite, name, caught ball, how often
        it appears), in two columns. Rare ones (< 5%) stay hidden without the Devon Scope."""
        screen = self.game.screen
        f = self.game.assets.fonts
        accent = rpg.here()
        route_name = self.area_data.get("route_name", "Unknown Area")
        nav = "DEXNAV" if self.game.story_manager.get_current_region() == "HOENN" else "POKENAV"  # (ORAS's DexNav: Hoenn, from Route 101)
        rpg.leather_background(screen, accent)
        rpg.ribbon(screen, self.game.width // 2 + 60, 12, f"{nav}  -  {route_name.upper()}", f["button"], accent, h=50)
        if not self.pool:
            rpg.gilded_frame(screen, (self.game.width // 2 - 300, self.game.height // 2 - 60, 600, 120), accent)
            rpg.ink_text(screen, "No wild Pokémon seen here.", f["s_med"], self.game.width // 2,
                         self.game.height // 2, align="center")
            self.game.ui_manager.draw(screen)
            return
        has_devon_scope = self.game.story_manager.inventory.get("DEVON_SCOPE", 0) > 0
        caught_data = self.game.data.data.get("pokedex", {})
        caught_ids = {int(v.get("id", -1)) for v in caught_data.values() if isinstance(v, dict)}
        rows = sorted(self.pool.items(), key=lambda x: x[1], reverse=True)
        top, gap, rh = 92, 12, 88
        per_col = max(1, (self.game.height - 16 - top + gap) // (rh + gap))
        cw = (self.game.width - 48 - 16) // 2
        for i, (p_id_str, chance) in enumerate(rows[:per_col * 2]):
            p_id = int(p_id_str)
            col, row = i // per_col, i % per_col
            rect = pygame.Rect(24 + col * (cw + 16), top + row * (rh + gap), cw, rh)
            rare = chance < 5
            hidden = rare and not has_devon_scope
            kinds = types_of(self.game, p_id)
            tone = rpg.type_color(kinds[0]) if kinds and not hidden else (96, 84, 72)
            rpg.gilded_frame(screen, rect, gems=False, radius=8)
            if rare and has_devon_scope:
                pygame.draw.rect(screen, rpg.GOLD_LIGHT, rect.inflate(4, 4), 2, border_radius=10)
            box = pygame.Rect(rect.x + 10, rect.y + 9, 92, rh - 18)
            rpg.inset(screen, box, fill=theme.mix(tone, rpg.LEATHER_DARK, 0.7), line=rpg.GOLD_DARK)
            rpg.poke_ball(screen, box.center, 28, rpg.GOLD, 34)
            if not hidden:
                img = self.game.assets.get_pokemon_image(p_id, "normal", False)
                if img:
                    spr = fit_sprite(img, 66, 66)
                    screen.blit(spr, spr.get_rect(center=box.center))
            else:
                rpg.gold_text(screen, "?", f["button"], box.centerx, box.centery, align="center")
            name = "???" if hidden else self.game.assets.pokemon_names.get(str(p_id), "???").title()
            rpg.ink_text(screen, name, f["label"], box.right + 16, rect.y + 28)
            if p_id in caught_ids and self.game.assets.ui_ball:
                screen.blit(pygame.transform.scale(self.game.assets.ui_ball, (24, 24)), (rect.right - 42, rect.y + 16))
            bar = pygame.Rect(box.right + 18, rect.bottom - 34, rect.right - 100 - box.right - 18, 12)
            rpg.meter(screen, bar, min(1.0, chance / 50), theme.BAG if rare else theme.POKEMON)
            rpg.gold_text(screen, f"{chance}%", f["label"], rect.right - 20, bar.centery, align="right", color=rpg.GOLD_LIGHT)
        self.game.ui_manager.draw(screen)
