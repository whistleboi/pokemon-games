# [REF-0094: Double battles - the Battle Royal]
"""Battle Royal (Alola's Battle Royal Dome; Jordan 11-30): four Trainers, everyone against everyone.

A trainer battle whose battle options carry "royal": [the second trainer's data, the third's] (each as a trainer's:
name, class, sprite, team, levels, movesets, team_choice...) is this class (TrainerBattleState.__new__). Built on the
double battle (battle_double.py): you have one Pokemon out; the three trainers across have one each, side by side.

How it plays (USUM's rules, our math):
- You pick a move and which of the three to hit; your answer decides your move as in any battle.
- Each of the three picks its target among everyone else - you or either of the other two - by its best hit.
- A foe hitting a foe: the single-battle engine works on a "focused pair" (yours vs theirs); while one foe acts on another,
  the target stands in on your side of that pair (`_proxy`), so damage, abilities and messages work as they always do.
- The round ends the moment any Trainer has no Pokemon left. Points: each knockout scores 1, each Pokemon still able
  to battle 1 (USUM's). The ranking is said at the end; the Dome's practice round counts as done whoever wins, and
  everyone's Pokemon are healed after (no whiting out at the Dome).
"""
import random

from src.states.battle_double import DoubleBattleState
from src.pokemon import moves as movelib
from src.pokemon.mechanics import TypeAdvantage

ROYAL_FEET = ((0.48, 0.45), (0.68, 0.405), (0.88, 0.37))   # (the three across, left to right)


