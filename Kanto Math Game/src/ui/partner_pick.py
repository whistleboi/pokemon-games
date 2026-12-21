"""Picking your partner (Jordan 12-20, UI polish 12): the place the story hands it to you, in 3D (src/ui/spot_stage.py START: Oak's lab,
Elm's, Route 101 by Birch's bag...), the partners standing there as their battle pictures, the professor behind them. Tap one
for its card, again (or CHOOSE) to take it. The screen itself is StarterSelectionState (src/states/menus.py): this draws it and
says where things are."""
import json
import math
import os

import pygame

from src.core.sprite_paths import char_sheet
from src.ui import rpg, spot_stage, theme
from src.ui.change_show import trimmed

# Who hands them over: [walking sheet, tiles right, tiles behind].
HOSTS = {"KANTO": ["hg_ookido.png", 1.2, 1.5], "JOHTO": ["hg_doctor.png", 1.2, 1.2], "UNOVA": ["b2_bianca.png", 1.2, 1.5],
         "KALOS": ["kx_tierno.png", 1.2, 1.7], "ALOLA": ["al_kukui.png", 1.2, 1.7], "GALAR": ["gl_leon.png", 1.2, 1.7],
         "HISUI": ["hi_laventon.png", 1.2, 1.5], "PALDEA": ["pd_clavell_scarlet.png", 1.2, 1.7]}
FLAT = {"ORRE": ("orre_ground/32.png", "orre_top/32.png")}   # (a place that's only a picture: the Outskirt Stand)
_INFO = {}


def dex_info(pid):
    if not _INFO:
        try:
            _INFO.update(json.load(open(os.path.join("assets", "data", "dex_info.json"), encoding="utf-8")))
        except (OSError, ValueError):
            _INFO["?"] = {}
    return _INFO.get(str(pid)) or {}


