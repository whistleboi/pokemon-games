"""N against one (S10, Systems 2, 12-14 - Jordan: Systems builds the shared battle pieces for Kalos, Alola, Galar and Hisui
first, so the regions only hook in). A foe side of two or more against your one Pokemon, or your side of partners against
one boss. Built on the double battle engine (battle_double.py), as the hordes are (battle_horde.py); nothing here changes a
battle that doesn't ask for it.

What a region sets (all off by default):

1) A trainer battle with several foes out at once - battle option "many" (TrainerBattleState hands back
   ManyTrainerBattleState for it, as "double" / "triple" do):
     "many": {"out": 3,           # foes out at once: a number, or "all" (the default) - the trainer sends all its Pokemon
                                  #  at once (Hisui's Path of Tenacity); the rest wait and step in as one falls
              "mine": 1,          # your Pokemon out: 1 (the default; a "partner" makes it 2) or 2
              "wild": [{"id": 4, "level": 20, "moves": [...]}]}   # wild Pokemon fighting beside the trainer, each in its
                                  #  own slot, never replaced (Galar's Motostoke Gym: {"mine": 2, "out": 1, "wild": [..]})
     A "totem" battle (its data's "totem", as today) with "many": the Totem calls its allies onto the field beside it -
     they fight at once instead of waiting (Alola). Knocking out the Totem wins: its allies leave.
     "many": True is the same as {}.

2) A wild S.O.S. battle where the helper joins at once (Alola) - SosBattleState(game, wild, area, options=...), or an
   area's data "sos": {...} (with its "sos_pool"), which WildBattleState hands back this class for:
     "sos": {"join": True,          # (needed for the area hook)
             "max": 2,              # foes out at once (Sun / Moon: the caller and one helper)
             "call": [0.5, 0.25],   # its chance to call at half HP or less / more at a fifth or less (as today's singles)
             "answer": 0.35,        # the chance someone comes
             "pool": {...},         # who comes (default: the area's "sos_pool" table; half the time its own species)
             "bonus": True,         # the chain's rewards, Ultra Sun / Moon's: perfect IVs, Hidden Ability, Shiny odds
             "ko_catch": True}      # the catch window as each one is knocked out (the game's own rule, as in any wild
                                    #  battle); a catch ends the battle, as in the games
   Two wild Pokemon out: a Poke Ball from the Bag asks which one.

3) Raids with partners (Galar, on the Max Lair's partner engine: battle.py's raid_allies): give_raid_partners(battle,
   partners, kos) on any battle, or raid_battle(game, boss, area, partners=3, kos=None) for a wild boss. partners: a
   number (that many trainers with Pokemon of this region, as a den raid's), or [{"name", "sprite", "id", "level",
   "moves"}]; kos: the shared knockouts ({"left": 4}) - each partner's Pokemon then carries its HP.

Everything else is the double engine's: each foe picks its own move and target, spread moves hit everyone they reach at
0.75x, faints pay Exp. as they happen, the end of the turn runs for each one out.
"""
import random
import types

import pygame

from src.states.battle_double import DoubleBattleState, FOE_FEET, SPRITE_K
from src.states.battle_wild_double import WildDoubleBattleState
from src.states.battle_horde import HORDE_FEET, HORDE_BOX, HORDE_COLS
from src.pokemon import catching
from src.ui.panels import CommandButton
from src.ui.widgets import Backdrop
from src.ui import theme
from src.utils import Utils

MAX_FOES = 6
FEET = {1: ((0.70, 0.42),), 2: FOE_FEET, 3: ((0.55, 0.43), (0.71, 0.385), (0.87, 0.41)),
        4: ((0.53, 0.43), (0.65, 0.37), (0.78, 0.35), (0.90, 0.40)), 5: HORDE_FEET,
        6: HORDE_FEET + ((0.58, 0.355),)}
SCALE = {1: SPRITE_K, 2: SPRITE_K, 3: 0.7, 4: 0.64, 5: 0.62, 6: 0.6}
# Ultra Sun / Ultra Moon's S.O.S. chain (Bulbapedia, "SOS Battle"): perfect IVs, Hidden Ability chance, extra Shiny rolls
CHAIN_IVS = ((30, 4), (20, 3), (10, 2), (5, 1))
CHAIN_HA = ((30, 0.15), (20, 0.10), (10, 0.05))
CHAIN_SHINY = ((31, 12), (21, 8), (11, 4))


