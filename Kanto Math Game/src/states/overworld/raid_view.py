"""A Max Raid fought at its den with battles on the map (Options > BATTLE STYLE: OVERWORLD) - its own view (Jordan 12-07:
"for overworld dynamax battles, have a new 3rd person perspective that kind of looks like classic. overworld sprites from
behind, using the classic battle animations", with Sword/Shield's raid screen as the picture; "could purple swirling clouds
be added").

The classic battle screen (src/vfx/renderer.py, its animations and boxes) in a raid arena of its own (the map's textures
clipped through a camera that low, Jordan 12-07: "warp them to a new arena"), purple clouds swirling over it, the giant
facing you in the middle, your Pokemon from behind in front, you beside it and your three helpers at the sides - every one
its walking sprite (their back for your side). The renderer asks this view for the sprites and spots through
src/vfx/animations.LOOK while its battle is on screen; anywhere else nothing changes."""
import math
import random

import pygame

from src.utils import Utils

PERSON_NEAR = 0.23   # (a person beside your Pokemon, share of the screen's height)
PERSON_FAR = 0.17    # (a helper at the side)
PERSON_BACK = 0.13   # (the helper further back)
GIANT = 0.47         # (the boss: share of the screen's height)
SPOTS = {            # (feet: share of the width, share of the height; the field ends at the text box, 0.75)
    "opponent": (0.58, 0.55),
    "player": (0.42, 0.77),
}
HELPERS = [          # (trainer's feet, their Pokemon's feet, person height)
    ((0.06, 0.70), (0.14, 0.70), PERSON_FAR),
    ((0.92, 0.50), (0.85, 0.50), PERSON_BACK),    # (right, further back: above your HP box)
    ((0.36, 0.56), (0.30, 0.56), PERSON_BACK),
]
YOU = ((0.25, 0.80), PERSON_NEAR)


def _crop(img):
    if img is None:
        return None
    box = img.get_bounding_rect()
    return img.subsurface(box).copy() if box.w and box.h else None


def _metres(mon):
    from src.states.overworld import dungeon
    dungeon.follower_height(mon, pygame.Surface((1, 1)), 1)   # (loads the heights)
    try:
        pid = int(getattr(mon, "id", 0) or 0)
        base = int(getattr(mon, "meta_id", 0) or getattr(mon, "species_id", 0) or 0)
    except (TypeError, ValueError):
        return 1.0
    return dungeon._DEX_H.get(pid) or dungeon._DEX_H.get(base) or 1.0


