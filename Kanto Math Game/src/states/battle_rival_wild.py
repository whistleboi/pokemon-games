"""A wild Pokemon with a rival trainer's Pokemon beside it: 2-on-1 (Galar G14, 12-15 - Bulbapedia's Motostoke Stadium:
"the player and that Gym Trainer will face off in a 2-on-1 competitive wild encounter").

Built on Systems' S.O.S. battle (battle_many.SosBattleState): your one Pokemon against the wild one and the trainer's,
who stands on the wild one's side here (in Shield it may hit either - ours: it hits you). Only the wild one can be
caught; knocking out the trainer's Pokemon gives no Exp. (its first only - ours); the battle ends when the wild one is
beaten or caught. If the trainer's Pokemon is the one that knocks the wild one out, battle.rival_ko is True (Kabu's
mission: no point for that). You may run, as from any wild battle.

    RivalWildBattleState(game, wild, area, rival_name, rival_team)   # rival_team: Pokemon, sent out in order
"""
from src.states.battle_many import SosBattleState


class RivalWildBattleState(SosBattleState):
    def __init__(self, game, wild, area_name, rival_name, rival_team, background_image=None):
        super().__init__(game, wild, area_name, background_image=background_image,
                         options={"sos": {"max": 2, "ko_catch": True}})
        self.wild = self.o_slots[0]
        self.rival_name = rival_name
        self.rival_team = [p for p in rival_team if p is not None]
        self.rival_ko = False
        self._acting = None
        for p in self.rival_team:
            p._gym_rival = True
        lead = self.rival_team[0] if self.rival_team else None
        if lead is not None:
            self.add_foe(lead)
            self._opening.append(f"{rival_name} sent out {lead.display_name.upper()} to compete with you!")

    def _is_rival(self, mon):
        return getattr(mon, "_gym_rival", False)

    def _label(self, mon):
        if self._is_rival(mon) and self.side_of(mon) == "opponent" and getattr(self, "rival_name", None):
            return f"{self.rival_name}'s {mon.display_name.upper()}"
        if mon is getattr(self, "wild", None):
            return f"Wild {mon.display_name.upper()}"
        return super()._label(mon)

    def _call_plan(self, foe):   # (no one calls for help here)
        return None

    def _act(self, mon):
        self._acting = mon
        return super()._act(mon)

    def _ko_catch_ok(self, mon):
        return not self._is_rival(mon) and super()._ko_catch_ok(mon)

    def throw_from_bag(self, target=None):
        if target is not None and self._is_rival(target):
            return self.show_message(["You can't catch another Trainer's Pokemon!"], callback=self.return_to_menu)
        if target is None and self.wild is not None and self.wild.current_hp > 0:
            target = self.wild
        return super().throw_from_bag(target)

    def _collect_faints(self):
        lines = []
        rival_hit = self._is_rival(self._acting)
        for mon in list(self.o_slots):   # (the rival's Pokemon - and the wild one, if the rival knocked it out: no Exp.)
            if mon is None or mon.current_hp > 0 or id(mon) in self._d_down:
                continue
            if self._is_rival(mon) or (mon is self.wild and rival_hit):
                self._d_down.add(id(mon))
                self._d_faint_queue.append(mon)
                lines.append(f"{self._label(mon)} fainted!")
                act = self._act_of.get(id(mon))
                if act in self.turn_actions:
                    self.turn_actions.remove(act)
                if mon is getattr(self, "wild", None):
                    self.rival_ko = True
        return lines + super()._collect_faints()

    def _end_check(self):
        if self.__dict__.get("_catch_offers"):
            return False
        if not any(p is not None and p.current_hp > 0 for p in self.game.story_manager.player_team):
            self.trigger_outro(win=False)
            return True
        if self.wild is not None and self.wild.current_hp <= 0 and not self._d_faint_queue:
            self._wild_end(won=True)
            return True
        return False

    def _wild_end(self, won=True, caught=False):
        fac = getattr(self, "facility", None)
        if isinstance(fac, dict):   # (the facility's after_battle reads them: Kabu's mission points)
            fac["rival_ko"] = bool(self.rival_ko and not caught)
            fac["caught"] = bool(caught)
        return super()._wild_end(won=won, caught=caught)

    def on_flee_complete(self):
        """Won, caught or run from: the wild battle's own way back to the map - then the facility's lines (Kabu's
        points), as battle.py's exit does for a single battle."""
        fac = getattr(self, "facility", None)
        said = None
        if isinstance(fac, dict) and fac.get("world") and not fac.get("_done"):
            import importlib
            fac["_done"] = True
            said = importlib.import_module("src.world." + str(fac["world"])).after_battle(self.game, fac, bool(self.player_won))
        super().on_flee_complete()
        if said and not callable(said):
            st = self.game.current_state
            say = getattr(st, "say", None) or getattr(st, "show_dialogue", None)
            if say is not None:
                say(list(said))