def _by_chain(table, chain, default=0):
    return next((v for at, v in table if chain >= at), default)


class ManyMixin:
    """The layout and the calls of a side of many: slots that grow, foes that join mid-battle."""
    is_many = True
    NO_AUTO_TEXT = DoubleBattleState.NO_AUTO_TEXT + ("CATCH_OFFER",)

    def _many_setup(self, foes_out, mine=1):
        able = [p for p in self.game.story_manager.player_team if p is not None and p.current_hp > 0]
        self._mine = 2 if (mine >= 2 or self.partner_team) else 1
        if self._mine < 2:
            self.p_slots = [able[0] if able else self.player_pokemon, None]
        self.o_slots = list(foes_out)
        self.current_opponent_idx = 0
        self._catch_offers = []
        self._check_forms()   # (the ones out beyond the double's two: their Abilities on entry)
        self._focus(self.p_slots[0], self._first_foe())
        if self.phase == "MENU":
            self._slot_turn = self._next_input_slot(-1) or 0
            self._focus(self.p_slots[self._slot_turn], self._first_foe())

    def _slot_bench(self, side, k):
        """Your one slot only: the second stays empty (nobody is sent into it when a Pokemon of yours falls)."""
        team, bench = super()._slot_bench(side, k)
        if side == "player" and k >= self.__dict__.get("_mine", 2):
            return team, []
        return team, bench

    # ---- joining mid-battle
    def add_foe(self, mon, full_hp=True):
        """mon joins the foe side now, in an empty or fallen slot (else a new one, up to MAX_FOES). Its entry lines."""
        if full_hp:
            mon.current_hp = mon.get_max_hp()
        if not self._has(self.opponent_team, mon):
            self.opponent_team.append(mon)
        k = next((i for i, m in enumerate(self.o_slots) if m is None or (m.current_hp <= 0 and not self._has(self._d_faint_queue, m))), None)
        if k is None:
            if len(self.o_slots) >= MAX_FOES:
                return []
            self.o_slots.append(mon)
        else:
            self.o_slots[k] = mon
        self._d_down.discard(id(mon))
        keep = (self.player_pokemon, self.opponent_pokemon)
        self._check_forms()
        self._focus(*keep)
        lines, self._form_msgs = list(self._form_msgs), []
        return lines

    def _call_plan(self, foe):
        """A foe's turn spent calling: the plan, or None. (Each battle kind says who calls.)"""
        return None

    def _call(self, mon):
        return []

    def _ai_plan(self, foe):
        if self.side_of(foe) == "opponent" and not getattr(foe, "status", None) in ("sleep", "freeze") \
                and id(foe) not in getattr(self, "_flinched", ()):
            plan = self._call_plan(foe)
            if plan:
                return plan
        return super()._ai_plan(foe)

    def _order_key(self, plan):
        if plan.get("kind") == "call":
            return (0, 0, -self._speed(plan["mon"]), random.random())
        return super()._order_key(plan)

    def _act(self, mon):
        plan = self._plans.get(id(mon))
        if plan is not None and plan.get("kind") == "call":
            if not self._alive(mon):
                return
            return self._say(self._call(mon) + self._collect_faints())
        return super()._act(mon)

    # ---- where they stand and their boxes
    def _n(self):
        return max(1, min(MAX_FOES, len(self.__dict__.get("o_slots") or [None])))

    def _sprite(self, mon, side):
        if side != "opponent" or self._n() <= 2:
            return super()._sprite(mon, side)
        from src.vfx.animations import battle_sprite
        img = battle_sprite(mon, side)
        if img is None:
            return None
        k = SCALE[self._n()]
        key = ("many", k, id(mon), id(img))
        if key not in self._sprite_cache:
            self._sprite_cache[key] = pygame.transform.smoothscale(
                img, (max(1, int(img.get_width() * k)), max(1, int(img.get_height() * k))))
        return self._sprite_cache[key]

    def _feet(self, side, k):
        if side == "opponent":
            feet = FEET[self._n()]
            fx, fy = feet[min(k, len(feet) - 1)]
            return self.game.width * fx, self.game.height * fy
        return super()._feet(side, k)

    def _box_rect(self, side, k, dx=0):
        if side != "opponent" or self._n() <= 2:
            return super()._box_rect(side, k, dx)
        bw, bh = HORDE_BOX
        col, row = k % HORDE_COLS, k // HORDE_COLS
        return pygame.Rect(self.renderer.MARGIN + col * (bw + 8) + int(dx), 16 + row * (bh + 8), bw, bh)

    def _draw_order(self, side):
        """The far ones first, so the nearer ones stand in front of them."""
        if side != "opponent":
            return super()._draw_order(side)
        feet = FEET[self._n()]
        order = sorted(range(len(self.o_slots)), key=lambda k: feet[min(k, len(feet) - 1)][1])
        return [self.o_slots[k] for k in order]

    def draw_side(self, screen, side, dx=0, sprites=True):
        if side != "opponent":
            return super().draw_side(screen, side, dx, sprites)
        for mon in self._draw_order(side):
            if sprites and self._shown(mon):
                self._draw_mon(screen, mon)
        for k, mon in enumerate(self.o_slots):
            if mon is not None and (mon.current_hp > 0 or self._has(self._d_faint_queue, mon)):
                self._draw_box(screen, mon, side, k, dx)


