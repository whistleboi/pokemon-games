"""The Pokedex: regional dexes, the National Dex, and its pages in the Royal RPG look (UI polish batch 6, 12-20): each
dex in its region's colour, the Pokemon on a lit stage, its entry in gilded panels. (Journeys' type labels, shapes.)"""

import io
import json
import math
import os

import pygame
from src.states.base import GameState
from src.ui import rpg, theme
from src.ui.rpg import RpgButton
from src.utils import Utils
from src.config import GOLD, sfx_volume
from src.pokemon.data import Pokemon
from src.pokemon import forms


# A region's other Pokedexes, each its own tab after the region's (12-14, Paldea gap G2): view -> (region, its
# REGION_START list, the flag that opens it). Scarlet's Kitakami and Blueberry Pokedexes (dev/builders/paldea_dex.py).
SUB_DEXES = {"KITAKAMI": ("PALDEA", "kitakami_dex", "pd_kt_arrived"), "BLUEBERRY": ("PALDEA", "blueberry_dex", "pd_bb_flown")}


def dex_regions(story):
    """Regional Pokedexes the player has: the starting region's, and each region whose starter
    they've received (a new region's dex arrives with its starter, as in the games)."""
    national_dex = story.story_flags.get("unlocked_national_dex", False)
    out = []
    for r, cfg in story.get_region_starts():
        lo, hi = cfg.get("dex_range", [0, -1])
        if hi < lo and not cfg.get("dex_list"):
            continue  # a place with neither a dex list nor a generation range has no Pokedex of their own
        #  (11-23, main step M4: the Orange Islands and Orre are full regions: their dex_list is their Pokedex)
        if (r == story.starting_region or story.story_flags.get(f"received_starter_{r.lower()}")
                or (national_dex and r in ("KANTO", "JOHTO"))):
            out.append(r)
    return out or [story.starting_region]


def has_national_dex(story):
    """The National Dex: Oak's / Elm's gift, or two regional Pokedexes (the Pokedex shows its NATIONAL
    view then too). Sets the flag so story checks agree with the Pokedex (Celio: Jordan, 11-04)."""
    if not story.story_flags.get("unlocked_national_dex") and len(dex_regions(story)) > 1:
        story.story_flags["unlocked_national_dex"] = True
    return bool(story.story_flags.get("unlocked_national_dex"))


def region_dex(cfg):
    """A region's Pokedex in its own order: an explicit dex_list (Kalos uses the X/Y Kalos dex), else
    its generation's range plus dex_extra."""
    if cfg.get("dex_list"):
        return list(cfg["dex_list"])
    lo, hi = cfg.get("dex_range", [1, 151])
    return list(dict.fromkeys(list(range(lo, hi + 1)) + cfg.get("dex_extra", [])))


def _dex_ids(story, caught_data, seen_ids, view=None):
    """Pokedex 'normal' tab ids. view = a region: that region's own dex (its generation's range plus
    the later-gen evolutions obtainable there, dex_extra). view = None/"NATIONAL": every regional
    dex in a row; species caught outside them are appended, and merely-seen ones (a trainer's
    Crobat) too once the National Dex is unlocked."""
    national_dex = story.story_flags.get("unlocked_national_dex", False)
    regions = dex_regions(story)
    if view and view != "NATIONAL":
        return region_dex(story.get_region_start(view))
    id_list = []
    for r in regions:
        id_list += region_dex(story.get_region_start(r))
    listed = set(id_list)
    extra = {v['id'] for v in caught_data.values()} | (set(seen_ids) if national_dex else set())
    id_list += sorted(i for i in extra if isinstance(i, int) and i <= 1025 and i not in listed)
    return list(dict.fromkeys(id_list))


# [REF-0038: Pokedex UI]
# Jordan (11-05): the Pokedex in Pokemon Journeys' look (its Pokemon Essentials Pokedex, assets/graphics/pokedex,
# dev/builders/import_pokedex.py), laid out as it lays its 512 x 384 screens out, scaled to ours:
# - the LIST: the Pokemon you're on at the left (its name, its picture, Seen / Owned), the dex down the
#   right (owned / seen marks, number, name), a scroll bar. Tap the dex's name to switch dexes, a row to
#   pick it, again (or its picture) for its entry. A small star (bottom left) shows only your shinies.
# - an ENTRY, three pages (INFO, AREA, FORMS) like Journeys': INFO its kind, types, height, weight,
#   footprint and where it lives (in our words); AREA its region's map, a dot where it lives; FORMS its
#   forms you've found (Megas, Gigantamax, regional forms, Unown's letters, its shiny look).
# - SEARCH (Journeys' search screen): order, name, type, height, weight, colour, shape.
# Regional forms go by their species in the Pokedex (number and name).
REGION_FORM_NAMES = ("alolan", "galarian", "hisuian", "paldean", "pinkan", "valencia")
# Journeys' type labels (icon_types.png), a row each, in Essentials' order
TYPE_ROWS = ("NORMAL", "FIGHTING", "FLYING", "POISON", "GROUND", "ROCK", "BUG", "GHOST", "STEEL", "???", "FIRE",
             "WATER", "GRASS", "ELECTRIC", "PSYCHIC", "ICE", "DRAGON", "DARK", "FAIRY")
SEARCH_TYPES = tuple(t for t in TYPE_ROWS if t != "???")
COLORS = ("Red", "Blue", "Yellow", "Green", "Black", "Brown", "Purple", "Gray", "White", "Pink")
SHAPES = 14
ORDERS = ("Numerical", "A to Z", "Heaviest", "Lightest", "Tallest", "Smallest")
NAME_GROUPS = ("ABC", "DEF", "GHI", "JKL", "MNO", "PQR", "STU", "VWX", "YZ")
HEIGHTS = (0, 0.5, 1, 1.5, 2, 3, 5, 10, 20, 100)
WEIGHTS = (0, 5, 10, 25, 50, 100, 200, 500, 1000, 10000)
UNOWN_FORMS = ["normal"] + list("bcdefghijklmnopqrstuvwxyz") + ["exclamation", "question"]
ROW_H, ROWS_SHOWN = 53, 10   # the list's rows
LEFT, RIGHT = pygame.Rect(24, 124, 452, 576), pygame.Rect(490, 124, 766, 576)   # (the list page's two panels)
STAGE = pygame.Rect(48, 186, 404, 318)   # (the Pokemon's stage)

_INFO = {}
# The dexes in generation order (Jordan, 11-05): the Orange Islands after Johto, Orre after Hoenn.
GEN_ORDER = ("KANTO", "JOHTO", "ORANGE", "HOENN", "ORRE", "SINNOH", "HISUI", "UNOVA", "KALOS", "ALOLA", "GALAR", "PALDEA")
TRAVEL_DEXES = ("ORANGE", "ORRE")  # (no generation range of their own: listed once you've been; their dex_list is their
#  Pokedex (11-23, main step M4: Orange's = everything Orange gives); without one, what lives there in National order)
_MAPS = {}  # the AREA page's maps, loaded once


def dex_info(game):
    """assets/data/dex_info.json: each species' kind, height (m), weight (kg), colour, shape, habitat."""
    if "d" not in _INFO:
        try:
            with open(os.path.join(game.assets.assets_dir, "data", "dex_info.json"), encoding="utf-8") as f:
                _INFO["d"] = json.load(f)
        except (OSError, ValueError):
            _INFO["d"] = {}
    return _INFO["d"]


def travel_dex(game, region):
    """The Orange Islands' / Orre's dex: every Pokemon in its wild areas (grass, zones, day / night,
    fishing) and its starters, in National Dex order."""
    key = "travel_" + region
    if key not in _INFO:
        data = game.loader.area_data
        found = set(game.story_manager.get_region_start(region).get("starters", []) or [])
        for k, a in data.get("STORY_PROGRESSION", {}).items():
            if not isinstance(a, dict) or str(a.get("region") or "").upper() != region:
                continue
            pools = [a.get(n) for n in ("wild_pool_percentages", "morning_pool_percentages", "day_pool_percentages", "night_pool_percentages")]
            pools += list((a.get("zone_pools") or {}).values())
            pools += [f"{k}_{r}_PERCENTAGES" for r in ("OLD_ROD", "GOOD_ROD", "SUPER_ROD")]
            for pool in pools:
                for pid in (data.get(pool) or {}) if isinstance(pool, str) else ():
                    if str(pid).isdigit():
                        found.add(int(pid))
        _INFO[key] = sorted(i for i in found if isinstance(i, int))
    return list(_INFO[key])