class BattleRoyalState(DoubleBattleState):
    is_royal = True

    def __init__(self, game, opponent_data, *args, **kwargs):
        self._proxy = None
        super().__init__(game, opponent_data, *args, **kwargs)
        self.p_slots = [self.p_slots[0], None]   # (one Pokemon each - yours too)
        self.o_slots = [next((p for p in t if p is not None), None) for t in self.foe_teams]
        self._kos = [0] * (1 + len(self.foe_teams))   # (0: you, then each trainer across)
        self._slot_turn = 0
        self._focus(self.p_slots[0], self._first_foe())

    # ================================================================== the four trainers
    def _tag_teams(self):
        """The first trainer is the battle's own; the other two from the options' "royal" list."""
        super()._tag_teams()
        from src.states.overworld.common import _story_team, _trainer_sprite, _fill_names
        area = getattr(self, "area_name", None) or self.game.story_manager.current_area_key
        first = [p for p in self.opponent_team if p is not None]
        teams, names = [first], [self._trainer_word()]
        for info in (self.battle_options.get("royal") or [])[:2]:
            team = [p for p in _story_team(self.game, area, dict(info)) if p is not None]
            for p in team:
                p.current_hp = p.get_max_hp()
            teams.append(team)
            names.append(_fill_names(self.game, info.get("name") or info.get("class") or "Trainer"))
        self.foe_teams = teams
        self.opponent_team = [p for t in teams for p in t]
        self._royal_names = names
        self.foe2_name = None
        self.foe2_sprite = None

    def _owner(self, mon):
        for k, t in enumerate(self.__dict__.get("foe_teams") or []):
            if self._has(t, mon):
                return k
        return 0

    def owner_name(self, side, k):
        if side == "opponent":
            names = self.__dict__.get("_royal_names") or []
            return names[k] if k < len(names) else self._trainer_word()
        return None

    def side_of(self, mon):
        if mon is not None and mon is self.__dict__.get("_proxy"):
            return "player"   # (a foe being hit by another foe: on your side of the focused pair for that move)
        return super().side_of(mon)

    def _label(self, mon):
        if "p_slots" in self.__dict__ and self._has(self.opponent_team, mon):
            return f"{self.owner_name('opponent', self._owner(mon))}'s {mon.display_name.upper()}"
        return mon.display_name.upper()

    def _foe_of(self, mon):
        if "p_slots" not in self.__dict__:
            return super()._foe_of(mon)
        plan = self._plans.get(id(mon)) or {}
        t = plan.get("target")
        if t is not None and t is not mon and self._alive(t):
            return t
        return super()._foe_of(mon)

    # ================================================================== everyone against everyone
    def _others(self, mon):
        return [m for m in self.battlers("player") + self.battlers("opponent") if m is not mon]

    def _ai_plan(self, foe):
        """A trainer's Pokemon picks its best hit on anyone else: you or either of the other two."""
        chart = TypeAdvantage(self.game.loader.area_data.get("TYPE_CHART", {}))
        best = None
        for t in self._others(foe):
            self._proxy = t if self._has(self.o_slots, t) else None
            try:
                self._focus_pair(foe, t)
                name = self._forced_move(foe) or self._ai_choose(foe, t)
            finally:
                self._proxy = None
            d = movelib.info(self.game, name)
            score = (d.get("power") or 40) * (chart.get_multiplier(d.get("type"), t.types or []) if d.get("type") else 1)
            score *= random.uniform(0.7, 1.3)   # (a free-for-all: less set on one target)
            if best is None or score > best[0]:
                best = (score, name, t)
        if best is None:
            return None
        return {"kind": "move", "mon": foe, "move": best[1], "target": best[2], "mode": None}

    def _act(self, mon):
        plan = self._plans.get(id(mon)) or {}
        t = plan.get("target")
        foe_on_foe = (self.side_of(mon) == "opponent" and t is not None and self._has(self.o_slots, t)
                      and self._alive(t))
        if foe_on_foe:
            self._proxy = t
        try:
            return super()._act(mon)
        finally:
            self._proxy = None

    def _collect_faints(self):
        before = {id(m) for m in self._d_down} if "_d_down" in self.__dict__ else set()
        lines = super()._collect_faints()
        actor = self.__dict__.get("_d_actor")
        for mon in self.p_slots + self.o_slots:
            if mon is None or id(mon) in before or id(mon) not in self._d_down or actor is None:
                continue
            who = 0 if self.side_of(actor) == "player" and not self._has(self.opponent_team, actor) else 1 + self._owner(actor)
            lost = 0 if self._has(self.game.story_manager.player_team, mon) else 1 + self._owner(mon)
            if who != lost and "_kos" in self.__dict__:
                self._kos[who] += 1
        return lines

    # ================================================================== the end: any trainer out
    def _left(self, k):
        team = self.game.story_manager.player_team if k == 0 else self.foe_teams[k - 1]
        return sum(1 for p in team if p is not None and p.current_hp > 0)

    def ranking(self):
        """[(points, name, is_you)] best first: knockouts + Pokemon still able to battle."""
        rows = []
        for k in range(1 + len(self.foe_teams)):
            name = "You" if k == 0 else self.owner_name("opponent", k - 1)
            rows.append((self._kos[k] + min(self._left(k), 3), name, k == 0))
        rows.sort(key=lambda r: (-r[0], not r[2]))
        return rows

    def _end_check(self):
        if "p_slots" not in self.__dict__:
            return super()._end_check()
        out = [k for k in range(1 + len(self.foe_teams)) if self._left(k) == 0]
        if not out:
            return False
        rows = self.ranking()
        place = next(i for i, r in enumerate(rows) if r[2]) + 1
        words = ["first", "second", "third", "fourth"]
        lines = ["The Battle Royal is over!"] + [f"{i + 1}. {n}: {p} point{'s' if p != 1 else ''}"
                                                   for i, (p, n, _y) in enumerate(rows)]
        lines.append(f"You came {words[place - 1]}!" + (" You won the Battle Royal!" if place == 1 else ""))
        won = (self.custom_dialogue or {}).get("player_won") or []
        self.custom_dialogue = dict(self.custom_dialogue or {}, player_won=lines + (won if isinstance(won, list) else [won]))
        self.royal_place = place
        for p in self.game.story_manager.player_team:   # (the Dome heals everyone after a round: no whiting out)
            if p is not None:
                p.current_hp = p.get_max_hp()
                p.status = None
        self.show_trainer, self.trainer_slide_offset = True, 0
        self.trigger_outro(win=True)   # (a round counts as done whoever wins, as in USUM)
        return True

    # ================================================================== three across
    def _feet(self, side, k):
        if side == "opponent":
            w, h = self.game.width, self.game.height
            fx, fy = ROYAL_FEET[min(k, len(ROYAL_FEET) - 1)]
            return w * fx, h * fy
        return super()._feet(side, k)
