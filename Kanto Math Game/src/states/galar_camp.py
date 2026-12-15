"""Galar's camp with Sword / Shield's curry (G15 batch 1, 12-15; the rules in src/world/galar_curry.py).

The menu-era camp (src/states/camp.py) keeps its tent and REST; in Galar its COOK CURRY takes a key ingredient (or
none) and one to ten Berries, cooks in Shield's three stages - Fan the Flames!, Give It a Good Stirring!, Put Your Heart
into It! - each a timed sum here (as the camp's stirs were), and the CURRY DEX lists every kind made.
"""
import pygame

from src.states.camp import CampState
from src.states.poffin import _button_row
from src.config import RED, GRAY, GOLD
from src.world import galar_curry as gc
from src.utils import Utils

STAGES = ("Fan the Flames!", "Give It a Good Stirring!", "Put Your Heart into It!")


def _pick(state, title, rows, chose):
    from src.states.systems.pick_list import PickListState
    state.set_buttons([])
    state.game.change_state(PickListState(state.game, state, title, rows, chose))


class GalarCampState(CampState):
    def __init__(self, game, previous_state):
        super().__init__(game, previous_state)
        self.ingredient = None
        self.picked = []
        self._began = False
        self.result = None

    def start(self):
        if self._began:   # (back from a pick list)
            self.game.ui_manager.add_element(self.dialogue_box)
            return
        self._began = True
        super().start()

    def show_menu(self):
        self.phase = "MENU"
        self.dialogue_box.set_visibility(False)
        self.set_buttons(_button_row(self.game, [
            ("REST", self.rest, GRAY if self._used("rest") else (70, 150, 90), None),
            ("COOK CURRY", self.show_berries, GRAY if self._used("curry") else (210, 120, 40), None),
            ("CURRY DEX", self.show_dex, (150, 90, 170), None),
            ("PACK UP", self.leave, RED, None)], self.box_rect.top + 45, width=200))

    # -- the Curry Dex
    def show_dex(self):
        d = gc.dex(self.story)
        rows = [("%03d %s" % (n, gc.name_of(n)), n) for n in range(1, gc.DEX_SIZE + 1) if str(n) in d]
        if not rows:
            return self.say(["The Curry Dex is empty. Cook a curry to fill its first page!"], self.show_menu)

        def chose(n):
            if n is None:
                return self.show_menu()
            e = d[str(n)]
            area = self.game.loader.area_data.get("STORY_PROGRESSION", {}).get(e.get("area") or "", {}).get("name") \
                or str(e.get("area") or "").replace("_", " ").title()
            who = ""
            if e.get("with"):
                try:
                    who = " with " + str(self.game.loader.fetch_specific(int(e["with"])).get("name", "")).title()
                except Exception:
                    who = ""
            self.say(["%03d %s: best %s Class." % (n, gc.name_of(n), gc.CLASSES[int(e.get("best", 0))]),
                      "First cooked at %s on %s%s." % (area, e.get("date"), who)], self.show_dex)
        _pick(self, "CURRY DEX  %d / %d" % (len(d), gc.DEX_SIZE), rows, chose)

    # -- the ingredient, then the Berries
    def show_berries(self):
        if self._used("curry"):
            return self.say(["You already cooked curry at this camp today."], self.show_menu)
        if not gc.usable_berries(self.story):
            return self.say(["Curry needs at least one Berry. Find some, then come back!"], self.show_menu)
        inv = self.story.inventory
        rows = [("NO INGREDIENT", "none")] + [("%s x%d" % (self._label(k), inv[k]), k) for k in gc.KEYS if inv.get(k)]
        self.picked = []

        def chose(v):
            if v is None:
                return self.show_menu()
            self.ingredient = None if v == "none" else v
            self._pick_berry()
        _pick(self, "KEY INGREDIENT", rows, chose)

    def _label(self, k):
        from src.pokemon import forms
        return {"BOBS_FOOD_TIN": "Bob's Food Tin", "BACHS_FOOD_TIN": "Bach's Food Tin",
                "SMOKE_POKE_TAIL": "Smoke-Poke Tail"}.get(k) or forms.item_label(k)

    def _left(self, b):
        return self.story.inventory.get(b, 0) - self.picked.count(b)

    def _pick_berry(self):
        rows = []
        if self.picked:
            rows.append(("COOK! (%d BERR%s)" % (len(self.picked), "Y" if len(self.picked) == 1 else "IES"), "cook"))
        if len(self.picked) < gc.MAX_BERRIES:
            rows += [("%s x%d" % (self._label(b), self._left(b)), b) for b in gc.usable_berries(self.story) if self._left(b) > 0]

        def chose(v):
            if v is None:
                return self.show_menu()
            if v == "cook":
                return self.begin()
            self.picked.append(v)
            self._pick_berry()
        _pick(self, "BERRIES %d / %d" % (len(self.picked), gc.MAX_BERRIES), rows, chose)

    def begin(self):
        inv = self.story.inventory
        for k in self.picked + ([self.ingredient] if self.ingredient else []):
            inv[k] -= 1
            if inv[k] <= 0:
                del inv[k]
        self.berries, self.selected = list(self.picked), []
        self._mark("curry")
        self.stir = self.good = self.quick = 0
        self.phase = "COOK"
        what = ("The %s and " % self._label(self.ingredient) if self.ingredient else "") + \
            "%d Berr%s went into the pot!" % (len(self.berries), "y" if len(self.berries) == 1 else "ies")
        self.say([what, STAGES[0]], self.ask)

    def _next(self, msg):
        self.math_ui.set_visibility(False)
        self.phase = "COOK"
        self.stir += 1
        if self.stir >= len(STAGES):
            return self.say([msg], self.finish)
        self.say([msg, STAGES[self.stir]], self.ask)

    def finish(self):
        cls = gc.rating(self.good + self.quick, 2 * len(STAGES))
        no, name = gc.kind(self.ingredient, self.berries)
        lead = next((p for p in self.story.player_team if p and not getattr(p, "is_egg", False)), None)
        new = gc.record(self.story, no, cls, lead.id if lead else None)
        lines = ["It's %s! %s Class!" % (name, gc.CLASSES[cls])]
        if new:
            lines.append("A new curry for the Curry Dex! (%d / %d)" % (len(gc.dex(self.story)), gc.DEX_SIZE))
        lines.append("Everyone dug in!")
        lines += gc.eat(self.game, self.ingredient, self.berries, cls)
        if cls == 4:
            self.story.story_flags["made_charizard_curry"] = True
        self.result = (no, name, cls)
        self.game.data.save()
        self.say(lines, self.show_menu)

    def draw(self):
        super().draw()
        if self.phase == "STIR" and self.stir < len(STAGES):
            screen = self.game.screen
            Utils.draw_text_outline(screen, STAGES[self.stir], self.game.assets.fonts["label"], GOLD,
                                    self.game.width // 2, 180)