class ManyTrainerBattleState(ManyMixin, DoubleBattleState):
    """A trainer's side of several (battle option "many"): all at once, with wild Pokemon beside, or a Totem and its allies."""

    def __init__(self, game, opponent_data, *args, **kwargs):
        super().__init__(game, opponent_data, *args, **kwargs)
        opts = self.battle_options.get("many")
        opts = opts if isinstance(opts, dict) else {}
        self.many = opts
        team = [p for p in self.opponent_team if p is not None]
        wild = [self._totem_ally(w) for w in (opts.get("wild") or [])]
        for w in wild:
            w.current_hp = w.get_max_hp()
            w._many_wild = True
        out = opts.get("out", "all")
        n = len(team) if out in (None, "all") else max(1, int(out))
        n = max(1, min(n, MAX_FOES - len(wild)))
        if self.foe_teams:   # (two trainers: each its first, as a double)
            foes = [next(iter(t), None) for t in self.foe_teams]
        else:
            foes = team[:n]
        self._wild_slots = set()
        if wild:   # (each wild one fills its own slot and is never replaced: the trainer's team refills the rest)
            self.foe_teams = [team, wild] if not self.foe_teams else self.foe_teams + [wild]
            self.opponent_team = team + wild
            self._wild_slots = set(range(len(foes), len(foes) + len(wild)))
            foes = foes + wild
        mine = 2 if (opts.get("mine") == 2 or self.partner_team) else 1
        self._many_setup(foes, mine)

    def _slot_team(self, side, k):
        if side == "opponent" and getattr(self, "_wild_slots", None) is not None and self.foe_teams and "o_slots" in self.__dict__:
            if k in self._wild_slots:
                return self.foe_teams[-1]
            return self.foe_teams[0] if len(self.foe_teams) == 2 else self.foe_teams[min(k, len(self.foe_teams) - 2)]
        if side == "opponent" and not self.foe_teams:
            return self.opponent_team
        return super()._slot_team(side, k)

    def _label(self, mon):
        if getattr(mon, "_many_wild", False) and self.side_of(mon) == "opponent":
            return f"Wild {mon.display_name.upper()}"
        return super()._label(mon)

    # ---- a Totem beside its allies
    def _totem_mon(self):
        return self.opponent_team[0] if getattr(self, "totem", None) and self.opponent_team else None

    def _call_plan(self, foe):
        t = getattr(self, "totem", None)
        if not t or foe is not self._totem_mon():
            return None
        called = self.__dict__.setdefault("_totem_called", [])
        hp, top = self._hp(foe), self._max_hp(foe)
        key = "ally" if "ally" not in called else "ally2" if ("ally2" not in called and t.get("ally2")
                                                             and hp <= top * 2 / 3) else None
        if not key or not t.get(key):
            return None
        return {"kind": "call", "mon": foe, "key": key, "move": None}

    def _call(self, mon):
        plan = self._plans.get(id(mon)) or {}
        key = plan.get("key")
        t = getattr(self, "totem", None) or {}
        if not key or not t.get(key):
            return []
        self.__dict__.setdefault("_totem_called", []).append(key)
        ally = self._totem_ally(t[key])
        lines = [f"{self._label(mon)} called its ally Pokemon!"]
        more = self.add_foe(ally)
        if not self._has(self.o_slots, ally):
            return lines + ["...But no one came."]
        return lines + [f"A {ally.display_name.upper()} appeared!"] + more

    def _end_check(self):
        totem = self._totem_mon()
        if totem is not None and totem.current_hp <= 0 and not self._d_faint_queue:
            for k, m in enumerate(self.o_slots):   # (the Totem is beaten: its allies leave)
                if m is not None and m is not totem:
                    self.o_slots[k] = None
            self.show_trainer, self.trainer_slide_offset = True, 0
            self.trigger_outro(win=True)
            return True
        return super()._end_check()


