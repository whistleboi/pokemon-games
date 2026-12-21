"""The Donut Shop in Hyperspace Lumiose (Jordan, 11-06): pick 3 berries and bake them
(12-20: no math), and the donut opens a Hyperspace zone (its taste picks which; its stars how deep: src/world/donuts.py).
Plain berries come free from the basket; star berries are the ones you found in Hyperspace."""
import math

import pygame

from src.states.poffin import _MenuState, _button_row
from src.ui import rpg
from src.utils import Utils
from src.config import GOLD, GREEN, RED
from src.world import donuts


def draw_donut(screen, center, radius, donut):
    """A donut: its ring in its taste's colour (a rainbow's in bands), glaze on top, a sprinkle star each."""
    cx, cy = center
    t = pygame.time.get_ticks()
    pygame.draw.circle(screen, (176, 120, 70), (cx, cy + 6), radius)  # the dough
    if donut.get("recipe") == "rainbow":
        cols = [donuts.TASTE_COLOR[donuts.taste(b)] for b in donut.get("berries", [])] or [GOLD]
        for i in range(36):
            a0, a1 = i * math.tau / 36, (i + 1) * math.tau / 36
            col = cols[i % len(cols)]
            pts = [(cx, cy)] + [(cx + math.cos(a) * (radius - 4), cy + math.sin(a) * (radius - 4)) for a in (a0, a1)]
            pygame.draw.polygon(screen, col, pts)
    else:
        col = donuts.TASTE_COLOR.get(donut.get("taste"), (240, 200, 160))
        if donut.get("recipe") == "plain" and donut.get("name", "").startswith("Toasty"):
            col = tuple(int(c * 0.7) for c in col)
        pygame.draw.circle(screen, col, (cx, cy), radius - 4)
    pygame.draw.circle(screen, (255, 255, 255), (cx - radius // 3, cy - radius // 3), radius // 6)  # shine
    pygame.draw.circle(screen, (176, 120, 70), (cx, cy + 4), radius // 3)  # the hole
    pygame.draw.circle(screen, (70, 45, 35), (cx, cy + 4), radius // 3 - 6)
    for k in range(donut.get("stars", 0)):  # a gold star sprinkle each
        a = t / 900 + k * math.tau / 3
        sx, sy = cx + math.cos(a) * radius * 0.68, cy + math.sin(a) * radius * 0.68
        Utils.draw_star(screen, GOLD, (int(sx), int(sy)), max(8, radius // 7))


class DonutShopState(_MenuState):
    def __init__(self, game, town):
        super().__init__(game, town)
        self.town = town
        self.selected = []
        self.phase = "PICK"
        self.donut = self.story.story_flags.get(donuts.FLAG) or None
        first = not self.story.story_flags.get("donut_shop_met")
        self.story.story_flags["donut_shop_met"] = True
        self.pending = ["Baker: Welcome to the Donut Shop!",
                        "Pick 3 berries and bake a donut. Its taste opens a Hyperspace zone!",
                        "Plain berries are free from the basket. Star berries, the shiny ones, you find in Hyperspace.",
                        "Each star berry adds a star, and deeper zones need more stars.",
                        "Secret recipes: 3 of the same taste makes a PERFECT donut (+1 star),",
                        "and 3 different tastes makes a RAINBOW donut (more time in a rift of its taste)!"] if first else None
        from src.world import kalos_mega_dimension as zmd   # (the legends' recipes, while they're needed - Kalos, 12-15)
        self.pending = (self.pending or []) + zmd.recipe_lines(self.story) or None

    # -- picking
    def star_berries(self):
        inv = self.story.inventory
        return [b for b in donuts.STAR if inv.get(b, 0) > 0]

    def show_pick(self):
        self.phase = "PICK"
        self.dialogue_box.set_visibility(False)
        specs = [(f"{b.replace('_BERRY', '').title()} ({donuts.PLAIN[b].title()})", (lambda b=b: self.add(b)),
                  donuts.TASTE_COLOR[donuts.PLAIN[b]], self.icon(b.lower().replace("_", "-"))) for b in donuts.PLAIN]
        inv = self.story.inventory
        specs += [(f"* {b.replace('_BERRY', '').title()} x{inv[b] - self.selected.count(b)}", (lambda b=b: self.add(b)),
                   (210, 170, 40), self.icon(b.lower().replace("_", "-"))) for b in self.star_berries()]
        btns = _button_row(self.game, specs, 300, width=230, height=56, per_row=5)
        ctrl = [("BAKE!", self.bake if len(self.selected) == 3 else None, GREEN if len(self.selected) == 3 else (110, 110, 120), None),
                ("CLEAR", self.clear, (90, 90, 140), None),
                ("ZONES", self.show_zones, (60, 120, 200), None),
                ("LEAVE", self.leave, RED, None)]
        if self.donut:
            ctrl.insert(0, ("GO IN!", self.go_in if donuts.zone_for(self.game, self.donut) else None, GOLD, None))
        btns += _button_row(self.game, ctrl, self.box_rect.top - 76, width=180, height=60, per_row=5)
        self.set_buttons(btns)

    def add(self, berry):
        if len(self.selected) >= 3:
            return
        if berry in donuts.STAR and self.selected.count(berry) >= self.story.inventory.get(berry, 0):
            return
        self.selected.append(berry)
        self.show_pick()

    def clear(self):
        self.selected = []
        self.show_pick()

    def show_zones(self):
        lines = []
        for key, area in donuts.zones(self.game):
            hs = area["hyperspace"]
            need = hs.get("stars", 0)
            lines.append(f"{hs['theme']}: a {hs['taste'].lower()} donut" + (f" with {need} star{'s' * (need > 1)}" if need else "") + ".")
        self.say(lines or ["No zones yet."], self.show_pick)

    # -- baking
    def bake(self):
        inv = self.story.inventory
        for b in self.selected:  # (the star berries are used up; the basket's are free)
            if b in donuts.STAR:
                inv[b] -= 1
                if inv[b] <= 0:
                    del inv[b]
        from src.world import kalos_mega_dimension as zmd   # (Ansha's special donuts for the legends' distortions, Kalos G12)
        sp = zmd.special(self.story, self.selected)
        self.donut = sp or donuts.bake(self.selected)
        self.story.story_flags[donuts.FLAG] = self.donut
        self.selected = []
        self.phase = "DONE"
        if sp:
            self.say(["Ding! Ansha's special recipe!", f"You made the {sp['name']}! Hoopa's eyes light up.",
                      f"Take it to {zmd.FOR[sp['special']]} and feed it to Hoopa there."], self.show_pick)
            return
        zone = donuts.zone_for(self.game, self.donut)
        lines = ["Ding! The donut is ready!"]
        lines.append(f"You made a {self.donut['name']}" + (f" with {self.donut['stars']} star{'s' * (self.donut['stars'] != 1)}!" if self.donut["stars"] else "!"))
        if self.donut["recipe"] == "perfect":
            lines.append("A PERFECT donut! It earned an extra star!")
        elif self.donut["recipe"] == "rainbow":
            lines.append(f"A RAINBOW donut! {donuts.RAINBOW_SECONDS * donuts.BONUS_X} more seconds in its rift!")
        if zone:
            lines.append(f"It opens {donuts.themes(self.game)[zone]['route_name']}! Tap GO IN! when you're ready.")
        else:
            need = next((a["hyperspace"]["stars"] for k, a in donuts.zones(self.game)
                         if a["hyperspace"]["taste"] == self.donut["taste"]), 0)
            lines.append(f"That zone needs {need} stars. Find star berries in Hyperspace, then bake again!")
        self.say(lines, self.show_pick)

    def go_in(self):
        zone = donuts.zone_for(self.game, self.donut or {})
        if not zone:
            return
        self.set_buttons([])
        name, start = self.donut["name"], donuts.start_run(self.game, zone, self.donut)   # (12-01: a run in Hyperspace Lumiose)
        self.game.change_state(self.town)
        self.town.go_to_area(start, f"You took a bite of the {name}... Hyperspace opens up around you! Find the rift core!")

    def leave(self):
        self.set_buttons([])
        self.game.change_state(self.town)

    def start(self):
        self.game.ui_manager.add_element(self.dialogue_box)
        if self.pending:
            lines, self.pending = self.pending, None
            self.say(lines, self.show_pick)
        else:
            self.show_pick()

    def draw(self):
        screen, W = self.game.screen, self.game.width
        pink = (170, 90, 190)
        rpg.leather_background(screen, pink)
        rpg.ribbon(screen, W // 2, 10, "DONUT SHOP", self.game.assets.fonts["button"], (170, 90, 190), min_w=360)
        # the tray: the 3 berries picked so far, and what they'll make
        f = self.game.assets.fonts
        tray = pygame.Rect(40, 78, W // 2 - 60, 204)
        rpg.gilded_frame(screen, tray, pink)
        rpg.gold_text(screen, "YOUR BERRIES", f["caption"], tray.centerx, tray.y + 24, align="center")
        for i in range(3):
            slot = pygame.Rect(0, 0, 92, 92)
            slot.center = (tray.centerx + (i - 1) * 118, tray.y + 92)
            rpg.inset(screen, slot, fill=rpg.LEATHER_DARK, line=rpg.GOLD_DARK)
            if i < len(self.selected):
                img = self.game.assets.get_item_image(self.selected[i].lower().replace("_", "-"))
                if img:
                    img = pygame.transform.scale(img, (72, 72))
                    screen.blit(img, img.get_rect(center=slot.center))
        words = "Pick 3 Berries to bake."
        if len(self.selected) == 3 and self.phase == "PICK":
            from src.world import kalos_mega_dimension as zmd
            preview = zmd.special(self.story, self.selected) or donuts.bake(self.selected)
            words = preview["name"] + f"  ({preview['stars']} star{'s' * (preview['stars'] != 1)})"
        rpg.ink_text(screen, words, f["caption"], tray.centerx, tray.bottom - 34, align="center")
        # the donut you have
        box = pygame.Rect(W // 2 + 20, 78, W // 2 - 60, 204)
        rpg.gilded_frame(screen, box, pink)
        rpg.gold_text(screen, "YOUR DONUT", f["caption"], box.centerx, box.y + 24, align="center")
        if self.donut:
            draw_donut(screen, (box.centerx, box.y + 98), 58, self.donut)
            zone = donuts.zone_for(self.game, self.donut)
            where = donuts.themes(self.game)[zone]["route_name"] if zone else "needs more stars"
            if self.donut.get("special"):   # (Ansha's special donut: for its legend's distortion - Kalos G12)
                from src.world import kalos_mega_dimension as zmd
                where = "for " + zmd.FOR[self.donut["special"]]
            rpg.ink_text(screen, f"{self.donut['name']}: {where}", f["caption"], box.centerx, box.bottom - 26, align="center")
        else:
            rpg.ink_text(screen, "None baked yet.", f["caption"], box.centerx, box.centery + 10, align="center", color=rpg.INK_DIM)
        if not self.dialogue_box.visible:
            Utils.draw_textbox(screen, *self.box_rect)
        self.game.ui_manager.draw(screen)
