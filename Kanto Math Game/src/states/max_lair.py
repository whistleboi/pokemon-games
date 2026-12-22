"""The Max Lair's screens (Galar, 12-07): the desk, the rental pick, the den's path map with the partners' picks, the catch
and swap after each win, and the one you keep at the end. The run itself: src/world/max_lair.py."""
import pygame

from src.states.battle import WildBattleState, TrainerBattleState
from src.states.poffin import _MenuState, _button_row
from src.utils import Utils
from src.config import WHITE, GOLD, RED
from src.world import max_lair as ml
from src.ui import rpg, theme

STORM = (26, 18, 44)
LAIR = (190, 60, 150)      # (the Royal look's accent here: the den's red-violet glow - batch 15)
TYPE_COLORS = TrainerBattleState.TYPE_COLORS
# Shield's own lines (bin/message/English: script/rigel2_sub_003 the desk, uketsuke_*; common/chika the run; 12-09 Jordan)
DESK_INTRO = [
    "Scientist: To take part in a Dynamax Adventure and explore the Max Lair here, you will need to use one of our rental Pokemon.",
    "Scientist: You and three other Trainers will work together as a group, coming to a consensus to decide which path to take.",
    "Scientist: Make your way in as far as you can, in the hopes of reaching the Legendary Pokemon that lurk in the furthest depths, Dynamaxed and waiting!",
    "Scientist: If you go on a Dynamax Adventure, I will provide you with Dynite Ore as a reward.",
    "Scientist: I'll also allow you to keep one - just one - of the Pokemon you catch along the way."]
DESK_ASK = "Scientist: Would you like to embark upon a Dynamax Adventure?"   # (uketsuke_01)
EXTRA_LABEL = {"berry": "BERRIES", "scientist": "SCIENTIST", "backpacker": "BACKPACKER"}
EXTRA_COLOR = {"berry": (220, 70, 110), "scientist": (90, 170, 230), "backpacker": (210, 160, 70)}


# The partners walk on Black 2's class sheets (README rule: basic classes borrow Unova's), the den painted as Shield's (12-09)
PARTNER_SHEETS = {"Hiker": "b2_c64.png", "Ace Trainer": "b2_c30.png", "Lass": "b2_c15.png", "Youngster": "b2_c12.png",
                  "Veteran": "b2_c25.png", "Swimmer": "b2_c22.png", "Scientist": "b2_c73.png", "Psychic": "b2_c183.png",
                  "Backpacker": "b2_c48.png", "Ranger": "b2_c36.png", "Skier": "b2_c22.png"}
WALK_MS = 1400            # (the group's walk from one spot to the next, along the painted path)
_DEN_PICS = {}


def _den_pic(game, den, width):
    key = (den["bg"], width)
    if key not in _DEN_PICS:
        import os
        img = pygame.image.load(os.path.join(game.assets.assets_dir, "graphics", "sprites", "max_lair", den["bg"])).convert()
        _DEN_PICS[key] = pygame.transform.smoothscale(img, (width, round(img.get_height() * width / img.get_width())))
    return _DEN_PICS[key]


def _walker(game, sheet, facing, step, height=46):
    """One walking frame of a 4 x 4 sheet (down, left, right, up), scaled to about height."""
    import os
    from src.states.overworld.dungeon import FACING_ROW
    key = ("walk", sheet, facing, step, height)
    if key not in _DEN_PICS:
        try:
            img = pygame.image.load(os.path.join(game.assets.assets_dir, "graphics", "dungeon", "characters", sheet)).convert_alpha()
        except (pygame.error, FileNotFoundError):
            _DEN_PICS[key] = None
            return None
        cw, ch = img.get_width() // 4, img.get_height() // 4
        cell = img.subsurface((step % 4 * cw, FACING_ROW.get(facing, 0) * ch, cw, ch))
        box = cell.get_bounding_rect()
        cell = cell.subsurface(box) if box.w and box.h else cell
        k = height / max(1, cell.get_height())
        _DEN_PICS[key] = pygame.transform.scale(cell, (max(1, round(cell.get_width() * k)), height))
    return _DEN_PICS[key]


