# [REF-0001: System Imports]
import re

import pygame
import random
from src.states.base import GameState
from src.utils import Utils
from src.vfx.renderer import BattleRenderer
from src.ui.panels import BattleActionMenu, CommandButton
from src.ui import theme
from src.ui.widgets import MathBattleUI, MoveButton, Backdrop
from src.ui.dialogue import ClassicDialogueBox
from src.pokemon.mechanics import TypeAdvantage
from src.pokemon import forms
from src.pokemon import catching
from src.states.battle_effects import MoveEffects, usable_status, HAZARDS, HAZARD_CAP
from src.states.battle_abilities import AbilityEffects
from src.states.battle_items import HeldItemEffects
from src.states.battle_gimmicks import GimmickEffects, end_battle as gimmick_end_battle, end_dynamax
from src.states.battle_moves import MoveMechanics, TARGET_DEFENSE, IGNORE_DEF_STAGES
from src.states.battle_doubles import DoublesSlots
from src.states.battle_shadow import ShadowBattle
from src.pokemon import balance
from src.pokemon import moves as movelib
from src.pokemon import pp as pplib
from src.pokemon import affection
from src.world import levels
from src.vfx.animations import (AnimationController, FaintAnimation, PokemonSummonAnimation, battle_sprite,
                                battle_spot, sprite_rect)
from src.vfx import move_anim as move_anims
from src.config import WHITE, BLACK, GOLD, FPS


