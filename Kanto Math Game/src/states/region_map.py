# [REF-0080: Region map and Fly]
"""The Town Map and Fly on the region's map (Jordan): each region's own town map from Pokemon
Journeys (assets/graphics/region_maps/, dev/builders/build_region_maps.py), with its towns on their squares;
a region without one (Paldea) is its part of the world map (assets/graphics/region_maps/world_map.png), towns where
assets/data/map_points.json puts them (dev/builders/build_map_points.py).

- TOWN MAP: where you are (a blinking marker), the towns you've visited, and the town your
  active Journal mission points to (a gold marker, see src/world/guide.py).
- HISUI (12-15): Legends: Arceus's own maps, the whole region and each land's (src/states/hisui_map.py).
- KANTO, JOHTO (12-17): each region's own shape painted in Hisui's style (dev/builders/painted_map.py, "look": "painted"; every region to follow).
- FLY: tap a town you've visited, then FLY. LIST opens the town list (FlyState) instead.
Tabs switch between the regions you've been to."""
import json
import os

import pygame

from src.states import frlg_map, hisui_map, map_names
from src.states.base import GameState
from src.config import WHITE, GOLD, RED, GREEN

_DATA = {}
_IMAGES = {}  # the region maps, loaded once


def map_data(game):
    """assets/data/map_points.json, loaded once."""
    if "d" not in _DATA:
        try:
            with open(os.path.join(game.assets.assets_dir, "data", "map_points.json"), encoding="utf-8") as f:
                _DATA["d"] = json.load(f)
        except OSError:
            _DATA["d"] = {"views": {}, "points": {}, "sub_views": {}}
    return _DATA["d"]


def view_of(game, area_key):
    """The map an area is drawn on: its sub-region's (Sevii, Decolore) or its region's."""
    data = map_data(game)
    for view, keys in data.get("sub_views", {}).items():
        if area_key in keys:
            return view
    region = game.story_manager.area_region(area_key)
    return region if region in data.get("views", {}) else None


def region_picture(game, region):
    """A region's own town map as a picture (its part of the world map without one), or None: the region cards."""
    data = map_data(game)
    entry = (data.get("region_maps") or {}).get(region)
    path = entry["file"] if entry else data.get("map", "graphics/region_maps/world_map.png")
    box = None if entry else data.get("views", {}).get(region)
    if not entry and not box:
        return None
    try:
        img = pygame.image.load(os.path.join(game.assets.assets_dir, path)).convert()
    except (pygame.error, FileNotFoundError):
        return None
    return img.subsurface((box[0], box[1], box[2] - box[0], box[3] - box[1])).copy() if box else img


