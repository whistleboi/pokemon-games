"""Battle styles on the walked maps (Jordan, 11-07): Options > BATTLE STYLE: CLASSIC or OVERWORLD.

Every battle is the same turn-based battle with a math question each turn; the style only changes how a
trainer battle looks. OVERWORLD: the trainer's lines come in the map's text box, then the battle is drawn
right on the map (the trainer's Pokemon in front of it, yours beside it, each one's move played on the map).
Its look (Jordan 11-29, his GIF): HP banners across the top corners, the battle's boxes floating see-through over
the map, every button an arrow-ended card, the FIGHT menu's moves four in a row (OverworldView.banner, theme.FLOAT,
MapMoveCard). If the battle needs more room, everyone is set there behind the battle's intro and back after; no walk. A wild Pokemon met on a walked map is fought there in OVERWORLD style too (dungeon._battle_wild); a wild double
(dark grass, a partner) or a horde uses the classic screen.

Also on the map (either style): MEGA, when the Pokemon following you can Mega Evolve (as in Legends: Z-A).
It stays a Mega for a minute of walking (src/pokemon/mega_clock.py; the minute waits during battles) and
goes into battles that way. POKEMON (or Tab): your party in a list above the button; tap one to have it
follow you, right-click it (or tap its potion) to heal it with your strongest potion (a Revive if it's
fainted)."""
import contextlib

import pygame

from src.config import FPS
from src.pokemon import forms, mega_clock
from src.ui import theme

TYPE_COLOR = {"NORMAL": (168, 168, 120), "FIRE": (240, 128, 48), "WATER": (104, 144, 240), "GRASS": (120, 200, 80),
              "ELECTRIC": (248, 208, 48), "ICE": (152, 216, 216), "FIGHTING": (192, 48, 40), "POISON": (160, 64, 160),
              "GROUND": (224, 192, 104), "FLYING": (168, 144, 240), "PSYCHIC": (248, 88, 136), "BUG": (168, 184, 32),
              "ROCK": (184, 160, 56), "GHOST": (112, 88, 152), "DRAGON": (112, 56, 248), "DARK": (112, 88, 72),
              "STEEL": (184, 184, 208), "FAIRY": (238, 153, 172)}


