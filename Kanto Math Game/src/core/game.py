# [REF-0001: System Imports]
import pygame
import os
import json
import sys

# [FIX] Import config to trigger pygame.init()
import src.config
from src.config import FPS, MUSIC_ENDED_EVENT, LOGICAL_W, LOGICAL_H

# [FIX] Import necessary modules
from src.utils import Utils
from src.core.assets import AssetManager
from src.core import pace
from src.core.data import DataManager
from src.core.math_engine import MathEngine
from src.core.music import MusicManager
from src.core.android import AndroidInput, is_android as _is_android
from src.core.pad import Pad
from src.ui.keyboard import KeyboardNav
from src.world.story import StoryManager
from src.pokemon.loader import PokemonLoader
from src.ui.manager import UIManager
from src.ui.dialogue import ClassicDialogueBox
from src.states.menus import MainMenuState, CharacterSelectionState
from src.states.overworld import PlayState, CityState


# [REF-0043: Main Game Class]

OVERLAYS = ["hoenn_oras.json"]   # (additions laid over a region's area data when it loads: dev tools write them)


def _apply_overlays(assets_dir, area_data):
    """An overlay file {"AREAS": {area: {"set_teams": {trainer name: {"team", "levels"}}, "add_trainers": [pool entries],
    "set_event_battles": {an option's text: {"team", "levels"}} (a story battle's team: a Gym's trainers),
    "route_menu": [options], "explore_options": [options]}}}: Hoenn's ORAS trainers, canon teams and items
    (kanto_handoff/hoenn_rom_tools/oras_fill.py), kept apart from the hand-kept area data."""
    prog = area_data.get("STORY_PROGRESSION") or {}
    for name in OVERLAYS:
        path = os.path.join(assets_dir, "data", name)
        if not os.path.exists(path):
            continue
        with open(path, encoding="utf-8") as f:
            ov = json.load(f)
        for key, o in (ov.get("AREAS") or {}).items():
            a = prog.get(key)
            if not isinstance(a, dict):
                continue
            pool = a.setdefault("trainer_pool", [])
            gym = a.get("gym") or {}
            everyone = pool + (gym.get("trainers") or []) + ([gym["leader"]] if gym.get("leader") else [])
            for tname, t in (o.get("set_teams") or {}).items():
                for e in everyone:
                    if e.get("name") == tname:
                        e["team"], e["levels"] = list(t["team"]), list(t["levels"])
                        e.pop("movesets", None)
                        e.pop("team_by_version", None)
            pool[:0] = list(o.get("add_trainers") or [])   # (before the area's own: a gauntlet's boss stays its last: the S.S. Tidal)
            for k in ("route_menu", "explore_options"):   # (a story battle's own team: a Gym's trainers, ORAS's canon one)
                for x in a.get(k) or []:
                    t = (o.get("set_event_battles") or {}).get(x.get("text")) if isinstance(x, dict) else None
                    b = ((x.get("event") or {}).get("battle") if isinstance(x.get("event"), dict) else None) if t else None
                    if b is not None:
                        b["team"], b["levels"] = list(t["team"]), list(t["levels"])
                        b.pop("movesets", None)
                        b.pop("team_by_version", None)
            for k in ("route_menu", "explore_options"):
                if o.get(k):
                    a.setdefault(k, [])
                    a[k] = [x for x in a[k] if not (isinstance(x, dict) and x.get("oras"))] + list(o[k])