class RegionMapState(GameState):
    TOP = 84 + 10   # under the menu frame's header (src/ui/theme.py)
    PAD = 16
    BAR_H = 78

    def __init__(self, game, previous_state, fly=False):
        super().__init__(game)
        self.previous_state = previous_state
        self.fly = fly
        story = game.story_manager
        data = map_data(game)
        prog = game.loader.area_data.get("STORY_PROGRESSION", {})
        self.names = {k: (a.get("fly_point") or {}).get("name") or a.get("route_name") or k.replace("_", " ").title()
                      for k, a in prog.items()}   # (a route's own town by its name: Desert Town on Route 64)
        _own = {k for e in (data.get("region_maps") or {}).values() for k in (e.get("points") or {})}   # (a region's own town map's points too: Orange's)
        self.visited = {k for k in set(data["points"]) | _own if story.story_flags.get(f"visited_{k}")}
        if fly:   # (Orange, Jordan 11-17: only islands with a Pokemon Center)
            from src.states.systems.fly_map import fly_ok
            self.visited = {k for k in self.visited if fly_ok(game, k)}
        here_view = view_of(game, story.current_area_key)
        views = {view_of(game, k) for k in self.visited} | ({here_view} if here_view else set())
        from src.world import hisui_travel
        if fly and not hisui_travel.open_(game):   # (no Fly in Hisui till its title and a second one; then its camps - 12-17)
            views.discard(hisui_map.VIEW)
        self.land = hisui_map.land_of(game, story.current_area_key)   # (Hisui: the land whose own map is up; None: all of it)
        if fly:   # (Fly, Jordan 12-17: only the whole of Hisui is a page; tap a land for its camps)
            self.land = None
        self.hover_land = None
        order = list(data.get("views", {}))
        self.views = sorted((v for v in views if v), key=lambda v: (v != here_view, order.index(v)))
        self.view_idx = 0
        self.selected = None
        self.hover = None
        self.hover_pos = None
        self.frame = 0
        try:
            self.world = pygame.image.load(os.path.join(game.assets.assets_dir, data.get("map", "graphics/region_maps/world_map.png"))).convert()
        except (pygame.error, FileNotFoundError):
            self.world = None
        from src.world import guide
        self.goal = guide.goal_area(game)  # the active mission's town (gold marker), or None

        from src.ui.panels import CommandButton
        from src.ui import theme
        fonts = game.assets.fonts
        W, H = game.width, game.height
        self.bar_rect = pygame.Rect(16, H - 86, W - 32, self.BAR_H)
        self.btn_back = CommandButton((16, 14, 140, 56), "BACK", fonts["button"], self.go_back, bg_color=theme.BACK,
                                      autosize=False)
        self.btn_fly = CommandButton((self.bar_rect.right - 18 - 200, self.bar_rect.y + 10, 200, self.bar_rect.h - 26),
                                     "FLY", fonts["button"], self.fly_now, bg_color=theme.POKEMON, autosize=False,
                                     visible=False)
        self.btn_list = CommandButton((W - 16 - 130, 14, 130, 56), "LIST", fonts["button"], self.open_list,
                                      bg_color=theme.RUN, autosize=False, visible=fly)
        right = W - 16 - (146 if fly else 0)
        self.btn_next = CommandButton((right - 64, 14, 64, 56), ">", fonts["button"], lambda: self.turn(1),
                                      bg_color=theme.TAB_OFF, autosize=False, visible=len(self.views) > 1)
        self.btn_prev = CommandButton((right - 64 - 10 - 64, 14, 64, 56), "<", fonts["button"], lambda: self.turn(-1),
                                      bg_color=theme.TAB_OFF, autosize=False, visible=len(self.views) > 1)
        self.btn_whole = CommandButton((right - 64 - 10 - 64 - 10 - 196, 14, 196, 56), "ALL HISUI",
                                       fonts["button"], self.open_land, bg_color=theme.TAB_OFF, autosize=False, visible=False)
        self._layout()

    # ---------------------------------------------------------------- layout
    @property
    def view(self):
        return self.views[self.view_idx] if self.views else None

    def _region_map(self):
        """This region's own town map: (image, {area: [x, y]}), or None (it uses the world map)."""
        entry = map_data(self.game).get("region_maps", {}).get(self.view) if self.view else None
        if self.view == hisui_map.VIEW and entry:
            if self.land is None:
                img = hisui_map.whole(self.game)
                return (img, {}) if img else None
            entry = hisui_map.lands(self.game)[self.land]
        if not entry:
            return None
        if entry["file"] not in _IMAGES:
            try:
                _IMAGES[entry["file"]] = pygame.image.load(
                    os.path.join(self.game.assets.assets_dir, entry["file"])).convert()
            except (pygame.error, FileNotFoundError):
                _IMAGES[entry["file"]] = None
        img = _IMAGES[entry["file"]]
        return (img, entry["points"]) if img else None

    def _layout(self):
        """Scale this region's map (its own, or its part of the world map) to fit under the title bar."""
        self.map_img, self.map_rect, self.scale = None, pygame.Rect(0, 0, 0, 0), 1.0
        area_w = self.game.width - 2 * self.PAD
        area_h = self.game.height - self.TOP - self.BAR_H - 2 * self.PAD
        own = self._region_map()
        if own:
            crop, x0, y0 = own[0], 0, 0
            x1, y1 = crop.get_size()
        else:
            box = map_data(self.game)["views"].get(self.view) if self.view else None
            if not box or not self.world:
                return
            x0, y0, x1, y1 = box
            crop = self.world.subsurface((x0, y0, x1 - x0, y1 - y0))
        self.scale = min(area_w / (x1 - x0), area_h / (y1 - y0))
        if own and frlg_map.entry(self) and self.scale >= 1:   # (a game's own pixel map: whole pixels)
            self.scale = int(self.scale)
        w, h = int((x1 - x0) * self.scale), int((y1 - y0) * self.scale)
        painted = self.view == hisui_map.VIEW or (map_data(self.game).get("region_maps", {}).get(self.view) or {}).get("look") == "painted"
        grow = pygame.transform.smoothscale if painted else pygame.transform.scale
        self.map_img = grow(crop, (w, h))  # crisp pixel art, like the games (Hisui's and Johto's are paintings - 12-17)
        self.map_rect = self.map_img.get_rect(center=(self.game.width // 2, self.TOP + area_h // 2))
        self.origin = (x0, y0)
        hisui = self.view == hisui_map.VIEW
        self.btn_whole.set_visibility(hisui and self.land is not None)
        for btn in (self.btn_prev, self.btn_next):   # (Hisui: they step through its lands too)
            btn.set_visibility(hisui or len(self.views) > 1)

    def towns(self):
        """(area key, screen position) of every town on this map."""
        own = self._region_map()
        if own:
            points = own[1].items()
        else:
            points = [(k, p) for k, p in map_data(self.game)["points"].items() if view_of(self.game, k) == self.view]
        out = []
        for key, (x, y) in points:
            if not frlg_map.shown(self, key):   # (Cerulean Cave: only once you've been in, as FireRed's map)
                continue
            sx = self.map_rect.x + (x - self.origin[0]) * self.scale
            sy = self.map_rect.y + (y - self.origin[1]) * self.scale
            out.append((key, (int(sx), int(sy))))
        return out

    def _hit(self, pos):
        if frlg_map.entry(self):   # (the game's own squares)
            key = frlg_map.key_at(self, pos)
            return key if key and (key in self.visited or not self.fly) else None
        best, dist = None, 26 ** 2
        for key, (x, y) in self.towns():
            d = (x - pos[0]) ** 2 + (y - pos[1]) ** 2
            if d < dist and (key in self.visited or not self.fly):
                best, dist = key, d
        return best

    # ---------------------------------------------------------------- actions
    def turn(self, step):
        if self.view == hisui_map.VIEW and not self.fly:   # (all of Hisui, then each land that's open; past the last, the next
            #  region. Fly, Jordan 12-17: "don't show those sub-maps in the normal rotation" - a land opens by a tap only)
            stops = [None] + [i for i in range(len(hisui_map.lands(self.game))) if hisui_map.is_open(self.game, i)]
            j = stops.index(self.land) + step if self.land in stops else 0
            if 0 <= j < len(stops) or len(self.views) == 1:
                self.open_land(stops[j % len(stops)])
                return
        self.land = None   # (a land opened by a tap in Fly closes as you turn the page)
        self.view_idx = (self.view_idx + step) % len(self.views)
        self.selected = self.hover = self.hover_land = None
        self.btn_fly.set_visibility(False)
        self._layout()

    def open_land(self, land=None):
        """Hisui: one land's own map, or (None) all of Hisui."""
        self.land, self.selected, self.hover, self.hover_land = land, None, None, None
        self._layout()

    def _land_under(self, pos):
        if self.view != hisui_map.VIEW or self.land is not None or not self.map_rect.collidepoint(pos):
            return None
        return hisui_map.land_at(self.game, (pos[0] - self.map_rect.x) / self.scale, (pos[1] - self.map_rect.y) / self.scale)

    def go_back(self):
        from src.states.overworld import PlayState
        if isinstance(self.previous_state, PlayState):
            self.previous_state.is_resuming = True
        self.game.change_state(self.previous_state)

    def open_list(self):
        from src.states.systems import FlyState
        self.game.change_state(FlyState(self.game, self.previous_state))

    def fly_now(self):
        if not self.selected:
            return
        if self.selected == self.game.story_manager.current_area_key:
            self.go_back()
            return
        from src.coop import travel
        key = self.selected

        def go():
            from src.states.systems.fly_map import fly_land
            fly_land(self.game, key)

        def fly():
            from src.states.systems.fly_map import flight   # (into / out of Hisui: the rift - 12-17)
            self.game.change_state(flight(self.game, go, key))
        if travel.held(self.game, travel.area_name(self.game, key), fly):
            return
        fly()

    def start(self):
        for btn in (self.btn_back, self.btn_fly, self.btn_list, self.btn_prev, self.btn_next, self.btn_whole):
            self.game.ui_manager.add_element(btn)

    def handle_events(self, events):
        for event in events:
            if event.type == pygame.MOUSEMOTION:
                self.hover = self._hit(event.pos)
                self.hover_pos = event.pos
                self.hover_land = self._land_under(event.pos)
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                land = self._land_under(event.pos)
                if land is not None:
                    self.hover_land = land
                    if hisui_map.is_open(self.game, land):
                        self.open_land(land)
                    return
                key = self._hit(event.pos)
                if key is None:
                    continue
                if self.fly and key == self.selected:
                    self.fly_now()  # a second tap on the same town flies there
                    return
                self.selected = key
                self.btn_fly.set_visibility(self.fly and key in self.visited)
            elif event.type == pygame.KEYDOWN and event.key in (pygame.K_LEFT, pygame.K_RIGHT) and self.btn_next.visible:
                self.turn(-1 if event.key == pygame.K_LEFT else 1)

    def update(self):
        self.frame += 1

    # ---------------------------------------------------------------- drawing
    def _label(self, screen, text, pos, color=WHITE):
        """A town's name in a small white card above it (its frame in the given colour)."""
        from src.ui import theme
        font = self.game.assets.fonts["label"]
        w, h = font.size(text)
        rect = pygame.Rect(0, 0, w + 28, h + 14)
        rect.midbottom = (pos[0], pos[1] - 18)
        rect.clamp_ip(self.map_rect)
        theme.card(screen, rect, selected=color != WHITE, accent=color, radius=10)
        theme.shadow_text(screen, text, font, rect.centerx, rect.centery, align="center")

    def _draw_roamers(self, screen):
        """Where the roaming legends are now (HGSS's Pokegear map: Raikou, Entei; src/world/roamers.py)."""
        if not self.view or not self._region_map():
            return
        from src.world import roamers
        size = max(56, int(self.scale * 30))
        for pid, (x, y) in roamers.markers(self.game.story_manager, self.view):
            key = f"_roam_{pid}_{size}"
            if key not in _IMAGES:
                try:
                    img = pygame.image.load(os.path.join(self.game.assets.assets_dir, "graphics", "sprites", "icons", f"{pid}.png")).convert_alpha()
                    if img.get_width() >= 2 * img.get_height():   # (a two-frame icon sheet: the first frame)
                        img = img.subsurface((0, 0, img.get_width() // 2, img.get_height())).copy()
                    _IMAGES[key] = pygame.transform.scale(img, (size, size * img.get_height() // max(1, img.get_width())))
                except (pygame.error, FileNotFoundError):
                    _IMAGES[key] = None
            sx = self.map_rect.x + (x - self.origin[0]) * self.scale
            sy = self.map_rect.y + (y - self.origin[1]) * self.scale
            pygame.draw.circle(screen, GOLD, (int(sx), int(sy)), size // 4 + 2, 3)
            if _IMAGES[key] is not None:
                screen.blit(_IMAGES[key], _IMAGES[key].get_rect(center=(int(sx), int(sy))))
            else:
                pygame.draw.circle(screen, GOLD, (int(sx), int(sy)), size // 3)

    def draw(self):
        screen = self.game.screen
        fonts = self.game.assets.fonts
        from src.ui import theme
        title = "FLY" if self.fly else "TOWN MAP"
        if self.view:
            title += f"  -  {self.view.upper()}"
            if self.view == hisui_map.VIEW and self.land is not None:
                title = hisui_map.lands(self.game)[self.land]["name"].upper()
        theme.menu_background(screen, theme.ACCENT["map"], title, fonts["button"], title_x=176)
        theme.draw_textbox(screen, self.bar_rect)
        if not self.map_img:
            theme.shadow_text(screen, "No map for this place yet.", fonts["s_med"], self.game.width // 2,
                              self.game.height // 2, color=WHITE, shadow=theme.MENU_BG, align="center")
            self.game.ui_manager.draw(screen)
            return
        theme.draw_panel(screen, self.map_rect.inflate(16, 16), radius=10)
        screen.blit(self.map_img, self.map_rect)
        entry = (map_data(self.game).get("region_maps") or {}).get(self.view) or {}
        if entry.get("labels"):
            map_names.draw(self.game, screen, entry, self.map_rect, self.scale)

        if self.view == hisui_map.VIEW:
            hisui_map.draw(self, screen)
            f = fonts["s_med"]
            theme.shadow_text(screen, hisui_map.hint(self), f, self.bar_rect.x + 32, self.bar_rect.centery - f.get_height() // 2 - 2)
            self.game.ui_manager.draw(screen)
            return

        if frlg_map.entry(self):
            frlg_map.draw(self, screen)
            f = fonts["s_med"]
            theme.shadow_text(screen, self._hint(), f, self.bar_rect.x + 32, self.bar_rect.centery - f.get_height() // 2 - 2)
            self.game.ui_manager.draw(screen)
            return
        here = self.game.story_manager.current_area_key
        size = max(14, int(self.scale * 5))
        for key, (x, y) in self.towns():
            rect = pygame.Rect(0, 0, size, size)
            rect.center = (x, y)
            if key == self.goal:  # the active mission's town
                pygame.draw.rect(screen, GOLD, rect.inflate(10, 10), 4, border_radius=4)
            if key in self.visited:
                pygame.draw.rect(screen, WHITE, rect, 3, border_radius=3)
            if key == self.selected:
                pygame.draw.rect(screen, GREEN, rect.inflate(16, 16), 4, border_radius=6)
        self._draw_roamers(screen)
        for key, (x, y) in self.towns():  # you are here (blinks)
            if key == here and (self.frame // 15) % 2 == 0:
                pygame.draw.circle(screen, RED, (x, y), size // 2 + 4)
                pygame.draw.circle(screen, WHITE, (x, y), size // 2 + 4, 3)
        shown = self.selected or self.hover
        if shown:
            pos = dict(self.towns()).get(shown)
            if pos:
                name = self.names.get(shown, shown).upper()
                if self.fly and shown not in self.visited:
                    name += " (not visited)"
                self._label(screen, name, pos, GREEN if shown == self.selected else WHITE)
        if self.goal and view_of(self.game, self.goal) == self.view and not shown:
            pos = dict(self.towns()).get(self.goal)
            if pos:
                self._label(screen, "GOAL: " + self.names.get(self.goal, self.goal).upper(), pos, GOLD)
        f = fonts["s_med"]
        theme.shadow_text(screen, self._hint(), f, self.bar_rect.x + 32, self.bar_rect.centery - f.get_height() // 2 - 2)
        self.game.ui_manager.draw(screen)

    def _hint(self):
        """The words under the map."""
        own = frlg_map.entry(self)
        if self.selected:
            return (frlg_map.name_of(self, self.selected) if own else self.names.get(self.selected, self.selected)) + (
                "  -  tap FLY" if self.fly and self.selected in self.visited else
                ("  -  not visited yet" if self.fly else ""))
        if own:
            return "Tap a town with a wing, then FLY." if self.fly else "Point at the map to see each place's name."
        return "Tap a town you've visited, then FLY." if self.fly else "Tap a town to see its name."
