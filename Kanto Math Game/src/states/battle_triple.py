"""Triple battles (Jordan 12-11, Kalos's Battle Maison: Chatelaine Dana; Lumiose's restaurants): three Pokemon a side.

A battle is a triple one when its trainer data says so: battle options {"triple": true} (or "triple": true on the trainer).
`TrainerBattleState(..., options={"triple": True})` hands back this class (TrainerBattleState.__new__).

Built on the double battle engine (battle_double.py), which already keeps a list of slots per side. What three a side adds
(the games' rules, Gen V-VI; our math is the double's - one question per Pokemon's action, so three a turn):
- Reach: the slots stand left, middle, right on both sides, facing each other. A Pokemon reaches the foes in front of it and
  beside that (left: the foes' left and middle; middle: all three; right: middle and right), and its allies beside it. A
  single-target move picks among those; a spread move (Surf, Earthquake, Rock Slide...) hits only those (0.75x as in doubles).
- SHIFT: a Pokemon on the left or right may spend its action moving to the middle (it trades places with the middle one).
- The centre rule: when each side has one Pokemon left standing and they can't reach each other, both move to the middle.
- The end of the turn (weather, status, Leech Seed...) runs for every Pokemon out, not only the first two.
Moves that reach a far Pokemon in the games (Flying-type moves that aren't spread moves, Aura Sphere's kind) aren't
told apart here: every single-target move reaches only the Pokemon beside and in front.
"""
import random

import pygame

from src.states.battle_double import DoubleBattleState, SPREAD
from src.states.battle_doubles import ALLY_TARGETS, SELF_OR_ALLY, SIDE_TARGETS
from src.pokemon import moves as movelib
from src.pokemon.mechanics import TypeAdvantage
from src.utils import Utils

# Where each slot's Pokemon stands (feet), as shares of the screen: left, middle, right.
FOE_FEET3 = ((0.54, 0.43), (0.71, 0.39), (0.88, 0.36))
MY_FEET_X3 = (0.11, 0.28, 0.45)
MY_BOX3 = (440, 76)   # (your three boxes are slimmer than a double's: the HP numbers sit beside the bar)
SPRITE_K3 = 0.68
BOX_GAP3 = 6
SHIFT_COLOR = (150, 110, 210)