def gen_rank(view):
    return (GEN_ORDER.index(view) if view in GEN_ORDER else len(GEN_ORDER)) if view != "NATIONAL" else 99


class DexFrame:
    """Journeys' Pokedex pictures (type labels, shapes, the owned ball), scaled up crisp and kept."""

    def __init__(self, game):
        self.game = game
        self.k = game.height / 384
        self._imgs, self._scaled = {}, {}

    def img(self, name):
        if name not in self._imgs:
            try:
                base = os.path.join(self.game.assets.assets_dir, "graphics", "pokedex")
                dark = os.path.join(base, "dark", name + ".png")  # (the 11-21 dark look: dev/builders/restyle_pokedex.py)
                self._imgs[name] = pygame.image.load(dark if os.path.exists(dark) else
                                                     os.path.join(base, name + ".png")).convert_alpha()
            except (pygame.error, FileNotFoundError):
                self._imgs[name] = None
        return self._imgs[name]

    def part(self, name, rect=None, k=None):
        """A picture (or a part of it), scaled up crisp."""
        k = k or self.k
        key = (name, tuple(rect) if rect else None, k)
        if key not in self._scaled:
            src = self.img(name)
            if src is None:
                self._scaled[key] = None
            else:
                if rect:
                    src = src.subsurface(pygame.Rect(rect).clip(src.get_rect()))
                self._scaled[key] = pygame.transform.scale(src, (max(1, int(src.get_width() * k)),
                                                                 max(1, int(src.get_height() * k))))
        return self._scaled[key]

    def type_label(self, screen, t, x, y, k=1.25):
        """A type's label (icon_types.png: 96 x 32 a row), its corner at (x, y) on screen. Returns its width."""
        row = TYPE_ROWS.index(t) if t in TYPE_ROWS else 9
        pic = self.part("icon_types", (0, row * 32, 96, 32), k)
        if pic:
            screen.blit(pic, (x, y))
        return int(96 * k)


def dex_color(view):
    return rpg.region_color(SUB_DEXES[view][0] if view in SUB_DEXES else view, (176, 44, 44))


def stage(screen, rect, color):
    """Where a Pokemon stands: a lit panel in the dex's colour, a faint Poke Ball behind."""
    rpg.inset(screen, rect, fill=theme.mix(color, rpg.LEATHER_DARK, 0.76), line=rpg.GOLD_DARK)
    r = min(rect.w, rect.h) // 2 - 14
    rpg.poke_ball(screen, rect.center, r, rpg.GOLD, 30)
    floor = pygame.Surface((int(r * 1.5), int(r * 0.36)), pygame.SRCALPHA)
    pygame.draw.ellipse(floor, (0, 0, 0, 70), floor.get_rect())
    screen.blit(floor, floor.get_rect(center=(rect.centerx, rect.centery + int(r * 0.72))))


def shiny_star(screen, center, r, on):
    Utils.draw_star(screen, GOLD if on else (120, 108, 92), center, r)


def fit(img, w, h):
    """A sprite in a w x h space: grown a whole number of times (each pixel a clean square, small
    Pokemon small and big ones big, as in the games), or shrunk smoothly if it's bigger."""
    if img is None:
        return None
    k = min(w / max(1, img.get_width()), h / max(1, img.get_height()))
    if k >= 1:
        k = int(k)
        return pygame.transform.scale(img, (img.get_width() * k, img.get_height() * k)) if k > 1 else img
    return pygame.transform.smoothscale(img, (max(1, int(img.get_width() * k)), max(1, int(img.get_height() * k))))


def arrow(screen, x, y, d, color=rpg.GOLD_LIGHT, r=11):
    """A small gold arrow at (x, y), pointing left (d -1) or right (1)."""
    pts = [(x + r * d, y), (x - r * d, y - r - 3), (x - r * d, y + r + 3)]
    pygame.draw.polygon(screen, color, pts)
    pygame.draw.polygon(screen, rpg.BRONZE, pts, 2)


def silhouette(img):
    img = img.copy()
    img.fill((40, 40, 48), special_flags=pygame.BLEND_RGB_MULT)
    return img


def play_cry(game, pid):
    try:
        pygame.mixer.Sound(game.assets.get_cry(pid)).play().set_volume(sfx_volume())
    except Exception:
        pass