class Game:
    def __init__(self):
        # One fixed canvas on every device: the game always lays out at 1280x720 and SDL scales
        # it to the window (letterboxed, taps mapped back). Every screen looks the same on any
        # monitor or tablet, and the window can be resized freely.
        self.width, self.height = LOGICAL_W, LOGICAL_H

        # Platform Detection
        self.is_pc = (sys.platform in ["win32", "linux", "darwin"]) and not _is_android()
        os.environ.setdefault("SDL_RENDER_SCALE_QUALITY", "1")  # smooth scaling, not blocky
        # Fullscreen everywhere (Jordan). On a PC, F11 switches between fullscreen and a window.
        mode = pygame.SCALED | pygame.FULLSCREEN
        try:
            self.screen = pygame.display.set_mode((self.width, self.height), mode)
        except pygame.error:  # no renderer (headless tests): a plain window of the same size
            self.screen = pygame.display.set_mode((self.width, self.height))

        self.assets = AssetManager(self.width, self.height)
        from src.ui.widgets import Button
        Button.sounds = {k: v for k, v in self.assets.ui_sfx.items() if v}
        self.data = DataManager(self.assets.base_dir)
        self.math = MathEngine(
            Utils.find_json_file(os.path.join(self.assets.assets_dir, "data"), "math_levels.json")
        )
        self.story_manager = StoryManager()
        self.android = AndroidInput(self)  # phone typing, the Back button, leaving the app (src/core/android.py)
        from src.ui import theme as _theme
        _theme.GAME = self  # (the text box names the region's PC)
        self.story_manager.game = self
        self.debug_mode = False
        self.player_name = "TRAINER"
        self.player_character = "red"
        self.rival_character = "blue"
        self.preloaded_starter_data = []
        # battle intros (src/vfx/transitions.py); off headless, where checks step straight into battles
        self.battle_transitions = os.environ.get("SDL_VIDEODRIVER") != "dummy"

        # === ROBUST JSON LOADING ===
        data_files = {
            "names": "pokemon_names.json",
            "movesets": "pokemon_movesets.json",
            "evolutions": "pokemon_evolutions.json",
            "area_data": "pokemon_area_data.json",
            "johto": "johto_area_data.json",
            "hoenn": "hoenn_area_data.json",
            "sinnoh": "sinnoh_area_data.json",
            "unova": "unova_area_data.json",
            "kalos": "kalos_area_data.json",
            "alola": "alola_area_data.json",
            "hisui": "hisui_area_data.json",   # (Hisui, Legends: Arceus: its own region from 12-01; REGION_START "hidden" until the pilot plays)
            "galar": "galar_area_data.json",
            "paldea": "paldea_area_data.json",
            "orange": "orange_area_data.json",
            "sevii": "sevii_area_data.json",
            "decolore": "decolore_area_data.json",
            "sinjoh": "sinjoh_area_data.json",
            "orre": "orre_area_data.json",
            "dlc": "dlc_area_data.json",
            "journeys": "journeys_area_data.json",   # (the Journal's missions that cross regions; each names its own region, J9 11-24)
        }

        loaded_evolutions = {}
        loaded_area_data = {}

        print("\n=== JSON LOADING ===")
        for key, base_name in data_files.items():
            path = Utils.find_json_file(os.path.join(self.assets.assets_dir, "data"), base_name)
            if path:
                try:
                    with open(path, "r", encoding="utf-8-sig") as f:
                        data = json.load(f)
                    if key == "names":
                        self.assets.pokemon_names = data
                    elif key == "movesets":
                        self.assets.movesets = data
                        # Fallback: if names still missing, use movesets names
                        if not self.assets.pokemon_names:
                            self.assets.pokemon_names = {k: v.get("name", f"#{k}") for k, v in data.items()}
                    elif key == "evolutions":
                        loaded_evolutions = data
                    elif key == "area_data":
                        loaded_area_data = data
                        self.boss_warnings = data.get(
                            "BOSS_WARNINGS", {}
                        )
                        self.assets.game_text = data.get("GAME_TEXT", {})
                    else:
                        # [UPDATE] Generic Regional Data Merging (Johto, Hoenn, etc.)
                        if "STORY_PROGRESSION" in data:
                            if "STORY_PROGRESSION" not in loaded_area_data:
                                loaded_area_data["STORY_PROGRESSION"] = {}
                            loaded_area_data["STORY_PROGRESSION"].update(data["STORY_PROGRESSION"])
                        # Each mission belongs to the region whose file it came from.
                        file_region = os.path.basename(path).split("_area_data")[0].upper()
                        for m in data.get("JOURNAL_MISSIONS", []) or []:
                            m.setdefault("region", file_region)
                        for k, v in data.items():
                            if k == "STORY_PROGRESSION":
                                continue
                            
                            # Merge Dictionaries (GAME_TEXT, FORM_MAP, TYPE_CHART)
                            if isinstance(v, dict) and k in loaded_area_data and isinstance(loaded_area_data[k], dict):
                                loaded_area_data[k].update(v)
                            # Concatenate Lists (JOURNAL_MISSIONS)
                            elif isinstance(v, list) and k in loaded_area_data and isinstance(loaded_area_data[k], list):
                                loaded_area_data[k].extend(v)
                            else:
                                loaded_area_data[k] = v

                    print(f"✓ Loaded {os.path.basename(path)}")
                except Exception as e:
                    print(f"✗ Parse error on {os.path.basename(path)}: {e}")

        _apply_overlays(self.assets.assets_dir, loaded_area_data)

        # Kanto's missions live in its GAME_CONFIG; put them in the journal list too.
        kanto_missions = loaded_area_data.get("GAME_CONFIG", {}).get("JOURNAL_MISSIONS", [])
        for m in kanto_missions:
            m.setdefault("region", "KANTO")
        known = {m.get("id") for m in loaded_area_data.get("JOURNAL_MISSIONS", [])}
        loaded_area_data["JOURNAL_MISSIONS"] = (
            [m for m in kanto_missions if m.get("id") not in known]
            + loaded_area_data.get("JOURNAL_MISSIONS", []))

        print("=== JSON LOADING COMPLETE ===\n")

        self.loader = PokemonLoader(self)
        if loaded_evolutions:
            self.loader.evolution_map = loaded_evolutions
        self.loader.load_level_data(self.assets.assets_dir)

        if loaded_area_data:
            self.loader.area_data = loaded_area_data
            # [FIX] Ensure the AssetManager text dictionary is pointed to the final merged result.
            # This ensures Johto keys like 'johto_mom_home' are actually accessible.
            if "GAME_TEXT" in loaded_area_data:
                self.assets.game_text = loaded_area_data["GAME_TEXT"]

        self.loader.start()

        self.name_to_id = {}
        for pid in range(1, 1026):
            try:
                data = self.loader.fetch_specific(pid)
                self.name_to_id[data["name"].upper()] = pid
            except:
                continue
        # Names like "WORMADAM-PLANT" also answer to their base name ("WORMADAM"),
        # which is how the evolution map refers to them.
        for name, pid in sorted(self.name_to_id.items(), key=lambda kv: kv[1]):
            if "-" in name:
                self.name_to_id.setdefault(name.split("-", 1)[0], pid)

        self.ui_manager = UIManager()
        self.clock = pygame.time.Clock()
        self.current_song_index = 0
        self.event_handlers = []
        self.states = {
            "play": PlayState(self),
        }
        self.ui_manager.elements.clear()

        self.current_state = MainMenuState(self)

        self.current_state.start()

        self.keyboard = KeyboardNav(self)
        self.pad = Pad(self)   # a Switch Pro Controller, Joy-Cons... (src/core/pad.py)
        self.music = MusicManager(self)
        self.music.for_state(self.current_state)

    def show_dialogue(self, lines, callback=None):
        """One-line way to show a golden text box anywhere"""
        box_rect = pygame.Rect(40, self.height - 200, self.width - 80, 160)
        box = ClassicDialogueBox(box_rect, lines, self.assets.fonts["med"], callback, auto_hide=True)
        # Nothing else updates this box, so it types itself out as it's drawn (the Bag's "grew to
        # Lv 12!" and "can't grow past the cap" messages used to stay blank).
        box.self_update = True
        self.ui_manager.add_element(box)
        return box



    def start_new_game(self):
        self.data.wipe_data()
        self.story_manager = StoryManager()
        self.story_manager.game = self

        config = self.loader.area_data.get("GAME_CONFIG", {})
        self.story_manager.initialize_new_game(config)
        from src.world import gym_swaps   # (a new game: every area's own Gym again)
        gym_swaps.apply(self)
        from src.core import settings
        settings.apply(self)
        
        self.change_state(CharacterSelectionState(self))

    def update_save_data(self):
        # The route keeps its own ball count; saving from a menu on top of it must use it too.
        route = self.current_state if isinstance(self.current_state, PlayState) else None
        prev = getattr(self.current_state, "previous_state", None)
        if route is None and isinstance(prev, PlayState):
            route = prev
        if route is not None:
            self.story_manager.balls_left = route.balls_left
            self.story_manager.current_streak = route.current_streak
            
        self.data.data["story"] = self.story_manager.serialize()
        self.data.data["story"]["player_name"] = self.player_name
        self.data.data["story"]["player_char"] = self.player_character
        self.data.data["story"]["rival_char"] = self.rival_character
        spot = getattr(self, "last_spot", None)   # (where you stand on a walked map: town, room, route or floor; Jordan 11-20)
        if spot and spot.get("area") == self.story_manager.current_area_key:
            self.data.data["story"]["spot"] = dict(spot)
        else:
            self.data.data["story"].pop("spot", None)

    def load_game_data(self):
        story_data = self.data.data.get("story")
        if not story_data:
            return False

        self.player_name = story_data.get("player_name", "TRAINER")
        self.player_character = story_data.get("player_char", "red")
        self.rival_character = story_data.get("rival_char", "blue")
        self.rival_name = story_data.get("rival_name", "???")
        self.rival_true_name = story_data.get("rival_true_name", "BLUE")

        self.story_manager = StoryManager()
        self.story_manager.game = self
        self.story_manager.deserialize(story_data, self.loader)
        from src.world import gym_swaps   # (an area whose Gym changes with the story: Orre's Realgam, Evice's run -> the League)
        gym_swaps.apply(self)
        from src.core import settings
        settings.apply(self)
        prog = self.loader.area_data.get("STORY_PROGRESSION", {})
        # (12-10) A save standing in a key its region retired (Paldea's menu-era GLASEADO_MOUNTAIN...) wakes on the walked
        # map that replaced it, at that map's arrival: each region's area data lists its own in AREA_MOVED {old: new}.
        moved = {k: v for k, v in self.loader.area_data.get("AREA_MOVED", {}).items() if not k.startswith("_")}
        _fl = self.story_manager.story_flags   # (the places it had been to count as the walked maps: Fly, the Town Map)
        for _old, _new in moved.items():
            if _fl.get("visited_" + _old):
                _fl.setdefault("visited_" + _new, True)
        if self.story_manager.current_area_key in moved:
            self.story_manager.current_area_key = moved[self.story_manager.current_area_key]
            story_data = dict(story_data, spot=None)
        if self.story_manager.current_area_key not in prog:  # unknown area: back to the region's start
            self.story_manager.current_area_key = self.story_manager.get_region_start().get("start_area", "PALLET_TOWN")

        area_key = self.story_manager.current_area_key
        area_info = self.loader.area_data.get("STORY_PROGRESSION", {}).get(area_key, {})
        self._restore_spot(story_data.get("spot"), area_key)
        if area_info.get("area_type") == "town":
            self.states["city"] = CityState(self)
            self.change_state(self.states["city"])
        else:
            self.states["play"] = PlayState(self)
            self.change_state(self.states["play"])
        return True

    def _restore_spot(self, spot, area_key):
        """Back where you saved: on a town's map or in one of its rooms (walk_town), or on a route's or a cave's floor
        (dungeon: arrive_floor). A spot for another place, or none (an older save), leaves the usual arrival."""
        self.walk_town_pos = self.walk_town_room = self.arrive_floor = None
        self.last_spot = None
        if not isinstance(spot, dict) or spot.get("area") != area_key:
            return
        x, y = int(spot.get("x", 0)), int(spot.get("y", 0))
        face = tuple(spot.get("face") or (0, 1))
        if spot.get("kind") == "town":
            self.walk_town_pos = (area_key, (x, y), face)
            self.walk_town_room = (area_key, spot["room"]) if spot.get("room") else None
        elif spot.get("kind") == "map":
            self.arrive_floor = (area_key, int(spot.get("floor", 0)), [x, y])
        self.spot_loaded = area_key   # (a loaded save's spot: where the map has changed under it, the nearest ground; 12-15)
        self.last_spot = dict(spot)

    FADE_FRAMES = 6  # ~0.25 s crossfade between screens

    def change_state(self, new_state):
        from src.pokemon.mechanics import TypeAdvantage   # (an Inverse Battle turns the type chart over while it's on: X's
        _b = getattr(new_state, "battle_options", None)   #  Route 18 house, Batch 15; a transition or intro keeps it off)
        TypeAdvantage.inverse = bool(isinstance(_b, dict) and _b.get("inverse"))
        from src.vfx import transitions
        if transitions.wants_transition(self, new_state):  # a battle intro first (src/vfx/transitions.py)
            new_state = transitions.BattleTransitionState(self, new_state)
        from src.vfx import menu_screens   # (the MENU and its screens as this region's game opens and closes them)
        old_state = getattr(self, "current_state", None)
        has_screen = getattr(self, "screen", None) is not None
        menu_how = menu_screens.decide(self, old_state, new_state) if has_screen and old_state is not None else None
        menu_snap = self.screen.copy() if isinstance(menu_how, tuple) else None
        if menu_how is not None:
            self._fade_left = 0
        elif has_screen and old_state is not None \
                and getattr(self, "area_wipe", None) is None:   # (a door's or an area's own wipe is playing: src/vfx/area_changes.py)
            self._fade_from = self.screen.copy()
            self._fade_left = self.FADE_FRAMES
        self.ui_manager.elements.clear()
        self.event_handlers.clear()
        pygame.event.clear()
        self.state_changed_at = pygame.time.get_ticks()
        self.current_state = new_state
        if hasattr(self, "music"):
            self.music.for_state(new_state)
        if menu_snap is not None:
            menu_screens.start(self, menu_how, menu_snap, old_state, new_state)
        self.current_state.start()
        try:   # (12-14: arriving in another area lets go of the last one's map - src/core/area_memory.py)
            from src.core import area_memory
            area_memory.left(self, old_state, self.current_state)
        except Exception:
            pass
        if not getattr(self, "seamless_step", False):   # (12-18: the Journal's table of places in parts, read at a screen change)
            try:
                from src.world import guide
                guide.preload(self)
            except Exception:
                pass
        if getattr(self, "save_owed", False) and not getattr(self, "seamless_step", False):   # (12-18: a seamless step's autosave,
            self.save_owed = False                                                            #  kept for the next screen change)
            from src.states.overworld.area_transition import autosave
            autosave(self)
        if hasattr(new_state, "ui_elements"):
            self.ui_manager.elements = new_state.ui_elements

    HANG_SECONDS = 10  # a frame stuck this long: where it is goes to crash.log (a freeze leaves no error of its own)

    def _arm_hang_watch(self):
        """Re-armed every frame: if the next one never finishes, every thread's stack is written to crash.log."""
        import faulthandler
        try:
            if getattr(self, "_hang_log", None) is None:
                self._hang_log = open(os.path.join(self.assets.base_dir, "crash.log"), "a", encoding="utf-8")
            faulthandler.dump_traceback_later(self.HANG_SECONDS, repeat=False, file=self._hang_log)
        except (OSError, AttributeError, ValueError, RuntimeError):
            pass

    def run(self):
        while True:
            self._arm_hang_watch()
            if not pygame.display.get_active():
                # Minimized: keep answering the window's events (Windows marks a window that
                # stops reading them as "Not Responding" and offers to close it), but skip drawing.
                for event in self.pad.filter(self.android.filter(pygame.event.get())):  # (it notices coming back)
                    if event.type == pygame.QUIT:
                        pygame.quit()
                        sys.exit()
                self.pad.let_go()
                pygame.time.wait(100)
                continue
            pace.busy(True)   # (threads working ahead wait while a frame is worked out: src/core/pace.py, 12-18)
            try:
                self._frame()
            except SystemExit:
                raise
            except Exception:
                self._recover_from_error()
            try:
                pygame.display.flip()
            except pygame.error:  # the screen can be lost for a moment while the window comes back
                pass
            pace.busy(False)
            self.clock.tick(FPS * self.speed())
            story = getattr(self, "story_manager", None)
            if story is not None:  # time played (the Trainer Card on the save screen)
                story.play_seconds = getattr(story, "play_seconds", 0) + self.clock.get_time() / 1000

    # Timed games keep the normal pace at 2x (their speeds are worked out per frame at FPS).
    NORMAL_SPEED_STATES = ("SlotsState", "VoltorbFlipState", "BlackjackState", "PokeMathInfiniteState")

    def speed(self):
        """Options > SPEED: 2 runs the game at twice the frames a second (everything moves twice
        as fast), except the minigames and the Game Corner's machines."""
        story = getattr(self, "story_manager", None)
        if getattr(story, "game_speed", 1) != 2:
            return 1
        state = getattr(self, "current_state", None)
        from src.minigames.base import Minigame
        if isinstance(state, Minigame) or type(state).__name__ in self.NORMAL_SPEED_STATES:
            return 1
        return 2

    def toggle_fullscreen(self):
        """F11 on a PC: fullscreen <-> a window."""
        try:
            pygame.display.toggle_fullscreen()
        except pygame.error:
            pass

    def _recover_from_error(self):
        """Safety net: an unexpected error writes crash.log and returns to the current town or
        route instead of closing the game. Errors that keep repeating still stop it."""
        import time
        import traceback
        now = time.time()
        recent = [t for t in getattr(self, "_error_times", []) if now - t < 10] + [now]
        self._error_times = recent
        try:
            with open(os.path.join(self.assets.base_dir, "crash.log"), "a", encoding="utf-8") as f:
                f.write(f"\n=== {time.ctime(now)} in {type(self.current_state).__name__} ===\n")
                f.write(traceback.format_exc())
        except OSError:
            pass
        traceback.print_exc()
        if len(recent) >= 3:
            raise  # the same thing keeps going wrong: don't loop forever
        story = self.story_manager
        area = self.loader.area_data.get("STORY_PROGRESSION", {}).get(story.current_area_key, {})
        try:
            safe = CityState(self) if area.get("area_type") == "town" else PlayState(self)
            self.change_state(safe)
            self.show_dialogue(["Oops! Something went wrong, so we came back here.",
                                "Your progress is safe."])
        except Exception:
            self.change_state(MainMenuState(self))

    def _frame(self):
        """One frame: input, update, draw (run() wraps it in the safety net)."""
        from src.world import think
        think.frame_begun()
        events = self.pad.filter(self.android.filter(pygame.event.get()))  # a controller's presses as keys and taps; on a phone: typing, Back, leaving the app
        wipe = getattr(self, "area_wipe", None)   # (a door's or an area's wipe: no one moves till the new place shows)
        if wipe is not None:
            events = [e for e in events if e.type not in (pygame.KEYDOWN, pygame.MOUSEBUTTONDOWN, getattr(pygame, "FINGERDOWN", -1))]
        fly = getattr(self, "fly_arrival", None)   # (Fly's landing over the new map: src/states/systems/fly_scene.py)
        if fly is not None:
            events = fly.events(events)
        # Arrow keys / Enter / Esc drive the on-screen buttons (see src/ui/keyboard.py).
        events = [e for e in events if not self.keyboard.handle(e)]
        # Capture current state to detect changes mid-loop
        frame_start_state = self.current_state

        for event in events:
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN and event.key == pygame.K_F3:
                self.debug_mode = not self.debug_mode
            if event.type == pygame.KEYDOWN and event.key == pygame.K_F11 and self.is_pc:
                self.toggle_fullscreen()
            if event.type == MUSIC_ENDED_EVENT:
                self.music.on_track_end()
            for handler in self.event_handlers:
                handler(event)

            # Ghost Click Prevention:
            # If state changed during event processing (e.g. button click),
            # abort processing remaining events for the old state.
            if self.current_state != frame_start_state:
                break

        # Taps right after a screen change are ignored (a double-tap must not press a
        # button on the new screen), and each tap is routed on its own.
        if pygame.time.get_ticks() - getattr(self, "state_changed_at", -10**6) < 150:
            events = [e for e in events if e.type not in (pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP)]
        if getattr(self, "coop_host", None):  # (the host's WATCH button)
            from src.coop import world as coop_world
            events = coop_world.handle_events(self, events)
        if self.current_state is frame_start_state:
            remaining = self.ui_manager.unconsumed(
                events, lambda: self.current_state is not frame_start_state)
            if remaining and self.current_state is frame_start_state:
                self.current_state.handle_events(remaining)
        fly = getattr(self, "fly_arrival", None)
        if (wipe is None or not wipe.holding()) and not (fly is not None and fly.holding()):   # (the old place fading out: everything waits)
            self.current_state.update()
        if getattr(self, "coop_host", None) and not getattr(self.current_state, "coop_ticks", False):
            from src.coop import world as coop_world
            coop_world.tick(self)
        if getattr(self, "rt_mega", None):  # a real-time Mega's minute, and its Key Stone's cooldown
            from src.pokemon import mega_clock
            mega_clock.tick(self)
        if hasattr(self, "music"):
            self.music.update()  # a fanfare that ended lets the music carry on
        if not self.__dict__.pop("hold_draw", False):   # (a seamless step: the new place shows from the next frame - area_transition)
            fly = getattr(self, "fly_arrival", None)   # (set down over the new map: it draws the map itself)
            if fly is None or not fly.draw():
                self.current_state.draw()
        think.frame_over()   # (no search at work: its hold on the garbage collector ends)
        from src.ui import challenge_clock   # (a facility's clock on the map: FireRed's Trainer Tower, 11-23)
        challenge_clock.draw(self)
        if getattr(self, "coop_host", None) and not (getattr(self, "fly_arrival", None) is not None and self.fly_arrival.holding()):
            from src.coop import world as coop_world
            coop_world.draw(self)
        self.keyboard.draw(self.screen)
        self.pad.draw(self.screen)
        if getattr(self, "_fade_left", 0) > 0 and self._fade_from is not None:
            self._fade_from.set_alpha(int(255 * self._fade_left / self.FADE_FRAMES))
            self.screen.blit(self._fade_from, (0, 0))
            self._fade_left -= 1
        if getattr(self, "area_wipe", None) is not None:
            from src.vfx import area_changes
            area_changes.draw(self)


# [REF-0059: Main Execution]
if __name__ == "__main__":
    Game().run()