class SosBattleState(ManyMixin, WildDoubleBattleState):
    """A wild S.O.S. battle where the helper joins at once (Alola)."""
    PICK_TO_THROW = True
    SOS_CALL_CHANCE = (0.5, 0.25)
    SOS_ANSWER_CHANCE = 0.35
    SOS_SAME_SPECIES = 0.5

    def __init__(self, game, pokemon, area_name, background_image=None, is_boss_battle=False, options=None):
        from src.pokemon import variants   # (met in the wild: its born form, as WildBattleState's)
        pokemon = variants.for_new(game, pokemon, area_name)
        super().__init__(game, [pokemon], area_name, partner=(options or {}).get("partner"), background_image=background_image)
        opts = dict(options or {})
        sos = opts.pop("sos", None)
        sos = dict(sos if isinstance(sos, dict) else {}, **{k: v for k, v in opts.items() if k in SOS_KEYS})
        self.battle_options["sos"] = sos
        self.is_boss_battle = is_boss_battle
        self.sos_chain = 0
        self.sos_ally = None   # (the singles' field: no one waits here, they're out)
        self._many_setup([pokemon] + [None] * (max(2, int(sos.get("max", 2))) - 1), 1)
        self._opening = [f"Wild {pokemon.display_name.upper()} appeared!"]
        if self.partner_team:
            self._opening.append(f"{self.partner_name}: I'll help! Let's take them on together!")

    def _sos(self):
        return self.battle_options.get("sos") or {}

    # ---- calling for help
    def _sos_pool(self):
        sos = self._sos()
        if sos.get("pool"):
            return sos["pool"]
        data = self.game.loader.area_data
        area = data.get("STORY_PROGRESSION", {}).get(self.game.story_manager.current_area_key, {})
        return data.get(area.get("sos_pool") or "", {})

    def _call_plan(self, foe):
        from src.pokemon import balance
        sos = self._sos()
        if not self._sos_pool() or balance.is_legendary(foe.id) or getattr(foe, "raid_stage", None):
            return None
        if len(self.battlers("opponent")) >= max(2, int(sos.get("max", 2))):
            return None
        ratio = self._hp(foe) / max(1, self._max_hp(foe))
        call = sos.get("call") or self.SOS_CALL_CHANCE
        if ratio > 0.5 or random.random() > (call[0] if ratio > 0.2 else call[0] + call[1]):
            return None
        return {"kind": "call", "mon": foe, "move": None}

    def _call(self, mon):
        sos = self._sos()
        name = mon.display_name.upper()
        lines = [f"{self._label(mon)} called for help!"]
        if random.random() > float(sos.get("answer", self.SOS_ANSWER_CHANCE)):
            return lines + ["...But no one came."]
        ally = self.sos_helper(mon)
        more = self.add_foe(ally)
        if not self._has(self.o_slots, ally):
            return lines + ["...But no one came."]
        self.sos_chain += 1
        return lines + [f"A wild {ally.display_name.upper()} came to {name}'s aid!"] + more

    def sos_helper(self, caller, rng=random):
        """The Pokemon that answers: half the time its own species, else from the pool; the chain's rewards on it (with
        "bonus"): its place in the chain is the one about to join (sos_chain + 1)."""
        from src.pokemon.data import Pokemon
        from src.utils import Utils as _U
        from src.world import levels
        pool = self._sos_pool()
        pid = (caller.id if (not pool or rng.random() < self.SOS_SAME_SPECIES)
               else int(str(_U.weighted_random_choice(pool)).split("_")[0]))
        chain = self.sos_chain + 1
        bonus = bool(self._sos().get("bonus"))
        shiny = False
        if bonus:
            cfg = self.game.loader.area_data.get("GAME_CONFIG", {}).get("SHINY_ODDS", {})
            odds = float(cfg.get("BASE", 0.01))
            if self.game.story_manager.inventory.get("SHINY_CHARM", 0) > 0:
                odds *= 3
            rolls = 1 + _by_chain(CHAIN_SHINY, chain)
            shiny = any(rng.random() < odds for _ in range(rolls)) and rolls > 1
        raw = self.game.loader.fetch_specific(pid, is_shiny=shiny) if shiny else self.game.loader.fetch_specific(pid)
        ally = Pokemon(raw, self.game.assets, size_mult=3.125)
        if shiny:
            ally.is_shiny = True
        levels.set_wild(self.game, ally, self.game.story_manager.current_area_key)
        if bonus:
            chain_bonus(ally, chain, rng)
        ally.current_hp = ally.get_max_hp()
        ally.sos_chain = chain
        return ally

    # ---- the catch window as each one falls (the game's own rule for any wild battle)
    def _ko_catch_ok(self, mon):
        story = self.game.story_manager
        return (self._sos().get("ko_catch", True) and not getattr(self, "no_catch", False) and not self.is_boss_battle
                and story.catch_unlocked() and catching.total_balls(story) > 0 and self.side_of(mon) == "opponent")

    def _collect_faints(self):
        down = set(self._d_down)
        lines = super()._collect_faints()
        for mon in self.o_slots:
            if mon is not None and id(mon) in self._d_down and id(mon) not in down and self._ko_catch_ok(mon):
                self._catch_offers.append(mon)
        return lines

    def _step(self):
        if self.__dict__.get("_catch_offers") and not (self.dialogue_box.visible and not self.dialogue_box.is_finished) \
                and not (self.renderer.hp_animating() or self.anim_ctrl.is_lunging or self.feedback_timer > 0):
            return self.offer_catch(self._catch_offers.pop(0))
        return super()._step()

    def offer_catch(self, mon):
        """Throw at the one just knocked out? Two buttons: THROW <ball> and LET IT GO."""
        story = self.game.story_manager
        if catching.total_balls(story) <= 0:
            return
        self.phase = "CATCH_OFFER"
        self._offered = mon
        self.dialogue_box.set_visibility(False)
        self.action_menu.set_visibility(False)
        box = Utils.get_full_dialogue_rect(self.game)
        pad, gap = 16, 10
        bw, bh = (box.width - pad * 2 - gap) // 2, box.height - pad * 2 - 4
        self._clear_target_buttons()
        self._target_backdrop = Backdrop(box)
        self.game.ui_manager.add_element(self._target_backdrop)
        ball = catching.selected(story)
        self._target_buttons = [
            CommandButton((box.x + pad, box.y + pad, bw, bh), f"CATCH {mon.display_name.upper()} ({catching.label(ball)})",
                          self.game.assets.fonts["button"], self.catch_offered, bg_color=theme.POKEMON, autosize=False),
            CommandButton((box.x + pad + bw + gap, box.y + pad, bw, bh), "LET IT GO", self.game.assets.fonts["button"],
                          self.skip_offered, bg_color=(120, 124, 144), autosize=False)]
        for btn in self._target_buttons:
            self.game.ui_manager.add_element(btn)

    def skip_offered(self):
        self._clear_target_buttons()
        self._offered = None
        self.phase = "D_RESOLVE"

    def catch_offered(self):
        """The window throw (catching.window_throw: knocked out counts as 1 HP; fails halved). Caught: the battle ends."""
        self._clear_target_buttons()
        mon, self._offered = self._offered, None
        story = self.game.story_manager
        if catching.blocked(self.game, mon):   # (a region's catch-level cap, S11: the ball stays in the Bag)
            self.phase = "D_RESOLVE"
            return self._say([catching.blocked(self.game, mon)])
        ball = catching.selected(story)
        catching.use(story, ball)
        terrain = self.game.loader.area_data.get("STORY_PROGRESSION", {}).get(story.current_area_key, {}).get("battle_type", "")
        ok, shakes, crit = catching.window_throw(self.game, mon, ball, hp=1, max_hp=mon.get_max_hp(),
                                                 turn=max(1, self.turn_count), terrain=terrain, **catching.battle_hooks(self))
        lines = [f"{self.game.player_name} threw a {catching.label(ball)}!"]
        self.phase = "D_RESOLVE"
        if not ok:
            return self._say(lines + [self.BREAK_FREE[min(shakes, 3)]])
        mon.current_hp = 1   # (caught knocked out: it joins with 1 HP, as the singles' window)
        self._d_faint_queue = [m for m in self._d_faint_queue if m is not mon]
        self._land_catch(mon, lines + (["A critical capture!"] if crit else []))

    def _land_catch(self, foe, lines):
        lines.append(f"Gotcha! {foe.display_name.upper()} was caught!")
        catching.after_catch(self.game, foe, catching.selected(self.game.story_manager))
        self._caught = foe
        self.o_slots = [None if p is foe else p for p in self.o_slots]
        self.opponent_team = [p for p in self.opponent_team if p is not foe]
        play = self.game.states.get("play")
        if play is not None and hasattr(play, "complete_catch"):
            play.p_data = [None, foe, None]
            play.complete_catch(1)
        else:
            story = self.game.story_manager
            story.player_team.append(foe) if len(story.player_team) < 6 else None
        self.phase = "MESSAGE"
        self.show_message(lines, callback=lambda: self._wild_end(won=True, caught=True))

    def handle_run(self):
        if self.run_blocked():
            return super().handle_run()
        self.show_message(["Got away safely!"], callback=lambda: (self._partner_heal_lines(), self.on_flee_complete()))


