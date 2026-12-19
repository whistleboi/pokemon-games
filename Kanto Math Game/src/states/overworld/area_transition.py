"""Moving between areas, and what happens on the way: healing, autosave, the League, whiting out."""

import pygame
import os
from src.states.base import GameState
from src.utils import Utils
from src.ui.dialogue import ClassicDialogueBox
from src.ui.panels import CommandButton
from src.ui import theme
from src.config import BLACK


# Jordan: only LONG rides between two regions/sub-regions heal (ships, the Seagallop to and from
# Kanto, the Magnet Train, the Decolore ferry): "long_ride": true on the
# travel option. Island hops inside a region or sub-region are plain, decorative trips.
TRAVEL_HEAL_LINES = {
    "long_ride": ["Your Pokemon rested during the long trip.", "Your team is fully healed!"],
    "teleport": ["Your team is fully healed, as if you'd stopped at a Pokemon Center."],
}


CABIN_REST_LINES = ["You rest in the cabin with your Pokemon...", "Your team is fully healed!"]


def travel_heal(opt_data):
    """None, "long_ride" or "teleport" for a travel option (see TRAVEL_HEAL_LINES)."""
    if opt_data.get("long_ride"):
        return "long_ride"
    heal = opt_data.get("heal")
    return str(heal) if heal else None


def heal_team(game):
    """Full HP and no status for the whole party, like a Pokemon Center."""
    for p in game.story_manager.player_team:
        if p:
            p.heal_full()
    game.story_manager.story_flags.pop("pd_tera_orb_empty", None)   # (and Paldea's Tera Orb charged: Scarlet's Centers, G3 12-14)
    if getattr(game.assets, "heal_sfx", None):
        game.assets.heal_sfx.play()


RIDE_FRAMES = 150  # Orre's motorbike ride: about two and a half seconds
HOLD_MAX = 600     # (frames a seamless step waits on its next area at most: past that it goes on, the rest made on arrival)


def _ride_pictures():
    """The ride's pictures, from the Orre fan game (assets/graphics/tiles/orre): the strip of desert and the motorbike with Rui
    in its sidecar (the sheet's top row: four helmet colours side by side; the first is used). None if they are missing."""
    base = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))), "assets", "graphics", "tiles", "orre")
    try:
        return (pygame.image.load(os.path.join(base, "ride_desert.png")).convert(),
                pygame.image.load(os.path.join(base, "ride_bike.png")).convert_alpha())
    except Exception:
        return None


RIDE_SCENE_FRAMES = 180   # one leg of a ride scene, if its own "frames" doesn't say


def ride_scene(game, ride):
    """A ride scene shown on the way (Orange 5.7, 11-17: the blimp over the clouds, the parachute drop, Navel's cable car):
    a ride name from the area data's "RIDE_SCENES" or the scene itself, {"legs": [leg, ...]} (and "legs3d", the same ride
    on 3D stages where there's live 3D: src/world/oras_stage.py). A leg: "picture" (assets path,
    or a list of layers drawn in order), "sprite" (assets path), "from" / "to" (tiles of 16 pixels: the sprite stands on that
    tile, as a map's people do), "frames", "camera" ([x, y]: a fixed view; else the view follows the sprite). None when the
    ride is unknown or its pictures are missing: the trip goes on without it."""
    spec = (game.loader.area_data.get("RIDE_SCENES") or {}).get(ride) if isinstance(ride, str) else ride
    if not isinstance(spec, dict):
        return None
    base = game.assets.assets_dir
    legs = []
    use = spec.get("legs") or [spec]
    if spec.get("legs3d"):   # (Hoenn's rides over Omega Ruby's own 3D seas, where there's live 3D: src/world/oras_stage.py)
        from src.world import oras_stage
        if oras_stage.ride_ready(game, spec["legs3d"]):
            use = spec["legs3d"]
    try:
        for leg in use:
            if leg.get("stage3d"):   # (its sprite each way it can head: "%s" = u / d / l / r)
                imgs = {d: pygame.image.load(os.path.join(base, *(leg["sprite"] % d).split("/"))).convert_alpha() for d in "udlr"
                        if os.path.exists(os.path.join(base, *(leg["sprite"] % d).split("/")))}
                legs.append(dict(leg, imgs=imgs, img=next(iter(imgs.values())), frames=int(leg.get("frames") or RIDE_SCENE_FRAMES)))
                continue
            layers = leg["picture"] if isinstance(leg["picture"], list) else [leg["picture"]]
            pics = [pygame.image.load(os.path.join(base, *p.split("/"))).convert_alpha() for p in layers]
            pic = pygame.Surface(pics[0].get_size())
            for im in pics:
                pic.blit(im, (0, 0))
            legs.append(dict(leg, pic=pic, img=pygame.image.load(os.path.join(base, *leg["sprite"].split("/"))).convert_alpha(),
                             frames=int(leg.get("frames") or RIDE_SCENE_FRAMES)))
    except Exception:
        return None
    return legs or None


