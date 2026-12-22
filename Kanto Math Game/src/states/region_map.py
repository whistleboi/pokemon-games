# [REF-0080: Region map and Fly]
"""The Town Map and Fly on the region's map (Jordan): each region's own town map from Pokemon
Journeys (assets/graphics/region_maps/, dev/builders/build_region_maps.py), with its towns on their squares;
a region without one (Paldea) is its part of the world map (assets/graphics/region_maps/world_map.png), towns where
assets/data/map_points.json puts them (dev/builders/build_map_points.py).

- TOWN MAP: where you are (a blinking marker), the towns you've visited, and the town your
  active Journal mission points to (a gold marker, see src/world/guide.py).
- WORLD (12-21): the last page, every region painted together (src/states/world_map.py); a tap opens a region you've been to.
- HISUI (12-15): Legends: Arceus's own maps, the whole region and each land's (src/states/hisui_map.py).
- KANTO, JOHTO (12-17): each region's own shape painted in Hisui's style (dev/builders/painted_map.py, "look": "painted"; every region to follow).
- FLY (Jordan 12-21: "the town map and fly map should be the same thing"): one map. Every place is on it; the towns you can
  fly to have their own blue box; tap one, then FLY (or tap it again). LIST opens the town list (FlyState). No name pop-ups:
  the box you point at lights up and the panel says its name.
The arrows turn between the regions you've been to. The look (UI polish 10, 12-20): the Royal RPG one, the map in its
gilded frame and a panel beside it with the place you point at up close, where you are, your goal and FLY."""
import json
import os

import pygame

from src.states import frlg_map, hisui_map, map_names, world_map
from src.states.base import GameState
from src.config import WHITE, GOLD, GREEN

FLY_BLUE = (74, 150, 214)   # (a town you can fly to: its box on every map, 12-21)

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


def era_of(game):
    """The time you're in ("past": Unova two years ago, the Memory Link), or ""."""
    prog = game.loader.area_data.get("STORY_PROGRESSION", {})
    return (prog.get(game.story_manager.current_area_key) or {}).get("era") or ""


def points_of(entry, era=""):
    """A region map's places: {area: [x, y]}, those of the time you're in."""
    return (entry.get("eras") or {}).get(era) or entry.get("points") or {}


def all_points(entry):
    """Every area's spot on a region's map, each time's and each cave floor's too."""
    out = dict(entry.get("points") or {})
    for then in (entry.get("eras") or {}).values():
        out.update(then)
    out.update({k: out[home] for k, home in (entry.get("same") or {}).items() if home in out})
    return out


