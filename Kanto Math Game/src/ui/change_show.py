"""A Pokemon changing before your eyes (Jordan 12-20, UI polish 12): evolving, hatching, a fossil coming back to life. The place is
3D - where you stand, or one that suits it (src/ui/spot_stage.py) - and the Pokemon is its 2D battle picture on it.

The screens (src/states/systems/evolution_scene.py, town_services.py) keep their own phases and what they give you; this only draws
them: DECISION, START (it starts to glow), GROW (its shape swings between the old and the new, faster and faster), FLASH, REVEAL
and END. Without live 3D: the old moving backdrop (src/ui/scene_backdrop.py)."""
import math
import random

import pygame

from src.ui import rpg, spot_stage

WHITE = (255, 255, 255)
FEET = 505      # where it stands without a 3D place
WAIT = 90       # the most frames the glow waits for the place to load


def trimmed(img):
    """A picture without its empty edges."""
    if img is None:
        return None
    box = img.get_bounding_rect()
    return img.subsurface(box).copy() if box.w and box.h else img


def glow_of(img, color=WHITE):
    """Its shape in one colour of light."""
    return pygame.mask.from_surface(img, 40).to_surface(setcolor=(*color, 255), unsetcolor=(0, 0, 0, 0))


def _ease(u):
    u = max(0.0, min(1.0, u))
    return u * u * (3 - 2 * u)


_FADES = {}


def _fade(c):
    """A round mask, whole in the middle and nothing at its rim."""
    if c not in _FADES:
        s = _FADES[c] = pygame.Surface((2 * c, 2 * c), pygame.SRCALPHA)
        s.fill((255, 255, 255, 0))
        for r in range(c, 0, -2):
            pygame.draw.circle(s, (255, 255, 255, int(255 * (1 - r / c) ** 0.8)), (c, c), r)
    return _FADES[c]


