# [REF-0094: The Pokemon Day Care]
"""The Pokemon Day Care screen (Jordan, 11-03): leave two Pokemon, see if they get along, take them
back, collect their Egg. The rules are in src/pokemon/breeding.py.

LEAVE A POKEMON opens the party; once one Pokemon is in the Day Care, each card there says whether
it's COMPATIBLE with it, before you choose."""
import pygame

from src.states.base import GameState
from src.ui import arcade, rpg, theme
from src.pokemon import breeding, abilities as ablib


GREEN, PINK = (86, 160, 84), (226, 96, 130)


def _heart(surface, center, s, color, rim=None):
    """A heart (how two Pokemon get along)."""
    x, y = center
    pts = [(x, y + s), (x - s, y - s * 0.1), (x - s * 0.95, y - s * 0.6), (x - s * 0.5, y - s * 0.85), (x, y - s * 0.45),
           (x + s * 0.5, y - s * 0.85), (x + s * 0.95, y - s * 0.6), (x + s, y - s * 0.1)]
    pygame.draw.polygon(surface, color, pts)
    pygame.draw.polygon(surface, rim or rpg.GOLD, pts, 2)


class DaycareState(GameState):
    def __init__(self, game, previous_state, solo=False):
        super().__init__(game)
        self.solo = solo   # (FireRed's Route 5 Day Care: one Pokemon, no Eggs; it grows while you travel - Jordan 12-13)
        self.previous_state = previous_state
        self.story = game.story_manager
        f = game.assets.fonts
        w, h = game.width, game.height
        side = (w - 32 - 116) // 2   # (a pen each side, the heart between them)
        self.slot_rects = [pygame.Rect(16, 84, side, 364), pygame.Rect(w - 16 - side, 84, side, 364)]
        if solo:
            self.slot_rects = [pygame.Rect((w - side) // 2, 84, side, 364)]
        self.status_rect = pygame.Rect(16, 462, w - 32, 162)
        self.btn_back = rpg.RpgButton((16, 14, 140, 52), "BACK", f["label"], self.go_back)
        sr = self.status_rect
        self.btn_leave = rpg.RpgButton((sr.right - 24 - 300, sr.centery - 31, 300, 62), "LEAVE A POKéMON", f["label"], self.choose_to_leave,
                                       accent=GREEN)
        self.btn_egg = rpg.RpgButton((sr.right - 24 - 300, sr.centery - 31, 300, 62), "COLLECT EGG", f["label"], self.collect_egg,
                                     accent=(214, 160, 50))
        self.btn_take = [rpg.RpgButton((r.right - 24 - 210, r.bottom - 76, 210, 52), "TAKE BACK", f["label"],
                                       (lambda i=i: self.take_back(i))) for i, r in enumerate(self.slot_rects)]
        self.message = "Leave two Pokemon here: if they get along, they may find an Egg!"
        if solo:
            self.message = "I'll raise one Pokémon for you. It grows while you travel!"

    # ------------------------------------------------------------------ state
    @property
    def dc(self):
        return breeding.daycare_solo(self.story) if self.solo else breeding.daycare(self.story)

    def go_back(self):
        self.game.change_state(self.previous_state)

    def start(self):
        ui = self.game.ui_manager
        ui.elements.clear()
        ui.add_element(self.btn_back)
        mons = self.dc["mons"]
        self.btn_egg.set_visibility(bool(self.dc.get("egg")))
        self.btn_leave.set_visibility(len(mons) < (1 if self.solo else 2) and not self.dc.get("egg"))
        for b in (self.btn_leave, self.btn_egg):
            ui.add_element(b)
        for i, b in enumerate(self.btn_take):
            b.set_visibility(i < len(mons))
            ui.add_element(b)

    def _say(self, text):
        self.message = text
        self.start()

    # ------------------------------------------------------------------ leaving / taking back
    def party_tag(self, mon):
        """The party menu's tag on each card: COMPATIBLE / NOT COMPATIBLE with the one left here."""
        if getattr(mon, "is_egg", False):
            return ("EGG", False)
        mons = self.dc["mons"]
        if len(mons) != 1 or self.solo:
            return None
        ok, _ = breeding.compatible(self.game, mons[0], mon)
        return ("COMPATIBLE", True) if ok else ("NOT COMPATIBLE", False)

    def choose_to_leave(self):
        from src.states.systems import PokemonPartyMenuState
        menu = PokemonPartyMenuState(self.game, previous_state=self, context="use_item", on_select=self.leave)
        menu.message = "Which Pokémon will you leave?"
        self.game.change_state(menu)

    def leave(self, index):
        team = self.story.player_team
        self.game.change_state(self)
        if index >= len(team):
            return
        mon = team[index]
        if getattr(mon, "is_egg", False):
            self._say("An Egg can't be left at the Day Care.")
            return
        if getattr(mon, "special", None) == "rowdy_pikachu":   # (Yellow's partner: only Mom keeps it)
            self._say("There isn't any response... Pikachu won't leave your side.")
            return
        others = [p for p in team if p is not mon and not getattr(p, "is_egg", False)]
        if not others:
            self._say("You can't leave your last Pokémon! Keep at least one with you.")
            return
        self.story.heal_for_pc(mon)
        mon.dc_level = mon.level   # (its level when left: the fee to take it back, where Day Care Pokemon grow)
        team.remove(mon)
        self.dc["mons"].append(mon)
        from src.world import feats as _feats
        _feats.note(self.story, "daycare")   # (Black 2's Day-Care Faithful Medal, 12-13)
        self.dc["steps"] = 0
        if self.solo:
            self._say(f"We'll raise {mon.display_name}. Come back for it any time!")
            return
        if len(self.dc["mons"]) == 2:
            ok, why = breeding.compatible(self.game, *self.dc["mons"])
            self._say(f"We'll look after {mon.display_name}. " + (
                "The two seem to get along very well!" if ok else f"The two prefer to play apart. ({why})"))
        else:
            self._say(f"We'll look after {mon.display_name}. Leave another to keep it company!")

    def take_back(self, i):
        mons = self.dc["mons"]
        if i >= len(mons):
            return
        if len(self.story.player_team) >= 6:
            self._say("Your party is full! Make room first.")
            return
        if self.solo:
            grew = breeding.solo_levels(self.story)
            fee = breeding.SOLO_FEE * (1 + grew)
            if getattr(self.story, "money", 0) < fee:
                self._say(f"That'll be ${fee:,}... You don't have enough money.")
                return
            self.story.money -= fee
            mon = mons.pop(i)
            if grew:
                mon.level_up(grew)
            self.story.player_team.append(mon)
            self.dc["steps"] = 0
            self._say(f"You paid ${fee:,} and took back {mon.display_name}." +
                      (f" It grew by {grew} level{'s' if grew != 1 else ''}!" if grew else ""))
            return
        fee = 0
        if str(self.story.get_current_region() or "").upper() in breeding.EXP_REGIONS:
            grew = max(0, mons[i].level - int(getattr(mons[i], "dc_level", mons[i].level) or mons[i].level))
            fee = 100 + 100 * grew
            if getattr(self.story, "money", 0) < fee:
                self._say(f"{mons[i].display_name} grew by {grew} level(s). That will be ${fee} - you don't have enough.")
                return
            self.story.money -= fee
        mon = mons.pop(i)
        mon.__dict__.pop("dc_level", None)
        self.story.player_team.append(mon)
        self.dc["steps"] = 0
        self._say(f"You took back {mon.display_name}." + (f" (Lv {mon.level}, ${fee} paid.)" if fee else ""))

    def collect_egg(self):
        mons = self.dc["mons"]
        if len(self.story.player_team) >= 6:
            self._say("Your party is full! Make room for the Egg first.")
            return
        if len(mons) < 2:
            self.dc["egg"] = False
            self.start()
            return
        egg = breeding.make_egg(self.game, *mons)
        self.story.player_team.append(egg)
        self.dc["egg"] = False
        self._say(f"You received an Egg! It will hatch after about {breeding.HATCH_TRAVELS} trips in your party.")

    # ------------------------------------------------------------------ drawing
    def handle_events(self, events):
        pass

    def update(self):
        pass

    def draw(self):
        from src.states.systems import fit_sprite
        screen, f = self.game.screen, self.game.assets.fonts
        mons = self.dc["mons"]
        arcade.page(screen, "POKéMON DAY CARE", f, GREEN, f"${self.story.money:,}", coin=False)
        for i, r in enumerate(self.slot_rects):
            rpg.gilded_frame(screen, r, GREEN)
            pen = pygame.Rect(r.x + 22, r.y + 22, 230, r.h - 44)
            p = mons[i] if i < len(mons) else None
            rpg.stage(screen, pen, GREEN if p is not None else rpg.PARCHMENT)
            x, room = pen.right + 22, r.right - pen.right - 44
            if p is None:
                rpg.ink_text(screen, "Room for one more", f["s_med"] if f["s_med"].size("Room for one more")[0] <= room else f["label"], x, r.y + 44,
                             color=rpg.INK_DIM)
                rpg.wrapped(screen, "We'll look after your Pokémon as if it were our own.", f["caption"], x, r.y + 86, room, step=24, color=rpg.INK_DIM)
                continue
            if p.image:
                spr = fit_sprite(p.image, 200, 200)
                screen.blit(spr, spr.get_rect(midbottom=(pen.centerx, pen.centery + 100)))
            name = p.display_name
            nr = rpg.gold_text(screen, name, arcade.fit((f["button"], f["s_med"], f["label"]), name, room - 30), x, r.y + 42, color=rpg.GOLD_LIGHT)
            theme.draw_gender(screen, breeding.gender_of(self.game, p), nr.right + 8, r.y + 32, 22)
            grew = breeding.solo_levels(self.story) if self.solo else 0
            rpg.ink_text(screen, f"Lv. {p.level}" + (f"  (+{grew})" if grew else ""), f["s_med"], x, r.y + 82)
            rpg.divider(screen, x, r.y + 108, room, gem=GREEN)
            groups = ", ".join(q.title().replace("1", " 1").replace("2", " 2").replace("3", " 3")
                               for q in sorted(breeding.egg_groups(self.game, p)))
            rpg.ink_text(screen, "Egg Group", f["caption"], x, r.y + 134, color=rpg.INK_DIM)
            y = rpg.wrapped(screen, groups, f["label"], x, r.y + 158, room, rows=2)
            rpg.ink_text(screen, "Ability", f["caption"], x, y + 10, color=rpg.INK_DIM)
            rpg.ink_text(screen, ablib.name(self.game, ablib.ability(self.game, p)), f["label"], x, y + 34)
        ok = why = None
        if len(mons) == 2:
            ok, why = breeding.compatible(self.game, *mons)
        if not self.solo:   # (the heart between the pens: full and beating when they get along)
            import math
            cx, cy = self.game.width // 2, self.slot_rects[0].centery - 20
            beat = 3 * math.sin(pygame.time.get_ticks() / 220) if ok else 0
            if ok:
                rpg.shine(screen, (cx, cy), 56, PINK)
            _heart(screen, (cx, cy), 34 + beat, PINK if ok else (70, 54, 50) if ok is None else (96, 90, 100), rpg.GOLD if ok else rpg.GOLD_DARK)
            if ok is False:
                pygame.draw.lines(screen, rpg.LEATHER_DARK, False, [(cx + 2, cy - 14), (cx - 7, cy - 2), (cx + 7, cy + 8), (cx - 2, cy + 26)], 4)
        sr = self.status_rect
        rpg.gilded_frame(screen, sr, GREEN)
        spot = pygame.Rect(sr.x + 18, sr.y + 18, 126, sr.h - 36)
        rpg.inset(screen, spot, fill=rpg.LEATHER_DARK, line=rpg.GOLD_DARK)
        egg = self._egg_pic(96, bool(self.dc.get("egg")))
        if self.dc.get("egg"):
            rpg.shine(screen, spot.center, 58, rpg.GOLD)
        if egg is not None:
            screen.blit(egg, egg.get_rect(center=spot.center))
        share = None
        if self.solo:
            line = (f"It has grown {breeding.solo_levels(self.story)} level(s). Taking it back costs "
                    f"${breeding.SOLO_FEE * (1 + breeding.solo_levels(self.story)):,}." if mons else
                    "Leave one Pokémon and it will grow while you travel.")
        elif self.dc["egg"]:
            line = "The couple found an Egg! Will you take it?"
        elif len(mons) == 2:
            line = ("The two get along very well! Travel on, and they may find an Egg." if ok else f"The two prefer to play apart. {why}")
            share = min(1.0, self.dc["steps"] / max(1, breeding.EGG_TRAVELS)) if ok else None
        else:
            line = "Leave two Pokémon that share an Egg Group (a male and a female), or one with Ditto."
        room = (self.btn_leave.rect.x if self.btn_leave.visible or self.btn_egg.visible else sr.right) - spot.right - 48
        y = rpg.wrapped(screen, line, f["label"], spot.right + 24, sr.y + 42, room, step=30, rows=3)
        if share is not None:
            rpg.meter(screen, pygame.Rect(spot.right + 26, y + 14, 420, 16), share, PINK)
            left = max(1, breeding.EGG_TRAVELS - self.dc["steps"])
            rpg.ink_text(screen, f"about {left} trip{'s' if left != 1 else ''} to go", f["caption"], spot.right + 466, y + 22, color=rpg.INK_DIM)
        arcade.message(screen, self.message, f, GREEN)
        self.game.ui_manager.draw(screen)

    def _egg_pic(self, size, found):
        """The Egg's own picture; its shape alone until one is found."""
        key = "_egg_on" if found else "_egg_off"
        if key not in self.__dict__:
            import os
            try:
                img = pygame.image.load(os.path.join(self.game.assets.assets_dir or "", "graphics", "sprites", "pokemon", "egg.png")).convert_alpha()
                img = img.subsurface(img.get_bounding_rect())
                k = size / max(img.get_size())
                img = pygame.transform.scale(img, (int(img.get_width() * k), int(img.get_height() * k)))
                if not found:
                    img.fill((70, 56, 48), special_flags=pygame.BLEND_RGB_MULT)
            except (pygame.error, FileNotFoundError):
                img = None
            setattr(self, key, img)
        return getattr(self, key)