def place_of(game, key):
    """The place on the map an area belongs to: itself, or the cave or tower it's a floor of."""
    for entry in (map_data(game).get("region_maps") or {}).values():
        if key in (entry.get("same") or {}):
            return entry["same"][key]
    return key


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
    TOP = 88        # under the ribbon and the buttons
    PAD = 20
    BAR_H = 44      # the line of words along the bottom
    SIDE_W = 300    # the panel beside the map

    def __init__(self, game, previous_state, fly=False):
        super().__init__(game)
        self.previous_state = previous_state
        self.fly = fly
        story = game.story_manager
        data = map_data(game)
        prog = game.loader.area_data.get("STORY_PROGRESSION", {})
        self.names = {k: (a.get("fly_point") or {}).get("name") or a.get("route_name") or k.replace("_", " ").title()
                      for k, a in prog.items()}   # (a route's own town by its name: Desert Town on Route 64)
        _own = {k for e in (data.get("region_maps") or {}).values() for k in all_points(e)}   # (a region's own town map's points too: Orange's)
        self.visited = {k for k in set(data["points"]) | _own if story.story_flags.get(f"visited_{k}")}
        from src.states.systems.fly_map import fly_ok
        self.flyable = {k for k in self.visited if fly_ok(game, k)} if fly else set()   # (Orange, Jordan 11-17: only islands with
        #  a Pokemon Center; Hisui: none till its title and a second one, then its camps - 12-17)
        here_view = view_of(game, story.current_area_key)
        views = {view_of(game, k) for k in self.visited} | ({here_view} if here_view else set())
        self.land = hisui_map.land_of(game, story.current_area_key)   # (Hisui: the land whose own map is up - yours to begin with;
        #  None: all of it. Jordan 12-17: other lands open by a tap only, not the arrows)
        self.hover_land = None
        order = list(data.get("views", {}))
        self.views = sorted((v for v in views if v), key=lambda v: (v != here_view, order.index(v)))
        if world_map.ready(game) and len(self.views) > 1:   # (the whole world, after every region's own page, once there are two)
            self.views.append(world_map.VIEW)
        self.hover_region = None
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
        self.goal_at = place_of(game, self.goal)   # (a cave's floor: the cave's own spot - Unova 12-21)
        self.here_at = place_of(game, story.current_area_key)
        self.era = era_of(game)

        from src.ui import rpg, theme
        fonts = game.assets.fonts
        W, H = game.width, game.height
        self.bar_rect = pygame.Rect(16, H - 14 - self.BAR_H, W - 32, self.BAR_H)
        self.side_rect = pygame.Rect(W - 16 - self.SIDE_W, self.TOP, self.SIDE_W, self.bar_rect.y - 12 - self.TOP)
        self.btn_back = rpg.RpgButton((16, 14, 140, 52), "BACK", fonts["label"], self.go_back)
        self.btn_fly = rpg.RpgButton((self.side_rect.x + 20, self.side_rect.bottom - 78, self.SIDE_W - 40, 58),
                                     "FLY", fonts["button"], self.fly_now, accent=theme.POKEMON, visible=False)
        self.btn_list = rpg.RpgButton((W - 16 - 130, 14, 130, 52), "LIST", fonts["label"], self.open_list, visible=fly)
        right = W - 16 - (146 if fly else 0)
        self.btn_next = rpg.RpgButton((right - 64, 14, 64, 52), ">", fonts["button"], lambda: self.turn(1),
                                      gem=False, visible=len(self.views) > 1)
        self.btn_prev = rpg.RpgButton((right - 64 - 10 - 64, 14, 64, 52), "<", fonts["button"], lambda: self.turn(-1),
                                      gem=False, visible=len(self.views) > 1)
        self.btn_whole = rpg.RpgButton((right - 64 - 10 - 64 - 10 - 170, 14, 170, 52), "ALL HISUI",
                                       fonts["label"], self.open_land, visible=False)
        self._layout()

    # ---------------------------------------------------------------- layout
    @property
    def view(self):
        return self.views[self.view_idx] if self.views else None

    def _region_map(self):
        """This region's own town map: (image, {area: [x, y]}), or None (it uses the world map)."""
        entry = map_data(self.game).get("region_maps", {}).get(self.view) if self.view else None
        if self.view == world_map.VIEW:
            entry = world_map.entry(self.game)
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
        return (img, {} if self.view == world_map.VIEW else points_of(entry, self.era)) if img else None

    def _layout(self):
        """Scale this region's map (its own, or its part of the world map) to fit under the title bar."""
        self.map_img, self.map_rect, self.scale = None, pygame.Rect(0, 0, 0, 0), 1.0
        area_w = self.game.width - self.SIDE_W - 64   # (the panel stands beside it)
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
        painted = self.view in (hisui_map.VIEW, world_map.VIEW) or (map_data(self.game).get("region_maps", {}).get(self.view) or {}).get("look") == "painted"
        grow = pygame.transform.smoothscale if painted else pygame.transform.scale
        self.map_img = grow(crop, (w, h))  # crisp pixel art, like the games (Hisui's and Johto's are paintings - 12-17)
        self.map_rect = self.map_img.get_rect(center=((self.side_rect.x - 8) // 2 + 4, self.TOP + 8 + area_h // 2))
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
            return frlg_map.key_at(self, pos)
        best, dist = None, 26 ** 2
        for key, (x, y) in self.towns():
            d = (x - pos[0]) ** 2 + (y - pos[1]) ** 2
            if d < dist:
                best, dist = key, d
        return best

    # ---------------------------------------------------------------- actions
    def turn(self, step):
        if self.view == hisui_map.VIEW and len(self.views) == 1:   # (Hisui alone: step through its lands that are open.
            #  Otherwise, Jordan 12-17: "don't show those sub-maps in the normal rotation" - a land opens by a tap only)
            stops = [None] + [i for i in range(len(hisui_map.lands(self.game))) if hisui_map.is_open(self.game, i)]
            j = stops.index(self.land) + step if self.land in stops else 0
            self.open_land(stops[j % len(stops)])
            return
        self.land = None   # (a land opened by a tap in Fly closes as you turn the page)
        self.view_idx = (self.view_idx + step) % len(self.views)
        self.selected = self.hover = self.hover_land = self.hover_region = None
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
        if not self.selected or self.selected not in self.flyable:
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
                self.hover_region = world_map.under(self, event.pos) if self.view == world_map.VIEW else None
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if self.view == world_map.VIEW:
                    self.hover_region = world_map.under(self, event.pos)
                    if world_map.tap(self, event.pos):
                        return
                    continue
                land = self._land_under(event.pos)
                if land is not None:
                    self.hover_land = land
                    if hisui_map.is_open(self.game, land):
                        self.open_land(land)
                    return
                key = self._hit(event.pos)
                if key is None:
                    continue
                if key == self.selected and key in self.flyable:
                    self.fly_now()  # a second tap on the same town flies there
                    return
                self.selected = key
                self.btn_fly.set_visibility(key in self.flyable)
            elif event.type == pygame.KEYDOWN and event.key in (pygame.K_LEFT, pygame.K_RIGHT) and self.btn_next.visible:
                self.turn(-1 if event.key == pygame.K_LEFT else 1)

    def update(self):
        self.frame += 1

    # ---------------------------------------------------------------- drawing
    def _label(self, screen, text, pos, color=WHITE):
        """A town's name on a little leather plate above it (its line in the given colour)."""
        from src.ui import rpg
        font = self.game.assets.fonts["label"]
        w, h = font.size(text)
        rect = pygame.Rect(0, 0, w + 30, h + 12)
        rect.midbottom = (pos[0], pos[1] - 18)
        rect.clamp_ip(self.map_rect.inflate(-8, -8))
        rpg.small_box(screen, rect, line=rpg.GOLD if color == WHITE else color)
        rpg.ink_text(screen, text, font, rect.centerx, rect.centery, align="center")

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

    # ---------------------------------------------------------------- the panel beside the map
    def color(self):
        from src.ui import rpg
        return rpg.region_color(self.view.title() if self.view else None)

    def _you(self, size):
        """Your own face in a gold ring: where you are."""
        from src.coop import world
        from src.ui import rpg
        key = f"_you_{getattr(self.game, 'player_character', '')}_{size}"
        if key not in _IMAGES:
            s = pygame.Surface((size, size), pygame.SRCALPHA)
            pygame.draw.circle(s, self.color(), (size // 2, size // 2), size // 2 - 1)
            img = world.person_img(self.game, getattr(self.game, "player_character", "") or "red", (0, 1))
            if img:
                img = img.subsurface(img.get_bounding_rect())
                head = img.subsurface((0, 0, img.get_width(), max(1, int(img.get_height() * 0.72))))
                k = (size - 8) / max(head.get_size())
                head = pygame.transform.scale(head, (max(1, round(head.get_width() * k)), max(1, round(head.get_height() * k))))
                s.blit(head, head.get_rect(center=(size // 2, size // 2)))
            pygame.draw.circle(s, rpg.LEATHER_DARK, (size // 2, size // 2), size // 2, 1)
            pygame.draw.circle(s, rpg.GOLD, (size // 2, size // 2), size // 2 - 1, 3)
            _IMAGES[key] = s
        return _IMAGES[key]

    def _picked(self):
        """(name, (x, y) on the screen, area key) of the place the panel shows: picked, pointed at, else where you are."""
        here = self.game.story_manager.current_area_key
        if self.view == world_map.VIEW:
            return world_map.picked(self)
        if self.view == hisui_map.VIEW:
            if self.land is None:
                i = self.hover_land if self.hover_land is not None else hisui_map.land_of(self.game, here)
                if i is None or not hisui_map.is_open(self.game, i):
                    return None
                land = hisui_map.lands(self.game)[i]
                return land["name"], (self.map_rect.x + land["mid"][0] * self.scale, self.map_rect.y + land["mid"][1] * self.scale), None
        at = dict(self.towns())
        key = next((k for k in (self.selected, self.hover, self.here_at, self.goal_at) if k and k in at), None)
        if key is None:
            return None
        if self.view == hisui_map.VIEW:
            name = hisui_map.name_of(self.game, key)
        else:
            name = frlg_map.name_of(self, key) if frlg_map.entry(self) else self.names.get(key, key)
        return name, at[key], key

    def _facts(self, key):
        """What's at a place, in a word or two each."""
        from src.states.systems.fly_map import has_center
        a = self.game.loader.area_data.get("STORY_PROGRESSION", {}).get(key) or {}
        out = []
        if has_center(self.game, key):
            out.append("Pokémon Center")
        leader = ((a.get("gym") or {}).get("leader") or {}).get("name") if a.get("area_type") == "town" else None
        if leader:
            out.append(f"Gym: {str(leader).title() if str(leader).isupper() else leader}")
        return out

    def _close_up(self, screen, rect, at):
        """The map around a place, twice as near."""
        k = 2.2
        w, h = int(rect.w / k), int(rect.h / k)
        box = pygame.Rect(0, 0, min(w, self.map_rect.w), min(h, self.map_rect.h))
        box.center = (int(at[0] - self.map_rect.x), int(at[1] - self.map_rect.y))
        box.clamp_ip(self.map_img.get_rect())
        key = (id(self.map_img), tuple(box), rect.size)
        if getattr(self, "_near", (None,))[0] != key:
            self._near = (key, pygame.transform.smoothscale(self.map_img.subsurface(box), rect.size))
        screen.blit(self._near[1], rect)
        x = rect.x + (at[0] - self.map_rect.x - box.x) * rect.w / box.w
        y = rect.y + (at[1] - self.map_rect.y - box.y) * rect.h / box.h
        return int(x), int(y)

    def draw_side(self, screen, rows):
        """The panel: the place you point at up close, then rows of (icon or None: the goal's ring, word, text)."""
        from src.ui import rpg
        from src.ui.dialogue import wrap_text
        fonts, s = self.game.assets.fonts, self.side_rect
        rpg.gilded_frame(screen, s, self.color())
        pic = pygame.Rect(s.x + 20, s.y + 20, s.w - 40, 132)
        y, got = pic.bottom + 24, self._picked()
        if got:
            name, at, key = got
            x0, y0 = self._close_up(screen, pic, at)
            if key:
                pygame.draw.circle(screen, rpg.LEATHER_DARK, (x0, y0), 21, 5)
                pygame.draw.circle(screen, rpg.GOLD_LIGHT, (x0, y0), 20, 3)
            pygame.draw.rect(screen, rpg.GOLD_DARK, pic.inflate(6, 6), 3, border_radius=4)
            pygame.draw.rect(screen, rpg.GOLD, pic.inflate(2, 2), 1)
            f = fonts["s_med"]
            for line in wrap_text(name, f, s.w - 40)[:2]:
                rpg.gold_text(screen, line, f, s.centerx, y, align="center", color=rpg.GOLD_LIGHT)
                y += f.get_height()
            facts = self._facts(key) if key and self.view != hisui_map.VIEW else []
            if key and key not in self.visited:
                facts = ["Not visited yet"]
            elif key in self.flyable:
                facts = facts + ["You can fly here"]
            for line in facts:
                rpg.ink_text(screen, line, fonts["caption"], s.centerx, y, align="center", color=rpg.INK_DIM)
                y += fonts["caption"].get_height() + 2
        else:
            rpg.stage(screen, pic, self.color())
        y += 6
        rpg.divider(screen, s.x + 24, y, s.w - 48, gem=self.color())
        y += 14
        end = self.btn_fly.rect.y - 8 if self.btn_fly.visible else s.bottom - 14
        f, lh = fonts["caption"], fonts["caption"].get_height()
        for img, word, text in rows:
            lines = wrap_text(text, f, s.w - 100)[:3]
            h = max(48, lh * (1 + len(lines)) + 8)
            if y + h > end:
                break
            c = (s.x + 42, y + h // 2)
            if img:
                screen.blit(img, img.get_rect(center=c))
            else:
                pygame.draw.circle(screen, GOLD, c, 13, 4)
            top = y + (h - lh * (1 + len(lines))) // 2 + lh // 2
            rpg.gold_text(screen, word, f, s.x + 76, top)
            for n, line in enumerate(lines):
                rpg.ink_text(screen, line, f, s.x + 76, top + lh * (n + 1))
            y += h + 6

    def _rows(self):
        """The panel's rows for a region's own town map: you, your goal, the legends on the move, the towns to fly to."""
        story, rows = self.game.story_manager, []
        here = story.current_area_key
        if view_of(self.game, here) == self.view:
            rows.append((self._you(38), "YOU", self.names.get(here, here)))
        if self.goal and view_of(self.game, self.goal) == self.view:
            rows.append((None, "GOAL", self.names.get(self.goal, self.goal)))
        if self.fly:
            n = sum(k in self.flyable for k, _p in self.towns())
            rows.append((self._fly_box(30), "FLY", f"{n} town{'s' if n != 1 else ''} to fly to"))
        if self._region_map():
            from src.world import roamers
            for pid, _at in roamers.markers(story, self.view):
                rows.append((hisui_map.mon_icon(self.game, pid, 40), "ROAMING", self.game.assets.pokemon_names.get(str(pid), "").title()))
        return rows

    # ---------------------------------------------------------------- the page
    def draw(self):
        screen = self.game.screen
        fonts = self.game.assets.fonts
        from src.ui import rpg
        accent = self.color()
        title = self.view.upper() if self.view else "TOWN MAP"
        if self.view == hisui_map.VIEW and self.land is not None:
            title = hisui_map.lands(self.game)[self.land]["name"].upper()
        rpg.leather_background(screen, accent)
        right = min(b.rect.x for b in (self.btn_list, self.btn_prev, self.btn_whole) if b.visible) if any(
            b.visible for b in (self.btn_list, self.btn_prev, self.btn_whole)) else self.game.width
        cx = max(156 + 40 + 190, min(self.game.width // 2, (196 + right - 40) // 2)) if right < self.game.width // 2 + 230 else self.game.width // 2
        rpg.ribbon(screen, cx, 12, title, fonts["button"], accent, min_w=300, h=50)
        if not self.map_img:
            rpg.gilded_frame(screen, (self.game.width // 2 - 260, self.game.height // 2 - 60, 520, 120), accent)
            rpg.ink_text(screen, "Nowhere to fly to yet." if self.fly else "No map for this place yet.", fonts["s_med"], self.game.width // 2,
                         self.game.height // 2, align="center")
            self.game.ui_manager.draw(screen)
            return
        rpg.gilded_frame(screen, self.map_rect.inflate(18, 18), accent)
        screen.blit(self.map_img, self.map_rect)
        entry = (map_data(self.game).get("region_maps") or {}).get(self.view) or {}
        if entry.get("labels"):
            map_names.draw(self.game, screen, entry, self.map_rect, self.scale)

        if self.view == world_map.VIEW:
            words = world_map.hint(self)
            world_map.draw(self, screen)
            self.draw_side(screen, world_map.rows(self))
        elif self.view == hisui_map.VIEW:
            words = hisui_map.hint(self)
            hisui_map.draw(self, screen)
        elif frlg_map.entry(self):
            words = self._hint()
            frlg_map.draw(self, screen)
        else:
            words = self._hint()
            self._draw_marks(screen)
            self.draw_side(screen, self._rows())
        rpg.message_bar(screen, self.bar_rect, words, fonts["label"], accent)
        self.game.ui_manager.draw(screen)

    def _draw_marks(self, screen):
        """A region's own town map: the towns you've been to, your goal, the legends on the move and you."""
        from src.ui import rpg
        here = self.here_at
        size = max(14, int(self.scale * 5))
        beat = (self.frame // 15) % 2 == 0
        towns = self.towns()
        for key, (x, y) in towns:
            rect = pygame.Rect(0, 0, size, size)
            rect.center = (x, y)
            if key == self.goal_at:  # the active mission's town
                pygame.draw.circle(screen, rpg.LEATHER_DARK, (x, y), size // 2 + 11 + 2 * beat, 6)
                pygame.draw.circle(screen, GOLD, (x, y), size // 2 + 10 + 2 * beat, 4)
            lit = key in (self.selected, self.hover)
            if lit:   # (the box you point at lights up: no name pop-up over the map - Jordan 12-21)
                glow = pygame.Surface((size + 28, size + 28), pygame.SRCALPHA)
                pygame.draw.rect(glow, (*(GREEN if key == self.selected else rpg.GOLD_LIGHT), 110), glow.get_rect(), border_radius=9)
                screen.blit(glow, glow.get_rect(center=(x, y)))
            if key in self.flyable:   # (a town you can fly to: its own blue box - no wings)
                pygame.draw.rect(screen, rpg.LEATHER_DARK, rect.inflate(6, 6), border_radius=5)
                pygame.draw.rect(screen, FLY_BLUE, rect.inflate(2, 2), border_radius=4)
                pygame.draw.rect(screen, WHITE, rect.inflate(2, 2), 2, border_radius=4)
            elif key in self.visited:
                pygame.draw.rect(screen, rpg.LEATHER_DARK, rect.inflate(4, 4), 5, border_radius=4)
                pygame.draw.rect(screen, rpg.GOLD_LIGHT, rect, 3, border_radius=3)
            if lit:
                c = GREEN if key == self.selected else WHITE
                pygame.draw.rect(screen, rpg.LEATHER_DARK, rect.inflate(16, 16), 6, border_radius=7)
                pygame.draw.rect(screen, c, rect.inflate(14, 14), 4, border_radius=7)
        self._draw_roamers(screen)
        at = dict(towns)
        if here in at:   # you are here: your face, over your spot
            x, y = at[here]
            face = self._you(44)
            pygame.draw.polygon(screen, rpg.GOLD, [(x - 8, y - 14), (x + 8, y - 14), (x, y - 2)])
            screen.blit(face, face.get_rect(midbottom=(x, y - 9 - (3 if beat else 0))))

    def _fly_box(self, size):
        """The blue box of a town you can fly to, for the panel."""
        from src.ui import rpg
        s = pygame.Surface((size, size), pygame.SRCALPHA)
        r = pygame.Rect(0, 0, size * 2 // 3, size * 2 // 3)
        r.center = (size // 2, size // 2)
        pygame.draw.rect(s, rpg.LEATHER_DARK, r.inflate(6, 6), border_radius=5)
        pygame.draw.rect(s, FLY_BLUE, r.inflate(2, 2), border_radius=4)
        pygame.draw.rect(s, WHITE, r.inflate(2, 2), 2, border_radius=4)
        return s

    def _hint(self):
        """The words under the map."""
        own = frlg_map.entry(self)
        if self.selected:
            return (frlg_map.name_of(self, self.selected) if own else self.names.get(self.selected, self.selected)) + (
                "  -  tap FLY" if self.selected in self.flyable else "  -  not visited yet" if self.selected not in self.visited else "")
        if self.fly:
            return "Tap a blue town, then FLY. Tap any place to see it up close."
        return "Point at the map to see each place's name." if own else "Tap a place to see it up close."
