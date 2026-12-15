"""Rotation battles (Jordan 12-11, Kalos's Battle Maison: Chatelaine Morgan; Lumiose's restaurants): three Pokemon a side on
a wheel, only the front one battling.

A battle is a rotation one when its trainer data says so: battle options {"rotation": true} (or "rotation": true on the
trainer). `TrainerBattleState(..., options={"rotation": True})` hands back this class (TrainerBattleState.__new__).

Built on the triple battle (battle_triple.py): the three slots are the wheel - slot 0 the front, 1 and 2 beside it,
a little back. What the games do (Gen V-VI), as we play it:
- Only the front Pokemon of each side battles: it's the one moves hit, and the one that moves (one question a turn).
- ROTATE: before you pick a move, turn the wheel - one of the other two comes to the front (once a turn, free).
- The trainer turns its wheel too, at the start of a turn, when one of the others has a better hit on your front one.
- A front one that faints: the bench's next comes into its place; with nobody on the bench, the wheel turns to one
  still standing.
- The two on the sides are on the field (an entry ability works as it comes out) but out of the fight: they take no
  end-of-turn damage (the games' Leech Seed / poison on them is left out).
"""
import random

import pygame

from src.states.battle_triple import TripleBattleState, MY_FEET_X3
from src.pokemon import moves as movelib
from src.pokemon.mechanics import TypeAdvantage
from src.ui.panels import CommandButton
from src.ui.widgets import Backdrop
from src.utils import Utils

ROTATE_COLOR = (60, 170, 160)
# Where the wheel's three stand: the front one in the middle, the others either side and a little back.
WHEEL_POS = (1, 0, 2)
FOE_WHEEL = ((0.70, 0.40), (0.53, 0.34), (0.87, 0.31))   # (the foe's: front, then its two sides further back)
SIDE_ALPHA = 150


