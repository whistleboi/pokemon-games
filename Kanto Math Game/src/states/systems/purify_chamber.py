"""The Purify Chamber's screen at the HQ Lab (Orre batch 8b; the rules are src/world/purify_chamber.py).

The nine sets in a grid; open one to see it: its Shadow Pokemon in the middle, the ring circling round it (faster the
better its flow, glowing gold at Max Tempo). Put a Shadow Pokemon in the middle or others in the ring from your party, take
one back out, or purify a Shadow Pokemon whose heart has opened."""
import math

import pygame

from src.states.base import GameState
from src.ui.change_show import trimmed
from src.ui import rpg, theme
from src.world import purify_chamber as pc

ACCENT = (132, 92, 206)


class SetButton(rpg.RpgButton):
    """One of the nine sets: its Shadow Pokemon in the middle of its little ring."""
    host = index = None

    def draw(self, surface):
        if self.visible:
            self.host._draw_set(surface, self)


class PurifyChamberState(GameState):
    def __init__(self, game, back, show):
        super().__init__(game)
        self.back, self.show = back, show
        self.view = None      # None: the grid; else the set's index
        self.note = ""
        self.angle = 0.0
        self._icons = {}
        self.buttons = []

    # ------------------------------------------------------------------ buttons
    def _button(self, rect, label, fn, colour=None):
        b = rpg.RpgButton(rect, label, self.game.assets.fonts["button"], fn, accent=colour or ACCENT)
        self._add(b)

    def _add(self, b):
        self.buttons.append(b)
        self.game.ui_manager.add_element(b)

    def _build(self):
        ui = self.game.ui_manager
        for b in self.buttons:
            if b in ui.elements:
                ui.elements.remove(b)
        self.buttons = []
        w, h = self.game.width, self.game.height
        self._add(rpg.back_button(self.game, self._back))
        story = self.game.story_manager
        if self.view is None:
            top = 88
            cw, ch = (w - 48) // 3, (h - top - 74) // 3
            for i, s in enumerate(pc.sets(story)):
                r = (32 + (i % 3) * cw, top + (i // 3) * ch, cw - 16, ch - 12)
                name = self._name(s.get("shadow")) if s.get("shadow") else "EMPTY"
                tag = " MAX" if pc.tempo_max(self.game, s) else f" {len(s.get('ring') or [])}/4"
                b = SetButton(r, f"{i + 1}: {name}{tag}", self.game.assets.fonts["label"], (lambda i=i: self._open(i)), accent=ACCENT)
                b.host, b.index = self, i
                self._add(b)
            return
        s = pc.sets(story)[self.view]
        y = h - 84
        bw = (w - 52) // 4
        self._button((32, y, bw - 12, 64), "SHADOW IN", self._shadow_in)
        self._button((32 + bw, y, bw - 12, 64), "RING IN", self._ring_in)
        self._button((32 + 2 * bw, y, bw - 12, 64), "TAKE OUT", self._take_out)
        if pc.is_open(s.get("shadow")):
            self._button((32 + 3 * bw, y, bw - 12, 64), "PURIFY", self._purify, rpg.GOLD)

    # ------------------------------------------------------------------ actions
    def _back(self):
        if self.view is not None:
            self.view, self.note = None, ""
            self._build()
            return
        if hasattr(self.back, "is_resuming"):
            self.back.is_resuming = True
        self.game.change_state(self.back)
        self.show(["You stepped back from the Purify Chamber."])

    def _open(self, i):
        self.view, self.note = i, ""
        self._build()

    def _pick(self, then, want=None):
        """Pick a Pokemon from your party or the PC (Jordan 11-21: PC too). then(src, mon): src ("party", i) or ("pc", slot)."""
        from src.states.systems.pick_list import PickListState
        story = self.game.story_manager
        has_pc = any(p is not None and (want is None or want(p)) for p in story.pc_pokemon)

        def where(v):
            if v == "party":
                self._pick_party(then)
            elif v == "pc":
                self._pick_pc(then, want, 0)
        if not has_pc:
            self._pick_party(then)
            return
        self.game.change_state(PickListState(self.game, self, "FROM WHERE?", [("YOUR PARTY", "party"), ("THE PC", "pc")], where))

    def _pick_party(self, then):
        from src.states.systems import PokemonPartyMenuState

        def chose(i):
            self.game.change_state(self)
            team = self.game.story_manager.player_team
            if 0 <= i < len(team) and team[i]:
                then(("party", i), team[i])

        self.game.change_state(PokemonPartyMenuState(self.game, previous_state=self, context="use_item", on_select=chose,
                                                     on_cancel=lambda: self.game.change_state(self)))

    PC_PAGE = 10

    def _pick_pc(self, then, want, page):
        """The PC's Pokemon that fit, ten to a page (MORE for the next)."""
        from src.states.systems.pick_list import PickListState
        story = self.game.story_manager
        can = [(i, p) for i, p in enumerate(story.pc_pokemon) if p is not None and getattr(p, "id", 0) and (want is None or want(p))]
        part = can[page * self.PC_PAGE:(page + 1) * self.PC_PAGE]
        rows = [(f"{p.display_name.upper()} Lv{p.level}", i) for i, p in part]
        if (page + 1) * self.PC_PAGE < len(can):
            rows.append(("MORE...", "__more"))

        def chose(v):
            if v == "__more":
                self._pick_pc(then, want, page + 1)
            elif v is not None:
                then(("pc", v), story.pc_pokemon[v])
        self.game.change_state(PickListState(self.game, self, f"FROM THE PC ({page + 1})", rows, chose))

    def _leave(self, src):
        """The picked Pokemon leaves where it was (it's in the chamber now)."""
        story = self.game.story_manager
        kind, i = src if isinstance(src, tuple) else ("party", src)
        if kind == "pc":
            story.pc_pokemon[i] = None
            return True
        return self._leave_party(i)

    def _leave_party(self, i):
        team = self.game.story_manager.player_team
        if len([p for p in team if p]) <= 1:
            self.note = "You can't leave yourself without a Pokemon!"
            return False
        team.pop(i)
        return True

    def _shadow_in(self):
        story = self.game.story_manager

        def go(src, mon):
            if not story.is_shadow(mon):
                self.note = "Only a Shadow Pokemon goes in the middle."
            else:
                said = pc.put_shadow(self.game, self.view, mon)
                if said:
                    self.note = " ".join(said)
                elif self._leave(src):
                    self.note = f"{self._name(story._pokemon_record(mon))} went into the chamber."
                    if pc.is_open(pc.sets(story)[self.view]["shadow"]):
                        self.note = "The nine sets' flow poured into XD001 - its heart opened at once!"
                else:
                    pc.sets(story)[self.view]["shadow"] = None
            self._build()
        self._pick(go, want=story.is_shadow)

    def _ring_in(self):
        story = self.game.story_manager

        def go(src, mon):
            if story.is_shadow(mon):
                self.note = "Shadow Pokemon go in the middle, not the ring."
            elif getattr(mon, "is_egg", False) or getattr(mon, "unhatched", False):
                self.note = "An Egg can't go in the chamber."
            else:
                said = pc.put_ring(self.game, self.view, mon)
                if said:
                    self.note = " ".join(said)
                elif self._leave(src):
                    self.note = f"{mon.display_name.upper()} joined the ring."
                else:
                    pc.sets(story)[self.view]["ring"].pop()
            self._build()
        self._pick(go, want=lambda p: not story.is_shadow(p) and not getattr(p, "is_egg", False))

    def _home(self, mon):
        """Back to the party, or to the PC when the party's full. Returns where it went."""
        story = self.game.story_manager
        if len([p for p in story.player_team if p]) < 6:
            story.player_team.append(mon)
            return "your party"
        story.deposit_to_pc(mon)
        return "the PC"

    def _take_out(self):
        story = self.game.story_manager
        s = pc.sets(story)[self.view]
        which = len(s["ring"]) - 1 if s.get("ring") else ("shadow" if s.get("shadow") else None)
        if which is None:
            self.note = "This set is empty."
        else:
            mon = pc.take(self.game, self.view, which)
            self.note = f"{mon.display_name.upper()} went back to {self._home(mon)}."
        self._build()

    def _purify(self):
        new = pc.purify(self.game, self.view)
        if new is not None:
            to = self._home(new)
            self.note = f"{new.display_name.upper()}'s heart opened! It's no longer a Shadow Pokemon." + (" (Sent to the PC.)" if to == "the PC" else "")
            if int(new.id) == 249:
                self.note += " It can learn Feather Dance and Psycho Boost now."
        self._build()

    # ------------------------------------------------------------------ drawing
    def _name(self, rec):
        if not rec:
            return "-"
        if rec.get("nickname"):
            return str(rec["nickname"]).upper()
        raw = self.game.loader.fetch_specific(int(rec["id"])) or {}
        n = str(raw.get("name", "?")).upper()
        return n[7:] if n.startswith("SHADOW ") else n

    def _icon(self, rec, size):
        key = (id(rec), size)
        if key not in self._icons:
            img = None
            try:
                img = self.game.story_manager._load_pokemon(rec, self.game.loader).image
            except Exception:
                img = None
            if img is not None:
                img = trimmed(img)
                k = size / max(img.get_size())
                img = pygame.transform.scale(img, (max(1, int(img.get_width() * k)), max(1, int(img.get_height() * k))))
            self._icons[key] = img
        return self._icons[key]

    def start(self):
        self._build()

    def handle_events(self, events):
        for e in events:
            if e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE:
                self._back()

    def update(self):
        if self.view is not None:
            s = pc.sets(self.game.story_manager)[self.view]
            self.angle += 0.6 + 0.5 * max(0, pc.flow(self.game, s))

    def _ring(self, screen, s, cx, cy, rad, angle, mon, orb):
        """A set's ring: the Shadow Pokemon in its dark orb (its heart's gauge round it), the others on the circle."""
        maxed = pc.tempo_max(self.game, s)
        line = rpg.GOLD_LIGHT if maxed else (150, 120, 220)
        if maxed:
            rpg.shine(screen, (cx, cy), int(rad * 1.5), rpg.GOLD)
        flat = 0.62   # (seen from a little above)
        ring = pygame.Rect(cx - rad, cy - int(rad * flat), rad * 2, int(rad * flat) * 2)
        pygame.draw.ellipse(screen, (40, 28, 66), ring.move(0, 5), 6)
        pygame.draw.ellipse(screen, line, ring, 3)
        spots = []
        for k, rec in enumerate((s.get("ring") or [])[:4]):
            a = math.radians(angle + k * 90)
            spots.append((math.sin(a), cx + int(rad * math.cos(a)), cy + int(rad * flat * math.sin(a)), rec))

        def others(front):
            for deep, x, y, rec in sorted(spots, key=lambda p: p[0]):
                if (deep >= 0) != front:
                    continue
                size = int(mon * (0.86 + 0.14 * deep))
                pygame.draw.ellipse(screen, (30, 20, 50), (x - size // 2, y - size // 7, size, size // 3))
                pygame.draw.ellipse(screen, line, (x - size // 2, y - size // 7, size, size // 3), 1)
                ic = self._icon(rec, size)
                if ic is not None:
                    screen.blit(ic, ic.get_rect(midbottom=(x, y + size // 8)))
        others(False)
        glow = 0.5 + 0.5 * math.sin(pygame.time.get_ticks() / 380)
        for r in range(orb, 4, -max(2, orb // 14)):
            k = 1 - r / orb
            pygame.draw.circle(screen, (int(24 + 70 * k + 16 * glow * k), int(12 + 26 * k), int(46 + 110 * k + 24 * glow * k)), (cx, cy), r)
        pygame.draw.circle(screen, (84, 60, 130), (cx, cy), orb, 2)
        if s.get("shadow"):
            ic = self._icon(s["shadow"], int(orb * 1.5))
            if ic is not None:
                screen.blit(ic, ic.get_rect(center=(cx, cy)))
            sh = s["shadow"].get("shadow") or {}
            share = max(0, int(sh.get("gauge", 0))) / max(1, int(sh.get("max", 1)))
            rim = pygame.Rect(0, 0, orb * 2 + 12, orb * 2 + 12)
            rim.center = (cx, cy)
            pygame.draw.arc(screen, (60, 44, 90), rim, 0, 2 * math.pi, max(3, orb // 12))
            if share > 0:
                pygame.draw.arc(screen, (190, 96, 240), rim, math.pi / 2, math.pi / 2 + 2 * math.pi * min(1, share), max(3, orb // 12))
        others(True)

    def _draw_set(self, screen, b):
        s, r, f = pc.sets(self.game.story_manager)[b.index], b.rect, self.game.assets.fonts
        maxed, lit = pc.tempo_max(self.game, s), b.active or r.collidepoint(pygame.mouse.get_pos())
        rpg.gilded_frame(screen, r, rpg.GOLD if maxed else ACCENT, fill=theme.mix(ACCENT, rpg.LEATHER, 0.72) if lit else rpg.LEATHER, gems=lit or maxed)
        self._ring(screen, s, r.x + 118, r.centery + 6, 72, b.index * 20, 44, 30)
        x = r.x + 214
        rpg.gold_text(screen, f"SET {b.index + 1}", f["label"], x, r.y + 40, color=rpg.GOLD_LIGHT)
        name = self._name(s.get("shadow")) if s.get("shadow") else "Empty"
        rpg.ink_text(screen, name, f["label"] if f["label"].size(name)[0] < r.right - x - 14 else f["caption"], x, r.y + 78,
                     color=rpg.INK if s.get("shadow") else rpg.INK_DIM)
        words = "MAX TEMPO" if maxed else "Its heart is open!" if pc.is_open(s.get("shadow")) else f"Ring {len(s.get('ring') or [])} / 4"
        rpg.ink_text(screen, words, f["caption"], x, r.y + 112, color=rpg.GOLD_LIGHT if maxed or pc.is_open(s.get("shadow")) else rpg.INK_DIM)

    def draw(self):
        screen = self.game.screen
        f = self.game.assets.fonts
        w, h = screen.get_size()
        rpg.page(screen, ACCENT, "PURIFY CHAMBER" if self.view is None else f"PURIFY CHAMBER - SET {self.view + 1}", f["button"])
        if self.view is None:
            best = pc.best_circle(self.game)
            msg = "All nine sets at Max Tempo! XD001 could go in now." if best else "Four in a ring, each strong against the next, gives Max Tempo."
            rpg.ink_text(screen, msg, f["label"], w // 2, h - 34, align="center", color=rpg.GOLD_LIGHT if best else rpg.INK_DIM)
            self.game.ui_manager.draw(screen)
            return
        s = pc.sets(self.game.story_manager)[self.view]
        maxed = pc.tempo_max(self.game, s)
        stage = pygame.Rect(32, 84, 800, 466)
        rpg.gilded_frame(screen, stage, rpg.GOLD if maxed else ACCENT)
        inner = stage.inflate(-24, -24)
        screen.blit(rpg.material(inner.size, "crystal", (58, 40, 96)), inner)
        shade = pygame.Surface(inner.size, pygame.SRCALPHA)
        shade.fill((14, 8, 30, 120))
        screen.blit(shade, inner)
        pygame.draw.rect(screen, rpg.GOLD_DARK, inner, 2)
        clip = screen.get_clip()
        screen.set_clip(inner)
        self._ring(screen, s, inner.centerx, inner.centery + 26, 250, self.angle, 140, 96)
        screen.set_clip(clip)
        side = pygame.Rect(stage.right + 16, stage.y, w - 32 - stage.right - 16, stage.h)
        rpg.gilded_frame(screen, side, ACCENT)
        shadow, x, y = s.get("shadow"), side.x + 28, side.y + 40
        rpg.gold_text(screen, "IN THE MIDDLE", f["caption"], x, y, color=rpg.GOLD_LIGHT)
        rpg.ink_text(screen, self._name(shadow) if shadow else "Nobody", f["s_med"], x, y + 34, color=rpg.INK if shadow else rpg.INK_DIM)
        rpg.gold_text(screen, "THE RING", f["caption"], x, y + 82, color=rpg.GOLD_LIGHT)
        ring = s.get("ring") or []
        for k in range(4):
            rpg.ink_text(screen, f"{k + 1}.  {self._name(ring[k]) if k < len(ring) else '-'}", f["label"], x, y + 114 + k * 32,
                         color=rpg.INK if k < len(ring) else rpg.INK_DIM)
        rpg.divider(screen, side.x + 24, y + 250, side.w - 48, gem=ACCENT)
        rpg.gold_text(screen, "FLOW", f["caption"], x, y + 284, color=rpg.GOLD_LIGHT)
        rpg.ink_text(screen, f"{pc.flow(self.game, s):+d}" + ("  MAX TEMPO!" if maxed else ""), f["s_med"], side.right - 28, y + 284, align="right",
                     color=rpg.GOLD_LIGHT if maxed else rpg.INK)
        if shadow:
            says = "Its heart is open: PURIFY!" if pc.is_open(shadow) else f"Its heart opens {pc.opens_by(self.game, s)} every {pc.EVERY} steps."
            rpg.wrapped(screen, says, f["label"], x, y + 326, side.w - 56, step=30, rows=3, color=rpg.INK if not pc.is_open(shadow) else rpg.GOLD_LIGHT)
        rpg.text_box(screen, (32, 560, w - 64, 66), ACCENT)
        rpg.ink_text(screen, self.note or "Put a Shadow Pokemon in the middle and others round it.", f["label"], 60, 593, color=rpg.INK if self.note else rpg.INK_DIM)
        self.game.ui_manager.draw(screen)
