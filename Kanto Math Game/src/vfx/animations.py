# [REF-0001: System Imports]
import pygame


# [REF-0016: Battle Animations]
class AnimationController:
    """Attack animations, like the games: the attacker lunges toward the foe (eased, out and back),
    and at the peak the foe is hit: it blinks and is knocked back a little. (The old version shook
    the whole screen 15 px on every attack.)"""

    LUNGE_FRAMES = 16
    HIT_AT = 6          # the lunge frame where the blow lands
    HIT_FRAMES = 18     # how long the foe blinks

    def __init__(self):
        self.lunge_timer = 0
        self.is_lunging = False
        self.lunge_side = None
        self.impact_flash = 0
        self.impact_shake = 0   # (kept for older code; the screen no longer shakes)
        self.hit_side = None
        self.hit_timer = 0

    def start_lunge(self, side):
        self.is_lunging = True
        self.lunge_side = side
        self.lunge_timer = 0

    def lunge_amount(self):
        """0..1: how far forward the attacker is (fast out, eased back)."""
        if not self.is_lunging:
            return 0.0
        t = self.lunge_timer
        if t <= self.HIT_AT:
            k = t / self.HIT_AT
            return 1 - (1 - k) ** 2
        k = (t - self.HIT_AT) / (self.LUNGE_FRAMES - self.HIT_AT)
        return max(0.0, 1 - k * k)

    def hit_visible(self, side):
        """False on the blink frames of the Pokemon that was just hit."""
        return not (self.hit_timer > 0 and self.hit_side == side and (self.hit_timer // 3) % 2 == 0)

    def knockback(self, side):
        """A small push away from the attacker while it's hit."""
        if self.hit_timer <= 0 or self.hit_side != side:
            return 0
        return int(10 * self.hit_timer / self.HIT_FRAMES)

    def update(self):
        if self.is_lunging:
            self.lunge_timer += 1
            if self.lunge_timer == self.HIT_AT:
                self.hit_side = "opponent" if self.lunge_side == "player" else "player"
                self.hit_timer = self.HIT_FRAMES
            if self.lunge_timer >= self.LUNGE_FRAMES:
                self.is_lunging = False
                self.lunge_timer = 0
        if self.hit_timer > 0:
            self.hit_timer -= 1
        if self.impact_flash > 0:
            self.impact_flash -= 1
        if self.impact_shake > 0:
            self.impact_shake -= 1


# Where each side's Pokemon stands (the battle renderer's spots), as shares of the screen.
SPOTS = {"player": (0.27, 0.69), "opponent": (0.73, 0.39)}

# Battle sprites (Jordan, 10-30, from a fan game's battle): bigger, standing on their spots. The foe's
# feet are on its platform; your Pokemon's back stands on the text box's top edge (cut a little by it,
# like the games), instead of sinking half behind it.
BATTLE_SCALE = 1.6
FOE_FEET = (0.73, 0.46)
PLAYER_FEET_X = 0.27
PLAYER_FEET_UNDER_BOX = 10  # px of your Pokemon hidden behind the text box
# Big Pokemon (Snorlax, Gyarados) stop growing at these shares of the screen's height (the visible
# part), so they stay on screen and off the foe's box.
MAX_HEIGHT = {"opponent": 0.40, "player": 0.50}


def battle_sprite(pokemon, side):
    """The Pokemon's battle sprite for a side (your side: its back), BATTLE_SCALE bigger; cached."""
    if pokemon is None:
        return None
    if side == "player":
        base = getattr(pokemon, "back_image", None)
        if base is None and getattr(pokemon, "image", None) is not None:
            base = pygame.transform.flip(pokemon.image, True, False)  # no back sprite: its front, turned
    else:
        base = getattr(pokemon, "image", None)
    if base is None:
        return None
    key = (id(base), side)
    cache = getattr(pokemon, "_battle_sprite_cache", None)
    if cache and cache[0] == key:
        return cache[1]
    w, h = base.get_size()
    screen = pygame.display.get_surface()
    room = (screen.get_height() if screen else 720) * MAX_HEIGHT[side]
    k = min(BATTLE_SCALE, room / max(1, base.get_bounding_rect().height))
    img = pygame.transform.scale(base, (max(1, int(w * k)), max(1, int(h * k))))
    try:
        pokemon._battle_sprite_cache = (key, img)
    except AttributeError:
        pass
    return img


def feet_spot(game, side):
    """Where a side's Pokemon's feet are, in pixels."""
    if side == "player":
        from src.utils import Utils
        return game.width * PLAYER_FEET_X, Utils.get_full_dialogue_rect(game).top + PLAYER_FEET_UNDER_BOX
    return game.width * FOE_FEET[0], game.height * FOE_FEET[1]


import weakref as _weakref
_FEET = _weakref.WeakKeyDictionary()   # (a picture's empty rows under its feet, measured once: it was measured every frame - the
                                       #  Checks branch's C4 profile, 85 s of a played check; 11-24)


def _feet_pad(img):
    try:
        got = _FEET.get(img)
        if got is not None and got[0] == img.get_size():
            return got[1]
        pad = img.get_height() - img.get_bounding_rect().bottom
        _FEET[img] = (img.get_size(), pad)
        return pad
    except TypeError:   # (a surface that can't be remembered: measured each time, as before)
        return img.get_height() - img.get_bounding_rect().bottom


def sprite_rect(game, img, side):
    """The rect a battle sprite is drawn in: its visible feet (not the image's empty bottom rows)
    on the side's spot."""
    fx, fy = feet_spot(game, side)
    pad = _feet_pad(img)
    return img.get_rect(midbottom=(int(fx), int(fy + pad)))


# A Dynamax or Gigantamax foe (12-07, Jordan: "could dyna/gigantamax pokemon be bigger? it would be ok for them to slide
# further back"): up to DYNAMAX_HEIGHT of the screen tall, moved right (DYNAMAX_BACK) and down only as far as needed to
# keep its head on screen (at most DYNAMAX_DROP), still standing on its platform.
DYNAMAX_HEIGHT = 0.56
DYNAMAX_BACK = 0.05
DYNAMAX_DROP = 0.08


def is_giant(pokemon):
    """A raid's Dynamax boss, or a Gigantamax one."""
    return bool(pokemon is not None and (getattr(pokemon, "raid_stage", None) or getattr(pokemon, "form", None) == "gmax"))


def giant_sprite(game, pokemon, img):
    """(the foe's picture DYNAMAX_HEIGHT of the screen tall, (dx, dy) to set it back); cached."""
    key = (id(img), game.height)
    cache = getattr(pokemon, "_giant_cache", None)
    if not (cache and cache[0] == key):
        k = game.height * DYNAMAX_HEIGHT / max(1, img.get_bounding_rect().height)
        big = pygame.transform.smoothscale(img, (max(1, int(img.get_width() * k)), max(1, int(img.get_height() * k))))
        drop = game.height * DYNAMAX_DROP
        top = sprite_rect(game, big, "opponent").y + big.get_bounding_rect().y
        if top + drop < 8:   # (too tall even moved down: smaller, so its head stays in view)
            kk = (big.get_bounding_rect().height - (8 - top - drop)) / max(1, big.get_bounding_rect().height)
            big = pygame.transform.smoothscale(big, (max(1, int(big.get_width() * kk)), max(1, int(big.get_height() * kk))))
            top = sprite_rect(game, big, "opponent").y + big.get_bounding_rect().y
        dy = max(0.0, min(drop, 8 - top))
        cache = (key, big, (game.width * DYNAMAX_BACK, dy))
        try:
            pokemon._giant_cache = cache
        except AttributeError:
            pass
    return cache[1], cache[2]


def battle_spot(game, pokemon, side):
    """Centre of a side's Pokemon as the battle draws it (for balls, flashes and effects)."""
    img = battle_sprite(pokemon, side)
    if img is None:
        x, y = SPOTS[side]
        return game.width * x, game.height * y
    if side == "opponent" and is_giant(pokemon):
        img, (dx, dy) = giant_sprite(game, pokemon, img)
        return sprite_rect(game, img, side).move(int(dx), int(dy)).center
    return sprite_rect(game, img, side).center


def white_silhouette(sprite, amount):
    """The sprite washed toward white (amount 0..1), for a ball's flash."""
    img = sprite.copy()
    if amount > 0:
        v = int(255 * amount)
        img.fill((v, v, v, 0), special_flags=pygame.BLEND_RGBA_ADD)
    return img


# The Shadow Pokemon fog (Jordan, 11-01): Pokemon Orre 2.1.1's "Common:Shadow" animation, its Shadow2
# sheet (assets/sprites/vfx/shadow_fog.png: 192 px cells, 5 a row) with the same puffs at the same
# spots. Each frame: (pattern, dx, dy) around the Pokemon, in the Essentials editor's pixels (its
# battlers are 192 px tall); a puff grows through patterns 5-8, new ones rolling in around it.
SHADOW_FOG = [
    [(5, -24, 14)], [(6, -24, 14)], [(7, -24, 14), (5, 56, 30)], [(8, -24, 14), (6, 56, 30), (5, -88, -10)],
    [(7, 56, 30), (6, -88, -10), (5, -24, 14)], [(8, 56, 30), (7, -88, -10), (6, -24, 14), (5, 32, -42)],
    [(8, -88, -10), (7, -24, 14), (6, 32, -42), (5, -16, -74)],
    [(8, -40, 46), (7, 32, -42), (6, -16, -74), (5, 32, 22)], [(8, 32, -42), (7, -16, -74), (6, 32, 22)],
    [(8, -16, -74), (7, 32, 22)], [(8, 32, 22)],
]
SHADOW_FOG_FPS = 20       # Essentials plays an animation frame every 2 of its 40 frames a second
SHADOW_FOG_PAUSE = 900    # ms between rolls of fog
_FOG = {}


def _fog_cells(assets_dir):
    if "cells" not in _FOG:
        try:
            import os
            sheet = pygame.image.load(os.path.join(assets_dir, "sprites", "vfx", "shadow_fog.png")).convert_alpha()
            _FOG["cells"] = [sheet.subsurface(((i % 5) * 192, (i // 5) * 192, 192, 192)).copy()
                             for i in range(15)]
        except (pygame.error, FileNotFoundError):
            _FOG["cells"] = None
    return _FOG["cells"]


def draw_shadow_fog(screen, rect, now_ms, assets_dir):
    """The Shadow fog over a Pokemon whose sprite fills rect: rolls of puffs, then a short pause."""
    cells = _fog_cells(assets_dir)
    if not cells:
        return
    roll = len(SHADOW_FOG) * 1000 // SHADOW_FOG_FPS
    t = now_ms % (roll + SHADOW_FOG_PAUSE)
    if t >= roll:
        return
    k = rect.height / 192
    size = max(1, int(192 * k))
    cx, cy = rect.center
    for pattern, dx, dy in SHADOW_FOG[t * SHADOW_FOG_FPS // 1000]:
        key = (pattern, size)
        img = _FOG.get(key)
        if img is None:
            img = _FOG[key] = pygame.transform.smoothscale(cells[pattern], (size, size))
        screen.blit(img, img.get_rect(center=(int(cx + dx * k), int(cy + dy * k))))


def ball_arc(start, end, t, height):
    """A thrown ball's point at t (0..1) on an arc `height` px above the straight line."""
    x = start[0] + (end[0] - start[0]) * t
    y = start[1] + (end[1] - start[1]) * t - height * 4 * t * (1 - t)
    return x, y


# [REF-0054: Fainting Animation]
class FaintAnimation:
    """A fainted Pokemon sinks out of sight into the ground (clipped at its feet, as in the
    games), fading at the end. Also used when a Pokemon is called back for a switch."""

    FRAMES = 22

    def __init__(self):
        self.active = False
        self.timer = 0
        self.alpha = 255
        self.y_offset = 0
        self.sprite = None
        self.pos = (0, 0)

    def start(self, sprite, pos):
        self.active = True
        self.sprite = sprite
        self.pos = pos
        self.timer = 0
        self.alpha = 255
        self.y_offset = 0

    def update(self):
        if not self.active:
            return False
        self.timer += 1
        k = min(1.0, self.timer / self.FRAMES)
        h = self.sprite.get_height() if self.sprite else 100
        self.y_offset = int(h * k * k)                 # slow, then faster, like a slump
        self.alpha = 255 if k < 0.6 else int(255 * (1 - (k - 0.6) / 0.4))
        if self.timer >= self.FRAMES:
            self.active = False
            return True
        return False

    def draw(self, surface):
        if not self.active or not self.sprite:
            return
        w, h = self.sprite.get_size()
        visible = h - self.y_offset
        if visible <= 0:
            return
        part = self.sprite.subsurface((0, 0, w, visible)).copy()
        part.set_alpha(self.alpha)
        surface.blit(part, (self.pos[0], self.pos[1] + self.y_offset))


# [REF-0055: Pokémon Summoning Animation]
class PokemonSummonAnimation:
    """Sending a Pokemon out, as in the games: the ball arcs in from the trainer's side to the
    Pokemon's battle spot, bursts open in a white flash, and the Pokemon grows out of it (white,
    then its colours), with its cry. It appears exactly where the battle draws it afterwards."""

    THROW = 18
    OPEN = 14

    def __init__(self, game, pokemon, side="player", use_back_sprite=False):
        self.game = game
        self.pokemon = pokemon
        self.side = side
        self.use_back_sprite = use_back_sprite
        self.side_key = "player" if side == "player" else "opponent"
        self.spot = battle_spot(game, pokemon, self.side_key)
        self.start = ((game.width * 0.06, game.height * 0.95) if side == "player"
                      else (game.width * 0.95, game.height * 0.12))
        self.phase = 0
        self.timer = 0
        self.finished = False
        ball = game.assets.ball_imgs[0]
        self.ball = pygame.transform.smoothscale(ball, (44, 44))
        # (older code reads these)
        self.ball_x, self.ball_y = self.start
        self.target_x = self.spot[0]
        self.angle = 0
        self.alpha = 255

    def _sprite(self):
        return battle_sprite(self.pokemon, self.side_key)

    def update(self):
        self.timer += 1
        if self.phase == 0:
            t = min(1.0, self.timer / self.THROW)
            self.ball_x, self.ball_y = ball_arc(self.start, self.spot, t, 140)
            self.angle = (self.angle + 30) % 360
            if t >= 1.0:
                self.phase, self.timer = 1, 0
                if self.pokemon and getattr(self.pokemon, "cry", None):
                    self.pokemon.cry.play()
        elif self.phase == 1 and self.timer >= self.OPEN:
            self.phase = 2
            self.finished = True

    def draw(self, surface):
        if self.phase == 0:
            ball = pygame.transform.rotate(self.ball, self.angle)
            surface.blit(ball, ball.get_rect(center=(int(self.ball_x), int(self.ball_y))))
            return
        sprite = self._sprite()
        if sprite is None:
            return
        k = min(1.0, self.timer / self.OPEN) if self.phase == 1 else 1.0
        if self.phase == 1:
            # the burst: a white ring, the Pokemon growing out of it
            ring = pygame.Surface((240, 240), pygame.SRCALPHA)
            pygame.draw.circle(ring, (255, 255, 255, int(200 * (1 - k))), (120, 120), int(30 + 90 * k), 6)
            surface.blit(ring, ring.get_rect(center=(int(self.spot[0]), int(self.spot[1]))))
            scale = 0.2 + 0.8 * (1 - (1 - k) ** 2)
            w, h = sprite.get_size()
            img = pygame.transform.smoothscale(white_silhouette(sprite, 1 - k), (max(1, int(w * scale)), max(1, int(h * scale))))
            # grow from the feet, so it stands where the battle draws it
            surface.blit(img, img.get_rect(midbottom=sprite_rect(self.game, sprite, self.side_key).midbottom))
        else:
            surface.blit(sprite, sprite_rect(self.game, sprite, self.side_key))


class SlotSummonAnimation(PokemonSummonAnimation):
    """The same send-out onto one spot of a double battle (11-18): the ball lands on that slot's spot (img drawn at
    rect, as battle_double.py draws it); `delay` frames first, so the second ball follows the first."""

    def __init__(self, game, pokemon, side, img, rect, delay=0):
        super().__init__(game, pokemon, side)
        self.img, self.rect, self.delay = img, rect, delay
        self.spot = (rect.centerx, rect.centery)
        self.target_x = self.spot[0]

    def _sprite(self):
        return self.img

    def update(self):
        if self.delay > 0:
            self.delay -= 1
            return
        super().update()

    def draw(self, surface):
        if self.delay > 0 or self.img is None:
            return
        if self.phase == 0:
            ball = pygame.transform.rotate(self.ball, self.angle)
            surface.blit(ball, ball.get_rect(center=(int(self.ball_x), int(self.ball_y))))
            return
        if self.phase == 1:
            k = min(1.0, self.timer / self.OPEN)
            ring = pygame.Surface((240, 240), pygame.SRCALPHA)
            pygame.draw.circle(ring, (255, 255, 255, int(200 * (1 - k))), (120, 120), int(30 + 90 * k), 6)
            surface.blit(ring, ring.get_rect(center=self.spot))
            scale = 0.2 + 0.8 * (1 - (1 - k) ** 2)
            w, h = self.img.get_size()
            img = pygame.transform.smoothscale(white_silhouette(self.img, 1 - k), (max(1, int(w * scale)), max(1, int(h * scale))))
            surface.blit(img, img.get_rect(midbottom=self.rect.midbottom))
        else:
            surface.blit(self.img, self.rect)