class TripleBattleState(DoubleBattleState):
    is_triple = True

    def __init__(self, game, opponent_data, *args, **kwargs):
        super().__init__(game, opponent_data, *args, **kwargs)
        story = game.story_manager
        able = [p for p in story.player_team if p is not None and p.current_hp > 0]
        foes = [p for p in self.opponent_team if p is not None]
        self.p_slots = (self.p_slots + [None])[:2] + [None]
        self.o_slots = (self.o_slots + [None])[:2] + [None]
        taken = [m for m in self.p_slots if m is not None]
        rest = [p for p in able if not self._has(taken, p)]
        self.p_slots[2] = rest[0] if rest else None
        self.o_slots[2] = foes[2] if len(foes) > 2 else None
        self.current_opponent_idx = min(2, len(foes) - 1)
        self._check_forms()   # (the third of each side coming out)
        self.setup_action_menu()
        if self.phase == "MENU":
            self._slot_turn = self._next_input_slot(-1) or 0
            self._focus(self.p_slots[self._slot_turn], self._first_foe())

    # ================================================================== reach
    def _slot_k(self, mon):
        side, k = self._slot_of(mon)
        return k

    def reaches(self, a, b):
        """Can a reach b? Foes: in front or beside (left / middle / right face their left / middle / right); allies: beside."""
        ka, kb = self._slot_k(a), self._slot_k(b)
        if ka is None or kb is None or a is b:
            return a is b
        if self.side_of(a) == self.side_of(b):
            return abs(ka - kb) == 1
        return abs(ka - kb) <= 1

    def _reachable_foes(self, mon):
        other = "opponent" if self.side_of(mon) == "player" else "player"
        return [t for t in self.battlers(other) if self.reaches(mon, t)]

    def move_targets(self, user, d, chosen=None):
        out = super().move_targets(user, d, chosen)
        t = d.get("target") or "selected-pokemon"
        if t in SPREAD or t in ALLY_TARGETS or t in SELF_OR_ALLY:
            return [m for m in out if m is user or self.reaches(user, m)]
        return out

    def choose_move(self, name):
        self._clear_move_buttons()
        self.chosen_move = name
        mon = self.player_pokemon
        options = []
        if self._move_target_kind(name) == "selected-pokemon" and not self._forced_move(mon):
            options = self._reachable_foes(mon) + [a for a in self.allies(mon) if self._alive(a) and self.reaches(mon, a)]
        if len(options) > 1:
            self._open_target_select(options)
            return
        self._pending_target = options[0] if options else None
        self.phase = "MENU"
        self.start_math_phase()

    def _ai_plan(self, foe):
        """As the double's: the strongest hit it has - on the Pokemon it can reach."""
        chart = TypeAdvantage(self.game.loader.area_data.get("TYPE_CHART", {}))
        best = None
        for t in self._reachable_foes(foe):
            self._focus_pair(foe, t)
            name = self._forced_move(foe) or self._ai_choose(foe, t)
            d = movelib.info(self.game, name)
            score = (d.get("power") or 40) * (chart.get_multiplier(d.get("type"), t.types or []) if d.get("type") else 1)
            if d.get("target") == "all-other-pokemon":
                if any(chart.get_multiplier(d.get("type"), a.types or []) > 0 for a in self.allies(foe) if self.reaches(foe, a)):
                    score *= 0.5
            score *= random.uniform(0.85, 1.15)
            if best is None or score > best[0]:
                best = (score, name, t)
        if best is None:   # (none in reach: it shifts to the middle when it can, else waits)
            k = self._slot_k(foe)
            if k in (0, 2):
                return {"kind": "shift", "mon": foe, "slot": k}
            return None
        return {"kind": "move", "mon": foe, "move": best[1], "target": best[2], "mode": None}

    # ================================================================== SHIFT
    def _noble_buttons(self):
        out = super()._noble_buttons()
        if "p_slots" in self.__dict__ and self._slot_turn in (0, 2) and self.phase in ("MENU", "BATTLE") \
                and self._alive(self.p_slots[self._slot_turn]):
            out = out + [("SHIFT", self._shift_pick, SHIFT_COLOR)]
        return out

    def _shift_pick(self):
        """This Pokemon's action: move to the middle."""
        mon = self.p_slots[self._slot_turn]
        self._plans[id(mon)] = {"kind": "shift", "mon": mon, "slot": self._slot_turn}
        if self.math_ui:
            self.math_ui.set_visibility(False)
        self._plan_done()

    def _order_key(self, plan):
        if plan["kind"] == "shift":
            return (-7, 0, 0, random.random())   # (before any move, as a switch)
        return super()._order_key(plan)

    def _act(self, mon):
        plan = self._plans.get(id(mon))
        if plan is None or not self._alive(mon):
            return
        if plan["kind"] == "shift":
            slots = self._slots(self.side_of(mon))
            k = next((i for i, m in enumerate(slots) if m is mon), None)
            if k in (0, 2):
                slots[k], slots[1] = slots[1], slots[k]
                return self._say([f"{self._label(mon)} moved to the center!"])
            return
        if plan["kind"] == "move":   # (the one it aimed at is gone or out of reach: another it can reach)
            t = plan.get("target")
            ok = t is not None and self._alive(t) and (self._has(self.p_slots, t) or self._has(self.o_slots, t)) \
                and (self.reaches(mon, t) or t is mon)
            if not ok:
                reach = self._reachable_foes(mon)
                if not reach:
                    d = movelib.info(self.game, plan.get("move") or movelib.STRUGGLE)
                    if (d.get("target") or "selected-pokemon") not in tuple(SPREAD) + ("user", "users-field", "entire-field",
                                                                                       "opponents-field") + tuple(SIDE_TARGETS):
                        return self._say([f"{self._label(mon)} can't reach anyone from there!"])
                else:
                    plan["target"] = reach[0]
        return super()._act(mon)

    # ================================================================== the turn
    def _next_input_slot(self, after):
        for k in range(after + 1, len(self.p_slots)):
            if self._alive(self.p_slots[k]) and not self.is_partner(self.p_slots[k]):
                return k
        return None

    def _begin_input(self):
        """The centre rule first: one left each side, out of reach - both move to the middle."""
        mine, theirs = self.battlers("player"), self.battlers("opponent")
        if len(mine) == 1 and len(theirs) == 1 and not self.reaches(mine[0], theirs[0]):
            for side, m in (("player", mine[0]), ("opponent", theirs[0])):
                slots = self._slots(side)
                k = next(i for i, x in enumerate(slots) if x is m)
                slots[k], slots[1] = slots[1], slots[k]
            return self._say(["The Pokemon moved to the center!"])
        return super()._begin_input()

    def _end_of_turn(self):
        """The single battle's end of turn for each pair in turn (the field's timers move once): every Pokemon out gets
        its weather, status and Leech Seed."""
        mine, theirs = self.battlers("player"), self.battlers("opponent")
        pa, oa = self._first_foe("player"), self._first_foe("opponent")
        rest_p = [m for m in mine if m is not pa]
        rest_o = [m for m in theirs if m is not oa]
        extra = []
        for i in range(max(len(rest_p), len(rest_o))):
            fx, mv = self._fx(), self._mv()
            side0 = {k: dict(v) for k, v in fx["side"].items()}
            field0, future0 = dict(fx["field"]), mv["future"]
            weather0 = (self.weather, self.weather_turns, self.weather_primal)
            for s in fx["side"].values():
                s.pop("wish", None)
            mv["future"] = {}
            p = rest_p[i] if i < len(rest_p) else None
            o = rest_o[i] if i < len(rest_o) else None
            self._focus(p or pa, o or oa)
            if p is None:
                self.player_hp = 0
            if o is None:
                self.opponent_hp = 0
            extra += [ln for ln in self._weather_end_of_turn() + self.effects_end_of_turn() if ln not in extra]
            fx["side"].clear()
            fx["side"].update(side0)
            fx["field"].clear()
            fx["field"].update(field0)
            mv["future"] = future0
            self.weather, self.weather_turns, self.weather_primal = weather0
        self._focus(pa, oa)
        lines = self._weather_end_of_turn() + self.effects_end_of_turn()
        lines += [ln for ln in extra if ln not in lines]
        lines += self.dynamax_end_of_turn()
        lines += __import__("src.states.battle_hp_forms", fromlist=["end_of_turn"]).end_of_turn(self, self.battlers("opponent"))   # (a form change at set HP points, 12-14)
        for m in self.battlers("player") + self.battlers("opponent"):
            self.vol(m).pop("helping_hand", None)
            self.vol(m).pop("center_of_attention", None)
        return lines + self._collect_faints()

    # ================================================================== drawing
    def _sprite(self, mon, side):
        from src.vfx.animations import battle_sprite, look
        img = battle_sprite(mon, side)
        if img is None:
            return None
        if look() is not None:
            return img
        key = (id(mon), id(img), "t")
        if key not in self._sprite_cache:
            self._sprite_cache[key] = pygame.transform.smoothscale(
                img, (max(1, int(img.get_width() * SPRITE_K3)), max(1, int(img.get_height() * SPRITE_K3))))
        return self._sprite_cache[key]

    def _feet(self, side, k):
        w, h = self.game.width, self.game.height
        k = max(0, min(2, k or 0))
        if side == "opponent":
            return w * FOE_FEET3[k][0], h * FOE_FEET3[k][1]
        return w * MY_FEET_X3[k], Utils.get_full_dialogue_rect(self.game).top + 10

    def _box_rect(self, side, k, dx=0):
        from src.states.battle_double import FOE_BOX
        if side == "opponent":
            bw, bh = FOE_BOX
            return pygame.Rect(self.renderer.MARGIN + int(dx), 12 + k * (bh + BOX_GAP3), bw, bh)
        bw, bh = MY_BOX3
        top = Utils.get_full_dialogue_rect(self.game).top - 12 - 3 * bh - 2 * BOX_GAP3
        return pygame.Rect(self.game.width - self.renderer.MARGIN - bw + int(dx), top + k * (bh + BOX_GAP3), bw, bh)

    def _draw_box(self, screen, mon, side, k, dx=0):
        if side != "player":
            return super()._draw_box(screen, mon, side, k, dx)
        from src.ui import theme
        r = self.renderer
        box = self._box_rect(side, k, dx)
        r._box(screen, box, "left")
        x0, right = box.x + 48, box.right - 20
        r._name_line(screen, mon, x0, box.y + 6, right)
        font = self.game.assets.fonts["label"]
        nums = f"{max(0, int(mon.current_hp))}/{mon.get_max_hp()}"
        nw = font.size(f"{mon.get_max_hp()}/{mon.get_max_hp()}")[0] + 12
        tag_w = r._status_tag(screen, mon, x0, box.y + 38)
        bar = r._hp_bar(screen, ("player", id(mon)), x0 + tag_w, box.y + 41, right - x0 - tag_w - nw, max(0, mon.current_hp),
                        mon.get_max_hp())
        theme.shadow_text(screen, nums, font, right, bar.y - 4, align="right")
        choosing = self.phase in ("MENU", "MOVE_SELECT", "TARGET_SELECT", "BATTLE", "ANSWER_FEEDBACK")             and k == self._slot_turn and self.game.current_state is self
        if choosing:
            pygame.draw.rect(screen, (250, 205, 60), box.inflate(8, 8), 4, border_radius=10)