class RaidView:
    GIANT, SPOTS, HELPERS, YOU = GIANT, SPOTS, HELPERS, YOU   # (a view of its own may set its own: titan_view.py)

    def __init__(self, play, den, battle):
        self.play, self.den, self.battle, self.game = play, den, battle, play.game
        self._cache = {}
        rng = random.Random(7)
        self.clouds = [(rng.uniform(0, 6.283), rng.uniform(0.15, 1.0), rng.uniform(70, 170), rng.uniform(0.25, 0.6) * rng.choice((-1, 1)),
                        rng.randrange(3)) for _ in range(34)]   # (angle, ring, size, speed, shade)
        self._puffs = None

    # ---------------------------------------------------------------- hooks the renderer asks (src/vfx/animations.LOOK)
    def active(self):
        return self.game.current_state is self.battle

    def _scaled(self, key, img, height):
        img = _crop(img)
        if img is None:
            return None
        got = self._cache.get(key)
        if got is not None and got[0] == (img.get_size(), height):
            return got[1]
        k = height / max(1, img.get_height())
        out = pygame.transform.scale(img, (max(1, int(img.get_width() * k)), max(1, int(height))))
        self._cache[key] = ((img.get_size(), height), out)
        return out

    def _mon_img(self, mon, facing, person):
        """A Pokemon's walking sprite (its back when facing (0, -1)), its height by its real one beside a person."""
        img = self.play._follower_img(mon, facing) if mon is not None else None
        if img is None:
            return None
        h = self.game.height * person * max(0.45, min(1.5, _metres(mon) / 1.6))
        return self._scaled(("mon", id(mon), facing, (pygame.time.get_ticks() // 160) % 4), img, h)

    def sprite(self, pokemon, side):
        if side == "player":
            return self._mon_img(pokemon, (0, -1), PERSON_NEAR * 1.15)
        img = self.play._follower_img(pokemon, (0, 1))
        if img is None and int(getattr(pokemon, "id", 0) or 0):
            class _Look:   # (a raid boss's G-Max sheet: as the den shows it, src/states/overworld/dungeon._raid_img)
                id, form, is_shiny = int(pokemon.id), "gmax", False
            img = self.play._follower_img(_Look(), (0, 1))
        if img is None:
            return None
        return self._scaled(("foe", id(pokemon), (pygame.time.get_ticks() // 160) % 4), img, self.game.height * self.GIANT)

    def feet(self, side):
        x, y = self.SPOTS[side]
        return self.game.width * x, self.game.height * y

    # ---------------------------------------------------------------- the field
    def background(self, stage=None):
        """The raid's place: the area's own battle stage from the region's game (stage: the battle's picture - Shield's
        Wild Area stage, src/world/battle_bg) in a raid's light, as Sword/Shield fight their raids (Jordan 12-07: "use raid
        den textures from the game. the game map. not in the route map"): dimmed red-purple, the sky darkest; with no
        stage, the drawn arena below."""
        if stage is not None:
            w, h = self.game.width, self.game.height
            pic = pygame.transform.smoothscale(stage, (w, int(stage.get_height() * w / max(1, stage.get_width()))))                 if stage.get_width() != w else stage.copy()
            pic.fill((175, 110, 190), special_flags=pygame.BLEND_RGB_MULT)
            ph = pic.get_height()
            sky = pygame.Surface((w, ph), pygame.SRCALPHA)
            for y in range(0, ph, 3):
                t = y / max(1, ph)
                sky.fill((55, 8, 60, int(max(0.0, 1 - t / 0.55) * 200)), (0, y, w, 3))
            pic.blit(sky, (0, 0))
            glow = pygame.Surface((w, ph), pygame.SRCALPHA)
            cx, cy = int(w * self.SPOTS["opponent"][0]), int(h * self.SPOTS["opponent"][1])
            for r in range(int(w * 0.5), 0, -10):
                pygame.draw.ellipse(glow, (255, 60, 140, int(40 * (1 - r / (w * 0.5)) ** 2)), (cx - r, cy - r * 0.3, r * 2, r * 0.6))
            pic.blit(glow, (0, 0))
            return pic
        return self._arena()

    def _arena(self):
        """The raid's own arena, drawn once (Jordan 12-07: "warp them to a new arena for the battle to avoid clipping map
        textures"): Sword/Shield's den inside - a dark red-purple sky over a ring of rock, a stony floor running off to it,
        lit from the den's glow; no map, so nothing of the place cuts through it, and it is the same in every region."""
        w, h = self.game.width, self.game.height
        pic = pygame.Surface((w, h))
        rng = random.Random(12)
        hz = int(h * 0.40)   # (the horizon)
        for y in range(hz + 1):   # (the sky: dark at the top, glowing red-purple at the horizon)
            t = y / max(1, hz)
            pic.fill((int(28 + 110 * t ** 1.6), int(6 + 24 * t ** 2), int(40 + 70 * t ** 1.3)), (0, y, w, 1))
        for k in range(160):   # (a few faint stars of light high up)
            x, y = rng.randrange(w), rng.randrange(int(hz * 0.6))
            v = rng.randrange(90, 200)
            pic.fill((v, int(v * 0.6), v), (x, y, 2, 2))
        for layer, (col, top, step) in enumerate([((70, 22, 72), 0.62, 60), ((44, 12, 48), 0.80, 44)]):   # (the den's walls: two rows of rock)
            pts, x = [(0, hz + 6)], 0
            while x < w + step:
                pts.append((x, int(hz - rng.uniform(0.15, 1.0) * hz * (1 - top) * 1.4)))
                x += rng.randrange(step // 2, step + 1)
            pts += [(w, hz + 6)]
            pygame.draw.polygon(pic, col, pts)
        for y in range(hz, h):   # (the floor: lit near the den, darker toward you)
            t = (y - hz) / max(1, h - hz)
            pic.fill((int(120 - 60 * t), int(46 - 20 * t), int(104 - 46 * t)), (0, y, w, 1))
        for k in range(260):   # (stones and cracks, smaller further off)
            t = rng.random() ** 1.8
            y = int(hz + 4 + t * (h - hz))
            size = 3 + t * 26
            x = rng.randrange(-20, w + 20)
            shade = rng.choice(((70, 26, 66), (150, 70, 130), (52, 18, 50)))
            pygame.draw.ellipse(pic, shade, (x, y, int(size * rng.uniform(1.2, 2.4)), int(size * 0.45)))
        wash = pygame.Surface((w, h), pygame.SRCALPHA)   # (the light: from the den, bright round the giant)
        cx, cy = int(w * self.SPOTS["opponent"][0]), int(h * self.SPOTS["opponent"][1])
        for r in range(int(w * 0.6), 0, -12):
            a = int(55 * (1 - r / (w * 0.6)) ** 2)
            pygame.draw.ellipse(wash, (255, 70, 150, a), (cx - r, cy - r * 0.35, r * 2, r * 0.7))
        pic.blit(wash, (0, 0))
        return pic

    def _puff(self, size, shade):
        key = (int(size), shade)
        got = self._cache.get(("puff", key))
        if got is None:
            col = [(120, 30, 150), (80, 15, 110), (175, 60, 185)][shade]
            s = int(size)
            got = pygame.Surface((s * 2, s * 2), pygame.SRCALPHA)
            for r in range(s, 0, -3):   # (soft edges: rings, fainter outward)
                a = int(150 * (1 - r / s) ** 0.8)
                pygame.draw.circle(got, (*col, a), (s, s), r)
            self._cache[("puff", key)] = got
        return got

    def draw_clouds(self, screen):
        """Purple clouds swirling round the giant (Jordan 12-07), behind everyone."""
        w, h = self.game.width, self.game.height
        cx, cy = w * self.SPOTS["opponent"][0], h * 0.30
        t = pygame.time.get_ticks() / 1000.0
        for ang, ring, size, speed, shade in self.clouds:
            a = ang + t * speed / max(0.3, ring)
            x = cx + math.cos(a) * w * 0.55 * ring
            y = cy - h * 0.06 + math.sin(a) * h * 0.18 * ring
            puff = self._puff(size * (0.8 + 0.2 * math.sin(t * 0.7 + ang)), shade)
            screen.blit(puff, puff.get_rect(center=(int(x), int(y))))
        # (a red-pink glow on the ground under the giant, as a den's light)
        glow = self._cache.get("glow")
        if glow is None:
            glow = pygame.Surface((int(w * 0.5), int(h * 0.14)), pygame.SRCALPHA)
            gw, gh = glow.get_size()
            for k in range(12, 0, -1):
                pygame.draw.ellipse(glow, (255, 60, 150, 10), (gw * (12 - k) / 24, gh * (12 - k) / 24, gw * k / 12, gh * k / 12))
            self._cache["glow"] = glow
        fx, fy = self.feet("opponent")
        screen.blit(glow, glow.get_rect(center=(int(fx), int(fy))))

    def draw_field(self, screen):
        """Over the backdrop, under the battlers: the clouds, your helpers and you, each from behind."""
        self.draw_clouds(screen)
        w, h = self.game.width, self.game.height
        drawn = []
        allies = getattr(self.battle, "raid_allies", None) or []
        for (name, sprite, mon), ((tx, ty), (mx, my), person) in zip(allies, self.HELPERS):
            if sprite:
                img = self.play._trainer_img({"sprite": sprite}, (0, -1))
                img = self._scaled(("ally", name), img, h * person)
                if img is not None:
                    drawn.append((ty, img, img.get_rect(midbottom=(int(w * tx), int(h * ty)))))
            if getattr(mon, "current_hp", 1) > 0:
                mi = self._mon_img(mon, (0, -1), person)
                if mi is not None:
                    drawn.append((my, mi, mi.get_rect(midbottom=(int(w * mx), int(h * my)))))
        play = self.play
        face = play.facing
        try:
            play.facing = (0, -1)
            me = play._player_img()
        finally:
            play.facing = face
        (yx, yy), person = self.YOU
        me = self._scaled(("you",), me, h * person)
        if me is not None:
            drawn.append((yy, me, me.get_rect(midbottom=(int(w * yx), int(h * yy)))))
        clip = screen.get_clip()
        screen.set_clip(pygame.Rect(0, 0, w, Utils.get_full_dialogue_rect(self.game).top))
        for _y, img, r in sorted(drawn, key=lambda e: e[0]):
            screen.blit(img, r)
        screen.set_clip(clip)
