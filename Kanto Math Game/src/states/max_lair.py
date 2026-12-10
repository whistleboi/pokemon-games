"""The Max Lair's screens (Galar, 12-07): the desk, the rental pick, the den's path map with the partners' picks, the catch
and swap after each win, and the one you keep at the end. The run itself: src/world/max_lair.py."""
import pygame

from src.states.battle import WildBattleState, TrainerBattleState
from src.states.poffin import _MenuState, _button_row
from src.utils import Utils
from src.config import WHITE, GOLD, RED
from src.world import max_lair as ml

STORM = (26, 18, 44)
TYPE_COLORS = TrainerBattleState.TYPE_COLORS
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
        img = pygame.image.load(os.path.join(game.assets.assets_dir, "sprites", "max_lair", den["bg"])).convert()
        _DEN_PICS[key] = pygame.transform.smoothscale(img, (width, round(img.get_height() * width / img.get_width())))
    return _DEN_PICS[key]


def _walker(game, sheet, facing, step, height=46):
    """One walking frame of a 4 x 4 sheet (down, left, right, up), scaled to about height."""
    import os
    from src.states.overworld.dungeon import FACING_ROW
    key = ("walk", sheet, facing, step, height)
    if key not in _DEN_PICS:
        try:
            img = pygame.image.load(os.path.join(game.assets.assets_dir, "dungeon", "characters", sheet)).convert_alpha()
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
        self.say(self.intro + ["Welcome to the Max Lair!",
                               "Team up with three trainers, each with a rental Pokemon, and head down into the den.",
                               "Dynamax Pokemon wait along the paths, and something legendary at the bottom.",
                               "The storm down there is strong: four knockouts between the four of you and it's over.",
                               "Ready to go?"], self._desk_menu)

    def _desk_menu(self):
        self.dialogue_box.set_visibility(False)
        self.set_buttons(_button_row(self.game, [("START A RUN", self._seek, (120, 60, 190), None),
                                                 (f"DYNITE ORE ({ml._ore(self.game)})", self._trade, (90, 120, 160), None),
                                                 ("NOT NOW", self._decline, RED, None)], self.box_rect.top + 45, width=280))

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
        self.say(["Scientist: I know where some special Pokemon are. Which are you after?"], self._seek_menu)

    def _seek_menu(self):
        self.dialogue_box.set_visibility(False)
        specs = [(ml.name_of(self.game, {"id": pid}), (lambda pid=pid: self._begin(pid)), (150, 110, 30), None)
                 for pid in ml.saved(self.game)[-3:]]
        specs.append(("ANYTHING IS FINE", lambda: self._begin(), (90, 50, 150), None))
        self.set_buttons(_button_row(self.game, specs, self.box_rect.top + 45, width=280, per_row=4))

    def _decline(self):
        self.set_buttons([])
        self.game.change_state(self.previous_state)

    def _begin(self, target=None):
        self.run = ml.new_run(self.game, self.spot, target=target)
        self.mode = "rental"
        self._start_rental()

    def _start_rental(self):
        self.say(["Pick the Pokemon you'll take into the den."], self._rental_menu)

    def _rental_menu(self):
        self.dialogue_box.set_visibility(False)
        specs = [(ml.name_of(self.game, s), (lambda s=s: self._rent(s)), (70, 60, 140), None) for s in self.run["offer"]]
        self.set_buttons(_button_row(self.game, specs, self.box_rect.top + 45, width=300, per_row=3))

    def _rent(self, spec):
        mon = ml.choose_rental(self.game, self.run, spec)
        lines = [f"You rented {mon.display_name.upper()}!"]
        lines += [f"{n} joined with {m.display_name.upper()}!" for n, _s, m in self.run["partners"]]
        self.mode = "map"
        self.say(lines + ["Into the den!"], self._start_map)

    def _start_map(self):
        self.mode = "map"
        if not ml.options(self.run):
            return self._to_end()
        self.votes = ml.votes(self.game, self.run)
        self.say([line for _k, _j, line in self.votes] or ["Which way?"], self._map_menu)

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
        if n.get("extra") == "scientist":
            self.pending_rental = ml.offer_rental(self.game, self.run)
            if self.pending_rental:
                return self.say(["A scientist was waiting here.",
                                 f"Scientist: I have a spare rental - {ml.name_of(self.game, self.pending_rental)}. Want to trade?"],
                                self._scientist_menu)
        lines = ml.extra_lines(self.game, self.run, rc)
        self._then_battle(lines, rc)

    def _scientist_menu(self):
        self.dialogue_box.set_visibility(False)
        mine = self.run["rental"].display_name.upper()
        self.set_buttons(_button_row(self.game, [
            (f"TAKE {ml.name_of(self.game, self.pending_rental)}", self._scientist_yes, (90, 170, 230), None),
            (f"KEEP {mine}", self._scientist_no, (90, 90, 110), None)], self.box_rect.top + 45, width=360))

    def _scientist_yes(self):
        mon = ml.choose_rental(self.game, self.run, self.pending_rental)
        self._then_battle([f"You swapped to {mon.display_name.upper()}!"], tuple(self.run["at"]))

    def _scientist_no(self):
        self._then_battle(["Scientist: Suit yourself. Good luck down there!"], tuple(self.run["at"]))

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
        self.say(lines + [f"Swap your {self.run['rental'].display_name.upper()} for {mon.display_name.upper()}?"], self._swap_menu)

    def _swap_menu(self):
        self.dialogue_box.set_visibility(False)
        new, mine = self.caught_now.display_name.upper(), self.run["rental"].display_name.upper()
        self.set_buttons(_button_row(self.game, [(f"SWAP TO {new}", self._swap_yes, (120, 60, 190), None),
                                                 (f"KEEP {mine}", self._swap_no, (90, 90, 110), None)],
                                     self.box_rect.top + 45, width=360))

    def _swap_yes(self):
        ml.swap(self.run, self.caught_now)
        self.say([f"Go, {self.caught_now.display_name.upper()}!"], self._start_map)

    def _swap_no(self):
        line = ml.partner_takes(self.game, self.run, self.caught_now)
        self.say([line] if line else [f"You kept your {self.run['rental'].display_name.upper()}."], self._start_map)

    def _start_lost(self):
        lines = ["Everyone was blown out of the den by the storm!"]
        if self.run.get("remembered"):
            lines.append(f"Scientist: I've noted where {self.run['remembered']} was. I can send you back to it!")
        self.say(lines, self._to_end)

    def _to_end(self):
        self.mode = "end"
        caught = self.run["caught"]
        if not caught:
            return self._leave(["You didn't catch anything this time. Try again!"])
        self.say(["Choose one Pokemon you caught to take home."], self._end_menu)

    def _end_menu(self):
        self.dialogue_box.set_visibility(False)
        specs = [(m.display_name.upper() + (" *" if getattr(m, "is_shiny", False) else ""), (lambda m=m: self._keep(m)),
                  (150, 110, 30) if ml.is_legend_mon(m) else (90, 50, 150), None) for m in self.run["caught"]]
        self.set_buttons(_button_row(self.game, specs, self.box_rect.top + 40, width=300, height=54, per_row=4))

    def _keep(self, mon):
        self._leave([ml.keep(self.game, self.run, mon), "Thanks for exploring the Max Lair!"])

    def _leave(self, lines):
        self.set_buttons([])
        ml.leave(self.game, self.run, lines)

    # ------------------------------------------------------------ drawing
    def draw(self):
        screen = self.game.screen
        w, top = self.game.width, self.box_rect.top
        screen.fill(STORM)
        for k in range(0, top, 6):   # (the den's red-violet glow, deeper toward the bottom)
            pygame.draw.line(screen, (26 + k * 40 // top, 18 + k * 6 // top, 44 + k * 30 // top), (0, k), (w, k))
        f = self.game.assets.fonts
        if self.mode in ("desk",) or self.run is None:
            Utils.draw_text_outline(screen, "MAX LAIR", f["big"], GOLD, w // 2, 90)
            Utils.draw_text_outline(screen, "Dynamax Adventure", f["label"], WHITE, w // 2, 150)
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
            Utils.draw_textbox(screen, *self.box_rect)
        self.game.ui_manager.draw(screen)

    def _draw_rentals(self, screen):
        f = self.game.assets.fonts
        w = self.game.width
        Utils.draw_text_outline(screen, "CHOOSE A RENTAL", f["big"], GOLD, w // 2, 60)
        cw, gap = 360, 30
        x0 = w // 2 - (3 * cw + 2 * gap) // 2
        for i, spec in enumerate(self.run["offer"]):
            r = pygame.Rect(x0 + i * (cw + gap), 110, cw, self.box_rect.top - 130)
            pygame.draw.rect(screen, (40, 30, 70), r, border_radius=14)
            pygame.draw.rect(screen, (150, 110, 230), r, 3, border_radius=14)
            img = _icon(self.game, ml._raw(self.game, spec).get("id", spec["id"]), 120)
            if img is not None:
                screen.blit(img, img.get_rect(center=(r.centerx, r.y + 80)))
            Utils.draw_text_outline(screen, ml.name_of(self.game, spec), f["label"], WHITE, r.centerx, r.y + 160)
            self._draw_types(screen, ml.types(self.game, spec), r.centerx, r.y + 200)
            for k, m in enumerate(spec.get("moves") or []):
                Utils.draw_text_outline(screen, m.replace("-", " ").title(), f["caption"], (220, 210, 255),
                                        r.centerx, r.y + 240 + k * 30, thickness=2)

    def _draw_types(self, screen, kinds, cx, cy):
        f = self.game.assets.fonts["caption"]
        tw = 100
        x = cx - (len(kinds) * (tw + 8) - 8) // 2
        for t in kinds:
            box = pygame.Rect(x, cy - 13, tw, 26)
            pygame.draw.rect(screen, TYPE_COLORS.get(str(t).upper(), (120, 120, 120)), box, border_radius=8)
            Utils.draw_text_outline(screen, str(t).upper(), f, WHITE, box.centerx, box.centery, thickness=2)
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
                d = json.load(open(os.path.join(self.game.assets.assets_dir, "dungeon_sprites.json"), encoding="utf-8"))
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
            pygame.draw.rect(screen, (30, 24, 54), r, border_radius=10)
            pygame.draw.rect(screen, GOLD if k == 0 else (150, 110, 230), r, 2, border_radius=10)
            img = _icon(self.game, mon.id, 52)
            if img is not None:
                screen.blit(img, img.get_rect(center=(r.x + 34, r.centery)))
            Utils.draw_text_outline(screen, who, f["caption"], WHITE, r.x + 70, r.y + 4, thickness=2, align="left")
            Utils.draw_text_outline(screen, f"{mon.display_name.upper()} Lv{mon.level}", f["caption"], (220, 200, 255),
                                    r.x + 70, r.y + 24, thickness=2, align="left")
            share = max(0.0, min(1.0, mon.current_hp / max(1, mon.get_max_hp())))
            bar = pygame.Rect(r.x + 70, r.bottom - 12, 220, 6)
            pygame.draw.rect(screen, (60, 60, 70), bar)
            pygame.draw.rect(screen, (90, 210, 110) if share > 0.5 else (230, 200, 60) if share > 0.2 else (220, 70, 60),
                             (bar.x, bar.y, int(bar.w * share), bar.h))
        left = int(self.run["kos"]["left"])
        Utils.draw_text_outline(screen, f"STORM: {left} KO{'s' if left != 1 else ''} LEFT", f["label"], (230, 210, 255),
                                16, 16 + 4 * 76 + 20, thickness=2, align="left")