class PartnerPick:
    def __init__(self, state):
        self.state, self.game = state, state.game
        W, H = self.game.width, self.game.height
        self.panel = pygame.Rect(24, H - 160, W - 48, 136)
        self.choose = pygame.Rect(self.panel.right - 236, self.panel.centery - 33, 204, 66)
        self.pics, self.rects = {}, []
        self.at, self.lean, self.t = 0.0, 0.0, 0
        self.spot, self.flat, self.host = None, None, None
        self.light = None
        spec = None if state.room else spot_stage.START.get(state.region)
        if spec is not None and spot_stage.usable(self.game, spec):
            try:
                self.spot = spot_stage.Spot(self.game, spec)
                if not spec.get("indoor"):
                    from src.world import day_light
                    self.light = day_light.light(self.game, state.region)
            except Exception as e:
                print(f"Partner place: {e}")
        if self.spot is None and not state.room:
            self.flat = self._flat_place(state.region)
        who = HOSTS.get(state.region)
        if who and self.spot is not None:
            try:
                sheet = pygame.image.load(char_sheet(self.game, who[0])).convert_alpha()
                self.host = (trimmed(sheet.subsurface((0, 0, sheet.get_width() // 4, sheet.get_height() // 4))), who[1], who[2])
            except (pygame.error, OSError, ValueError, TypeError):
                self.host = None

    def _flat_place(self, region):
        """No 3D here: the place's own picture (Orre), else the region's lab or field."""
        W, H = self.game.width, self.game.height
        tiles = os.path.join(self.game.assets.assets_dir, "graphics", "tiles")
        try:
            if region in FLAT:
                pics = [pygame.image.load(os.path.join(tiles, *f.split("/"))).convert_alpha() for f in FLAT[region]
                        if os.path.exists(os.path.join(tiles, *f.split("/")))]
                pic = pygame.Surface(pics[0].get_size())
                for p in pics:
                    pic.blit(p, (0, 0))
                crop = pygame.Rect(0, 0, 512, 288)
                crop.center = (pic.get_width() // 2 - 20, pic.get_height() // 2 + 70)
                return pygame.transform.scale(pic.subsurface(crop.clamp(pic.get_rect())), (W, H))
        except (pygame.error, OSError, ValueError):
            pass
        a = self.game.assets
        name = {"KANTO": "battle_oaklab.png", "JOHTO": "battle_elmlab.png"}.get(region)
        raw = (a.get_background(name) if name else None) or a.get_generic_background("battle_field")
        return pygame.transform.scale(raw, (W, H)) if raw else None

    def release(self):
        if self.spot is not None:
            self.spot.release()

    # ---------------------------------------------------------------- where they are
    def _shown(self):
        s = self.state
        return s.selected_idx if s.selected_idx != -1 else s.preview_idx

    def _rights(self):
        n = len(self.state.starters)
        return [(i - (n - 1) / 2) * (2.35 if n > 2 else 2.8) for i in range(n)]

    def update(self):
        self.t += 1
        if self.spot is not None and not self.spot.ready:
            try:
                self.spot.step(0.03)
            except Exception as e:
                print(f"Partner place: {e}")
                self.spot, self.flat = None, self._flat_place(self.state.region)
        i = self._shown()
        want = self._rights()[i] if 0 <= i < len(self.state.starters) else 0.0
        self.at += (want * 0.4 - self.at) * 0.14
        self.lean += ((1.0 if i >= 0 else 0.0) - self.lean) * 0.12

    def hit(self, pos):
        """The partner under a tap, or -1."""
        order = sorted(range(len(self.rects)), key=lambda i: i != self._shown())
        return next((i for i in order if self.rects[i].inflate(24, 24).collidepoint(pos)), -1)

    def nav_rects(self):
        s = self.state
        if s.selection_complete or not s.starters:
            return []
        if s.selected_idx != -1:
            return [r for r in s.answer_btn_rects if r.w] if s.math_buttons_ready else []
        edge = pygame.Rect(0, 0, self.game.width, self.panel.y)
        return [r.clip(edge) for r in (self.rects or s.ball_rects) if r.clip(edge).w > 20] + ([self.choose] if s.preview_idx != -1 else [])

    # ---------------------------------------------------------------- drawing
    def _pic(self, i, h, dim):
        p = self.state.starters[i]
        key = (i, h, dim)
        if key not in self.pics:
            if len(self.pics) > 80:
                self.pics.clear()
            raw = self.pics.get(("raw", i)) or trimmed(p.image)
            self.pics[("raw", i)] = raw
            img = pygame.transform.scale(raw, (max(1, round(raw.get_width() * h / raw.get_height())), h))
            if dim:
                img.fill((150, 146, 166, 255), special_flags=pygame.BLEND_RGBA_MULT)
            self.pics[key] = img
        return self.pics[key]

    def draw_place(self, screen):
        W, H = screen.get_size()
        s = self.state
        shown = self._shown()
        n = len(s.starters)
        live = self.spot is not None and self.spot.ready
        points, feet, unit = [], [], 140.0
        if live:
            points = [self.spot.point(r, -0.8 if s.selection_complete and i == shown else 0.0) for i, r in enumerate(self._rights())]
            pts = [p for i, p in enumerate(points) if not s.selection_complete or i == shown]
            host = []
            if self.host:
                img, right, back = self.host
                host = [(img, self.spot.point(right, back), 1.75)]
            pic = self.spot.draw((W, H), near=1.0 - 0.10 * self.lean, tint=self.light, shadows=pts + [h[1] for h in host],
                                 aim=(self.at, -0.45), sprites=host)
            screen.blit(pic, (0, 0))
            feet = [self.spot.on_screen(p) or (W // 2, 480) for p in points]
            unit = self.spot.scale(points[0]) if points else unit
        elif self.flat is not None:
            screen.blit(self.flat, (0, 0))
            feet = [(int(W / 2 + r * 122), 500) for r in self._rights()]
            for x, y in feet:
                shade = pygame.Surface((150, 34), pygame.SRCALPHA)
                pygame.draw.ellipse(shade, (0, 0, 0, 80), shade.get_rect())
                screen.blit(shade, shade.get_rect(center=(x, y - 4)))
        else:   # (the place is still loading)
            rpg.leather_background(screen, rpg.region_color(s.region))
            feet = [(int(W / 2 + r * 140), 500) for r in self._rights()]
        self.rects = []
        if not n:
            return
        tallest = max(p.image.get_bounding_rect().h or 1 for p in s.starters)
        for i, (x, y) in enumerate(feet):
            own = s.starters[i].image.get_bounding_rect().h or 1
            h = max(20, int(unit * 1.55 * (0.45 + 0.55 * own / tallest)) // 2 * 2)
            out = shown != -1 and i != shown
            if s.selection_complete and i != shown:
                self.rects.append(pygame.Rect(0, 0, 0, 0))
                continue
            bob = int(3 * math.sin(self.t / 11 + i * 1.9))
            if i == shown and s.selection_complete:
                bob = -int(abs(math.sin(self.t / 7)) * 22)
            img = self._pic(i, h, out)
            r = img.get_rect(midbottom=(int(x), int(y) + min(0, bob) if s.selection_complete else int(y)))
            if i == shown:
                rpg.shine(screen, (r.centerx, r.centery), max(120, int(h * 0.75)), rpg.type_color((s.starters[i].types or ["NORMAL"])[0]))
            if not s.selection_complete:   # (breathing: its feet stay put)
                img = pygame.transform.scale(img, (r.w, r.h + bob))
                r = img.get_rect(midbottom=r.midbottom)
            screen.blit(img, r)
            self.rects.append(r)
            if i == shown and s.selection_complete:
                for k in range(10):
                    a = self.t / 20 + k * 0.63
                    rpg.sparkle(screen, int(r.centerx + math.cos(a) * r.w * 0.8), int(r.centery + math.sin(a * 1.3) * r.h * 0.65), 4 + k % 3 * 2)

    def _names(self, screen):
        """A small plate under each: who it is, before you look closer."""
        s, f = self.state, self.game.assets.fonts["caption"]
        rects = self.rects if not s.room else s.ball_rects
        for i, r in enumerate(rects):
            if s.room or not r.w:
                continue
            p = s.starters[i]
            name = str(getattr(p, "display_name", None) or p.name).upper()
            w = f.size(name)[0] + 40
            box = pygame.Rect(0, 0, w, 32)
            box.midtop = (r.centerx, min(r.bottom + 4, self.panel.y - 38))
            col = rpg.type_color((p.types or ["NORMAL"])[0])
            rpg.enamel(screen, box, col, lit=i == s.preview_idx)
            rpg.ink_text(screen, name, f, box.centerx, box.centery, align="center")

    def _card(self, screen):
        """The one you're looking at: name, types, what it is, and CHOOSE."""
        s, fonts = self.state, self.game.assets.fonts
        p = s.starters[s.preview_idx]
        types = [str(t).upper() for t in (p.types or [])]
        rpg.text_box(screen, self.panel, accent=rpg.type_color(types[0]) if types else None)
        x, y = self.panel.x + 40, self.panel.y + 42
        name = str(getattr(p, "display_name", None) or p.name).upper()
        rpg.gold_text(screen, name, fonts["med"], x, y, color=rpg.GOLD_LIGHT)
        tx = x
        for t in types:
            tx += theme.type_tag(screen, t, rpg.type_color(t), fonts["caption"], tx, self.panel.y + 78, h=30) + 8
        info = dex_info(p.id)
        mid = self.panel.x + 420
        rows = [f"The {info['kind']} Pokémon" if info.get("kind") else f"A {types[0].title() if types else ''}-type Pokémon"]
        if info.get("height"):
            rows.append(f"{info['height']} m tall, {info['weight']} kg")
        rows.append("Tap it again to choose it, or look at another.")
        for k, row in enumerate(rows):
            rpg.ink_text(screen, row, fonts["label"] if k == 0 else fonts["caption"], mid, self.panel.y + 36 + k * 32,
                         color=rpg.INK if k == 0 else rpg.INK_DIM)
        rpg.plate(screen, self.choose, "CHOOSE", fonts["button"], accent=(90, 190, 110), gem=True)

    def _questions(self, screen):
        """Its questions: the sum on the left, the three answers on the right."""
        s, fonts = self.state, self.game.assets.fonts
        box = self.panel
        rpg.text_box(screen, box)
        name = s.starters[s.selected_idx].name
        left = s.questions_needed - s.questions_correct
        msg = f"{left} more to win over {name}!" if s.questions_correct else f"Answer {left} to befriend {name}!"
        half = pygame.Rect(box.x + 24, box.y + 20, int(box.w * 0.44), box.h - 40)
        rpg.ink_text(screen, msg, fonts["label"] if fonts["label"].size(msg)[0] < half.w else fonts["caption"], half.centerx, half.y + 16,
                     align="center", color=rpg.INK_DIM)
        theme.math_text(screen, s.problem_str, fonts["big"], half.centerx, half.centery + 18, color=rpg.INK)
        mouse = pygame.mouse.get_pos()
        for r, opt in zip(s.answer_btn_rects, s.options):
            rpg.enamel(screen, r, rpg.region_color(s.region), lit=r.collidepoint(mouse))
            theme.answer_text(screen, str(opt), fonts["num"], r.centerx, r.centery, color=rpg.INK)

    def answer_rects(self):
        right = pygame.Rect(self.panel.x + int(self.panel.w * 0.47), self.panel.y, int(self.panel.w * 0.53), self.panel.h)
        w = (right.w - 28 - 2 * 14) // 3
        return [pygame.Rect(right.x + i * (w + 14), right.y + 24, w, right.h - 48) for i in range(3)]

    def draw(self, screen):
        s, fonts = self.state, self.game.assets.fonts
        if not s.room:
            self.draw_place(screen)
        if not s.selection_complete and s.starters:
            self._names(screen)
        if not s.selection_complete:
            rpg.ribbon(screen, self.game.width // 2, 16, "CHOOSE YOUR PARTNER", fonts["button"], rpg.region_color(s.region), min_w=420, h=50)
        if s.selected_idx != -1 and not s.selection_complete:
            if s.problem_str:
                self._questions(screen)
        elif s.preview_idx != -1 and not s.selection_complete:
            self._card(screen)
        else:
            s.dialogue_box.draw(screen)
        if s.feedback_timer > 0 and not s.selection_complete:
            rpg.ribbon(screen, self.game.width // 2, self.panel.y - 70, s.feedback_text, fonts["button"], rpg.region_color(s.region), min_w=260, h=46)
