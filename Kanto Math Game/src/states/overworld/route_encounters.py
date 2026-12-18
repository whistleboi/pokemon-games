"""The route screen's battles: wild, trainer, roaming, boss and Max Raid encounters, and evolutions."""

import pygame
import random
import os
import datetime
from src.utils import Utils
from src.world import seasons
from src.world import black_fog
from src.pokemon import catching
from src.world import levels
from src.pokemon import evolution
from src.world import regional_forms
from src.pokemon import forms
from src.pokemon.data import Pokemon
from src.vfx.particles import ShinyBurst, IdleSparkle
from src.config import FPS
from src.states.overworld.common import (
    _cast_trainer, _fill_names, _region_starter_id, _resolve_lines, _story_team, _trainer_sprite
)



def _story_badges(game):
    """How far the region's story is: its badges (8 once you're its Champion)."""
    story = game.story_manager
    region = story.get_current_region()
    return 8 if story.is_region_champion(region) else len(story.badges.get(region, []))

class RouteEncounters:
    """Part of PlayState (route.py): its battles."""

    def check_roaming_encounter(self):
        """A menu-style route (the walked routes have theirs among the wild Pokemon: dungeon._make_wild): the roamer on
        this route, now and then (src/world/roamers.py: Raikou and Entei, HGSS)."""
        if self.area_data.get("area_type") != "wild_route":
            return False
        from src.world import roamers as _roamers
        pokemon = _roamers.roll(self.game, self.game.story_manager.current_area_key, random)
        if pokemon is None:
            return False
        from src.states.battle import WildBattleState
        # The battle catches into this route (not an older one left in game.states).
        self.game.states["play"] = self
        battle_state = WildBattleState(self.game, pokemon, self.game.story_manager.current_area_key)
        battle_state.play_state_data = {
            "balls_left": self.balls_left, "current_streak": self.current_streak,
            "rounds_completed": self.rounds_completed, "pending_wild_encounters": 0,
            "initial_round_active": False}
        self.game.change_state(battle_state)
        return True

    def _starter_return(self):
        """After the starter battle (Hoenn's Poochyena), straight back to the professor's town,
        where his thanks play on arrival (starter_event "return_to", until "return_until")."""
        from src.states.overworld.area_transition import AreaTransitionState
        ev = self.area_data.get("starter_event") or {}
        story = self.game.story_manager
        boss_flag = (ev.get("boss") or {}).get("victory_flag")
        if (ev.get("return_to") and boss_flag and story.story_flags.get(boss_flag)
                and not story.story_flags.get(ev.get("return_until"))):
            self.game.change_state(AreaTransitionState(self.game, ev["return_to"]))
            return True
        return False

    def route_starter_event(self):
        """A starter chosen on a route (REGION_START "starter_area"; Hoenn's Route 101): the
        professor calls for help, the player picks a partner from his bag, then fights the wild
        Pokemon chasing him ("starter_event": lines, boss). Returns True when it took over."""
        ev = self.area_data.get("starter_event")
        story = self.game.story_manager
        region = story.get_current_region()
        if not ev or story.starter_on_route(region) != story.current_area_key:
            return False
        if ev.get("scene_flag") and not story.story_flags.get(ev["scene_flag"]) and hasattr(self, "run"):
            return False   # (the map's own scene plays first - ORAS's Birch chased round the grass, G11 - then this)
        if not story.story_flags.get(f"received_starter_{region.lower()}"):
            from src.states.menus import StarterSelectionState
            cfg = story.get_region_start(region)
            self.is_progression_paused = True
            self.hide_menu_buttons()
            self.show_dialogue(_resolve_lines(self.game, ev.get("lines") or ["..."]), callback=lambda: (
                self.game.change_state(StarterSelectionState(
                    self.game, starter_ids=cfg.get("starters"), region=region, on_route=True))))
            return True
        boss = ev.get("boss") or {}
        if boss and not story.story_flags.get(boss.get("victory_flag")):
            self.action_challenge_boss(dict(boss))
            return True
        return False

    def trigger_scripted_on_enter_battle(self, on_enter):
        """Helper to handle the complex on_enter battle setup logic. A story battle on arrival
        (Bianca on Unova's Route 2) isn't one of the route's own rounds (Jordan, 10-29: leaving
        before the route is explored brings an ambush or a reason)."""

        trainer_info = _cast_trainer(self.game, dict(on_enter["trainer"]))
        team_ids = trainer_info.get("team", [])
        if team_ids and isinstance(team_ids, list) and len(team_ids) > 0 and isinstance(team_ids[0], list):
            trainer_info["team"] = random.choice(team_ids)
        opponent_team = _story_team(self.game, self.game.story_manager.current_area_key, trainer_info)

        from src.states.battle import TrainerBattleState, TrainerIntroState
        from src.states.battle_double import battle_options
        trainer_sprite = _trainer_sprite(self.game, trainer_info.get("sprite"))  # rival art too
        dlg = trainer_info.get("dialogue") or {}
        battle_state = TrainerBattleState(
            self.game, opponent_team, trainer_sprite=trainer_sprite,
            trainer_class=trainer_info["class"], trainer_name=_fill_names(self.game, trainer_info.get("name")),
            victory_flag=on_enter.get("flag_check"),
            is_boss_battle=trainer_info.get("is_boss_battle", False),
            rewards=dict(trainer_info["rewards"]) if trainer_info.get("rewards") else None,
            custom_dialogue={k: _resolve_lines(self.game, v) for k, v in dlg.items() if k != "intro"} or None,
            options=battle_options(trainer_info),
        )
        intro_text = on_enter.get("dialogue_override") or (
            _resolve_lines(self.game, dlg["intro"]) if dlg.get("intro") else "Stop right there!")
        if isinstance(intro_text, str):
            intro_text = [intro_text]
        self.game.change_state(TrainerIntroState(self.game, trainer_sprite, intro_text, battle_state))

    def trigger_egg_hatch(self):
        """Handles the transition into the Mystery Egg hatching sequence."""
        self.game.story_manager.story_flags["egg_hatched"] = True

        togepi_id = 175

        egg_raw = {
            "id": 0, "name": "Mystery Egg", "display_name": "Mystery Egg",
            "img": None, "back_img": None, "cry": None, "is_shiny": False,
            "form": "normal", "stage": 1, "types": [], "stats": {}
        }

        from src.pokemon.data import Pokemon
        egg_poke = Pokemon(egg_raw, self.game.assets)

        egg_path = os.path.join(self.game.assets.pokemon_sprites_dir, "egg.png")
        if os.path.exists(egg_path):
            try:
                surf = pygame.image.load(egg_path).convert_alpha()
                s = int(self.game.assets.width // 3.5)
                egg_poke.image = pygame.transform.scale(surf, (s, s))
            except Exception:
                pass

        if "MYSTERY_EGG" in self.game.story_manager.inventory:
            self.game.story_manager.inventory["MYSTERY_EGG"] = 0

        team = self.game.story_manager.player_team
        if len(team) < 6:
            target_idx = len(team)
            team.append(egg_poke)
            context = "party"
        else:
            target_idx = self.game.story_manager.deposit_to_pc(egg_poke)
            context = "pc"

        from src.states.systems import EvolutionState
        self.game.change_state(EvolutionState(
            self.game, egg_poke, togepi_id, target_idx,
            context=context, return_state=self
        ))

        if self.pending_wild_encounters > 0:
            self.trigger_wild_encounter()
        elif self.initial_round_active and self.rounds_completed == 0:
            self.start_initial_round()
        else:
            if self.is_progression_paused:
                self.show_progression_menu()
            else:
                self.show_progression_menu()

    def start_initial_round(self):
        self.is_progression_paused = False
        self.hide_menu_buttons()
        self.route_buttons.clear()

        if catching.total_balls(self.game.story_manager) <= 0 and self.game.story_manager.catch_unlocked():
            area_key = self.game.story_manager.current_area_key
            trainer_pool = self.area_data.get("trainer_pool", [])

            available_indices = []
            for i in range(len(trainer_pool)):
                if not self.game.story_manager.is_trainer_defeated(area_key, i):
                    available_indices.append(i)

            if not available_indices:
                self.show_dialogue(
                    [
                        self.game.assets.get_text("no_balls_left"),
                        self.game.assets.get_text("route_safe"),
                    ],
                    callback=self.show_progression_menu,
                )
            else:
                idx = available_indices[0]
                self.trigger_trainer_battle(specific_index=idx)
            return

        trainer_rate = self.area_data.get("trainer_encounter_rate", 0)
        if (
            self.area_data.get("area_type") == "wild_route"
            and random.random() < trainer_rate
        ):
            self.pending_wild_encounters = 0
            self.initial_round_active = False
            self.rounds_completed += 1
            self.show_dialogue(
                [self.game.assets.get_text("trainer_spotted")],
                callback=self.trigger_trainer_battle,
            )
        else:
            self.initial_round_active = False
            self.show_progression_menu()

    def trigger_trainer_battle(self, specific_index=None, info=None, frontier=None):  # (route trainers; prizes: items.route_rewards)
        # info: a trainer made up on the spot (the Battle Frontier's streaks: src/world/frontier.py), not one of the
        # area's own; frontier: that streak's facility (the battle reports back to it when it ends)
        trainer_pool = [info] if info else self.area_data.get("trainer_pool", [])
        if info:
            specific_index = 0
        if not trainer_pool:
            self.trigger_wild_encounter()
            return

        area_key = self.game.story_manager.current_area_key

        if specific_index is not None:
            trainer_idx = specific_index
        else:
            from src.world import vs_seeker as _vs   # (trainers the VS Seeker called back come first, 11-18)
            available = [i for i in range(len(trainer_pool)) if _vs.is_ready(self.game.story_manager, area_key, i)
                         and self._in_zone(trainer_pool[i])] + [
                i
                for i in range(len(trainer_pool))
                if not self.game.story_manager.is_trainer_defeated(area_key, i) and self._in_zone(trainer_pool[i])
            ]
            if not available:
                self.trigger_wild_encounter()
                return
            trainer_idx = available[0]

        trainer_info = _cast_trainer(self.game, trainer_pool[trainer_idx])
        _fw = (trainer_info.get("facility") or {}).get("world") if isinstance(trainer_info.get("facility"), dict) else None
        if _fw:   # (a facility Trainer whose team its module makes when you meet them: trainer_info - the Battle Pyramid's)
            _fm = __import__("importlib").import_module("src.world." + str(_fw))
            if hasattr(_fm, "trainer_info"):
                trainer_info = _fm.trainer_info(self.game, trainer_info)
        if not info:   # (a registered phone trainer met again: its stronger team from the games; src/world/phone.py)
            from src.world import phone as _phone
            trainer_info = _phone.rematch_info(self.game, self.game.story_manager.current_area_key, trainer_idx, trainer_info)
            from src.world import vs_seeker as _vs   # (called back by the VS Seeker: its rematch team, a bigger reward)
            trainer_info = _vs.rematch(self.game, self.game.story_manager.current_area_key, trainer_idx, trainer_info)
        trainer_class = trainer_info.get("class", "YOUNGSTER")
        # Names like "{rival_name}" and text keys are filled in, as story battles do.
        trainer_name = _fill_names(self.game, trainer_info.get("name"))
        custom_dialogue = trainer_info.get("dialogue")
        if isinstance(custom_dialogue, dict):
            custom_dialogue = {k: (v if k == "intro" else _resolve_lines(self.game, v))
                               for k, v in custom_dialogue.items()}
        rewards = trainer_info.get("rewards")
        victory_flag = trainer_info.get("victory_flag")
        if not (trainer_info.get("is_boss_battle") or trainer_info.get("villain") == "leader"
                or trainer_class in ("ROCKET_LEADER", "RIVAL")):  # a route trainer: healing items, not balls
            from src.pokemon import items as _items
            rewards = _items.route_rewards(_story_badges(self.game), rewards)

        area_key = self.game.story_manager.current_area_key
        battle_type = self.area_data.get("battle_type", "field")

        self.play_state_data = {}

        opponent_ids = []

        num_pokemon = 2
        if "team_range" in trainer_info:
            rng = trainer_info["team_range"]
            if isinstance(rng, list) and len(rng) >= 2:
                num_pokemon = random.randint(rng[0], rng[1])

        team_override = trainer_info.get("team")
        if team_override and isinstance(team_override, list) and len(team_override) > 0:
            if isinstance(team_override[0], list):
                opponent_ids = random.choice(team_override)
            else:
                opponent_ids = team_override
            choice = (trainer_info.get("team_choice") or {}).get(str(_region_starter_id(self.game)))
            if choice:  # a rival's team follows the player's starter
                opponent_ids = list(choice)

        elif trainer_class == "ROCKET":
            rocket_pool = self.game.loader.area_data.get("TEAM_ROCKET_POOL", [])
            if rocket_pool:
                for _ in range(num_pokemon):
                    opponent_ids.append(random.choice(rocket_pool))

        if not opponent_ids:
            wild_pool_pct = self._get_wild_pool(self.area_data)

            if wild_pool_pct:
                keys = list(wild_pool_pct.keys())
                for _ in range(num_pokemon):
                    opponent_ids.append(int(random.choice(keys)))
            else:
                self.trigger_wild_encounter()
                return

        opponent_team = []
        for opp_id in opponent_ids:
            raw = self.game.loader.fetch_specific(opp_id)
            opponent_team.append(Pokemon(raw, self.game.assets, size_mult=3.125))
        forms.mark_trainer_team(opponent_team, trainer_info)
        is_boss = bool(trainer_info.get("is_boss_battle") or trainer_info.get("villain") == "leader"
                       or trainer_class in ("ROCKET_LEADER", "RIVAL"))
        if trainer_info.get("party_level"):   # (every Pokemon at your party's highest level: Emerald's Trainer Hill, Hoenn G6c 12-14)
            _top = max([int(p.level) for p in self.game.story_manager.player_team if p and not getattr(p, "is_egg", False)] or [5])
            levels.set_team(opponent_team, [_top] * len(opponent_team), exact=True)
        elif trainer_info.get("levels") and not levels.postgame_trainers(self.game, area_key):
            # a story trainer's levels from the games (a rival), lifted if the team has outgrown them
            levels.set_team(opponent_team, levels.follow_team(self.game, trainer_info["levels"]), exact=True)
        else:
            levels.set_team(opponent_team, levels.trainer_team_levels(self.game, area_key, len(opponent_team), is_boss))

        bg_file = self._get_battle_background_for_area()

        from src.states.battle import TrainerBattleState, TrainerIntroState
        from src.states.battle_double import battle_options

        trainer_sprite = _trainer_sprite(self.game, trainer_info.get("sprite"))
        battle_state = TrainerBattleState(
            self.game,
            opponent_team,
            trainer_sprite=trainer_sprite,
            trainer_class=trainer_class,
            trainer_index=None if info else trainer_idx,
            trainer_name=trainer_name,
            custom_dialogue=custom_dialogue,
            rewards=rewards,
            battle_type=battle_type,
            is_boss_battle=trainer_info.get("is_boss_battle", False),
            area_name=area_key,
            victory_flag=victory_flag,
            background_image=bg_file,
            options=dict(battle_options(trainer_info), double=True, second_trainer=self._pair_info) if getattr(self, "_pair_info", None)
            else battle_options(trainer_info),   # (Twins' double battle, no switching...: battle_double.py; two route trainers who
            #  both see you at once battle you together, Platinum's way: dungeon._pair_for, Sinnoh G3 12-13)
        )
        battle_state.frontier = frontier
        if trainer_info.get("facility"):   # (a region's facility Trainer met on its map: its module's after_battle - the Trainer Hill)
            battle_state.facility = dict(trainer_info["facility"])

        battle_state.play_state_data = {
            "balls_left": self.balls_left,
            "current_streak": self.current_streak,
            "rounds_completed": self.rounds_completed,
            "pending_wild_encounters": self.pending_wild_encounters,
            "initial_round_active": self.initial_round_active,
        }

        all_dialogue = self.game.loader.area_data.get("TRAINER_CLASS_DIALOGUE", {})
        intro_text_options = all_dialogue.get(trainer_class, {}).get("intro", ["Prepare to battle!"])
        if custom_dialogue and "intro" in custom_dialogue:
            intro_text_options = custom_dialogue["intro"]
        intro_text = _resolve_lines(self.game, random.choice(intro_text_options))

        intro_state = TrainerIntroState(
            self.game, trainer_sprite, intro_text, battle_state
        )
        pygame.event.clear()
        self.game.change_state(intro_state)

    def _get_wild_pool(self, area_data):
        """The current area's percentage pool: day/night split, then season and weather."""
        pool = regional_forms.extend_pool(self.game, self._base_wild_pool(area_data))
        from src.world import radio as _radio   # (Hoenn Sound / Sinnoh Sound on the radio: this place's far-away Pokemon join in; HGSS)
        extra = _radio.sound_species(self.game.story_manager, area_data)
        if extra and pool:
            pool = dict(pool)
            for sp in extra:
                pool[str(sp)] = pool.get(str(sp), 0) + max(1, round(sum(pool.values()) * 0.1))
        key = self.game.story_manager.current_area_key
        if pool and area_data.get("wild_pool_percentages") == (self.game.loader.area_data.get("STORY_PROGRESSION", {}).get(key) or {}).get("wild_pool_percentages"):
            from src.world import swarms as _swarms   # (today's swarm, in the grass only: Platinum; 11-19)
            pool = _swarms.adjust(self.game, pool, key)
            if key == "TROPHY_GARDEN":   # (Mr. Backlot's two Pokemon of the day: src/world/pokemon_mansion.py, 11-29)
                from src.world import pokemon_mansion as _pm
                pool = _pm.adjust(self.game, pool, key)
            if key == "GREAT_MARSH" and area_data is self.area_data:   # (the area's Pokemon of the day: src/world/great_marsh.py, Sinnoh G3 12-13)
                from src.world import great_marsh as _gm
                pool = _gm.adjust(self.game, pool, key, (self._zone() or {}).get("key"))
            if key == "JOHTO_SAFARI_ZONE" and area_data is self.area_data:   # (the area's objects and days: src/world/johto_safari.py, 12-14)
                pool = __import__("src.world.johto_safari", fromlist=["pool"]).pool(self.game, "grass") or pool
        return seasons.adjust_pool(self.game, pool, key)

    def _base_wild_pool(self, area_data):
        """Returns the percentage pool dict for the current area, respecting day/night splits."""
        from src.world import version_pools as _vp   # (the save's side's own pools: Alola's Sun / Moon - "version_pools")
        pools = self.game.loader.area_data
        named = lambda k: _vp.pool_name(self.game.story_manager, area_data, k)   # noqa: E731
        # A zone with its own Pokemon (the Safari Zones' areas: "zone_pools" {zone key: pool key}).
        zone = self._zone() if area_data is self.area_data else None
        zone_key = zone and (area_data.get("zone_pools") or {}).get(zone.get("key"))
        if zone_key and pools.get(named(zone_key)):
            return pools[named(zone_key)]
        from src.world import game_clock   # (the game's clock: Ultra Moon's side 12 hours off; HGSS's morning 4:00-9:59, Johto 11-15)
        for key in game_clock.wild_pool_keys(area_data):
            pool = pools.get(named(key), {})
            if pool:
                return pool
        base_key = area_data.get("wild_pool_percentages")
        return pools.get(named(base_key), {}) if base_key else {}

    def pick_catch_three(self):
        """The catch screen's three wild Pokemon from the area's pool: (raw entries, Pokemon or None each), or None when
        nothing lives here."""
        wild_pool_pct = self._get_wild_pool(self.area_data)
        if not wild_pool_pct:
            return None
        p_list = []
        for _ in range(3):
            p_id = int(__import__("src.pokemon.field_abilities", fromlist=["pick"]).pick(self.game, wild_pool_pct))
            p_list.append(self.game.loader._fetch_raw(id_pool=[p_id], area_data=self.area_data))
        mons = [Pokemon(p, self.game.assets, size_mult=3.125) if p["id"] != 0 else None for p in p_list]
        for p in mons:
            levels.set_wild(self.game, p, self.game.story_manager.current_area_key)
        return p_list, mons

    def trigger_wild_encounter(self):
        if catching.total_balls(self.game.story_manager) <= 0:  # no catch screen without balls: say so
            self.p_data = [None, None, None]
            self.catch_selection_active = False
            self.pending_wild_encounters = 0
            self.show_dialogue([self.game.assets.get_text("no_balls_left")], callback=self.show_progression_menu)
            return
        preset = getattr(self, "_preset_catch", None)   # (the three already picked: Honey's walk-up on a walked map, region/systems)
        self._preset_catch = None
        if preset:
            self.current_raw, self.p_data = {"normal": list(preset[0])}, list(preset[1])
        else:
            picked = self.pick_catch_three()
            if picked is None:
                print(
                    f"Warning: No wild Pokémon defined for area {self.game.story_manager.current_area_key}"
                )
                self.p_data = [None, None, None]
                self.problem_str, self.correct_ans, self.options = (
                    "...",
                    "...",
                    ["...", "...", "..."],
                )
                return
            self.current_raw, self.p_data = {"normal": picked[0]}, picked[1]

        for p in self.p_data:
            if p:
                self.game.data.mark_seen(p.id)

        self.catch_selection_active = True
        self.selected_catch_idx = -1
        self.show_dialogue(["Choose a Pokémon to catch!"])

        self.question_timer = self.game.story_manager.timer_frames(30)
        self.problem_str, self.correct_ans, self.options = self.generate_math_set(
            self.total_caught, num_options=3
        )

        self.idle_sparkles = []
        for i, p in enumerate(self.p_data):
            if p and p.is_shiny:
                self.idle_sparkles.append((IdleSparkle(0, 0), i))
                self.starbursts.append(ShinyBurst(self.get_cx(i), self.sprite_y))
                if self.game.assets.shiny_sfx:
                    self.game.assets.shiny_sfx.play()

    def check_for_evolution(self, force_catch_evo=False):
        team = self.game.story_manager.player_team
        if self._scan_list_for_evolution(team, force_catch_evo, "party", target_form=None):
            return True

        if force_catch_evo:
            if self._scan_list_for_evolution(self.game.story_manager.pc_pokemon, force_catch_evo, "pc", target_form=None):
                return True

        return False

    def _scan_list_for_evolution(self, pokemon_list, force_catch_evo, context, target_form=None):
        """Helper to scan a specific list (party or pc) for evolution candidates."""
        for i, poke in enumerate(pokemon_list):
            if poke is None:
                continue
            if target_form and poke.form != target_form:
                continue
            if id(poke) in getattr(self.game, "evo_declined", ()):
                continue

            is_catch_evo = False
            if context != "party":
                continue  # only party Pokemon grow and evolve
            # Real evolution rules: level, friendship, time of day, moves, battle feats...
            next_entries = evolution.ready_evolutions(self.game, poke, pokemon_list)
            if not next_entries:
                poke.evo_due = False  # checked after its level-up: it waits for the next one
                continue

            if poke.id == 201:
                all_owned = self.game.story_manager.player_team + self.game.story_manager.pc_pokemon
                owned_forms = {p.form for p in all_owned if p and p.id == 201}
                if len(owned_forms) < 28:
                    continue

            if next_entries:
                next_entry = self.game.story_manager.pick_evolution_branch(next_entries)

                if "_" in next_entry:
                    base_name, form_part = next_entry.rsplit("_", 1)
                    next_form = form_part.lower()
                else:
                    base_name = next_entry
                    next_form = "normal"

                next_id = self.game.name_to_id.get(base_name.upper())

                if next_id is not None:
                    from src.states.systems import EvolutionState
                    evo_state = EvolutionState(
                        self.game, poke, next_id, i,
                        next_form=next_form, context=context,
                        return_state=getattr(self, "_evo_return", None) or self,
                        consume_catch_count=is_catch_evo,
                        choices=next_entries if len(next_entries) > 1 else None
                        )
                    self.game.change_state(evo_state)
                    return True
        return False

    def _boss_flag_for(self, item):
        """The victory flag a BOSS button's battle will use (same rule as action_challenge_boss)."""
        boss = item.get("boss") or self.area_data.get("area_boss") or {}
        return boss.get("victory_flag", f"{self.game.story_manager.current_area_key}_boss_defeated")

    def action_challenge_boss(self, boss_data=None):
        if self.game.story_manager.current_area_key == "JOHTO_ROUTE_36":
            if self.game.story_manager.inventory.get("SQUIRT_BOTTLE", 0) <= 0:
                self.hide_menu_buttons()
                self.game.story_manager.story_flags["saw_odd_tree"] = True   # (met before the SquirtBottle: the Plain Badge's first chapter; Jordan 11-22)
                msg = ["A strange tree stands right in the middle of the road.", "...Did it just wiggle?", "Its leaves are drooping. It almost looks thirsty."]
                self.show_dialogue(msg, callback=self.show_progression_menu)
                return

        boss_data = boss_data or self.area_data.get("area_boss", {})
        if boss_data and boss_data.get("versions"):
            # Version-exclusive bosses (Great Tusk / Iron Treads): each save gets one version.
            story = self.game.story_manager
            versions = boss_data["versions"]
            if story.story_flags.get("paldea_version") not in versions:
                story.story_flags["paldea_version"] = random.choice(sorted(versions))
            boss_data = dict(boss_data, versions=None, **versions[story.story_flags["paldea_version"]])
        _need = (boss_data or {}).get("requires")   # (a boss that only stirs for something: Regigigas, for the three Regis in your party - Platinum; 11-24)
        if _need and not all(self.game.story_manager.special_condition(c) for c in _need):
            self.is_progression_paused = True
            self.hide_menu_buttons()
            self.show_dialogue(_resolve_lines(self.game, boss_data.get("fail") or ["Nothing happens."]), callback=self.show_progression_menu)
            return
        if boss_data and boss_data.get("lines"):
            self.is_progression_paused = True
            self.hide_menu_buttons()
            self.show_dialogue(_resolve_lines(self.game, boss_data["lines"]),
                               callback=lambda b=dict(boss_data, lines=None): self.action_challenge_boss(b))
            return
        if boss_data and boss_data.get("cutscene") == "delta_ride":   # (a 3D cutscene first, then the battle: the Delta Episode's
            from src.states.delta_ride import DeltaRide                #  ride into space before Deoxys - Hoenn G12 D, 12-14)
            self.is_progression_paused = True
            self.hide_menu_buttons()

            def rode(b=dict(boss_data, cutscene=None)):
                if hasattr(self, "is_resuming"):
                    self.is_resuming = True
                self.game.change_state(self)
                self.action_challenge_boss(b)
            self.game.change_state(DeltaRide(self.game, rode))
            return

        self.is_progression_paused = False
        self.hide_menu_buttons()

        self.rounds_completed += 1
        if not boss_data:
            self.show_progression_menu()
            return

        pid = boss_data.get("id")
        # A shiny boss (the Red Gyarados) loads its shiny front and back art straight from the loader.
        raw = self.game.loader.fetch_specific(pid, boss_data.get("form") or "normal", is_shiny=bool(boss_data.get("is_shiny", False)))   # ("form": a boss in a form - Black / White Kyurem, Unova 11-24)

        if "name" in boss_data:
            raw["name"] = boss_data["name"]
            raw["display_name"] = boss_data["name"]

        pokemon = Pokemon(raw, self.game.assets, size_mult=2.0)
        if boss_data.get("alpha"):   # (opt-in: an alpha boss - Hisui's, 12-02)
            pokemon.make_alpha()
        if boss_data.get("form"):
            from src.pokemon import forms as _forms
            _forms.form_extras(pokemon, boss_data["form"])
        # A Primal boss (Groudon/Kyogre in the Cave of Origin) reverts when the battle starts.
        pokemon.primal_ready = bool(boss_data.get("primal"))
        if pid == black_fog.BOSS_ID:  # the Black Fog: as strong as your strongest Pokemon
            pokemon.level = black_fog.level(self.game.story_manager)
        elif boss_data.get("level"):  # the games' level (canon since 10-29, legendaries included)
            pokemon.level = int(boss_data["level"])
        else:
            pokemon.level = levels.boss_level(self.game, self.game.story_manager.current_area_key, pokemon.id)
        pokemon.current_hp = pokemon.get_max_hp()

        bg_file = boss_data.get("background") if (boss_data.get("background") and self.game.assets.get_background(
            boss_data["background"], from_overworld=False)) else self._get_battle_background_for_area()

        flag_name = boss_data.get("victory_flag", f"{self.game.story_manager.current_area_key}_boss_defeated")

        self.boss_manager.victory_flag = flag_name

        from src.states.battle import WildBattleState
        battle_state = WildBattleState(
            self.game, pokemon, self.game.story_manager.current_area_key,
            background_image=bg_file,
            is_boss_battle=True
        )
        battle_state.victory_flag = flag_name
        # Titans and other story bosses that are beaten, not caught.
        battle_state.no_catch = bool(boss_data.get("no_catch"))
        if boss_data.get("noble"):   # (a Noble: its frenzy gauge and the BALM button - src/world/noble.py, Hisui 12-01)
            from src.world import noble as _noble
            battle_state.noble = _noble.setup(boss_data["noble"])
            battle_state.setup_action_menu()
        battle_state.win_lines = _resolve_lines(self.game, boss_data["won"]) if boss_data.get("won") else []
        battle_state.boss_rewards = dict(boss_data.get("rewards") or {})
        battle_state.play_state_data = {
            "balls_left": self.balls_left,
            "current_streak": self.current_streak,
            "rounds_completed": self.rounds_completed,
            "pending_wild_encounters": 0,
            "initial_round_active": False
        }
        if getattr(battle_state, "noble", None):   # (a Noble's fight opens with a dodge round on the map: canon gaps G7, 12-14)
            battle_state = _noble.overworld(self.game, self.game.current_state, battle_state)
        self.game.change_state(battle_state)

    # Raid star rank -> battle stage (1★ easy, 4-5★ fully powered).
    RAID_STAR_STAGE = {1: 1, 2: 2, 3: 2, 4: 3, 5: 3, 6: 3, 7: 3}   # (6: Paldea's black crystals; 7: its weekly event crystal, G10)

    def _roll_raid_star(self, rng=random):
        """Star rank from the region's MAX_RAID star table, keyed by badges earned (champion counts as 9)."""
        story = self.game.story_manager
        region = story.get_current_region()
        cfg = self.game.loader.area_data.get("MAX_RAID", {})
        progress = len(story.badges.get(region, []))
        if story.story_flags.get(f"beat_{region.lower()}_champion"):
            progress = 9
        for flag, at in (cfg.get("progress_flags") or {}).items():   # (a later story point's own row: Paldea's Ace
            if story.story_flags.get(flag):                           #  Tournament, 6 stars; Paldea 12-09)
                progress = max(progress, at)
        rows = [r for r in cfg.get("star_odds_by_badges", [[0, [100, 0, 0, 0, 0]]]) if r[0] <= progress]
        odds = rows[-1][1]
        return rng.choices(range(1, len(odds) + 1), weights=odds)[0]

    # Raid teammates (Jordan, 11-06): three trainers of random classes, each with one fully evolved,
    # non-legendary Pokemon from the region's own Pokedex, at the raid's level.
    RAID_TRAINERS = (("Hiker", "hiker.png"), ("Ace Trainer", "acetrainer_m.png"), ("Ace Trainer", "acetrainer_f.png"),
                     ("Lass", "lass.png"), ("Youngster", "youngster.png"), ("Veteran", "veteran.png"),
                     ("Swimmer", "swimmer_f.png"), ("Scientist", "scientist.png"), ("Psychic", "psychic.png"),
                     ("Backpacker", "hiker.png"), ("Ranger", "ranger_m.png"), ("Skier", "skier.png"))
    RAID_NAMES = ("Ava", "Ben", "Cleo", "Dev", "Esme", "Finn", "Gus", "Hana", "Ivo", "Jade", "Kai", "Lia", "Milo",
                  "Nell", "Otto", "Pia", "Quin", "Rae", "Sol", "Tess", "Uma", "Vic", "Wren", "Zed")

    def raid_allies(self, level):
        """[(trainer's name, Pokemon)] for a Max Raid: three teammates."""
        from src.states.systems.pokedex import region_dex
        from src.pokemon import balance
        story = self.game.story_manager
        region = story.get_current_region()
        evo = self.game.loader.evolution_map or {}
        names = self.game.assets.pokemon_names or {}

        def fully_evolved(pid):
            n = str(names.get(str(pid), "")).upper()
            return n and n not in evo and n.split("-")[0] not in evo
        pool = [p for p in region_dex(story.get_region_start(region))
                if p <= 1025 and not balance.is_legendary(p) and fully_evolved(p)]
        pool = pool or [p for p in range(1, 152) if not balance.is_legendary(p) and fully_evolved(p)]
        out = []
        for (cls, sprite), name, pid in zip(random.sample(self.RAID_TRAINERS, 3), random.sample(self.RAID_NAMES, 3),
                                            random.sample(pool, min(3, len(pool)))):
            try:
                mon = Pokemon(self.game.loader.fetch_specific(pid), self.game.assets, size_mult=3.125)
            except Exception:
                continue
            mon.level = max(5, level - random.randint(0, 3))
            mon.current_hp = mon.get_max_hp()
            from src.pokemon import moves as movelib
            movelib.ensure_moves(self.game, mon)
            out.append((f"{cls} {name}", sprite, mon))
        return out

    def roll_raid(self, item=None):
        """(star, pick) for this den's next raid ("94-gmax", "130"), or None: rolled once and kept until it's
        fought, so the walked map can show the den's Pokemon before you go in (Jordan, 11-06). `item`: the den's own
        figure on a walked map - each keeps its own (Paldea's few crystals on one map, 12-09)."""
        rolls = self.__dict__.setdefault("_raid_rolls", {}) if item is not None else None
        if rolls is not None and rolls.get(id(item)):
            return rolls[id(item)]
        if item is not None and item.get("raid"):   # (a crystal with its own boss: Area Zero's, [star, "id"] - paldea_others.py)
            return tuple(item["raid"])
        if item is not None and item.get("seven"):   # (Paldea's 7-star crystal: this week's Unrivaled boss - G10 12-15)
            from src.world import paldea_seven
            b = paldea_seven.this_week()
            return 7, "%d%s" % (b["id"], "" if b["form"] == "normal" else "-" + b["form"])
        from src.world import galar_dynamax as _gdx   # (a Dynamax Crystal used at the Watchtower Lair: its Pokemon, G12 12-15)
        _cr = _gdx.crystal_raid(self.game.story_manager)
        if _cr:
            return _cr
        if rolls is None and getattr(self, "_raid_next", None):
            return self._raid_next
        cfg = self.game.loader.area_data.get("MAX_RAID", {}) or {}
        den = self.area_data.get("max_raid_den") or cfg.get("dens") or {}   # (Paldea: the region's own tables, every crystal)
        _vd = (self.area_data.get("version_dens") or cfg.get("version_dens") or {})   # (a side's own star tables: Shield's Stonjourner, Jordan 12-07)
        if _vd:
            from src.world import version_pools as _vp
            den = dict(den, **(_vd.get(_vp.side(self.game.story_manager) or "") or {}))
        rng = random
        if "tera" in cfg:   # (Paldea's crystals: one raid a day each, Kitakami's and the Terarium's from their own tables - F9 12-12)
            from src.world import paldea_raids
            den, rng = paldea_raids.den(self.game, self.game.story_manager.current_area_key, den), paldea_raids.rng_for(item)
        star = self._roll_raid_star() if rng is random else self._roll_raid_star(rng)
        if "tera" in cfg and paldea_raids.black(self.game, (item or {}).get("crystal")):   # (today's one black crystal: 6 stars, 12-15)
            star = 6
        from src.world import galar_watts as _gw   # (a Wishing Piece thrown into a Galar den: a 4- or 5-star raid, G11 12-15)
        star = (_gw.wish_star(self.game.story_manager) if _gw.galar(self.game.story_manager) else None) or star
        while star > 1 and not den.get(str(star)):
            star -= 1
        table = den.get(str(star))
        if not table:
            return None
        got = (star, rng.choices(list(table), weights=list(table.values()))[0])
        if rolls is not None:
            rolls[id(item)] = got
        else:
            self._raid_next = got
        return got

    def _raid_den_on_map(self):
        """The den you're at on a walked map when battles are fought on the map (BATTLE STYLE: OVERWORLD), else None."""
        if not (getattr(self, "_ow_on", None) and self._ow_on() and getattr(self, "run", None)):
            return None
        px, py = self.run.player
        dens = [m for m in self.run.floor.movers if isinstance(m.payload, dict) and m.payload.get("action") == "MAX_RAID"]
        return min(dens, key=lambda m: abs(m.x - px) + abs(m.y - py), default=None)

    def action_max_raid(self, item=None):
        """Max Raid Battle: a Dynamax (or rare Gigantamax) boss drawn from this den's star-rank table. Paldea's Tera Raid
        (the region's MAX_RAID "tera"): the boss Terastallized, the region's own raid levels (12-09)."""
        rolled = self.roll_raid(item)
        if not rolled:
            self.show_progression_menu()
            return
        star, pick = rolled
        if item is not None:
            self.__dict__.get("_raid_rolls", {}).pop(id(item), None)
        else:
            self._raid_next = None  # (the next one rolls fresh)
        from src.world import galar_dynamax as _gdx
        _crystal = _gdx.crystal_raid(self.game.story_manager) == rolled
        cfg = self.game.loader.area_data.get("MAX_RAID", {}) or {}
        tera = cfg.get("tera") if "tera" in cfg else None   # ({} = every boss in one of its own types)

        self.is_progression_paused = True
        self.hide_menu_buttons()
        self.rounds_completed += 1

        gmax = pick.endswith("-gmax")
        pid = int(pick.split("-")[0])
        seven = None
        if star == 7:   # (Paldea's weekly Unrivaled boss, its own form - Hisuian Typhlosion: src/world/paldea_seven.py, G10 12-15)
            from src.world import paldea_seven
            seven = paldea_seven.this_week()
        raw = self.game.loader.fetch_specific(pid, form="gmax" if gmax else (seven["form"] if seven else "normal"))
        base_name = raw.get("display_name") or raw["name"]
        if tera is None:
            raw["display_name"] = f"{'G-MAX' if gmax else 'DYNAMAX'} {base_name}"
        pokemon = Pokemon(raw, self.game.assets, size_mult=2.0)
        pokemon.raid_stage = self.RAID_STAR_STAGE[star]
        pokemon.raid_star = star
        pokemon.level = 100 if seven else int((cfg.get("levels") or {}).get(str(star)) or levels.RAID_LEVELS[star])
        pokemon.current_hp = pokemon.get_max_hp()
        pokemon.raid_base_name = base_name
        if _crystal:   # (the Dynamax Crystal's Pokemon: the den holds it until it's caught)
            pokemon.crystal_raid = True

        intro = [f"A {star}★ Max Raid Battle!",
                 f"{'A Gigantamax' if gmax else 'A Dynamax'} {base_name} burst out of the den!"]
        from src.world import galar_watts as _gw   # (a Galar den pays its Watts the day's first time: G11 12-15)
        intro = _gw.at_den(self.game.story_manager) + intro
        if _crystal:
            intro = ["The Dynamax Crystal's energy is pouring into the Watchtower Lair!"] + intro
        if tera is not None:   # (its Tera Type from the game's table, else one of its own types; it Terastallizes as it comes out)
            tt = str(((tera.get(str(star)) or {}).get(str(pid))) or random.choice(list(pokemon.types or ["NORMAL"]))).upper()
            if seven:
                tt = seven["tera"]
                pokemon._seven = seven
                paldea_seven.dress(self.game, pokemon, seven)
                base_name = f"{base_name} the Unrivaled"
            pokemon.tera_type, pokemon._story_tera, pokemon.raid_kind = tt, True, "tera"
            intro = [f"A {star}★ Tera Raid Battle!", f"A Tera {tt.title()} {base_name} burst out of the crystal!"]
            from src.world import paldea_lp, paldea_raids   # (its row of Scarlet's table: moves, shield, rewards; F9 12-12)
            paldea_raids.dress(pokemon, star, self.game.story_manager.current_area_key, paldea_raids.rng_for(item), self.game)
            pokemon.tera_crystal = (item or {}).get("crystal")
            if paldea_raids.visit(self.game.story_manager, item):
                got = paldea_lp.add_lp(self.game.story_manager, paldea_raids.VISIT_LP.get(star, 500))
                intro.insert(0, f"The crystal's energy gave you {got:,} League Points!")

        def start_battle():
            from src.states.battle import WildBattleState
            battle_state = WildBattleState(
                self.game, pokemon, self.game.story_manager.current_area_key,
                background_image=self._get_battle_background_for_area(),
                is_boss_battle=True
            )
            if getattr(pokemon, "tera_row", None):
                battle_state.no_switch = "One Pokemon each in a Tera Raid! Yours comes back if it faints."
            if seven and paldea_seven.caught(self.game.story_manager, seven):   # (caught once per save, as in Scarlet)
                battle_state.no_catch = True
                battle_state.win_lines = [f"{base_name.upper()} was defeated!", "You've already caught this one. It can't be caught again."]
            battle_state.play_state_data = {
                "balls_left": self.balls_left,
                "current_streak": self.current_streak,
                "rounds_completed": self.rounds_completed,
                "pending_wild_encounters": 0,
                "initial_round_active": False
            }
            battle_state.raid_allies = allies  # (they attack the boss after you each turn)
            if getattr(self, "raid_town", False):   # (a crystal in a town: back to its map after - walk_town._town_raid)
                battle_state.back_to_town = True
            den = self._raid_den_on_map()
            if den is not None:   # (Options > BATTLE STYLE: OVERWORLD - the raid at the den in its own view: the classic screen over
                from src.states.overworld.raid_view import RaidView   #  the den's place seen from behind you; Jordan 12-07)
                from src.vfx import animations
                view = RaidView(self, den, battle_state)
                battle_state.raid_view = animations.LOOK = view
                battle_state.background = view.background(getattr(battle_state, "background", None))   # (the area's own stage, raid-lit)
            self.game.change_state(battle_state)

        allies = self.raid_allies(pokemon.level)
        if allies:
            intro = intro + ["Three trainers joined you: " + ", ".join(
                f"{n} with {m.display_name.upper()}" for n, _s, m in allies) + "!"]
        self.show_dialogue(intro, callback=start_battle)

    def action_flee(self):
        if (
            self.pause_timer > 0
            or self.ball_active
            or self.is_progression_paused
            or self.boss_manager.in_boss_mode
        ):
            return

        self.show_dialogue(["Got away safely!"])
        self.pause_timer = 40
        self.flee_active = True
        self.caught_idx = 1

    def action_search_trainer(self):
        self.is_progression_paused = False
        self.hide_menu_buttons()
        self.input_delay = 20
        self.rounds_completed += 1

        self.pending_wild_encounters = 0
        self.trigger_trainer_battle()

    def action_frontier(self, item):
        """A Battle Frontier facility's attendant: the streak's next battle (src/world/frontier.py)."""
        from src.world import frontier
        fac = item.get("facility")
        if fac == "pyramid":   # (Emerald's Battle Pyramid: walked, its own module - Hoenn G8c)
            from src.world import battle_pyramid
            return battle_pyramid.start(self)
        problem = frontier.rule_problem(self.game, fac)   # (a facility's entry rule: Orre's 2-on-2, Little Cup)
        if problem:
            (self.say if hasattr(self, "say") else self.show_dialogue)(problem, lambda: None)
            return
        if frontier.RULE_OF.get(fac, fac) in ("factory", "hall", "castle", "arcade", "stower") and not getattr(self, "_factory_asked", False):   # (the Factory's rentals:
            from src.world import frontier_rules                                                          #  chosen, or one swapped)
            def _on():
                self._factory_asked = True
                try:
                    self.action_frontier(item)
                finally:
                    self._factory_asked = False
            if frontier_rules.counter(self, self.game, fac, _on):
                return
        if frontier._is_pike(fac):   # (the Battle Pike: three paths, a room's event; no healing in between - frontier_rules.py)
            from src.world import frontier_rules
            say = self.say if hasattr(self, "say") else self.show_dialogue
            fight = lambda info: (self.hide_menu_buttons(), self.trigger_trainer_battle(info=info, frontier=fac))
            room = lambda: frontier_rules.pike_counter(self, self.game, fac, fight, lambda mon: frontier_rules.pike_wild_battle(self, fac, mon))
            intro = frontier.intro_lines(self.game, fac)
            return say(intro, room) if intro else room()
        if frontier.RULE_OF.get(fac, fac) != "castle":   # (the Battle Castle heals only for Castle Points)
            frontier.heal(self.game)
        info = frontier.next_trainer(self.game, fac)

        def go():
            self.hide_menu_buttons()
            self.trigger_trainer_battle(info=info, frontier=fac)
        if frontier._is_dome(fac):   # (the Battle Dome: the opponent's card, then your two of three - frontier_rules.py)
            from src.world import frontier_rules
            _card = lambda: frontier_rules.dome_counter(self, self.game, fac, info, go)
            (self.say if hasattr(self, "say") else self.show_dialogue)(frontier.intro_lines(self.game, fac), _card)
            return
        (self.say if hasattr(self, "say") else self.show_dialogue)(frontier.intro_lines(self.game, fac), go)

    def action_battle_wild(self):
        self.is_progression_paused = False
        self.hide_menu_buttons()

        wild_pool_pct = self._get_wild_pool(self.area_data)
        if not wild_pool_pct:
            self.show_dialogue(["No wild Pokémon here!"])
            self.show_progression_menu()
            return

        # By the pool's own odds (it used to pick evenly among the four rarest, so a 1% Galarian
        # Zigzagoon came up more often than Hoenn's 43% Zigzagoon).
        chosen_id = int(__import__("src.pokemon.field_abilities", fromlist=["pick"]).pick(self.game, wild_pool_pct))

        self.rounds_completed += 1

        raw = self.game.loader.fetch_specific(chosen_id)
        pokemon = Pokemon(raw, self.game.assets, size_mult=3.125)
        levels.set_wild(self.game, pokemon, self.game.story_manager.current_area_key)

        bg_file = self._get_battle_background_for_area()

        from src.states.battle import WildBattleState

        battle_state = WildBattleState(
            self.game, pokemon, self.game.story_manager.current_area_key,
            background_image=bg_file
        )
        battle_state.play_state_data = {
            "balls_left": self.balls_left,
            "current_streak": self.current_streak,
            "rounds_completed": self.rounds_completed,
            "pending_wild_encounters": 0,
            "initial_round_active": False
        }
        pygame.event.clear()
        self.game.change_state(battle_state)