class OverworldBattles:
    # ---------------------------------------------------------------- the style
    def _ow_on(self):
        story = self.game.story_manager
        return getattr(story, "battle_style", "") == "OVERWORLD" and not getattr(self, "contest", None)

    def _capture_state(self, fn):
        """Run fn and catch the screen it would change to (the battle), without changing to it."""
        caught = []
        orig = self.game.change_state
        self.game.change_state = lambda state, *a, **k: caught.append(state)
        try:
            with self._ui_kept():
                fn()
        finally:
            self.game.change_state = orig
        return caught[-1] if caught else None

    def _ui_kept(self):
        """While the battle is made: the buttons it adds don't stay on the map's screen (it adds them again
        when it starts)."""
        ui = self.game.ui_manager

        @contextlib.contextmanager
        def kept():
            before = list(ui.elements)
            try:
                yield
            finally:
                ui.elements[:] = [e for e in ui.elements if e in before]
        return kept()

    def _ow_trainer(self, mover):
        """The route's own trainer battle (made as the classic one is), its intro lines in the map's text
        box, then the battle, drawn on the map."""
        from src.states.battle import TrainerBattleState, TrainerIntroState
        self.pending = ("trainer", mover)
        self.mode = "MAP"
        self.rounds_completed += 1
        state = self._capture_state(lambda: self.trigger_trainer_battle(specific_index=mover.payload[0]))
        battle = state.next_state if isinstance(state, TrainerIntroState) else state
        if not isinstance(battle, TrainerBattleState):  # (anything else: as it would have gone)
            if state is not None:
                self.game.change_state(state)
            return
        lines = list(getattr(state.dialogue_box, "text_lines", []) or []) if isinstance(state, TrainerIntroState) else []
        name = getattr(battle, "trainer_name", "") or (mover.payload[1] or {}).get("name", "A trainer")
        lines = [f"{name}: {l}" if l and str(name).upper() not in str(l).upper() and ":" not in str(l)[:24] else l
                 for l in lines]

        def start():
            battle.overworld = OverworldView(self, mover)
            self.game.change_state(battle)
        self.say(lines or [f"{name} wants to battle!"], then=start)

    # ---------------------------------------------------------------- where the battle stands (Jordan 11-24; no walk there, 11-29)
    # When the battle needs more room than where you met (OverworldView._plan), you and the foe are set there as it starts,
    # behind the battle's intro (src/vfx/transitions.py), and set back where you met after it (dungeon._back_from_battle).
    def _ow_put_back(self, home):
        """Back where you met: you, and the foe if it's still here (a trainer you lost to looks away, as before)."""
        self.run.player = self.anim_from = home["player"]
        self.anim = 0
        self.facing = home["facing"]
        m = home["mover"]
        if m in self.run.floor.movers:
            m.x, m.y = home["at"]
            hf = home["mover_facing"]
            m.facing = (-hf[0], -hf[1])   # (still here: a trainer you lost to, looking away so you can pass)
            mo = getattr(m, "motion", None)
            if mo is not None:
                mo.pos = mo.frm = home["at"]
                mo.path, mo.t = [], 1.0
                mo.facing = m.facing
        self.partner = self.partner_from = tuple(self.run.player)

    # ---------------------------------------------------------------- where everyone stands
    def _tile_rect(self, x, y):
        from src.states.overworld.dungeon import TILE
        ox, oy = self._origin()
        return pygame.Rect(ox + x * TILE, oy + y * TILE, TILE, TILE)

    def _throw_spot(self, mover):
        """The tile a trainer's Pokemon stands on: in front of it, toward you."""
        f = self.run.floor
        px, py = self.run.player
        near = [(mover.x + dx, mover.y + dy) for dx, dy in ((0, 1), (0, -1), (1, 0), (-1, 0))]
        near = [t for t in near if t != (px, py) and f.walkable(*t) and not f.occupied(*t)]
        return min(near, key=lambda t: abs(t[0] - px) + abs(t[1] - py)) if near else (mover.x, mover.y)

    def _partner_beside(self, at):
        """Your Pokemon steps up beside the foe's (you stand back)."""
        f = self.run.floor
        px, py = self.run.player
        ax, ay = at
        spots = [(ax + dx, ay + dy) for dx, dy in ((0, 1), (0, -1), (1, 0), (-1, 0))]
        spots = [s for s in spots if s != (px, py) and f.walkable(*s) and not f.occupied(*s)]
        if spots:
            self.partner = self.partner_from = min(spots, key=lambda s: abs(s[0] - px) + abs(s[1] - py))

    # ---------------------------------------------------------------- Mega Evolution on the map (Legends: Z-A)
    def _mega_rect(self):
        H = self.game.height
        return pygame.Rect(20, H - 74 - 136, 170, 60)   # (under it LET'S GO, then CAMERA)

    def _map_mega_button(self):
        """The map's MEGA button (rect, label, colour, action, enabled, small text), or None (no Key Stone, or
        the Pokemon following you has no Mega Stone)."""
        lead = self.lead()
        story = self.game.story_manager
        if not lead or lead.current_hp <= 0:
            return None
        m = mega_clock.state(self.game)
        r = self._mega_rect()
        if mega_clock.active(self.game):
            return (r, "MEGA", (200, 70, 160), self._map_mega, False, f"{(m['left'] + FPS - 1) // FPS}s left")
        form = forms.player_form(self.game.assets, lead, story.inventory, False, forms.place_of(story))
        if form is None:
            return None
        if mega_clock.cooling(self.game):
            return (r, "MEGA", (200, 70, 160), self._map_mega, False, f"ready in {(m['cool'] + FPS - 1) // FPS}s")
        return (r, "MEGA", (220, 80, 180), self._map_mega, True, "Mega Evolve")

    def _map_mega(self, form=None):
        lead = self.lead()
        if not lead or mega_clock.active(self.game) or mega_clock.cooling(self.game):
            return
        two = forms.player_forms(self.game.assets, lead, self.game.story_manager.inventory, False, forms.place_of(self.game.story_manager))
        if not two:
            return
        if form is None and len(two) > 1:   # (both its stones: which one? 12-12)
            from src.states.systems.pick_list import PickListState
            self.game.change_state(PickListState(self.game, self, "Which Mega Evolution?",
                                                 [(f["name"], f) for f in two], lambda f: self._map_mega(f) if f else None))
            return
        form = form or two[0]
        lines = mega_clock.start(self.game, lead, form)
        self.flash(lines[-1], 120)
        if lead.cry:
            lead.cry.play()

    # ---------------------------------------------------------------- the POKEMON button's party list
    qp_open = False
    HEALS = ("MAX_POTION", "HYPER_POTION", "SUPER_POTION", "POTION")  # (strongest first)
    REVIVES = ("MAX_REVIVE", "REVIVE")

    def _qp_button_rect(self):
        from src.states.overworld.dungeon import side_buttons
        return side_buttons(self.game)[3]  # (in the right band, beside the map)

    def _qp_rects(self):
        """A card a row, above the POKEMON button (the first at the top)."""
        b = self._qp_button_rect()
        n = len(self.game.story_manager.player_team)
        w, h, gap = 300, 56, 6
        x = b.x - 10 - w  # (beside the right band, its bottom by the screen's)
        y0 = min(b.y, self.game.height - 12 - n * h - (n - 1) * gap)
        return [pygame.Rect(x, y0 + k * (h + gap), w, h) for k in range(n)]

    def _qp_party_rect(self):
        """The list's top line: the full party screen."""
        rects = self._qp_rects()
        top = rects[0].y if rects else self._qp_button_rect().y
        x = rects[0].x if rects else self._qp_button_rect().x - 310
        return pygame.Rect(x, top - 44, 300, 36)

    @staticmethod
    def _qp_heal_rect(r):
        return pygame.Rect(r.right - 42, r.y + (r.h - 36) // 2, 36, 36)

    def _qp_best(self, p):
        """The item a quick heal would use on p (its strongest), or None."""
        inv = self.game.story_manager.inventory
        if p is None or getattr(p, "is_egg", False):
            return None
        if p.current_hp <= 0:
            return next((k for k in self.REVIVES if inv.get(k, 0) > 0), None)
        if p.current_hp >= p.get_max_hp():
            return None
        return next((k for k in self.HEALS if inv.get(k, 0) > 0), None)

    def _quick_heal(self, i):
        from src.pokemon import items as itemlib
        team = self.game.story_manager.player_team
        p = team[i] if i < len(team) else None
        if p is None or getattr(p, "is_egg", False):
            return
        item = self._qp_best(p)
        if item is None:
            name = p.display_name.upper()
            if p.current_hp <= 0:
                self.flash("No Revives in the Bag!", 60)
            elif p.current_hp >= p.get_max_hp():
                self.flash(f"{name}'s HP is full!", 60)
            else:
                self.flash("No potions in the Bag!", 60)
            return
        used, lines = itemlib.medicine_effect(item, p)
        if not used:
            return
        inv = self.game.story_manager.inventory
        inv[item] = inv.get(item, 0) - 1
        if inv[item] <= 0:
            inv.pop(item, None)
        if self.game.assets.heal_sfx:
            self.game.assets.heal_sfx.play()
        self.flash(f"{forms.item_label(item).upper()}: {lines[-1]}", 90)

    def _qp_pick(self, i):
        """Tap a Pokemon in the list: it follows you."""
        team = self.game.story_manager.player_team
        p = team[i] if i < len(team) else None
        if p is None or getattr(p, "is_egg", False) or p.current_hp <= 0:
            self.flash("That one can't walk with you right now.", 60)
            return
        if p is not self.lead():
            team[0], team[i] = team[i], team[0]
            self.flash(f"{p.display_name.upper()} is following you now!", 60)
            if p.cry:
                p.cry.play()
        self.qp_open = False

    def _qp_toggle(self):
        self.qp_open = not self.qp_open

    def _qp_event(self, e):
        """The POKEMON button's list. True if it used the event."""
        if self.dialogue_box.visible or self.mode != "MAP":
            return False
        if e.type == pygame.MOUSEBUTTONDOWN and e.button in (1, 3):
            if self._qp_button_rect().collidepoint(e.pos):
                if e.button == 1:
                    self._qp_toggle()
                return True
            if not self.qp_open:
                return False
            for i, r in enumerate(self._qp_rects()):
                if r.collidepoint(e.pos):
                    if e.button == 3 or self._qp_heal_rect(r).collidepoint(e.pos):
                        self._quick_heal(i)
                    else:
                        self._qp_pick(i)
                    return True
            if e.button == 1 and self._qp_party_rect().collidepoint(e.pos):
                self.qp_open = False
                self._open_party()
                return True
            self.qp_open = False  # (a tap anywhere else closes it)
            return True
        if e.type == pygame.KEYDOWN:
            if e.key == pygame.K_TAB:
                self._qp_toggle()
                return True
            if self.qp_open and pygame.K_1 <= e.key <= pygame.K_6:
                self._qp_pick(e.key - pygame.K_1)
                return True
            if self.qp_open and e.key == pygame.K_ESCAPE:
                self.qp_open = False
                return True
        return False

    def _draw_qparty(self, screen):
        """The POKEMON button's list (the button itself is one of the map's buttons)."""
        if self.dialogue_box.visible or self.mode != "MAP" or not self.qp_open:
            return
        fonts = self.game.assets.fonts
        mouse = pygame.mouse.get_pos()
        b = self._qp_button_rect()
        theme.command_button(screen, b, theme.pokemon_word("POKEMON"), fonts["caption"], theme.POKEMON, hover=True)
        from src.minigames.base import icon
        me = self.lead()
        pr = self._qp_party_rect()
        theme.command_button(screen, pr, "PARTY SCREEN", fonts["small"], theme.BAG, hover=pr.collidepoint(mouse))
        for i, (p, r) in enumerate(zip(self.game.story_manager.player_team, self._qp_rects())):
            if p is None:
                continue
            ok = p.current_hp > 0 and not getattr(p, "is_egg", False)
            theme.card(screen, r, hover=r.collidepoint(mouse), selected=p is me, accent=theme.POKEMON)
            img = icon(self.game, p.id, 48)
            if not ok:
                img = img.copy()
                img.set_alpha(90)
            screen.blit(img, img.get_rect(center=(r.x + 30, r.centery)))
            heal = self._qp_heal_rect(r)
            best = self._qp_best(p)
            pygame.draw.rect(screen, (34, 74, 48) if best else (40, 40, 48), heal, border_radius=8)
            pygame.draw.rect(screen, (90, 200, 120) if best else (180, 180, 190), heal, 2, border_radius=8)
            pimg = self._item_img(best or "POTION", 28)
            if pimg is not None:
                if not best:
                    pimg = pimg.copy()
                    pimg.set_alpha(70)
                screen.blit(pimg, pimg.get_rect(center=heal.center))
            ink = (248, 248, 248) if ok else (130, 130, 142)
            lv = fonts["small"].render(f"Lv{p.level}" if ok else "fainted", True, (176, 182, 200))
            right = heal.x - 8
            name = p.display_name.upper()  # (the whole top line: MEGA VENUSAUR fits)
            while len(name) > 3 and fonts["small"].size(name)[0] > right - (r.x + 58):
                name = name[:-1]
            screen.blit(fonts["small"].render(name, True, ink), (r.x + 58, r.y + 7))
            screen.blit(lv, lv.get_rect(bottomright=(right, r.bottom - 6)))
            k = max(0, p.current_hp) / max(1, p.get_max_hp())
            bar = pygame.Rect(r.x + 58, r.bottom - 16, right - lv.get_width() - 8 - (r.x + 58), 8)
            pygame.draw.rect(screen, (20, 20, 30), bar, border_radius=3)
            col = (90, 220, 110) if k > 0.5 else (240, 200, 60) if k > 0.2 else (230, 70, 60)
            pygame.draw.rect(screen, col, (bar.x, bar.y, int(bar.w * k), bar.h), border_radius=3)
            n = fonts["small"].render(str(i + 1), True, (150, 150, 170))
            screen.blit(n, (r.x + 4, r.y + 2))


class OverworldView:
    """How a battle looks in the OVERWORLD style: the map behind it, the two Pokemon on their tiles. The
    battle itself (its turns, math questions, buttons, text) is the classic one. A wild Pokemon fights from
    where it stands; a trainer sends its Pokemon out in front of it."""
    SHOT = int(FPS * 0.4)

    def __init__(self, play, mover):
        self.play = play
        den = isinstance(mover.payload, dict) and mover.payload.get("action") == "MAX_RAID"   # (a Max Raid at its den: as a wild one)
        self.spot, self.mine = self._line_up_wild(play, mover) if mover.kind == "wild" or den else self._line_up(play, mover)
        play.partner = play.partner_from = self.mine
        from src.states.overworld.dungeon import TILE
        a, b = (mover.x, mover.y), play.run.player
        self.focus = ((a[0] + b[0] + 1) * TILE / 2, (a[1] + b[1] + 1) * TILE / 2)
        self.fx = []      # floating numbers: [side, text, colour, frames left]
        self.shots = []   # attacks flying: [from side, colour, frames gone]
        self.last = {}    # each side's HP last frame (a drop: a hit landed)
        self.anim_seen = None
        self.atk = None   # the move playing: src/vfx/map_attacks.py (a lunge, a beam, a ring)
        self.mover, self.den = mover, den
        self.throws = {}    # a send-out: side ("me" / "foe") -> frames since its ball left the hand (_draw_sendouts)

    # ---------------------------------------------------------------- where the battle stands (Jordan 11-24)
    # Side by side first: a battle up and down the screen is hard to see. If the two can't stand side by side where they
    # met, the battle moves to open ground nearby (everyone is put back after it: dungeon._back_from_battle, _ow_home).
    # Only when there's no room anywhere near is it up and down, and then with two tiles between the Pokemon.
    NEAR = 8   # (how far, in steps from you, the battle may move to find room)

    @staticmethod
    def _plan(play, mover, trainer):
        """(anchor, (dx, dy), line) - where the foe stands, the way along the line, and the line's tiles (the trainer's
        Pokemon first, then the gap, yours, you) - or None. Side by side (where you met, then nearby), else up and down."""
        f = play.run.floor
        px, py = play.run.player
        from src.coop import world
        busy = {(m.x, m.y) for m in f.movers if m is not mover} | world.people_tiles(play.game)

        fixed = getattr(mover, "_ow_fixed", False)   # (one on your line: it stays in the water, you on the shore)
        from src.dungeon import core as _core

        def free(t):
            if fixed and t != (mover.x, mover.y) and f.tile(*t) in (_core.SURF, _core.WATER):
                return False
            return t == (px, py) or (f.walkable(*t) and t not in busy and not f.occupied(*t)) or t == (mover.x, mover.y)

        def fits(anchor, d, gap):
            n = (3 if trainer else 2) + gap
            line = [(anchor[0] + d[0] * k, anchor[1] + d[1] * k) for k in range(1, n + 1)]
            return line if all(free(t) for t in line) else None

        tx, ty = mover.x, mover.y
        # (yours always on the left, the foe on the right - under their HP banners, Jordan 11-29: the line runs left
        # from the foe; only where no room near has that, the other way round)
        vert = [(0, 1 if py >= ty else -1), (0, -1 if py >= ty else 1)]
        seen, todo, spots = {(px, py): 0}, [(px, py)], []
        while todo and not fixed:   # (side by side, on open ground near you: the nearest)
            cur = todo.pop(0)
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                t = (cur[0] + dx, cur[1] + dy)
                if t not in seen and seen[cur] < OverworldView.NEAR and free(t):
                    seen[t] = seen[cur] + 1
                    todo.append(t)
                    spots.append(t)
        spots.sort(key=lambda t: (seen[t], abs(t[1] - ty)))
        for d in ((-1, 0), (1, 0)):   # (yours on the left first, anywhere near; then the other way round)
            for gap in (2, 1, 0):   # (side by side with two tiles between, where you met, else nearby; then closer)
                for anchor in [(tx, ty)] + spots:
                    line = fits(anchor, d, gap)
                    if line:
                        return anchor, d, line
        for gap in (2, 1, 0):   # (no room side by side: up and down, with more room between)
            for d in vert:
                line = fits((tx, ty), d, gap)
                if line:
                    return (tx, ty), d, line
        return None

    @staticmethod
    def _stand(play, mover, anchor, d, line):
        """Put the foe on anchor and you at the line's end, facing each other; moving them away from where they met is
        remembered to put back after the battle."""
        if anchor != (mover.x, mover.y) or line[-1] != tuple(play.run.player):
            if not getattr(play, "_ow_home", None):
                play._ow_home = {"player": tuple(play.run.player), "facing": tuple(getattr(play, "facing", (0, 1))),
                                 "mover": mover, "at": (mover.x, mover.y), "mover_facing": tuple(mover.facing or (0, 1))}
        mover.x, mover.y = anchor
        mo = getattr(mover, "motion", None)
        if mo is not None:   # (a trainer's own steps: stood there too)
            mo.pos = mo.frm = anchor
            mo.path, mo.t = [], 1.0
        play.anim, play.anim_from = 0, line[-1]
        play.run.player = line[-1]
        mover.facing, play.facing = d, (-d[0], -d[1])

    @staticmethod
    def _line_up(play, mover):
        """The trainer, its Pokemon, (a gap,) yours, then you, in a line; else its Pokemon in front of it and yours
        beside that."""
        plan = OverworldView._plan(play, mover, trainer=True)
        if plan:
            anchor, d, line = plan
            OverworldView._stand(play, mover, anchor, d, line)
            return line[0], line[-2]
        spot = play._throw_spot(mover)
        play._partner_beside(spot)
        return spot, play.partner

    @staticmethod
    def _line_up_wild(play, mover):
        """The wild Pokemon, (a gap,) yours, then you, in a line; else yours beside it."""
        play._ow_foe = mover  # (the battle draws it now, with its HP)
        plan = OverworldView._plan(play, mover, trainer=False)
        if plan:
            anchor, d, line = plan
            OverworldView._stand(play, mover, anchor, d, line)
            return anchor, line[-2]
        play._partner_beside((mover.x, mover.y))
        return (mover.x, mover.y), play.partner

    def catch_points(self):
        """Where a thrown ball starts and lands, on the screen: (your Pokemon's tile, the foe's tile)."""
        play = self.play
        if self._live():   # (a live 3D map: where its camera sees the two tiles)
            a, b = self._live_rect(*self.mine), self._live_rect(*self.spot)
            if a is not None and b is not None:
                return a, b
        play._focus, play._backdrop = self.focus, True
        try:
            return play._tile_rect(*self.mine), play._tile_rect(*self.spot)
        finally:
            play._backdrop = False

    def _face(self, a, b):
        dx, dy = b[0] - a[0], b[1] - a[1]
        if abs(dx) >= abs(dy) and dx:
            return (1 if dx > 0 else -1, 0)
        return (0, 1 if dy >= 0 else -1)

    # ---------------------------------------------------------------- the battle's look on the map (Jordan 11-29, his GIF)
    # Each Pokemon's name and HP on a banner across a top corner (yours at the left, the foe's at the right; in a double
    # battle the second under the first), the battle's boxes floating see-through over the map (theme.FLOAT), and the
    # FIGHT menu's moves as four arrow-ended cards in a row (MapMoveCard).
    BANNER_W, BANNER_GAP = 470, 66

    def draw_ui(self, screen):
        """The battle's buttons, text and questions, in the map battle's floating boxes."""
        theme.FLOAT = True
        try:
            self.play.game.ui_manager.draw(screen)
        finally:
            theme.FLOAT = False

    @staticmethod
    def _ball(screen, cx, cy, r):
        pygame.draw.circle(screen, (16, 16, 22), (cx, cy), r + 2)
        pygame.draw.circle(screen, (240, 240, 244), (cx, cy), r)
        pygame.draw.rect(screen, (226, 52, 52), (cx - r, cy - r, 2 * r + 1, r), border_top_left_radius=r, border_top_right_radius=r)
        pygame.draw.line(screen, (16, 16, 22), (cx - r, cy), (cx + r, cy), 3)
        pygame.draw.circle(screen, (16, 16, 22), (cx, cy), max(3, r // 2))
        pygame.draw.circle(screen, (250, 250, 250), (cx, cy), max(2, r // 2 - 2))

    def banner(self, screen, mon, hp, top, mine, row=0):
        """One Pokemon's banner: a Poke Ball, its name and level (and status), and a long HP bar ending in an arrow
        toward the middle. Yours at the top left, the foe's at the top right."""
        fonts = self.play.game.assets.fonts
        W = self.play.game.width
        w, y = self.BANNER_W, 14 + row * self.BANNER_GAP
        x0 = 0 if mine else W - w
        out = 1 if mine else -1   # (the way the arrow points: toward the middle)
        name_font = fonts["label"]
        bx = x0 + 26 if mine else x0 + w - 26
        name = mon.display_name
        tag = f"Lv{mon.level}"
        nx = bx + 20 if mine else bx - 20
        nw = name_font.size(name)[0]
        st = getattr(mon, "status", None)
        reach = 20 + nw + 10 + fonts["caption"].size(tag)[0] + (fonts["caption"].size("BRN")[0] + 28 if st else 0) + 40
        edge0 = x0 if mine else x0 + w   # (a dark strip behind the name, so it reads over any ground)
        far = bx + out * reach
        theme.alpha_poly(screen, (14, 16, 24), [(edge0, y - 2), (far, y - 2), (far - out * 14, y + 28), (edge0, y + 28)], 170)
        self._ball(screen, bx, y + 13, 11)
        if mine:
            theme.shadow_text(screen, name, name_font, nx, y + 2)
            lx = nx + nw + 10
        else:
            theme.shadow_text(screen, name, name_font, nx, y + 2, align="right")
            lx = nx - nw - 10 - fonts["caption"].size(tag)[0]
        theme.shadow_text(screen, tag, fonts["caption"], lx, y + 7, color=(200, 226, 255))
        if st:
            sw = fonts["caption"].size("BRN")[0] + 20
            theme.status_tag(screen, st, fonts["caption"], lx + fonts["caption"].size(tag)[0] + 8 if mine else lx - sw - 8, y + 4)
        # the bar: a dark strip from the screen's edge, an arrow at its inner end
        by, bh = y + 31, 18
        edge, tip = (x0, x0 + w) if mine else (x0 + w, x0)
        pts = [(edge, by), (tip - out * 12, by), (tip, by + bh // 2), (tip - out * 12, by + bh), (edge, by + bh)]
        theme.alpha_poly(screen, (0, 0, 0), [(px, py + 3) for px, py in pts], 110)
        pygame.draw.polygon(screen, (34, 26, 24), pts)
        pygame.draw.polygon(screen, (232, 196, 110), pts, 2)   # (12-20: gold, as the other battle boxes)
        k = max(0.0, min(1.0, hp / max(1, top)))
        col = theme.HP_GREEN if k > 0.5 else theme.HP_YELLOW if k > 0.2 else theme.HP_RED
        lab = fonts["caption"].render("HP", False, (120, 230, 120))
        track_l, track_r = (edge + 12 + lab.get_width() + 8, tip - 24) if mine else (tip + 24, edge - 12 - lab.get_width() - 8)
        screen.blit(lab, (edge + 10 if mine else edge - 10 - lab.get_width(), by + (bh - lab.get_height()) // 2))
        track = pygame.Rect(track_l, by + 4, track_r - track_l, bh - 8)
        pygame.draw.rect(screen, (60, 62, 72), track)
        fill = int(track.w * k)
        if fill > 0:
            fr = pygame.Rect(track.x if mine else track.right - fill, track.y, fill, track.h)
            pygame.draw.rect(screen, col, fr)
            pygame.draw.rect(screen, theme.mix(col, (255, 255, 255), 0.4), (fr.x, fr.y, fr.w, 2))
        if mine:   # (your Pokemon's HP in numbers, under its bar, on a dark tab)
            txt = f"{int(max(0, hp))}/{int(top)}"
            tw = fonts["caption"].size(txt)[0]
            tab = pygame.Rect(tip - 26 - tw - 10, by + bh, tw + 20, fonts["caption"].get_height() + 6)
            theme.alpha_poly(screen, (14, 16, 24), [tab.topleft, tab.topright, (tab.right - 8, tab.bottom), (tab.x + 8, tab.bottom)], 170)
            theme.shadow_text(screen, txt, fonts["caption"], tip - 26, by + bh + 3, align="right")

    def _hp_bar(self, screen, name, hp, top, level, rect, mine):
        fonts = self.play.game.assets.fonts
        w = 84
        bar = pygame.Rect(0, 0, w, 10)
        bar.midbottom = (rect.centerx, rect.top - 30)
        if mine:  # (yours under your Pokemon, the foe's over it: they never overlap)
            bar.midtop = (rect.centerx, rect.bottom + 14)
        pygame.draw.rect(screen, (20, 20, 30), bar.inflate(4, 4), border_radius=4)
        k = max(0, hp) / max(1, top)
        col = (90, 220, 110) if k > 0.5 else (240, 200, 60) if k > 0.2 else (230, 70, 60)
        pygame.draw.rect(screen, col, (bar.x, bar.y, int(w * k), bar.h), border_radius=3)
        tag = fonts["caption"].render(f"{name} Lv{level}", True, (255, 255, 255))
        box = tag.get_rect(midtop=(bar.centerx, bar.bottom + 2)) if mine else tag.get_rect(midbottom=(bar.centerx, bar.y - 2))
        shade = pygame.Surface(box.inflate(10, 4).size, pygame.SRCALPHA)
        shade.fill((10, 14, 24, 150))
        screen.blit(shade, box.inflate(10, 4))
        screen.blit(tag, box)
        if mine:
            pygame.draw.rect(screen, (120, 200, 255), bar.inflate(4, 4), 2, border_radius=4)

    def _watch(self, battle):
        """A hit landed (a side's HP went down): its number floats up, and an orb flies to it."""
        for side, poke, hp in (("foe", battle.opponent_pokemon, battle.opponent_hp),
                               ("me", battle.player_pokemon, battle.player_hp)):
            key = (side, id(poke))
            was = self.last.get(key)
            self.last[key] = hp
            if was is not None and hp < was - 0.5 and not _standing(battle):   # (a move's blow: its number at impact - battle._impact)
                self.fx.append([side, f"-{int(round(was - hp))}", (255, 255, 255) if side == "foe" else (255, 140, 130),
                                int(FPS * 0.9)])
        anim = getattr(battle, "move_anim", None)
        lunge = getattr(getattr(battle, "anim_ctrl", None), "lunge_side", None) \
            if getattr(getattr(battle, "anim_ctrl", None), "is_lunging", False) else None
        now = (id(anim), getattr(anim, "user_side", None)) if anim is not None else (lunge and ("lunge", lunge))
        if now and now != self.anim_seen:
            side = now[1] if anim is not None else lunge
            user = battle.player_pokemon if side == "player" else battle.opponent_pokemon
            kind = str((getattr(user, "types", None) or ["NORMAL"])[0]).upper()
            self.shots.append(["me" if side == "player" else "foe", TYPE_COLOR.get(kind, (255, 255, 255)), 0])
        self.anim_seen = now

    # ---------------------------------------------------------------- a move, played on the map (src/vfx/map_attacks.py)
    def attack(self, battle, mv):
        """Start the move mv ({"name", "side", "user", "target"}) as the map's own attack."""
        from src.vfx import map_attacks
        info = map_attacks.move_for(self.play.game, mv.get("name"))
        user, target = mv.get("user"), mv.get("target")
        if getattr(battle, "is_doubles", False):
            def rect(mon):
                return lambda: (self._double_rects(battle).get(id(mon)) or (None,))[0] or self.catch_points()[0]
        else:
            def rect(mon):
                mine = mv.get("side") == "player" if mon is user else mv.get("side") != "player"
                return lambda: self.catch_points()[0 if mine else 1]
        self_target = str(info.get("target") or "").startswith("user") or user is target
        self.atk = map_attacks.MapAttack(self.play.game, info, rect(user), rect(target), self_target=self_target)
        self.atk_ids = (id(user), id(target))
        self.shots = []

    def attacking(self):
        """A move still playing (and moving on a frame: the battle waits on this)."""
        if self.atk is None:
            return False
        self.atk.update()
        if self.atk.done:
            self.atk = None
            return False
        return True

    def raid_team_tiles(self, n):
        """Where a Max Raid's helpers stand (Jordan 12-07: "with 3 ai NPC team mates"): in rows behind your line, on the
        side away from the camera, each Pokemon a step in front of its trainer. [(its Pokemon's tile, its trainer's tile)]."""
        dx, dy = self.spot[0] - self.mine[0], self.spot[1] - self.mine[1]
        d = ((dx > 0) - (dx < 0), 0) if abs(dx) >= abs(dy) else (0, (dy > 0) - (dy < 0))
        back = (d[1], -d[0])   # (the side away from the camera - north of a battle run west to east on the flat map)
        you = tuple(self.play.run.player)
        out = []
        for k in range(1, n + 1):
            t = (you[0] + back[0] * k - d[0] * (k + 1), you[1] + back[1] * k - d[1] * (k + 1))   # (a staircase back and away)
            out.append(((t[0] + d[0], t[1] + d[1]), t))
        return out

    def _draw_raid_team(self, screen, battle, mr, fr):
        allies = [a for a in (getattr(battle, "raid_allies", None) or []) if len(a) > 2 and a[2] is not None]
        if not allies:
            return
        from src.states.overworld.dungeon import TILE
        play = self.play
        face = self._face(self.mine, self.spot)
        live = self._live()
        if not live:
            play._focus, play._backdrop = self.focus, True
        try:
            def rect(t):
                return (self._live_rect(*t) if live else None) or play._tile_rect(*t)
            spots = [(m, t, rect(m), rect(t)) for m, t in self.raid_team_tiles(len(allies))]
        finally:
            play._backdrop = False
        drawn = []
        for (name, sprite, mon), (mt, tt, mrc, trc) in zip(allies, spots):
            img = play._trainer_img({"sprite": sprite}, face) if sprite else None
            if img is not None:
                if live:
                    got = self._feet(*tt)
                    if got:
                        k = 1.5 * got[1] / max(1, img.get_bounding_rect().height or img.get_height())
                        img = pygame.transform.scale(img, (max(1, int(img.get_width() * k)), max(1, int(img.get_height() * k))))
                drawn.append((trc.bottom, img, img.get_rect(midbottom=(trc.centerx, trc.bottom + 4))))
            if getattr(mon, "current_hp", 1) > 0:
                mi = play._icon(mon, TILE + 8, flip=self.spot[0] > self.mine[0], facing=face)
                if mi is not None and live:
                    mi = self._live_sized(mi, mon, *mt)
                if mi is not None:
                    drawn.append((mrc.bottom, mi, mi.get_rect(midbottom=(mrc.centerx, mrc.bottom + 4))))
        for _b, img, r in sorted(drawn, key=lambda e: e[0]):   # (the far ones first)
            screen.blit(img, r)

    def _role(self, mon):
        """"user" / "target" in the move playing, or None."""
        if self.atk is None or mon is None:
            return None
        u, t = self.atk_ids
        return "user" if id(mon) == u else "target" if id(mon) == t else None

    def _moved(self, rect, mon, img):
        """Where a battler is drawn now (its lunge or recoil), and its picture (white as it's hit)."""
        role = self._role(mon)
        if role is None:
            return rect, img
        dx, dy = self.atk.offset(role)
        s = self.atk.shake()
        if s:
            import random
            dx, dy = dx + random.randint(-s, s), dy + random.randint(-s, s)
        if role == "target" and self.atk.flashing() and img is not None:
            from src.vfx.map_attacks import white
            img = white(img)
        return rect.move(dx, dy), img

    def _draw_map(self, screen):
        play = self.play
        play._focus = self.focus
        play._dl_last = None
        live = False
        try:
            live = bool(play._dl_live())
        except Exception:
            pass
        if not live:
            return play.draw_backdrop(screen)
        # (a live 3D map: the camera side-on to the battle, on its middle - yours on the left, the foe on the right, as
        #  the flat map has them; behind you it looked straight down the line, everyone hiding everyone. 12-07)
        from src.world import third_cam
        dx, dy = self.spot[0] - self.mine[0], self.spot[1] - self.mine[1]
        d = ((dx > 0) - (dx < 0), 0) if abs(dx) >= abs(dy) else (0, (dy > 0) - (dy < 0))
        you = play.run.player
        keep = (getattr(play, "_cam_focus", None), getattr(play, "_tp_yaw", None))
        back = (d[1], -d[0])   # (aimed a little toward the camera: the line sits higher, clear of the battle's boxes)
        play._cam_focus = ((you[0] + self.spot[0]) / 2.0 - back[0] * 2.0, (you[1] + self.spot[1]) / 2.0 - back[1] * 2.0)
        play._tp_yaw = third_cam.goal((d[1], -d[0]))
        try:
            play.draw_backdrop(screen)
        finally:
            play._cam_focus, play._tp_yaw = keep

    # ---------------------------------------------------------------- on a live 3D map (12-07, Jordan's raid pictures)
    # The flat map's tile rects don't line up with a 3D view: there each Pokemon stands where the 3D camera sees its
    # tile, as tall as it would be beside you there (a person 1.5 tiles; a Dynamax one GIANT_H's share).
    def _live(self):
        return getattr(self.play, "_dl_last", None)

    GIANT_LIVE = 3.6   # (a Dynamax / G-Max Pokemon's height in a live 3D view, tiles: over twice a person's 1.5)

    def _feet(self, x, y):
        """(its feet on the screen, pixels a tile tall there) on the live 3D camera, or None."""
        live = self._live()
        if not live:
            return None
        sc, cam, v = live
        try:
            f = self.play.run.floor
            if not f.walkable(x, y):   # (off the walk grid - a helper on rough ground: as high as you stand)
                x0, y0 = self.play.run.player
                h = float(self.play._dl_height(x0, y0))
            else:
                h = float(self.play._dl_height(x, y))
            z = sc.wz(x, y) + 0.55
            p, q = sc.project(v.size, cam, (x + 0.5, h, z)), sc.project(v.size, cam, (x + 0.5, h + 1.0, z))
        except Exception:
            return None
        if p is None or q is None:
            return None
        return (v.x + p[0], v.y + p[1]), max(4.0, abs(p[1] - q[1]))

    def _live_rect(self, x, y):
        got = self._feet(x, y)
        if not got:
            return None
        (fx, fy), _k = got
        from src.states.overworld.dungeon import TILE
        return pygame.Rect(int(fx - TILE / 2), int(fy - TILE), TILE, TILE)

    def _live_sized(self, img, mon, x, y, giant=False):
        """The picture at its height in the 3D view at (x, y)."""
        got = self._feet(x, y)
        if not got or img is None:
            return img
        from src.states.overworld.dungeon import follower_height
        box = img.get_bounding_rect()
        tiles = self.GIANT_LIVE if giant else follower_height(mon, img, 1.5) * box.height / max(1, img.get_height())
        if box.w and box.h:   # (just the Pokemon, so its feet are the picture's bottom)
            img = img.subsurface(box)
        hpx = min(self.play.game.height * 0.6, tiles * got[1])
        k = hpx / max(1, img.get_height())
        return pygame.transform.scale(img, (max(1, int(img.get_width() * k)), max(1, int(img.get_height() * k))))

    # ---------------------------------------------------------------- a send-out (Jordan 12-17: "a small thrown pokeball when
    # people swap pokemon in overworld"): each time a Pokemon is sent out - a swap, after a knockout, the first one - a small
    # Poke Ball (the one it was caught in, the game's own item picture) flies from its trainer to its spot and pops open, and
    # the Pokemon grows out of it. A wild Pokemon has no ball: it's simply there.
    FLY, POP = int(FPS * 0.45), int(FPS * 0.25)

    def _sendout_tick(self, battle):
        """A new Pokemon on a side (the battle's first, a swap, one after a knockout): its ball is thrown."""
        now = {"me": battle.player_pokemon, "foe": battle.opponent_pokemon}
        was = self.__dict__.setdefault("_out", {})
        for side, mon in now.items():
            if mon is None or was.get(side) is mon:
                continue
            was[side] = mon
            if side == "me" or (getattr(self.mover, "kind", "") != "wild" and not self.den):
                self.throws[side] = 0
        for side in list(self.throws):
            self.throws[side] += 1
            if self.throws[side] > self.FLY + self.POP:
                del self.throws[side]

    def _hidden(self, side):
        """Still in its ball (in the air): not drawn yet."""
        t = self.throws.get(side)
        return t is not None and t < self.FLY

    def _pop(self, side, img):
        """Growing out of the ball just after it opened."""
        t = self.throws.get(side)
        if t is None or img is None or t < self.FLY:
            return img
        k = 0.25 + 0.75 * min(1.0, (t - self.FLY) / max(1, self.POP))
        return pygame.transform.smoothscale(img, (max(1, int(img.get_width() * k)), max(1, int(img.get_height() * k))))

    def _screen_tile(self, x, y):
        play = self.play
        if self._live():
            r = self._live_rect(x, y)
            if r is not None:
                return r
        play._focus, play._backdrop = self.focus, True
        try:
            return play._tile_rect(x, y)
        finally:
            play._backdrop = False

    def _ball_pic(self, mon, size=26):
        assets = self.play.game.assets
        name = getattr(mon, "caught_ball", None) or "POKE_BALL"
        cache = self.__dict__.setdefault("_ball_pics", {})
        if name not in cache:
            img = None
            try:
                img = assets.get_item_image(name)
            except Exception:
                img = None
            if img is None:
                img = assets.ball_imgs[0]
            box = img.get_bounding_rect()   # (just the ball: the item pictures have room round them)
            if box.w and box.h:
                img = img.subsurface(box)
            cache[name] = pygame.transform.smoothscale(img, (size, size))
        return cache[name]

    def _draw_sendouts(self, screen, battle, mr, fr):
        import math
        for side, t in self.throws.items():
            mine = side == "me"
            mon = battle.player_pokemon if mine else battle.opponent_pokemon
            if mine:
                frm = self._screen_tile(*self.play.run.player)
            else:
                frm = self._screen_tile(self.mover.x, self.mover.y)
            to = mr if mine else fr
            a = (frm.centerx, frm.centery - 10)
            b = (to.centerx, to.bottom - 18)
            if t < self.FLY:
                k = t / max(1, self.FLY)
                x = a[0] + (b[0] - a[0]) * k
                y = a[1] + (b[1] - a[1]) * k - math.sin(k * math.pi) * 70
                pic = pygame.transform.rotate(self._ball_pic(mon), -k * 540)
                screen.blit(pic, pic.get_rect(center=(int(x), int(y))))
            else:   # (it opens: a white flash where it landed)
                k = (t - self.FLY) / max(1, self.POP)
                r = int(10 + 34 * k)
                glow = pygame.Surface((2 * r + 2, 2 * r + 2), pygame.SRCALPHA)
                pygame.draw.circle(glow, (255, 255, 255, int(220 * (1 - k))), (r + 1, r + 1), r)
                screen.blit(glow, glow.get_rect(center=b))

    def _dsendout_tick(self, battle):
        """A double battle on the map: each slot's new Pokemon (the first two, a swap, one after a knockout) comes out of its
        own thrown ball (key ("d", id of the Pokemon)); a wild pair has none."""
        was = self.__dict__.setdefault("_dout", {})
        wild = getattr(self.mover, "kind", "") == "wild" or self.den
        for mine, slots in ((True, battle.p_slots), (False, battle.o_slots)):
            for k, mon in enumerate(slots):
                if mon is None or was.get((mine, k)) is mon:
                    continue
                was[(mine, k)] = mon
                if mine or not wild:
                    self.throws[("d", id(mon))] = 0
        for key in [t for t in self.throws if isinstance(t, tuple)]:
            self.throws[key] += 1
            if self.throws[key] > self.FLY + self.POP:
                del self.throws[key]

    def _draw_dsendouts(self, screen, spots):
        import math
        for key, t in self.throws.items():
            if not isinstance(key, tuple) or key[1] not in spots:
                continue
            to, mine, mon = spots[key[1]]
            frm = self._screen_tile(*(self.play.run.player if mine else (self.mover.x, self.mover.y)))
            a, b = (frm.centerx, frm.centery - 10), (to.centerx, to.bottom - 18)
            if t < self.FLY:
                k = t / max(1, self.FLY)
                pic = pygame.transform.rotate(self._ball_pic(mon), -k * 540)
                screen.blit(pic, pic.get_rect(center=(int(a[0] + (b[0] - a[0]) * k), int(a[1] + (b[1] - a[1]) * k - math.sin(k * math.pi) * 70))))
            else:
                k = (t - self.FLY) / max(1, self.POP)
                r = int(10 + 34 * k)
                glow = pygame.Surface((2 * r + 2, 2 * r + 2), pygame.SRCALPHA)
                pygame.draw.circle(glow, (255, 255, 255, int(220 * (1 - k))), (r + 1, r + 1), r)
                screen.blit(glow, glow.get_rect(center=b))

    def _back_tile(self):
        """A tile further back from you than the foe's own (a giant stands there)."""
        bx, by = self.spot[0] - self.mine[0], self.spot[1] - self.mine[1]
        return self.spot[0] + (bx > 0) - (bx < 0), self.spot[1] + (by > 0) - (by < 0)

    def draw(self, screen, battle):
        from src.states.overworld.dungeon import TILE
        if getattr(battle, "is_doubles", False):
            return self._draw_doubles(screen, battle)
        play = self.play
        self._draw_map(screen)
        self._watch(battle)
        self._sendout_tick(battle)
        fonts = play.game.assets.fonts
        fr, mr = self.catch_points()[::-1]  # (on the same camera as the map behind them)
        foe, me = battle.opponent_pokemon, battle.player_pokemon
        summoning_foe = battle.phase == "ENEMY_SUMMON" and "foe" not in self.throws
        fainting = battle.fainting_side if battle.phase in ("FAINT_ANIM_RUNNING", "RETRACT_ANIM") else None
        kept = getattr(battle, "_ow_ko", False) or _standing(battle, foe)  # (a knocked-out wild Pokemon stays while you decide to catch
        #  it; one knocked out stands till its bar is empty and it falls - Jordan 12-17)
        falls = getattr(battle, "faint_anim", None) if fainting in ("opponent", "player") and battle.faint_anim.active else None
        if foe is not None and falls is not None and fainting == "opponent":   # (it slumps into the ground and fades)
            self._fall(screen, play._icon(foe, TILE + 8, facing=self._face(self.spot, self.mine)), fr, falls)
        if foe is not None and not summoning_foe and not getattr(battle, "_ow_hide", False) \
                and fainting != "opponent" and (kept or not (foe.current_hp <= 0 and battle.opponent_hp <= 0)):
            img = play._icon(foe, TILE + 8, facing=self._face(self.spot, self.mine))
            from src.states.overworld.dungeon import is_giant, GIANT_H
            giant = img is not None and is_giant(foe)
            if giant:   # (Dynamax / Gigantamax: giant, a tile further back from you - Jordan 12-07)
                if self._live():
                    fr = self._live_rect(*self._back_tile()) or fr
                    img = self._live_sized(img, foe, *self._back_tile(), giant=True)
                else:
                    if img.get_height() < GIANT_H * 0.8:
                        img = play._jumbo(img, GIANT_H)
                    bx, by = self.spot[0] - self.mine[0], self.spot[1] - self.mine[1]
                    fr = fr.move(((bx > 0) - (bx < 0)) * TILE, ((by > 0) - (by < 0)) * TILE)
            elif img is not None and self._live():
                img = self._live_sized(img, foe, *self.spot)
            if img is not None and not self._hidden("foe") and _hit_shown(battle, "opponent"):   # (still in its ball: only its banner yet)
                at, img = self._moved(fr.move(*self._knock(battle, "opponent", fr, mr)), foe, self._pop("foe", img))
                screen.blit(img, img.get_rect(midbottom=(at.centerx, at.bottom + 4)))
            self.banner(screen, foe, _shown_hp(battle, "opp", foe, battle.opponent_hp, battle.opp_max_hp), battle.opp_max_hp, False)
        if me is not None and falls is not None and fainting == "player":
            self._fall(screen, play._icon(me, TILE + 8, flip=self.spot[0] > self.mine[0], facing=self._face(self.mine, self.spot)), mr, falls)
        if me is not None and not (battle.phase == "PLAYER_SUMMON" and "me" not in self.throws) and fainting != "player" \
                and (_standing(battle, me) or not (me.current_hp <= 0 and battle.player_hp <= 0)):
            img = play._icon(me, TILE + 8, flip=self.spot[0] > self.mine[0], facing=self._face(self.mine, self.spot))
            if img is not None and self._live():
                img = self._live_sized(img, me, *self.mine)
            if img is not None and not self._hidden("me") and _hit_shown(battle, "player"):
                at, img = self._moved(mr.move(*self._knock(battle, "player", mr, fr)), me, self._pop("me", img))
                screen.blit(img, img.get_rect(midbottom=(at.centerx, at.bottom + 4)))
            self.banner(screen, me, _shown_hp(battle, "player", me, battle.player_hp, battle.player_max_hp), battle.player_max_hp, True)
        self._draw_raid_team(screen, battle, mr, fr)
        self._draw_sendouts(screen, battle, mr, fr)
        if self.atk is not None:   # (the move: its beam, its type's sprites)
            self.atk.draw(screen)
        for s in self.shots:  # an attack: an orb of the attacker's type's colour, flying across
            a, b = (mr.center, fr.center) if s[0] == "me" else (fr.center, mr.center)
            k = min(1.0, s[2] / self.SHOT)
            for j in range(4):
                kk = max(0.0, k - j * 0.06)
                pygame.draw.circle(screen, s[1], (int(a[0] + (b[0] - a[0]) * kk), int(a[1] + (b[1] - a[1]) * kk)), 10 - j * 2)
            if k > 0.75:
                pygame.draw.circle(screen, s[1], b, int(10 + (k - 0.75) * 120), 3)
            s[2] += 1
        self.shots = [s for s in self.shots if s[2] <= self.SHOT]
        for f in self.fx:
            r = fr if f[0] == "foe" else mr
            lift = int((FPS * 0.9 - f[3]) * 2)
            theme.shadow_text(screen, f[1], fonts["label"], r.right + 34, r.top - lift // 2, color=f[2],
                              shadow=(20, 20, 30), align="center")  # (beside it, clear of its name)
            f[3] -= 1
        self.fx = [f for f in self.fx if f[3] > 0]

    @staticmethod
    def _knock(battle, side, mine, other):
        """The hit Pokemon's knock-back (battle.anim_ctrl, as the classic screen): a little push away from its attacker."""
        ctrl = getattr(battle, "anim_ctrl", None)
        push = ctrl.knockback(side) if ctrl is not None else 0
        if not push:
            return 0, 0
        dx, dy = mine.centerx - other.centerx, mine.centery - other.centery
        n = max(1.0, (dx * dx + dy * dy) ** 0.5)
        return int(push * dx / n), int(push * dy / n)

    @staticmethod
    def _fall(screen, img, rect, anim):
        """A fainted Pokemon sinks into the ground and fades (the battle's FaintAnimation, on the map)."""
        if img is None:
            return
        h = img.get_height()
        cut = min(h, int(anim.y_offset * h / max(1, anim.sprite.get_height() if anim.sprite else h)))
        if cut >= h:
            return
        part = img.subsurface((0, 0, img.get_width(), h - cut)).copy()
        part.set_alpha(anim.alpha)
        screen.blit(part, part.get_rect(bottomleft=(rect.centerx - img.get_width() // 2, rect.bottom + 4)))

    # ---------------------------------------------------------------- a double battle on the map (battle_double.py)
    def _double_rects(self, battle):
        """{id(mon): (tile rect, mine?, mon)} for everyone out: each side's second Pokemon two tiles across the line
        between the two sides (two tiles, so the HP bars over and under them never meet)."""
        from src.states.overworld.dungeon import TILE
        fr, mr = self.catch_points()[::-1]
        fx, fy = self._face(self.mine, self.spot)
        px, py = abs(fy), abs(fx)   # (across the line)
        out = {}
        for mine, base, slots in ((False, fr, battle.o_slots), (True, mr, battle.p_slots)):
            for k, mon in enumerate(slots):
                if mon is not None:
                    out[id(mon)] = (base.move(px * 2 * TILE * k, py * 2 * TILE * k), mine, mon)
        return out

    def _draw_doubles(self, screen, battle):
        from src.states.overworld.dungeon import TILE
        play = self.play
        self._draw_map(screen)
        fonts = play.game.assets.fonts
        spots = self._double_rects(battle)
        for key, (r, mine, mon) in spots.items():   # (a hit: its number floats up beside it)
            hp = mon.current_hp
            was = self.last.get(key)
            self.last[key] = hp
            if was is not None and hp < was - 0.5 and not _standing(battle):
                self.fx.append([key, f"-{int(round(was - hp))}", (255, 140, 130) if mine else (255, 255, 255),
                                int(FPS * 0.9)])
        actor, hit = getattr(battle, "_d_actor", None), list(getattr(battle, "_d_hit", None) or [])
        anim = getattr(battle, "move_anim", None)
        lunging = getattr(getattr(battle, "anim_ctrl", None), "is_lunging", False)
        now = (id(actor), id(anim)) if actor is not None and (anim is not None or lunging) else None
        if now and now != self.anim_seen and hit and id(actor) in spots and id(hit[0]) in spots:
            kind = str((getattr(actor, "types", None) or ["NORMAL"])[0]).upper()
            self.shots.append([id(actor), TYPE_COLOR.get(kind, (255, 255, 255)), 0, id(hit[0])])
        self.anim_seen = now
        foe_face, my_face = self._face(self.spot, self.mine), self._face(self.mine, self.spot)
        self._dsendout_tick(battle)
        for key, (r, mine, mon) in spots.items():
            if not battle._shown(mon):
                continue
            if self._hidden(("d", key)):   # (still in its ball, in the air: _draw_dsendouts)
                continue
            img = play._icon(mon, TILE + 8, flip=mine and self.spot[0] > self.mine[0], facing=my_face if mine else foe_face)
            side = "player" if mine else "opponent"
            if img is not None and (not battle._has(getattr(battle, "_d_hit", None) or [], mon) or _hit_shown(battle, side)):
                at, img = self._moved(r, mon, img)
                screen.blit(img, img.get_rect(midbottom=(at.centerx, at.bottom + 4)))
        self._draw_dsendouts(screen, spots)
        if self.atk is not None:   # (the move: its beam, its type's sprites)
            self.atk.draw(screen)
        for s in self.shots:
            if s[0] not in spots or s[3] not in spots:
                s[2] = self.SHOT + 1
                continue
            a, b = spots[s[0]][0].center, spots[s[3]][0].center
            k = min(1.0, s[2] / self.SHOT)
            for j in range(4):
                kk = max(0.0, k - j * 0.06)
                pygame.draw.circle(screen, s[1], (int(a[0] + (b[0] - a[0]) * kk), int(a[1] + (b[1] - a[1]) * kk)), 10 - j * 2)
            if k > 0.75:
                pygame.draw.circle(screen, s[1], b, int(10 + (k - 0.75) * 120), 3)
            s[2] += 1
        self.shots = [s for s in self.shots if s[2] <= self.SHOT]
        for f in self.fx:
            if f[0] not in spots:
                f[3] = 0
                continue
            r = spots[f[0]][0]
            lift = int((FPS * 0.9 - f[3]) * 2)
            theme.shadow_text(screen, f[1], fonts["label"], r.right + 34, r.top - lift // 2, color=f[2],
                              shadow=(20, 20, 30), align="center")
            f[3] -= 1
        self.fx = [f for f in self.fx if f[3] > 0]
        for mine, slots in ((False, battle.o_slots), (True, battle.p_slots)):   # (each side's two banners, one under the other)
            for k, mon in enumerate(slots):
                if mon is not None and battle._shown(mon):
                    self.banner(screen, mon, _shown_hp(battle, "player" if mine else "opp", mon, mon.current_hp, mon.get_max_hp()),
                                mon.get_max_hp(), mine, row=k)


def _standing(battle, mon=None):
    """A move is playing, or a Pokemon it knocked out hasn't fallen yet (battle.ko_standing / battle.standing(mon))."""
    if mon is not None and getattr(battle, "standing", None) and mon.current_hp <= 0:
        return bool(battle.standing(mon))
    f = getattr(battle, "ko_standing", None)
    return bool(f()) if f else bool(getattr(battle, "_move_seq", None))


def _hit_shown(battle, side):
    """False on the blink frames of the Pokemon just hit (battle.anim_ctrl)."""
    ctrl = getattr(battle, "anim_ctrl", None)
    return ctrl is None or ctrl.hit_visible(side)


def _shown_hp(battle, kind, mon, hp, top):
    """HP as its bar shows it: it drains after the blow, with the battle's own bar (src/vfx/renderer.py)."""
    r = getattr(battle, "renderer", None)
    if r is None or not hasattr(r, "hp_share"):
        return hp
    return r.hp_share((kind, id(mon)), hp, top) * top


# ---------------------------------------------------------------- the FIGHT menu on the map (Jordan 11-29, his GIF)
from src.ui.widgets import MoveButton as _MoveButton   # noqa: E402
from src.ui.widgets import Button as _Button   # noqa: E402


def move_rects(box, n=4):
    """The four move cards in a row across the floating box, and the BACK chip under them at the right."""
    pad, gap = 34, 14
    w = (box.w - 2 * pad - gap * (n - 1)) // n
    h = 84
    y = box.y + 24
    cards = [pygame.Rect(box.x + pad + i * (w + gap), y, w, h) for i in range(n)]
    back = pygame.Rect(box.right - pad - 120, y + h + 12, 120, 34)
    return cards, back


class MapMoveCard(_MoveButton):
    """A move on the map's FIGHT menu: a dark card with arrow ends outlined in its type's colour, the name on top and
    its type tag and PP under it; the one you're on gets white corner marks and a glow of its colour (theme.float_card).
    How well it works on the foe: the classic badge at its top. Same clicks and keys as the classic move buttons."""

    def draw(self, surface):
        if not self.visible:
            return
        r = self.rect
        col = tuple(self.type_color)[:3]
        theme.float_card(surface, r, col, self.is_on())
        tip = min(18, r.h // 3)
        if self.stab:   # (same type as the user: a gold line along the top)
            pygame.draw.line(surface, (240, 196, 60), (r.x + tip + 6, r.y + 6), (r.right - tip - 6, r.y + 6), 2)
        name_font = self.small_font
        tiny = theme.FONTS.get("caption") or name_font
        theme.shadow_text(surface, self.text.upper(), name_font, r.centerx, r.y + 26, align="center")
        th = tiny.get_height() + 6
        row_y = r.bottom - th - 12
        tag_w = tiny.size(self.type_name.upper())[0] + 26
        pp_txt = f"{self.pp[0]}/{self.pp[1]}" if self.pp else ""
        pp_w = (tiny.size("PP")[0] + 6 + tiny.size(pp_txt)[0]) if self.pp else 0
        x = r.centerx - (tag_w + (12 + pp_w if pp_w else 0)) // 2
        theme.type_tag(surface, self.type_name.upper(), col, tiny, x, row_y, h=th)
        if self.pp:
            have, most = self.pp
            x += tag_w + 12
            ty = row_y + (th - tiny.get_height()) // 2
            lab = tiny.render("PP", False, theme.TEXT_DIM)
            surface.blit(lab, (x, ty))
            pcol = (255, 110, 100) if have <= 0 else (255, 214, 90) if have * 4 <= most else theme.TEXT
            theme.shadow_text(surface, pp_txt, tiny, x + lab.get_width() + 6, ty, color=pcol)
        if self.effect in self.EFFECT:
            self._badge(surface, r.right - tip - 4, r.y + 4, 10)


class MapBackChip(_Button):
    """BACK on the map's FIGHT menu: a small blue arrow-ended chip, at the box's lower right."""

    def __init__(self, rect, font, callback):
        super().__init__(rect, "BACK", font, callback, bg_color=(40, 120, 232), autosize=False)

    def draw(self, surface):
        if not self.visible:
            return
        r = self.rect
        kb = getattr(_MoveButton, "keyboard", None)
        on = r.collidepoint(pygame.mouse.get_pos()) or bool(kb and kb.active and kb.focus and kb.focus[0] == id(self))
        theme.float_card(surface, r, (80, 160, 255), on)
        theme.shadow_text(surface, "BACK", self.font, r.centerx, r.centery, align="center")