# [REF-0024: Trainer Battle Core]
class TrainerBattleState(ShadowBattle, GimmickEffects, AbilityEffects, MoveMechanics, MoveEffects, DoublesSlots, HeldItemEffects,
                         GameState):
    def __new__(cls, *args, **kwargs):
        # A double battle (options {"double": True}) is its own class, so every caller that builds a trainer battle from
        # data gets one by the flag alone (Luana now; Twins and tag battles later).
        if cls is TrainerBattleState and (kwargs.get("options") or {}).get("many") not in (None, False):   # (several foes out at once: S10, battle_many.py; {} is on)
            from src.states.battle_many import ManyTrainerBattleState
            return super().__new__(ManyTrainerBattleState)
        if cls is TrainerBattleState and (kwargs.get("options") or {}).get("rotation"):   # (a wheel of three: Kalos's Maison)
            from src.states.battle_rotation import RotationBattleState
            return super().__new__(RotationBattleState)
        if cls is TrainerBattleState and (kwargs.get("options") or {}).get("triple"):   # (three a side: Kalos's Maison, 12-11)
            from src.states.battle_triple import TripleBattleState
            return super().__new__(TripleBattleState)
        if cls is TrainerBattleState and (kwargs.get("options") or {}).get("double"):
            from src.states.battle_double import DoubleBattleState
            cls = DoubleBattleState
        if cls is TrainerBattleState and (kwargs.get("options") or {}).get("royal"):   # (Alola's Battle Royal: four at once)
            from src.states.battle_royal import BattleRoyalState
            cls = BattleRoyalState
        return super().__new__(cls)

    def __init__(
        self,
        game,
        opponent_data,
        trainer_img_name=None,
        trainer_sprite=None,
        trainer_class="RIVAL",
        trainer_index=None,
        trainer_name=None,
        custom_dialogue=None,
        rewards=None,
        is_boss_battle=False,
        battle_type=None,
        area_name=None,
        victory_flag=None,
        badge_reward=None,
        background_image=None,
        starter_battle=False,
        options=None,
    ):
        super().__init__(game)
        # Battle options from the trainer's data (Jordan 11-18): "double" (two Pokemon a side: src/states/battle_double.py,
        # see __new__), "no_switch" (you can't switch by choice: Drake's six-on-six, Orange 5.7 / the anime; a fainted
        # Pokemon is still replaced; a string is the line shown instead of the usual one).
        self.battle_options = dict(options or {})
        self.no_switch = self.battle_options.get("no_switch") or False
        self._sky_apply()   # ("sky": X's Sky Battles - only eligible Pokemon take part: src/world/sky_battle.py)
        self._level_cap_apply()   # ("level_cap": N - yours above it battle at N, this battle only: Black 2's Battle Subway, Lv 50)
        # First rival battle with starters: Normal-type starter moves, and a loss still moves the story on.
        self.starter_battle = starter_battle

        if isinstance(opponent_data, list):
            self.opponent_team = opponent_data
        else:
            self.opponent_team = [opponent_data]

        self.current_opponent_idx = 0
        self.opponent_pokemon = self.opponent_team[0] if self.opponent_team else None

        __import__("src.world.frontier_rules", fromlist=["pick"]).rental_apply(self, self.opponent_team)   # (the Battle Factory: your rentals stand in for your team)
        self.player_pokemon = self.game.story_manager.player_team[0] if self.game.story_manager.player_team else None

        # Regions keep their own party, PC and Bag (StoryManager regional storage), so the party
        # is used as it is: no boxing Pokemon from another region at the start of a battle.
        story = self.game.story_manager
        story.story_flags.pop("forced_white_out", None)  # old saves stored this; it bricked battles
        team = [p for p in story.player_team if p is not None]
        story.player_team = team
        # The lead is the first Pokemon that can still fight. If none can, the battle ends at once
        # in a whiteout (set up below, once the dialogue box exists).
        self.no_usable_party = not any(p.current_hp > 0 for p in team)
        self.player_pokemon = next((p for p in team if p.current_hp > 0), team[0] if team else None)

        # End of "disallow previous region's pokemon" logic

        self.renderer = BattleRenderer(game)
        self.trainer_class = trainer_class
        self.trainer_index = trainer_index
        # (12-01: a pool's builder note on a name - "Team Flare Grunt (labs 1)", "Team Grunt (lobby)": the note tells
        #  same-named trainers apart in the data and isn't shown; a capitalised one is part of the name - "Ilima (Trial Captain)")
        self.trainer_name = re.sub(r" \((?=[a-z0-9])[^()]*\)$", "", trainer_name.rstrip()) if isinstance(trainer_name, str) else trainer_name
        self.custom_dialogue = custom_dialogue
        # (12-08: the walked room the battle began in - its music by place, music.json "battle_rooms": Galar's towers, the Cup)
        try:
            self.from_room = game.music.place_key()[1]   # (a town's room, or a route map's room floor; None outdoors)
        except Exception:
            self.from_room = None
        self.rewards = rewards if rewards else {"balls": 3}
        self.victory_flag = victory_flag
        self.badge_reward = badge_reward
        self.battle_type = battle_type
        self.area_name = area_name
        self.background = None

        bg_raw = None
        import os as _os
        from src.world import battle_bg as _bbg
        _bg_path = None   # (the region's own picture, by path: platforms drawn on it where its game's scenes have none, 12-06)
        if background_image and _os.path.isfile(str(background_image)):   # (a region's own game background, by path: battle_bg)
            try:
                bg_raw = pygame.image.load(str(background_image)).convert()
                _bg_path = str(background_image)
            except Exception:
                bg_raw = None
        elif battle_type == "gym":   # (a Gym's own battles: the region's index "gym" / "leader" picture if it names one - Unova's
            _own = _bbg.pick(self.game, area_name or self.game.story_manager.current_area_key,   # Black 2 Gyms, 11-24; else, as
                             trainer=True, gym=True, leader=bool(is_boss_battle) or trainer_class in ("GYM_LEADER", "CHAMPION", "ELITE_FOUR"))
            if _own:                                                                              # before, the area's own: Kanto's custom Gyms)
                try:
                    bg_raw = pygame.image.load(_own).convert()
                    _bg_path = _own
                except Exception:
                    bg_raw = None
        else:   # (11-23: in a walked region, its own game's background first, the way that game picks it)
            _area = area_name or self.game.story_manager.current_area_key
            _trainer = bool(trainer_sprite or trainer_img_name)
            # (Orange 11-23: a Leader or Champion met through a story event - Rudy, Danny, Drake - takes the index's
            #  "leader"; a trainer inside a Gym's room, its "gym"; neither named there: the area's trainer picture)
            _lead = trainer_class in ("GYM_LEADER", "CHAMPION", "ELITE_FOUR") or bool(self.battle_options.get("leader"))
            _here = getattr(self.game, "current_state", None)
            _in_gym = str(getattr(_here, "room", None) or (getattr(self.game, "walk_town_room", None) or (None, None))[-1] or "") in ("gym", "gym_sw")   # (gym_sw: a Sword save's Gym hall, Galar)
            _own = None
            if _lead or _in_gym:
                _own = _bbg.pick(self.game, _area, trainer=_trainer, gym=True, leader=_lead)
            _own = _own or _bbg.pick(self.game, _area, trainer=_trainer)
            if _own:
                try:
                    bg_raw = pygame.image.load(_own).convert()
                    _bg_path = _own
                except Exception:
                    bg_raw = None
        if background_image and not bg_raw:
            bg_raw = self.game.assets.get_background(background_image, from_overworld=False)
            if not bg_raw and self.game.assets.generic_kind(background_image) == "battle_elite":
                bg_raw = (self.game.assets.get_league_background(background_image)
                          or self.game.assets.get_generic_background("battle_elite"))

        if not bg_raw:
            bg_raw = self.game.assets.get_random_battle_background(battle_type, area_name)
        here = getattr(self.game, "current_state", None)
        if not bg_raw and hasattr(here, "_get_battle_background_for_area"):
            # (a story battle with no type of its own, the rival after Nugget Bridge: the area's own picture,
            # else one for how the place looks)
            name = here._get_battle_background_for_area()
            bg_raw = self.game.assets.get_background(name, from_overworld=False) if name else None
            if not bg_raw:
                floor = getattr(getattr(here, "run", None), "floor", None)
                style = getattr(floor, "style", "") or "field"
                look = {"sea": "ocean", "building": "indoor", "desert": "sand"}.get(style, style)
                bg_raw = (self.game.assets.get_random_battle_background(look, area_name)
                          or self.game.assets.get_random_battle_background("field", area_name))
        if hasattr(here, "_play_data"):  # (from a walked map: back to the same walk after, not its entrance;
            self.play_state_data = here._play_data()  # a battle that knows better sets its own)

        if bg_raw:
            box_top = Utils.get_full_dialogue_rect(self.game).top
            self.background = pygame.transform.scale(bg_raw, (self.game.width, box_top))
            if _bg_path and _bbg.wants_platforms(self.game, _bg_path):   # (Kalos, Alola, Hisui: DS-style platforms, 12-06)
                try:
                    _bbg.add_platforms(self.game, self.background)
                except Exception:
                    pass

        self.trainer_sprite = (
            trainer_sprite
            if trainer_sprite
            else (
                self.game.assets.get_trainer_image(trainer_img_name)
                if trainer_img_name
                else None
            )
        )
        self.is_trainer_battle = bool(self.trainer_sprite)
        area_key = self.game.story_manager.current_area_key

        self.turn_count = 0
        self.is_boss_battle = is_boss_battle
        self.boss_attack_timer = 0
        self.hard_mode = False

        boss_classes = ["GYM_LEADER", "ELITE_FOUR", "CHAMPION", "ROCKET_LEADER"]
        is_scripted_boss = (self.trainer_class == "WILD" and getattr(self, "victory_flag", None))

        if self.trainer_class in boss_classes or is_scripted_boss or self.is_boss_battle:
            self.hard_mode = True
        elif self.trainer_class == "RIVAL" and area_key != "PALLET_TOWN":
            self.hard_mode = True

        from src.world import dexnav as _dexnav   # (each one seen: its DexNav Search Level, Hoenn; a trainer's battle sends a
        for p in self.opponent_team:              #  hidden Pokemon away, G4 12-13)
            self.game.data.mark_seen(p.id)
            _dexnav.seen(self.game, p.id)
        if self.is_trainer_battle:
            _dexnav.ended(self.game, None, "trainer")

        self.setup_action_menu()

        self.phase = "MENU"
        self.player_won = False
        self.turn_actions = []
        self.anim_ctrl = AnimationController()
        self.move_anim = None  # a move's animation playing (src/vfx/move_anim.py)
        self._move_seq = None  # a move's text, animation and HP drop in turn (_show_move_text)
        self.faint_anim = FaintAnimation()
        self.fainting_side = None
        self.weather = None
        self.weather_turns = 0
        self.weather_summoned = False
        self._turn_end_done = True
        # Mega Evolution / Primal Reversion (one per side per battle) and their extreme weather.
        self.mega_used = {"player": False, "opponent": False}
        from src.pokemon import mega_clock
        if mega_clock.active(game):  # (Mega Evolved on the map: it comes in a Mega; that's this battle's one)
            self.mega_used["player"] = True
        self.chosen_move = None
        self.move_buttons = []
        # Per-battle feats for special evolutions (Sirfetch'd crits, Runerigus damage).
        self._battle_crits, self._battle_damage = {}, {}
        self._form_msgs = []
        self.weather_primal = None
        self._init_area_weather()
        self.setup_battle_matchup()
        self.player_hits = 0
        self.questions_needed = 3
        self.problem_str, self.correct_ans, self.options = "", "", []
        self.math_ui = None
        self.feedback_text = ""
        self.feedback_timer = 0
        self.scr_shake_timer = 0
        self.pokemon_intro_timer = 0
        self.enemy_summon_anim = None
        self.player_summon_anim = None
        self.trainer_slide_offset = 400
        self.show_trainer = False
        self.transforming_side = None
        self.transform_anim_timer = 0
        self.transform_anim_duration = 90
        
        main_rect = Utils.get_full_dialogue_rect(self.game)
        self.dialogue_box = ClassicDialogueBox(
            main_rect, [""], self.game.assets.fonts["med"]
        )
        self.dialogue_box.flush = True   # (right against the field: no sliver between them, Sinnoh 11-24)

        if self.check_ditto_transform():
            if self.math_ui:
                self.math_ui.set_visibility(False)
        else:
            self.dialogue_box.visible = False
            self.setup_math_ui()

        self.btn_yes = CommandButton(
            rect=(0, 0, 180, 62),
            text="YES",
            font=game.assets.fonts["button"],
            callback=None,
            bg_color=theme.POKEMON,
            visible=False,
            autosize=False
        )
        self.btn_no = CommandButton(
            rect=(0, 0, 180, 62),
            text="NO",
            font=game.assets.fonts["button"],
            callback=None,
            bg_color=theme.FIGHT,
            visible=False,
            autosize=False
        )
        # A YES / NO prompt keeps its text clear of the buttons.
        self.dialogue_box.reserve = lambda: self._prompt_reserve() if self.btn_yes.visible else 0
        self.is_shift_switch = False
        self.is_forced_switch = False  # read when a Ditto's Transform finishes
        if self.no_usable_party:
            self.trigger_outro(win=False)  # nobody can fight: straight to the whiteout

    def _level(self, pokemon):
        return int(getattr(pokemon, "level", 5) or 5)

    def _obey_level(self):
        """Pokemon above this level may ignore the player (badges in this region raise it)."""
        return levels.obey_level(self.game.story_manager)

    def check_ditto_transform(self):
        if self.phase == "DITTO_TRANSFORM":
            return True

        if self.player_pokemon.id == 132 and not hasattr(self.player_pokemon, "transformed_state"):
            self.transforming_side = 'player'
            self.phase = "DITTO_TRANSFORM"
            self.transform_anim_timer = self.transform_anim_duration
            self.dialogue_box.reset(f"{self.player_pokemon.name} transformed into {self.opponent_pokemon.name}!")
            self.dialogue_box.visible = True
            self.action_menu.set_visibility(False)
            return True

        if self.opponent_pokemon.id == 132 and not hasattr(self.opponent_pokemon, "transformed_state"):
            self.transforming_side = 'opponent'
            self.phase = "DITTO_TRANSFORM"
            self.transform_anim_timer = self.transform_anim_duration
            self.dialogue_box.reset(f"Foe {self.opponent_pokemon.name} transformed into {self.player_pokemon.name}!")
            self.dialogue_box.visible = True
            self.action_menu.set_visibility(False)
            return True

        return False

    TYPE_COLORS = {"NORMAL": (168, 168, 120), "FIRE": (240, 128, 48), "WATER": (104, 144, 240),
                   "ELECTRIC": (232, 196, 40), "GRASS": (120, 200, 80), "ICE": (120, 200, 200),
                   "FIGHTING": (192, 48, 40), "POISON": (160, 64, 160), "GROUND": (200, 168, 88),
                   "FLYING": (160, 144, 240), "PSYCHIC": (248, 88, 136), "BUG": (168, 184, 32),
                   "ROCK": (184, 160, 56), "GHOST": (112, 88, 152), "DRAGON": (112, 56, 248),
                   "DARK": (112, 88, 72), "STEEL": (160, 160, 192), "FAIRY": (238, 153, 172)}

    def _place_yes_no(self):
        """YES above NO at the right of the text box (the games' choice box), BALL beside them."""
        box = self.dialogue_box.rect
        w, h, pad, gap = 180, 62, 22, 12
        self.btn_yes.rect = pygame.Rect(box.right - pad - w, box.y + pad, w, h)
        self.btn_no.rect = pygame.Rect(box.right - pad - w, box.y + pad + h + gap, w, h)
        if hasattr(self, "btn_ball"):
            self.btn_ball.rect = pygame.Rect(self.btn_yes.rect.x - 16 - 290, box.centery - h // 2 - 2, 290, h)

    def _prompt_reserve(self):
        """Px of the text box the YES / NO (and BALL) buttons take up."""
        ball = getattr(self, "btn_ball", None)
        return self.dialogue_box.rect.right - (ball.rect.x if ball and ball.visible else self.btn_yes.rect.x) + 80  # (text starts 40 px in)

    def open_move_menu(self):
        """FIGHT: pick one of the four moves, then answer the math question to use it."""
        if self.phase != "MENU":
            return
        if self.battle_options.get("palace"):   # (the Battle Palace: your Pokemon picks its own move - src/world/frontier_rules.py)
            return __import__("src.world.frontier_rules", fromlist=["pick"]).fight(self)
        self.phase = "MOVE_SELECT"
        self.action_menu.set_visibility(False)
        self.dialogue_box.set_visibility(False)
        box = Utils.get_full_dialogue_rect(self.game)
        names = self._menu_moves(self.player_pokemon)
        pad, gap, back_w = 16, 10, 300  # (the right column: the move's details over BACK)
        bw = (box.width - pad * 3 - back_w - gap) // 2
        bh = (box.height - pad * 2 - gap - 4) // 2
        font, small = self.game.assets.fonts["button"], self.game.assets.fonts["label"]
        self._clear_move_buttons()
        self._move_backdrop = Backdrop(box)  # the white text box behind the moves
        self.game.ui_manager.add_element(self._move_backdrop)
        chart = TypeAdvantage(self.game.loader.area_data.get("TYPE_CHART", {}))
        on_map = getattr(self, "overworld", None) is not None   # (a battle on the map: its moves in a row, Jordan 11-29)
        if on_map:
            from src.states.overworld import overworld_battle as _owb
            map_cards, map_back = _owb.move_rects(box)
        own_types = {t.upper() for t in self.player_pokemon.types}
        for i, name in enumerate(names[:4]):
            shown_name = self.mv_alias(self.player_pokemon, name)  # (Mimic: the move it copied)
            d = movelib.info(self.game, shown_name)
            power = self.mv_power_preview(self.player_pokemon, self.opponent_pokemon, shown_name, d)
            mtype = self.mv_prepare(self.player_pokemon, self.opponent_pokemon, shown_name, d, preview=True).get("type") \
                if shown_name != movelib.STRUGGLE else None  # None for Struggle (typeless)
            effect = None
            if name in movelib.WEIGHT_MOVES:  # (its power from the two Pokemon's weights)
                power = movelib.weight_power(self.game, name, self.player_pokemon, self.opponent_pokemon)
            if mtype and (power or shown_name in movelib.FIXED_DAMAGE or self.mv_fixed_like(shown_name)):
                eff = chart.get_multiplier(mtype, self.opponent_pokemon.types)
                effect = "super" if eff > 1 else "weak" if 0 < eff < 1 else "none" if eff == 0 else None
                detail = f"Pow {power}" if power else "Fixed"
            elif name in movelib.WEATHER_MOVES:
                detail = "Weather"
            else:
                detail = movelib.STATUS_LABEL.get(d.get("ailment"), "STATUS").title()
            if name not in movelib.WEATHER_MOVES and d.get("target") != "user":  # its accuracy (Jordan, 11-04)
                acc = d.get("accuracy")
                detail += f"  Acc {acc}%" if acc else "  Sure hit"
            label = shown_name.replace("-", " ")
            if getattr(self.player_pokemon, "_dynamax", None) and name != movelib.STRUGGLE:   # (Dynamaxed: its Max Move)
                label, mtype, detail, effect, power = self.max_move_card(shown_name, d, mtype, power, effect, chart)
            x = box.x + pad + (i % 2) * (bw + gap)
            y = box.y + pad + (i // 2) * (bh + gap)
            have = None if name == movelib.STRUGGLE or self.starter_battle else (
                pplib.left(self.game, self.player_pokemon, name), pplib.max_pp(self.game, self.player_pokemon, name))
            pick = (lambda n=name: self.choose_move(n)) if not have or have[0] > 0 else (lambda n=name: self._no_pp(n))
            btn = (_owb.MapMoveCard if on_map else MoveButton)(map_cards[i] if on_map else (x, y, bw, bh), label, font, small,
                             pick, mtype or "???",
                             self.TYPE_COLORS.get(mtype, (120, 120, 120)), detail, effect,
                             stab=bool(power and mtype) and mtype.upper() in own_types, pp=have)
            self.move_buttons.append(btn)
        from src.ui.panels import CommandButton
        from src.ui.widgets import MoveInfoPanel
        MoveButton.keyboard = self.game.keyboard
        if on_map:   # (no details box on the map: the cards and a small BACK)
            self.move_buttons.append(_owb.MapBackChip(map_back, small, self.close_move_menu))
            for btn in self.move_buttons:
                self.game.ui_manager.add_element(btn)
            return
        info_h = box.height - pad * 2 - 4 - 52 - gap
        info = MoveInfoPanel((box.right - pad - back_w, box.y + pad, back_w, info_h), list(self.move_buttons),
                             font, small)
        back = CommandButton((box.right - pad - back_w, box.y + pad + info_h + gap, back_w, 52), "BACK",
                             self.game.assets.fonts["button"], self.close_move_menu, bg_color=(120, 124, 144),
                             autosize=False)
        info.tiny = self.game.assets.fonts["small"]   # (when the rows and the effect line don't fit: widgets.MoveInfoPanel)
        self._move_info = info  # (beside the buttons, not one of them)
        self.game.ui_manager.add_element(info)
        self.move_buttons.append(back)
        for btn in self.move_buttons:
            self.game.ui_manager.add_element(btn)

    def _clear_move_buttons(self):
        for btn in self.move_buttons + [getattr(self, "_move_backdrop", None), getattr(self, "_move_info", None)]:
            if btn is not None and btn in self.game.ui_manager.elements:
                self.game.ui_manager.elements.remove(btn)
        self.move_buttons = []
        self._move_backdrop = None
        self._move_info = None

    def close_move_menu(self):
        self.form_armed = None
        self._clear_move_buttons()
        self.return_to_menu()

    def _no_pp(self, name):
        """A move with no PP left can't be picked (as in the games)."""
        self.close_move_menu()
        self.show_message([f"There's no PP left for {name.replace('-', ' ')}!"], callback=self.return_to_menu)

    def choose_move(self, name):
        if self.battle_options.get("sky"):
            from src.world import sky_battle
            if sky_battle.banned(name):   # (X: the move can't be picked up there)
                self.close_move_menu()
                self.show_message([f"{name.replace('-', ' ').title()} can't be used in a Sky Battle!"], callback=self.return_to_menu)
                return
        self._clear_move_buttons()
        self.chosen_move = name
        if self.battle_options.get("styles"):   # (S12: Agile / Strong on a mastered move - battle_styles.py)
            from src.states import battle_styles as _bs
            _bs.set_style(self, self.player_pokemon, None)
            if _bs.offer(self, name):
                return
        self.phase = "MENU"
        self.start_math_phase()

    def start_math_phase(self):
        self.phase = "BATTLE"
        self.action_menu.set_visibility(False)
        self.dialogue_box.set_visibility(False)
        from src.core import math_off
        if math_off.on(self.game):   # (12-17, math OFF: no question - the move goes as a plain right answer, no quick bonus;
            self._answer_mode, self._answer_correct = None, True   #  the next frame's tick plays the turn, as after the cheer)
            if self.math_ui:
                self.math_ui.feedback = None
                self.math_ui.set_visibility(False)
            self.phase = "ANSWER_FEEDBACK"
            return
        self.math_ui.set_visibility(True)
        self._question_at = pygame.time.get_ticks()  # hidden timer for quick-answer bonuses

    def trigger_outro(self, win):
        self.player_won = win
        if win:
            self.game.music.victory()

            if self.custom_dialogue and "player_won" in self.custom_dialogue:
                text = self.custom_dialogue["player_won"]
            else:
                all_dialogue = self.game.loader.area_data.get("TRAINER_CLASS_DIALOGUE", {})
                lines = all_dialogue.get(self.trainer_class, {}).get("player_won", [])
                default_win_text = f"Player defeated {self.trainer_name or self.trainer_class}!"
                text = random.choice(lines) if lines else default_win_text
            extra = self._shadow_after()   # (Shadow Pokemon that fought open their hearts a little)
            if self.trainer_index is not None:   # (the last of a group beaten: what they hand you - the Kimono Girls' Tidal Bell)
                try:
                    extra = list(extra or []) + self.game.story_manager.finish_trainer_group(self.game.story_manager.current_area_key, self.trainer_index)
                except Exception:
                    pass
            if extra:
                text = (list(text) if isinstance(text, list) else [text]) + extra

            self.phase = "VICTORY_TEXT"
            self.dialogue_box.is_finished = False
        else:
            if self.custom_dialogue and "player_lost" in self.custom_dialogue:
                lost_lines = self.custom_dialogue["player_lost"]
                lines = lost_lines if isinstance(lost_lines, list) else [lost_lines]
            else:
                all_dialogue = self.game.loader.area_data.get("TRAINER_CLASS_DIALOGUE", {})
                generic_lost = all_dialogue.get(self.trainer_class, {}).get("player_lost", ["..."])
                lines = [random.choice(generic_lost)]

            if self.starter_battle:
                text = lines + ["Your partner is worn out, but that was a great first battle!",
                                "Your team was healed. Time to set off on your journey!"]
            elif self.battle_options.get("loss_ok"):   # (a battle you may lose and the story goes on: Z-A's partner battle, 12-14)
                text = lines + ["Player is out of usable Pok\u00e9mon!"] + (
                    [] if isinstance(self.battle_options["loss_ok"], dict) and self.battle_options["loss_ok"].get("heal") is False
                    else ["Your team was healed."])
            elif getattr(self, "frontier", None) or getattr(self, "facility", None) or self._sky_soft_loss():  # (a Battle Frontier streak, a facility's battle, a Sky Battle with others still able: it ends, no whiting out)
                text = lines + ["Player is out of usable Pokémon!"]
            else:
                text = lines + ["Player is out of usable Pokémon!", "Player whited out!"]
            self.phase = "OUTRO"

        self.dialogue_box.reset(text)
        self.dialogue_box.set_visibility(True)
        self.action_menu.set_visibility(False)
        if self.math_ui:
            self.math_ui.set_visibility(False)

    # Each starter's first Normal-type move in its home game.
    STARTER_MOVES = {
        1: "Tackle", 4: "Scratch", 7: "Tackle", 152: "Tackle", 155: "Tackle", 158: "Scratch",
        252: "Pound", 255: "Scratch", 258: "Tackle", 387: "Tackle", 390: "Scratch", 393: "Pound",
        495: "Tackle", 498: "Tackle", 501: "Tackle", 650: "Tackle", 653: "Scratch", 656: "Pound",
        722: "Tackle", 725: "Scratch", 728: "Pound", 810: "Scratch", 813: "Tackle", 816: "Pound",
        906: "Scratch", 909: "Tackle", 912: "Pound",
    }

    def _pick_move(self, attacker, defender):
        """The opponent's choice (and a preview for the player): (name, type, effectiveness,
        category, power) for the move this Pokemon would use against the defender."""
        name = self._ai_choose(attacker, defender)
        d = movelib.info(self.game, name)
        if name in movelib.WEIGHT_MOVES:
            d = dict(d, power=movelib.weight_power(self.game, name, attacker, defender))
        else:
            d = self.mv_prepare(attacker, defender, name, d, preview=True)
        chart = TypeAdvantage(self.game.loader.area_data.get("TYPE_CHART", {}))
        eff = chart.get_multiplier(d["type"], defender.types) if (d.get("power") or 0) else 1.0
        return name, d["type"], eff, d.get("category") or "PHYSICAL", d.get("power") or 0

    def _battle_moves(self, mon):
        """The moves a Pokemon can pick from in this battle (the ones with PP left)."""
        if self.starter_battle:
            return [self.STARTER_MOVES.get(mon.id, "Tackle").upper().replace(" ", "-")]
        moves = pplib.usable_moves(self.game, mon, movelib.ensure_moves(self.game, mon))
        if not moves:
            return [movelib.STRUGGLE]  # no PP left in any move: Struggle (as in the games)
        locked = self.held_choice_lock(mon)  # (a Choice item: only the first move it picked)
        if locked in moves:
            return [locked]
        foe = (self.opponent_pokemon if mon is getattr(self, "player_pokemon", None)
               else getattr(self, "player_pokemon", None))
        if foe is not None and not any(self._move_can_affect(n, foe) for n in moves):
            return [movelib.STRUGGLE]  # nothing it knows can touch the foe: Struggle instead
        if self.battle_options.get("sky"):   # (moves that can't be used in the air: Sky Battles)
            from src.world import sky_battle
            moves = [n for n in moves if not sky_battle.banned(n)] or [movelib.STRUGGLE]
        v = self.vol(mon)
        if v.get("tormented") and len(moves) > 1 and v.get("last_move") in moves:  # (Torment: not the same move twice)
            moves = [n for n in moves if n != v.get("last_move")]
        return moves

    def _menu_moves(self, mon):
        """The FIGHT menu's moves: all four (an empty one greyed out), or Struggle when none can be used."""
        usable = self._battle_moves(mon)
        if usable == [movelib.STRUGGLE] or self.starter_battle or self.held_choice_lock(mon) in usable:
            return usable
        return list(movelib.ensure_moves(self.game, mon))

    def _spend_pp(self, mon, name):
        """Using a move spends 1 PP (2 against Pressure). A held Leppa Berry refills a move that runs out.
        Returns message lines."""
        if self.starter_battle or name == movelib.STRUGGLE or name not in (getattr(mon, "moves", None) or []):
            return []
        foe = self._foe_of(mon)
        d = movelib.info(self.game, name)
        n = 2 if foe is not None and self.ab(foe) == "PRESSURE" and d.get("target") not in (
            "user", "users-field", "user-and-allies", "all-allies") else 1
        if pplib.spend(self.game, mon, name, n) > 0:
            return []
        return self.held_pp_empty(mon, name)

    # Targets that aren't the foe: moves aimed at the user, its side or the whole field always do something
    # (Stealth Rock, Swords Dance, Reflect, Trick Room...).
    NOT_AT_FOE = ("user", "users-field", "user-and-allies", "all-allies", "ally", "user-or-ally", "entire-field",
                  "opponents-field", "all-pokemon", "fainting-pokemon")

    def _move_can_affect(self, name, defender):
        """False only when a move can never do anything to this defender (type immunity, or
        a status it can't get). Weather moves always do something, and so do moves for the user's
        side or the field (a Pokemon with only Stealth Rock and Swords Dance doesn't Struggle)."""
        if name in movelib.WEATHER_MOVES or name == movelib.STRUGGLE:
            return True
        d = movelib.info(self.game, name)
        if d.get("target") in self.NOT_AT_FOE:
            return True
        chart = TypeAdvantage(self.game.loader.area_data.get("TYPE_CHART", {}))
        foe = self._foe_of(defender) if hasattr(self, "_foe_of") else None
        if foe and self.ability_immunity(foe, defender, d):
            return False  # its ability would take it (Volt Absorb, Levitate...)
        if (d.get("power") or 0) or name in movelib.FIXED_DAMAGE or name in movelib.WEIGHT_MOVES \
                or d.get("category") != "STATUS":
            return chart.get_multiplier(d["type"], defender.types) != 0 or name in ("FOUND-POWER", "THOUSAND-ARROWS")
        if d.get("ailment") in movelib.STATUSES and d.get("category_meta") == "ailment":
            return self._status_move_works(d, defender, ignore_current=True)
        if name in movelib.TYPE_CHECKED_STATUS:
            return chart.get_multiplier(d["type"], defender.types) != 0
        return True  # (stat moves, conditions, swaps...: they can work on it)

    def _forced_move(self, mon):
        """A two-turn move charged last turn fires now, whatever was picked."""
        return getattr(self, "_charging", {}).get(id(mon))

    @staticmethod
    def _hit_count(d):
        """Hits for a multi-hit move: 2-5 at 35/35/15/15% (Gen 5+), fixed for 2-hit moves."""
        hi = d.get("max_hits")
        if not hi:
            return 1
        lo = d.get("min_hits") or hi
        if (lo, hi) == (2, 5):
            return random.choices((2, 3, 4, 5), weights=(35, 35, 15, 15))[0]
        return random.randint(lo, hi)

    def _adjust_hp(self, mon, delta, floor=0):
        """Change a battler's HP from inside a move (recoil, drain). Like the games, recoil can
        knock the user out; the faint is handled at the end of the action (_start_pending_faint).
        Heal Block (and Psychic Noise) stop HP coming back."""
        if delta > 0 and self.vol(mon).get("heal_block"):
            return
        if mon is self.player_pokemon:
            self.player_hp = max(min(floor, self.player_hp), min(self.player_max_hp, self.player_hp + delta))
            mon.current_hp = self.player_hp
        elif mon is self.opponent_pokemon:
            self.opponent_hp = max(min(floor, self.opponent_hp), min(self.opp_max_hp, self.opponent_hp + delta))
            mon.current_hp = self.opponent_hp

    def _ai_choose(self, attacker, defender):
        """Opponents pick the move that does the most damage (power x type x STAB x weather x
        accuracy); now and then they use a status or weather move instead, if it would work."""
        _own = __import__("src.world.frontier_rules", fromlist=["pick"]).ai_choose(self, attacker)   # (the Battle Palace: the Nature picks)
        if _own:
            return _own
        chart = TypeAdvantage(self.game.loader.area_data.get("TYPE_CHART", {}))
        scored = []
        for name in self._battle_moves(attacker):
            d = movelib.info(self.game, name)
            if name in movelib.WEIGHT_MOVES:
                d = dict(d, power=movelib.weight_power(self.game, name, attacker, defender))
            elif d.get("category") != "STATUS":
                d = self.mv_prepare(attacker, defender, name, d, preview=True)  # (Gyro Ball, Reversal, Hex...)
            acc = (d.get("accuracy") or 100) / 100
            if self.mv_would_fail(attacker, defender, name, d):
                score = 0
            elif name in movelib.SELF_KO and d.get("category") != "STATUS":
                score = 0 if self._hp(attacker) * 3 > self._max_hp(attacker) else d["power"] * acc  # (a last resort)
            elif self.mv_fixed_like(name) or name in ("PSYWAVE",):
                score = 50 * acc if chart.get_multiplier(d["type"], defender.types) else 0
            elif (d.get("power") or 0) > 0:
                wm = self._weather_type_mult(d["type"])
                stab = 1.5 if d["type"] in (attacker.types or []) else 1.0
                score = d["power"] * chart.get_multiplier(d["type"], defender.types) * stab * wm * acc
            elif name in movelib.FIXED_DAMAGE:
                score = 60 * acc if chart.get_multiplier(d["type"], defender.types) else 0
            elif name in movelib.WEATHER_MOVES:
                w = movelib.WEATHER_MOVES[name]
                helps = ({"RAIN": "WATER", "SUN": "FIRE", "SAND": "ROCK", "SNOW": "ICE"}.get(w) in (attacker.types or [])
                         or (w == "SHADOW_SKY" and bool(getattr(attacker, "shadow", None) or self._is_shadow_mon(attacker))))
                score = 45 if (helps and self.weather != w and not self.weather_primal) else 0
            elif self._can_inflict(d.get("ailment"), defender):
                score = 40 * acc
            else:
                score = self._status_score(name, d, attacker, defender) * acc
            if name in self.FIRST_TURN_ONLY:  # Fake Out: a sure flinch on its first turn, useless after
                score = score * 2 if self._first_turn(attacker) else 0
            if name == "PURSUIT":  # (a Pokemon likely to be pulled out is worth chasing: battle_moves.py)
                score *= self.mv_ai_pursuit_mult(attacker, defender)
            scored.append((score, name))
        scored = [x for x in scored if x[0] > 0] or scored
        scored.sort(reverse=True)
        if len(scored) > 1 and random.random() < 0.2:
            return random.choice(scored)[1]
        return scored[0][1]

    def _status_score(self, name, d, attacker, defender):
        """How much an opponent wants a status move now (0 = useless here)."""
        meta, changes = d.get("category_meta"), d.get("stat_changes") or []
        hp_share = self._hp(attacker) / max(1, self._max_hp(attacker))
        if name in HAZARDS:  # entry hazards: worth laying while the foe has Pokemon left to send out
            if self.side(defender).get(HAZARDS[name], 0) >= HAZARD_CAP[HAZARDS[name]]:
                return 0
            bench = (sum(1 for p in self.game.story_manager.player_team if p and p.current_hp > 0) - 1
                     if defender is self.player_pokemon else len(self.opponent_team) - self.current_opponent_idx - 1)
            return 35 if bench > 0 else 0
        if name in ("RAPID-SPIN", "DEFOG", "MORTAL-SPIN", "TIDY-UP") and any(self.side(attacker).get(k) for k in HAZARDS.values()):
            return 40
        if meta == "heal" or name in ("REST", "MOONLIGHT", "MORNING-SUN", "SYNTHESIS", "ROOST"):
            return 70 if hp_share < 0.4 else 0
        if d.get("ailment") == "confusion" or meta == "swagger":
            return 0 if self.vol(defender).get("confused") else 30
        if d.get("ailment") in ("leech-seed", "trap", "yawn", "infatuation"):
            return 0 if self.vol(defender).get({"leech-seed": "seeded", "trap": "trapped", "yawn": "drowsy",
                                                  "infatuation": "infatuated"}[d["ailment"]]) else 30
        if changes:
            if d.get("target") in ("user", "users-field", "user-and-allies") or all(n > 0 for _, n in changes):
                return 30 if all(self.stages(attacker).get(s, 0) < 2 for s, _ in changes) else 0
            return 25 if all(self.stages(defender).get(s, 0) > -2 for s, _ in changes) else 0
        if name in ("PROTECT", "DETECT"):
            return 10
        return 15 if usable_status(d) else 0

    def _ready_attacks(self):
        """Effectiveness previews for the HUD: the player's chosen (or first) move and the
        opponent's planned move."""
        chart = TypeAdvantage(self.game.loader.area_data.get("TYPE_CHART", {}))
        name = self.chosen_move or self._battle_moves(self.player_pokemon)[0]
        d = movelib.info(self.game, name)
        if name in movelib.WEIGHT_MOVES:
            d = dict(d, power=movelib.weight_power(self.game, name, self.player_pokemon, self.opponent_pokemon))
        else:
            d = self.mv_prepare(self.player_pokemon, self.opponent_pokemon, name, d, preview=True)
        eff = chart.get_multiplier(d["type"], self.opponent_pokemon.types) if (d.get("power") or 0) else 1.0
        self.adv_opp = eff if eff > 0 else 1.0
        (self.opponent_move, self.opponent_attack_type, eff,
         self.opponent_move_category, self.opponent_move_power) = self._pick_move(self.opponent_pokemon,
                                                                                    self.player_pokemon)
        self.adv_player = eff if eff > 0 else 1.0

    def _check_forms(self):
        """On every switch-in: extreme weather ends if its Pokemon left, then Mega/Primal changes.
        Stat stages and volatile conditions of a Pokemon that left end; entry hazards hit the new one."""
        self.forget_switched_out()
        seen = self.__dict__.setdefault("_on_field", set())
        for mon in (self.player_pokemon, self.opponent_pokemon):
            if mon and id(mon) not in seen:
                seen.add(id(mon))
                self._form_msgs.extend(self.mv_mask_form(mon))  # (Ogerpon's mask: its form, types and Ability)
                self._form_msgs.extend(self.mv_on_entry(mon))  # (Healing Wish, Lunar Dance)
                self._form_msgs.extend(self.entry_hazards(mon))
                self._form_msgs.extend(self.ability_on_entry(mon))  # Intimidate, Drizzle...
                self._form_msgs.extend(self.held_on_entry(mon))  # (a terrain seed with its terrain up, 12-02)
        seen.intersection_update({id(self.player_pokemon), id(self.opponent_pokemon)})
        self._quiz_stages()
        if self.weather_primal and self.weather_primal not in (self.player_pokemon, self.opponent_pokemon):
            self._form_msgs.append(self.WEATHER_TEXT[self.weather][2])
            self.weather, self.weather_primal, self.weather_turns = None, None, 0
        if self.starter_battle:
            return
        # A foe that can change does so at the start of the next turn (_apply_transforms), as the player's does.
        mon = self.opponent_pokemon
        form = forms.opponent_form(self.game.assets, mon, self.mega_used["opponent"]) if mon else None
        self._foe_form = form
        if mon and not form:
            self._form_msgs.extend(self._phase_open(mon))   # (a fight in phases: its first one - Ogerpon's first mask)
            self._form_msgs.extend(self.foe_tera_on_entry(mon))
            self._form_msgs.extend(self.foe_dynamax_on_entry(mon))   # (Galar's Leaders: battle_gimmicks.py)
        self._foe_out_music()

    def _foe_out_music(self):
        """The Leader's theme follows their team (Scarlet's: src/core/music.py foe_out)."""
        mu = getattr(self.game, "music", None)
        if mu is not None and hasattr(mu, "foe_out"):
            mu.foe_out(self)

    def _quiz_stages(self):
        """A quiz asked before the battle (Opal's Gym, Shield; Jordan 12-07): battle option "quiz_stages": {"flag": the quiz's
        quiz_flag, "right": [[STAT, n], ...], "wrong": [...], "right_line", "wrong_line"}. Once the flag is set, your first
        Pokemon out takes "right" if every answer was right, else "wrong" - once a battle."""
        qs = self.battle_options.get("quiz_stages")
        if not qs or not self.player_pokemon or self.__dict__.get("_quiz_applied"):
            return
        self._quiz_applied = True
        flags = getattr(self.game.story_manager, "story_flags", {}) or {}
        if not flags.get(qs.get("flag")):
            return
        key = "right" if flags.get(qs["flag"] + "_perfect") else "wrong"
        if qs.get(key + "_line"):
            self._form_msgs.append(qs[key + "_line"])
        self._form_msgs.extend(self.change_stages(self.player_pokemon, [list(c) for c in qs.get(key) or []]))

    def _turn_quiz(self):
        """A question at the end of a turn (Opal's Gym, Shield; Jordan 12-10): battle option "turn_quiz": [{"turn": n, "q",
        "options": [two answers], "right": [the right answers' indexes], "right_stages": [[STAT, n], ...], "wrong_stages",
        "right_line", "wrong_line"}]. Each is asked once, at the end of its turn (or the first turn end after it, if a
        knockout ended that one); the answer raises or lowers your Pokemon's stats. True if a question is up."""
        asked = self.__dict__.setdefault("_turn_quiz_asked", set())
        q = next((i for i, q in enumerate(self.battle_options.get("turn_quiz") or [])
                  if i not in asked and self.turn_count >= q.get("turn", 1)), None)
        if q is None or not self.player_pokemon or self.player_hp <= 0 or self.opponent_hp <= 0:
            return False
        asked.add(q)
        q = self.battle_options["turn_quiz"][q]
        self.phase = "QUIZ_PROMPT"
        self._place_yes_no()
        for k, btn in enumerate((self.btn_yes, self.btn_no)):
            btn.text = q["options"][k]
            btn.callback = (lambda k=k: self._turn_quiz_answer(q, k))
            btn.set_visibility(True)
        self.action_menu.set_visibility(False)
        if self.math_ui:
            self.math_ui.set_visibility(False)
        self._turn_quiz_q = q["q"]
        self.dialogue_box.reset(q["q"])
        self.dialogue_box.callback = None
        self.dialogue_box.set_visibility(True)
        return True

    def _turn_quiz_answer(self, q, k):
        self.btn_yes.set_visibility(False)
        self.btn_no.set_visibility(False)
        key = "right" if k in q.get("right", []) else "wrong"
        lines = ([q[key + "_line"]] if q.get(key + "_line") else []) +             self.change_stages(self.player_pokemon, [list(c) for c in q.get(key + "_stages") or []])
        log = self.__dict__.setdefault("turn_quiz_log", [])   # (for the checks: which were answered right)
        log.append(key == "right")
        self.phase = "RESOLVE_TURN"
        self.dialogue_box.reset(lines or ["..."])
        self.dialogue_box.set_visibility(True)
        self.feedback_timer = 30

    def _start_form_weather(self, mon):
        """Primal Groudon/Kyogre and Mega Rayquaza bring extreme weather. Returns its message."""
        weather = forms.form_weather(mon)
        if not weather:
            return []
        self.weather, self.weather_turns, self.weather_primal = weather, 0, mon
        self._weather_announced = True
        return [self.WEATHER_TEXT[weather][0]]

    def player_form_option(self):
        """The Mega/Primal form the player's active Pokemon can take now, or None."""
        if self.starter_battle or not self.player_pokemon:
            return None
        used = getattr(self, "mega_used", {}).get("player", False)
        return forms.player_form(self.game.assets, self.player_pokemon,
                                 self.game.story_manager.inventory, used)

    def player_form_options(self):
        """Every one it can take (two with both a species' stones: Charizard X and Y, Lucario and Lucario Z)."""
        if self.starter_battle or not self.player_pokemon:
            return []
        return forms.player_forms(self.game.assets, self.player_pokemon, self.game.story_manager.inventory,
                                  getattr(self, "mega_used", {}).get("player", False))

    def activate_player_form(self, form=None):
        """MEGA / PRIMAL button: then pick a move and answer as usual. The change comes first when the turn plays
        out (Jordan, 11-08); it isn't a turn of its own. BACK from the moves takes it back."""
        form = form or self.player_form_option()
        if not form or self.phase != "MENU":
            return
        self.form_armed = form
        self.open_move_menu()

    form_armed = None
    _foe_form = None

    def _apply_transforms(self):
        """Before anyone moves: whoever's changing form changes, the faster first (a tie is a coin flip)."""
        queue = []
        if self.form_armed:
            queue.append(("player", self.player_pokemon, self.form_armed))
        if self._foe_form:
            queue.append(("opponent", self.opponent_pokemon, self._foe_form))
        self.form_armed, self._foe_form = None, None
        random.shuffle(queue)
        queue.sort(key=lambda q: -self._speed(q[1]))
        for side, mon, form in queue:
            lines = forms.apply_form(self.game.assets, mon, form)
            self.mega_used[side] = True
            lines = lines if side == "player" else ["Foe " + lines[0]] + lines[1:]
            self._form_msgs.extend(lines + self._start_form_weather(mon))
            if form.get("ability"):   # (its new Ability starts as it changes: Electric Surge, Trace, Intimidate..., 12-12)
                self._form_msgs.extend(self.ability_on_entry(mon))
            if side == "player":
                self._ready_attacks()
                self.setup_action_menu()
                self.action_menu.set_visibility(False)

    def setup_battle_matchup(self, reset_opponent_hp=True):
        # Real HP at each Pokemon's level; Dynamax raid bosses have double HP. (Set before the switch-in effects:
        # entry hazards hurt the Pokemon that just came out, not the one that left: Jordan, 11-17.)
        self.player_max_hp = self.player_pokemon.get_max_hp()
        foe = self.opponent_pokemon
        from src.world import paldea_raids   # (a Tera Raid boss: its own row's HP; F9 12-12)
        self.opp_hp_mult = paldea_raids.hp_mult(foe) if getattr(foe, "tera_row", None) else \
            forms.DYNAMAX_HP_MULT if getattr(foe, "raid_stage", None) else 1   # (a Dynamax from the button doubles its own: dynamax.py)
        self.opp_max_hp = foe.get_max_hp() * self.opp_hp_mult
        self.player_hp = max(0, self.player_pokemon.current_hp)
        if reset_opponent_hp:
            self.opponent_hp = self.opp_max_hp
        self._check_forms()
        self._ready_attacks()

    def _after_entry_lines(self):
        """After the switch-in lines (hazards, Intimidate...): a Pokemon the hazards knocked out faints now,
        else back to the menu."""
        if (self.player_hp <= 0 or self.opponent_hp <= 0) and self._start_pending_faint():
            return
        self.return_to_menu()

    # ---- Weather (modern rules: lasts 5 turns, 8 with the matching rock) ----
    WEATHER_ROCKS = {"RAIN": "DAMP_ROCK", "SUN": "HEAT_ROCK", "SAND": "SMOOTH_ROCK", "SNOW": "ICY_ROCK"}
    WEATHER_TEXT = {
        "RAIN": ("It started to rain!", "Rain continues to fall.", "The rain stopped."),
        "SUN": ("The sunlight turned harsh!", "The sunlight is strong.", "The harsh sunlight faded."),
        "SAND": ("A sandstorm kicked up!", "The sandstorm rages.", "The sandstorm subsided."),
        "SNOW": ("It started to snow!", "Snow continues to fall.", "The snow stopped."),
        # Extreme weather from Primal Groudon, Primal Kyogre and Mega Rayquaza: lasts while they're out.
        "HARSH_SUN": ("The sunlight turned extremely harsh!", "The sunlight is extremely harsh.",
                      "The extremely harsh sunlight faded!"),
        "HEAVY_RAIN": ("A heavy rain began to fall!", "The heavy rain continues.", "The heavy rain has lifted!"),
        "SHADOW_SKY": ("A shadowy aura filled the sky!", "The shadowy aura continues.", "The shadowy aura faded away!"),
        "STRONG_WINDS": ("Mysterious strong winds are protecting Flying-type Pokemon!",
                         "The mysterious strong winds blow on.", "The mysterious strong winds have dissipated!"),
    }
    FIZZLE_TEXT = {"HARSH_SUN": "The Water-type attack evaporated in the extremely harsh sunlight!",
                   "HEAVY_RAIN": "The Fire-type attack fizzled out in the heavy rain!"}
    SAND_IMMUNE = {"ROCK", "GROUND", "STEEL"}

    def _init_area_weather(self):
        """Weather from the current area: a short spell at the start of battle, not permanent."""
        if self.starter_battle:
            return
        # Fixed area weather, Galar's daily Wild Area weather, or today's seasonal weather.
        from src.world import seasons
        weather = seasons.area_weather(self.game, self.game.story_manager.current_area_key)
        if weather in self.WEATHER_ROCKS:
            self.set_weather(weather)
        __import__("src.world.frontier_arcade", fromlist=["field_start"]).field_start(self)   # (Sinnoh's Battle Arcade: the board's weather / Trick Room)
        self._weather_announced = False

    FIELDS = {"rock": ("weather", "SAND"), "water": ("weather", "RAIN"), "ice": ("weather", "SNOW"),
              "grass": ("terrain", "grassy"), "electric": ("terrain", "electric"), "plain": (None, None)}

    def field_change(self, kos):
        """Drake's stadium ("field_changes": [{"after_kos": n, "field": rock / water / grass / ice, "line"}], Orange
        12-13, the anime's Pummelo Stadium): when his n-th Pokemon has gone down, the field turns over - a weather or a
        terrain that lasts until the next change. Returns its lines."""
        for c in self.battle_options.get("field_changes") or []:
            if int(c.get("after_kos", -1)) != int(kos):
                continue
            kind, what = self.FIELDS.get(c.get("field"), (None, None))
            f = self.field()
            f.pop("terrain", None)
            if not self.weather_primal:
                self.weather, self.weather_turns = None, 0
            if kind == "weather" and not self.weather_primal:
                self.weather, self.weather_turns = what, 99
            elif kind == "terrain":
                f["terrain"] = (what, 99)
            return [c.get("line") or "The field changed!"]
        return []

    def set_weather(self, weather):
        self.weather = weather
        has_rock = self.game.story_manager.inventory.get(self.WEATHER_ROCKS.get(weather), 0) > 0
        self.weather_turns = 8 if has_rock else 5

    def summon_weather(self, rock_item):
        """Use a weather rock from the Bag: once per battle. Returns the battle message."""
        weather = next(w for w, rock in self.WEATHER_ROCKS.items() if rock == rock_item)
        self.weather_summoned = True
        if self.weather_primal:
            return "The extreme weather can't be changed!"
        self._weather_announced = True
        self.set_weather(weather)
        return self.WEATHER_TEXT[weather][0]

    def _weather_type_mult(self, attack_type):
        """Rain and sun power up or weaken the move itself."""
        if self.weather == "RAIN":
            return {"WATER": 1.5, "FIRE": 0.5}.get(attack_type, 1.0)
        if self.weather == "SUN":
            return {"FIRE": 1.5, "WATER": 0.5}.get(attack_type, 1.0)
        if self.weather == "HARSH_SUN":
            return {"FIRE": 1.5, "WATER": 0.0}.get(attack_type, 1.0)
        if self.weather == "HEAVY_RAIN":
            return {"WATER": 1.5, "FIRE": 0.0}.get(attack_type, 1.0)
        if self.weather == "SHADOW_SKY":   # (XD: Shadow moves grow stronger under the shadowy sky)
            return 1.5 if attack_type == "SHADOW" else 1.0
        return 1.0

    def _weather_mult(self, attack_type, defender, attacker=None):
        if not self.weather:
            return 1.0
        if self.weather in ("RAIN", "SUN", "HARSH_SUN", "HEAVY_RAIN") and any(   # (a Utility Umbrella: rain and sun leave its
                m is not None and (getattr(self, "held", None) and self.held(m)) == "UTILITY_UMBRELLA" for m in (attacker, defender)):
            return 1.0                                                         #  holder's moves, and moves at it, as they are)
        mult = self._weather_type_mult(attack_type)
        defender_types = defender.types if defender else []
        if (self.weather == "STRONG_WINDS" and "FLYING" in defender_types
                and attack_type in ("ELECTRIC", "ICE", "ROCK")):
            mult *= 0.5  # Delta Stream: Flying's weaknesses are cancelled
        return mult

    def _status_chip(self):
        """Burn takes 1/16, poison 1/8 and Toxic n/16 of max HP at the end of the turn (it can KO)."""
        out = []
        mine = self.player_pokemon
        if getattr(mine, "status", None) and affection.shakes_off_status(mine):
            out.append(affection.CURE_TEXT.format(n=mine.display_name.upper(),
                                                  s=affection.STATUS_NAME.get(mine.status, "status")))
            mine.cure_status()
        for side in ("player", "opponent"):
            mon = self.player_pokemon if side == "player" else self.opponent_pokemon
            st = getattr(mon, "status", None)
            if st not in ("burn", "poison", "toxic"):
                continue
            max_hp = self.player_max_hp if side == "player" else self.opp_max_hp
            hp = self.player_hp if side == "player" else self.opponent_hp
            if st == "toxic":  # badly poisoned: 1/16, 2/16, 3/16... (counter restarts each battle)
                counts = self.__dict__.setdefault("_toxic_counts", {})
                counts[id(mon)] = min(15, counts.get(id(mon), 0) + 1)
                chip = min(max(1, max_hp * counts[id(mon)] // 16), hp)
            else:
                chip = min(max(1, max_hp // (16 if st == "burn" else 8)), hp)
            chip, healed = self.ability_status_chip(mon, st, chip)  # Poison Heal, Magic Guard
            if healed:
                out.append(healed)
            if chip <= 0:
                continue
            label = mon.display_name.upper() if side == "player" else f"Foe {mon.display_name.upper()}"
            if side == "player":
                self.player_hp -= chip
                mon.current_hp = self.player_hp
            else:
                self.opponent_hp -= chip
                mon.current_hp = self.opponent_hp
            out.append(f"{label} is hurt by its {'burn' if st == 'burn' else 'poison'}! It lost {chip} HP.")
            explained = self.__dict__.setdefault("_status_explained", set())
            if st not in explained:  # the first time in a battle: what the status does
                explained.add(st)
                out.append(self.STATUS_HELP[st])
        for mon in (self.player_pokemon, self.opponent_pokemon):   # (held Leftovers: a sixteenth of its HP back, while it's standing and hurt)
            out += self.held_end_of_turn(mon)
            if hasattr(self, "_shadow_end_of_turn"):   # (Orre G6: Reverse Mode's chip, and going into it)
                out += self._shadow_end_of_turn(mon)
        from src.states import battle_paradox as _px   # (Protosynthesis / Quark Drive on or off as the sun / terrain comes and goes)
        out += _px.end_of_turn(self, [m for m in (self.player_pokemon, self.opponent_pokemon) if m is not None])
        if self.battle_options.get("styles"):   # (S12: frostbite's 1/12; Drowsy and Frostbite wear off)
            from src.states import battle_styles as _bs
            if _bs.statuses(self):
                out += _bs.end_of_turn(self, [m for m in (self.player_pokemon, self.opponent_pokemon) if m is not None])
        return out + self.held_after_action()  # (a berry, if the damage put it in a pinch)

    STATUS_HELP = {"burn": "A burn takes 1/16 of its HP at the end of every turn and weakens its physical moves.",
                   "poison": "Poison takes 1/8 of its HP at the end of every turn.",
                   "toxic": "Bad poison takes more HP every turn it stays in battle."}

    def _count_weather_on_faint(self):
        """A knockout still ends the turn: the weather counts down so it can't outlast its
        turns across switch-ins, and the Pokemon still standing takes its burn or poison damage
        (Jordan, 11-03; the fainted one has no HP left to lose). Returns the lines."""
        if self._turn_end_done:
            return []
        self._turn_end_done = True
        lines = []
        if self.weather and not self.weather_primal:
            self.weather_turns -= 1
            if self.weather_turns <= 0:
                lines.append(self.WEATHER_TEXT[self.weather][2])
                self.weather = None
        return lines + self._status_chip()  # (a KO from it faints after this one: _start_pending_faint)

    def _weather_end_of_turn(self):
        """Sandstorm chip, then count the weather down, then status damage. Returns messages."""
        if not self.weather:
            return self._status_chip()
        if self.weather_primal:
            return [self.WEATHER_TEXT[self.weather][1]] + self._status_chip()
        messages = []
        self.weather_turns -= 1
        if self.weather_turns <= 0:
            messages.append(self.WEATHER_TEXT[self.weather][2])
            self.weather = None
            return messages + self._status_chip()
        messages.append(self.WEATHER_TEXT[self.weather][1])
        if self.weather in ("SAND", "SHADOW_SKY"):
            # Sand chip can knock a Pokemon out; _start_pending_faint handles it. (The shadowy sky hurts every Pokemon
            # that isn't a Shadow Pokemon instead: XD.)
            for side in ("player", "opponent"):
                mon = self.player_pokemon if side == "player" else self.opponent_pokemon
                if self.weather == "SHADOW_SKY":
                    if self._is_shadow_mon(mon) or self.held_weather_proof(mon):
                        continue
                elif self.SAND_IMMUNE & set(mon.types or []) or self.ability_sand_proof(mon) or self.held_weather_proof(mon):
                    continue
                max_hp = self.player_max_hp if side == "player" else self.opp_max_hp
                hp = self.player_hp if side == "player" else self.opponent_hp
                chip = min(max(1, max_hp // 16), hp)
                if chip <= 0:
                    continue
                if side == "player":
                    self.player_hp -= chip
                    self.player_pokemon.current_hp = self.player_hp
                    messages.append(f"{mon.display_name.upper()} is buffeted by the sandstorm!" if self.weather == "SAND"
                                    else f"{mon.display_name.upper()} is hurt by the shadowy aura!")
                else:
                    self.opponent_hp -= chip
                    self.opponent_pokemon.current_hp = self.opponent_hp
                    messages.append(f"Foe {mon.display_name.upper()} is buffeted by the sandstorm!" if self.weather == "SAND"
                                    else f"Foe {mon.display_name.upper()} is hurt by the shadowy aura!")
        return messages + self._status_chip()

    WEATHER_TINT = {"RAIN": (40, 70, 140, 50), "SUN": (255, 200, 60, 45),
                    "SAND": (190, 150, 80, 70), "SNOW": (220, 235, 255, 60),
                    "HARSH_SUN": (255, 110, 30, 80), "HEAVY_RAIN": (20, 40, 110, 90),
                    "STRONG_WINDS": (120, 200, 150, 50), "SHADOW_SKY": (70, 20, 90, 80)}

    def _is_shadow_mon(self, mon):
        from src.world import shadow
        return mon is not None and (bool(getattr(mon, "shadow", None)) or shadow.is_shadow(self.game, mon))

    def _draw_weather(self, screen):
        """Tint the battlefield, drift a few particles, and show the turns left."""
        if not self.weather:
            return
        field_h = Utils.get_full_dialogue_rect(self.game).top
        w = self.game.width
        tint = pygame.Surface((w, field_h), pygame.SRCALPHA)
        tint.fill(self.WEATHER_TINT[self.weather])
        t = pygame.time.get_ticks()
        rng = random.Random(7)
        for _ in range(60):
            x0, y0 = rng.randrange(w), rng.randrange(field_h)
            if self.weather in ("RAIN", "HEAVY_RAIN"):
                x, y = (x0 - t // 6) % w, (y0 + t // 2) % field_h
                pygame.draw.line(tint, (180, 200, 255, 150), (x, y), (x - 4, y + 14), 2)
                if self.weather == "HEAVY_RAIN":
                    x2 = (x + w // 2) % w
                    pygame.draw.line(tint, (200, 215, 255, 150), (x2, y), (x2 - 5, y + 18), 3)
            elif self.weather == "STRONG_WINDS":
                x, y = (x0 + t // 2) % w, y0
                pygame.draw.line(tint, (230, 255, 240, 140), (x, y), (x + 40, y - 3), 2)
            elif self.weather == "SNOW":
                x, y = (x0 + t // 40) % w, (y0 + t // 12) % field_h
                pygame.draw.circle(tint, (255, 255, 255, 200), (x, y), 3)
            elif self.weather == "SAND":
                x, y = (x0 + t // 3) % w, (y0 + t // 20) % field_h
                pygame.draw.circle(tint, (140, 100, 50, 180), (x, y), 2)
        screen.blit(tint, (0, 0))
        label = (self.weather.replace("_", " ") if self.weather_primal
                 else f"{self.weather}  {self.weather_turns}")
        text = self.game.assets.fonts["tiny"].render(label, True, WHITE)
        box = text.get_rect(midtop=(w // 2, 102 if self.__dict__.get("boss_title") else 16)).inflate(16, 8)   # (under a boss's bar)
        pygame.draw.rect(screen, BLACK, box, border_radius=6)
        screen.blit(text, text.get_rect(center=box.center))

    def _calculate_damage(self, attacker, defender, power, effectiveness, weather=1.0, category="PHYSICAL",
                          move_type=None, defender_max_hp=None, crit_stage=0):
        """One hit with the games' damage formula (src/pokemon/balance.py): levels, the
        Attack/Defense (or Sp. Atk/Sp. Def) stats at those levels, move power, weather,
        crits, the 85-100% roll, STAB and type."""
        special = category == "SPECIAL"
        cur = getattr(self, "_cur_move", None)
        mname = cur[0] if cur else None
        # Whose stat, and which (battle_moves.py): Foul Play uses the target's Attack, Body Press the user's
        # Defense, Psyshock / Psystrike / Secret Sword the target's Defense; Power Trick / Split's numbers.
        a_mon = defender if mname == "FOUL-PLAY" else attacker
        a_stat = "DEFENSE" if mname == "BODY-PRESS" else "SPATK" if special else "ATTACK"
        d_stat = "DEFENSE" if not special or mname in TARGET_DEFENSE else "SPDEF"
        attack = self._bstat(a_mon, a_stat) * self.ability_attack_mult(attacker, special)
        wonder = bool(self.field().get("wonder_room"))  # Wonder Room: Defense and Sp. Def swap
        defense = self._bstat(defender, d_stat if not wonder else ("SPDEF" if d_stat == "DEFENSE" else "DEFENSE")) \
            * self.ability_defense_mult(attacker, defender, d_stat == "SPDEF")
        if cur:  # the abilities that power up the move (Technician, Blaze, Iron Fist...)
            power = max(1, int(power * self.ability_power_mult(attacker, defender, cur[0], cur[1])
                               * self.terrain_power_mult(attacker, defender, cur[1])))
        types = defender.types or []
        if move_type == "SHADOW":   # (XD's Shadow moves: x2 on ordinary Pokemon - the chart - but x0.5 on Shadow ones)
            from src.world import shadow
            effectiveness = shadow.damage_mult(self.game, attacker, defender, move_type)
        sol = self.ab(attacker) == "MEGASOL"   # (Mega Sol: its moves see harsh sunlight, not sand or snow)
        if d_stat == "SPDEF" and self.weather == "SAND" and "ROCK" in types and not sol:
            defense = defense * 3 // 2  # sandstorm: Rock types' Sp. Def x1.5
        if d_stat == "DEFENSE" and self.weather == "SNOW" and "ICE" in types and not sol:
            defense = defense * 3 // 2  # snow: Ice types' Defense x1.5
        crit = None
        roll = None
        mode = getattr(self, "_answer_mode", None) if attacker is self.player_pokemon else None
        if mode == "crit":
            crit_stage = (crit_stage or 0) + 1
        crit_stage = (crit_stage or 0) + self.vol(attacker).get("focus", 0)  # Focus Energy
        crit_stage += self.held_crit(attacker)  # the Stick, held by Farfetch'd
        crit_stage, no_crit = self.ability_crit(attacker, defender, crit_stage)  # Super Luck, Battle Armor
        base = balance.CRIT_STAGES[max(0, min(int(crit_stage or 0), 3))]
        if attacker is self.player_pokemon:  # 5 hearts of affection: crits twice as often
            crit = random.random() < min(1.0, affection.crit_chance(attacker, base))
        else:
            crit = random.random() < base
        if self.vol(attacker).get("laser_focus"):
            crit = True
        if not crit and getattr(self, "_hyper_rush", None) is attacker and random.random() < 0.9:
            crit = True   # (Orre G6: Shadow Rush in Hyper Mode - a second 90% chance to crit, Colosseum)
        if no_crit or self.side(defender).get("lucky_chant"):
            crit = False
        # Stat stages (a critical hit ignores the attacker's drops and the defender's boosts).
        if not self.ability_ignores_stages(defender, attacker):  # (Unaware ignores the other's stages)
            attack = attack * self.stat_mult(a_mon, a_stat, crit, True)
        if not self.ability_ignores_stages(attacker, defender) and mname not in IGNORE_DEF_STAGES:  # (Sacred Sword...)
            defense = defense * self.stat_mult(defender, d_stat, crit, False)
        if mode == "weak":
            roll = random.randint(*self.WEAK_ROLL)
        elif mode == "max_roll":
            roll = 100
        if roll is None and self.starter_battle:  # (the opening rival battle leans your way, Jordan 11-15: your hits roll high, the rival's low)
            roll = random.randint(*(self.STARTER_PLAYER_ROLL if attacker is self.player_pokemon else self.STARTER_RIVAL_ROLL))
        stab = self.stab_mult(attacker, move_type)  # (Terastal: the old types too, 2x on a shared one)
        dmg, self._last_was_crit = balance.damage(
            self._level(attacker), power, attack, defense,
            stab=stab > 1, effectiveness=effectiveness, weather=weather,
            crit=crit, crit_stage=crit_stage, roll=roll)
        if dmg and stab > 1.5:
            dmg = max(1, int(dmg * stab / 1.5))
        if dmg and cur:  # Thick Fat, Multiscale, Filter, Adaptability, Tinted Lens, Sniper...
            dmg = max(1, int(dmg * self.ability_final_mult(attacker, defender, cur[0], cur[1], effectiveness,
                                                           self._last_was_crit, self.stab_mult(attacker, move_type) > 1)))
        foe_side = self.side(defender)
        if dmg and not self._last_was_crit and not self.ability_ignores_guard(attacker) and (foe_side.get("aurora_veil") or foe_side.get(
                "light_screen" if special else "reflect")):
            dmg = max(1, dmg // 2)  # Reflect / Light Screen / Aurora Veil
        if dmg and ((move_type == "ELECTRIC" and self.field().get("mud_sport"))
                    or (move_type == "FIRE" and self.field().get("water_sport"))):
            dmg = max(1, dmg // 3)
        if mode and weather != 0:
            self._answer_used = mode if mode != "crit" or self._last_was_crit else None
        return dmg

    def setup_math_ui(self):
        if hasattr(self, "math_ui") and self.math_ui in self.game.ui_manager.elements:
            self.game.ui_manager.elements.remove(self.math_ui)

        def callback(index):
            self._answer_feedback(index)

        self.math_ui = MathBattleUI(self.game, self.problem_str, self.options, callback)
        self.game.ui_manager.add_element(self.math_ui)
        self.math_ui.set_visibility(False)

    PRAISE = ("Great job!", "You got it!", "Awesome!", "Correct!", "Super!")
    QUICK_MS = 2000
    QUICK_BONUSES = ("max_roll", "crit", "flinch")
    WEAK_ROLL = (75, 85)       # a wrong answer: below the usual 85-100% damage roll
    STARTER_PLAYER_ROLL = (94, 100)   # the opening rival battle (starter_battle): your hits from the top of the 85-100% roll...
    STARTER_RIVAL_ROLL = (85, 90)     # ...the rival's from the bottom
    WRONG_ANSWER_CAP = 49      # ...and at most 49% of the foe's max HP per move
    QUICK_FLINCH = 30          # % chance the quick-answer flinch bonus works
    FEEDBACK_FRAMES = {True: 16, False: 24}  # ~0.6 s / ~1 s at 25 FPS

    def _answer_feedback(self, index):
        """A short beat before the turn: cheer a right answer, kindly show the right one
        after a wrong answer. Taps are ignored until it's over."""
        if self.phase == "ANSWER_FEEDBACK":
            return
        correct = self.options[index] == self.correct_ans
        self.game.story_manager.note_answer(self.problem_str, correct, pygame.time.get_ticks() - getattr(self, "_question_at", 0) < self.QUICK_MS)
        right_index = self.options.index(self.correct_ans) if self.correct_ans in self.options else index
        elapsed = pygame.time.get_ticks() - getattr(self, "_question_at", 0)
        # A wrong answer weakens the move; a right one in under 2 s may earn a bonus.
        self._answer_mode = None if correct else "weak"
        if correct and elapsed < self.QUICK_MS:
            self._answer_mode = random.choice(self.QUICK_BONUSES)
        text = random.choice(self.PRAISE) if correct else f"Nice try! It was {self.correct_ans}."
        self.math_ui.feedback = {"index": index, "right": right_index, "correct": correct, "text": text,
                                 "frames": self.FEEDBACK_FRAMES[correct], "total": self.FEEDBACK_FRAMES[correct]}
        self._answer_correct = correct
        self.phase = "ANSWER_FEEDBACK"
        snd = getattr(self.game.assets, "ui_sfx", {}).get("correct" if correct else "wrong")
        if snd:
            snd.play()

    def _tick_answer_feedback(self):
        fb = getattr(self.math_ui, "feedback", None)
        if not fb:
            self._crowd_then_turn(getattr(self, "_answer_correct", False))
            return
        fb["frames"] -= 1
        if fb["frames"] <= 0:
            self.math_ui.feedback = None
            self._crowd_then_turn(fb["correct"])

    CROWD_RIGHT, CROWD_WRONG = 3, 2   # (answers in a row that get the crowd cheering: yours right, or wrong for the foe)

    def crowd_cheer(self, side):
        """The crowd behind one side ("player" / "foe"): its Pokemon out raise their better attack. The lines to say."""
        mons = (getattr(self, "p_slots", None) or [self.player_pokemon]) if side == "player" else (getattr(self, "o_slots", None) or [self.opponent_pokemon])
        mons = [m for m in mons if m is not None and m.current_hp > 0]
        if not mons:
            return []
        lines = ["The crowd goes wild for you!" if side == "player" else "The crowd cheers for your opponent!"]
        for mon in mons:
            stat = "ATTACK" if mon.get_stat("ATTACK") >= mon.get_stat("SPATK") else "SPATK"
            lines.extend(self.change_stages(mon, [[stat, 1]]))
        return lines

    def _crowd_then_turn(self, correct):
        """A watching crowd (battle_options "crowd": Ryme's concert stage, Paldea 12-08): our take on Scarlet's cheers - a
        run of right answers and they cheer you on (your Pokemon out raise their better attack), a run of wrong ones and
        they cheer the foe's instead (a knockout gets a cheer too, for the side that scored it: battle_double's faints,
        F10 12-13). Then the turn as ever."""
        lines = []
        from src.core import math_off
        if self.battle_options.get("crowd") and not math_off.on(self.game):   # (math OFF: no answers, no runs of them to cheer)
            run = self.__dict__.setdefault("_crowd_run", {"right": 0, "wrong": 0})
            run["right"], run["wrong"] = (run["right"] + 1, 0) if correct else (0, run["wrong"] + 1)
            side = None
            if run["right"] >= self.CROWD_RIGHT:
                run["right"], side = 0, "player"
            elif run["wrong"] >= self.CROWD_WRONG:
                run["wrong"], side = 0, "foe"
            if side:
                lines = self.crowd_cheer(side)
        if lines:
            self.show_message(lines, callback=lambda: self.resolve_turn(correct))
        else:
            self.resolve_turn(correct)

    def setup_action_menu(self):
        form = self.player_form_option()
        two = self.player_form_options() if form else []   # (both its stones: a button each, 12-12)
        self.action_menu = BattleActionMenu(
            self.game,
            self.player_pokemon.display_name,
            on_math=lambda: self.open_move_menu(),
            on_pkdex=lambda: self._open_bag(),
            on_pkmn=lambda: self.open_party_menu(),
            on_run=lambda: self.handle_run(),
            on_mega=self.activate_player_form if form else None,
            mega_label="PRIMAL" if form and form["form"] == "primal" else forms.button_label(form) if len(two) > 1 else "MEGA",
            extra=[(forms.button_label(f), lambda f=f: self.activate_player_form(f), theme.MEGA) for f in two[1:]]
            + ([("Z-MOVE", self.activate_z, (230, 170, 40))] if self.z_option() else [])
            + ([("TERA", self.activate_tera, (90, 190, 220))] if self.tera_option() else [])
            + self.dynamax_button()
            + self._noble_buttons(),
        )
        self.action_menu.set_visibility(True)
        self._shadow_menu()

        if hasattr(self, 'game') and self.game.ui_manager:

            self.game.ui_manager.elements = [e for e in self.game.ui_manager.elements if not isinstance(e, BattleActionMenu)]
            self.game.ui_manager.add_element(self.action_menu)

    def _noble_buttons(self):
        """A Noble's BALM button (Hisui: src/world/noble.py)."""
        if getattr(self.opponent_pokemon, "tera_row", None):   # (a Tera Raid's CHEER)
            from src.world import paldea_raids
            return paldea_raids.menu_buttons(self)
        if not getattr(self, "noble", None):
            return []
        from src.world import noble as _noble
        return _noble.menu_buttons(self)

    def _open_bag(self):
        if getattr(self, "battle_options", {}).get("no_bag"):   # (a "no_bag" battle: no items - the fan game's Kaizo House, Orre G7b 12-14)
            self.show_message(["Items can't be used in this battle!"], callback=self.return_to_menu)
            return
        from src.states.systems import BagState
        self.game.change_state(BagState(self.game, self, context="battle"))

    def on_item_used(self):
        """Called when an item is used from the bag during battle. Triggers opponent turn."""
        self.phase = "RESOLVE_TURN"
        self.mv_turn_start({})
        self.turn_actions = [self.opponent_attack]
        self._turn_end_done = False
        self.game.change_state(self)

    def show_message(self, text, callback=None):
        self.phase = "MESSAGE"
        self.dialogue_box.reset(text)
        self.dialogue_box.callback = callback
        self.dialogue_box.set_visibility(True)
        self.action_menu.set_visibility(False)
        self.math_ui.set_visibility(False)

    def _get_play_state_instance(self):
        """Helper to get or create a PlayState instance for returning to overworld."""
        from src.states.overworld import PlayState
        if self.game.states.get("play"):
            return self.game.states["play"]
        else:
            return PlayState(self.game)

    def _back_to_map(self):
        """The map a wild battle goes back to: the route's walk as it was, or, for a battle begun on a town's
        walked map ("back_to_town": fishing from its shore, 11-17), that town, where you stood."""
        state = self._map_to_go_back_to()
        if self.game.story_manager.get_current_region() == "PALDEA":   # (the materials a beaten wild Pokemon drops; F9 12-12)
            from src.world import paldea_lp
            from src.world import paldea_tera   # (a wild Tera Pokemon's League Points; gone till midnight - 12-15)
            said = " ".join(t for t in (paldea_lp.battle_over(self), paldea_tera.over(self)) if t)
            if said and hasattr(state, "flash"):
                state.flash(said, 150)
        return state

    def _map_to_go_back_to(self):
        if getattr(self, "back_to_town", False):
            from src.states.overworld import CityState
            self.game.states["city"] = CityState(self.game)
            return self.game.states["city"]
        from src.states.overworld import PlayState
        next_state = self._get_play_state_instance()
        if hasattr(self, 'play_state_data') and self.play_state_data:
            next_state = PlayState(self.game, restore_data=self.play_state_data)
            self.game.states["play"] = next_state
        return next_state

    def _evolve_then(self, next_state):
        """A party Pokemon ready to evolve does so first (True: the evolution scene has taken over)."""
        if hasattr(next_state, "check_for_evolution"):
            return next_state.check_for_evolution()
        from src.states.overworld import evolve_ready_party
        return evolve_ready_party(self.game, next_state)

    # ---- Totem Pokemon (Sun/Moon, Ultra Sun/Ultra Moon trials; Jordan 11-30, kanto_handoff/questions/ALOLA.md 14) ----
    # A story battle's "totem": {"aura": {"DEF": 2, ...}, "ally": {"id", "level", "moves"}, "ally2": {...}}. The Totem opens
    # cloaked in its aura (stat stages); on its first turn it calls its ally, and a second ally once it's down to two
    # thirds of its HP. The battle stays one on one, as the wild S.O.S. calls do (_try_sos_call): each ally waits and
    # steps in after the Totem. Story battles are fought like a trainer's, so the Totem can't be caught.
    TOTEM_STATS = {"ATK": "ATTACK", "DEF": "DEFENSE", "SPA": "SPATK", "SPD": "SPDEF", "SPE": "SPEED", "ACC": "ACCURACY",
                   "EVA": "EVASION"}

    def _totem_open(self):
        """The Totem's aura as the battle opens: its lines, once (None otherwise)."""
        t = getattr(self, "totem", None)
        if not t or getattr(self, "_totem_opened", False) or not self.opponent_team:
            return None
        self._totem_opened = True
        mon = self.opponent_team[0]
        changes = [[self.TOTEM_STATS.get(str(k).upper(), str(k).upper()), int(n)] for k, n in (t.get("aura") or {}).items()]
        return [f"{self._label(mon)} is cloaked in a mysterious power!"] + (self.change_stages(mon, changes) if changes else [])

    # A fight in phases (Jordan 12-09: "Ogerpon as one continuous fight, which needs new battle code"): battle.phases, a list
    # of {"mask": a held mask or None, "tera": a Tera Type, "embody": a stat, "lines": [...]}. The foe opens in the first;
    # each time it is knocked out with a phase left it doesn't faint - it is straight back, full HP, its stat changes and
    # condition gone, in the next phase (The Teal Mask: Ogerpon's four masks, one battle; your side stays as it is, no heal
    # between). The last knockout is the battle's end as any other (the catch window); battle.phases_done(battle), if
    # given, is called once then. Embody Aspect: a Terastallized Ogerpon's stat up by one.
    EMBODY = {"ATK": "ATTACK", "DEF": "DEFENSE", "SPA": "SPATK", "SPD": "SPDEF", "SPE": "SPEED"}

    def _phase_open(self, mon):
        """The first phase, as the foe comes out (once)."""
        ph = self.__dict__.get("phases")
        if not ph or self.__dict__.get("_phase_i") is not None or mon is not self.opponent_pokemon:
            return []
        self._phase_i = 0
        return self._phase_apply(mon, ph[0], first=True)

    def _phase_next(self, messages):
        """The foe is knocked out: with a phase left it is back in the next (True; its lines added to messages)."""
        if self._foe_on_faint(messages):
            return True
        ph = self.__dict__.get("phases")
        foe = self.opponent_pokemon
        if not ph or foe is None or self.opponent_hp > 0:
            return False
        i = self.__dict__.get("_phase_i") or 0
        if i + 1 >= len(ph) or (self.player_hp <= 0 and not self._bench_left()):
            if i + 1 >= len(ph) and not self.__dict__.get("_phases_done"):
                self._phases_done = True
                done = getattr(self, "phases_done", None)
                if callable(done):
                    done(self)
            return False
        self._phase_i = i + 1
        self.turn_actions.clear()   # (its queued move is gone with the old mask)
        messages.extend(self._phase_apply(foe, ph[i + 1]))
        return True

    def _foe_on_faint(self, messages):
        """(12-14, Systems 2 for Hisui's Nobles; any region) A foe may carry on_faint(battle), set on the Pokemon itself:
        when it is knocked out (by a move, or by poison, recoil...) the hook is called. True, or a list of lines, keeps it
        standing - its HP back (to full if the hook left it at 0), no faint, no XP, no catch window, its queued move gone;
        the lines are shown. False / None: it faints as usual. A foe with no on_faint is never touched."""
        foe = self.opponent_pokemon
        hook = foe.__dict__.get("on_faint") if foe is not None else None
        if not callable(hook) or self.opponent_hp > 0:
            return False
        got = hook(self)
        if not got:
            return False
        if foe.current_hp <= 0:
            foe.current_hp = foe.get_max_hp()
        self.opponent_hp = foe.current_hp
        self.turn_actions.clear()
        if isinstance(got, (list, tuple)):
            messages.extend(str(x) for x in got)
        return True

    def _phase_apply(self, foe, p, first=False):
        """foe in phase p: its mask (form, types, Ability, picture), its Tera Type, Embody Aspect; full HP unless first."""
        lines = [] if first else list(p.get("lines") or [])
        if not first:
            st = self.stages(foe)
            for k in st:
                st[k] = 0
            self._fx()["vol"].pop(id(foe), None)
            foe.status = None
            art = self._mv().get("mask_art", {}).pop(id(foe), None)
            if art:
                foe.image, foe.sidebar_image = art[1], art[2]
            if getattr(foe, "_tera_types", None):
                foe.types = list(foe._tera_types)
            foe._tera_types = None
            self._restore_types(foe)
        foe.held_item = p.get("mask")
        lines += self.mv_mask_form(foe)
        if p.get("tera"):
            foe.tera_type = str(p["tera"]).upper()
            self._gimmicks()["tera_used"]["opponent"] = False
            lines += self.terastallize(foe)
        stat = self.EMBODY.get(str(p.get("embody") or "").upper(), p.get("embody"))
        if stat:
            lines.append(f"{self._label(foe)}'s Embody Aspect!")
            lines += self.change_stages(foe, [[stat, 1]])
        if not first:
            foe.current_hp = self.opponent_hp = foe.get_max_hp()
        return lines

    def _totem_ally(self, info):
        from src.pokemon.data import Pokemon
        ally = Pokemon(self.game.loader.fetch_specific(int(info["id"])), self.game.assets, size_mult=3.125)
        forms.mark_trainer_team([ally], {"movesets": {str(ally.id): info["moves"]}} if info.get("moves") else {})
        levels.set_team([ally], [int(info.get("level") or 5)], exact=True)
        return ally

    def _status_stops_silently_totem(self):
        foe = self.opponent_pokemon
        return getattr(foe, "status", None) in ("sleep", "freeze") or id(foe) in getattr(self, "_flinched", ())

    def _totem_call(self):
        """The Totem's turn spent calling an ally (turn 1; the second once it's at two thirds of its HP or less).
        Returns the lines, or None (it attacks)."""
        t = getattr(self, "totem", None)
        if not t or self.opponent_hp <= 0 or self.current_opponent_idx != 0:
            return None
        called = self.__dict__.setdefault("_totem_called", [])
        key = "ally" if "ally" not in called else "ally2" if ("ally2" not in called and t.get("ally2")
                                                             and self.opponent_hp <= self.opp_max_hp * 2 / 3) else None
        if not key or not t.get(key):
            return None
        called.append(key)
        ally = self._totem_ally(t[key])
        self.opponent_team.insert(len(called), ally)
        name = self.opponent_pokemon.display_name.upper()
        return [f"Foe {name} called its ally Pokemon!", f"A {ally.display_name.upper()} appeared!",
                f"It's waiting to step in when {name} is done."]

    def return_to_menu(self):
        if self.battle_options.get("styles"):   # (S12: DRW / FRB tags)
            __import__("src.states.battle_styles", fromlist=["dress"]).dress(self)
        lines = self._totem_open()   # (a Totem's aura, as the battle opens: USUM)
        if not lines and "_stage_q" not in self.__dict__:   # (stat boosts in waiting - Kalos's O-Powers: the queue taken as the
            from src.world import boosts as _bst              #  battle opens, the first fired now, one at each turn's end)
            self._stage_q = _bst.take_stages(self.game.story_manager)
            lines = _bst.fire_stage(self)
        if lines:
            self.show_message(lines, callback=self.return_to_menu)
            return
        if getattr(self, "battle_cd", None) is not None:   # (a Battle CD's turn limit: time's up as it passes - Orre G5, XD)
            from src.world import battle_cd
            if battle_cd.times_up(self.game, self):
                self.trigger_outro(False)
                self.dialogue_box.reset(f"Time's up! The turn limit has passed.")
                return
        self.phase = "MENU"
        self.action_menu.set_visibility(True)
        self.dialogue_box.set_visibility(False)

    def handle_run(self):
        if self._shadow_call():   # (CALL, with your Shadow Pokemon out in a trainer battle)
            return
        v = self.vol(self.player_pokemon)
        if self.trainer_class == "WILD" and self.field().get("fairy_lock"):
            self.show_message("No one can run away this turn!", callback=self.return_to_menu)
            return
        if self.trainer_class == "WILD" and self.held_escape(self.player_pokemon):  # (a Smoke Ball: always)
            self.show_message(["Got away safely!"], callback=self.on_flee_complete)
            return
        blocked = self.run_blocked() if self.trainer_class == "WILD" else None  # Shadow Tag, Arena Trap
        if blocked:
            self.show_message(blocked, callback=self.return_to_menu)
            return
        if self.trainer_class == "WILD" and (v.get("no_escape") or v.get("trapped")) \
                and self.ab(self.player_pokemon) != "RUNAWAY":
            self.show_message("You can't escape!", callback=self.return_to_menu)
            return
        if self.trainer_class == "WILD":
            self.show_message(
                "Got away safely!", callback=self.on_flee_complete
            )
        else:
            self.show_message(
                "No! You can't run from a trainer battle!",
                callback=self.return_to_menu
            )

    _xp_owed = False

    def _xp_then(self, then):
        """The win's XP, shown last, then on to `then`."""
        if not self._xp_owed:
            return then()
        self._xp_owed = False
        lines = self._award_battle_xp()
        if not lines:
            return then()
        self.show_message(lines, callback=then)

    def _settle_xp(self):
        if self._xp_owed:  # (leaving some other way: it's still earned)
            self._xp_owed = False
            self._award_battle_xp()

    def on_flee_complete(self):
        __import__("src.world.funfest", fromlist=["battle_over"]).battle_over(self, "fled")   # (a Funfest Mission's count, 12-13)
        __import__("src.world.dexnav", fromlist=["ended"]).ended(self.game, self.opponent_pokemon, "fled")   # (the DexNav's chain, G4 12-13)
        if getattr(self.opponent_pokemon, "tera_row", None):   # (a Tera Raid won: its rewards first)
            from src.world import paldea_raids
            if paldea_raids.pay(self, self.on_flee_complete):
                return
        self._level_cap_restore()
        __import__("src.world.frontier_rules", fromlist=["pick"]).rental_restore(self)   # (ran from the Battle Pike's wild Pokemon: your whole team back)
        self._settle_xp()
        pygame.event.clear()

        next_state = self._back_to_map()

        if self._evolve_then(next_state):
            return

        self.game.change_state(next_state)
        if hasattr(next_state, "show_progression_menu"):
            next_state.show_progression_menu()

    NO_SWITCH_TEXT = "No switching in this battle! Your Pokémon battles on until it faints."

    def no_switch_text(self):
        return self.no_switch if isinstance(self.no_switch, str) else self.NO_SWITCH_TEXT

    def open_party_menu(self):
        if self.no_switch:   # (a "no_switch" battle: the menu's switch is shut; a fainted one is still replaced)
            self.show_message([self.no_switch_text()], callback=self.return_to_menu)
            return

        def on_switch_selected(slot_index):
            self.game.change_state(self)
            self.perform_switch(slot_index)

        from src.states.systems import PokemonPartyMenuState
        self.game.change_state(PokemonPartyMenuState(
            self.game,
            previous_state=self,
            context="battle_switch",
            on_select=on_switch_selected
        ))

    def perform_switch(self, slot_index, is_forced=False):
        team = self.game.story_manager.player_team
        pursuit = self._pursuit_lines(is_forced)  # (the foe's Pursuit catches the one going out)
        self.old_pkmn = self.player_pokemon
        if self.old_pkmn and self.player_hp > 0:  # Natural Cure, Regenerator
            self.old_pkmn.current_hp = self.player_hp
            self.ability_on_switch_out(self.old_pkmn)
        if self.old_pkmn:
            self.dynamax_revert(self.old_pkmn, quiet=True)   # (back to its normal size on leaving the field)
        self.new_pkmn_switch = team[slot_index]
        self.is_forced_switch = is_forced

        self.phase = "RETRACT_ANIM"

        sprite = battle_sprite(self.old_pkmn, "player")
        rect = sprite_rect(self.game, sprite, "player")
        self.faint_anim.start(sprite, rect.topleft)
        self.fainting_side = "player_switch"

        self.dialogue_box.reset(pursuit + [f"Come back, {self.old_pkmn.display_name}!"])
        self.dialogue_box.set_visibility(True)
        self.action_menu.set_visibility(False)
        if self.math_ui:
            self.math_ui.set_visibility(False)

    def opponent_turn_after_switch(self):
        self.turn_actions.clear()
        if getattr(self, "_pursued", False):  # (the foe's Pursuit already hit the one going out)
            self._pursued = False
        else:
            self.turn_actions.append(self.opponent_attack)
        self.phase = "RESOLVE_TURN"
        self.feedback_timer = 0
        self.action_menu.set_visibility(False)

    def return_to_menu_after_forced_switch(self):
        self.phase = "MENU"
        self.action_menu.set_visibility(True)
        self.dialogue_box.set_visibility(False)
        play_state = self.game.states["play"]

        self.problem_str, self.correct_ans, self.options = play_state.generate_math_set(
             self.game.states["play"].total_caught, num_options=4
        )
        self.setup_math_ui()

        if self.action_menu in self.game.ui_manager.elements:
            self.game.ui_manager.elements.remove(self.action_menu)
        self.game.ui_manager.add_element(self.action_menu)

    def force_switch_menu(self):
        def on_switch_selected(slot_index):
            team = self.game.story_manager.player_team
            if team[slot_index].current_hp <= 0:
                self.game.show_dialogue([f"{team[slot_index].display_name.upper()} has no energy left!"])
                return

            self.game.change_state(self)
            self.perform_switch(slot_index, is_forced=True)

        from src.states.systems import PokemonPartyMenuState
        self.game.change_state(PokemonPartyMenuState(
            self.game,
            previous_state=self,
            context="forced_switch",
            on_select=on_switch_selected
        ))

    def start(self):
        from src.world import key_mode   # (Unova's Challenge / Easy Mode, once a battle: Options > "Unova trainers", 12-13)
        key_mode.apply(self)
        if not self.__dict__.get("_battle_noted"):   # (Black 2's battle Medals: battles fought, once a battle; start() runs again after menus)
            self._battle_noted = True
            from src.world import feats as _feats
            _feats.note(self.game.story_manager, "battles")
        self.problem_str, self.correct_ans, self.options = self.game.states[
            "play"
        ].generate_math_set(self.game.states["play"].total_caught, num_options=4)
        self.setup_math_ui()

        if self.area_name not in ["ELITE_FOUR", "KANTO_ROUTE_25"]:

            self.game.story_manager.set_checkpoint(
                TrainerBattleState,
                opponent_data=self.opponent_team,
                trainer_sprite=self.trainer_sprite,
                trainer_class=self.trainer_class,
                trainer_index=self.trainer_index,
                trainer_name=self.trainer_name,
                custom_dialogue=self.custom_dialogue,
                rewards=self.rewards,
                battle_type=self.battle_type,
                area_name=self.area_name,
                victory_flag=self.victory_flag,
                badge_reward=self.badge_reward,
                options=self.battle_options,
            )
        self.game.ui_manager.add_element(self.dialogue_box)
        self.game.ui_manager.add_element(self.action_menu)
        self.game.ui_manager.add_element(self.btn_yes)
        self.game.ui_manager.add_element(self.btn_no)

        if self._form_msgs and self.phase == "MENU":
            msgs, self._form_msgs = self._form_msgs, []
            if self.weather and not self._weather_announced:
                msgs.append(self.WEATHER_TEXT[self.weather][0])
            self._weather_announced = True
            self.show_message(msgs, callback=self.return_to_menu)
        elif self.weather and not self._weather_announced and self.phase == "MENU":
            self._weather_announced = True
            self.show_message(self.WEATHER_TEXT[self.weather][0], callback=self.return_to_menu)
        elif self.phase == "MENU" and "_stage_q" not in self.__dict__ and getattr(self.game.story_manager, "story_flags", {}).get("boost_stages"):
            self.return_to_menu()   # (no opening lines: the first stat boost in waiting fires now - Kalos's O-Powers)

    def handle_events(self, events):
        if self.phase in ["OUTRO", "RESOLVE_TURN", "ENEMY_SUMMON", "VICTORY_TEXT", "REWARD_TEXT", "TRAINER_SLIDE_IN", "RETRACT_ANIM", "PLAYER_SUMMON"] or self.faint_anim.active:
            for event in events:
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:

                    if self.phase in ["OUTRO", "VICTORY_TEXT", "REWARD_TEXT", "ENEMY_SUMMON", "RESOLVE_TURN"]:
                        self.dialogue_box.handle_event(event)

                        if self.dialogue_box.is_finished:
                            if self.phase == "VICTORY_TEXT":
                                self.advance_victory_sequence()
                            elif self.phase == "REWARD_TEXT":
                                self.exit_battle()
                            elif self.phase == "OUTRO":
                                if self.player_won:

                                    self.exit_battle()
                                elif self._sky_soft_loss():   # (a Sky Battle lost with others still able: back where you stood, X)
                                    self.exit_battle(lost=True)
                                elif self.battle_options.get("loss_ok"):   # (losing is fine: no white-out, the story goes on - 12-14)
                                    self.continue_after_loss_ok()
                                elif self.starter_battle or getattr(self, "frontier", None) or getattr(self, "xd_colo", None) or getattr(self, "facility", None):
                                    self.continue_after_starter_loss()  # (healed, back where you were)
                                else:

                                    self.perform_battle_black_out()
            return

    def continue_after_loss_ok(self):
        """A battle you may lose (battle option "loss_ok"; {"heal": false} to leave the team as it is): no white-out, back
        where you were and the story goes on - the battle's after_battle(battle, False) and its lose flag as any loss."""
        opt = self.battle_options.get("loss_ok")
        if not (isinstance(opt, dict) and opt.get("heal") is False):
            for p in self.game.story_manager.player_team:
                if p is None:
                    continue
                p.heal_full()
                if hasattr(p, "revert_transform"):
                    p.revert_transform()
        self.exit_battle(lost=True)

    def continue_after_starter_loss(self):
        """Losing the starter rival battle heals the team and continues the story as if it were won (no prize money)."""
        for p in self.game.story_manager.player_team:
            p.heal_full()
            if hasattr(p, "revert_transform"):
                p.revert_transform()
        self.exit_battle(lost=True)

    def perform_battle_black_out(self):
        """Back to the last Pokemon Center (or home) with a healed team."""
        self._sky_restore()   # (the Pokemon that waited out of it are yours again before anything else: F8 12-12)
        if self.__dict__.get("lost_clears"):
            from src.world import paldea_bosses
            paldea_bosses.lost(self)   # (Terapagos: back to before Kieran's battle)
        from src.states.overworld import white_out, reset_league_after_loss
        from src.coop import roster
        if self.battle_type != "gym" and roster.host_down(self.game):  # (co-op: a friend's still going; revive on the map)
            return self.on_flee_complete()
        if self.battle_type == "gym":
            reset_league_after_loss(self.game)  # a League run starts over after a loss
            self.game.gym_room_return = None
        roster.wipe_guests(self.game)
        white_out(self.game)

    def _speed(self, mon):
        speed = (self.vol(mon).get("speed_stat") or mon.stat_value("SPEED")) * (0.5 if getattr(mon, "status", None) == "paralysis"
                                           and self.ab(mon) != "QUICKFEET" else 1)
        speed *= self.speed_mult(mon)  # Speed stages, Tailwind
        return -speed if self.field().get("trick_room") else speed  # Trick Room: slower first

    def resolve_turn(self, player_was_correct):
        """Both Pokemon act in Speed order (move priority first). The answer changes how well
        your move goes (see _answer_feedback): wrong = weaker hit, quick and right = a bonus."""
        self.phase = "RESOLVE_TURN"
        self.turn_actions.clear()
        self.turn_count += 1
        self._turn_end_done = False
        self._blast_by = None
        if self.math_ui:
            self.math_ui.set_visibility(False)
        if getattr(self, "_balm_throw", False):   # (a balm thrown at a Noble instead of a move: src/world/noble.py)
            from src.world import noble as _noble
            if _noble.take_turn(self, player_was_correct):
                return
        if self.__dict__.get("_tera_cheer"):   # (a cheer in a Tera Raid instead of a move: src/world/paldea_raids.py)
            from src.world import paldea_raids
            if paldea_raids.take_turn(self, player_was_correct):
                return
        self._apply_transforms()
        self._flinched = set()
        self._acts_second = None
        self._note_first_turns()
        if not player_was_correct and getattr(self, "_answer_mode", None) is None:
            self._answer_mode = "weak"
        self._shadow_turn()   # (a Shadow Pokemon may go into Hyper Mode: battle_shadow.py)
        mine = movelib.info(self.game, self._forced_move(self.player_pokemon)
                            or self.chosen_move or self._battle_moves(self.player_pokemon)[0])
        swap = self._ai_switch_choice()   # (a trainer pulls out a Pokemon in a bad spot, 11-18)
        if swap is not None:
            self._foe_switch_to = swap
            self.turn_actions += [self.opponent_switch, self.player_attack]   # (a switch goes before any move)
            return
        theirs = movelib.info(self.game, self._forced_move(self.opponent_pokemon)
                              or self._ai_choose(self.opponent_pokemon, self.player_pokemon))
        self._foe_next_move = theirs["name"]
        if self.battle_options.get("arena"):   # (the Battle Arena's Mind: the moves picked - src/world/frontier_rules.py)
            for _m, _n in ((self.player_pokemon, mine["name"]), (self.opponent_pokemon, theirs["name"])):
                __import__("src.world.frontier_rules", fromlist=["pick"]).note_choice(self, _m, _n)
        mine, theirs = self.max_order(self.player_pokemon, mine), self.max_order(self.opponent_pokemon, theirs)   # (Max Guard +4; Max Moves 0)
        self._form_msgs.extend(self.mv_turn_start({id(self.player_pokemon): mine["name"],
                                                   id(self.opponent_pokemon): theirs["name"]}))  # (Focus Punch...)
        p_pri = mine.get("priority", 0) + self.ability_priority(self.player_pokemon, mine) \
            + self.mv_priority(self.player_pokemon, mine)  # Prankster, Grassy Glide...
        o_pri = theirs.get("priority", 0) + self.ability_priority(self.opponent_pokemon, theirs) \
            + self.mv_priority(self.opponent_pokemon, theirs)
        p_spd, o_spd = self._speed(self.player_pokemon), self._speed(self.opponent_pokemon)
        player_first = (p_pri > o_pri) or (p_pri == o_pri and (p_spd > o_spd or (p_spd == o_spd and random.random() < 0.5)))
        if p_pri == o_pri:   # (held items: a Quick Claw now and then goes first in its priority bracket, a Lagging Tail / Full Incense last)
            p_ord, o_ord = self.held_order(self.player_pokemon), self.held_order(self.opponent_pokemon)
            if p_ord != o_ord:
                player_first = p_ord > o_ord
        self._acts_second = id(self.opponent_pokemon if player_first else self.player_pokemon)
        _acts = None
        if self.battle_options.get("styles"):   # (S12: the foe's style; Legends: Arceus's action order - battle_styles.py)
            from src.states import battle_styles as _bs
            _bs.set_style(self, self.opponent_pokemon, _bs.foe_style(self, self.opponent_pokemon, theirs["name"]))
            _acts = _bs.order(self)
        if _acts is not None:
            self.turn_actions += _acts
        elif player_first:
            self.turn_actions += [self.player_attack, self.opponent_attack]
        else:
            self.turn_actions += [self.opponent_attack, self.player_attack]
        if getattr(self, "raid_allies", None):  # a Max Raid's teammates, after the two of you
            self.turn_actions.append(self.raid_allies_attack)
            from src.coop import raid as coop_raid
            coop_raid.on_turn(self)  # (co-op: friends' answers first)
        if getattr(self.opponent_pokemon, "tera_row", None):   # (a Tera Raid's time, shield and boss actions: src/world/paldea_raids.py)
            from src.world import paldea_raids
            self.turn_actions.append(lambda: paldea_raids.turn_end(self))

    # ------------------------------------------------------------------ a trainer switching by choice (11-18)
    AI_SWITCH_CHANCE = (0.2, 0.5)   # (an ordinary trainer, a boss: Gym Leaders, rivals, the League...)

    def _foe_can_switch(self, foe):
        """Not held: bound, Mean Look / Block, Ingrain, or your Shadow Tag / Arena Trap / Magnet Pull (Ghosts slip free)."""
        if "GHOST" in (foe.types or []):
            return True
        v = self.vol(foe)
        if v.get("no_escape") or v.get("trapped") or v.get("ingrain"):
            return False
        a = self.ab(self.player_pokemon)
        grounded = "FLYING" not in (foe.types or []) and self.ab(foe) not in ("LEVITATE", "EELEVATE") and self.held(foe) != "AIR_BALLOON"
        return not (a == "SHADOWTAG" and self.ab(foe) != "SHADOWTAG" or a == "ARENATRAP" and grounded
                    or a == "MAGNETPULL" and "STEEL" in (foe.types or []))

    def _ai_switch_choice(self):
        """A trainer's Pokemon in a bad spot goes back, as trainers do in the games: yours has a super-effective hit on it,
        it has nothing super effective on yours, and someone on the bench takes your moves at half or less. Sometimes
        (a boss more often), not two turns running, never in a wild battle, a double battle or under a no-switch rule.
        Returns the team index to send out, or None."""
        foe, mine = self.opponent_pokemon, self.player_pokemon
        if (isinstance(self, WildBattleState) or len([p for p in self.opponent_team if p]) < 2 or getattr(self, "is_doubles", False) or self.no_switch
                or getattr(self, "raid_allies", None) or foe is None or mine is None or self.opponent_hp <= 0
                or self.player_hp <= 0 or self._forced_move(foe) or self.__dict__.get("_charging", {}).get(id(foe))):
            return None
        if self.turn_count - self.__dict__.get("_ai_switched_turn", -9) < 2 or self.opponent_hp < self.opp_max_hp // 4:
            return None
        bench = self._bench(foe)
        if not bench or not self._foe_can_switch(foe):
            return None
        from src.pokemon.mechanics import TypeAdvantage
        chart = TypeAdvantage(self.game.loader.area_data.get("TYPE_CHART", {}))

        def best(attacker, target):
            hits = [chart.get_multiplier(d.get("type"), target.types or []) for d in
                    (movelib.info(self.game, m) for m in (getattr(attacker, "moves", None) or [])) if (d.get("power") or 0)]
            return max(hits or [1.0])
        if best(mine, foe) < 2 or best(foe, mine) >= 2:
            return None
        safe = [j for j in bench if best(mine, self.opponent_team[j]) <= 0.5]
        if not safe:
            return None
        if random.random() >= self.AI_SWITCH_CHANCE[1 if self.is_boss_battle else 0]:
            return None
        return self._ai_switch_pick(safe, mine)

    def opponent_switch(self):
        """The trainer's switch, first in the turn. A Pursuit you picked catches the one leaving, at double power."""
        j = self.__dict__.pop("_foe_switch_to", None)
        if j is None or self.opponent_hp <= 0:
            return
        self._ai_switched_turn = self.turn_count
        if (self.chosen_move or "").upper() == "PURSUIT" and self.player_attack in self.turn_actions and self.player_hp > 0:
            self.turn_actions.remove(self.player_attack)
            self._mv_call_boost = 2.0
            self.turn_actions.insert(0, lambda: self._switch_foe_now(j) if self.opponent_hp > 0 else None)
            self.player_attack()
            self.__dict__.pop("_mv_call_boost", None)
            return
        self._switch_foe_now(j)

    FIRST_TURN_ONLY = ("FAKE-OUT", "FIRST-IMPRESSION")

    def _note_first_turns(self):
        """Which turn each side's Pokemon first gets to act: the turn after it came out (a new one
        sent in, or one switched back in). Fake Out only works then."""
        seen = self.__dict__.setdefault("_out_since", {})
        for side, mon in (("player", self.player_pokemon), ("foe", self.opponent_pokemon)):
            if mon is not None and seen.get(side, (None,))[0] is not mon:
                seen[side] = (mon, self.turn_count)

    def _first_turn(self, mon):
        """Is this the first turn this Pokemon could act since it came out?"""
        return any(m is mon and t == self.turn_count for m, t in self.__dict__.get("_out_since", {}).values())

    def _note_participant(self):
        """Remember every Pokemon that has been out against the current foe (XP goes to them)."""
        if not hasattr(self, "_xp_participants"):
            self._xp_participants = []
        p = getattr(self, "player_pokemon", None)
        if p is not None and not any(p is q for q in self._xp_participants):
            self._xp_participants.append(p)
        if p is not None and getattr(p, "held_item", None) == "LUCK_INCENSE":
            self._luck_incense = True

    def _double_prize(self):
        """Twice the prize money: the Amulet Coin, or a Pokemon that fought holding a Luck Incense (the two don't add up; 12-17)."""
        return self.game.story_manager.inventory.get("AMULET_COIN", 0) > 0 or getattr(self, "_luck_incense", False)

    def _xp_shares(self):
        """[(pokemon, share)] for this KO (Jordan, 10-29). The Pokemon that battled this foe and
        haven't fainted share it; with EXP SHARE on (Options, the default)
        each of them gets it all and the rest of the party (not fainted) half, as in Gen 6+.
        With it off, the battlers split it evenly, as in Gen 1-5."""
        story = self.game.story_manager
        self._note_participant()
        team = [p for p in story.player_team if p]
        fought = [p for p in self._xp_participants if p.current_hp > 0 and any(p is q for q in team)]
        if not fought and self.player_pokemon is not None and self.player_pokemon.current_hp > 0:
            fought = [self.player_pokemon]
        if getattr(story, "exp_share", True):
            rest = [p for p in team if p.current_hp > 0 and not any(p is q for q in fought)]
            return [(p, 1.0) for p in fought] + [(p, 0.5) for p in rest]
        return [(p, 1.0 / len(fought)) for p in fought]

    def _award_battle_xp(self):
        """XP for the KO, as in the games: the Gen 7 formula with the foe's base XP yield and the
        level gap, 1.5x from trainers, 1.2x with strong affection, then growth.XP_BOOST for fast
        leveling, shared out by _xp_shares. Returns messages."""
        if self.battle_options.get("level_cap") or self.battle_options.get("no_xp"):   # (a level-capped battle gives no Exp.: Black 2's
            return []                                                                   #  Battle Subway; "no_xp": Emerald's Trainer Hill)
        foe = self.opponent_pokemon
        foe_level = int(foe.__dict__.get("_exp_level") or self._level(foe))   # (Easy Mode: Exp. as at its Normal level - key_mode.py)
        trainer = self.trainer_class != "WILD"
        shares = self._xp_shares()
        self._xp_participants = [self.player_pokemon] if self.player_pokemon is not None else []  # next foe
        earners = [p for p, _ in shares]
        share_of = {id(p): k for p, k in shares}
        lead = self.player_pokemon
        lead.counters["wins"] = lead.counters.get("wins", 0) + 1
        if foe.id == 625:  # Bisharp, for Kingambit
            lead.counters["bisharp"] = lead.counters.get("bisharp", 0) + 1

        from src.pokemon import growth
        from src.pokemon.evolution import base_id
        base_yield = (self.game.assets.movesets.get(str(base_id(foe)), {}).get("base_xp") or 100)
        messages = []
        cap = levels.xp_cap(self.game.story_manager)
        from src.pokemon.items import gain_battle_evs, xp_held_mult
        for p in earners:  # effort points: everyone who earns XP gets the foe's full yield (Gen 6 on), even at the cap
            if not getattr(p, "is_egg", False):
                before = p.get_max_hp()
                gain_battle_evs(self.game, p, base_id(foe))
                if p is self.player_pokemon and p.get_max_hp() != before:
                    self.player_max_hp = p.get_max_hp()
                    self.player_hp = p.current_hp
        from src.world import meals as _meals
        from src.world import funfest as _ffx
        for p in earners:
            my_level = self._level(p)
            gained = max(1, int(growth.battle_xp(base_yield, foe_level, my_level, trainer=trainer)
                                * affection.xp_mult(p) * xp_held_mult(p) * share_of[id(p)] * _meals.exp_mult(self.game, foe)
                                * __import__("src.world.boosts", fromlist=["mult"]).mult(self.game.story_manager, "exp")))   # (an Exp. Point boost: src/world/boosts.py)   # (a Lucky Egg's holder: half again; an Exp. Point Power meal, 12-07)
            if my_level >= cap:
                if p is lead and my_level < 100:  # (Lv 100 is as high as it goes: no warning)
                    messages.append(f"{p.display_name.upper()} can't grow past Lv {cap} until you beat the next Gym!")
                continue
            old_level = p.level
            grew = p.gain_xp(gained, cap)
            from src.world import medals as _medals
            _medals.note_exp(self.game.story_manager, gained)   # (Black 2's Exp. Millionaire: Exp. in a day, 12-13)
            if p is not lead:
                if grew:
                    messages.append(f"{p.display_name.upper()} grew to Lv {p.level}!")
                    messages.extend(movelib.learn_new_moves(self.game, p, old_level))
                continue
            messages.append(f"{p.display_name.upper()} gained {gained} XP!")
            if grew:
                messages.append(f"{p.display_name.upper()} grew to Lv {p.level}!")
                messages.extend(movelib.learn_new_moves(self.game, p, old_level))
        if any(k == 0.5 for k in share_of.values()):
            messages.insert(1 if messages else 0, "The rest of your team gained XP too!")
        return messages

    DISOBEY_LINES = ("{n} is loafing around!", "{n} won't obey!", "{n} turned away!",
                     "{n} pretended not to notice!")
    IMMUNE_TO = {"burn": {"FIRE"}, "paralysis": {"ELECTRIC"}, "poison": {"POISON", "STEEL"},
                 "toxic": {"POISON", "STEEL"}, "freeze": {"ICE"}, "sleep": set()}
    STATUS_TEXT = {"burn": "{n} was burned!", "paralysis": "{n} is paralyzed! It may be unable to move!",
                   "poison": "{n} was poisoned!", "sleep": "{n} fell asleep!", "freeze": "{n} was frozen solid!",
                   "toxic": "{n} was badly poisoned!"}

    def _can_inflict(self, ailment, target):
        return (ailment in movelib.STATUSES and not getattr(target, "status", None)
                and not (self.IMMUNE_TO.get(ailment, set()) & set(target.types or []))
                and not self.ability_status_immune(target, ailment)  # Limber, Insomnia...
                and not self.terrain_blocks_status(target, ailment))  # Misty / Electric Terrain

    def _status_move_works(self, d, target, ignore_current=False):
        """Can this status move inflict its ailment on target? (type of the move matters too:
        Thunder Wave can't hit Ground types.)"""
        ailment = "toxic" if d.get("name") == "TOXIC" else d.get("ailment")
        name = d.get("name")
        if name in movelib.POWDER_MOVES and ("GRASS" in (target.types or []) or self.held_powder_proof(target)):
            return False
        if name in movelib.TYPE_CHECKED_STATUS:
            chart = TypeAdvantage(self.game.loader.area_data.get("TYPE_CHART", {}))
            if chart.get_multiplier(d.get("type"), target.types) == 0:
                return False
        if ailment not in movelib.STATUSES or (self.IMMUNE_TO.get(ailment, set()) & set(target.types or [])):
            return False
        if not ignore_current and getattr(target, "status", None):
            return False
        return not self.ability_status_immune(target, ailment) and not self.terrain_blocks_status(target, ailment)

    def _inflict(self, ailment, target, label):
        target.status = ailment
        if ailment == "sleep":
            target.sleep_turns = random.randint(1, 3)
        if self.battle_options.get("styles") and ailment in ("sleep", "freeze"):   # (S12: Drowsy / Frostbite, for their turns)
            from src.states import battle_styles as _bs
            if _bs.statuses(self):
                d = self.__dict__.get("_mv_last_d") or {}
                return _bs.inflicted(self, ailment, target, label, d, d.get("_style"))
        return self.STATUS_TEXT[ailment].format(n=label)

    def _status_stops(self, mon, label):
        """Sleep, freeze and paralysis can stop a move. Returns (stopped, lines)."""
        recharging = self.__dict__.setdefault("_recharging", set())
        if id(mon) in recharging:
            recharging.discard(id(mon))
            return True, [f"{label} must recharge!"]
        if id(mon) in getattr(self, "_flinched", ()) and self.no_flinch(mon):
            self._flinched.discard(id(mon))   # (a Dynamax Pokemon can't flinch)
        if id(mon) in getattr(self, "_flinched", ()):
            self._flinched.discard(id(mon))
            steady = self.change_stages(mon, [["SPEED", 1]]) if self.ab(mon) == "STEADFAST" else []
            return True, [f"{label} flinched and couldn't move!"] + steady
        held_up = self.vol(mon).get("sky_dropped")
        if held_up is not None and self.turn_count - held_up <= 1:
            return True, [f"{label} can't move while it's held up in the air!"]
        st = getattr(mon, "status", None)
        if st in ("sleep", "freeze") and self.battle_options.get("styles"):   # (S12: Drowsy / Frostbite - battle_styles.py)
            from src.states import battle_styles as _bs
            if _bs.statuses(self):
                return _bs.stops(self, mon, label)   # (no sleeping through turns, no frozen solid)
        if st == "sleep":
            if getattr(mon, "sleep_turns", 0) > 0:  # 1-3 turns it can't move, then it wakes and acts
                mon.sleep_turns -= 1
                if self._mv()["picked"].get(id(mon)) in ("SNORE", "SLEEP-TALK"):  # (they work while asleep)
                    return False, [f"{label} is fast asleep."]
                return True, [f"{label} is fast asleep."]
            mon.status = None
            return False, [f"{label} woke up!"]
        if st == "freeze":
            if random.random() < 0.2:
                mon.status = None
                return False, [f"{label} thawed out!"]
            return True, [f"{label} is frozen solid!"]
        if st == "paralysis" and random.random() < 0.25:
            return True, [f"{label} is paralyzed! It can't move!"]
        return False, []

    def _use_move(self, attacker, defender, name, att_label, def_label, defender_max_hp, defender_hp):
        """Run one move. Returns (damage dealt, message lines, was_effective_hit). The move's own mechanics are in
        battle_moves.py (MoveMechanics); this records what it did afterwards (mv_end_move)."""
        self._exploding = None
        self._move_user = (attacker, name)   # (for Infiltrator / Stalwart in change_stages: battle_effects.py)
        try:
            dmg, lines, eff = self._run_move(attacker, defender, name, att_label, def_label, defender_max_hp, defender_hp)
        finally:
            self._move_user = None
        if self._exploding == id(attacker):
            # Self-Destruct, Explosion, Misty Explosion (Gen 5 on): once used, the user faints even if the move
            # missed, hit a Ghost or a Protect. Only Damp (or a move that never started: Taunt, sleep) stops it.
            self._blast_by = attacker  # (who blew up: a double KO of both last Pokemon is their loss)
            if self.__dict__.get("_blast_after") is not None:
                self._blast_after.append(attacker)  # (a double battle: it faints once every target is hit)
            elif self._hp(attacker) > 0:
                self._adjust_hp(attacker, -self._hp(attacker))
        self._exploding = None
        if self.battle_options.get("arena"):   # (the Battle Arena's Skill: how the move went)
            __import__("src.world.frontier_rules", fromlist=["pick"]).note_used(self, attacker, name, lines)
        self.mv_end_move(attacker, defender, name, getattr(self, "_mv_last_d", None) or {}, dmg, lines)
        self._medal_move(attacker, name, lines)
        return dmg, lines, eff

    def _medal_move(self, attacker, name, lines):
        """Black 2's move Medals (12-13): Splash, Struggle, a move that doesn't affect, super-effective hits - yours only."""
        try:
            story = self.game.story_manager
            if not any(attacker is p for p in (story.player_team or [])):
                return
            from src.world import feats as _feats
            if name == "SPLASH":
                _feats.note(story, "splash")
            if name == movelib.STRUGGLE:
                _feats.note(story, "struggle")
            text = " ".join(str(x) for x in (lines or []))
            if "It doesn't affect" in text:
                _feats.note(story, "noeffect")
            if "It's super effective!" in text:
                _feats.note(story, "supereff")
        except Exception:
            pass

    def _run_move(self, attacker, defender, name, att_label, def_label, defender_max_hp, defender_hp):
        self._pierced = None   # (Piercing Drill through a protection this move: battle_moves.mv_protect)
        d = self.ability_move_type(attacker, self.held_move_type(attacker, name, movelib.info(self.game, name)))  # (Pixilate, Normalize...; a Plate for Judgment)
        if name in movelib.WEIGHT_MOVES:  # Low Kick, Grass Knot, Heavy Slam, Heat Crash: power from weight
            if forms.is_dynamax(defender):
                return 0, [self.game.assets.get_text("used_move", name=att_label, move=name.replace("-", " ")),
                           "But it failed!"], False  # (a Dynamax Pokemon can't be weighed, as in the games)
            d = dict(d, power=movelib.weight_power(self.game, name, attacker, defender))
        d = self.ability_move_type(attacker, self.mv_prepare(attacker, defender, name, d))  # (variable power and type: battle_moves.py)
        self._mv_last_d = d
        self._mv_last_hit = (name, d.get("category"))
        blocked = self.move_blocked(attacker, name, d)  # Taunt, Disable, Torment, Heal Block, Gravity...
        if blocked:
            return 0, [blocked], False
        self.vol(attacker)["last_move"] = name
        d, z_lines = self.z_convert(attacker, name, d, defender)  # the Z-MOVE button: this move's Z-Move
        if getattr(attacker, "_dynamax", None):   # (Dynamaxed: its Max Move / G-Max Move, Max Guard - battle_gimmicks.py)
            d, name = self.max_convert(attacker, name, d)
            self._mv_last_d = d
        style_lines = []
        if self.battle_options.get("styles"):   # (S12: its Agile / Strong power, accuracy and PP; a cure of the user's own)
            from src.states import battle_styles as _bs
            d, style_lines = _bs.apply_style(self, attacker, name, d)
            self._mv_last_d = d
            if _bs.statuses(self):
                style_lines = style_lines + _bs.after_move(self, attacker, name, att_label)
        shown = d.get("_z_name") or d.get("_max_name") or name.replace("-", " ")
        lines = z_lines + self.ability_protean(attacker, d, name) + [self.game.assets.get_text("used_move", name=att_label, move=shown)] + style_lines
        if d.get("_z_done") is not None:   # (a status Z-Move, Extreme Evoboost: done - no hit)
            return 0, lines + list(d["_z_done"]), False
        if name in movelib.EXPLODE:
            self._exploding = id(attacker)
        self._last_was_crit = False  # fixed-damage/charge/status turns never crit
        charging = self.__dict__.setdefault("_charging", {})
        herb = None
        skip = self.mv_skips_charge(attacker, name)  # (Solar Beam in sun, Electro Shot in rain)
        if name in movelib.TWO_TURN and charging.get(id(attacker)) != name and not skip:
            herb = self.held_skips_charge(attacker)  # (a Power Herb: it goes at once)
            if herb:
                lines += [movelib.TWO_TURN[name].format(n=att_label)] + herb + self.mv_charge_boost(attacker, name)
        elif name in movelib.TWO_TURN and skip and charging.get(id(attacker)) != name:
            lines += self.mv_charge_boost(attacker, name)
        if name in movelib.TWO_TURN and charging.get(id(attacker)) != name and not herb and not skip:
            failed, extra = self.mv_charge(attacker, defender, name)  # (Skull Bash's Defense; Sky Drop lifts the foe)
            if failed:
                return 0, lines + failed, False
            charging[id(attacker)] = name  # turn 1: charge (it uses the move again next turn)
            if name in movelib.SEMI_INVULNERABLE:  # up in the sky / underground until it strikes
                self.__dict__.setdefault("_semi", {})[id(attacker)] = (name, self.turn_count)
            return 0, [movelib.TWO_TURN[name].format(n=att_label)] + extra, False
        charging.pop(id(attacker), None)
        self.__dict__.setdefault("_semi", {}).pop(id(attacker), None)
        if name == "SKY-DROP":  # (the foe it carried comes down with it)
            self.vol(defender).pop("sky_dropped", None)
            self._semi.pop(id(defender), None)
        semi_mult = 1
        semi = self._semi.get(id(defender))
        # Semi-invulnerable through the rest of the charge turn and the next turn (a wrong math answer
        # keeps the charge, but the cover doesn't last forever).
        if semi and self.turn_count - semi[1] <= 1 and name not in movelib.WEATHER_MOVES \
                and not self.mv_sure_hit_semi(attacker, defender):
            hits = movelib.SEMI_INVULNERABLE[semi[0]]
            if name not in hits:
                return 0, lines + [f"{def_label} avoided the attack!"] + self.mv_missed(attacker, defender, name, d, att_label), False
            semi_mult = hits[name]
        if name in self.FIRST_TURN_ONLY and not self._first_turn(attacker):
            return 0, lines + ["But it failed!"], False  # only on its first turn out
        failed = self.mv_fails(attacker, defender, name, d, att_label, def_label)  # (Sucker Punch, Dream Eater...; Future Sight)
        if failed is not None:
            return 0, lines + failed, False
        stopped, guard_lines = self.mv_protect(attacker, defender, name, d, att_label, def_label)  # Protect and its kin
        lines += guard_lines
        if stopped:
            return 0, lines + self.mv_missed(attacker, defender, name, d, att_label), False
        acc = d.get("accuracy")
        if acc and d.get("target") != "user" and d.get("category_meta") != "ohko" \
                and not self.ability_hits_always(attacker, defender) and not d.get("_each_acc") \
                and not self.mv_sure_hit(attacker, defender, name, d) \
                and random.uniform(0, 100) >= acc * self.acc_mult(attacker, defender) \
                * self.ability_acc_mult(attacker, defender, d) * self.held_acc_mult(attacker, defender) \
                * self.mv_acc_mult(attacker, defender, name, d):
            return 0, lines + [f"{att_label}'s attack missed!"] + self.mv_missed(attacker, defender, name, d, att_label) \
                + self.held_missed(attacker), False   # (a Blunder Policy)
        if (defender is self.player_pokemon and attacker is not defender and name not in movelib.WEATHER_MOVES
                and affection.evades(defender)):
            return 0, lines + [affection.EVADE_TEXT.format(n=def_label)], False
        if self.terrain() == "psychic" and attacker is not defender and self.grounded(defender) \
                and d.get("priority", 0) + self.ability_priority(attacker, d) + self.mv_priority(attacker, d) > 0 \
                and d.get("target") not in ("user", "users-field", "entire-field"):
            return 0, lines + [f"{def_label} is protected by the Psychic Terrain!"], False
        if name in movelib.EXPLODE and "DAMP" in (self.ab(attacker), self.ab(defender)):
            self._exploding = None  # (Damp: no blast, and the user doesn't faint)
            return 0, lines + ["A Damp ability stops it exploding!"], False
        if name == "MIND-BLOWN" and "DAMP" in (self.ab(attacker), self.ab(defender)):
            return 0, lines + ["A Damp ability stops it exploding!"], False
        absorbed = self.ability_absorb(attacker, defender, d)  # Volt Absorb, Levitate, Soundproof, Sturdy...
        if absorbed:
            return 0, lines + absorbed, False
        if name in movelib.WEATHER_MOVES:
            if self.weather_primal:
                return 0, lines + ["But it failed!"], False
            self.set_weather(movelib.WEATHER_MOVES[name])
            self._weather_announced = True
            return 0, lines + [self.WEATHER_TEXT[self.weather][0]], False
        if name in movelib.FIXED_DAMAGE or "_fixed" in d:  # (Seismic Toss...; Counter, Endeavor, Psywave, Bide: battle_moves.py)
            chart = TypeAdvantage(self.game.loader.area_data.get("TYPE_CHART", {}))
            if chart.get_multiplier(d["type"], defender.types) == 0 and not self.mv_effectiveness(
                    attacker, defender, name, d, 0, chart):
                return 0, lines + [f"It doesn't affect {def_label}..."], False
            if "_fixed" in d:
                dmg = d["_fixed"]
            else:
                kind = movelib.FIXED_DAMAGE[name]
                dmg = (self._level(attacker) if kind == "level" else max(1, defender_hp // 2) if kind == "half"
                       else int(kind))
            if attacker is self.player_pokemon and getattr(self, "_answer_mode", None) == "weak":
                dmg = min(dmg, max(1, defender_max_hp * self.WRONG_ANSWER_CAP // 100))  # (see below)
            dmg, sub_lines = (min(dmg, defender_hp), []) if self.ability_ignores_sub(attacker, name) \
                else self.absorb_with_substitute(defender, min(dmg, defender_hp), def_label)
            if name == "FINAL-GAMBIT":
                self._adjust_hp(attacker, -self._hp(attacker))
            if name == "SHADOW-HALF" and self.__dict__.get("_shadow_half_turn") != (id(attacker), self.turn_count):
                self._shadow_half_turn = (id(attacker), self.turn_count)   # (XD: the user loses half too, once per use)
                self._adjust_hp(attacker, -(self._hp(attacker) // 2))
                sub_lines = sub_lines + [f"{att_label}'s HP was halved too!"]
            return dmg, lines + sub_lines, False
        if name == movelib.STRUGGLE:
            dmg = self._calculate_damage(attacker, defender, 50, 1.0, 1.0, category="PHYSICAL",
                                         move_type=None, defender_max_hp=defender_max_hp)
            mx = self.player_max_hp if attacker is self.player_pokemon else self.opp_max_hp
            self._adjust_hp(attacker, -max(1, mx // 4))
            return dmg, lines + [f"{att_label} is hit with recoil!"], False
        if d.get("category_meta") == "ohko":  # Fissure, Guillotine, Horn Drill, Sheer Cold
            lv_a, lv_d = self._level(attacker), self._level(defender)
            chart = TypeAdvantage(self.game.loader.area_data.get("TYPE_CHART", {}))
            if chart.get_multiplier(d["type"], defender.types) == 0 or (name == "SHEER-COLD" and "ICE" in (defender.types or [])):
                return 0, lines + [f"It doesn't affect {def_label}..."], False
            hit_at = 30 + lv_a - lv_d - (10 if name == "SHEER-COLD" and "ICE" not in (attacker.types or []) else 0)
            if lv_a < lv_d or random.uniform(0, 100) >= hit_at:
                return 0, lines + [f"{att_label}'s attack missed!"], False
            dmg = defender_hp
            if attacker is self.player_pokemon and getattr(self, "_answer_mode", None) == "weak":
                dmg = min(dmg, max(1, defender_max_hp * self.WRONG_ANSWER_CAP // 100))
                return dmg, lines + ["The answer was off, so it wasn't a one-hit KO."], False
            return dmg, lines + ["It's a one-hit KO!"], False
        if not (d.get("power") or 0):
            if attacker is self.player_pokemon and getattr(self, "_answer_mode", None) == "weak" \
                    and random.random() < 0.5:
                return 0, lines + ["The answer was off, so the move didn't work!"], False
            attacker, defender, bounce = self.mv_redirect(attacker, defender, name, d)  # (Snatch, Magic Coat)
            if bounce:
                lines += bounce
                att_label, def_label = self._label(attacker), self._label(defender)
            if d.get("ailment") in movelib.STATUSES and d.get("category_meta") == "ailment":
                if self._status_move_works(d, defender) and (not self.vol(defender).get("substitute") or self.ability_ignores_sub(attacker, name)) \
                        and (not self.side(defender).get("safeguard") or self.ability_ignores_guard(attacker)):
                    ailment = "toxic" if name == "TOXIC" else d["ailment"]
                    return 0, lines + [self._inflict(ailment, defender, def_label)] \
                        + self.ability_synchronize(defender, ailment, attacker), False
                return 0, lines + ["But it failed!"], False
            extra = self.status_effect(name, d, attacker, defender, att_label, def_label)
            pick = getattr(self, "_metronome", None)
            if pick:  # Metronome (and Sleep Talk, Copycat, Nature Power...): the move runs now
                self._metronome = None
                dmg, more, eff = self._use_move(attacker, defender, pick, att_label, def_label,
                                                defender_max_hp, defender_hp)
                return dmg, lines + (extra or []) + (more[1:] if name == "METRONOME" else more), eff
            if extra is not None:
                return 0, lines + extra, False
            return 0, lines + ["But it failed!"], False
        chart = TypeAdvantage(self.game.loader.area_data.get("TYPE_CHART", {}))
        eff = chart.get_multiplier(d["type"], defender.types) if d.get("type") else 1.0
        eff = self.mv_effectiveness(attacker, defender, name, d, eff, chart)  # (Freeze-Dry, Flying Press, Smack Down, an Iron Ball...)
        eff = self.ability_effectiveness(attacker, defender, d, eff)  # Scrappy
        if name == "FOUND-POWER":
            eff = 1.0
        if eff == 0:
            return 0, lines + [f"It doesn't affect {def_label}..."] + self.mv_missed(attacker, defender, name, d, att_label), False
        if self.ability_wonder_guard(attacker, defender, eff):
            return 0, lines + [f"{def_label}'s Wonder Guard!", f"It doesn't affect {def_label}...",
                               "Only super-effective moves can hit it!"], False
        weather_mult = self.mv_weather_mult(name, self._weather_mult(d["type"], defender, attacker))
        if self.ab(attacker) == "MEGASOL" and self.move_weather(attacker) == "SUN":   # (Mega Sol: always as in harsh sunlight)
            weather_mult = self.mv_weather_mult(name, {"FIRE": 1.5, "WATER": 0.5}.get(d["type"], 1.0))
        lines += self.mv_before_hit(attacker, defender, name, d, att_label, def_label)  # (Brick Break's screens...)
        powers = d.get("_powers")
        if powers:
            hits = len(powers)
        else:
            hits = d["max_hits"] if d.get("max_hits") and self.ab(attacker) == "SKILLLINK" \
                else self.held_hit_count(attacker, d, self._hit_count(d))   # (Loaded Dice)
        damage, crit_any, landed = 0, False, 0
        berry_half, berry_lines = self.held_resist_berry(attacker, defender, d, eff)  # (Occa, Passho, Wacan...)
        lines += berry_lines
        self._cur_move = (name, d)  # (for the abilities in the damage formula)
        extra_mult = self.mv_hit_mult(attacker, defender, name, d, eff)
        if self.battle_options.get("styles"):   # (S12: frostbite halves special moves, a drowsy target takes 4/3)
            from src.states import battle_styles as _bs
            extra_mult *= _bs.hit_mult(self, attacker, defender, d) if _bs.statuses(self) else 1
        for i in range(hits):  # multi-hit moves (Double Kick, Fury Attack...) roll each hit
            if d.get("_each_acc") and i > 0 and acc and not self.mv_sure_hit(attacker, defender, name, d) \
                    and random.uniform(0, 100) >= acc * self.acc_mult(attacker, defender):
                break  # (Triple Axel, Population Bomb: each hit can miss, and the rest stop)
            if d.get("_each_acc") and i == 0 and acc and not self.mv_sure_hit(attacker, defender, name, d) \
                    and random.uniform(0, 100) >= acc * self.acc_mult(attacker, defender) \
                    * self.ability_acc_mult(attacker, defender, d) * self.held_acc_mult(attacker, defender):
                self._cur_move = None
                return 0, lines + [f"{att_label}'s attack missed!"] + self.held_missed(attacker), False
            power = powers[i] if powers else d["power"]
            dmg = self._calculate_damage(attacker, defender, power, eff, weather_mult,
                                         category=d.get("category") or "PHYSICAL", move_type=d["type"],
                                         defender_max_hp=defender_max_hp, crit_stage=d.get("crit_rate") or 0)
            if dmg and getattr(attacker, "status", None) == "burn" and d.get("category") == "PHYSICAL" \
                    and self.ab(attacker) != "GUTS" and name != "FACADE":
                dmg = max(1, dmg // 2)  # burns halve physical attacks (not Facade)
            if dmg and extra_mult != 1:
                dmg = max(1, int(dmg * extra_mult))
            if berry_half and landed == 0 and dmg:
                dmg = max(1, dmg // 2)  # (the resist berry: the first hit)
            damage += dmg
            crit_any = crit_any or self._last_was_crit
            landed += 1
            if not dmg or damage >= defender_hp:
                break
        self._last_was_crit = crit_any
        self._cur_move = None
        if d.get("_present_heal"):  # Present: now and then a gift of HP instead
            if self._hp(defender) >= self._max_hp(defender):
                return 0, lines + [f"{def_label} can't receive the gift!"], False
            self._adjust_hp(defender, max(1, self._max_hp(defender) // 4))
            return 0, lines + [f"{def_label} regained health!"], False
        if semi_mult != 1 and damage:
            damage *= semi_mult  # Gust vs Fly, Earthquake vs Dig, Surf vs Dive: double damage
        if damage and attacker is self.player_pokemon and getattr(self, "_answer_mode", None) == "weak":
            # Jordan: a wrong answer can never take more than 49% of the foe's HP (all hits
            # together), so tapping answers at random can't knock anything out in one go.
            damage = min(damage, max(1, defender_max_hp * self.WRONG_ANSWER_CAP // 100))
        damage = self.mv_damage_cap(attacker, defender, name, damage, defender_hp)  # (False Swipe)
        if damage and attacker is not defender and not self.ability_ignores_sub(attacker, name):  # a Substitute takes the hit (not past Infiltrator)
            damage, sub_lines = self.absorb_with_substitute(defender, damage, def_label)
            lines += sub_lines
        if damage and attacker is not defender:  # Sturdy, Disguise
            damage, ab_lines = self.ability_survives(attacker, defender, damage, defender_hp)
            lines += ab_lines
        if damage >= defender_hp > 1 and self.vol(defender).get("endure"):
            damage = defender_hp - 1
            lines.append(f"{def_label} endured the hit!")
        _band = self._item_name(self.held(defender)) if self.held(defender) in ("FOCUS_BAND", "FOCUS_SASH") else ""
        if damage >= defender_hp > 1 and attacker is not defender and self.held_endures(defender):  # (a held Focus Band: now and then it hangs on at 1 HP; a Focus Sash, from full HP)
            damage = defender_hp - 1
            lines.append(f"{def_label} hung on using its {_band or 'Focus Band'}!")
        if landed > 1:
            lines.append(f"Hit {landed} times!")
        # Drain (Giga Drain +50) heals the user; negative drain is recoil (Take Down -25).
        drain = d.get("drain") or 0
        if drain < 0 and self.ability_recoil_blocked(attacker):
            drain = 0  # Rock Head, Magic Guard: no recoil
        if drain and damage:
            amount = max(1, min(damage, defender_hp) * abs(drain) // 100)
            if drain > 0:
                amount = max(1, int(amount * self.held_drain_mult(attacker)))  # (a Big Root)
            self._adjust_hp(attacker, amount if drain > 0 else -amount)
            lines.append(f"{def_label} had its energy drained!" if drain > 0
                         else f"{att_label} is damaged by recoil!")
        lines += self.held_after_hit(attacker, defender, name, damage, defender_hp, eff)  # (Rocky Helmet, Shell Bell, Weakness Policy)
        if weather_mult == 0:
            lines.append(self.FIZZLE_TEXT.get(self.weather, "But it failed!"))
        else:
            if self._last_was_crit:
                lines.append("Critical hit!")
            if eff > 1.0:
                lines.append("It's super effective!")
            elif eff < 1.0:
                lines.append("It's not very effective...")
            if self.battle_options.get("inverse") and eff != 1.0 and attacker is getattr(self, "player_pokemon", None):
                self.inverse_score = getattr(self, "inverse_score", 0) + (1 if eff > 1.0 else -1)   # (Inver's reckoning, X)
        if damage and name in movelib.RECHARGE and not d.get("_z_name"):   # (a Z-Move never needs to recharge)
            self.__dict__.setdefault("_recharging", set()).add(id(attacker))
        flinch = self.ability_flinch(attacker, defender, self.held_flinch(attacker, d.get("flinch") or 0))  # King's Rock; Stench, Inner Focus...
        if damage and damage < defender_hp and flinch \
                and getattr(self, "_acts_second", None) == id(defender) and random.uniform(0, 100) < flinch:
            self.__dict__.setdefault("_flinched", set()).add(id(defender))  # only if it hasn't moved yet
        # Added effects (Ember's burn, Body Slam's paralysis...) on a target that survives.
        if name == "SECRET-POWER":  # (its effect by where you battle: sleep in grass, freezing on snow and ice, else paralysis)
            _where = str((self.game.story_manager.get_current_area_data() or {}).get("battle_type") or "").lower()
            d = dict(d, ailment="sleep" if _where in ("grass", "forest", "route") else "freeze" if _where in ("snow", "ice") else "paralysis")
        chance = self.ability_effect_chance(attacker, defender, d.get("ailment_chance") or 0)  # Serene Grace...
        if damage and damage < defender_hp and chance and self._can_inflict(d.get("ailment"), defender) \
                and (not self.side(defender).get("safeguard") or self.ability_ignores_guard(attacker)) and random.uniform(0, 100) < chance:
            lines.append(self._inflict(d["ailment"], defender, def_label))
            lines += self.ability_synchronize(defender, d["ailment"], attacker)
        if getattr(defender, "status", None) == "freeze" and (d["type"] == "FIRE" or name in (
                "SCALD", "SCORCHING-SANDS", "STEAM-ERUPTION", "MATCHA-GOTCHA")) and damage:
            defender.status = None
            lines.append(f"{def_label} thawed out!")
        lines += self.after_hit(name, d, attacker, defender, att_label, def_label, damage, damage < defender_hp)
        if damage and d.get("_z_fx"):   # (a species' Z-Move on the field: battle_gimmicks.z_after_hit)
            lines += self.z_after_hit(attacker, d)
        if damage and d.get("_max_fx"):   # (a Max Move's weather, terrain, stats; a G-Max Move's own: battle_gimmicks.py)
            lines += self.max_after_hit(attacker, defender, d)
        lines += self.mv_after_damage(name, d, attacker, defender, att_label, def_label, damage, defender_hp)
        lines += self.ability_after_hit(attacker, defender, name, d, damage, damage >= defender_hp, defender_hp)
        if name in movelib.SELF_KO and name not in movelib.EXPLODE and self._hp(attacker) > 0:  # (Explosion's kin: _use_move)
            self._adjust_hp(attacker, -self._hp(attacker))
        return damage, lines, eff > 1.0

    def player_attack(self):
        if self.opponent_hp <= 0 or self.player_hp <= 0:
            return

        mon = self.player_pokemon
        label = mon.display_name.upper()
        # Obedience: a Pokemon far above the badge level may ignore you.
        cap = self._obey_level()
        lv = self._level(mon)
        if lv > cap and random.random() < (lv - cap) / (lv + cap):
            self.dialogue_box.reset([random.choice(self.DISOBEY_LINES).format(n=label),
                                     f"(Win more badges here to earn the trust of Pokemon above Lv {cap}.)"])
            self.dialogue_box.set_visibility(True)
            self.feedback_timer = 30
            return
        stopped, pre = self._status_stops(mon, label)
        if not stopped:
            stopped, more = self.before_move(mon)  # confusion, infatuation
            pre = pre + more
        if stopped:
            self.dialogue_box.reset(pre)
            self.dialogue_box.set_visibility(True)
            self.feedback_timer = 30
            return

        name, pp_lines = self._move_for_turn(mon, self.chosen_move)
        self.player_move = name.replace("-", " ")
        self._answer_used = None
        target = self.opponent_pokemon
        _raid = getattr(target, "tera_row", None)   # (a Tera Raid boss: src/world/paldea_raids.py, F9 12-12)
        from src.world import paldea_raids
        if _raid and paldea_raids.blocks(self, movelib.info(self.game, name)):
            damage, messages = 0, [f"{label} used {self.player_move}!", "The shield kept it out!"]
        else:
            damage, messages, _ = self._use_move(mon, target, name, label,
                                                 f"Foe {self.opponent_pokemon.display_name.upper()}",
                                                 self.opp_max_hp // getattr(self, "opp_hp_mult", 1), self.opponent_hp)
        if _raid and target is self.opponent_pokemon:
            damage = paldea_raids.hit(self, mon, movelib.info(self.game, name), damage, messages)
        messages = pre + messages + pp_lines + self._answer_notes(label, damage) + self.end_rampage_turn(mon)
        self._answer_mode = None
        if target is self.opponent_pokemon:
            self.opponent_hp = max(0, self.opponent_hp - damage)
            self.opponent_pokemon.current_hp = self.opponent_hp
            messages += self.mv_note_hit(mon, target, damage)  # (Counter, Rage, Destiny Bond...)
        messages += self.held_after_action()  # (held berries: HP, a condition, a pinch)
        if getattr(self.opponent_pokemon, "_tera_jewel", False):   # (a wild Tera Pokemon's jewel breaks at a fifth of its HP: 12-15)
            from src.world import paldea_tera
            messages += paldea_tera.crack(self.opponent_pokemon, self.opponent_hp, self.opp_max_hp)
        if damage:
            mon.counters["attacks"] = mon.counters.get("attacks", 0) + 1
            if self._last_was_crit:
                self._battle_crits[id(mon)] = self._battle_crits.get(id(mon), 0) + 1
                # Sirfetch'd: critical hits add up over every battle (Jordan), not just one.
                mon.counters["crits"] = mon.counters.get("crits", 0) + 1
        lunge = "player" if not self._start_move_anim(mon, name, "player", messages) and damage else None

        if self._phase_next(messages):   # (a fight in phases: back in its next one, no faint)
            self._end_if_fled(messages)
            self._show_move_text(messages, lunge)
            self.feedback_timer = 30
            return
        if self.opponent_hp <= 0 and (self.player_hp > 0 or self._bench_left()) and self.catch_offer_ready():  # the catch window, once the HP bar is empty
            # (not if your Pokemon went down with it: Explosion, recoil - it faints too, then the battle goes on or ends)
            self._xp_owed = True  # (paid at the very end: caught, or let go)
            messages += getattr(self, "worn_lines", None) or []   # (Pecharunt out of its shell: F8 12-12)
            self._show_move_text(messages, lunge, then=self.try_trigger_wild_catch_prompt)
            return
        xp_messages = self._award_battle_xp() if self.opponent_hp <= 0 else []

        if self.opponent_hp <= 0:
            self.turn_actions.clear()  # a fainted Pokemon's queued move never happens
            self.fainting_side = "opponent"
            messages.append(f"Foe {self.opponent_pokemon.display_name.upper()} fainted!")
            messages.extend(xp_messages)
            messages.extend(self._count_weather_on_faint())
            self.dialogue_box.callback = self._start_faint_animation
            self.phase = "MESSAGE"

        self._end_if_fled(messages)
        self._queue_pending_switch()
        self._show_move_text(messages, lunge)
        self.feedback_timer = 30

    def _move_for_turn(self, mon, picked):
        """The move a Pokemon uses this turn and the PP lines: a charged move's second turn or a rampage
        going on costs no PP (as in the games); a picked move (or an Encore) spends it. An Encore ends when
        its move runs out of PP. A pick with no PP left falls back to one that has some (or Struggle)."""
        forced = self._forced_move(mon)
        if forced:
            return forced, []
        v = self.vol(mon)
        if v.get("rampage"):
            return v["rampage"][0], []
        lock = v.get("rollout_lock") or ("UPROAR" if v.get("uproar") else None) or ("BIDE" if v.get("bide") else None)
        if lock:  # (Rollout, Uproar, Bide go on without more PP)
            return lock, []
        enc = v.get("encore")
        if enc and enc[0] != movelib.STRUGGLE and pplib.left(self.game, mon, enc[0]) <= 0:
            v.pop("encore", None)
        name = self.forced_effect_move(mon) or picked
        if name == "MIMIC" and self.vol(mon).get("mimic"):  # (Mimic's slot uses the copied move, on Mimic's PP)
            lines = self._spend_pp(mon, "MIMIC")
            self.held_after_pick(mon, "MIMIC")
            return self.vol(mon)["mimic"], lines
        locked = self.held_choice_lock(mon)  # (a Choice item: the move it's locked into, while it has PP)
        if locked and name != locked and locked in self._battle_moves(mon):
            name = locked
        if not name or (name != movelib.STRUGGLE and name in (getattr(mon, "moves", None) or [])
                        and pplib.left(self.game, mon, name) <= 0):
            name = self._battle_moves(mon)[0]
        lines = self._spend_pp(mon, name)
        self.held_after_pick(mon, name)  # (a Choice item locks it in; a Metronome counts the run)
        if name == movelib.STRUGGLE and not self.starter_battle and movelib.ensure_moves(self.game, mon) \
                and not pplib.usable_moves(self.game, mon, mon.moves):
            lines = [f"{self._label(mon)} has no moves left!"] + lines
        return name, lines

    def _end_if_fled(self, messages):
        """Teleport, Roar or Whirlwind in a wild battle: the battle ends after the message."""
        if getattr(self, "_flee_by_move", None) is None:
            return
        self._flee_by_move = None
        self.turn_actions.clear()
        self.phase = "MESSAGE"
        self.dialogue_box.callback = self.on_flee_complete

    def _answer_notes(self, label, damage):
        """Explain what the math answer did to this move (only when it made a difference)."""
        used = getattr(self, "_answer_used", None)
        mode = getattr(self, "_answer_mode", None)
        foe = self.opponent_pokemon
        if mode == "flinch" and damage and 0 < self.opponent_hp - damage                 and getattr(self, "_acts_second", None) == id(foe) and random.uniform(0, 100) < self.QUICK_FLINCH:
            self.__dict__.setdefault("_flinched", set()).add(id(foe))
            return ["Your lightning-fast answer startled the foe! It might flinch!"]
        if not damage:
            return []
        if used == "weak":
            return ["The answer was off, so the attack was weaker."]
        if used == "max_roll":
            return [f"Your speedy answer powered up {label}'s attack: max power!"]
        if used == "crit":
            return ["Your speedy answer helped land that critical hit!"]
        return []

    RAID_ALLY_POWER = 0.6   # (teammates help; your Pokemon still does most of it)
    RAID_ALLY_SHARE = 0.15  # ...together at most this much of the boss's HP a turn
    RAID_ALLY_HIT = 0.5     # (a Dynamax Adventure: the chance the boss also goes for one of your partners in a turn)

    # (Shield's own storm lines, common/btl_std RAID_Boss_14..17: by the Dynamax Adventure's knockouts left; 12-09)
    RAID_STORM = {3: "The storm raging above you is growing stronger!", 2: "The storm is growing even stronger!",
                  1: "The storm is getting too strong to withstand!"}

    def _raid_storm(self, left):
        return self.RAID_STORM.get(left) or (f"{self.game.player_name} was blown out of the den!" if left <= 0
                                             else "The storm grew stronger!")

    def _raid_kos(self):
        """A Dynamax Adventure's knockouts left, shared by you and your three partners across the whole run (Galar's
        Max Lair, 12-07: battle option "raid_kos" = {"left": 4}, the run's own dict), or None in any other battle."""
        kos = self.battle_options.get("raid_kos") if isinstance(getattr(self, "battle_options", None), dict) else None
        return kos if isinstance(kos, dict) else None

    def _raid_ko_back(self, mon, messages):
        """(A Tera Raid: time lost, and back at once - paldea_raids.ko_back.)
        Your Pokemon was knocked out in a Dynamax Adventure: one of the run's knockouts is used. While any are left it
        is back at once with its HP restored (as in Sword / Shield) and True is returned; the last one ends the run - False,
        and it faints as usual (your rental is your only Pokemon, so the battle is lost)."""
        if getattr(self.opponent_pokemon, "tera_row", None):
            from src.world import paldea_raids
            return paldea_raids.ko_back(self, mon, messages)
        kos = self._raid_kos()
        if kos is None:
            return False
        kos["left"] = max(0, int(kos.get("left", 0)) - 1)
        if kos["left"] <= 0:
            messages.append(self._raid_storm(0))
            return False
        self.player_hp = mon.current_hp = mon.get_max_hp()
        messages += [f"{mon.display_name.upper()} fainted!", self._raid_storm(kos["left"]),
                     f"{mon.display_name.upper()} is back in the fight!"]
        return True

    def _raid_partner_hit(self, foe, chart):
        """A Dynamax Adventure: now and then the boss goes for one of your partners too. A partner knocked out uses one
        of the run's knockouts and is back with its HP restored; the last one ends the run (you are blown out of the
        den). Returns the lines."""
        kos = self._raid_kos()
        alive = [a for a in getattr(self, "raid_allies", []) if a[2].current_hp > 0]
        if kos is None or not alive or self.opponent_hp <= 0 or random.random() >= self.RAID_ALLY_HIT:
            return []
        name, _sprite, target = random.choice(alive)
        infos = [movelib.info(self.game, m) for m in (foe.moves or [])]
        infos = [i for i in infos if (i.get("power") or 0) > 0] or [movelib.info(self.game, "TACKLE")]
        move = max(infos, key=lambda i: (i.get("power") or 0) * chart.get_multiplier(i.get("type"), target.types or []))
        special = str(move.get("category") or "").upper() == "SPECIAL"
        eff = chart.get_multiplier(move.get("type"), target.types or [])
        dmg, _c = balance.damage(foe.level, move.get("power") or 40, foe.stat_value("SPATK" if special else "ATTACK"),
                                 target.stat_value("SPDEF" if special else "DEFENSE"),
                                 stab=move.get("type") in (foe.types or []), effectiveness=eff)
        target.current_hp = max(0, target.current_hp - (max(1, dmg) if eff else 0))
        lines = [f"Foe {foe.display_name.upper()} used {str(move.get('name', 'TACKLE')).replace('-', ' ')} on {name}'s "
                 f"{target.display_name.upper()}!"]
        if eff > 1:
            lines.append("It's super effective!")
        if target.current_hp > 0:
            return lines
        kos["left"] = max(0, int(kos.get("left", 0)) - 1)
        lines.append(f"{name}'s {target.display_name.upper()} fainted!")
        if kos["left"] > 0:
            target.current_hp = target.get_max_hp()
            return lines + [self._raid_storm(kos["left"]), f"{name}'s {target.display_name.upper()} is back in the fight!"]
        lines.append(self._raid_storm(0))   # (the run is over: everyone is blown out)
        self.player_hp = self.player_pokemon.current_hp = 0
        self.turn_actions.clear()
        self.fainting_side = "player"
        self._raid_blown_out = True
        return lines

    def raid_allies_attack(self):
        """Each Max Raid teammate's Pokemon uses its strongest damaging move on the boss (Jordan, 11-06), one at a time, each
        a hit as the games (Jordan 12-17: its line, the boss reacts with the number, then its bar drains); then the boss's
        own strikes (_raid_allies_end)."""
        if self.player_hp <= 0 or self.opponent_hp <= 0:
            return
        self._raid_left = list(getattr(self, "raid_allies", []))
        self._raid_room = max(1, int(self.opp_max_hp * self.RAID_ALLY_SHARE))  # (what they can still do this turn)
        self._raid_said = []
        self._raid_ally_step()

    def _raid_ally_step(self):
        """The next partner's hit (a turn action of its own, so the bar drains before the next one strikes)."""
        foe = self.opponent_pokemon
        chart = TypeAdvantage(self.game.loader.area_data.get("TYPE_CHART", {}))
        from src.coop import raid as coop_raid
        left = self.__dict__.get("_raid_left") or []
        while left and self.opponent_hp > 0:
            name, _sprite, mon = left.pop(0)
            plan = coop_raid.plan_for(self, mon)
            if plan is not None:  # (a friend: their own move and answer)
                self._raid_said += coop_raid.human_attack(self, name, mon, plan) if plan else []
                continue
            infos = [movelib.info(self.game, m) for m in (mon.moves or [])]
            infos = [i for i in infos if (i.get("power") or 0) > 0] or [movelib.info(self.game, "TACKLE")]
            move = max(infos, key=lambda i: (i.get("power") or 0) * chart.get_multiplier(i.get("type"), foe.types or []))
            special = str(move.get("category") or "").upper() == "SPECIAL"
            eff = chart.get_multiplier(move.get("type"), foe.types or [])
            dmg, _c = balance.damage(mon.level, move.get("power") or 40,
                                     mon.stat_value("SPATK" if special else "ATTACK"),
                                     foe.stat_value("SPDEF" if special else "DEFENSE"),
                                     stab=move.get("type") in (mon.types or []), effectiveness=eff)
            dmg = min(self._raid_room, max(1, int(dmg * self.RAID_ALLY_POWER))) if eff else 0
            self._raid_room -= dmg
            extra = []
            if getattr(foe, "tera_row", None):
                from src.world import paldea_raids
                dmg = paldea_raids.hit(self, mon, move, dmg, extra)
            self.opponent_hp = max(0, self.opponent_hp - dmg)
            foe.current_hp = self.opponent_hp
            lines, self._raid_said = self._raid_said + [self.game.assets.get_text("used_move", name=f"{name}'s {mon.display_name.upper()}",
                                                                    move=str(move.get('name', 'TACKLE')).replace('-', ' ').upper())], []
            if eff > 1:
                lines.append("It's super effective!")
            self.turn_actions.insert(0, self._raid_ally_step if left and self.opponent_hp > 0 else self._raid_allies_end)
            self._show_move_text(lines + extra)
            self.feedback_timer = 30
            return
        self._raid_allies_end()

    def _raid_allies_end(self):
        """After the partners: the boss's own strikes."""
        foe = self.opponent_pokemon
        chart = TypeAdvantage(self.game.loader.area_data.get("TYPE_CHART", {}))
        from src.coop import raid as coop_raid
        lines, self._raid_said = list(self.__dict__.get("_raid_said") or []), []
        lines += coop_raid.boss_strikes(self)
        lines += self._raid_partner_hit(foe, chart)
        coop_raid.next_turn(self)
        if lines:
            self.dialogue_box.reset(lines)
            self.dialogue_box.set_visibility(True)
            self.feedback_timer = 30
            if self.__dict__.pop("_raid_blown_out", False):   # (the run's last knockout: your Pokemon goes down with it)
                self.dialogue_box.callback = self._start_faint_animation
                self.phase = "MESSAGE"

    def opponent_attack(self):
        if self.player_hp <= 0 or self.opponent_hp <= 0:
            return
        if not self._status_stops_silently_totem():
            lines = self._totem_call()   # (a Totem calls its ally instead of attacking: USUM)
            if lines:
                self.dialogue_box.reset(lines)
                self.dialogue_box.set_visibility(True)
                self.feedback_timer = 30
                return
        foe = self.opponent_pokemon
        label = f"Foe {foe.display_name.upper()}"
        stopped, pre = self._status_stops(foe, label)
        if not stopped:
            stopped, more = self.before_move(foe)  # confusion, infatuation
            pre = pre + more
        if stopped:
            self.dialogue_box.reset(pre)
            self.dialogue_box.set_visibility(True)
            self.feedback_timer = 30
            return
        mon = self.player_pokemon
        planned = getattr(self, "_foe_next_move", None)
        if planned and planned != movelib.STRUGGLE and pplib.left(self.game, foe, planned) <= 0:
            planned = None
        name, pp_lines = self._move_for_turn(foe, planned or self._ai_choose(foe, mon))
        self._foe_next_move = None
        self.foe_arms_z(foe)  # (Alola's Kahunas and Captains)
        self.opponent_move = name.replace("-", " ")
        damage, messages, _ = self._use_move(foe, mon, name, label, mon.display_name.upper(),
                                             self.player_max_hp, self.player_hp)
        messages = pre + messages + pp_lines + self.end_rampage_turn(foe)
        if mon is not self.player_pokemon:   # (it switched out in the middle of the move: nothing more to apply)
            damage = 0
        if getattr(foe, "tera_row", None):   # (a Tera Raid: the defence cheer)
            from src.world import paldea_raids
            damage = paldea_raids.guard(self, damage)
        if damage >= self.player_hp > 1 and affection.endures(mon):
            damage = self.player_hp - 1
            messages.append(affection.ENDURE_TEXT.format(n=mon.display_name.upper()))
        if mon is self.player_pokemon:
            self.player_hp = max(0, self.player_hp - damage)
            mon.current_hp = self.player_hp
            messages += self.mv_note_hit(foe, mon, damage)  # (Counter, Rage, Destiny Bond...)
        messages += self.held_after_action()  # (held berries: HP, a condition, a pinch)
        if damage:
            # For Runerigus / Basculegion: damage taken in this battle and overall.
            self._battle_damage[id(mon)] = self._battle_damage.get(id(mon), 0) + damage
            mon.counters["damage_total"] = mon.counters.get("damage_total", 0) + damage
        lunge = "opponent" if not self._start_move_anim(foe, name, "opponent", messages) and damage else None

        if self.player_hp <= 0 and self._raid_ko_back(mon, messages):
            pass   # (a Dynamax Adventure: knocked out, and straight back while the den's storm allows)
        elif self.player_hp <= 0:
            self.turn_actions.clear()  # a fainted Pokemon's queued move never happens
            self.fainting_side = "player"
            messages.append(f"{mon.display_name.upper()} fainted!")
            messages.extend(self._count_weather_on_faint())
            self.dialogue_box.callback = self._start_faint_animation
            self.phase = "MESSAGE"

        self._end_if_fled(messages)
        self._queue_pending_switch()
        self._show_move_text(messages, lunge)
        self.feedback_timer = 30

    def catch_offer_ready(self):
        """True if knocking the foe out now opens the catch window (wild battles)."""
        return False

    def try_trigger_wild_catch_prompt(self):
        return False

    def _bench_left(self):
        """Has the player a Pokemon able to battle besides the one out now?"""
        return any(p is not None and p is not self.player_pokemon and p.current_hp > 0
                   for p in self.game.story_manager.player_team)

    def _both_last_down(self):
        """The foe's faint is done and yours went down the same turn (Explosion, recoil), with none left to send in:
        it faints too and the battle ends. As the games from Gen 5: whoever blew up loses (Self-Destruct, Explosion,
        Misty Explosion); a recoil or Life Orb knockout is the attacker's win."""
        if self.player_hp > 0 or not self.player_pokemon or self._bench_left():
            return False
        lost = self.__dict__.get("_blast_by") is self.player_pokemon or (
            self.trainer_class != "WILD" and self.current_opponent_idx + 1 < len(self.opponent_team)
            and any(p is not None and p.current_hp > 0 for p in self.opponent_team[self.current_opponent_idx + 1:]))
        self.player_pokemon.current_hp = 0
        self.fainting_side = "player"   # (yours falls too, then its line - Jordan 12-17)

        def done():
            self.fainting_side = None
            self.trigger_outro(win=not lost)
        self._fall_then, self._fall_done = [f"{self.player_pokemon.display_name.upper()} fainted!"], done
        self.dialogue_box.set_visibility(False)
        self._start_faint_animation()
        return True

    def _start_pending_faint(self):
        """A Pokemon knocked out by recoil, burn, poison or sandstorm (not by an attack, which
        starts its own faint) faints now. Returns True if a faint started."""
        _ph = []
        if self._phase_next(_ph):   # (a fight in phases: knocked out by poison, recoil... back in its next one)
            self.dialogue_box.reset(_ph)
            self.dialogue_box.set_visibility(True)
            self.feedback_timer = 30
            return True
        if self.opponent_hp <= 0 and self.opponent_pokemon and (self.player_hp > 0 or self._bench_left())                 and self.catch_offer_ready():
            self.turn_actions.clear()  # (straight to the catch window: it stays in view, the XP comes last)
            self._xp_owed = True
            self.try_trigger_wild_catch_prompt()
            return True
        if self.opponent_hp <= 0 and self.opponent_pokemon:
            msgs = [f"Foe {self.opponent_pokemon.display_name.upper()} fainted!"]
            if self.player_hp > 0:
                msgs += self._award_battle_xp()
            side = "opponent"
        elif self.player_hp <= 0 and self.player_pokemon and (getattr(self.opponent_pokemon, "tera_row", None)
                                                              or self._raid_kos() is not None and self._raid_kos().get("left", 0) > 1):
            msgs = []   # (a Dynamax Adventure: poison, recoil... a knockout like any other, and back at once; the lines are
            self._raid_ko_back(self.player_pokemon, msgs)   #  shown and the turn goes on as it was)
            self.dialogue_box.reset(msgs)
            self.dialogue_box.set_visibility(True)
            self.feedback_timer = 30
            return True
        elif self.player_hp <= 0 and self.player_pokemon:
            msgs, side = [f"{self.player_pokemon.display_name.upper()} fainted!"], "player"
        else:
            return False
        self.turn_actions.clear()
        self.fainting_side = side
        self.phase = "MESSAGE"
        self.action_menu.set_visibility(False)
        if self.math_ui:
            self.math_ui.set_visibility(False)
        self.dialogue_box.set_visibility(False)
        self._fall_then = msgs   # (as the games: it falls, then "fainted!" - Jordan 12-17)
        self._start_faint_animation()
        return True

    def _faint_finish(self):
        """A fallen Pokemon's side goes on: the next one, a switch, or the battle's end."""
        if self.fainting_side == "player_switch":
            self.mv_switched_out(self.player_pokemon)
            self.player_pokemon = self.new_pkmn_switch

            if self.check_ditto_transform():
                pass
            else:
                self.setup_battle_matchup(reset_opponent_hp=False)
                self.mv_apply_baton(self.player_pokemon, getattr(self, "_baton", None))  # (Baton Pass)
                self._baton = None
                self.setup_action_menu()
                self.action_menu.set_visibility(False)
                self.phase = "PLAYER_SUMMON"
                self.player_summon_anim = PokemonSummonAnimation(self.game, self.player_pokemon, "player", use_back_sprite=True)
                self.dialogue_box.reset(f"Go! {__import__('src.world.galar_marks', fromlist=['named']).named(self.player_pokemon, upper=False)}!")   # (its title too: G7)

        elif self.fainting_side == "player":
            self.player_pokemon.current_hp = 0
            can_continue = any(p.current_hp > 0 for p in self.game.story_manager.player_team)
            piv = self.__dict__.pop("_pivot_after_ko", None)
            if can_continue and piv and piv[0] is self.opponent_pokemon and self.opponent_hp > 0 \
                    and self._bench(piv[0]):
                # (the foe's U-turn knocked yours out: it switches first, then you send one in)
                self._switch_foe_now(self._ai_switch_pick(self._bench(piv[0]), None), piv[1])
                self.phase = "MESSAGE"
                self.dialogue_box.callback = self.force_switch_menu
            elif can_continue:
                self.force_switch_menu()
            else:
                self.trigger_outro(win=False)
        else:
            self.opponent_pokemon.current_hp = 0
            piv = self.__dict__.pop("_pivot_after_ko", None)
            if self._both_last_down():
                pass
            elif self.trainer_class == "WILD":
                self.trigger_outro(win=True)
            else:
                bench = any(p.current_hp > 0 and p is not self.player_pokemon
                            for p in self.game.story_manager.player_team)
                if piv and piv[0] is self.player_pokemon and self.player_hp > 0 and bench \
                        and self.current_opponent_idx + 1 < len(self.opponent_team):
                    # (your U-turn knocked it out: you still switch, then the trainer sends its next one)
                    self._pivot_then_next_foe = True
                    self._pick_pivot(self._bench(self.player_pokemon), piv[1])
                elif self.current_opponent_idx + 1 < len(self.opponent_team) and bench and not self.no_switch:
                    self.phase = "SWITCH_PROMPT"
                    next_poke = self.opponent_team[self.current_opponent_idx + 1]
                    self._place_yes_no()

                    self.btn_yes.text = "YES"
                    self.btn_no.text = "NO"
                    self.btn_yes.callback = self.on_switch_yes
                    self.btn_no.callback = self.on_switch_no
                    self.btn_yes.set_visibility(True)
                    self.btn_no.set_visibility(True)

                    tr_display = (self.trainer_name
                                  or self.trainer_class)
                    msg = f"{tr_display} is about to use {next_poke.display_name}! Change Pokémon?"
                    self.dialogue_box.reset(msg)
                    self.dialogue_box.set_visibility(True)
                    self.dialogue_box.callback = None
                else:
                    self.phase = "TRAINER_SLIDE_IN"
                    self.trainer_slide_offset = 300
                    self.show_trainer = True
        if self.phase != "FAINT_ANIM_RUNNING":   # (yours falling too: _both_last_down)
            self.fainting_side = None

    def _start_faint_animation(self):
        self._ko_standing = False
        self.phase = "FAINT_ANIM_RUNNING"
        if self.renderer.hp_animating():   # (it falls once its bar is empty: update() starts it then)
            self._fall_wait = True
            return
        self._fall_wait = False
        self.dialogue_box.callback = None
        if self.fainting_side == "opponent":
            img = battle_sprite(self.opponent_pokemon, "opponent")
            self.faint_anim.start(img, sprite_rect(self.game, img, "opponent").topleft)
        elif self.fainting_side == "player":
            # Always run the animation (its end moves the battle on): 60 Gen 6-9 species have no
            # back sprite, and skipping it froze the battle for good (Nemona's first battle).
            p_img = battle_sprite(self.player_pokemon, "player")  # (its front, turned, without a back sprite)
            if p_img is None:
                p_img = pygame.Surface((1, 1), pygame.SRCALPHA)
            self.faint_anim.start(p_img, sprite_rect(self.game, p_img, "player").topleft)

    # Prize money as in the games: the opponent's highest level x a rate for its class. (A flat
    # 25,000 per Elite Four win let a lost League run be farmed for 200k+.)
    # (Jordan, 11-10: rewards were far too high: $1,000 and 3 Poke Balls for every win, wild ones too.)
    PRIZE_RATE = {"CHAMPION": 200, "ELITE_FOUR": 100, "GYM_LEADER": 100, "ROCKET_LEADER": 100,
                  "COMMANDER": 60, "RIVAL": 40, "WILD": 10}
    PRIZE_RATE_TRAINER = 20  # (any other trainer: a Youngster at Lv12 pays $240)

    def _calc_money_reward(self):
        rate = self.PRIZE_RATE.get(self.trainer_class, self.PRIZE_RATE_TRAINER)
        top = max((p.level for p in self.opponent_team if p), default=10)
        from src.world import paldea_prizes   # (Paldea: each trainer's own rate, Scarlet's file; 12-12)
        own = paldea_prizes.prize(self.game.story_manager, self.trainer_name, self.trainer_class, top)
        if own is not None:
            return own
        from src.world import boosts as _bst   # (a Prize Money boost: a Pass Power, an O-Power... src/world/boosts.py)
        _pm = _bst.value(self.game.story_manager, "prize")
        return int(rate * top * _pm) if _pm else rate * top

    def _calc_candy_reward(self):
        total = sum(len(b) for b in self.game.story_manager.badges.values())
        if self.trainer_class == "CHAMPION":
            return 10
        if self.trainer_class == "ELITE_FOUR":
            return 4
        if self.trainer_class == "GYM_LEADER":
            return max(1, total // 4 + 1)
        return 0

    def advance_victory_sequence(self):
        if self.phase == "VICTORY_TEXT":
            self.phase = "REWARD_TEXT"
            msgs = []

            if self.badge_reward:
                badge_name = self.badge_reward.replace("_", " ").title()
                msgs.append(f"You received the {badge_name} Badge!")
                from src.world import hms
                for hm in hms.hms_for_badge(self.game.story_manager.get_current_region(), self.badge_reward):
                    if self.game.story_manager.inventory.get(hm, 0) <= 0:
                        msgs.append(f"You received {hms.item_name(hm)}! It opens new paths on your journey.")
                _reg = str(self.game.story_manager.get_current_region()).upper()
                if _reg in hms.FIELD_STRICT:   # (Kanto, FireRed's rule: the badge lets a move be used outside battle)
                    for _hm, _b in hms.USE_BADGE.get(_reg, {}).items():
                        if _b == hms._norm(self.badge_reward):
                            msgs.append(f"With it, {hms.item_name(_hm)[3:]} can be used outside of battle!")

            money_reward = 0 if self.battle_options.get("no_prize") else self._calc_money_reward()   # ("no_prize": the Trainer Hill)
            if self._double_prize():
                money_reward *= 2
            if money_reward > 0:
                msgs.append(f"You got ${money_reward:,} for winning!")
                from src.world import mom_savings   # (HGSS: Mom's quarter of a trainer battle's prize; 12-13)
                if self.is_trainer_battle and mom_savings.saving(self.game, money_reward):
                    msgs.append("Some of it was sent to Mom!")
            if self._mv()["money"]:
                msgs.append(f"You picked up ${self._mv()['money']:,}!")  # (Pay Day's coins)

            candy = self._calc_candy_reward()
            if candy > 0:
                label = "Rare Candy" if candy == 1 else "Rare Candies"
                msgs.append(f"You received {candy} {label}!")

            balls = self.rewards.get("balls", 0) if self.game.story_manager.catch_unlocked() and not self.starter_battle else 0   # (none from the opening rival battle, or before you can catch: Jordan, 11-15)
            if balls > 0:
                msgs.append(f"You got {balls} Poké Balls!")
            tm = self._tm_reward()
            if tm:
                from src.pokemon import tms
                msgs.append(f"You received {tms.label(self.game, tm)}!")

            key_items = self.game.loader.area_data.get("GAME_CONFIG", {}).get("KEY_ITEMS", [])
            for item, qty in self.rewards.items():
                if item == "balls":
                    continue
                if item.startswith(("POKEMON_", "EGG_")):
                    continue
                if item.startswith("RIBBON_"):   # (a Ribbon for the whole team: Red's Legend Ribbon, HGSS; Johto 12-14)
                    from src.pokemon.contest import ribbon_label
                    msgs.append(f"{getattr(self.game, 'player_name', 'You')} put the {ribbon_label(item[7:])} on the team!")
                    continue

                if item in key_items and self.game.story_manager.inventory.get(item, 0) > 0:
                    msgs.append(f"You already have the {item.replace('_', ' ').title()}!")
                    msgs.append("You received 2 RARE CANDYs instead!")
                else:
                    from src.pokemon import tms as _tms
                    name = _tms.label(self.game, item) if _tms.is_tm(item) else item.replace("_", " ").title()   # ("TM48 Rock Tomb")
                    if qty == 1:
                        msgs.append(f"You received {name}!")
                    else:
                        msgs.append(f"You received {qty} {name}s!")

            self.dialogue_box.reset(msgs)

    def _tm_reward(self):
        """The TM this win gives (picked once): every Leader, Elite Four member and Champion, and
        route trainers often (src/pokemon/tms.py)."""
        if "_tm_won" not in self.__dict__:
            from src.pokemon import tms
            story = self.game.story_manager
            region = story.get_current_region()
            badges = 8 if story.is_region_champion(region) else len(story.badges.get(region, []))
            types = [t for p in (self.opponent_team or []) if p for t in (p.types or [])]
            cls = self.trainer_class
            if cls == "RIVAL" or getattr(self, "is_boss_battle", False) and cls not in tms.LEADER_CLASSES:
                cls = "TRAINER"
            own = any(tms.is_tm(k) for k in (self.rewards or {}))   # (a Leader with their game's own TM in their rewards gives that,
            self._tm_won = tms.reward(self.game, badges, cls, types) if self.player_won and not own else None   # not a random one too: 11-22)
        return self._tm_won

    # ---- "level_cap" (Unova 11-23, Jordan: "Lv 50, as Black 2" for the Battle Subway): your Pokemon above the cap battle at
    #      it - their stats worked out at that level - for this battle only, gain no Exp. here, and are put back as they were
    #      (their own level and Exp., the same share of their HP) when the battle ends, won, lost or run from.
    def _level_cap_apply(self):
        cap = self.battle_options.get("level_cap")
        self._cap_saved = []
        if not cap:
            return
        cap = int(cap)
        for p in getattr(self.game.story_manager, "player_team", None) or []:
            if p is None or int(p.level) <= cap:
                continue
            share = (p.current_hp / max(1, p.get_max_hp())) if p.current_hp > 0 else 0.0
            self._cap_saved.append((p, p.level, p.xp))
            p.level = cap
            p.current_hp = max(1, round(share * p.get_max_hp())) if share > 0 else 0

    def _level_cap_restore(self):
        for p, level, xp in getattr(self, "_cap_saved", None) or []:
            share = (p.current_hp / max(1, p.get_max_hp())) if p.current_hp > 0 else 0.0
            p.level, p.xp = level, xp
            p.current_hp = max(1, round(share * p.get_max_hp())) if share > 0 else 0
        self._cap_saved = []

    def _sky_apply(self):
        """A Sky Battle: only your eligible Pokemon take part (the rest wait out of it, as in X)."""
        self._sky_saved = None
        if not self.battle_options.get("sky"):
            return
        from src.world import sky_battle
        story = self.game.story_manager
        full = list(getattr(story, "player_team", None) or [])
        fit = [p for p in full if sky_battle.eligible(self.game, p)]
        if fit:
            self._sky_saved = full
            story.player_team = fit

    def _sky_restore(self):
        if getattr(self, "_sky_saved", None) is not None:
            self.game.story_manager.player_team = self._sky_saved
            self._sky_saved = None

    def _sky_soft_loss(self):
        """Out of eligible Pokemon with others still able: no white-out - back where you stood (X). Rudy's type rounds
        too ("type_round": one Pokemon a round, the rest waiting - src/world/orange_gyms.py, Orange 12-13), and Luana's
        first-knockout match ("first_ko": lost at one knockout, the rest still able - battle_double.py)."""
        if self.battle_options.get("first_ko") and getattr(self, "_first_ko", None):
            return any(p is not None and p.current_hp > 0 for p in (self.game.story_manager.player_team or []))
        return bool((self.battle_options.get("sky") or self.battle_options.get("type_round")) and any(
            p is not None and p.current_hp > 0 and p not in (self.game.story_manager.player_team or [])
            for p in (getattr(self, "_sky_saved", None) or [])))

    def exit_battle(self, lost=False):
        from src.pokemon import pokerus as _pkrs   # (after any battle: Pokerus may pass to a party neighbour - 12-13)
        _pkrs.spread(self.game)
        __import__("src.pokemon.field_abilities", fromlist=["after_battle"]).after_battle(self.game)   # (Pickup / Honey Gather, 12-13)
        if not self.is_trainer_battle:   # (a wild one beaten or lost: a Funfest Mission's count, 12-13)
            __import__("src.world.funfest", fromlist=["battle_over"]).battle_over(self, "won" if self.player_won and not lost else "lost")
            __import__("src.world.dexnav", fromlist=["ended"]).ended(self.game, self.opponent_pokemon, "won" if self.player_won and not lost else "lost")
        self._sky_restore()
        __import__("src.world.frontier_rules", fromlist=["pick"]).rental_restore(self)   # (the Battle Factory: your own team back)
        self._level_cap_restore()
        _after = getattr(self, "after_battle", None)   # (a battle's own reckoning once it's over: Inver's rewards, Batch 15)
        if callable(_after):
            _after(self, bool(self.player_won and not lost))
        for _foe in (self.opponent_team or []):   # (a Poke Spot's snack visitor: battled, caught or run from - it's gone; Orre 8d)
            if _foe is not None and getattr(_foe, "snack_visitor", None):
                from src.world import poke_snacks
                poke_snacks.visitor_gone(self.game, _foe.snack_visitor)
        if getattr(self, "battle_cd", None) is not None:   # (a Battle CD: your own team back before anything else - src/world/battle_cd.py)
            from src.world import battle_cd
            self._cd_said = battle_cd.after_battle(self.game, self, bool(self.player_won and not lost))
        if getattr(self, "bingo", None) is not None:   # (a Battle Bingo panel: your team back, the panel cleared or not - src/world/battle_bingo.py)
            from src.world import battle_bingo
            self._cd_said = battle_bingo.after_battle(self.game, self, bool(self.player_won and not lost))
        if self.starter_battle:   # (the opening rival battle: your team is healed afterwards, won or lost: Jordan, 11-15)
            for p in self.game.story_manager.player_team:
                if p:
                    p.heal_full()
        if not lost and self.player_won and self._tm_reward():
            self.game.story_manager.add_item(self._tm_reward(), 1)
        if not lost and self.player_won and self.is_trainer_battle:
            from src.world import feats as _feats
            _feats.note(self.game.story_manager, "trainers")   # (a Feat: trainer battles won)
            if str(getattr(self, "victory_flag", "") or "").startswith("b2_sport_"):
                _feats.note(self.game.story_manager, "sports")   # (Black 2's Battle Repeater: Big Stadium / Small Court, 12-13)
        from src.pokemon import mega_clock
        kept = mega_clock.state(self.game).get("mon") if mega_clock.active(self.game) else None
        coins = self.mv_battle_end()  # (types, items and Transform back as they were)
        if coins and not lost:  # (Pay Day / Make It Rain)
            self.game.story_manager.money += coins
        for p in [*(getattr(self, "opponent_team", None) or []), getattr(self, "opponent_pokemon", None)]:
            if p is not None:
                end_dynamax(p)   # (a Leader's Dynamax Pokemon its own size again)
        for p in self.game.story_manager.player_team:
            gimmick_end_battle(p)  # (a Terastallized Pokemon's own types)
            if p is not kept:  # (a Mega from the map stays one for the rest of its minute)
                forms.revert_form(p)
            if not lost and p.current_hp > 0:
                taken = getattr(self, "_battle_damage", {}).get(id(p), 0)
                p.counters["damage_battle"] = max(p.counters.get("damage_battle", 0), taken)
        if self.trainer_index is not None:
            area_key = self.game.story_manager.current_area_key
            self.game.story_manager.mark_trainer_defeated(area_key, self.trainer_index)

        if (self.victory_flag and not (self.battle_type == "gym" and not self.player_won)
                and not ((self.battle_options.get("sky") or self.battle_options.get("type_round") or self.battle_options.get("first_ko"))
                         and not self.player_won)   # (a lost Sky Battle: try again, as in X; Rudy's rounds, Luana's match: Orange 12-13)
                and not (self.trainer_class == "WILD" and (lost or not self.player_won))):   # (a story legend you lost to or ran from is there to retry, as in the games; a win sets it in _record_boss_win - 12-10)
            # (a lost gym/League match must not count: Lance's beat_elite_four, beat_champion)
            self.game.story_manager.story_flags[self.victory_flag] = True
        if self.player_won and self.battle_options.get("heal_after"):   # (a tag partner patches your team up after: Barry at Spear Pillar)
            from src.states.overworld.area_transition import heal_team
            heal_team(self.game)

        if self.badge_reward:
            region = self.game.story_manager.get_current_region()
            earned = self.game.story_manager.badges.setdefault(region, [])
            if self.badge_reward not in earned:
                earned.append(self.badge_reward)
            from src.world import hms
            hms.give_for_badges(self.game.story_manager)  # this badge's HM (Cut, Surf...)

        money_reward = 0 if lost or getattr(self, "bingo", None) is not None else self._calc_money_reward()   # (Bingo pays at the desk)
        if self._double_prize():
            money_reward *= 2
        self.game.story_manager.money += money_reward
        if self.is_trainer_battle and money_reward > 0:
            from src.world import mom_savings   # (Mom's savings, HGSS: src/world/mom_savings.py)
            mom_savings.on_prize(self.game, money_reward)

        candy = 0 if lost else self._calc_candy_reward()
        if candy > 0:
            self.game.story_manager.add_item("RARE_CANDY", candy)

        if not lost and self.player_won and self.is_trainer_battle and getattr(self, "battle_cd", None) is None \
                and getattr(self, "bingo", None) is None:
            from src.world import poke_snacks   # (Orre: a beaten trainer sometimes leaves a Poke Snack - XD; batch 8d)
            if poke_snacks.trainer_reward(self.game):
                pass
        reward_balls = self.rewards.get("balls", 3)
        catching = self.game.story_manager.catch_unlocked()
        if not catching or self.starter_battle:   # (no Poke Balls from the opening rival battle, or from any battle before the
            reward_balls = 0                       #  region lets you catch: Jordan 11-15)

        key_items = self.game.loader.area_data.get("GAME_CONFIG", {}).get("KEY_ITEMS", [])
        for item, qty in self.rewards.items():
            if item == "balls":
                continue
            if item.startswith("POKEMON_"):
                if not lost:
                    from src.world import story_events
                    story_events.gift_pokemon(self.game, int(item[8:]))
                continue
            if item.startswith("EGG_"):   # (an Egg won: Riley's Riolu Egg after Iron Island, Platinum)
                if not lost:
                    from src.pokemon import breeding
                    breeding.gift_egg(self.game, int(item[4:]))
                continue
            if item.startswith("RIBBON_"):   # (a Ribbon on every Pokemon on the team, once each: "RIBBON_LEGEND" - beating Red on Mt.
                if not lost and self.player_won:   #  Silver, as HGSS; src/pokemon/contest.py SPECIAL_RIBBONS names it. Johto 12-14)
                    for p in self.game.story_manager.player_team:
                        if p is not None and not getattr(p, "is_egg", False) and item[7:] not in (getattr(p, "ribbons", None) or []):
                            p.ribbons.append(item[7:])
                continue

            if item in key_items and self.game.story_manager.inventory.get(item, 0) > 0:
                self.game.story_manager.add_item("RARE_CANDY", 2)
            else:
                self.game.story_manager.add_item(item, qty)

        vf = str(self.victory_flag or "")
        if self.player_won and (vf == "beat_champion" or (vf.startswith("beat_") and vf.endswith("_champion"))):
            # Any region's title: home to celebrate, where the post-title story runs (Mom's call,
            # linked PCs, the road to the next region). The lobby would already be in rematch mode.
            story = self.game.story_manager
            story.story_flags[f"gym_progress_{story.current_area_key}"] = 0  # next visit: rematch from match 1
            # The title can be won outside the League (Unova: Ghetsis at N's Castle), so reset the
            # region's League too.
            from src.states.overworld import is_league
            region = story.get_current_region()
            for key, area in self.game.loader.area_data.get("STORY_PROGRESSION", {}).items():
                if str(area.get("region") or "").upper() == region and area.get("gym") and is_league(area["gym"]):
                    story.story_flags[f"gym_progress_{key}"] = 0
            if vf == "beat_champion":
                story.story_flags["beat_elite_four"] = True
            _hof = f"hall_of_fame_count_{region.lower()}"   # (how many times you've entered this region's Hall of Fame: ORAS's
            story.story_flags[_hof] = int(story.story_flags.get(_hof, 0) or 0) + 1   #  second-time gifts; 11-19)
            if story.story_flags[_hof] >= 2:
                story.story_flags[f"hall_of_fame_twice_{region.lower()}"] = True
            if hasattr(self.game, "music"):
                self.game.music.hall_of_fame()  # (the Hall of Fame theme after a Champion win, as on the title screen)
            home = story.get_region_start(story.get_current_region()).get("start_area") or "PALLET_TOWN"
            try:  # persist the title right away (Mom's call, exit dialogue, region select read it)
                self.game.update_save_data()
                self.game.data.save()
            except Exception as e:  # never block the victory screen on a save error
                print("Champion save failed:", e)
            from src.states.overworld.gym_lobby import in_room, back_to_room
            from src.states.overworld.walk_town import story_map as _town_map
            _rooms = (_town_map(self.game, story.current_area_key) or {}).get("rooms") or {}
            _hof_room = "hall_of_fame" in _rooms or any(   # (or a room whose scene is the Hall of Fame: Unova's "hof", 11-30 -
                (sc.get("event") or {}).get("scene") == "hall_of_fame"   #  Iris's win went straight to the screen and home,
                for r in _rooms.values() if isinstance(r, dict) for sc in (r.get("scenes") or []) if isinstance(sc, dict))   #  never into the Hall)
            _walked_room = (getattr(self.game, "walk_town_room", None) or (None,))[0] == story.current_area_key   # (an event battle in
            if (in_room(self.game) or _walked_room) and _hof_room:   # one of its rooms: Unova's Iris) (a walked League with its Hall of Fame: FireRed's Indigo
                story.story_flags[f"hall_of_fame_due_{story.current_area_key}"] = True   # Plateau; back in the Champion's
                from src.states.overworld import CityState                                # room, Oak walks you there, then home)
                back_to_room(self.game, CityState(self.game))
                return
            from src.states.overworld import AreaTransitionState
            from src.states.hall_of_fame import HallOfFameState   # (the team one by one, the group, Mom's call: 11-19)
            self.game.change_state(HallOfFameState(self.game, region, lambda said: self.game.change_state(
                AreaTransitionState(self.game, home, initial_message=said + ["You returned home to share your victory!"]))))
            return

        if self.battle_type == "gym":
            prog_key = f"gym_progress_{self.game.story_manager.current_area_key}"
            if self.player_won:
                self.game.story_manager.story_flags[prog_key] = self.game.story_manager.story_flags.get(prog_key, 0) + 1
            from src.states.overworld import GymLobbyState, evolve_ready_party
            from src.states.overworld.gym_lobby import in_room, back_to_room
            if in_room(self.game):  # (the Leader battled in their Gym's room: back there)
                from src.states.overworld import CityState
                _st = self.game.story_manager
                if self.player_won:  # (a League's rooms: this room's door on opens, "league_won_<area>_<how many beaten>")
                    _st.story_flags[f"league_won_{_st.current_area_key}_{_st.story_flags.get(prog_key, 0)}"] = True
                self.game.gym_room_return = None
                room = CityState(self.game)
                if self.player_won and evolve_ready_party(self.game, room):
                    return
                back_to_room(self.game, room)
                return
            lobby = GymLobbyState(self.game, None)
            if self.player_won and evolve_ready_party(self.game, lobby):
                return
            self.game.change_state(lobby)
            return

        if self.battle_type == "rival":
            if self.game.story_manager.get_current_region() == "JOHTO":  # Silver (whatever he's called)
                self.game.story_manager.story_flags["defeated_rival_johto"] = True
            else:
                self.game.story_manager.story_flags["defeated_rival_kanto"] = True

        if self.trainer_class == "RIVAL" and self.game.story_manager.current_area_key == "PALLET_TOWN":
            outcome = self.game.story_manager.get_victory_outcome(battle_type="rival")
            play_state_data = getattr(self, 'play_state_data', {})
            self.game.story_manager.balls_left += reward_balls + (outcome.get("rewards", {}).get("balls", 5) if catching and not self.starter_battle else 0)
            from src.states.overworld import PlayState, AreaTransitionState
            self.game.states["play"] = PlayState(self.game, restore_data=play_state_data)

            next_area = outcome["next_area"]
            message = outcome.get("message")
            transition_state = AreaTransitionState(
                self.game,
                next_area,
                initial_message=message
            )

            self.game.change_state(transition_state)
            return

        play_state_data = getattr(self, 'play_state_data', {}).copy()
        self.game.story_manager.balls_left += reward_balls  # the one ball count (see PlayState)

        area_key = self.game.story_manager.current_area_key

        for p in self.game.story_manager.player_team:
            if hasattr(p, "revert_transform"):
                p.revert_transform()
        if kept is not None and not forms.is_changed(kept):  # (a Mega from the map: still one, for its minute)
            forms.apply_form(self.game.assets, kept, mega_clock.state(self.game).get("form"))

        area_info = self.game.loader.area_data.get("STORY_PROGRESSION", {}).get(area_key, {})

        if area_info.get("area_type") == "town":
            from src.states.overworld import CityState
            pygame.event.clear()
            self.game.states["city"] = CityState(self.game)
            next_state = self.game.states["city"]
        else:
            from src.states.overworld import PlayState
            pygame.event.clear()
            self.game.states["play"] = PlayState(self.game, restore_data=play_state_data)
            next_state = self.game.states["play"]

        if isinstance(getattr(self, "facility", None), dict) and self.facility.get("world"):
            # (a region's facility battle, 11-23 - FireRed's Trainer Tower first: no whiting out (healed, as the Frontier);
            #  src/world/<world>.py after_battle(game, info, won) -> lines to say back on the map, or a function that
            #  goes on itself (the next battle, a warp back to the lobby))
            import importlib
            self.facility["battle_turns"] = self.turn_count   # (this battle's turns: the Pokemon Mansion's exact-turn challenge)
            nxt = importlib.import_module("src.world." + str(self.facility["world"])).after_battle(self.game, self.facility, bool(self.player_won and not lost))
            if callable(nxt):
                nxt()
                return
            if nxt and next_state is not None:   # (a walked town speaks with npc_say - Motostoke's Gym mission, Galar 12-09)
                if hasattr(next_state, "say"):
                    next_state.say(nxt)
                elif hasattr(next_state, "npc_say"):
                    next_state.npc_say(nxt, lambda: None)
                else:
                    next_state.show_dialogue(nxt)
        if getattr(self, "xd_colo", None) is not None:   # (XD's Orre Colosseum after the title: four in a row - src/world/xd_colosseum.py)
            from src.world import xd_colosseum
            nxt = xd_colosseum.after_battle(self.game, self.xd_colo, bool(self.player_won and not lost))
            if callable(nxt):   # (the round's next battle, at once: no healing in between)
                nxt()
                return
            self._cd_said = nxt   # (said back at the desk, the way a Battle CD's result is)
        if getattr(self, "battle_cd", None) is not None or getattr(self, "xd_colo", None) is not None \
                or getattr(self, "bingo", None) is not None:   # (a Battle CD's result, said back in the lab; a Bingo panel's at the desk)
            said = getattr(self, "_cd_said", None)
            if said and next_state is not None:   # (R6 11-24: Feats reached in this battle are said after the result, here - else the
                said = list(said) + self.game.story_manager.catch_milestones()   #  town's return pop-up replaced the result's lines)
            if said and next_state is not None:   # (a walked town speaks with npc_say; a menu place with show_dialogue)
                if hasattr(next_state, "say"):
                    next_state.say(said)
                elif hasattr(next_state, "npc_say"):
                    next_state.npc_say(said, lambda: None)
                else:
                    next_state.show_dialogue(said)
        elif getattr(self, "frontier", None):  # a Battle Frontier streak's battle: the streak goes on, ends, or a Symbol
            from src.world import frontier
            said = frontier.after_battle(self.game, self.frontier, bool(self.player_won and not lost))
            then = None
            if self.frontier in frontier.TREE and next_state is not None:   # (the Battle Tree: the Trainer you beat may be scouted
                from src.world import battle_tree                            #  for the Multi Battles - asked once the lines are said)
                then = battle_tree.scout_then(self.game, self.frontier, bool(self.player_won and not lost), next_state)
            if (said or then) and next_state is not None:   # (a menu place says it with show_dialogue; a walked town - Kiloude's Maison - with npc_say)
                said = list(said or ["..."])
                if hasattr(next_state, "say"):
                    next_state.say(said, then) if then else next_state.say(said)
                elif hasattr(next_state, "npc_say"):
                    next_state.npc_say(said, then or (lambda: None))
                else:
                    next_state.show_dialogue(said, callback=then) if then else next_state.show_dialogue(said)

        if next_state and hasattr(next_state, "check_for_evolution"):
            if next_state.check_for_evolution():
                return
        elif next_state is not None and not lost:
            from src.states.overworld import evolve_ready_party
            if evolve_ready_party(self.game, next_state):
                return

        self.game.change_state(next_state)

    def draw(self):
        screen = self.game.screen
        if hasattr(self, "renderer") and hasattr(self, "_exp_waits"):
            self.renderer.exp_hold = self._exp_waits()   # (Exp. only after the fall - Jordan 12-17)
        if getattr(self, "overworld", None) is not None:  # Options > BATTLE STYLE: OVERWORLD (on the map)
            self.overworld.draw(screen, self)
            if getattr(self, "raid_allies", None):
                self._draw_raid_allies(screen)
            self.overworld.draw_ui(screen)   # (its boxes floating over the map)
            return

        is_summoning_enemy = (self.phase == "ENEMY_SUMMON" and self.enemy_summon_anim is not None)
        is_summoning_player = (self.phase == "PLAYER_SUMMON")
        screen.set_clip(pygame.Rect(0, 0, self.game.width, Utils.get_full_dialogue_rect(self.game).top))   # (the field: nothing

        self.renderer.draw(
            screen,
            self.opponent_pokemon,
            self.player_pokemon,
            self.opponent_hp,
            self.player_hp,
            self.opp_max_hp,
            self.player_max_hp,
            self.adv_opp,
            self.adv_player,
            self.is_trainer_battle,

            self.trainer_sprite if (self.phase == "INTRO" or self.show_trainer) else None,
            self.background,
            anim_ctrl=self.anim_ctrl,
            move_anim=self.move_anim, keep_battlers=(self.standing(self.opponent_pokemon), self.standing(self.player_pokemon)),
            fainting_side="player" if is_summoning_player else (self.fainting_side if (self.phase == "FAINT_ANIM_RUNNING" or self.phase == "RETRACT_ANIM") else None),
            trainer_x_offset=self.trainer_slide_offset,
            hide_opponent=is_summoning_enemy or self._snag_hides()
        )
        self._draw_weather(screen)

        if (self.phase == "FAINT_ANIM_RUNNING" or self.phase == "RETRACT_ANIM") and self.faint_anim.active:
            self.faint_anim.draw(screen)

        if self.phase == "ENEMY_SUMMON" and self.enemy_summon_anim:
            self.enemy_summon_anim.draw(screen)

        if self.phase == "PLAYER_SUMMON" and self.player_summon_anim:
            self.player_summon_anim.draw(screen)
        if getattr(self, "raid_allies", None):
            self._draw_raid_allies(screen)
        screen.set_clip(None)   # draws into or behind the text box: a back sprite sliding in stops at its top edge)
        if self.battle_options.get("styles"):   # (S12: who acts next)
            __import__("src.states.battle_styles", fromlist=["draw_order"]).draw_order(self, screen)

        self.game.ui_manager.draw(screen)
        self._snag_draw(screen)
        if getattr(self, "noble", None):   # (a Noble's frenzy gauge: src/world/noble.py, Hisui 12-01)
            from src.world import noble as _noble
            _noble.draw(self, screen)

    def _draw_raid_allies(self, screen):
        """The Max Raid teammates, small, down the left: each trainer's name and Pokemon."""
        if getattr(self.opponent_pokemon, "tera_row", None):   # (a Tera Raid's time and shield under them)
            from src.world import paldea_raids
            paldea_raids.draw(self, screen)
        from src.ui import theme
        from src.minigames.base import icon
        fonts = self.game.assets.fonts
        for k, (name, _sprite, mon) in enumerate(self.raid_allies):
            r = pygame.Rect(16, 150 + k * 62, 300, 56)
            pygame.draw.rect(screen, (30, 36, 58), r, border_radius=10)
            pygame.draw.rect(screen, (200, 60, 120), r, 2, border_radius=10)
            _iid = mon.id   # (a form with no party icon of its own - the crowned Zacian / Zamazenta, G14: its species')
            if not __import__("os").path.exists(__import__("os").path.join(self.game.assets.assets_dir or "", "graphics", "sprites", "icons", f"{int(_iid)}.png")):
                _iid = getattr(mon, "meta_id", None) or _iid
            img = icon(self.game, _iid, 48)
            screen.blit(img, img.get_rect(center=(r.x + 30, r.centery)))
            theme.shadow_text(screen, name, fonts["caption"], r.x + 60, r.y + 6, color=(255, 255, 255), shadow=(10, 10, 20))
            theme.shadow_text(screen, f"{mon.display_name.upper().split('-')[0]} Lv{mon.level}", fonts["caption"], r.x + 60, r.y + 28,
                              color=(255, 200, 230), shadow=(10, 10, 20))
            if self._raid_kos() is not None:   # (a Dynamax Adventure: each partner's HP, carried through the run)
                share = max(0.0, min(1.0, mon.current_hp / max(1, mon.get_max_hp())))
                bar = pygame.Rect(r.x + 60, r.bottom - 7, 220, 4)
                pygame.draw.rect(screen, (60, 60, 70), bar)
                pygame.draw.rect(screen, (90, 210, 110) if share > 0.5 else (230, 200, 60) if share > 0.2 else (220, 70, 60),
                                 (bar.x, bar.y, int(bar.w * share), bar.h))
        kos = self._raid_kos()
        if kos is not None and self.raid_allies:   # (and the knockouts left before the den's storm ends the run)
            r = pygame.Rect(16, 150 + len(self.raid_allies) * 62, 300, 34)
            pygame.draw.rect(screen, (30, 36, 58), r, border_radius=10)
            pygame.draw.rect(screen, (120, 80, 200), r, 2, border_radius=10)
            theme.shadow_text(screen, f"STORM: {int(kos.get('left', 0))} KO{'s' if int(kos.get('left', 0)) != 1 else ''} LEFT",
                              fonts["caption"], r.x + 12, r.y + 7, color=(230, 210, 255), shadow=(10, 10, 20))

    # A move that didn't go off shows no animation.
    MOVE_FAILED = ("attack missed!", "avoided the attack", "protected itself!", "But it failed!", "It doesn't affect")

    def _ow_note_move(self, user, name, side, messages, target=None):
        """On the map (OVERWORLD style): remember the move that went off, for the map's own attack (src/vfx/map_attacks.py:
        a lunge, a beam or a ring in its type's look), played by _hold_for_move_anim in place of the animation and lunge."""
        used = self.game.assets.get_text("used_move", name="", move="").strip(" !")
        self._ow_move = None
        if any(used and used in m for m in messages) and not any(f in m for m in messages for f in self.MOVE_FAILED) \
                and self.__dict__.get("_charging", {}).get(id(user)) != name:
            if target is None:
                target = self.opponent_pokemon if side == "player" else self.player_pokemon
            self._ow_move = {"name": name, "side": side, "user": user, "target": target}

    def _start_move_anim(self, user, name, side, messages):
        """Start the move's animation (Pokemon Orre's, src/vfx/move_anim.py) if it went off and has one; its
        text and the HP bars wait for it. False if there's none (the plain lunge is used then)."""
        if getattr(self, "overworld", None) is not None:   # (on the map: its own attack, _ow_note_move)
            self._ow_note_move(user, name, side, messages)
            return False
        used = self.game.assets.get_text("used_move", name="", move="").strip(" !")
        if not any(used and used in m for m in messages) or any(f in m for m in messages for f in self.MOVE_FAILED)                 or self.__dict__.get("_charging", {}).get(id(user)) == name:
            return False
        anim, swapped = move_anims.find(self.game.assets.assets_dir, name, side)
        if not anim:
            return False
        other = "opponent" if side == "player" else "player"
        mons = {"player": self.player_pokemon, "opponent": self.opponent_pokemon}
        from src.core import settings
        if not settings.get(self.game.story_manager, "move_anims"):
            return False
        self.move_anim_name, self.move_anim_side = name, side  # (co-op: those watching play it too)
        self.move_anim = move_anims.MoveAnimation(
            self.game, anim, battle_spot(self.game, mons[side], side), battle_spot(self.game, mons[other], other),
            Utils.get_full_dialogue_rect(self.game).top, swapped, side)
        return True

    def _used_line(self, messages):
        """The index of the "X USED Y!" line in a move's text, or None."""
        used = self.game.assets.get_text("used_move", name="", move="").strip(" !")
        found = [i for i, m in enumerate(messages) if used and used in str(m)]
        return found[-1] if found else None

    def _show_move_text(self, messages, lunge=None, then=None):
        """A move's text the games' way (Jordan, 11-04): "X USED Y!" first, then the move's animation (or the
        attacker's lunge), then the HP bar drops, and only then the rest: how well it hit, a faint, or `then`
        (the catch window). The text box stays up throughout. Without a "USED" line, all of it at once."""
        callback, self.dialogue_box.callback = self.dialogue_box.callback, None
        i = self._used_line(messages)
        if i is None:
            if lunge:
                self.anim_ctrl.start_lunge(lunge)
            self.dialogue_box.reset(messages)
            self.dialogue_box.callback = callback
            self.dialogue_box.set_visibility(True)
            if then:
                then()
            return
        self.dialogue_box.reset(messages[:i + 1])
        self.dialogue_box.set_visibility(True)
        bond, self._bond_new = getattr(self, "_bond_new", None), None
        self._bond_look = (bond, forms.hold_look(bond)) if bond is not None and forms.is_changed(bond) else None
        by = lunge or (getattr(self, "move_anim_side", None) if self.move_anim is not None else None) \
            or (getattr(self, "_ow_move", None) or {}).get("side")   # (who struck: its own recoil isn't the blow)
        self._move_seq = {"stage": "text", "rest": messages[i + 1:], "callback": callback, "then": then,
                          "lunge": lunge, "by": by}

    def _hold_for_move_anim(self):
        """True while a move's text, animation and HP drop play out (_show_move_text); the battle waits."""
        seq = getattr(self, "_move_seq", None)
        if not seq:
            return False
        if seq["stage"] == "text":  # "X USED Y!" typed out first
            self.dialogue_box.update()
            if not (self.dialogue_box.is_waiting_for_click or self.dialogue_box.is_finished):
                return True
            seq["stage"] = "move"
            _ow = getattr(self, "overworld", None)
            if _ow is not None and getattr(self, "_ow_move", None):   # (on the map: the map's own attack)
                _ow.attack(self, self._ow_move)
                self._ow_move = None
            elif self.move_anim is None and seq["lunge"]:
                self.anim_ctrl.start_lunge(seq["lunge"])
        if seq["stage"] == "move":  # the animation, or the lunge
            if self.anim_ctrl.hit_timer > 0 and not seq.get("impact"):   # (the lunge's blow lands: its number now)
                self._impact(seq)
            _ow = getattr(self, "overworld", None)
            if _ow is not None and _ow.attacking():
                return True
            if self.move_anim is not None:
                self.move_anim.update()
                if not self.move_anim.done:
                    return True
                self.move_anim = None
            if self.anim_ctrl.is_lunging:
                return True
            seq["stage"] = "react"
        if seq["stage"] == "react":   # the one hit reacts (it blinks, it's knocked back), its number up (Jordan 12-17)
            if not seq.get("impact"):
                self._impact(seq)
            if self.anim_ctrl.hit_timer > 0:
                return True
            seq["stage"] = "hp"
        self.renderer.tick()  # then the HP bar drops
        if self.renderer.hp_animating() or self.anim_ctrl.hit_timer > 0:
            return True
        self._move_seq = None
        if getattr(self, "_bond_look", None):   # (Battle Bond: the attack has landed - now it's Ash-Greninja, 12-12)
            forms.show_look(*self._bond_look)
            if self._bond_look[0] is self.player_pokemon:
                self.action_menu.pokemon_name = self.player_pokemon.display_name
            self._bond_look = None
        if seq["rest"] and not seq["then"] and self._fall_first(seq["rest"], seq["callback"]):
            pass
        elif seq["rest"]:
            self.dialogue_box.reset(seq["rest"])
            self.dialogue_box.callback = seq["callback"]
            self.dialogue_box.set_visibility(True)
            if seq["then"]:
                self.dialogue_box.callback = seq["then"]
        elif seq["then"]:
            seq["then"]()
        elif seq["callback"]:
            seq["callback"]()
        return True

    def _impact(self, seq):
        """The blow lands (Jordan 12-17, as the games): each Pokemon hit blinks and is knocked back, and its damage shows
        as a number beside it; its HP bar drains after."""
        seq["impact"] = True
        for key, lost in self.renderer.hits():
            side = "opponent" if key[0] == "opp" else "player"
            if side == seq.get("by"):   # (the attacker's own recoil drains after, with its line)
                continue
            if self.anim_ctrl.hit_timer <= 0:
                self.anim_ctrl.hit_side, self.anim_ctrl.hit_timer = side, self.anim_ctrl.HIT_FRAMES
            self._damage_pop(key, side, lost)

    def _damage_pop(self, key, side, lost):
        """A blow's number, beside the Pokemon hit (on the map, the map's own floating number)."""
        _ow = getattr(self, "overworld", None)
        color = (255, 255, 255) if side == "opponent" else (255, 140, 130)
        if _ow is not None and hasattr(_ow, "fx"):
            who = key[1] if getattr(self, "is_doubles", False) else "foe" if side == "opponent" else "me"
            _ow.fx.append([who, f"-{lost}", color, int(25 * 0.9)])
            return
        at = self._pop_spot(key, side)
        if at is not None:
            self.renderer.pop(f"-{lost}", (at[0] + 90, at[1] - 40), color)

    def _pop_spot(self, key, side):
        mon = self.opponent_pokemon if side == "opponent" else self.player_pokemon
        return battle_spot(self.game, mon, side) if mon is not None and id(mon) == key[1] else None

    def _exp_waits(self):
        """The Exp. bar waits till the Pokemon knocked out has fallen and "fainted!" is up (Jordan 12-17)."""
        box = self.dialogue_box
        line = box.text_lines[box.current_line] if box.visible and box.text_lines and box.current_line < len(box.text_lines) else ""
        return self.ko_standing() or self.faint_anim.active or self.phase == "FAINT_ANIM_RUNNING" or str(line).endswith("fainted!")

    def standing(self, mon):
        """Drawn: up, or knocked out and not fallen yet (it stands till its own faint plays - Jordan 12-17)."""
        if mon is None:
            return False
        return mon.current_hp > 0 or self.ko_standing() or (
            self.phase in ("MESSAGE", "FAINT_ANIM_RUNNING", "RESOLVE_TURN", "BATTLE", "ANSWER_FEEDBACK")
            and id(mon) not in self.__dict__.setdefault("_fallen", set()))

    def ko_standing(self):
        """A Pokemon knocked out by the move playing still stands: till its bar is empty and it falls (Jordan 12-17)."""
        return bool(getattr(self, "_move_seq", None)) or bool(self.__dict__.get("_ko_standing"))

    def _fall_first(self, rest, callback):
        """After a knockout's HP drop, as the games: its other lines ("It's super effective!"), then it falls, and only then
        "fainted!" and the Exp. (True: done here). Two knocked out at once keep the old order."""
        if getattr(callback, "__func__", None) is not type(self)._start_faint_animation:
            return False
        at = [i for i, line in enumerate(rest) if str(line).endswith("fainted!")]
        if len(at) != 1:
            return False
        pre, post = rest[:at[0]], rest[at[0]:]

        def fall():
            self._fall_then = post
            self._start_faint_animation()
        self._ko_standing = True
        if pre:
            self.dialogue_box.reset(pre)
            self.dialogue_box.callback = fall
            self.dialogue_box.set_visibility(True)
        else:
            fall()
        return True

    AUTO_TEXT_FRAMES = 45  # (about 2 seconds) a line that's fully shown moves on by itself (Jordan, 11-08); a tap is still quicker
    NO_AUTO_TEXT = ("SWITCH_PROMPT", "QUIZ_PROMPT", "CATCH_PROMPT", "MENU", "BATTLE", "MOVE_SELECT", "STYLE_SELECT")
    _auto_key, _auto_wait = None, 0

    def _auto_text(self):
        from src.core import settings
        box, wait = self.dialogue_box, settings.get(self.game.story_manager, "auto_text")
        if not wait or not box.visible or self.phase in self.NO_AUTO_TEXT:
            self._auto_key = None
            return
        key = (id(box.text_lines), box.current_line, box.page, box.is_finished, self.phase)
        if key != self._auto_key:
            self._auto_key, self._auto_wait = key, 0
            return
        ends_on_tap = box.is_finished and self.phase in ("OUTRO", "VICTORY_TEXT", "REWARD_TEXT")
        if not ends_on_tap and (box.is_finished or not box.is_waiting_for_click):
            return
        self._auto_wait += 1
        if self._auto_wait >= {1: 22, 2: self.AUTO_TEXT_FRAMES, 3: 70}[wait]:
            self._auto_wait = 0
            if ends_on_tap:
                self.handle_events([pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=box.rect.center)])
            else:
                box.advance()

    def update(self):
        if self._snag_update():   # (a snag playing: battle_shadow.py)
            return
        self._auto_text()
        self.renderer.exp_hold = self._exp_waits()
        self.anim_ctrl.update()
        if self._hold_for_move_anim():
            return
        self.renderer.tick()
        self._note_participant()

        if self.phase == "ANSWER_FEEDBACK":
            self._tick_answer_feedback()
            return

        if self.__dict__.get("_fall_wait"):
            if not self.renderer.hp_animating():
                self._start_faint_animation()
            return
        if self.faint_anim.active:
            if self.faint_anim.update():
                if self.fainting_side in ("opponent", "player"):   # (it has fallen: no longer drawn standing)
                    _down = self.opponent_pokemon if self.fainting_side == "opponent" else self.player_pokemon
                    self.__dict__.setdefault("_fallen", set()).add(id(_down))
                post = self.__dict__.pop("_fall_then", None)
                if post:   # (it has fallen: now "fainted!" and the Exp., then the battle goes on - Jordan 12-17)
                    self.phase = "MESSAGE"
                    self.dialogue_box.reset(post)
                    self.dialogue_box.callback = self.__dict__.pop("_fall_done", None) or self._faint_finish
                    self.dialogue_box.set_visibility(True)
                else:
                    self._faint_finish()
            return

        if self.phase == "TRAINER_SLIDE_IN":
            self.trainer_slide_offset = max(0, self.trainer_slide_offset - 20)
            if self.trainer_slide_offset <= 0:
                self.current_opponent_idx += 1

                if self.current_opponent_idx < len(self.opponent_team):
                    self.opponent_pokemon = self.opponent_team[self.current_opponent_idx]

                    if not self.check_ditto_transform():
                        self.setup_battle_matchup()

                    self.enemy_summon_anim = PokemonSummonAnimation(self.game, self.opponent_pokemon, "opponent")
                    self.phase = "ENEMY_SUMMON"

                    display_name = self.trainer_name if self.trainer_name else self.trainer_class
                    if self.trainer_class == "RIVAL":
                        display_name = getattr(self.game, "rival_name", "BLUE")

                    msg = f"{display_name} sent out {self.opponent_pokemon.display_name.upper()}!"
                    self._form_msgs.extend(self.field_change(self.current_opponent_idx))
                    self.dialogue_box.reset(msg)
                    self.dialogue_box.set_visibility(True)

                    self.show_trainer = False
                else:
                    self.trigger_outro(win=True)
            return

        if self.phase == "SWITCH_PROMPT":
            if self.dialogue_box.visible:
                self.dialogue_box.update()
            return

        if self.phase == "QUIZ_PROMPT":   # (the question stays up till a button answers it: a tap on the box doesn't clear it)
            db = self.dialogue_box
            if db.is_finished or db.current_line >= len(db.text_lines or []):
                db.reset(self.__dict__.get("_turn_quiz_q") or "")
                db.advance()   # (shown whole at once)
            elif db.visible:
                db.update()
            return

        if self.phase == "ENEMY_SUMMON":
            if self.dialogue_box.visible:
                self.dialogue_box.update()
            if self.enemy_summon_anim:
                self.enemy_summon_anim.update()
                if self.enemy_summon_anim.finished:
                    self.enemy_summon_anim = None

            if self.enemy_summon_anim is None and self.dialogue_box.is_finished:
                if self._form_msgs and self.opponent_hp <= 0 < self.player_hp:  # (the hazards knocked it out as it came out)
                    msgs, self._form_msgs = self._form_msgs, []
                    self.show_message(msgs, callback=self._after_entry_lines)
                    return
                if self.player_hp <= 0 and self._start_pending_faint():
                    return  # our Pokemon went down to recoil on the KO turn
                self.phase = "MENU"
                self.action_menu.set_visibility(True)
                self.dialogue_box.set_visibility(False)
                play_state = self.game.states["play"]
                p_set = play_state.generate_math_set(
                     self.game.states["play"].total_caught, num_options=4
                )
                self.problem_str, self.correct_ans, self.options = p_set
                self.setup_math_ui()
            return

        if self.phase == "PLAYER_SUMMON":
            if self.player_summon_anim:
                self.player_summon_anim.update()
                if self.player_summon_anim.finished:
                    self.player_summon_anim = None
                    if getattr(self, "_mid_turn_switch", False):  # (U-turn, Baton Pass, Roar: the turn goes on)
                        self._after_mid_turn_switch()
                    elif self.is_forced_switch:
                        self.return_to_menu_after_forced_switch()
                    elif self.is_shift_switch:
                        self.on_switch_no()
                    else:
                        self.opponent_turn_after_switch()
            return

        if self.phase == "DITTO_TRANSFORM":
            self.dialogue_box.update()
            if self.transform_anim_timer > 0:
                self.transform_anim_timer -= 1

            if self.transform_anim_timer <= 0 and self.dialogue_box.is_finished:
                side = self.transforming_side
                if side == 'player':
                    self.player_pokemon.transform_into(self.opponent_pokemon)
                    self.mv_copied_pp(self.player_pokemon)   # (5 PP for each copied move, as in the games)
                elif side == 'opponent':
                    self.opponent_pokemon.transform_into(self.player_pokemon)
                    self.mv_copied_pp(self.opponent_pokemon)

                self.transforming_side = None
                self.setup_battle_matchup(reset_opponent_hp=side == 'opponent')   # (your Ditto coming in doesn't heal the foe)

                if getattr(self, "_mid_turn_switch", False):
                    self._after_mid_turn_switch()
                elif self.is_forced_switch:
                    self.return_to_menu_after_forced_switch()
                elif self.is_shift_switch:
                    self.opponent_turn_after_switch()
                else:
                    self.return_to_menu()
                    play_state = self.game.states["play"]
                    self.problem_str, self.correct_ans, self.options = (
                        play_state.generate_math_set(
                            self.game.states["play"].total_caught, num_options=4
                        ))
                    self.setup_math_ui()
            return

        if self._form_msgs and self.phase == "MENU" and not self.dialogue_box.visible and self.math_ui:
            msgs, self._form_msgs = self._form_msgs, []
            self.show_message(msgs, callback=self._after_entry_lines)

        if self.dialogue_box.visible:
            self.dialogue_box.update()

        if self.phase in ["INTRO", "OUTRO", "VICTORY_TEXT", "REWARD_TEXT"]:
            return

        if self.phase == "RESOLVE_TURN":
            if self.dialogue_box.visible:
                if not self.dialogue_box.is_finished:
                    return
            if self.renderer.hp_animating() or self.anim_ctrl.is_lunging:
                return  # the next message waits for the attack and the HP bar

            if self.feedback_timer == 0:
                self.dialogue_box.visible = False
                if self._form_msgs and self.turn_actions and (self.player_hp <= 0 or self.opponent_hp <= 0):
                    msgs, self._form_msgs = self._form_msgs, []  # (the hazards' lines before the faint they caused)
                    self.dialogue_box.reset(msgs)
                    self.dialogue_box.set_visibility(True)
                    self.feedback_timer = 30
                    return
                if (self.player_hp <= 0 or self.opponent_hp <= 0) and self._start_pending_faint():
                    return
                if self._form_msgs:
                    msgs, self._form_msgs = self._form_msgs, []
                    self.dialogue_box.reset(msgs)
                    self.dialogue_box.set_visibility(True)
                    self.feedback_timer = 30
                elif self.turn_actions:
                    action = self.turn_actions.pop(
                        0
                    )
                    action()
                elif not self._turn_end_done and self.player_hp > 0 and self.opponent_hp > 0:
                    self._turn_end_done = True
                    weather_msgs = self._weather_end_of_turn() + self.effects_end_of_turn() + self.dynamax_end_of_turn()
                    weather_msgs = weather_msgs + __import__("src.states.battle_hp_forms", fromlist=["end_of_turn"]).end_of_turn(self)   # (a form change at set HP points: Zygarde's, 12-14)
                    if self.__dict__.get("_stage_q"):   # (the next stat boost in waiting: Kalos's O-Powers)
                        weather_msgs = weather_msgs + __import__("src.world.boosts", fromlist=["fire_stage"]).fire_stage(self)
                    if self.battle_options.get("arena") or self.battle_options.get("palace"):   # (the Frontier's rules: the
                        weather_msgs = weather_msgs + __import__("src.world.frontier_rules", fromlist=["pick"]).turn_end(self)                            #  judges, a style change)
                    if weather_msgs:
                        self.dialogue_box.reset(weather_msgs)
                        self.dialogue_box.set_visibility(True)
                        self.feedback_timer = 30
                else:
                    if self._turn_quiz():   # (Opal's question at the turn's end)
                        return
                    if self.dynamax_ran_out():   # (its three turns ran out on a turn that ended in a faint)
                        self.setup_action_menu()
                    self.phase = "MENU"
                    self.action_menu.set_visibility(True)
                    self.dialogue_box.set_visibility(False)
                    if self.player_hp > 0 and self.opponent_hp > 0:
                        (
                            self.problem_str,
                            self.correct_ans,
                            self.options,
                        ) = self.game.states["play"].generate_math_set(
                            self.game.states["play"].total_caught, num_options=4
                        )
                        self.setup_math_ui()

        if self.feedback_timer > 0:
            self.feedback_timer -= 1
        self.scr_shake_timer = self.anim_ctrl.impact_shake
        if self.pokemon_intro_timer > 0:
            self.pokemon_intro_timer -= 1

    def _after_mid_turn_switch(self):
        """A switch in the middle of the turn is done: the turn goes on, or, after a U-turn that knocked the
        foe out, the trainer sends in its next Pokemon."""
        self._mid_turn_switch = False
        if self.__dict__.pop("_pivot_then_next_foe", False):
            self.is_shift_switch = False
            self.phase = "TRAINER_SLIDE_IN"
            self.trainer_slide_offset = 300
            self.show_trainer = True
            return
        self.phase = "RESOLVE_TURN"
        self.feedback_timer = 0

    def on_switch_yes(self):
        self.btn_yes.set_visibility(False)
        self.btn_no.set_visibility(False)

        def on_selected(slot_index):
            team = self.game.story_manager.player_team
            if team[slot_index] == self.player_pokemon:
                self.game.change_state(self)
                self.on_switch_no()
                return
            if team[slot_index].current_hp <= 0:
                self.game.show_dialogue([f"{team[slot_index].display_name} has no energy!"])
                return

            self.game.change_state(self)
            self.is_shift_switch = True
            self.perform_switch(slot_index)

        from src.states.systems import PokemonPartyMenuState
        self.game.change_state(
            PokemonPartyMenuState(
                self.game,
                self,
                context="battle_switch",
                on_select=on_selected,
                on_cancel=self.on_switch_no
            )
        )

    def on_switch_no(self):
        self.btn_yes.set_visibility(False)
        self.btn_no.set_visibility(False)
        self.is_shift_switch = False
        self.phase = "TRAINER_SLIDE_IN"
        self.trainer_slide_offset = 300
        self.show_trainer = True


# [REF-0025: Wild Battle Core]
class WildBattleState(TrainerBattleState):
    def __new__(cls, game=None, pokemon=None, area_name=None, background_image=None, is_boss_battle=False, *args, **kwargs):
        # (S10, 12-14) an area whose data asks for S.O.S. helpers that join at once ("sos": {"join": true}): the many-foe
        # battle (src/states/battle_many.py). Off unless an area says so; never a boss's or a legend's.
        if cls is WildBattleState and game is not None and pokemon is not None and not is_boss_battle:
            from src.states import battle_many
            from src.pokemon import balance as _bal
            sos = battle_many.sos_options(game, area_name)
            if sos and not _bal.is_legendary(pokemon.id):
                return battle_many.SosBattleState(game, pokemon, area_name, background_image=background_image, options={"sos": sos})
        return super().__new__(cls)

    def __init__(self, game, pokemon, area_name, background_image=None, is_boss_battle=False):
        from src.pokemon import variants   # (met in the wild: its born form - a female Oinkologne, a Droopy Tatsugiri... F6 12-12)
        pokemon = variants.for_new(game, pokemon, area_name)
        from src.pokemon import pokerus as _pkrs   # (3 in 65,536: a party Pokemon picks up Pokerus - 12-13)
        _pkrs.maybe_catch(game)
        super().__init__(
            game,
            pokemon,
            trainer_img_name=None,
            trainer_class="WILD",
            battle_type="field",
            area_name=area_name,
            background_image=background_image,
            is_boss_battle=is_boss_battle
        )
        self.rewards = {"balls": 0}  # (a wild win gives no Poke Balls: Jordan, 11-10)
        if self.phase != "DITTO_TRANSFORM":  # a wild Ditto transforms first (was a soft-lock)
            self.phase = "MENU"
        self.catch_phase = "DECISION"
        self.ball_pos = [0, 0]
        self.ball_target = [0, 0]
        self.shake_timer = 0
        self.ball_img = game.assets.ball_imgs[0]
        self.renderer = BattleRenderer(self.game)

        self.btn_yes.callback = self.catch_yes
        self.btn_no.callback = self.catch_no
        self.sos_ally = None  # an ally called by S.O.S., waiting to step in
        self.sos_chain = 0
        if not is_boss_battle:   # (a sandwich's Sparkling Power for its type: more shiny rolls - Paldea G9 12-15)
            from src.world import meals as _meals_s
            _rolls = _meals_s.extra_shiny_rolls(game, pokemon)
            if _rolls and not getattr(pokemon, "is_shiny", False):
                import random as _rs
                _odds = float(((game.loader.area_data.get("GAME_CONFIG") or {}).get("SHINY_ODDS") or {}).get(
                    "CHARM" if getattr(game.loader, "shiny_charm_active", False) else "BASE", 0.01))
                if any(_rs.random() < _odds for _ in range(_rolls)):
                    pokemon.is_shiny = True
        if not is_boss_battle:   # (Galar's marks: a wild one may carry one, worn as its title - src/world/galar_marks.py, G7)
            from src.world import galar_marks as _gm
            if _gm.roll(game, pokemon, area_name, fishing=bool(getattr(pokemon, "_hooked", False))):
                self._form_msgs.insert(0, f"Wild {_gm.named(pokemon)} appeared!")
        if self.no_usable_party:
            self.trigger_outro(win=False)

    # ---- S.O.S. battles (Sun/Moon, Ultra Sun/Ultra Moon) ----
    # A weakened wild Pokemon may call for help instead of attacking. The battle is one on one,
    # so the ally steps in once the caller is caught or knocked out, and it can call in turn.
    SOS_CALL_CHANCE = (0.5, 0.25)  # at half HP or less / at a fifth or less
    SOS_ANSWER_CHANCE = 0.35
    SOS_SAME_SPECIES = 0.5

    def _sos_pool(self):
        """This area's S.O.S. table ("sos_pool" in its area data), or {} where nobody answers."""
        if (self.is_boss_battle or self.victory_flag or getattr(self, "no_catch", False)
                or balance.is_legendary(self.opponent_pokemon.id)
                or getattr(self.opponent_pokemon, "raid_stage", None)):
            return {}
        data = self.game.loader.area_data
        area = data.get("STORY_PROGRESSION", {}).get(self.game.story_manager.current_area_key, {})
        return data.get(area.get("sos_pool") or "", {})

    def _try_sos_call(self):
        """The foe's turn spent calling for help. Returns the lines to show, or None (it attacks)."""
        pool = self._sos_pool()
        if not pool or self.sos_ally is not None or self.opponent_hp <= 0:
            return None
        ratio = self.opponent_hp / max(1, self.opp_max_hp)
        if ratio > 0.5 or random.random() > (self.SOS_CALL_CHANCE[0] if ratio > 0.2 else
                                             self.SOS_CALL_CHANCE[0] + self.SOS_CALL_CHANCE[1]):
            return None
        name = self.opponent_pokemon.display_name.upper()
        lines = [f"Foe {name} called for help!"]
        if random.random() > self.SOS_ANSWER_CHANCE:
            return lines + ["...But no one came."]
        from src.pokemon.data import Pokemon
        pid = (self.opponent_pokemon.id if random.random() < self.SOS_SAME_SPECIES
               else int(str(Utils.weighted_random_choice(pool)).split("_")[0]))
        ally = Pokemon(self.game.loader.fetch_specific(pid), self.game.assets, size_mult=3.125)
        levels.set_wild(self.game, ally, self.game.story_manager.current_area_key)
        self.sos_ally = ally
        return lines + [f"A wild {ally.display_name.upper()} came to help!",
                        f"It's waiting to step in when {name} is done."]

    def opponent_attack(self):
        from src.world import roamers as _roamers   # (a roaming legend runs on its turn unless held - HGSS, 12-13)
        fled = _roamers.flees(self)
        if fled:
            self.turn_actions.clear()
            self.phase = "MESSAGE"
            self.dialogue_box.reset(fled)
            self.dialogue_box.callback = self.on_flee_complete
            self.dialogue_box.set_visibility(True)
            return
        if self.player_hp > 0 and self.opponent_hp > 0 and not self._status_stops_silently():
            lines = self._try_sos_call()
            if lines:
                self.dialogue_box.reset(lines)
                self.dialogue_box.set_visibility(True)
                self.feedback_timer = 30
                return
        super().opponent_attack()

    def _status_stops_silently(self):
        """A foe that can't act this turn (asleep, frozen, recharging, flinched) can't call for help;
        the attack path says why."""
        foe = self.opponent_pokemon
        return (getattr(foe, "status", None) in ("sleep", "freeze")
                or id(foe) in self.__dict__.get("_recharging", ()) or id(foe) in getattr(self, "_flinched", ()))

    def _sos_continue(self):
        """The waiting S.O.S. ally steps in. Returns False if there's none (or nobody left to fight it)."""
        if self.sos_ally is not None:
            self._settle_xp()  # (the one just beaten, before the next steps in)
        ally, self.sos_ally = self.sos_ally, None
        if ally is None or not any(p.current_hp > 0 for p in self.game.story_manager.player_team):
            return False
        self.sos_chain += 1
        for b in (self.btn_yes, self.btn_no, getattr(self, "btn_ball", None)):
            if b is not None:
                b.set_visibility(False)
        self.catch_phase = "DECISION"
        self._mid_battle_throw = False
        self.player_won = False
        self.opponent_pokemon = ally
        self.opponent_team = [ally]
        self.current_opponent_idx = 0
        if self.player_pokemon.current_hp <= 0:  # our Pokemon went down too: the next one is sent in first
            self.player_pokemon = next(p for p in self.game.story_manager.player_team if p.current_hp > 0)
        self.game.music.play("wild", force=True)
        self.setup_battle_matchup()
        if self.check_ditto_transform():  # a Ditto ally transforms as it steps in
            return True
        self.enemy_summon_anim = PokemonSummonAnimation(self.game, ally, "opponent")
        self.phase = "ENEMY_SUMMON"
        self.dialogue_box.callback = None
        self.dialogue_box.reset(f"The wild {ally.display_name.upper()} stepped in!")
        self.dialogue_box.set_visibility(True)
        return True

    def catch_offer_ready(self):
        if getattr(self, "no_catch", False):
            return False  # an uncatchable boss (Paldea titans): the win goes through trigger_outro
        if self.opponent_pokemon.id == 10500:
            return False
        if not self.game.story_manager.catch_unlocked():  # Hoenn: no Pokedex from Birch yet
            return False
        if self.opponent_pokemon.id == 245 and not self.game.story_manager.story_flags.get("suicune_encountered"):
            return False
        return catching.total_balls(self.game.story_manager) > 0

    def try_trigger_wild_catch_prompt(self):
        story = self.game.story_manager
        if self.catch_offer_ready():
            self.phase = "CATCH_PROMPT"
            self._catch_prompt_text()
            self.catch_timer = self.game.story_manager.timer_frames(15)

            # Which ball to throw (only when you have more than one kind).
            if not hasattr(self, "btn_ball"):
                self.btn_ball = CommandButton((0, 0, 240, 62), "", self.game.assets.fonts["label"], self._next_ball,
                                              bg_color=theme.RUN, autosize=False)
                self.game.ui_manager.add_element(self.btn_ball)
            self.btn_ball.set_visibility(len(catching.balls_owned(story)) > 1)
            self._place_yes_no()
            self._catch_prompt_text()

            self.btn_yes.set_visibility(True)
            self.btn_no.set_visibility(True)

            self.dialogue_box.set_visibility(True)
            self.action_menu.set_visibility(False)
            return True
        return False


    def trigger_outro(self, win):
        if not win:
            self.player_won = False
            self.phase = "OUTRO"
            self.dialogue_box.reset("You fled or were defeated!")
            self.dialogue_box.set_visibility(True)
            return

        self.game.music.victory()
        form = (self.game.loader.area_data.get("FORM_MAP", {}).get(str(self.opponent_pokemon.id)) or {}).get("form")
        catch_only = balance.is_legendary(self.opponent_pokemon.id) or form in ("crystal", "shadow")
        if not catch_only or balance.is_legendary(self.opponent_pokemon.id):
            self._record_boss_win()

        if getattr(self, "no_catch", False):
            story = self.game.story_manager
            if self.victory_flag:
                story.story_flags[self.victory_flag] = True
            lines = list(getattr(self, "win_lines", None) or
                         [f"{self.opponent_pokemon.display_name.upper()} was defeated!"])
            for item, qty in getattr(self, "boss_rewards", {}).items():
                if item == "balls":   # (the Black Fog's: Poke Balls have their own count, 12-15)
                    story.balls_left += qty
                    lines.append(f"You received {qty} POKé BALLS!")
                    continue
                story.inventory[item] = story.inventory.get(item, 0) + qty
                lines.append(f"You received {forms.item_label(item).upper()}" + (f" x{qty}!" if qty > 1 else "!"))
            self.player_won = True
            self.phase = "OUTRO"
            self.dialogue_box.reset(lines)
            self.dialogue_box.callback = self._on_catch_exit
            self.dialogue_box.set_visibility(True)
            return

        if self.opponent_pokemon.id == 10500:
            if self.victory_flag:
                self.game.story_manager.story_flags[self.victory_flag] = True

            self.player_won = True
            self.phase = "OUTRO"
            self.dialogue_box.reset("The restless spirit was pacified!")
            self.dialogue_box.callback = self._on_catch_exit
            self.dialogue_box.set_visibility(True)
            return

        if self.opponent_pokemon.id == 245 and not self.game.story_manager.story_flags.get("suicune_encountered"):
            self.game.story_manager.story_flags["suicune_encountered"] = True
            self.player_won = True
            self.phase = "OUTRO"
            self.dialogue_box.reset(["SUICUNE stared intensely...", "It scattered before a ball could be thrown!"])
            self.dialogue_box.callback = self._on_catch_exit
            return

        if self.game.states["play"].balls_left > 0 and self.game.story_manager.catch_unlocked():
            self.phase = "CATCH_PROMPT"
            self.dialogue_box.reset(f"Will you catch {self.opponent_pokemon.name}?")
            self.catch_timer = self.game.story_manager.timer_frames(15)

            self._place_yes_no()

            self.btn_yes.set_visibility(True)
            self.btn_no.set_visibility(True)
        else:  # no balls: say so (a legendary can be found again) instead of silently leaving
            self.show_message([f"You have no Poke Balls left!",
                               f"{self.opponent_pokemon.display_name.upper()} got away..."],
                              callback=lambda: self._sos_continue() or self.on_flee_complete())

    def _raid_catch_to_party_pokemon(self, boss):
        """A caught raid boss joins as a normal-size, normal-form Pokemon; G-Max bosses keep the G-Max Factor."""
        from src.pokemon.data import Pokemon
        raw = self.game.loader.fetch_specific(boss.id, form="normal", is_shiny=boss.is_shiny)
        pokemon = Pokemon(raw, self.game.assets, size_mult=2.5)
        pokemon.is_shiny = boss.is_shiny
        pokemon.gmax_factor = boss.form == "gmax"
        if getattr(boss, "tera_row", None):   # (a Tera Raid's: its Tera Type, level and moves are its own, as in Scarlet; F9 12-12)
            from src.world import paldea_raids
            pokemon.level = min(int(boss.level), paldea_raids.CATCH_LEVEL)
            pokemon.tera_type = boss.tera_type
            pokemon.moves = list(boss.tera_row["moves"])
            pokemon.current_hp = pokemon.get_max_hp()
            if boss.tera_row.get("seven"):   # (a 7-star Unrivaled boss: Lv 100, its nature and ability, the Mightiest Mark - G10 12-15)
                from src.world import paldea_seven
                paldea_seven.on_catch(self.game, boss, pokemon)
        return pokemon

    def _catch_prompt_text(self):
        story = self.game.story_manager
        ball = catching.selected(story)
        count = catching.owned(story, ball)
        if getattr(self, "btn_ball", None) is not None:
            self.btn_ball.text = f"{catching.label(ball)} x{count}"
        many = len(catching.balls_owned(story)) > 1  # the BALL button shows the count
        self.dialogue_box.reset(f"{self.opponent_pokemon.name} is weak!\nThrow a {catching.label(ball)}?"
                                + ("" if many else f" ({count} left)"))

    def _next_ball(self):
        story = self.game.story_manager
        catching.cycle(story)
        self._catch_prompt_text()
        self.catch_timer = self.game.story_manager.timer_frames(15)

    # The games' lines when a Pokemon breaks free, by how many times the ball shook.
    BREAK_FREE = ("Oh no! The Pokemon broke free!", "Aww! It appeared to be caught!",
                  "Aargh! Almost had it!", "Gah! It was so close, too!")

    def catch_yes(self):
        """Throw the chosen ball: the games' catch formula decides (src/pokemon/catching.py). A
        knocked-out Pokemon counts as having 1 HP left."""
        story = self.game.story_manager
        _over = catching.blocked(self.game, self.opponent_pokemon)   # (a region's catch-level cap, S11 12-14: no ball is used)
        if _over:
            return self._catch_blocked(_over)
        self.phase = "CATCH_ANIMATION"
        self.catch_phase = "THROWN"
        ball = catching.selected(story)
        catching.use(story, ball)
        self._thrown_ball = ball
        foe = self.opponent_pokemon
        terrain = self.game.loader.area_data.get("STORY_PROGRESSION", {}).get(
            story.current_area_key, {}).get("battle_type", "")
        kw = dict(hp=max(1, self.opponent_hp), max_hp=self.opp_max_hp, turn=max(1, self.turn_count),
                  fishing=getattr(self, "fishing", False), terrain=terrain, **catching.battle_hooks(self))
        if getattr(self, "_mid_battle_throw", False):  # from the Bag mid-battle: the plain odds
            self._catch_result = catching.throw(self.game, foe, ball, **kw)
        else:  # the catch window: bosses are a sure catch, other fails are halved
            self._catch_result = catching.window_throw(self.game, foe, ball, guaranteed=self._sure_catch(), **kw)
        img = self.game.assets.get_item_image(ball if ball != catching.POKE else "POKE_BALL")
        self.ball_img = pygame.transform.scale(img, (84, 84)) if img else self.game.assets.ball_imgs[0]

        self.btn_yes.set_visibility(False)
        self.btn_no.set_visibility(False)
        if hasattr(self, "btn_ball"):
            self.btn_ball.set_visibility(False)

        self.anim_ctrl.impact_shake = 0

        # The throw (games-style): an arc from your side up over the foe, which is drawn into the
        # ball; the ball drops to the ground, bounces, and tilts once per shake.
        self.ball_img = pygame.transform.smoothscale(self.ball_img, (56, 56))
        img = battle_sprite(self.opponent_pokemon, "opponent")
        self.foe_spot = battle_spot(self.game, self.opponent_pokemon, "opponent")
        if img is not None:  # the sprite's visible part (sprites have empty margins)
            ink = img.get_bounding_rect()
            top = self.foe_spot[1] - img.get_height() / 2 + ink.top
            feet = self.foe_spot[1] - img.get_height() / 2 + ink.bottom
        else:
            top, feet = self.foe_spot[1] - 60, self.foe_spot[1] + 60
        self.ball_start = (self.game.width * 0.18, self.game.height * 0.82)
        self.ball_target = [self.foe_spot[0], top - 24]
        self.ball_ground = feet - 22
        if getattr(self, "overworld", None) is not None:  # (thrown across the map, from your Pokemon to the foe's tile)
            mine, foe_tile = self.overworld.catch_points()
            self.foe_spot = foe_tile.center
            self.ball_start = mine.center
            self.ball_target = [foe_tile.centerx, foe_tile.top - 24]
            self.ball_ground = foe_tile.bottom - 22
        self.ball_pos = list(self.ball_start)
        self.catch_t = 0
        self.ball_angle = 0

    def _catch_blocked(self, line):
        """Over the catch cap: the ball stays in the Bag. Mid-battle, back to the menu; at the catch window, it's a win."""
        self.phase = "MESSAGE"
        if getattr(self, "_mid_battle_throw", False):
            self._mid_battle_throw = False
            self.show_message([line], callback=self.return_to_menu)
        else:
            self.show_message([line], callback=self.catch_no)

    def _sure_catch(self):
        """Legendaries, mythicals and boss Pokemon are a sure catch at the catch window (Jordan)."""
        foe = self.opponent_pokemon
        return bool(balance.is_legendary(foe.id) or self.victory_flag or self.is_boss_battle
                    or foe.id in self.game.loader.all_boss_ids)

    def _record_boss_win(self):
        """A beaten boss counts for the story whether or not it is caught (Jordan's rule).
        A beaten legendary that was not caught keeps a rematch button (legend_rematch_<flag>)
        until it is caught, so the Pokedex can still be finished. The Crystal Onix and Orre's
        Shadow Pokemon stay catch-only (their flags mean "caught/snagged")."""
        if not self.victory_flag:
            return
        flags = self.game.story_manager.story_flags
        flags[self.victory_flag] = True
        if balance.is_legendary(self.opponent_pokemon.id):   # (back the next day, Jordan 11-14: the day it was beaten)
            import datetime
            flags[f"legend_rematch_{self.victory_flag}"] = datetime.date.today().toordinal()

    def catch_no(self):
        self.btn_yes.set_visibility(False)
        self.btn_no.set_visibility(False)
        if hasattr(self, "btn_ball"):
            self.btn_ball.set_visibility(False)
        # Saying NO (or letting the 15 s prompt run out) after a KO still counts as a win.
        form = (self.game.loader.area_data.get("FORM_MAP", {}).get(str(self.opponent_pokemon.id)) or {}).get("form")
        if self.opponent_hp <= 0 and form not in ("crystal", "shadow"):
            self._record_boss_win()
        if self.opponent_hp <= 0 and self.sos_ally is not None:
            self._sos_continue()
            return
        self.show_message("Got away safely!", callback=lambda: self._xp_then(self.on_flee_complete))

    def update(self):
        if self._hold_for_move_anim():
            self.anim_ctrl.update()
            return
        if self.phase == "CATCH_PROMPT":
            self.catch_timer -= 1
            if self.catch_timer <= 0:
                self.catch_no()
                return
            self.dialogue_box.update()
            return

        if self.phase == "CATCH_ANIMATION":
            from src.vfx.animations import ball_arc
            self.catch_t = getattr(self, "catch_t", 0) + 1
            if self.catch_phase == "THROWN":
                t = min(1.0, self.catch_t / 20)
                start = getattr(self, "ball_start", self.ball_pos)
                self.ball_pos = list(ball_arc(start, self.ball_target, t, 160))
                self.ball_angle = (getattr(self, "ball_angle", 0) + 32) % 360
                if t >= 1.0:
                    self.catch_phase, self.catch_t, self.ball_angle = "ABSORB", 0, 0
            elif self.catch_phase == "ABSORB":  # the foe turns white and is drawn into the ball
                if self.catch_t >= 14:
                    self.catch_phase, self.catch_t = "DROP", 0
            elif self.catch_phase == "DROP":  # down to the ground, one small bounce
                t = min(1.0, self.catch_t / 16)
                ground = getattr(self, "ball_ground", self.ball_target[1])
                top = self.ball_target[1]
                if t < 0.7:
                    k = t / 0.7
                    y = top + (ground - top) * k * k
                else:
                    k = (t - 0.7) / 0.3
                    y = ground - 26 * 4 * k * (1 - k)
                self.ball_pos = [self.ball_target[0], y]
                if t >= 1.0:
                    self.catch_phase = "SHAKE"
                    # one wobble per shake check passed (a critical capture wobbles once)
                    self.shake_timer = 20 + 30 * getattr(self, "_catch_result", (True, 3, False))[1]
            elif self.catch_phase == "SHAKE":
                left = self.shake_timer - 20  # the last 20 frames: a still pause before the result
                self.ball_angle = 0
                if left > 0:
                    k = (left % 30) / 30
                    if k > 0.4:  # a tilt one way and back, then still
                        import math as _m
                        self.ball_angle = 22 * _m.sin((k - 0.4) / 0.6 * 2 * _m.pi) * (1 if (left // 30) % 2 else -1)
                self.shake_timer -= 1
                if self.shake_timer <= 0:
                    success, shakes, critical = getattr(self, "_catch_result", (True, 3, False))
                    if not success:
                        self._broke_free(shakes)
                        return

                    if success:
                        if getattr(self, "catch_flag", None):   # (set on the catch only: a beaten one comes back - Galar's station Slowpoke)
                            self.game.story_manager.story_flags[self.catch_flag] = True
                        if self.victory_flag:
                            self.game.story_manager.story_flags[self.victory_flag] = True
                            self.game.story_manager.story_flags.pop(f"legend_rematch_{self.victory_flag}", None)
                            if self.opponent_pokemon.name == "SNORLAX":
                                self.game.story_manager.story_flags["caught_snorlax"] = True

                        forms.revert_form(self.opponent_pokemon)  # a Primal boss is caught in its normal form
                        _mult = self.opponent_pokemon.__dict__.pop("_hp_mult", None)   # (a boss's extra HP - the Bloodmoon Beast's 5x,
                        if _mult:                                                       #  F6 12-12 - isn't kept: the same share of its own)
                            self.opponent_pokemon.current_hp = max(1, int(self.opponent_pokemon.current_hp / _mult))
                        caught = self.opponent_pokemon
                        _dcandy, _dcandy_more = 0, []
                        if getattr(caught, "raid_stage", None) and getattr(caught, "raid_kind", "max") != "tera" \
                                and not getattr(caught, "max_lair_spec", None):
                            from src.pokemon import dynamax as _dmx   # (a Max Raid's Dynamax Candy: Galar G12, 12-15)
                            _dcandy = _dmx.raid_candy(getattr(caught, "raid_star", 1))
                            self.game.story_manager.add_item(_dmx.CANDY, _dcandy)
                            from src.world import galar_dynamax as _gdx   # (a crystal's den empties; every 3rd raid a Max Mushroom)
                            if getattr(caught, "crystal_raid", False):
                                _gdx.crystal_done(self.game.story_manager)
                            _dcandy_more = _gdx.raid_won(self.game.story_manager)
                            from src.world import galar_armorite as _gao   # (an Isle raid's Armorite Ore: G13)
                            _dcandy_more = _gao.raid_ore(self.game.story_manager) + _dcandy_more
                        if getattr(caught, "raid_stage", None):
                            caught = self._raid_catch_to_party_pokemon(caught)
                            from src.world import feats as _feats
                            _feats.note(self.game.story_manager, "raids")   # (Galar's Feats: Max Raid catches, 12-07)
                        if getattr(caught, "gmax_factor", False):
                            from src.world import feats as _feats
                            _feats.note(self.game.story_manager, "gmax_caught")   # (and Pokemon that can Gigantamax)

                        self.player_won = True
                        self.catch_phase = "CAUGHT"
                        self.catch_t = 0
                        caught_lines = self.game.assets.get_text("caught_pokemon", name=self.opponent_pokemon.name)
                        caught_lines = caught_lines if isinstance(caught_lines, list) else [caught_lines]
                        if critical:
                            caught_lines = ["A critical capture!"] + caught_lines
                        if _dcandy:
                            caught_lines = caught_lines + [f"You got {_dcandy} Dynamax Candy from the raid!"] + _dcandy_more
                        self.dialogue_box.reset(caught_lines)
                        catching.after_catch(self.game, caught, getattr(self, "_thrown_ball", None))
                        self.game.states["play"].p_data = [
                            None,
                            caught,
                            None,
                        ]
                        self.game.states["play"].complete_catch(1)

                        if hasattr(self.opponent_pokemon, "revert_transform"):
                            self.opponent_pokemon.revert_transform()

                        self.phase = "OUTRO"
                        self.dialogue_box.callback = lambda: self._xp_then(self._on_catch_exit)
                    else:
                        self.resolve_turn(True)
            return

        super().update()

    def throw_from_bag(self):
        """A ball thrown from the Bag during a wild battle (it still has its HP): the foe gets its
        turn if the ball doesn't hold."""
        from src.world import paldea_tera
        if paldea_tera.sealed(self.opponent_pokemon, self.opponent_hp, self.opp_max_hp):   # (a wild Tera Pokemon in its jewel: 12-15)
            self.action_menu.set_visibility(False)
            self.show_message(["The Tera Jewel would knock the Ball away!", "Wear it down until the jewel breaks."], callback=self.return_to_menu)
            return
        self._mid_battle_throw = True
        self.action_menu.set_visibility(False)
        if self.math_ui:
            self.math_ui.set_visibility(False)
        self.dialogue_box.reset([f"{self.game.player_name} threw a "
                                 f"{catching.label(catching.selected(self.game.story_manager))}!"])
        self.dialogue_box.set_visibility(True)
        self.catch_yes()

    def _broke_free(self, shakes):
        """The ball didn't hold: say so, then offer another throw (or end it if you're out)."""
        self.catch_phase = "DECISION"
        self.phase = "MESSAGE"
        lines = [self.BREAK_FREE[min(shakes, 3)]]
        _fetch = __import__("src.pokemon.field_abilities", fromlist=["ball_fetch"]).ball_fetch(self)   # (Ball Fetch, 12-13)
        if _fetch:
            lines.append(_fetch)
        story = self.game.story_manager
        if getattr(self, "_mid_battle_throw", False) and self.opponent_hp > 0:
            self._mid_battle_throw = False
            self.show_message(lines, callback=self.on_item_used)  # the foe's turn
            return
        if catching.total_balls(story) > 0:
            self.show_message(lines, callback=self.try_trigger_wild_catch_prompt)
        else:
            self.show_message(lines + ["You're out of Poke Balls!"], callback=self.catch_no)

    def _on_catch_exit(self):
        __import__("src.world.funfest", fromlist=["battle_over"]).battle_over(self, "caught")   # (a Funfest Mission's count, 12-13)
        __import__("src.world.dexnav", fromlist=["ended"]).ended(self.game, self.opponent_pokemon, "caught")   # (the DexNav's chain, G4 12-13)
        if getattr(self.opponent_pokemon, "tera_row", None):   # (a Tera Raid won: its rewards first)
            from src.world import paldea_raids
            if paldea_raids.pay(self, self._on_catch_exit):
                return
        self._settle_xp()
        if self._sos_continue():
            return
        next_state = self._back_to_map()

        if self._evolve_then(next_state):
            return
        pygame.event.clear()
        self.game.change_state(next_state)
        if hasattr(next_state, "show_progression_menu"):
            next_state.show_progression_menu()

    def handle_events(self, events):
        if self.phase == "CATCH_ANIMATION":
            return

        super().handle_events(events)

    def start(self):
        super().start()

    def draw(self):
        screen = self.game.screen
        if hasattr(self, "renderer") and hasattr(self, "_exp_waits"):
            self.renderer.exp_hold = self._exp_waits()   # (Exp. only after the fall - Jordan 12-17)

        catching_now = self.phase == "CATCH_ANIMATION"
        hide_opponent = (catching_now and self.catch_phase in ["ABSORB", "DROP", "SHAKE", "CAUGHT"]) or \
                        (self.phase == "OUTRO" and self.catch_phase == "CAUGHT")
        # A knocked-out wild Pokemon stays in view while you decide to catch it (Jordan).
        # (and while the blow lands and its HP bar empties: it doesn't vanish and come back)
        show_ko = (self.phase in ("CATCH_PROMPT", "CATCH_ANIMATION", "MESSAGE") or bool(getattr(self, "_move_seq", None)) or self._xp_owed) and not hide_opponent

        if getattr(self, "overworld", None) is not None:  # Options > BATTLE STYLE: OVERWORLD (on the map)
            self._ow_hide, self._ow_ko = hide_opponent, show_ko
            self.overworld.draw(screen, self)
            self.overworld.draw_ui(screen)   # (its boxes floating over the map)
            self._draw_catch_extras(screen, catching_now)
            return

        screen.set_clip(pygame.Rect(0, 0, self.game.width, Utils.get_full_dialogue_rect(self.game).top))   # (the field, above the box)
        self.renderer.draw(
            screen,
            self.opponent_pokemon,
            self.player_pokemon,
            self.opponent_hp,
            self.player_hp,
            self.opp_max_hp,
            self.player_max_hp,
            self.adv_opp,
            self.adv_player,
            self.is_trainer_battle,
            self.trainer_sprite if self.phase == "INTRO" else None,
            self.background,
            anim_ctrl=self.anim_ctrl,
            move_anim=self.move_anim, keep_battlers=(self.standing(self.opponent_pokemon), self.standing(self.player_pokemon)),
            fainting_side="opponent" if hide_opponent else ("player" if self.phase == "PLAYER_SUMMON" else (self.fainting_side if self.phase == "FAINT_ANIM_RUNNING" else None)),
            hide_opponent=hide_opponent,
            show_fainted=show_ko,
        )
        self._draw_weather(screen)
        if getattr(self, "raid_allies", None):  # (a Max Raid's teammates)
            self._draw_raid_allies(screen)

        if (self.phase == "FAINT_ANIM_RUNNING" or self.phase == "RETRACT_ANIM") and self.faint_anim.active:
            self.faint_anim.draw(screen)
        if self.phase == "PLAYER_SUMMON" and getattr(self, "player_summon_anim", None):
            self.player_summon_anim.draw(screen)  # (a Pokemon sent in after a switch)
        screen.set_clip(None)
        if self.battle_options.get("styles"):   # (S12: who acts next)
            __import__("src.states.battle_styles", fromlist=["draw_order"]).draw_order(self, screen)

        self.game.ui_manager.draw(screen)
        self._draw_catch_extras(screen, catching_now)
        if getattr(self, "noble", None):   # (a Noble's frenzy gauge: src/world/noble.py, Hisui 12-01)
            from src.world import noble as _noble
            _noble.draw(self, screen)

    def _draw_catch_extras(self, screen, catching_now):
        if self.phase == "CATCH_PROMPT":  # the time left to decide, under YES / NO
            from src.ui import theme
            ratio = max(0.0, min(1.0, self.catch_timer / self.game.story_manager.timer_frames(15)))
            bar = pygame.Rect(self.btn_yes.rect.x, self.btn_no.rect.bottom + 10, self.btn_yes.rect.w, 8)
            pygame.draw.rect(screen, (22, 22, 28), bar, border_radius=4)
            pygame.draw.rect(screen, theme.BAG, (bar.x, bar.y, int(bar.w * ratio), bar.h), border_radius=4)

        if catching_now or (self.phase == "OUTRO" and self.catch_phase == "CAUGHT"):
            self._draw_catch(screen)

    def _draw_catch(self, screen):
        """The ball (and the foe being drawn in, then the stars of a catch)."""
        from src.vfx.animations import white_silhouette
        import math as _m
        foe = self.opponent_pokemon
        if self.catch_phase == "ABSORB" and foe.image is not None and getattr(self, "overworld", None) is None:
            k = min(1.0, self.catch_t / 14)
            img = white_silhouette(battle_sprite(foe, "opponent"), min(1.0, k * 2))
            w, h = img.get_size()
            sc = max(0.05, 1 - k)
            img = pygame.transform.smoothscale(img, (max(1, int(w * sc)), max(1, int(h * sc))))
            cx = self.foe_spot[0]
            cy = self.foe_spot[1] + (self.ball_target[1] - self.foe_spot[1]) * k
            img.set_alpha(int(255 * (1 - k * 0.5)))
            screen.blit(img, img.get_rect(center=(int(cx), int(cy))))
        ball = self.ball_img
        if getattr(self, "ball_angle", 0):
            ball = pygame.transform.rotate(ball, self.ball_angle)
        if self.catch_phase in ("SHAKE", "CAUGHT", "DROP"):  # a soft shadow under it
            gy = int(getattr(self, "ball_ground", self.ball_pos[1]) + 24)
            sh = pygame.Surface((60, 14), pygame.SRCALPHA)
            pygame.draw.ellipse(sh, (0, 0, 0, 90), sh.get_rect())
            screen.blit(sh, sh.get_rect(center=(int(self.ball_pos[0]), gy)))
        screen.blit(ball, ball.get_rect(center=(int(self.ball_pos[0]), int(self.ball_pos[1]))))
        if self.catch_phase == "CAUGHT":  # stars burst out once it's caught
            self.catch_t = getattr(self, "catch_t", 0) + 1
            k = min(1.0, self.catch_t / 30)
            if k < 1.0:
                for i in range(3):
                    a = -_m.pi / 2 + (i - 1) * 0.7
                    x = self.ball_pos[0] + _m.cos(a) * 70 * k
                    y = self.ball_pos[1] + _m.sin(a) * 70 * k
                    Utils.draw_star(screen, GOLD, (int(x), int(y)), int(12 * (1 - k)) + 3)


# [REF-0026: Battle Intro State]
class TrainerIntroState(GameState):
    """A trainer battle's opening, as in the games (Jordan, 10-30, from a fan game's battle):
    1. SLIDE_IN: over the battle scene, the foe slides in from the left onto its platform and you
       (seen from behind) from the right;
    2. CHALLENGE: each side's party bar slides in; "You are challenged by X!" (and the trainer's
       own words);
    3. FOE_OUT: "X sent out Y!": the trainer runs off to the right, the ball flies, Y appears and
       its box slides in from the left;
    4. PLAYER_OUT: "Go! Z!": you step off to the left, the ball flies, Z appears and your box slides
       in from the right; then the battle's menu. Steps 3 and 4 need no tap."""

    SLIDE_IN = 34      # frames (25 fps)
    BAR_IN = 12
    EXIT = 12
    BOX_IN = 10
    HOLD = 12          # a beat on each send-out line before moving on
    THROW_STEP = 4     # frames per picture of a throw (a back sprite strip, e.g. Ash's)

    def __init__(self, game, trainer_sprite, dialogue_text, next_state):
        super().__init__(game)
        self.next_state = next_state
        self.input_delay = 20
        self.trainer_sprite = trainer_sprite
        self.phase = "SLIDE_IN"
        self.t = 0
        self.player_summon = None
        self.enemy_summon = None
        self.battle_bg = None
        self.foe_gone = self.me_gone = 0.0      # 0..1: how far each trainer has left
        self.foe_box_in = self.my_box_in = None  # frames since each box started sliding in
        self.hold = 0
        w, h = game.width, game.height
        self.box_rect = Utils.get_full_dialogue_rect(game)
        lines = dialogue_text if isinstance(dialogue_text, list) else [dialogue_text]
        lines = [ln for ln in lines if ln and str(ln).strip(" .") != ""]
        self.dialogue_box = ClassicDialogueBox(
            self.box_rect, [f"You are challenged by {self._foe_name()}!"] + lines,
            self.game.assets.fonts["med"], callback=self.on_dialogue_finish)
        self.dialogue_box.visible = False
        self.dialogue_box.flush = True

        # The foe on its platform; you from behind, cut off by the text box (as in the games).
        self.foe_sprite = self._fit(trainer_sprite, h * 0.40)
        char_key = getattr(game, "player_character", "red")
        back = game.assets.get_player_image(char_key, back=True, frames=True) or []
        front = game.assets.get_player_image(char_key, back=False)
        self.player_sprite = self._fit(back[0] if back else front, h * 0.55)
        # a back sprite drawn as a throw (several frames): played as your Pokemon goes out
        self.throw_frames = []
        if len(back) > 1 and self.player_sprite:
            self.throw_frames = [pygame.transform.scale(f, self.player_sprite.get_size()) for f in back]
        self.rival_sprite = self.trainer_sprite  # (older code reads it)
        # a tag battle (battle_double.py, 11-18): the second trainer beside the first, your partner beside you
        self.foe2_fit = self._fit(getattr(next_state, "foe2_sprite", None), h * 0.40)
        self.partner_fit = self._fit(getattr(next_state, "partner_back", None) or getattr(next_state, "partner_sprite", None),
                                     h * (0.50 if getattr(next_state, "partner_back", None) else 0.40))   # (from behind, beside you, once its back sprite is in)

        team = [p for p in game.story_manager.player_team if p]
        self.player_party = [p.current_hp > 0 for p in team][:6]
        foes = [p for p in getattr(next_state, "opponent_team", []) or [] if p]
        self.foe_party = [p.current_hp > 0 for p in foes][:6]
        self.player_team_count = len(self.player_party)
        self.opponent_team_count = len(self.foe_party)
        self.ball_icon = pygame.transform.smoothscale(game.assets.ball_imgs[0], (30, 30))

    # ------------------------------------------------------------------ helpers
    @staticmethod
    def _fit(img, height):
        """Scale a trainer sprite so its visible part is `height` px tall (sprites have margins)."""
        if img is None:
            return None
        ink = img.get_bounding_rect()
        k = height / max(1, ink.height)
        return pygame.transform.scale(img, (max(1, int(img.get_width() * k)), max(1, int(img.get_height() * k))))

    def _foe_name(self, both=True):
        ns = self.next_state
        name = getattr(ns, "trainer_name", None)
        if not name:
            name = getattr(ns, "trainer_class", "TRAINER")
            if name == "RIVAL":
                name = getattr(self.game, "rival_name", None) or getattr(self.game, "rival_character", "BLUE")
        if both and getattr(ns, "foe2_name", None):   # (two trainers: "You are challenged by A and B!")
            return f"{name} and {ns.foe2_name}".upper()
        return str(name).upper()

    @staticmethod
    def _ease(t):
        t = max(0.0, min(1.0, t))
        return 1 - (1 - t) ** 3

    def _foe_pos(self):
        """Feet of the foe trainer: sliding in from the left, running off to the right."""
        from src.vfx.animations import feet_spot
        fx, fy = feet_spot(self.game, "opponent")
        fx += self.game.width * 0.03
        if self.phase == "SLIDE_IN":
            fx = -self.game.width * 0.25 + (fx + self.game.width * 0.25) * self._ease(self.t / self.SLIDE_IN)
        return fx + self.game.width * 0.45 * self.foe_gone, fy

    def _me_pos(self):
        """Bottom of your trainer: sliding in from the right, stepping off to the left."""
        x = self.game.width * 0.30
        if self.phase == "SLIDE_IN":
            x = self.game.width * 1.25 - (self.game.width * 1.25 - x) * self._ease(self.t / self.SLIDE_IN)
        return x - self.game.width * 0.55 * self.me_gone, self.box_rect.top + int(self.game.height * 0.16)

    def _line_shown(self):
        """The send-out line is fully typed (or a tap has finished it)."""
        box = self.dialogue_box
        return box.is_waiting_for_click or box.is_finished

    def on_dialogue_finish(self):
        ns = self.next_state
        if not ns.player_pokemon or not ns.opponent_pokemon:
            self.game.change_state(ns)
            return
        self._start_foe_out()

    def _out_names(self, side):
        """The Pokemon a side sends out: one, or both in a double battle ("MAROWAK and ALAKAZAM")."""
        ns = self.next_state
        if getattr(ns, "is_doubles", False):
            mons = [m for m in (ns.o_slots if side == "opponent" else ns.p_slots) if m is not None]
        else:
            mons = [ns.opponent_pokemon if side == "opponent" else ns.player_pokemon]
        from src.world.galar_marks import named   # (each with the title it wears, if any: G7 12-14)
        names = [named(m) for m in mons]
        return ", ".join(names[:-1]) + " and " + names[-1] if len(names) > 2 else " and ".join(names)   # (three: a triple battle)

    def _start_foe_out(self):
        self.phase = "FOE_OUT"
        self.t = 0
        ns = self.next_state
        if getattr(ns, "foe2_name", None):   # (each trainer sends out its own)
            self.dialogue_box.reset([f"{(ns.owner_name('opponent', k) or self._foe_name(False)).upper()} sent out {m.display_name.upper()}!"
                                     for k, m in enumerate(ns.o_slots) if m is not None])
        else:
            self.dialogue_box.reset([f"{self._foe_name()} sent out {self._out_names('opponent')}!"])
        self.dialogue_box.callback = None
        self.dialogue_box.visible = True

    def _start_player_out(self):
        self.phase = "PLAYER_OUT"
        self.t = 0
        self.hold = 0
        ns = self.next_state
        from src.world import galar_marks as _gm   # (a title worn: "Go! NICKIT the Peckish!" - G7 12-14)
        if getattr(ns, "partner_name", None):   # (yours, then your partner's)
            mine, theirs = ns.p_slots[0], ns.p_slots[1]
            self.dialogue_box.reset([f"Go! {_gm.named(mine)}!"] +
                                    ([f"{ns.partner_name.upper()} sent out {theirs.display_name.upper()}!"] if theirs else []))
        else:
            self.dialogue_box.reset([f"Go! {self._out_names('player')}!"])
        self.dialogue_box.callback = None
        self.dialogue_box.visible = True

    # ------------------------------------------------------------------ GameState
    def start(self):
        self.game.ui_manager.add_element(self.dialogue_box)
        if self.next_state and getattr(self.next_state, "background", None):
            self.battle_bg = self.next_state.background
        else:
            battle_type = getattr(self.next_state, "battle_type", "field")
            area_name = getattr(self.next_state, "area_name", "")
            bg_raw = self.game.assets.get_random_battle_background(battle_type, area_name)
            self.battle_bg = (pygame.transform.scale(bg_raw, (self.game.width, self.box_rect.top))
                              if bg_raw else None)

    def handle_events(self, events):
        if self.input_delay > 0:
            return
        for event in events:
            if self.phase == "CHALLENGE" and self.dialogue_box.visible and event.type == pygame.MOUSEBUTTONDOWN:
                self.dialogue_box.handle_event(event)

    def update(self):
        if self.input_delay > 0:
            self.input_delay -= 1
        self.t += 1
        if self.dialogue_box.visible:
            self.dialogue_box.update()

        if self.phase == "SLIDE_IN":
            if self.t >= self.SLIDE_IN:
                self.phase, self.t = "CHALLENGE", 0
                self.dialogue_box.visible = True

        elif self.phase == "FOE_OUT":
            self.foe_gone = min(1.0, self.t / self.EXIT)
            if self.foe_gone >= 1.0 and getattr(self.next_state, "is_doubles", False):
                if self.foe_box_in is None and self._slot_summons("opponent"):   # (a double battle: a ball onto each spot, 11-18)
                    self.foe_box_in = 0
            elif self.foe_gone >= 1.0 and not self.enemy_summon:
                self.enemy_summon = PokemonSummonAnimation(self.game, self.next_state.opponent_pokemon, "opponent")
            if self.enemy_summon:
                self.enemy_summon.update()
                if self.enemy_summon.finished and self.foe_box_in is None:
                    self.foe_box_in = 0
            if self.foe_box_in is not None:
                self.foe_box_in += 1
                if self.foe_box_in >= self.BOX_IN and self._line_shown():
                    self.hold += 1
                    if self.hold >= self.HOLD:
                        self._start_player_out()

        elif self.phase == "PLAYER_OUT":
            throw = len(self.throw_frames) * self.THROW_STEP
            if self.throw_frames and self.t <= throw:
                self.player_sprite = self.throw_frames[min(len(self.throw_frames) - 1, self.t // self.THROW_STEP)]
            self.me_gone = min(1.0, max(0, self.t - throw) / self.EXIT)
            if self.me_gone >= 0.6 and getattr(self.next_state, "is_doubles", False):
                if self.my_box_in is None and self._slot_summons("player"):
                    self.my_box_in = 0
            elif (self.me_gone >= 0.6 or (self.throw_frames and self.t >= throw - self.THROW_STEP))                     and not self.player_summon:
                self.player_summon = PokemonSummonAnimation(self.game, self.next_state.player_pokemon, "player",
                                                            use_back_sprite=True)
            if self.player_summon:
                self.player_summon.update()
                if self.player_summon.finished and self.my_box_in is None:
                    self.my_box_in = 0
            if self.my_box_in is not None:
                self.my_box_in += 1
                if self.my_box_in >= self.BOX_IN and self._line_shown():
                    self.hold += 1
                    if self.hold >= self.HOLD:
                        self.dialogue_box.visible = False
                        self.game.change_state(self.next_state)

    def _slot_summons(self, side):
        """A double battle's send-out: a ball onto each of the side's spots, the second a moment after the first.
        Plays them; True once all have opened."""
        anims = self.__dict__.setdefault("_summons", {})
        if side not in anims:
            from src.vfx.animations import SlotSummonAnimation
            ns = self.next_state
            anims[side] = []
            for k, mon in enumerate(ns.o_slots if side == "opponent" else ns.p_slots):
                img, rect = ns._sprite_at(mon) if mon is not None else (None, None)
                if img is not None:
                    anims[side].append(SlotSummonAnimation(self.game, mon, side, img, rect, delay=10 * len(anims[side])))
        for a in anims[side]:
            if not a.finished:
                a.update()
        return all(a.finished for a in anims[side])

    # ------------------------------------------------------------------ drawing
    def _party_bar(self, screen, party, side, k):
        """A side's party: balls along a line with an arrow (empty slots as rings), sliding in."""
        if k <= 0:
            return
        w, h = self.game.width, self.game.height
        gap, n = 44, 6
        y = int(h * (0.24 if side == "foe" else 0.60))
        line_w = int(w * 0.40)
        if side == "foe":  # under the foe's box, top left; slides in from the left
            x0 = int(-line_w + (line_w + w * 0.04) * k)
            line = pygame.Rect(x0, y + 22, line_w, 5)
            balls_x = [x0 + 40 + i * gap for i in range(n)]
            arrow = [(line.right, line.centery), (line.right - 18, line.y - 7), (line.right - 18, line.bottom + 7)]
        else:  # above your box, bottom right; slides in from the right
            x0 = int(w - (line_w + w * 0.04) * k)
            line = pygame.Rect(x0, y + 22, line_w, 5)
            balls_x = [line.right - 40 - (n - 1 - i) * gap for i in range(n)]
            arrow = [(line.x, line.centery), (line.x + 18, line.y - 7), (line.x + 18, line.bottom + 7)]
        pygame.draw.rect(screen, (60, 70, 60), line)
        pygame.draw.polygon(screen, (60, 70, 60), arrow)
        order = party + [None] * (n - len(party))
        if side == "foe":
            order = list(reversed(order))
        for x, ok in zip(balls_x, order):
            c = (x + 15, y + 2)
            if ok is None:
                pygame.draw.circle(screen, (70, 70, 80), c, 12, 2)
            elif ok:
                screen.blit(self.ball_icon, self.ball_icon.get_rect(center=c))
            else:  # fainted: a greyed ball
                grey = self.ball_icon.copy()
                grey.fill((90, 90, 90, 0), special_flags=pygame.BLEND_RGBA_SUB)
                screen.blit(grey, grey.get_rect(center=c))

    def draw(self):
        screen = self.game.screen
        if hasattr(self, "renderer") and hasattr(self, "_exp_waits"):
            self.renderer.exp_hold = self._exp_waits()   # (Exp. only after the fall - Jordan 12-17)
        w = self.game.width
        screen.set_clip(pygame.Rect(0, 0, w, self.box_rect.top))   # (the field above the box: you slide in from behind it, not under it)
        if self.battle_bg:
            screen.blit(self.battle_bg, (0, 0))
        else:
            screen.fill((20, 40, 80))
        ns = self.next_state

        # The foe: trainer, then its Pokemon once out.
        if self.foe_sprite and self.foe_gone < 1.0:
            fx, fy = self._foe_pos()
            pad = self.foe_sprite.get_height() - self.foe_sprite.get_bounding_rect().bottom
            screen.blit(self.foe_sprite, self.foe_sprite.get_rect(midbottom=(int(fx), int(fy + pad))))
            if self.foe2_fit:   # (the second trainer, a step behind and to the side)
                pad2 = self.foe2_fit.get_height() - self.foe2_fit.get_bounding_rect().bottom
                screen.blit(self.foe2_fit, self.foe2_fit.get_rect(midbottom=(int(fx + w * 0.13), int(fy + pad2 - 6))))
        if self.enemy_summon:
            self.enemy_summon.draw(screen)

        # You: from behind, then your Pokemon.
        if self.player_sprite and self.me_gone < 1.0:
            mx, my = self._me_pos()
            screen.blit(self.player_sprite, self.player_sprite.get_rect(midbottom=(int(mx), int(my))))
            if self.partner_fit:   # (your partner beside you)
                screen.blit(self.partner_fit, self.partner_fit.get_rect(midbottom=(int(mx + w * 0.18), int(my - self.game.height * 0.12))))
        if self.player_summon:
            self.player_summon.draw(screen)

        # The party bars: in during the challenge, out as each side sends its Pokemon.
        if self.phase in ("CHALLENGE", "FOE_OUT", "PLAYER_OUT"):
            k_in = self._ease(self.t / self.BAR_IN) if self.phase == "CHALLENGE" else 1.0
            if self.phase == "CHALLENGE" or self.foe_gone < 1.0:
                self._party_bar(screen, self.foe_party, "foe", k_in * (1 - self.foe_gone))
            if self.phase != "PLAYER_OUT" or self.me_gone < 1.0:
                self._party_bar(screen, self.player_party, "me", k_in * (1 - self.me_gone))

        # The boxes slide in as each Pokemon appears.
        r = getattr(ns, "renderer", None)
        if getattr(ns, "is_doubles", False):   # (two a side: the double battle draws each side as it comes out)
            for side, box_in in (("opponent", self.foe_box_in), ("player", self.my_box_in)):
                if box_in is None:   # (the balls on their way, then the Pokemon growing out of them)
                    for a in self.__dict__.get("_summons", {}).get(side, []):
                        a.draw(screen)
            if self.foe_box_in is not None:
                ns.draw_side(screen, "opponent", dx=-(1 - self._ease(self.foe_box_in / self.BOX_IN)) * w * 0.5)
            if self.my_box_in is not None:
                ns.draw_side(screen, "player", dx=(1 - self._ease(self.my_box_in / self.BOX_IN)) * w * 0.5)
            r = None
        if r is not None and self.foe_box_in is not None:
            k = self._ease(self.foe_box_in / self.BOX_IN)
            r.draw_foe_box(screen, ns.opponent_pokemon, ns.opponent_hp, ns.opp_max_hp, dx=-(1 - k) * w * 0.5)
        if r is not None and self.my_box_in is not None:
            k = self._ease(self.my_box_in / self.BOX_IN)
            r.draw_my_box(screen, ns.player_pokemon, ns.player_hp, ns.player_max_hp, dx=(1 - k) * w * 0.5)

        screen.set_clip(None)
        theme.draw_textbox(screen, self.box_rect, flush=True)
        if self.dialogue_box.visible:
            self.dialogue_box.draw(screen)


# [REF-0027: Battle Victory State]
class TrainerVictoryState(GameState):
    def __init__(self, game, trainer_sprite, victory_dialogue, next_state):
        super().__init__(game)
        self.trainer_sprite = trainer_sprite
        self.dialogue_box = ClassicDialogueBox(
            Utils.get_full_dialogue_rect(game),
            victory_dialogue,
            game.assets.fonts["med"],
            callback=lambda: game.change_state(next_state)
        )
        self.dialogue_box.flush = True

    def start(self):
        self.game.ui_manager.add_element(self.dialogue_box)

    def handle_events(self, events):
        pass

    def update(self):
        self.dialogue_box.update()

    def draw(self):
        self.game.screen.fill(BLACK)
        if self.trainer_sprite:
            self.game.screen.blit(self.trainer_sprite, self.trainer_sprite.get_rect(center=(self.game.width//2, self.game.height*0.4)))
        self.dialogue_box.draw(self.game.screen)


def legend_back(flags, victory_flag):
    """A beaten, uncaught legendary is there again: from the day after it was beaten (an old save's True: now)."""
    when = flags.get(f"legend_rematch_{victory_flag}")
    if not when:
        return False
    if when is True or not isinstance(when, int):
        return True
    import datetime
    return datetime.date.today().toordinal() > when