SOS_KEYS = ("join", "max", "call", "answer", "pool", "bonus", "ko_catch")


def chain_bonus(mon, chain, rng=random):
    """Ultra Sun / Ultra Moon's chain rewards on an S.O.S. helper: perfect IVs, a chance of its Hidden Ability."""
    n = _by_chain(CHAIN_IVS, chain)
    if n:
        keys = [k for k in mon.IV_KEYS if mon.ivs.get(k) != mon.PERFECT_IV]
        rng.shuffle(keys)
        for k in keys[:n]:
            mon.ivs[k] = mon.PERFECT_IV
    if rng.random() < _by_chain(CHAIN_HA, chain, 0.0):
        from src.pokemon import abilities
        mon.ability_slot = abilities.HIDDEN_SLOT
    return mon


def sos_options(game, area_key):
    """An area's "sos" options for a helper that joins at once ({"join": true, ...}), or None (today's S.O.S.)."""
    area = game.loader.area_data.get("STORY_PROGRESSION", {}).get(area_key, {}) or {}
    sos = area.get("sos")
    return dict(sos) if isinstance(sos, dict) and sos.get("join") else None


# ---------------------------------------------------------------- raids with partners
def raid_partners(game, partners, level=50):
    """[(name, sprite, Pokemon)] as battle.py's raid_allies: a number (trainers with Pokemon of this region, as a den raid's
    teammates), or a list of {"name", "sprite", "id", "level", "moves"}."""
    from src.states.overworld.route_encounters import RouteEncounters as R
    if isinstance(partners, int):
        shim = types.SimpleNamespace(game=game, RAID_TRAINERS=R.RAID_TRAINERS, RAID_NAMES=R.RAID_NAMES)
        out = R.raid_allies(shim, level)
        return out[:max(0, partners)]
    from src.pokemon.data import Pokemon
    from src.pokemon import moves as movelib
    from src.world import levels
    out = []
    for p in partners or []:
        mon = Pokemon(game.loader.fetch_specific(int(p["id"])), game.assets, size_mult=3.125)
        if p.get("moves"):
            mon.moves = [str(m).upper() for m in p["moves"]][:4]
        levels.set_team([mon], [int(p.get("level") or level)], exact=True)
        if not mon.moves:
            movelib.ensure_moves(game, mon)
        mon.current_hp = mon.get_max_hp()
        out.append((str(p.get("name") or "Partner"), p.get("sprite"), mon))
    return out


def give_raid_partners(battle, partners=3, kos=None):
    """Partners' Pokemon beside you against one boss (they strike after you each turn). kos: shared knockouts."""
    foe = getattr(battle, "opponent_pokemon", None)
    battle.raid_allies = raid_partners(battle.game, partners, int(getattr(foe, "level", 50) or 50))
    if kos is not None:
        battle.battle_options["raid_kos"] = kos if isinstance(kos, dict) else {"left": int(kos)}
    return battle.raid_allies


def raid_battle(game, boss, area_name, partners=3, kos=None, **kw):
    """A wild boss fought with partners (Galar's raids anywhere: a story Dynamax battle with three trainers beside you)."""
    from src.states.battle import WildBattleState
    b = WildBattleState(game, boss, area_name, is_boss_battle=kw.pop("is_boss_battle", True), **kw)
    give_raid_partners(b, partners, kos)
    return b