def _cloud(size):
    """The Dynamax storm cloud a Pokemon waits in: soft pink-red puffs with sparks (the den picture Jordan sent, 12-09)."""
    key = ("cloud", size)
    if key not in _DEN_PICS:
        import random
        rng = random.Random(size)
        w, h = size * 2, int(size * 1.2)
        out = pygame.Surface((w, h), pygame.SRCALPHA)
        for _ in range(34):
            r = rng.randint(size // 4, size // 2)
            x, y = rng.randint(r, w - r), rng.randint(r, h - r)
            puff = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
            for k in range(r, 0, -2):
                pygame.draw.circle(puff, (255, 30, 110, int(90 * (1 - k / r)) + 10), (r, r), k)
            out.blit(puff, (x - r, y - r))
        for _ in range(28):
            pygame.draw.circle(out, (255, 200, 230, 220), (rng.randint(8, w - 8), rng.randint(8, h - 8)), 2)
        _DEN_PICS[key] = out
    return _DEN_PICS[key]


class LairBattleState(WildBattleState):
    """A Dynamax battle in the den: no running from it."""

    def handle_run(self):
        self.show_message("There's no way out of the storm!", callback=self.return_to_menu)


def _icon(game, pid, size, dark=False):
    from src.minigames.base import icon
    img = icon(game, pid, size)
    if img is not None and dark:
        img = img.copy()
        img.fill((120, 95, 170, 255), special_flags=pygame.BLEND_RGBA_MIN)
    return img


class LairState(_MenuState):
    """One screen of a run, by mode: desk, rental, map, scientist, won, lost, end."""

    def __init__(self, game, run, mode, back=None, spot=None, intro=None):
        super().__init__(game, back)
        self.run, self.mode, self.spot, self.intro = run, mode, spot, intro or []
        self.pending_rental = None   # (a scientist's offer)
        self.caught_now = None
        self.said = []

    # ------------------------------------------------------------ flow
    def start(self):
        self.game.ui_manager.add_element(self.dialogue_box)
        getattr(self, "_start_" + self.mode)()

    def _start_desk(self):
        if self.__dict__.get("_welcomed"):
            return self._desk_menu()
        self._welcomed = True
        self.say(self.intro + DESK_INTRO + [DESK_ASK], self._desk_menu)

    def _desk_menu(self):
        self.dialogue_box.set_visibility(False)
        self.set_buttons(_button_row(self.game, [("YES, PLEASE!", self._seek, (120, 60, 190), None),
                                                 ("HOW DOES THIS WORK AGAIN?", self._explain, (90, 90, 150), None),
                                                 (f"DYNITE ORE ({ml._ore(self.game)})", self._trade, (90, 120, 160), None),
                                                 ("NO, THANKS", self._decline, RED, None)], self.box_rect.top + 45, width=280,
                                     per_row=4))

    def _explain(self):
        self.set_buttons([])
        self.say(DESK_INTRO + [DESK_ASK], self._desk_menu)

    def _trade(self):
        from src.states.systems.pick_list import PickListState
        from src.pokemon import forms
        self.set_buttons([])
        choices = [(f"{forms.item_label(i).upper()} - {c} ore", (i, c)) for i, c in ml.TRADES]

        def done(pick):
            self.game.change_state(self)
            if pick:
                self.say([ml.buy(self.game, *pick)], self._desk_menu)
        self.game.change_state(PickListState(self.game, self, f"DYNITE ORE: {ml._ore(self.game)}", choices, done))

    def _seek(self):
        """A legend the scientist remembers (reached and lost, or Peonia's tip): go straight for it, or anything."""
        known = ml.saved(self.game)[-3:]
        if not known:
            return self._begin()
        self.say(["Scientist: According to my notes, it seems you might know how to find certain special Pokemon.",
                  "Scientist: Which Pokemon would you like to set out to find today?"], self._seek_menu)   # (adventure_01)

    def _seek_menu(self):
        self.dialogue_box.set_visibility(False)
        specs = [(ml.name_of(self.game, {"id": pid}), (lambda pid=pid: self._begin(pid)), (150, 110, 30), None)
                 for pid in ml.saved(self.game)[-3:]]
        specs.append(("ANYTHING IS FINE", lambda: self._begin(), (90, 50, 150), None))   # (adventure_sel02)
        self.set_buttons(_button_row(self.game, specs, self.box_rect.top + 45, width=280, per_row=4))

    def _decline(self):
        self.set_buttons([])
        self.game.change_state(self.previous_state)

    def _begin(self, target=None):
        self.run = ml.new_run(self.game, self.spot, target=target)
        self.mode = "rental"
        self._start_rental()

    def _start_rental(self):
        self.say(["You can borrow one Pokemon to take with you on your adventure."], self._rental_menu)   # (rental_00)

    def _rental_menu(self):
        self.dialogue_box.set_visibility(False)
        specs = [(ml.name_of(self.game, s), (lambda s=s: self._rent(s)), (70, 60, 140), None) for s in self.run["offer"]]
        self.set_buttons(_button_row(self.game, specs, self.box_rect.top + 45, width=300, per_row=3))

    def _rent(self, spec):
        ml.choose_rental(self.game, self.run, spec)
        self.mode = "map"
        self.say(["Let's set out on an adventure!"], self._start_map)   # (rental_03)

    def _start_map(self):
        self.mode = "map"
        if not ml.options(self.run):
            return self._to_end()
        self.votes = ml.votes(self.game, self.run)   # (each helper's pick shows on the buttons, as their votes do in the game)
        lines = ["Which path would you like to take?"]   # (vote_01)
        if self.run.get("at") is None:   # (vote_00: the legend's type, felt from the start)
            kinds = ml.types(self.game, self.run["rows"][-1][0]["spec"])
            if kinds:
                lines.insert(0, f"There's a strong {str(kinds[0]).title()}-type reaction coming from within the den!")
        self.say(lines, self._map_menu)

    def _map_menu(self):
        self.dialogue_box.set_visibility(False)
        opts = ml.options(self.run)
        specs = []
        for j, rc in enumerate(opts):
            n = ml.node(self.run, rc)
            kind = "/".join(ml.types(self.game, n["spec"])) or "???"
            who = [self.run["partners"][k][0].split()[-1] for k, jj, _l in self.votes if jj == j]
            label = ("LEGEND: " if n.get("legend") else "") + kind + (f" ({', '.join(who)})" if who else "")
            specs.append((label, (lambda rc=rc: self._go(rc)), (90, 50, 150) if not n.get("legend") else (150, 110, 30), None))
        self.set_buttons(_button_row(self.game, specs, self.box_rect.top + 45, width=380, per_row=3))

    def _go(self, rc):
        den = self._den()
        if den is not None and not getattr(self.game, "quick_scenes", False):   # (the group walks there along the painted path)
            was = ml.node(self.run, self.run["at"]).get("spot") if self.run.get("at") else 0
            pts = ml.path_to(den, was, ml.node(self.run, rc).get("spot"))
            if pts:
                self.walk = {"pts": pts, "t0": pygame.time.get_ticks()}
        ml.node(self.run, rc)["extra"] = ml.extra(self.run, rc)   # (what waits on the path there, before the group moves)
        self.run["at"] = list(rc)
        n = ml.node(self.run, rc)
        agreed = ["Everyone talked it out, and the group decided to take this path!"]   # (vote_02)
        if n.get("extra") == "scientist":   # (tradeevent_01..03)
            self.pending_rental = ml.offer_rental(self.game, self.run)
            if self.pending_rental:
                return self.say(agreed + ["You encountered a scientist!",
                                          "Scientist: Is your Pokemon feeling a bit worn out from your adventure?",
                                          "Scientist: I have a rental Pokemon here that I could swap with someone. I only have one, though.",
                                          "Scientist: Are you interested in swapping your current Pokemon for another rental Pokemon?"],
                                self._scientist_menu)
        lines = ml.extra_lines(self.game, self.run, rc)
        if n.get("extra") == "backpacker":
            self.pending_items = ml.backpacker_items(self.run)
            return self.say(agreed + lines, self._backpacker_menu)
        self._then_battle(agreed + lines, rc)

    def _backpacker_menu(self):
        from src.pokemon import forms
        self.dialogue_box.set_visibility(False)
        specs = [(forms.item_label(i).upper(), (lambda i=i: self._backpacker_take(i)), (210, 160, 70), None) for i in self.pending_items]
        specs.append(("NOTHING", self._backpacker_none, (90, 90, 110), None))
        self.set_buttons(_button_row(self.game, specs, self.box_rect.top + 40, width=280, height=54, per_row=3))

    def _backpacker_take(self, item):
        self._then_battle(ml.give_item(self.run, item), tuple(self.run["at"]))

    def _backpacker_none(self):   # (itemevent_06)
        self._then_battle(["Backpacker: Oh, you don't need anything? Well, good luck with what you've got, then."],
                          tuple(self.run["at"]))

    def _scientist_menu(self):
        self.dialogue_box.set_visibility(False)
        mine = self.run["rental"].display_name.upper()
        self.set_buttons(_button_row(self.game, [
            (f"TAKE {ml.name_of(self.game, self.pending_rental)}", self._scientist_yes, (90, 170, 230), None),
            (f"KEEP {mine}", self._scientist_no, (90, 90, 110), None)], self.box_rect.top + 45, width=360))

    def _scientist_yes(self):
        mon = ml.choose_rental(self.game, self.run, self.pending_rental)   # (tradeevent_04..05)
        self._then_battle([f"Scientist: In that case... {self.game.player_name}! I guess I'll let you borrow my "
                           f"{mon.display_name.upper()} this time!", "Scientist: Keep your chins up, and keep on adventuring!"],
                          tuple(self.run["at"]))

    def _scientist_no(self):   # (tradeevent_06)
        self._then_battle(["Scientist: No one's interested? Then carry on with what you've got, I guess!"], tuple(self.run["at"]))

    def _then_battle(self, lines, rc):
        n = ml.node(self.run, rc)
        meet = (["The storm grows wild... a legendary Pokemon is waiting!"] if n.get("legend")
                else ["A Dynamax Pokemon is blocking the way!"])
        self.say(list(lines) + meet, lambda: self._battle(rc))

    def _battle(self, rc):
        self.set_buttons([])
        b = ml.start_battle(self.game, self.run, rc)
        self.game.change_state(b)

    # ------------------------------------------------------------ after a battle
    def _start_won(self):
        rc = tuple(self.run["at"])
        mon = self.caught_now = ml.catch(self.game, self.run, rc)
        lines = ["You threw a Poke Ball...", f"Gotcha! {mon.display_name.upper()} was caught!"]
        if getattr(mon, "is_shiny", False):
            lines.insert(1, "It's shiny!")
        if ml.is_legend(self.run, rc):
            return self.say(lines + ["You made it through the den!"], self._to_end)
        self.say(lines + [f"Would you like to take the {mon.display_name.upper()} you caught along with you?"], self._swap_menu)   # (pokeget_01)

    def _swap_menu(self):
        self.dialogue_box.set_visibility(False)
        new, mine = self.caught_now.display_name.upper(), self.run["rental"].display_name.upper()
        self.set_buttons(_button_row(self.game, [(f"I WANT TO SWAP POKEMON! ({new})", self._swap_yes, (120, 60, 190), None),
                                                 (f"I'M GOOD WITHOUT IT ({mine})", self._swap_no, (90, 90, 110), None)],
                                     self.box_rect.top + 45, width=360))

    def _swap_yes(self):
        ml.swap(self.run, self.caught_now)
        self.say([f"{self.game.player_name} decided to take the newly caught {self.caught_now.display_name.upper()} with them!"],
                 self._start_map)   # (pokeget_02)

    def _swap_no(self):
        line = ml.partner_takes(self.game, self.run, self.caught_now)
        self.say([line] if line else ["You all decided to keep pressing forward with your current Pokemon!"], self._start_map)   # (pokeget_03)

    def _start_lost(self):
        lines = ["Scientist: Welcome back."]   # (the battle said "<you> was blown out of the den!", RAID_Boss_17; end_11)
        if self.run.get("remembered"):   # (RAID_Boss_18; uketsuke_end_02, end_11 / end_12)
            name = self.run["remembered"]
            lines = [f"{name} disappeared somewhere into the den..."] + lines + [
                      "Scientist: Well done facing such a tough opponent! Victory seemed so close - I could almost taste it!",
                      f"Scientist: I'll keep a record of where you found {name} this time.",
                      "Scientist: Roger that! I'll write it down for you."]
        self.say(lines, self._to_end)

    def _to_end(self):
        self.mode = "end"
        caught = self.run["caught"]
        if not caught:
            return self._leave(["You returned the Pokemon you'd rented to the scientist.",   # (result_08; uketsuke_end_10)
                                "Scientist: Oh, that's a bit of a letdown, isn't it? I hope you'll come and give it another go soon!"])
        self.say(["Choose the one Pokemon you'd like to keep!"], self._end_menu)   # (result_01)

    def _end_menu(self):
        self.dialogue_box.set_visibility(False)
        specs = [(m.display_name.upper() + (" *" if getattr(m, "is_shiny", False) else ""), (lambda m=m: self._keep(m)),
                  (150, 110, 30) if ml.is_legend_mon(m) else (90, 50, 150), None) for m in self.run["caught"]]
        self.set_buttons(_button_row(self.game, specs, self.box_rect.top + 40, width=300, height=54, per_row=4))

    def _keep(self, mon):
        bye = ("Scientist: Well done defeating that tough opponent! I hope we'll see you again soon." if self.run.get("won_legend")
               else "Scientist: I look forward to working with you again soon!")   # (uketsuke_end_01 / end_08)
        self._leave([ml.keep(self.game, self.run, mon),
                     "You handed over the Pokemon you'd rented and the Pokemon you didn't select to the scientist.", bye])   # (result_07)

    def _leave(self, lines):
        self.set_buttons([])
        ml.leave(self.game, self.run, lines)

    # ------------------------------------------------------------ drawing
    def draw(self):
        screen = self.game.screen
        w, top = self.game.width, self.box_rect.top
        screen.fill(STORM)
        f = self.game.assets.fonts
        if self.mode in ("desk", "rental") or self.run is None:   # (the desk and the pick: Shield's own den painting behind, dimmed)
            dens = ml.dens(self.game)
            if dens:
                den = dens[(self.run or {}).get("den") or 0] if self.run and (self.run.get("den") or 0) < len(dens) else dens[0]
                pic = _den_pic(self.game, den, w)
                screen.blit(pic, (0, 0), (0, max(0, pic.get_height() - top) // 2, w, top))
            dim = pygame.Surface((w, top), pygame.SRCALPHA)
            dim.fill((20, 8, 26, 150))
            screen.blit(dim, (0, 0))
        else:
            for k in range(0, top, 6):   # (the den's red-violet glow, deeper toward the bottom)
                pygame.draw.line(screen, (26 + k * 40 // top, 18 + k * 6 // top, 44 + k * 30 // top), (0, k), (w, k))
        if self.mode in ("desk",) or self.run is None:
            rpg.ribbon(screen, w // 2, 14, "MAX LAIR", f["button"], LAIR, min_w=380)
            plate = pygame.Rect(w // 2 - 300, 100, 600, 110)
            rpg.gilded_frame(screen, plate, LAIR, radius=14)
            rpg.gold_text(screen, "Dynamax Adventure", f["s_med"], plate.centerx, plate.y + 40, align="center", color=rpg.GOLD_LIGHT)
            rpg.ink_text(screen, "Four Trainers, one den, a Legendary at the bottom", f["caption"], plate.centerx, plate.y + 78,
                         align="center", color=rpg.INK_DIM)
        elif self.mode == "rental":
            self._draw_rentals(screen)
        else:
            den = self._den()
            if den is not None:
                self._draw_den(screen, den)
            else:
                self._draw_map(screen)
            self._draw_side(screen)
        if not self.dialogue_box.visible:
            rpg.text_box(screen, self.box_rect, LAIR)
        self.game.ui_manager.draw(screen)

    def _draw_rentals(self, screen):
        f = self.game.assets.fonts
        w = self.game.width
        rpg.ribbon(screen, w // 2, 14, "CHOOSE A RENTAL", f["button"], LAIR, min_w=420)
        cw, gap = 360, 30
        x0 = w // 2 - (3 * cw + 2 * gap) // 2
        for i, spec in enumerate(self.run["offer"]):
            r = pygame.Rect(x0 + i * (cw + gap), 92, cw, self.box_rect.top - 108)
            kinds = ml.types(self.game, spec)
            col = TYPE_COLORS.get(str(kinds[0]).upper(), (120, 120, 120)) if kinds else LAIR
            rpg.gilded_frame(screen, r, col, fill=theme.mix(col, rpg.LEATHER, 0.78))
            spot = pygame.Rect(r.x + 24, r.y + 22, r.w - 48, 130)
            rpg.stage(screen, spot, col)
            img = _icon(self.game, ml._raw(self.game, spec).get("id", spec["id"]), 120)
            if img is not None:
                screen.blit(img, img.get_rect(center=spot.center))
            rpg.gold_text(screen, ml.name_of(self.game, spec), f["label"], r.centerx, spot.bottom + 26, align="center", color=rpg.GOLD_LIGHT)
            self._draw_types(screen, kinds, r.centerx, spot.bottom + 62)
            rpg.divider(screen, r.x + 30, spot.bottom + 88, r.w - 60, gem=col)
            for k, m in enumerate(spec.get("moves") or []):
                rpg.ink_text(screen, m.replace("-", " ").title(), f["caption"], r.centerx, spot.bottom + 112 + k * 28, align="center")

    def _draw_types(self, screen, kinds, cx, cy):
        f = self.game.assets.fonts["caption"]
        tw = 100
        x = cx - (len(kinds) * (tw + 8) - 8) // 2
        for t in kinds:
            theme.type_tag(screen, str(t).upper(), TYPE_COLORS.get(str(t).upper(), (120, 120, 120)), f, x, cy - 12, h=24)
            x += tw + 8

    # ------------------------------------------------------------ the den, as Shield paints it (12-09)
    def _den(self):
        k = self.run.get("den") if self.run else None
        dens = ml.dens(self.game)
        return dens[k] if k is not None and k < len(dens) else None

    def _group_at(self, den):
        """Where the group stands on the painting, and which way it faces: mid-walk, or at its spot."""
        walk = getattr(self, "walk", None)
        if walk:
            pts = walk["pts"]
            t = (pygame.time.get_ticks() - walk["t0"]) / WALK_MS
            if t < 1:
                legs = [((a[0], a[1]), (b[0], b[1])) for a, b in zip(pts, pts[1:])]
                total = sum(((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2) ** 0.5 for a, b in legs) or 1
                d = t * total
                for a, b in legs:
                    seg = ((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2) ** 0.5
                    if d <= seg:
                        f = d / max(1, seg)
                        face = (0, -1) if abs(b[1] - a[1]) >= abs(b[0] - a[0]) else ((1, 0) if b[0] > a[0] else (-1, 0))
                        return (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f), face, True
                    d -= seg
            self.walk = None
        spot = ml.node(self.run, self.run["at"]).get("spot") if self.run.get("at") else 0
        return tuple(den["spots"][str(spot)]["at"]), (0, -1), False

    def _draw_events(self, screen, den, at):
        """The run's layout's events on the paths' bends ahead (Shield's: Berries, a backpacker, a scientist), each a
        coloured marker with its letter; gone once the group has passed the spot that path leads to."""
        run, f = self.run, self.game.assets.fonts
        sp = den["spots"]
        row_of = {n.get("spot"): (r, n) for r, row in enumerate(run["rows"]) for n in row}
        here = run["at"][0] if run.get("at") else -1

        def lead(k):   # (the spot a bend's path ends at)
            while sp[str(k)]["kind"] in ml.WALKED and sp[str(k)]["next"]:
                k = sp[str(k)]["next"][0]
            return k
        for k, kind in (run.get("events") or {}).items():
            r, n = row_of.get(lead(int(k)), (None, None))
            if n is None or n["done"] or r <= here or kind not in EXTRA_COLOR:
                continue
            x, y = at(k)
            pygame.draw.circle(screen, (30, 10, 30), (x, y), 17)
            pygame.draw.circle(screen, EXTRA_COLOR[kind], (x, y), 14)
            pygame.draw.circle(screen, WHITE, (x, y), 14, 2)
            Utils.draw_text_outline(screen, EXTRA_LABEL[kind][0], f["caption"], WHITE, x, y, thickness=2)

    def _draw_den(self, screen, den):
        run, f = self.run, self.game.assets.fonts
        view = pygame.Rect(340, 0, self.game.width - 340, self.box_rect.top)
        pic = _den_pic(self.game, den, view.w)
        k = view.w / den["size"][0]
        (gx, gy), face, moving = self._group_at(den)
        want = max(0, min(pic.get_height() - view.h, gy * k - view.h * 0.6))   # (the group a little below the middle)
        cam = getattr(self, "cam", None)
        self.cam = want if cam is None else cam + (want - cam) * 0.15
        screen.blit(pic, view.topleft, (0, int(self.cam), view.w, view.h))
        clip = screen.get_clip()
        screen.set_clip(view)

        def at(spot):
            x, y = den["spots"][str(spot)]["at"]
            return int(view.x + x * k), int(view.y + y * k - self.cam)

        opts = set(ml.options(run)) if self.mode == "map" else set()
        pulse = (pygame.time.get_ticks() // 300) % 2
        self._draw_events(screen, den, at)
        for r, row in enumerate(run["rows"]):
            for c, n in enumerate(row):
                if n.get("spot") is None:
                    continue
                x, y = at(n["spot"])
                big = n.get("legend")
                if n["done"]:
                    pygame.draw.circle(screen, (90, 60, 110), (x, y), 10, 3)
                    continue
                cl = _cloud(130 if big else 96)
                screen.blit(cl, cl.get_rect(center=(x, y)))
                img = _icon(self.game, ml._raw(self.game, n["spec"]).get("id", n["spec"]["id"]), 120 if big else 86)
                if img is not None:
                    img = img.copy()
                    img.fill((40, 14, 40, 255), special_flags=pygame.BLEND_RGBA_MIN)   # (a silhouette: you see the shape, not who)
                    screen.blit(img, img.get_rect(center=(x, y - 4)))
                kinds = ml.types(self.game, n["spec"])
                tx = x - (len(kinds) * 84 - 4) // 2
                for t in kinds:
                    box = pygame.Rect(tx, y + (56 if big else 42), 80, 22)
                    pygame.draw.rect(screen, TYPE_COLORS.get(str(t).upper(), (120, 120, 120)), box, border_radius=7)
                    Utils.draw_text_outline(screen, str(t).upper(), f["caption"], WHITE, box.centerx, box.centery, thickness=2)
                    tx += 84
                if (r, c) in opts:
                    pygame.draw.circle(screen, GOLD, (x, y), (84 if big else 64) + pulse * 3, 3)
                extra = n.get("extra") if not run.get("events") else None   # (a den's events sit on its paths)
                if extra:
                    b = pygame.Rect(0, 0, 26, 26)
                    b.center = (x + 58, y - 40)
                    pygame.draw.rect(screen, EXTRA_COLOR[extra], b, border_radius=13)
                    Utils.draw_text_outline(screen, EXTRA_LABEL[extra][0], f["caption"], WHITE, b.centerx, b.centery, thickness=2)
        # the group: you in front, the three partners round you (the den picture's huddle)
        sx, sy = int(view.x + gx * k), int(view.y + gy * k - self.cam)
        step = (pygame.time.get_ticks() // 150) % 4 if moving else 0
        player = self._player_sheet()
        sheets = [PARTNER_SHEETS.get(" ".join(n.split()[:-1]), "b2_c19.png") for n, _s, _m in run["partners"]]
        for (dx, dy), sh in zip(((-30, -18), (30, -18), (0, -40)), sheets):
            img = _walker(self.game, sh, face, step)
            if img is not None:
                screen.blit(img, img.get_rect(midbottom=(sx + dx, sy + dy)))
        img = _walker(self.game, player, face, step) if player else None
        if img is not None:
            screen.blit(img, img.get_rect(midbottom=(sx, sy)))
        screen.set_clip(clip)
        x = 16   # (the key under the team panel, off the painting)
        for j, (key, label) in enumerate(EXTRA_LABEL.items()):
            b = pygame.Rect(x, 16 + 4 * 76 + 70 + j * 30, 22, 22)
            pygame.draw.rect(screen, EXTRA_COLOR[key], b, border_radius=11)
            Utils.draw_text_outline(screen, label.title(), f["caption"], WHITE, x + 32, b.y - 2, thickness=2, align="left")

    def _player_sheet(self):
        import json, os
        who = str(getattr(self.game, "player_character", "") or "").lower()
        if ("player", who) not in _DEN_PICS:
            try:
                d = json.load(open(os.path.join(self.game.assets.assets_dir, "data", "dungeon_sprites.json"), encoding="utf-8"))
                _DEN_PICS[("player", who)] = (d.get("players") or {}).get(who)
            except (OSError, ValueError):
                _DEN_PICS[("player", who)] = None
        return _DEN_PICS[("player", who)] or "b2_nate.png"

    def _spots(self):
        """Where each spot is drawn: {(row, col) or "start": (x, y)}; the start at the bottom, the legend at the top."""
        w, top = self.game.width, self.box_rect.top
        mid = 340 + (w - 340) // 2   # (the map to the right of the team panel)
        rows = self.run["rows"]
        levels = len(rows) + 1
        out = {"start": (mid, top - 40)}
        for r, row in enumerate(rows):
            y = top - 40 - (r + 1) * (top - 120) // levels
            span = 230
            for c in range(len(row)):
                out[(r, c)] = (mid + int((c - (len(row) - 1) / 2) * span), y)
        return out

    def _draw_map(self, screen):
        run, f = self.run, self.game.assets.fonts
        at = tuple(run["at"]) if run.get("at") else "start"
        spots = self._spots()
        opts = set(ml.options(run)) if self.mode == "map" else set()
        for c in range(len(run["rows"][0])):   # (the paths)
            pygame.draw.line(screen, (110, 80, 160), spots["start"], spots[(0, c)], 4)
        for r, row in enumerate(run["rows"][:-1]):
            for c, n in enumerate(row):
                for nx in n["next"]:
                    pygame.draw.line(screen, (110, 80, 160), spots[(r, c)], spots[(r + 1, nx)], 4)
        pygame.draw.circle(screen, (60, 40, 90), spots["start"], 18)
        pygame.draw.circle(screen, GOLD if at == "start" else (150, 120, 200), spots["start"], 18, 3)
        for r, row in enumerate(run["rows"]):
            for c, n in enumerate(row):
                x, y = spots[(r, c)]
                rad = 38 if n.get("legend") else 30
                kinds = ml.types(self.game, n["spec"])
                ring = TYPE_COLORS.get(str(kinds[0]).upper(), (120, 120, 120)) if kinds else (120, 120, 120)
                pygame.draw.circle(screen, (44, 30, 70), (x, y), rad)
                pygame.draw.circle(screen, ring, (x, y), rad, 5)
                if (r, c) in opts:
                    pygame.draw.circle(screen, GOLD, (x, y), rad + 6, 3)
                if (r, c) == at:
                    pygame.draw.circle(screen, WHITE, (x, y), rad + 6, 3)
                img = _icon(self.game, ml._raw(self.game, n["spec"]).get("id", n["spec"]["id"]), rad * 2 - 12, dark=not n["done"])
                if img is not None:
                    screen.blit(img, img.get_rect(center=(x, y)))
                if n["done"]:
                    pygame.draw.line(screen, (230, 60, 60), (x - 18, y - 18), (x + 18, y + 18), 4)
                    pygame.draw.line(screen, (230, 60, 60), (x + 18, y - 18), (x - 18, y + 18), 4)
                label = "/".join(t[:3] for t in kinds)
                Utils.draw_text_outline(screen, label, f["caption"], WHITE, x, y + rad + 11, thickness=2)
                extra = n.get("extra")
                if extra:
                    b = pygame.Rect(0, 0, 26, 26)
                    b.center = (x + rad - 4, y - rad + 4)
                    pygame.draw.rect(screen, EXTRA_COLOR[extra], b, border_radius=13)
                    Utils.draw_text_outline(screen, EXTRA_LABEL[extra][0], f["caption"], WHITE, b.centerx, b.centery, thickness=2)
        x = self.game.width - 190
        for k, (key, label) in enumerate(EXTRA_LABEL.items()):
            b = pygame.Rect(x, 16 + k * 30, 22, 22)
            pygame.draw.rect(screen, EXTRA_COLOR[key], b, border_radius=11)
            Utils.draw_text_outline(screen, label.title(), f["caption"], WHITE, x + 32, b.y - 2, thickness=2, align="left")

    def _draw_side(self, screen):
        """Your rental, the partners and the knockouts left."""
        f = self.game.assets.fonts
        team = [("You", self.run["rental"])] + [(n, m) for n, _s, m in self.run["partners"]]
        for k, (who, mon) in enumerate(team):
            if mon is None:
                continue
            r = pygame.Rect(16, 16 + k * 76, 310, 68)
            rpg.gilded_frame(screen, r, rpg.GOLD if k == 0 else LAIR, fill=theme.mix(LAIR, rpg.LEATHER, 0.8 if k else 0.62),
                             gems=False, radius=8, shadow=False)
            img = _icon(self.game, mon.id, 52)
            if img is not None:
                screen.blit(img, img.get_rect(center=(r.x + 36, r.centery)))
            rpg.ink_text(screen, who, f["caption"], r.x + 70, r.y + 17, color=rpg.GOLD_LIGHT if k == 0 else rpg.INK_DIM)
            rpg.ink_text(screen, f"{mon.display_name.title()}  Lv {mon.level}", f["caption"], r.x + 70, r.y + 37)
            share = max(0.0, min(1.0, mon.current_hp / max(1, mon.get_max_hp())))
            rpg.meter(screen, pygame.Rect(r.x + 70, r.bottom - 17, 222, 8), share,
                      (90, 210, 110) if share > 0.5 else (230, 200, 60) if share > 0.2 else (220, 70, 60))
        left = int(self.run["kos"]["left"])
        storm = pygame.Rect(16, 16 + 4 * 76, 310, 44)
        rpg.gilded_frame(screen, storm, LAIR, fill=rpg.LEATHER_DARK, gems=False, radius=8, shadow=False)
        rpg.gold_text(screen, f"Storm: {left} KO{'s' if left != 1 else ''} left", f["label"], storm.centerx, storm.centery,
                      align="center", color=(236, 200, 255))