# [REF-0042: Area Transition Logic]
class AreaTransitionState(GameState):
    def __init__(self, game, next_area_key, initial_message=None, heal=None, ride=False):
        from src.states.overworld.route import PlayState
        super().__init__(game)
        self.next_area_key = next_area_key
        self.timer = 75
        from src.world import roamers as _roamers   # (Raikou and Entei move on as you arrive: Fly scatters them - HGSS, 12-13)
        _roamers.on_arrive(game.story_manager, next_area_key, flew=getattr(game, "fly_landing", None) == next_area_key)
        self.scene = ride_scene(game, ride) if ride and ride is not True else None   # (a ride scene: the blimp, the cable car...)
        self.ride = _ride_pictures() if ride is True else None  # (Orre's motorbike: across the desert on the way, as the fan game does)
        self.ride_t = 0
        if self.ride:
            self.timer = RIDE_FRAMES
        if self.scene:
            self.timer = sum(leg["frames"] for leg in self.scene)
        self.wait_for_dialogue = bool(initial_message)
        self.bg = None
        from src.world import mystery_dungeon   # (out of the Giant Volcano some other way, an Escape Rope or Fly: yourself again)
        if next_area_key != mystery_dungeon.AREA and mystery_dungeon.active(game.story_manager):
            mystery_dungeon.back_to_normal(game)

        if isinstance(self.game.current_state, PlayState):
            self.game.story_manager.balls_left = self.game.current_state.balls_left
            self.game.story_manager.current_streak = self.game.current_state.current_streak

        rect = Utils.get_full_dialogue_rect(self.game)
        msg = []
        if isinstance(initial_message, list):  # several lines (a new game's opening scene)
            msg += initial_message
        elif initial_message:
            msg.append(initial_message)
        if heal:  # the team that sets off is healed...
            heal_team(self.game)
        # Another region's party, PC and Bag; a first visit goes to that region's professor.
        self.next_area_key, travel_lines = self.game.story_manager.prepare_travel(next_area_key)
        msg += travel_lines
        # A walked region with its game's profile (src/vfx/area_changes.py, Jordan 11-24): no in-between screen; its
        # game's fade (or, over an edge, the quick crossfade), and the words this screen said said on the map on arrival.
        from src.vfx import area_changes
        self.quick = area_changes.quick(self.game, self.game.story_manager.current_area_key, self.next_area_key,
                                        initial_message, heal, ride, travel_lines)
        from src.world import seamless   # (12-18, the seamless Paldea trial: one step in the open world - no wipe, no screen)
        self.seamless = not (initial_message or heal or ride or travel_lines) and \
            seamless.crossing(self.game, self.game.story_manager.current_area_key, self.next_area_key)
        if self.seamless and not self.quick:
            self.quick = ("seamless", None, False)
        self._facing = getattr(self.game.current_state, "facing", None) if self.seamless else None   # (kept on the far side)
        self._hold_from, self._hold_n = None, 0   # (12-18, Jordan met screens running and riding: an area not in yet is held
        if self.seamless and not seamless.ready(self.game, self.next_area_key):   # for - the one you leave still drawn, the
            self._hold_from = self.game.current_state                             # next brought in flat out; never a wipe)
            seamless.STATS["held"] += 1
        self.game.__dict__.pop("area_leave", None)
        if self.quick:
            self.snapshot = self.game.screen.copy() if getattr(self.game, "screen", None) is not None else None
            _dest = self.game.loader.area_data.get("STORY_PROGRESSION", {}).get(self.next_area_key, {})
            _warn = _dest.get("enter_warning")   # (an area's own warning: Team Rocket in the well; the plain one isn't said)
            area_changes.arrival_lines(self.game, self.next_area_key, msg + ([_warn] if _warn and _dest.get("area_type") not in ["town", "city"] else []))
            self.timer, self.wait_for_dialogue = 1, False
            self.dialogue_box = ClassicDialogueBox(rect, [], self.game.assets.fonts["med"])
            self.dialogue_box.visible = False
            self.npc_sprite, self.npc_pos_x = None, -300
            kind, key, cave_from = self.quick
            if not self.seamless:
                area_changes.start(self.game, kind, key, snap=self.snapshot, cave_from=cave_from)
            return
        if travel_lines:
            self.wait_for_dialogue = True
        if heal:  # ...and so is the team you arrive with, if the trip switched to another region's party
            heal_team(self.game)
            msg += TRAVEL_HEAL_LINES.get(heal, TRAVEL_HEAL_LINES["long_ride"])
            self.wait_for_dialogue = True

        next_area_data = self.game.loader.area_data.get("STORY_PROGRESSION", {}).get(self.next_area_key, {})
        route_name = next_area_data.get("route_name", self.next_area_key.replace("_", " ").title())

        msg.append(
            self.game.assets.get_text("entering_area", area=route_name)
        )

        area_type = next_area_data.get("area_type", "wild_route")

        if area_type not in ["town", "city"]:
            warning = next_area_data.get("enter_warning", self.game.assets.get_text("area_warning"))
            msg.append(warning)

        self.dialogue_box = ClassicDialogueBox(rect, msg, self.game.assets.fonts["med"])
        self.npc_sprite = None
        self.npc_pos_x = -300

        if initial_message:
            is_oak = "Oak" in initial_message
            is_elm = "Elm" in initial_message

            if is_oak or is_elm:
                self.game.music.play("lab")
                bg_name = "pallet_city_lab.png" if is_oak else "new_bark_lab.png"
                kanto_dir = self.game.assets.kanto_backgrounds_dir
                johto_dir = os.path.join(os.path.dirname(kanto_dir), "johto")

                for d in [kanto_dir, johto_dir]:
                    path = os.path.join(d, bg_name)
                    if os.path.exists(path):
                        box_top = Utils.get_full_dialogue_rect(self.game).top
                        self.bg = pygame.transform.scale(pygame.image.load(path).convert(), (self.game.width, box_top))
                        break

                prof_name = "Oak" if is_oak else "Elm"
                self.dialogue_box.reset([f"{prof_name}: Excellent battle!", "You have great potential.", initial_message])

                sprite_name = "oak.png" if is_oak else "elm.png"
                sprite_path = os.path.join(self.game.assets.sprites_dir, "png", sprite_name)
                if os.path.exists(sprite_path):
                    img = pygame.image.load(sprite_path).convert_alpha()
                    h = int(self.game.height * 0.6)
                    w = int(img.get_width() * (h / img.get_height()))
                    self.npc_sprite = pygame.transform.scale(img, (w, h))

    def handle_events(self, events):
        if getattr(self, "quick", None):
            return
        for event in events:
            if (self.scene and self.dialogue_box.is_finished and self.ride_t > 20
                    and event.type in (pygame.KEYDOWN, pygame.MOUSEBUTTONDOWN)):
                self.timer = min(self.timer, 1)   # (a ride scene can be skipped once its words are read)
            self.dialogue_box.handle_event(event)

    def update(self):
        from src.states.overworld.route import PlayState
        from src.states.overworld.town import CityState
        if getattr(self, "_hold_from", None) is not None:   # (a seamless step held for its next area: seamless.hurry)
            from src.world import seamless
            self._hold_n += 1
            self.game._fade_left = 0   # (no crossfade: the same place, still)
            if not (seamless.hurry(self._hold_from, self.next_area_key, self._hold_n) or self._hold_n > HOLD_MAX):
                return
            from src.core import pace
            pace.rush(False)
            self._hold_from = None
        if not getattr(self, "quick", None):
            self.dialogue_box.update()
        if self.scene:
            self.ride_t += 1
        if self.npc_sprite:
            target_x = self.game.width // 2
            if not self.dialogue_box.is_finished:
                if self.npc_pos_x < target_x:
                    self.npc_pos_x += (target_x - self.npc_pos_x) * 0.05
            else:
                self.npc_pos_x += 40

        if self.wait_for_dialogue:
            if self.dialogue_box.is_finished:
                self.timer -= 1
        else:
            self.timer -= 1

        if self.timer <= 0:
            self.timer = 10**9  # only once
            # where you came from (a route dungeon starts you at that end: src/states/overworld/dungeon.py)
            self.game.story_manager.last_area_key = self.game.story_manager.current_area_key
            self.game.story_manager.current_area_key = self.next_area_key
            self.game.story_manager.enter_region(self.game.story_manager.get_current_region())

            pygame.event.clear()

            new_area_data = self.game.loader.area_data.get("STORY_PROGRESSION", {}).get(
                self.next_area_key, {}
            )
            area_type = new_area_data.get("area_type", "wild_route")

            self.game.seamless_step = bool(getattr(self, "seamless", False))   # (12-18, Jordan "cut pauses": no screen change -
            self.game.__dict__["_game_cam_carry"] = self.game.seamless_step
            if self.game.seamless_step:
                self.game.__dict__["_seam_at"] = __import__("time").perf_counter()   # (the guide's search kept small a while: guide_look)   # (the game camera eases on, not snapping: live3d._area_cam)
            from src.dungeon import core as _core                               # what can wait for one waits: area_memory, the save;
            _core.WILD_LATER = self.game.seamless_step                          # the wild Pokemon wander in after, one a frame)
            try:
                if area_type == "town":
                    self.game.states["city"] = CityState(self.game)
                    self.game.change_state(self.game.states["city"])
                else:
                    self.game.states["play"] = PlayState(self.game)
                    self.game.change_state(self.game.states["play"])
            finally:
                self.game.seamless_step = False
                _core.WILD_LATER = False
            if getattr(self, "seamless", False):
                self.game._fade_left = 0   # (the seamless trial: no crossfade either)
                self.game.hold_draw = True   # (the new place drawn from the next frame: the step's work and its first picture
                #                               - each up to a frame - not both in one; this frame shows the last again)
                if self._facing and hasattr(self.game.current_state, "facing"):
                    self.game.current_state.facing = self._facing   # (still walking the way you were)
            elif getattr(self, "quick", None) and getattr(self.game, "screen", None) is not None:
                self.game.screen.fill(BLACK)   # (the map you left isn't left showing round the new one's frame)
            if self.game.story_manager.autosave:
                if getattr(self, "seamless", False):   # (a seamless step: saved once you stand still, or at the next screen
                    self.game.save_owed = True         #  change - src/world/seamless.py tick; 12-18 "cut pauses")
                else:
                    autosave(self.game)
            # A trip: the Day Care counts towards an Egg, Eggs in the party towards hatching (11-03).
            from src.pokemon import breeding, pokerus
            pokerus.tick(self.game)   # (the party's Pokerus: cured once its days are up - 12-13)
            ready, news = breeding.on_travel(self.game)
            from src.world import pokeathlon_dome   # (the Apriblender mixes as you go: Johto 12-14)
            news = (news or []) + pokeathlon_dome.on_travel(self.game)
            if ready is not None:
                from src.states.systems import EvolutionState
                egg = self.game.story_manager.player_team[ready]
                self.game.change_state(EvolutionState(
                    self.game, egg, breeding.species_id(self.game, egg), ready, next_form=egg.form or "normal",
                    context="party", return_state=self.game.current_state))
            elif news:
                self.game.show_dialogue(news)

    def _draw_ride(self):
        """The motorbike crossing the desert: the ground scrolls past and the bike rides through, bouncing a little."""
        desert, bike = self.ride
        self.ride_t += 1
        top = self.dialogue_box.rect.top
        k = top / desert.get_height()
        if not hasattr(self, "_ride_ground"):
            self._ride_ground = pygame.transform.scale(desert, (int(desert.get_width() * k), top))
        g = self._ride_ground
        span = max(1, g.get_width() - self.game.width)
        off = int(span * min(1.0, self.ride_t / RIDE_FRAMES))
        self.game.screen.blit(g, (-off, 0))
        fw = bike.get_width() // 4
        frame = bike.subsurface((0, 0, fw, bike.get_height()))
        big = pygame.transform.scale(frame, (int(fw * k * 1.5), int(bike.get_height() * k * 1.5)))
        x = int(-big.get_width() + (self.game.width + big.get_width() * 2) * min(1.0, self.ride_t / RIDE_FRAMES))
        y = top // 2 - big.get_height() // 2 + (2 if (self.ride_t // 4) % 2 else 0)
        self.game.screen.blit(big, (x, y))

    def _draw_scene(self):
        """One frame of a ride scene: the leg playing now, its sprite moved from "from" to "to", the view on the sprite (or
        the leg's fixed "camera"), the picture scaled up so ten tiles fill the height above the words."""
        t = self.ride_t
        leg = self.scene[-1]
        for lg in self.scene:
            if t < lg["frames"]:
                leg = lg
                break
            t -= lg["frames"]
        f = min(1.0, t / max(1, leg["frames"]))
        if leg.get("stage3d"):   # (a 3D leg: drawn on its stage, the words below as ever)
            from src.world import oras_stage
            top = self.dialogue_box.rect.top
            img = oras_stage.draw_ride(self, leg, f, (self.game.width, top))
            self.game.screen.fill(BLACK)
            if img is not None:
                self.game.screen.blit(img, (0, 0))
            return
        (x0, y0), (x1, y1) = leg["from"], leg["to"]
        sx, sy = (x0 + (x1 - x0) * f) * 16 + 8, (y0 + (y1 - y0) * f) * 16 + 16
        top = self.dialogue_box.rect.top
        k = max(1.0, top / 160.0)
        vw, vh = min(leg["pic"].get_width(), int(self.game.width / k)), min(leg["pic"].get_height(), int(top / k))
        cx, cy = ((leg["camera"][0] * 16 + 8, leg["camera"][1] * 16 + 8) if leg.get("camera") else (sx, sy - leg["img"].get_height() / 2))
        vx = int(max(0, min(leg["pic"].get_width() - vw, cx - vw / 2)))
        vy = int(max(0, min(leg["pic"].get_height() - vh, cy - vh / 2)))
        view = leg["pic"].subsurface((vx, vy, vw, vh)).copy()
        img = leg["img"]
        view.blit(img, (int(sx - img.get_width() / 2) - vx, int(sy - img.get_height()) - vy))
        self.game.screen.fill(BLACK)
        out = pygame.transform.scale(view, (int(vw * k), int(vh * k)))
        self.game.screen.blit(out, ((self.game.width - out.get_width()) // 2, 0))

    def draw(self):
        if getattr(self, "_hold_from", None) is not None:   # (held for the next area: the picture of the step, standing
            if getattr(self, "snapshot", None) is not None:   #  still - drawn afresh each frame, the old place took the
                self.game.screen.blit(self.snapshot, (0, 0))   #  time the threads bringing the next one in need)
            else:
                self._hold_from.draw()
            return
        if getattr(self, "quick", None):   # (no screen of its own: the map you left, under its wipe)
            if self.snapshot is not None:
                self.game.screen.blit(self.snapshot, (0, 0))
            return
        if self.scene:
            self._draw_scene()
        elif self.ride:
            self._draw_ride()
        elif self.bg:
            self.game.screen.blit(self.bg, (0, 0))
        else:
            self.game.screen.fill(BLACK)
        if self.npc_sprite:
            rect = self.npc_sprite.get_rect(midbottom=(self.npc_pos_x, self.dialogue_box.rect.top))
            self.game.screen.blit(self.npc_sprite, rect)
        self.dialogue_box.draw(self.game.screen)


def _collapse_hud(state):
    """The side menus (PC, Bag, Badges, Save...) live behind one big MENU button that opens a
    grid of large tiles, instead of a column of small buttons."""
    state.menu_entries = state.hud_buttons
    for btn in state.menu_entries:  # off screen now: the keyboard highlight must skip them
        btn.nav_hidden = True

    def open_menu():
        if hasattr(state, "is_resuming"):
            state.is_resuming = True  # a route comes back to the same encounter
        from src.states.systems.home_menu import entries_for
        from src.states.systems.device_menu import menu_for   # (on the region's own device: Johto's Pokegear, 12-15)
        state.game.change_state(menu_for(state.game, state, entries_for(state)))

    state.hud_buttons = [CommandButton((20, 56, 170, 60), "MENU", state.game.assets.fonts["button"], open_menu,
                                       bg_color=theme.RUN, autosize=False)]


def evolve_ready_party(game, return_state):
    """Evolve a party Pokemon that is ready (e.g. it hit its level in a gym or town battle),
    then go on to return_state. Returns True if an evolution started."""
    from src.states.overworld.route import PlayState
    scan = PlayState.__new__(PlayState)  # only the party scan is needed, not a whole route
    scan.game = game
    scan._evo_return = return_state
    return scan._scan_list_for_evolution(game.story_manager.player_team, False, "party")


def is_league(gym_data):
    """A Pokemon League: Elite Four trainers and/or a Champion (every region's)."""
    gym_data = gym_data or {}
    leader = gym_data.get("leader") or {}
    return (leader.get("class") == "CHAMPION"
            or any(t.get("class") == "ELITE_FOUR" for t in gym_data.get("trainers", [])))


def reset_league_after_loss(game):
    """Losing at a Pokemon League sends you back to the start of the Elite Four, as in the games."""
    story = game.story_manager
    area = story.get_current_area_data()
    if is_league(area.get("gym")):
        story.story_flags[f"gym_progress_{story.current_area_key}"] = 0
        for k in [k for k in story.story_flags if k.startswith(f"league_won_{story.current_area_key}_")]:
            story.story_flags.pop(k, None)  # (the Elite Four's rooms walked: their doors shut again)


def autosave(game):
    """Save quietly (Options > AUTOSAVE); a failed write never stops the game."""
    try:
        game.update_save_data()
        game.data.save()
    except Exception as e:
        print(f"Autosave failed: {e}")


def white_out(game):
    """Whiting out: heal the team and wake up at the last Pokemon Center used in
    this region, or at home if you haven't used one yet."""
    from src.states.overworld.pokecenter import PokeCenterState
    from src.states.overworld.route import PlayState
    from src.states.overworld.town import CityState
    from src.world import mystery_dungeon
    story = game.story_manager
    if mystery_dungeon.active(story):  # (fainted as a Charmander in the Giant Volcano: you wake up in the Lab as yourself)
        mystery_dungeon.wake_in_lab(game, mystery_dungeon.LOST)
        return
    for p in story.player_team:
        p.heal_full()
        if hasattr(p, "revert_transform"):
            p.revert_transform()
    story.current_area_key, has_center = story.whiteout_destination()
    area = story.get_current_area_data()
    if area.get("area_type") == "town":
        game.skip_arrival_event = True  # no rival ambush the moment you wake up
        town = game.states["city"] = CityState(game)
    else:
        town = game.states["play"] = PlayState(game)
    if has_center:
        game.change_state(PokeCenterState(game, town, lines=[
            "You hurried back to the Pokémon Center, protecting your exhausted Pokémon.",
            "Nurse: We've healed your Pokémon after that tough battle.",
            "Please take care out there!",
        ]))
    else:
        game.change_state(town)
        game.show_dialogue([
            "You hurried home, protecting your exhausted Pokémon.",
            "Mom: Oh, you're back! You must have had a tough battle.",
            "I've looked after your Pokémon. They're full of energy again!",
        ])