class RotationBattleState(TripleBattleState):
    is_rotation = True

    def __init__(self, game, opponent_data, *args, **kwargs):
        self._rotated = False
        self._rot_buttons, self._rot_backdrop = [], None
        super().__init__(game, opponent_data, *args, **kwargs)

    # ================================================================== the front one
    def front(self, side):
        slots = self._slots(side)
        return slots[0] if slots else None

    def battlers(self, side):
        if "p_slots" not in self.__dict__:
            return super().battlers(side)
        f = self.front(side)
        return [f] if self._alive(f) else []

    def reaches(self, a, b):
        if a is b:
            return True
        return self.side_of(a) != self.side_of(b) and a is self.front(self.side_of(a)) and b is self.front(self.side_of(b))

    def _next_input_slot(self, after):
        return 0 if after < 0 and self._alive(self.p_slots[0]) and not self.is_partner(self.p_slots[0]) else None

    def _noble_buttons(self):   # (no SHIFT on a wheel: ROTATE, while one beside the front can come round)
        from src.states.battle_double import DoubleBattleState
        out = DoubleBattleState._noble_buttons(self)
        if "p_slots" in self.__dict__ and not self._rotated and self._wheel_others("player"):
            out = out + [("ROTATE", self._open_rotate, ROTATE_COLOR)]
        return out

    def _wheel_others(self, side):
        return [m for m in self._slots(side)[1:] if m is not None and m.current_hp > 0]

    # ================================================================== ROTATE
    def _open_rotate(self):
        """Which one comes to the front? The two beside it as buttons, BACK to the menu."""
        others = self._wheel_others("player")
        if not others:
            return
        self.phase = "ROTATE_PICK"
        self.action_menu.set_visibility(False)
        self.dialogue_box.set_visibility(False)
        box = Utils.get_full_dialogue_rect(self.game)
        pad, gap, back_w = 16, 10, 170
        n = len(others)
        bw = (box.width - pad * 2 - back_w - gap * n) // n
        bh = box.height - pad * 2 - 4
        self._clear_rot_buttons()
        self._rot_backdrop = Backdrop(box)
        self.game.ui_manager.add_element(self._rot_backdrop)
        for i, mon in enumerate(others):
            self._rot_buttons.append(CommandButton((box.x + pad + i * (bw + gap), box.y + pad, bw, bh),
                                                   mon.display_name.upper(), self.game.assets.fonts["button"],
                                                   lambda m=mon: self.rotate_to(m), bg_color=ROTATE_COLOR, autosize=False))
        self._rot_buttons.append(CommandButton((box.right - pad - back_w, box.y + pad, back_w, bh), "BACK",
                                               self.game.assets.fonts["button"], self._rotate_back,
                                               bg_color=(120, 124, 144), autosize=False))
        for btn in self._rot_buttons:
            self.game.ui_manager.add_element(btn)

    def _clear_rot_buttons(self):
        for btn in self._rot_buttons + [self._rot_backdrop]:
            if btn is not None and btn in self.game.ui_manager.elements:
                self.game.ui_manager.elements.remove(btn)
        self._rot_buttons, self._rot_backdrop = [], None

    def _rotate_back(self):
        self._clear_rot_buttons()
        self.phase = "MENU"
        self.return_to_menu()

    def _turn_wheel(self, side, mon):
        slots = self._slots(side)
        k = next((i for i, m in enumerate(slots) if m is mon), None)
        if k:
            slots[0], slots[k] = slots[k], slots[0]

    def rotate_to(self, mon):
        """Your wheel turns: mon to the front, and it's its move to pick (with the same question)."""
        self._clear_rot_buttons()
        self._turn_wheel("player", mon)
        self._rotated = True
        self._focus(mon, self._first_foe())
        self._ready_attacks()
        self.setup_action_menu()
        self.phase = "MENU"
        self.return_to_menu()

    # ================================================================== the turn
    def _best_hit(self, attacker, target):
        chart = TypeAdvantage(self.game.loader.area_data.get("TYPE_CHART", {}))
        best = 0.0
        for name in getattr(attacker, "moves", None) or []:
            d = movelib.info(self.game, name)
            if d.get("power"):
                best = max(best, (d.get("power") or 0) * chart.get_multiplier(d.get("type"), target.types or []))
        return best

    def _foe_rotates(self):
        """The trainer turns its wheel when one beside its front has a clearly better hit on your front one."""
        mine, foe = self.front("player"), self.front("opponent")
        if not self._alive(mine) or not self._alive(foe):
            return
        now = self._best_hit(foe, mine)
        pick = max(self._wheel_others("opponent"), key=lambda m: self._best_hit(m, mine), default=None)
        if pick is not None and self._best_hit(pick, mine) > now * 1.4 and random.random() < 0.75:
            self._turn_wheel("opponent", pick)
            self._form_msgs.append(f"{self._trainer_word()} rotated in {pick.display_name.upper()}!")

    def _ai_plan(self, foe):
        plan = super()._ai_plan(foe)
        return None if plan is None or plan.get("kind") == "shift" else plan   # (no SHIFT on a wheel)

    def _start_turn(self):
        self._foe_rotates()
        super()._start_turn()

    def _begin_input(self):
        """A new turn: the wheel may turn again; a front one that's down gives way to one still standing."""
        self._rotated = False
        lines = []
        for side in ("opponent", "player"):
            f = self.front(side)
            if f is None or f.current_hp <= 0:
                others = self._wheel_others(side)
                if others:
                    self._turn_wheel(side, others[0])
                    who = (f"{self._trainer_word()} rotated in " if side == "opponent" else "Go, ") + others[0].display_name.upper() + "!"
                    lines.append(who)
        if lines:
            self._focus(self.front("player"), self.front("opponent"))
            return self._say(lines)
        from src.states.battle_double import DoubleBattleState
        return DoubleBattleState._begin_input(self)

    def _replace_fainted(self):
        """Only the front can faint in a fight; the bench's next takes its place (else the wheel turns, next turn)."""
        from src.states.battle_double import DoubleBattleState
        return DoubleBattleState._replace_fainted(self)

    # ================================================================== drawing
    def _sprite(self, mon, side):
        img = super()._sprite(mon, side)
        if img is None or mon is self.front(side):
            return img
        key = (id(mon), id(img), "side")
        if key not in self._sprite_cache:
            dim = img.convert_alpha() if pygame.display.get_surface() is not None else img.copy()   # (a picture without its own alpha fades too)
            dim.fill((255, 255, 255, SIDE_ALPHA), special_flags=pygame.BLEND_RGBA_MULT)
            self._sprite_cache[key] = dim
        return self._sprite_cache[key]

    def _feet(self, side, k):
        pos = WHEEL_POS[max(0, min(2, k or 0))]
        w, h = self.game.width, self.game.height
        if side == "opponent":
            fx, fy = FOE_WHEEL[max(0, min(2, k or 0))]
            return w * fx, h * fy
        top = Utils.get_full_dialogue_rect(self.game).top
        return w * MY_FEET_X3[pos], top + (10 if pos == 1 else -18)

    def _draw_order(self, side):
        s = self._slots(side)
        return s[1:] + s[:1]   # (the front one last: in front of the others)