class PokedexState(GameState):
    """The Pokedex's list (see above)."""

    def normal_dex_ids(self, caught_data, seen_ids):
        view = getattr(self, "dex_view", None)
        if view in SUB_DEXES:
            parent, key, _flag = SUB_DEXES[view]
            return list(self.game.story_manager.get_region_start(parent).get(key) or [])
        if view in TRAVEL_DEXES and not self.game.story_manager.get_region_start(view).get("dex_list"):
            return travel_dex(self.game, view)
        return _dex_ids(self.game.story_manager, caught_data, seen_ids, getattr(self, "dex_view", None))

    def dex_views(self):
        """Regional dexes the player has (the Orange Islands and Orre once you've been), in generation
        order, then the National Dex once it's unlocked."""
        story = self.game.story_manager
        views = dex_regions(story)
        visited = story.visited_regions()
        views = sorted(views + [r for r in TRAVEL_DEXES if r in visited and r not in views], key=gen_rank)
        for sub, (parent, _key, flag) in SUB_DEXES.items():   # (a region's other dexes, after its own, once you've been)
            if parent in views and story.story_flags.get(flag):
                views.insert(views.index(parent) + 1 + sum(1 for v in views if SUB_DEXES.get(v, ("",))[0] == parent), sub)
        if story.story_flags.get("unlocked_national_dex") or len(views) > 1:
            views = views + ["NATIONAL"]
        return views

    def cycle_dex_view(self, step=1):
        views = self.dex_views()
        self.set_dex_view(views[(views.index(self.dex_view) + step) % len(views)] if self.dex_view in views else views[0])

    def set_dex_view(self, view):
        self.dex_view = view
        self.index = self.top = 0
        self.picking = None
        self.refresh_dex()

    def view_title(self, view):
        return (f"{view.title()} Pokédex" if view and view != "NATIONAL" else "National Pokédex")

    def __init__(self, game, previous_state):
        super().__init__(game)
        self.previous_state = previous_state
        self.current_tab = "normal"
        self.show_shinies_only = False
        self.full_dex = []
        self.sort_mode = "NUMBER"
        self.search = None          # the search's settings while its results show
        self.index = self.top = 0   # the row you're on, the first row shown
        self.selected_pkmn_id = None
        self.frame = DexFrame(game)
        self.picking = None         # the dex list (tap the dex's name): the row you're on
        self.title_hits = {}        # "<", ">" and the name: where they are on screen
        views = self.dex_views()
        here = game.story_manager.get_current_region()
        self.dex_view = here if here in views else views[0]
        self.refresh_dex()
        f = game.assets.fonts
        self.hits = {"up": pygame.Rect(RIGHT.right - 52, RIGHT.y + 18, 36, 34), "down": pygame.Rect(RIGHT.right - 52, RIGHT.bottom - 52, 36, 34),
                     "bar": pygame.Rect(RIGHT.right - 52, RIGHT.y + 56, 36, RIGHT.h - 112), "star": pygame.Rect(LEFT.right - 66, LEFT.y + 14, 48, 44)}
        self.tab_hits = []          # (the dexes' tabs: view, where)
        self._thumbs = {}
        self.btn_back = RpgButton((24, 16, 150, 50), "BACK", f["button"], self.go_back)
        self.btn_search = RpgButton((game.width - 224, 16, 200, 50), "SEARCH", f["button"], self.open_search)

    # ---------------------------------------------------------------- coming and going
    def go_back(self):
        if self.search is not None:  # (search results: back to the whole dex first)
            self.search = None
            self.index = self.top = 0
            self.refresh_dex()
            return
        from src.states.overworld import PlayState
        if isinstance(self.previous_state, PlayState):
            self.previous_state.is_resuming = True
        self.game.change_state(self.previous_state)

    def start(self):
        for b in (self.btn_back, self.btn_search):
            if b not in self.game.ui_manager.elements:
                self.game.ui_manager.add_element(b)

    def open_search(self):
        self.game.change_state(DexSearchState(self.game, self))

    def open_entry(self, page=1):
        if 0 <= self.index < len(self.full_dex) and self.full_dex[self.index].get("status", 0) > 0:
            self.game.change_state(DexEntryState(self.game, self, self.index, page))

    # ---------------------------------------------------------------- the data
    def _species(self, pid):
        """A regional form's species number (Alolan Meowth, #2010: 52); others are their own."""
        pid = int(pid)
        if pid >= 2000:
            mapping = self.game.loader.area_data.get("FORM_MAP", {}).get(str(pid))
            if mapping and str(mapping.get("form")) in REGION_FORM_NAMES:
                return int(mapping.get("id", pid))
        return pid

    def _caught_entry(self, pid):
        """Its Pokedex record: that exact entry, or (a National Dex species) any of its forms."""
        dex = [v for v in self.game.data.data.get("pokedex", {}).values() if isinstance(v, dict) and "id" in v]
        return (next((v for v in dex if int(v["id"]) == int(pid)), None)
                or next((v for v in dex if self._species(v["id"]) == int(pid)), None))

    def show_selected_info(self):
        """The entry of the Pokemon picked (selected_pkmn_id)."""
        if self.selected_pkmn_id is None:
            return
        i = next((k for k, e in enumerate(self.full_dex) if e["id"] == self.selected_pkmn_id), None)
        if i is None:  # (not in this dex: on its own)
            self.full_dex = self.full_dex + [{"id": self.selected_pkmn_id, "status": 2 if self._caught_entry(
                self.selected_pkmn_id) else 1, "shiny": False, "form": "normal",
                "name": self.game.assets.pokemon_names.get(str(self._species(self.selected_pkmn_id)), "???").upper()}]
            i = len(self.full_dex) - 1
        self.index = i
        self.open_entry()

    def toggle_sort(self):
        self.sort_mode = "NAME" if self.sort_mode == "NUMBER" else "NUMBER"
        self.refresh_dex()

    def toggle_shiny_filter(self):
        self.show_shinies_only = not self.show_shinies_only
        self.index = self.top = 0
        self.refresh_dex()

    def refresh_dex(self):
        nown_id = self.game.loader.get_special_id("NOWN", 3025)

        if self.current_tab == "unown":  # (Unown's letters: its FORMS page)
            caught_data = self.game.data.data.get("pokedex", {})
            from src.pokemon.loader import PokemonLoader
            self.full_dex = []
            for f in UNOWN_FORMS:
                keys = ["201-normal", "201-a"] if f == "normal" else [f"201-{f}"]  # (older saves: "201-a")
                found = [caught_data[k] for k in keys if isinstance(caught_data.get(k), dict)]
                self.full_dex.append({"id": 201, "status": 2 if found else 0, "shiny": any(v.get("shiny") for v in found),
                                      "form": f, "name": PokemonLoader.unown_name(f) if found else "???"})
            return
        caught_data = self.game.data.data.get("pokedex", {})
        seen_ids = self.game.data.data.get("seen_pokemon", [])
        id_list = self.normal_dex_ids(caught_data, seen_ids)
        national = self.dex_view in (None, "NATIONAL")
        if national:  # one entry per species
            id_list = list(dict.fromkeys(self._species(i) for i in id_list))
        records = [v for v in caught_data.values() if isinstance(v, dict) and "id" in v]
        seen_set = set(seen_ids)
        out = []
        for p_id in id_list:
            if national:
                mine = [v for v in records if self._species(v["id"]) == p_id]
                is_seen = p_id in seen_set or any(self._species(i) == p_id for i in seen_set if isinstance(i, int))
            else:
                mine = [v for v in records if int(v["id"]) == p_id]
                is_seen = p_id in seen_set
            entry = {"id": p_id, "status": 0, "shiny": False, "form": "normal", "name": "???"}
            name = self.game.assets.pokemon_names.get(str(self._species(p_id)), f"#{p_id}").upper()
            if mine:
                entry.update(status=2, name=name, shiny=any(v.get("shiny") for v in mine),
                             gmax=any(v.get("gmax") for v in mine))
            elif is_seen:
                entry.update(status=1, name=name)
            if self.show_shinies_only and not entry["shiny"]:
                continue
            out.append(entry)
        nown = next((v for v in caught_data.values() if isinstance(v, dict) and v.get("id") == nown_id), None)
        if nown and (not self.show_shinies_only or nown.get("shiny")):
            out.append({"id": nown_id, "status": 2, "shiny": nown.get("shiny", False), "form": "normal", "name": "NOWN"})

        def number(p):
            pid = p.get("id", 0)
            if isinstance(pid, int) and pid >= 2000:
                mapping = self.game.loader.area_data.get("FORM_MAP", {}).get(str(pid))
                if mapping:
                    return mapping.get("id", pid)
            return pid

        if self.sort_mode == "NUMBER":
            out.sort(key=number)
        else:
            out.sort(key=lambda x: (0 if x["status"] == 2 else 1, x.get("name", "ZZZ") if x["status"] == 2 else number(x)))
        # Nown (No. ???, only once caught) sits right after Unown (Jordan, 11-04)
        n = next((p for p in out if p["id"] == nown_id), None)
        if n:
            out.remove(n)
            after = next((k + 1 for k, p in enumerate(out) if self._species(p["id"]) == 201), None)
            if after is not None:  # (a Pokedex without Unown leaves it out too)
                out.insert(after, n)
        if self.search is not None:
            out = self._searched(out, number)
        self.full_dex = out
        self.index = min(self.index, max(0, len(out) - 1))

    def _searched(self, out, number):
        """The search's results (seen ones only: an unseen one is a blank page), in its order."""
        s, info, sets = self.search, dex_info(self.game), self.game.assets.movesets
        found = []
        for e in out:
            if e["status"] == 0:
                continue
            sp = self._species(e["id"])
            d = info.get(str(sp), {})
            types = [t.upper() for t in (sets.get(str(e["id"])) or sets.get(str(sp)) or {}).get("types", [])]
            name = e.get("name", "").upper()
            if s["name"] is not None and not name[:1] in NAME_GROUPS[s["name"]]:
                continue
            if any(t is not None and SEARCH_TYPES[t] not in types for t in (s["type1"], s["type2"])):
                continue
            if s["color"] is not None and d.get("color") != COLORS[s["color"]]:
                continue
            if s["shape"] is not None and d.get("shape") != s["shape"] + 1:
                continue
            h, w = d.get("height", 0), d.get("weight", 0)
            if not HEIGHTS[s["h"][0]] <= h <= HEIGHTS[s["h"][1]] or not WEIGHTS[s["w"][0]] <= w <= WEIGHTS[s["w"][1]]:
                continue
            found.append(e)
        key = {0: number, 1: lambda e: e.get("name", ""),
               2: lambda e: -info.get(str(self._species(e["id"])), {}).get("weight", 0),
               3: lambda e: info.get(str(self._species(e["id"])), {}).get("weight", 0),
               4: lambda e: -info.get(str(self._species(e["id"])), {}).get("height", 0),
               5: lambda e: info.get(str(self._species(e["id"])), {}).get("height", 0)}[s["order"]]
        return sorted(found, key=key)

    # ---------------------------------------------------------------- input
    def _row_rect(self, i):
        return pygame.Rect(RIGHT.x + 18, RIGHT.y + 20 + (i - self.top) * ROW_H, RIGHT.w - 80, ROW_H - 5)

    def _move(self, step):
        if not self.full_dex:
            return
        self.index = max(0, min(len(self.full_dex) - 1, self.index + step))
        if self.index < self.top:
            self.top = self.index
        elif self.index >= self.top + ROWS_SHOWN:
            self.top = self.index - ROWS_SHOWN + 1

    def _scroll(self, step):
        self.top = max(0, min(max(0, len(self.full_dex) - ROWS_SHOWN), self.top + step))
        self.index = max(self.top, min(self.index, self.top + ROWS_SHOWN - 1))

    def _pick_rects(self):
        """The dex list: (view, rect on screen), one or two columns."""
        views = self.dex_views()
        cols = 1 if len(views) <= 7 else 2
        rows = -(-len(views) // cols)
        w, h = 380, 54
        W, H = self.game.width, self.game.height
        x0, y0 = W // 2 - (w * cols + 16 * (cols - 1)) // 2, H // 2 - rows * (h + 8) // 2 + 30
        return [(v, pygame.Rect(x0 + (i // rows) * (w + 16), y0 + (i % rows) * (h + 8), w, h))
                for i, v in enumerate(views)]

    def _pick_events(self, e):
        views = self.dex_views()
        if e.type == pygame.KEYDOWN:
            if e.key in (pygame.K_UP, pygame.K_LEFT):
                self.picking = (self.picking - 1) % len(views)
            elif e.key in (pygame.K_DOWN, pygame.K_RIGHT):
                self.picking = (self.picking + 1) % len(views)
            elif e.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_KP_ENTER):
                self.set_dex_view(views[self.picking])
            elif e.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE):
                self.picking = None
        elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 3:
            self.picking = None
        elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
            for v, r in self._pick_rects():
                if r.collidepoint(e.pos):
                    self.set_dex_view(v)
                    return
            self.picking = None  # (a tap outside: closed)

    def open_picker(self):
        views = self.dex_views()
        self.picking = views.index(self.dex_view) if self.dex_view in views else 0

    def handle_events(self, events):
        for e in events:
            if self.picking is not None:
                self._pick_events(e)
                continue
            if e.type == pygame.MOUSEWHEEL:
                self._scroll(-3 * e.y)
            elif e.type == pygame.KEYDOWN:
                keys = {pygame.K_UP: -1, pygame.K_DOWN: 1, pygame.K_PAGEUP: -ROWS_SHOWN, pygame.K_PAGEDOWN: ROWS_SHOWN}
                if e.key in keys:
                    self._move(keys[e.key])
                elif e.key in (pygame.K_LEFT, pygame.K_RIGHT) and self.search is None:
                    self.cycle_dex_view(-1 if e.key == pygame.K_LEFT else 1)
                elif e.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_KP_ENTER):
                    self.open_entry()
                elif e.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE):
                    self.go_back()
                elif e.key == pygame.K_f:
                    self.open_search()
            elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 3:
                self.go_back()
            elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                pos = e.pos
                hit = next((k for k, r in self.title_hits.items() if r.collidepoint(pos)), None)
                if hit and self.search is None:  # the arrows: the next dex; its name: the list of them
                    if hit == "name":
                        self.open_picker()
                    else:
                        self.cycle_dex_view(-1 if hit == "<" else 1)
                elif self.search is None and any(r.collidepoint(pos) for _v, r in self.tab_hits):
                    self.set_dex_view(next(v for v, r in self.tab_hits if r.collidepoint(pos)))
                elif self.hits["up"].collidepoint(pos):
                    self._scroll(-ROWS_SHOWN)
                elif self.hits["down"].collidepoint(pos):
                    self._scroll(ROWS_SHOWN)
                elif self.hits["bar"].collidepoint(pos) and len(self.full_dex) > ROWS_SHOWN:
                    k = (pos[1] - self.hits["bar"].y) / self.hits["bar"].h
                    self.top = int(k * (len(self.full_dex) - ROWS_SHOWN))
                    self._scroll(0)
                elif self.hits["star"].collidepoint(pos):  # the shiny star
                    self.toggle_shiny_filter()
                elif STAGE.collidepoint(pos):  # its picture: its entry
                    self.open_entry()
                else:
                    for i in range(self.top, min(len(self.full_dex), self.top + ROWS_SHOWN)):
                        if self._row_rect(i).collidepoint(pos):
                            if i == self.index:
                                self.open_entry()
                            else:
                                self.index = i
                                if self.full_dex[i].get("status", 0) > 0:
                                    play_cry(self.game, self.full_dex[i]["id"])
                            break

    def update(self):
        pass

    # ---------------------------------------------------------------- drawing
    def _label(self, e):
        nown_id = self.game.loader.get_special_id("NOWN", 3025)
        from src.pokemon.loader import PokemonLoader as _PL
        name = _PL.plain_name(e["name"]).title() if e["name"] != "???" else "???"
        if e["id"] == 201 and e.get("form", "normal") != "normal" and name != "???":
            name = _PL.unown_name(e["form"]).title()
        num = "???" if e["id"] == nown_id else f"{self._species(e['id']):03d}"
        return num, name

    def _types(self, e):
        sets = self.game.assets.movesets
        return [t.upper() for t in (sets.get(str(e["id"])) or sets.get(str(self._species(e["id"]))) or {}).get("types", [])][:2]

    def _thumb(self, e):
        """A row's little picture (its shape only, if you've just seen it)."""
        key = (e["id"], e.get("form", "normal"), bool(e.get("shiny")), e["status"])
        if key not in self._thumbs:
            img = self.game.assets.get_pokemon_image(key[0], key[1], key[2])
            if img is not None:
                img = img.subsurface(img.get_bounding_rect())
                k = min(56 / img.get_width(), 44 / img.get_height())
                img = pygame.transform.smoothscale(img.convert_alpha(), (max(1, int(img.get_width() * k)), max(1, int(img.get_height() * k))))
                img = silhouette(img) if e["status"] == 1 else img
            self._thumbs[key] = img
        return self._thumbs[key]

    def draw(self):
        screen, fr, f = self.game.screen, self.frame, self.game.assets.fonts
        W, accent = self.game.width, dex_color(self.dex_view)
        rpg.leather_background(screen, accent)
        title = "SEARCH RESULTS" if self.search is not None else self.view_title(self.dex_view)
        if self.show_shinies_only:
            title = "Shiny " + title
        band = rpg.ribbon(screen, W // 2, 10, title, f["button"], accent, min_w=460)
        self.title_hits, self.tab_hits = {}, []
        if self.search is None:
            for key, x, d in (("<", band.x + 24, -1), (">", band.right - 24, 1)):
                arrow(screen, x, band.centery, d)
                self.title_hits[key] = pygame.Rect(x - 24, band.y, 48, band.h)
            self.title_hits["name"] = band.inflate(-100, 0)
            views = self.dex_views()
            if len(views) > 1:
                self.tab_hits = rpg.region_tabs(screen, views, self.dex_view, f["caption"], 82, 24, W - 24, {v: dex_color(v) for v in views})
        rpg.gilded_frame(screen, LEFT, accent)
        rpg.gilded_frame(screen, RIGHT, accent)
        self._draw_mon(screen, fr, f, accent)
        self._draw_list(screen, fr, f, accent)
        self.game.ui_manager.draw(screen)
        if self.picking is not None:
            self._draw_picker(screen)

    def _draw_mon(self, screen, fr, f, accent):
        """The left panel: the Pokemon you're on, and how far you are."""
        cur = self.full_dex[self.index] if 0 <= self.index < len(self.full_dex) else None
        stage(screen, STAGE, accent)
        self.selected_pkmn_id = None
        if cur and cur.get("status", 0) > 0:
            self.selected_pkmn_id = cur["id"]
            num, name = self._label(cur)
            rpg.ink_text(screen, "No. " + num, f["label"], LEFT.x + 28, LEFT.y + 36, color=rpg.INK_DIM)
            font = f["button"] if f["button"].size(name)[0] < 220 else f["label"]
            rpg.gold_text(screen, name, font, LEFT.x + 130, LEFT.y + 36, color=rpg.GOLD_LIGHT)
            img = fit(self.game.assets.get_pokemon_image(cur["id"], cur.get("form", "normal"), cur.get("shiny", False)),
                      STAGE.w - 60, STAGE.h - 24)
            if img is not None:
                screen.blit(silhouette(img) if cur["status"] == 1 else img, img.get_rect(center=STAGE.center))
            if cur["status"] == 2:
                types = self._types(cur)
                for k, t in enumerate(types):
                    fr.type_label(screen, t, LEFT.centerx - 63 * len(types) + 126 * k + 3, STAGE.bottom + 12, 1.25)
            else:
                rpg.ink_text(screen, "Seen, not caught yet", f["label"], LEFT.centerx, STAGE.bottom + 32, align="center", color=rpg.INK_DIM)
        else:
            rpg.ink_text(screen, "?????", f["button"], LEFT.x + 28, LEFT.y + 36, color=rpg.INK_DIM)
            rpg.gold_text(screen, "?", f["big"], *STAGE.center, align="center", color=theme.mix(accent, rpg.GOLD, 0.4))
        shiny_star(screen, self.hits["star"].center, 15, self.show_shinies_only)
        # the counts
        n, seen = len(self.full_dex), sum(1 for e in self.full_dex if e.get("status", 0) > 0)
        own = sum(1 for e in self.full_dex if e.get("status", 0) == 2)
        if self.search is not None:
            rpg.gold_text(screen, f"{n} found", f["button"], LEFT.centerx, LEFT.bottom - 60, align="center")
            return
        for k, (word, v, col) in enumerate((("Seen", seen, rpg.INK_DIM), ("Owned", own, rpg.GOLD))):
            y = LEFT.bottom - 104 + 44 * k
            rpg.ink_text(screen, word, f["label"], LEFT.x + 28, y)
            bar = pygame.Rect(LEFT.x + 116, y - 9, 190, 18)
            rpg.inset(screen, bar, fill=rpg.LEATHER_DARK, line=rpg.GOLD_DARK)
            if v and n:
                pygame.draw.rect(screen, col, (bar.x + 3, bar.y + 3, max(6, int((bar.w - 6) * v / n)), bar.h - 6), border_radius=4)
            rpg.gold_text(screen, f"{v} / {n}", f["label"], LEFT.right - 26, y, align="right", color=col)

    def _draw_list(self, screen, fr, f, accent):
        from src.world import hisui_research   # (Hisui's view: Legends: Arceus's Complete / Perfect marks - G11)
        n = len(self.full_dex)
        if not n:
            rpg.ink_text(screen, "Nothing here yet.", f["s_med"], *RIGHT.center, align="center", color=rpg.INK_DIM)
        ball = fr.part("icon_own", None, 1.0)
        for i in range(self.top, min(n, self.top + ROWS_SHOWN)):
            e, r, on = self.full_dex[i], self._row_rect(i), i == self.index
            st = e.get("status", 0)
            rpg.inset(screen, r, fill=theme.mix(accent, rpg.LEATHER, 0.45) if on else rpg.LEATHER_DARK if st == 0 else rpg.LEATHER,
                      line=rpg.GOLD if on else rpg.GOLD_DARK)
            if on:
                pygame.draw.rect(screen, rpg.GOLD, r, 2, border_radius=6)
            num, name = self._label(e)
            ink = rpg.INK if st == 2 or on else rpg.INK_DIM
            if st == 2 and ball:
                screen.blit(ball, ball.get_rect(center=(r.x + 26, r.centery)))
            rpg.gold_text(screen, num, f["label"], r.x + 52, r.centery, color=rpg.GOLD if st else (110, 96, 78))
            if not st:
                pygame.draw.line(screen, (90, 74, 56), (r.x + 186, r.centery), (r.x + 330, r.centery), 2)
                continue
            img = self._thumb(e)
            if img is not None:
                screen.blit(img, img.get_rect(center=(r.x + 142, r.centery)))
            rpg.ink_text(screen, name, f["label"], r.x + 186, r.centery, color=ink)
            x = r.right - 12
            if st == 2:
                for t in reversed(self._types(e)):
                    x -= 78
                    fr.type_label(screen, t, x, r.centery - 12, 0.78)
                    x -= 4
            if e.get("shiny"):
                x -= 18
                shiny_star(screen, (x, r.centery), 9, True)
                x -= 14
            hisui_research.list_mark(self, screen, e, (x - 18, r.centery))
        if n > ROWS_SHOWN:   # the scroll bar
            up, down, bar = self.hits["up"], self.hits["down"], self.hits["bar"]
            for r, d, live in ((up, -1, self.top > 0), (down, 1, self.top + ROWS_SHOWN < n)):
                pts = [(r.centerx, r.centery + 9 * d), (r.centerx - 13, r.centery - 8 * d), (r.centerx + 13, r.centery - 8 * d)]
                pygame.draw.polygon(screen, rpg.GOLD if live else rpg.BRONZE, pts)
            line = pygame.Rect(bar.centerx - 5, bar.y, 10, bar.h)
            rpg.inset(screen, line, fill=rpg.LEATHER_DARK, line=rpg.GOLD_DARK)
            h = max(44, int(bar.h * ROWS_SHOWN / n))
            grip = pygame.Rect(bar.centerx - 9, bar.y + int((bar.h - h) * self.top / max(1, n - ROWS_SHOWN)), 18, h)
            pygame.draw.rect(screen, accent, grip, border_radius=8)
            pygame.draw.rect(screen, rpg.GOLD, grip, 2, border_radius=8)

    def _draw_picker(self, screen):
        """The dex list over the page: every dex you have, in generation order."""
        shade = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
        shade.fill((0, 0, 0, 170))
        screen.blit(shade, (0, 0))
        f, cells = self.game.assets.fonts, self._pick_rects()
        box = cells[0][1].unionall([r for _v, r in cells]).inflate(56, 56)
        box.y -= 34
        box.h += 34
        rpg.gilded_frame(screen, box, dex_color(self.dex_view))
        rpg.ribbon(screen, box.centerx, box.y - 20, "CHOOSE A POKéDEX", f["button"], dex_color(self.dex_view))
        for i, (v, r) in enumerate(cells):
            on = i == self.picking
            rpg.inset(screen, r, fill=theme.mix(dex_color(v), rpg.LEATHER, 0.3 if on else 0.8), line=rpg.GOLD if on else rpg.GOLD_DARK)
            if on:
                pygame.draw.rect(screen, rpg.GOLD, r, 2, border_radius=6)
            rpg.corner_gem(screen, r.x + 24, r.centery, dex_color(v), 9)
            rpg.ink_text(screen, self.view_title(v), f["label"], r.x + 46, r.centery)


class DexEntryState(GameState):
    """A Pokemon's entry: INFO, AREA and FORMS (left / right), the next one up or down; its cry on a tap."""

    PAGES = ("INFO", "AREA", "FORMS")

    def __init__(self, game, dex, index, page=1):
        super().__init__(game)
        self.dex, self.frame = dex, dex.frame
        self.nav = [i for i, e in enumerate(dex.full_dex) if e.get("status", 0) > 0]
        self.index = index
        self.page = page
        f = game.assets.fonts
        self.hits = {}
        self.region_hits = []
        self.btn_back = RpgButton((24, 16, 150, 50), "BACK", f["button"], self.go_back)
        # the next Pokemon up or down the dex (the keys' up / down)
        self.btn_prev = RpgButton((game.width - 304, 16, 134, 50), "PREV", f["button"], lambda: self._step(-1))
        self.btn_next = RpgButton((game.width - 158, 16, 134, 50), "NEXT", f["button"], lambda: self._step(1))
        self.area_region = None
        self._load()
        from src.world import hisui_research   # (Hisui's view: the research tasks' page - G11)
        self.btn_tasks = hisui_research.tasks_button(self)
        play_cry(game, self.pid)

    def start(self):
        for b in (self.btn_back, self.btn_prev, self.btn_next, getattr(self, "btn_tasks", None)):
            if b is not None and b not in self.game.ui_manager.elements:
                self.game.ui_manager.add_element(b)

    def turn_page(self, d):
        """The tab bar's arrows (and left / right): INFO, AREA, FORMS, round and round."""
        self.page = (self.page - 1 + d) % 3 + 1

    def go_back(self):
        self.dex.index = self.index
        if self.dex.index < self.dex.top or self.dex.index >= self.dex.top + ROWS_SHOWN:
            self.dex.top = max(0, self.dex.index - ROWS_SHOWN // 2)
        self.game.change_state(self.dex)

    # ---------------------------------------------------------------- the Pokemon
    def _load(self):
        e = self.dex.full_dex[self.index]
        self.entry, self.pid = e, e["id"]
        self.species = self.dex._species(self.pid)
        self.owned = e.get("status") == 2
        self.num, self.name = self.dex._label(e)
        self.info = dex_info(self.game).get(str(self.species), {})
        sets = self.game.assets.movesets
        self.types = [t.upper() for t in (sets.get(str(self.pid)) or sets.get(str(self.species)) or {}).get("types", [])]
        self.areas = self._areas()
        self.forms = self._forms()
        self.form_idx = 0
        self._form_mon = {}
        regions = list(dict.fromkeys(r for r, _k in self.areas))
        here = self.dex.dex_view if self.dex.dex_view in regions else None
        self.area_region = here or (regions[0] if regions else None)

    def _areas(self):
        """[(map region, area key)] where it lives: a wild pool, a zone's, day or night, fishing."""
        data = self.game.loader.area_data
        prog = data.get("STORY_PROGRESSION", {})
        from src.states.region_map import view_of
        want = {str(self.pid), str(self.species)}
        out = []
        for key, a in prog.items():
            if not isinstance(a, dict) or a.get("area_type") == "town" and not a.get("wild_pool_percentages"):
                continue
            pools = [a.get(k) for k in ("wild_pool_percentages", "morning_pool_percentages", "day_pool_percentages", "night_pool_percentages")]
            pools += list((a.get("zone_pools") or {}).values())
            pools += [f"{key}_{r}_PERCENTAGES" for r in ("OLD_ROD", "GOOD_ROD", "SUPER_ROD")]
            if any(p and want & set((data.get(p) or {}).keys()) for p in pools):
                view = view_of(self.game, key)
                if view:
                    out.append((view, key))
        return out

    def _forms(self):
        """[(pid, form, shiny, label)]: its look, then each form you've found, and its shiny looks."""
        records = [v for v in self.game.data.data.get("pokedex", {}).values() if isinstance(v, dict) and "id" in v]
        mine = [v for v in records if self.dex._species(v["id"]) == self.species]
        out = [(self.pid, self.entry.get("form", "normal"), False, "Normal")]
        if self.species == 201:  # Unown: its letters you've caught, A to Z, ! and ?
            from src.pokemon.loader import PokemonLoader
            have = {("normal" if v.get("form") in ("a", "normal") else v.get("form")) for v in mine}
            out = [(201, f, False, PokemonLoader.unown_name(f).title()) for f in UNOWN_FORMS if f in have] or out
        for v in mine:
            pid, form = int(v["id"]), v.get("form", "normal")
            if self.species == 201:
                break
            label = forms.item_label(str(form)) if form != "normal" else (
                self.game.assets.pokemon_names.get(str(pid), "").title() if pid != self.species else "Normal")
            if pid >= 2000 and form == "normal":
                mapping = self.game.loader.area_data.get("FORM_MAP", {}).get(str(pid)) or {}
                label = str(mapping.get("form", "form")).title()
            if (pid, form, False, label) not in out:
                out.append((pid, form, False, label))
            if v.get("gmax") and (pid, "gmax", False, "Gigantamax") not in out:
                out.append((pid, "gmax", False, "Gigantamax"))
        for v in mine:
            if v.get("shiny"):
                f = "normal" if v.get("form") == "a" else v.get("form", "normal")
                lab = next((lab for p, ff, _s, lab in out if p == int(v["id"]) and ff == f), "Normal")
                if (int(v["id"]), f, True, f"{lab} (shiny)") not in out:
                    out.append((int(v["id"]), f, True, f"{lab} (shiny)"))
        return out

    def _mon(self, k):
        """Form k's front and back pictures (as drawn, not scaled), loaded once."""
        if k not in self._form_mon:
            pid, form, shiny, _l = self.forms[k]
            pics = [None, None]
            try:
                raw = self.game.loader.fetch_specific(pid, form=form, is_shiny=shiny)
                for i, key in enumerate(("img", "back_img")):
                    if raw.get(key):
                        pics[i] = pygame.image.load(io.BytesIO(raw[key])).convert_alpha()
            except Exception:
                pass
            self._form_mon[k] = pics if pics[0] is not None else None
        return self._form_mon[k]

    def _step(self, d):
        if self.index in self.nav:
            i = self.nav.index(self.index) + d
            if 0 <= i < len(self.nav):
                self.index = self.nav[i]
                self._load()
                play_cry(self.game, self.pid)

    # ---------------------------------------------------------------- input
    def handle_events(self, events):
        for e in events:
            if e.type == pygame.KEYDOWN:
                if e.key in (pygame.K_LEFT, pygame.K_RIGHT):
                    self.turn_page(-1 if e.key == pygame.K_LEFT else 1)
                elif e.key == pygame.K_UP:
                    self._step(-1)
                elif e.key == pygame.K_DOWN:
                    self._step(1)
                elif e.key in (pygame.K_RETURN, pygame.K_SPACE) and self.page == 3:
                    self.form_idx = (self.form_idx + 1) % len(self.forms)
                elif e.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE):
                    self.go_back()
            elif e.type == pygame.MOUSEWHEEL:
                self._step(-e.y)
            elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 3:
                self.go_back()
            elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                pos = e.pos
                hit = next((k for k, r in self.hits.items() if r.collidepoint(pos)), None)
                region = next((v for v, r in self.region_hits if r.collidepoint(pos)), None)
                if hit in self.PAGES:
                    self.page = self.PAGES.index(hit) + 1
                elif hit in ("<", ">"):
                    self.turn_page(-1 if hit == "<" else 1)
                elif hit == "cry":
                    play_cry(self.game, self.pid)
                elif self.page == 2 and region:
                    self.area_region = region
                elif isinstance(hit, int):
                    self.form_idx = hit

    def update(self):
        pass

    # ---------------------------------------------------------------- drawing
    def draw(self):
        screen, f, W = self.game.screen, self.game.assets.fonts, self.game.width
        self.accent = dex_color(self.dex.dex_view)
        self.hits, self.region_hits = {}, []
        rpg.leather_background(screen, self.accent)
        rpg.ribbon(screen, W // 2, 10, f"{self.num}  {self.name}", f["button"], self.accent, min_w=440)
        tabs = rpg.region_tabs(screen, list(self.PAGES), self.PAGES[self.page - 1], f["label"], 82, W // 2 - 260, W // 2 + 260,
                               {p: self.accent for p in self.PAGES})
        self.hits.update(dict(tabs))
        for key, x, d in (("<", tabs[0][1].x - 34, -1), (">", tabs[-1][1].right + 34, 1)):
            arrow(screen, x, 98, d)
            self.hits[key] = pygame.Rect(x - 24, 76, 48, 42)
        {1: self._draw_info, 2: self._draw_area, 3: self._draw_forms}[self.page](screen)
        self.game.ui_manager.draw(screen)

    def _draw_info(self, screen):
        fr, f = self.frame, self.game.assets.fonts
        left, right = pygame.Rect(24, 124, 500, 576), pygame.Rect(538, 124, 718, 576)
        rpg.gilded_frame(screen, left, self.accent)
        rpg.gilded_frame(screen, right, self.accent)
        spot = left.inflate(-48, -48)
        stage(screen, spot, self.accent)
        self.hits["cry"] = spot
        img = fit(self.game.assets.get_pokemon_image(self.pid, self.entry.get("form", "normal"), self.entry.get("shiny", False)),
                  spot.w - 40, spot.h - 90)
        if img is not None:
            screen.blit(img if self.owned else silhouette(img), img.get_rect(center=spot.center))
        rpg.ink_text(screen, "Tap to hear its cry", f["caption"], spot.centerx, spot.bottom - 22, align="center", color=rpg.INK_DIM)
        known = self.owned and bool(self.info)
        x, y = right.x + 32, right.y + 44
        ball = fr.part("icon_own", None, 1.5)
        if self.owned and ball:
            screen.blit(ball, ball.get_rect(center=(x + 16, y)))
        rpg.gold_text(screen, f"{self.info.get('kind', '?') if known else '?????'} Pokémon", f["button"], x + (50 if self.owned else 0), y,
                      color=rpg.GOLD_LIGHT)
        if known:
            for k, t in enumerate(self.types[:2]):
                fr.type_label(screen, t, x + 156 * k, y + 34, 1.5)
        foot = self._footprint() if known else None
        if foot is not None:
            box = pygame.Rect(right.right - 142, right.y + 24, 112, 112)
            rpg.inset(screen, box, fill=rpg.LEATHER_DARK, line=rpg.GOLD_DARK)
            foot = pygame.transform.scale(foot, (foot.get_width() * 2, foot.get_height() * 2))
            screen.blit(foot, foot.get_rect(center=box.center))
        facts = (("HEIGHT", f"{self.info.get('height', 0):.1f} m" if known else "???"), ("WEIGHT", f"{self.info.get('weight', 0):.1f} kg" if known else "???"),
                 ("HABITAT", self.info.get("habitat") if known else "???"), ("COLOUR", self.info.get("color") if known else "???"))
        for k, (word, v) in enumerate(facts):
            r = pygame.Rect(x + (k % 2) * 332, right.y + 156 + (k // 2) * 88, 322, 76)
            rpg.inset(screen, r, fill=rpg.LEATHER_DARK, line=rpg.GOLD_DARK)
            rpg.ink_text(screen, word, f["caption"], r.x + 18, r.y + 20, color=rpg.INK_DIM)
            rpg.ink_text(screen, str(v or "Unknown").title() if k > 1 else v, f["button"], r.x + 18, r.y + 50)
        y = right.y + 356
        rpg.divider(screen, x, y, right.w - 64, gem=self.accent)
        if not known:
            rpg.ink_text(screen, "Catch it to fill in its page!", f["button"], right.centerx, y + 90, align="center", color=rpg.INK_DIM)
            return
        # our words, not the games' entry: where it lives
        names = list(dict.fromkeys(
            (self.game.loader.area_data.get("STORY_PROGRESSION", {}).get(k) or {}).get("route_name") or
            k.replace("_", " ").title() for _r, k in self.areas))
        rpg.gold_text(screen, "LIVES IN", f["label"], x, y + 32)
        words = (", ".join(names[:6]) + (" and more." if len(names) > 6 else ".")) if names else \
            "Not seen in the wild. Trade, evolve or meet it in the story!"
        rpg.wrapped(screen, words, f["label"], x, y + 66, right.w - 64, step=32, rows=3)
        __import__("src.world.hisui_research", fromlist=["entry_mark"]).entry_mark(self, screen, (x, right.bottom - 36))   # (Hisui: its level, G11)

    def _footprint(self):
        path = os.path.join(self.game.assets.assets_dir, "graphics", "pokedex", "footprints", f"footprint{self.species:03d}.png")
        if not os.path.isfile(path):
            return None
        try:
            foot = pygame.image.load(path).convert_alpha()
        except pygame.error:
            return None
        foot.fill((236, 226, 206, 0), special_flags=pygame.BLEND_RGBA_ADD)  # (light on the dark page)
        return foot

    def _area_map(self, region):
        """(the map picture, {area key: (x, y) on it}) for a region: its town map, else its part of the world's."""
        from src.states.region_map import map_data
        data = map_data(self.game)
        own = data.get("region_maps", {}).get(region)
        cache = _MAPS
        if own:
            if own["file"] not in cache:
                try:
                    cache[own["file"]] = pygame.image.load(os.path.join(self.game.assets.assets_dir, own["file"])).convert()
                except (pygame.error, FileNotFoundError):
                    cache[own["file"]] = None
            return cache[own["file"]], dict(own["points"])
        box = data.get("views", {}).get(region)
        if not box:
            return None, {}
        if "world" not in cache:
            try:
                cache["world"] = pygame.image.load(os.path.join(self.game.assets.assets_dir, data["map"])).convert()
            except (pygame.error, FileNotFoundError):
                cache["world"] = None
        if cache["world"] is None:
            return None, {}
        x0, y0, x1, y1 = box
        crop = cache["world"].subsurface((x0, y0, x1 - x0, y1 - y0))
        return crop, {k: (x - x0, y - y0) for k, (x, y) in data.get("points", {}).items() if x0 <= x <= x1 and y0 <= y <= y1}

    def _spot(self, key, points):
        """Where an area is on the map: its own point, else between the towns its ways out lead to."""
        if key in points:
            return points[key]
        prog = self.game.loader.area_data.get("STORY_PROGRESSION", {})
        seen, frontier = {key}, [key]
        for _depth in range(3):
            near = []
            for k in frontier:
                a = prog.get(k) or {}
                for o in a.get("route_menu", []) + a.get("travel_options", []):
                    t = o.get("target") or o.get("target_area")
                    if t and t not in seen:
                        seen.add(t)
                        near.append(t)
            hits = [points[t] for t in near if t in points]
            if hits:
                return (sum(p[0] for p in hits) / len(hits), sum(p[1] for p in hits) / len(hits))
            frontier = near
        return None

    def _draw_area(self, screen):
        f = self.game.assets.fonts
        panel = pygame.Rect(24, 124, self.game.width - 48, 576)
        rpg.gilded_frame(screen, panel, self.accent)
        region = self.area_region
        regions = list(dict.fromkeys(r for r, _k in self.areas))
        box = pygame.Rect(panel.x + 22, panel.y + 22, panel.w - 44, panel.h - 96)
        if len(regions) > 1:
            self.region_hits = rpg.region_tabs(screen, regions, region, f["caption"], panel.y + 20, panel.x + 24, panel.right - 24)
            box.y += 32
            box.h -= 32
        rpg.inset(screen, box, fill=rpg.LEATHER_DARK, line=rpg.GOLD_DARK)
        pic, points = self._area_map(region) if region else (None, {})
        spots = []
        if pic is not None:
            k = min((box.w - 8) / pic.get_width(), (box.h - 8) / pic.get_height())
            size = (int(pic.get_width() * k), int(pic.get_height() * k))
            key = (region, size)
            if getattr(self, "_map_key", None) != key:   # (scaled once, not every frame)
                self._map_key, self._map_pic = key, pygame.transform.smoothscale(pic, size)
            mr = self._map_pic.get_rect(center=box.center)
            screen.blit(self._map_pic, mr)
            from src.states import map_names, region_map
            entry = (region_map.map_data(self.game).get("region_maps") or {}).get(region) or {}
            if entry.get("labels"):
                map_names.draw(self.game, screen, entry, mr, k, shrink=.9)
            pygame.draw.rect(screen, rpg.GOLD, mr, 2)
            for _r, key in [a for a in self.areas if a[0] == region]:
                s = self._spot(key, points)
                if s:
                    spots.append((int(mr.x + s[0] * k), int(mr.y + s[1] * k)))
            t = pygame.time.get_ticks() / 200
            for s in dict.fromkeys(spots):
                ring = pygame.Surface((60, 60), pygame.SRCALPHA)
                pygame.draw.circle(ring, (*rpg.GOLD_LIGHT, 120), (30, 30), 16 + int(5 * (1 + math.sin(t))), 3)
                screen.blit(ring, ring.get_rect(center=s))
                rpg.corner_gem(screen, s[0], s[1], (232, 56, 56), 12)
        if not spots:
            plate = pygame.Rect(0, 0, 420, 90)
            plate.center = box.center
            rpg.gilded_frame(screen, plate, self.accent)
            rpg.gold_text(screen, "Area unknown", f["button"], *plate.center, align="center")
        prog = self.game.loader.area_data.get("STORY_PROGRESSION", {})
        names = list(dict.fromkeys((prog.get(k) or {}).get("route_name") or k.replace("_", " ").title() for r, k in self.areas if r == region))
        head, n = (region or "").title() + ": ", len(names)
        while n > 1 and f["label"].size(head + ", ".join(names[:n]) + " and more")[0] > panel.w - 60:
            n -= 1
        line = head + ", ".join(names[:n]) + (" and more" if n < len(names) else "") if names else "Not found in the wild."
        rpg.ink_text(screen, line, f["label"], panel.centerx, panel.bottom - 38, align="center")

    def _draw_forms(self, screen):
        f = self.game.assets.fonts
        W = self.game.width
        mon = self._mon(self.form_idx) if self.owned else None
        for i, x in enumerate((24, W // 2 + 7)):
            r = pygame.Rect(x, 124, W // 2 - 31, 424)
            rpg.gilded_frame(screen, r, self.accent)
            spot = r.inflate(-44, -44)
            stage(screen, spot, self.accent)
            pic = fit(mon[i], spot.w - 40, spot.h - 20) if mon else None
            if pic is not None:
                screen.blit(pic, pic.get_rect(center=spot.center))
            else:
                rpg.gold_text(screen, "?", f["big"], *spot.center, align="center", color=rpg.GOLD_DARK)
        strip = pygame.Rect(24, 562, W - 48, 138)
        rpg.gilded_frame(screen, strip, self.accent)
        label = self.forms[self.form_idx][3] if self.owned else "?????"
        rpg.gold_text(screen, label, f["button"], strip.x + 32, strip.centery - 14, color=rpg.GOLD_LIGHT)
        n = len(self.forms)
        rpg.ink_text(screen, f"{self.form_idx + 1} of {n} look{'s' * (n != 1)}" if self.owned else "Catch it to see its looks", f["label"],
                     strip.x + 32, strip.centery + 24, color=rpg.INK_DIM)
        if not self.owned:
            return
        shown = 7
        first = max(0, min(self.form_idx - shown // 2, n - shown))
        x = strip.right - 24 - min(n, shown) * 112
        for k in range(first, min(n, first + shown)):   # (every look you've found: tap one)
            r = pygame.Rect(x + (k - first) * 112, strip.y + 18, 102, 102)
            on = k == self.form_idx
            rpg.inset(screen, r, fill=theme.mix(self.accent, rpg.LEATHER, 0.4) if on else rpg.LEATHER_DARK, line=rpg.GOLD if on else rpg.GOLD_DARK)
            if on:
                pygame.draw.rect(screen, rpg.GOLD, r, 2, border_radius=6)
            pics = self._mon(k)
            if pics:
                key = ("thumb", k)
                if key not in self._form_mon:
                    th = pics[0]
                    z = min(90 / th.get_width(), 90 / th.get_height())
                    self._form_mon[key] = pygame.transform.smoothscale(th, (max(1, int(th.get_width() * z)), max(1, int(th.get_height() * z))))
                screen.blit(self._form_mon[key], self._form_mon[key].get_rect(center=r.center))
            self.hits[k] = r


SEARCH_ACCENT = (40, 130, 176)


class _Field(RpgButton):
    """A search setting: its name at the left, what it's set to at the right (words, a type's label or a shape)."""

    def __init__(self, rect, name, font, callback, state, value):
        super().__init__(rect, name, font, callback, accent=SEARCH_ACCENT)
        self.state, self.value = state, value

    def draw(self, surface):
        name, self.text = self.text, ""
        super().draw(surface)
        self.text = name
        r = self.rect
        rpg.ink_text(surface, name, self.font, r.x + 42, r.centery, color=rpg.INK_DIM)
        kind, v = self.value()
        if kind == "type":
            self.state.frame.type_label(surface, v, r.right - 118, r.centery - 17, 1.05)
        elif kind == "shape":
            pic = self.state.frame.part("icon_shapes", (0, v * 60, 60, 60), 0.8)
            if pic:
                surface.blit(pic, pic.get_rect(midright=(r.right - 40, r.centery)))
        else:
            rpg.gold_text(surface, v, self.font, r.right - 24, r.centery, align="right", color=rpg.INK_DIM if v == "Any" else rpg.GOLD_LIGHT)


class DexSearchState(GameState):
    """The search: tap a setting to change it; START shows what matches (seen ones)."""

    def __init__(self, game, dex):
        super().__init__(game)
        self.dex, self.frame = dex, dex.frame
        self.s = {k: list(v) if isinstance(v, list) else v for k, v in dex.search.items()} if dex.search else self.blank()
        f = game.assets.fonts
        x, y, w, h = 190, 156, 440, 60
        self.buttons = [_Field((x + (i % 2) * (w + 20), y + (i // 2) * (h + 14), w, h), name, f["label"], act, self, value)
                        for i, (name, act, value) in enumerate(self.fields())]
        self.buttons += [RpgButton((x + k * 306, 566, 288, 62), word, f["button"], act, accent=col)
                         for k, (word, act, col) in enumerate((("RESET", self.reset, (150, 112, 60)), ("START", self.begin, (60, 150, 70)),
                                                               ("CANCEL", self.cancel, (176, 60, 50))))]

    def start(self):
        for b in self.buttons:
            if b not in self.game.ui_manager.elements:
                self.game.ui_manager.add_element(b)

    @staticmethod
    def blank():
        return {"order": 0, "name": None, "type1": None, "type2": None, "color": None, "shape": None,
                "h": [0, len(HEIGHTS) - 1], "w": [0, len(WEIGHTS) - 1]}

    def _cycle(self, key, n):
        v = self.s[key]
        self.s[key] = 0 if v is None else (None if v + 1 >= n else v + 1)

    def fields(self):
        """(its name, what a tap does, how it's set now)"""
        def pick(key, names):
            return lambda: ("text", "Any" if self.s[key] is None else names[self.s[key]])

        def typ(key):
            return lambda: ("text", "Any") if self.s[key] is None else ("type", SEARCH_TYPES[self.s[key]])

        def span(key, vals, unit, end):
            def value():
                k = self.s[key][end]
                return "text", "Any" if end and k == len(vals) - 1 else f"{vals[k]:g} {unit}"
            return value
        return [("Order", lambda: self.s.__setitem__("order", (self.s["order"] + 1) % len(ORDERS)), lambda: ("text", ORDERS[self.s["order"]])),
                ("Name starts with", lambda: self._cycle("name", len(NAME_GROUPS)), pick("name", NAME_GROUPS)),
                ("Type", lambda: self._cycle("type1", len(SEARCH_TYPES)), typ("type1")),
                ("Second type", lambda: self._cycle("type2", len(SEARCH_TYPES)), typ("type2")),
                ("Colour", lambda: self._cycle("color", len(COLORS)), pick("color", COLORS)),
                ("Shape", lambda: self._cycle("shape", SHAPES), lambda: ("text", "Any") if self.s["shape"] is None else ("shape", self.s["shape"])),
                ("Height from", lambda: self._step_range("h", 0), span("h", HEIGHTS, "m", 0)),
                ("Height to", lambda: self._step_range("h", 1), span("h", HEIGHTS, "m", 1)),
                ("Weight from", lambda: self._step_range("w", 0), span("w", WEIGHTS, "kg", 0)),
                ("Weight to", lambda: self._step_range("w", 1), span("w", WEIGHTS, "kg", 1))]

    def _step_range(self, key, end):
        """Height or weight: the low end steps up (back to 0 past the top), the high end steps down."""
        lo, hi = self.s[key]
        n = len(HEIGHTS if key == "h" else WEIGHTS)
        if end == 0:
            lo = lo + 1 if lo + 1 < hi else 0
        else:
            hi = hi - 1 if hi - 1 > lo else n - 1
        self.s[key] = [lo, hi]

    def reset(self):
        self.s = self.blank()

    def begin(self):
        self.dex.search = dict(self.s)
        self.dex.index = self.dex.top = 0
        self.dex.refresh_dex()
        self.game.change_state(self.dex)

    def cancel(self):
        self.game.change_state(self.dex)

    def handle_events(self, events):
        for e in events:
            if e.type == pygame.MOUSEBUTTONDOWN and e.button == 3:
                self.cancel()
            elif e.type == pygame.KEYDOWN:
                if e.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE):
                    self.cancel()
                elif e.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                    self.begin()

    def update(self):
        pass

    def draw(self):
        screen, f = self.game.screen, self.game.assets.fonts
        rpg.leather_background(screen, SEARCH_ACCENT)
        rpg.ribbon(screen, self.game.width // 2, 24, "SEARCH THE POKéDEX", f["button"], SEARCH_ACCENT)
        rpg.gilded_frame(screen, pygame.Rect(150, 116, self.game.width - 300, 540), SEARCH_ACCENT)
        self.game.ui_manager.draw(screen)