class ChangeShow:
    def __init__(self, game, before, color, types=(), place=None, hatching=False, here=True):
        """before: the picture it starts as; color: its light; types: what picks the place when yours isn't 3D; place: a spot_stage
        spec to use instead."""
        self.game, self.color, self.hatching = game, tuple(color), hatching
        self.before, self.after = trimmed(before), None
        self.t, self.waited, self.motes = 0, 0, []
        self.rng = random.Random()
        self.light = spot_stage.light(game)
        self.spot = spot_stage.where_you_stand(game) if here and place is None else None
        if self.spot is None:
            spec = place if place and spot_stage.usable(game, place) else spot_stage.for_types(game, types)
            try:
                self.spot = spot_stage.Spot(game, spec) if spec else None
            except Exception as e:
                print(f"Change show: {e}")
                self.spot = None
        self.flat = None
        if self.spot is None:
            self._go_flat()
        self._sized = {}

    def _go_flat(self):
        from src.ui.scene_backdrop import SceneBackdrop
        self.spot = None
        self.flat = SceneBackdrop((self.game.width, self.game.height), hatching=self.hatching)

    def update(self):
        """One frame on. False while the place is still loading (the screen's clock waits, a moment at most)."""
        self.t += 1
        if self.flat is not None:
            self.flat.update()
            return True
        if not self.spot.ready:
            self.waited += 1
            try:
                self.spot.step(0.02)
            except Exception as e:
                print(f"Change show: {e}")
                self._go_flat()
                return True
            if self.waited > WAIT:
                self._go_flat()
                return True
            return False
        return True

    def release(self):
        if self.spot is not None:
            self.spot.release()

    # ---------------------------------------------------------------- the pieces
    def _tall(self, img):
        """How tall it stands on the screen: its own picture's size, kept between small and big (what it becomes, a little bigger)."""
        lo, hi = (165, 235) if img is self.before else (205, 315)
        return max(lo, min(hi, img.get_height()))

    def _at_size(self, name, img, h):
        h = max(2, int(h) // 2 * 2)
        key = (name, h)
        got = self._sized.get(key)
        if got is None:
            if len(self._sized) > 60:
                self._sized.clear()
            got = self._sized[key] = pygame.transform.scale(img, (max(1, round(img.get_width() * h / img.get_height())), h))
        return got

    def _place(self, screen, near, turn, dark):
        """The 3D place (or the backdrop); returns where its feet are."""
        W, H = screen.get_size()
        if self.spot is not None and self.spot.ready:
            tint = self.light or (1.0, 1.0, 1.0)
            if dark:
                tint = tuple(c * (1 - dark * k) for c, k in zip(tint, (0.72, 0.68, 0.5)))
            try:
                p = self.spot.point()
                pic = self.spot.draw((W, H), turn=turn, near=near, tint=tint, shadows=[p], aim=(0.0, -0.75))
                screen.blit(pic, (0, 0))
                q = self.spot.on_screen(p)
                if q:
                    return int(q[0]), int(q[1])
            except Exception as e:
                print(f"Change show: {e}")
                self._go_flat()
        if self.flat is not None:
            self.flat.draw(screen, (W // 2, FEET - 140))
            if dark:
                veil = pygame.Surface((W, H), pygame.SRCALPHA)
                veil.fill((8, 6, 30, int(120 * dark)))
                screen.blit(veil, (0, 0))
        else:   # (still loading)
            screen.fill((16, 12, 22))
        return W // 2, FEET

    def _rays(self, screen, at, k, length=760):
        """Light turning round behind it, strength k."""
        if k <= 0.02:
            return
        size = 2 * 380   # (drawn at half size: soft, and cheap)
        lay = pygame.Surface((size // 2, size // 2), pygame.SRCALPHA)
        c = size // 4
        spin = self.t / 34
        for r in range(c, 6, -6):
            pygame.draw.circle(lay, (*self.color, int(150 * k * (1 - r / c) ** 2)), (c, c), r)
        beams = pygame.Surface(lay.get_size(), pygame.SRCALPHA)
        for i in range(12):
            a0 = spin + i * math.pi / 6
            a1 = a0 + math.pi / 6 * (0.34 + 0.12 * math.sin(self.t / 9 + i))
            col = self.color if i % 2 else WHITE
            pygame.draw.polygon(beams, (*col, int(120 * k)), [(c, c), (c + math.cos(a0) * c, c + math.sin(a0) * c),
                                                         (c + math.cos(a1) * c, c + math.sin(a1) * c)])
        fade = _fade(c)
        beams.blit(fade, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)   # (out to nothing at the rim)
        lay.blit(beams, (0, 0))
        big = pygame.transform.smoothscale(lay, (length, length))
        screen.blit(big, big.get_rect(center=at))

    def _rings(self, screen, at, k):
        """Rings of light running out along the ground."""
        lay = pygame.Surface((720, 200), pygame.SRCALPHA)
        for i in range(3):
            u = (self.t / 26 + i / 3) % 1.0
            r = pygame.Rect(0, 0, int(60 + 640 * u), int(16 + 170 * u))
            r.center = (360, 100)
            pygame.draw.ellipse(lay, (*(WHITE if i % 2 else self.color), int(150 * k * (1 - u))), r, 4)
        screen.blit(lay, lay.get_rect(center=at))

    def _sparks(self, screen, at, mode, tall):
        """Lights drawn in to it (mode "in"), or bursting out of it ("out")."""
        want = 46
        while len(self.motes) < want:
            self.motes.append([self.rng.uniform(0, 6.28), self.rng.uniform(0.15, 1.0), self.rng.uniform(0.010, 0.026),
                               self.rng.choice((3, 4, 5, 7))])
        cy = at[1] - tall // 2
        for m in self.motes:
            if mode == "in":
                m[1] -= m[2]
                m[0] += 0.045
                if m[1] <= 0.05:
                    m[1] = 1.0
            else:
                m[1] += m[2] * 1.5
                if m[1] >= 1.0:
                    m[1] = 0.1
            x = at[0] + math.cos(m[0]) * m[1] * 470
            y = cy + math.sin(m[0]) * m[1] * 270
            rpg.sparkle(screen, int(x), int(y), m[3], WHITE if m[3] % 2 else self.color)

    # ---------------------------------------------------------------- a frame
    def draw(self, screen, phase, left, whole):
        """phase with left of its whole frames to go."""
        u = 1 - left / max(1, whole)
        t = self.t
        before = self.before
        drift = 7 * math.sin(t / 90)
        if phase == "DECISION":
            at = self._place(screen, 1.0, drift, 0)
            h = self._tall(before)
            img = self._at_size("b", before, h)
            screen.blit(img, img.get_rect(midbottom=(at[0], at[1] + int(3 * math.sin(t / 12)))))
            return
        if phase == "START":
            k = _ease(u)
            at = self._place(screen, 1.0 - 0.10 * k, drift, 0.75 * k)
            h = self._tall(before)
            mid = (at[0], at[1] - int(h) // 2)
            self._rays(screen, mid, 0.6 * k)
            self._sparks(screen, at, "in", h)
            rock = math.sin(t * 0.9) * (11 if self.hatching else 0) * (0.4 + k)   # (the Egg rocks)
            img = self._at_size("b", before, h).copy()
            img.blit(self._light(img, int(255 * k)), (0, 0))
            if rock:
                img = pygame.transform.rotate(img, rock)
            screen.blit(img, img.get_rect(midbottom=at))
            return
        if phase == "GROW":
            at = self._place(screen, 0.90 - 0.14 * u, drift, 0.75 + 0.15 * u)
            hb = self._tall(before)
            after = self.after or before
            ha = self._tall(after)
            swing = 0.5 - 0.5 * math.cos((1.2 * u + 4.6 * u ** 2.6) * 2 * math.pi)   # (slow at first, then a blur)
            show, h = ("a", ha) if swing > 0.5 else ("b", hb)
            pulse = 0.62 + 0.38 * abs(swing - 0.5) * 2
            img = self._at_size("w" + show, self._white(show, after if show == "a" else before), h * pulse)
            mid = (at[0], at[1] - int(max(hb, ha)) // 2)
            self._rays(screen, mid, 0.6 + 0.4 * u, 760 + int(320 * u))
            self._rings(screen, at, 0.5 + 0.5 * u)
            self._sparks(screen, at, "in", h)
            screen.blit(img, img.get_rect(midbottom=(at[0], at[1] - int((h - h * pulse) * 0.35))))
            if left < 8:
                self._veil(screen, (8 - left) / 8)
            return
        if phase == "FLASH":
            screen.fill(WHITE)
            return
        after = self.after or before
        h = self._tall(after)
        k = _ease(u * 1.5) if phase == "REVEAL" else 1.0
        at = self._place(screen, 0.76 + 0.20 * k, drift, 0.6 * (1 - k))
        mid = (at[0], at[1] - int(h) // 2)
        self._rays(screen, mid, 1.0 - 0.45 * k)
        img = self._at_size("a", after, h)
        if k < 1:
            img = img.copy()
            img.blit(self._light(img, int(255 * (1 - k))), (0, 0))
        hop = int(abs(math.sin(u * math.pi * 3)) * 26 * (1 - u)) if phase == "END" else 0   # (glad)
        screen.blit(img, img.get_rect(midbottom=(at[0], at[1] - hop)))
        self._sparks(screen, at, "out", h)
        if phase == "REVEAL" and u < 0.35:
            self._veil(screen, 1 - u / 0.35)

    def _white(self, name, img):
        key = ("white", name)
        if key not in self._sized:
            self._sized[key] = glow_of(img)
        return self._sized[key]

    @staticmethod
    def _light(img, alpha):
        w = glow_of(img)
        w.set_alpha(alpha)
        return w

    def _veil(self, screen, k):
        v = pygame.Surface(screen.get_size())
        v.fill(WHITE)
        v.set_alpha(int(255 * max(0.0, min(1.0, k))))
        screen.blit(v, (0, 0))


def words(screen, game, text, room=0, sub=None):
    """The message along the bottom, in the Royal text box; room: pixels kept free at the right for buttons."""
    from src.ui.dialogue import wrap_text
    fonts = game.assets.fonts
    box = pygame.Rect(24, game.height - 160, game.width - 48, 136)
    rpg.text_box(screen, box)
    f = fonts["dialog"]
    rows = wrap_text(text, f, box.w - 96 - room)[:2]
    lh = int(f.get_linesize() * 1.15)
    y = box.centery - lh * (len(rows) - 1) // 2
    for k, row in enumerate(rows):
        rpg.ink_text(screen, row, f, box.x + 48, y + k * lh)
    return box


def name_card(screen, game, mon, old=None):
    """Who it is now: its number, name and types in a gilded card at the top left."""
    fonts = game.assets.fonts
    from src.ui import theme
    name = str(getattr(mon, "display_name", None) or mon.name).upper()
    types = [str(t).upper() for t in (getattr(mon, "types", None) or [])]
    f = fonts["button"]
    small = fonts["caption"]
    line = f"{old} evolved!" if old else ""
    w = max(300, f.size(name)[0] + 70, small.size(line)[0] + 60)
    r = pygame.Rect(28, 26, w, 138 if line else 108)
    accent = rpg.type_color(types[0]) if types else rpg.here()
    rpg.gilded_frame(screen, r, accent, radius=12)
    y = r.y + 34
    if line:
        rpg.ink_text(screen, line, small, r.x + 28, y - 4, color=rpg.INK_DIM)
        y += 28
    rpg.gold_text(screen, name, f, r.x + 28, y, color=rpg.GOLD_LIGHT)
    x = r.x + 28
    for t in types:
        x += theme.type_tag(screen, t, rpg.type_color(t), small, x, y + 24, h=28) + 8
    return r
