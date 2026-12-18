"""A Titan battle (Scarlet/Violet's Path of Legends) - its own view (Jordan 12-08: "work on a new battle type for a titan
battle. Look at how the game does them and mimic as closely as possible while keeping the 2D overworld sprites").

How Scarlet and Violet stage one (Bulbapedia, "Titan Pokemon"): no battle screen of its own - the fight is right where the
Titan stands on the map, the camera low behind you; the Titan towers over everyone, far bigger than its kind. Each is
fought twice: alone first, then, once it has eaten its Herba Mystica (a pillar of pink-red light), powered up and glowing,
with Arven beside you (Carmine, against The Teal Mask's Loyal Three).

So this view (the raid view's sprites and hooks, src/states/overworld/raid_view.py) puts the classic battle screen
(src/vfx/renderer.py, its animations and boxes) over the map you were just walking - the live 3D place as the camera
behind you saw it, the game's own ground, with you taken off it - and draws everyone as their walking sprites: your
Pokemon and you from behind, the Titan facing you, huge. Round two: its aura (a pink-red glow round it and light rising
off it, the pillar as the battle opens) and Arven at your side. Nothing is drawn into the 3D scene, so nothing clips.

Which battles are Titans (titan()): a story battle's "titan": 1 / 2 (its round), or a lone Pokemon that can't be caught
(class POKEMON, no_catch) of a Titan's kind - round two when it has a Titan's aura ("totem"); "titan_partner" a look
("sheet:...") for who stands with you in round two (Arven's, where the region has his sheet)."""
import math
import random

import pygame

from src.states.overworld.raid_view import RaidView, PERSON_NEAR, PERSON_FAR, _crop
from src.utils import Utils

# The Titans: Klawf, Bombirdier, Orthworm, Great Tusk / Iron Treads, Dondozo + Tatsugiri; The Teal Mask's Titanic Loyal Three
TITANS = {950, 962, 968, 984, 990, 977, 978, 1014, 1015, 1016}
PARTNER = "sheet:pd_arven.png"
# Round two: Arven battles beside you, as in Scarlet/Violet (Jordan 12-08: "have Arven battle with the player as in
# scarlet"): his Pokemon for each Titan (Bulbapedia, "Titan Pokemon": Partner), a tag battle - two of yours against the
# Titan (src/states/battle_double.py's "partner", run by the AI). The Titan has twice its HP then, as in the games.
ARVEN_TEAMS = {
    950: (90, 16, ["WATER-GUN", "ICE-SHARD", "LIFE-DEW", "LEER"]),                   # (Klawf: Shellder)
    962: (932, 19, ["HEADBUTT", "ROCK-POLISH", "SMACK-DOWN", "ROCK-THROW"]),         # (Bombirdier: Nacli)
    968: (948, 28, ["GRASS-KNOT", "HEX", "SUPERSONIC", "SCREECH"]),                  # (Orthworm: Toedscool)
    984: (952, 44, ["FIRE-FANG", "RAZOR-LEAF", "SCARY-FACE", "HEADBUTT"]),           # (Great Tusk: Scovillain)
    990: (952, 44, ["FIRE-FANG", "RAZOR-LEAF", "SCARY-FACE", "HEADBUTT"]),           # (Iron Treads: Scovillain)
    977: (820, 55, ["BODY-SLAM", "BULLET-SEED", "TAIL-WHIP", "TAKE-DOWN"]),          # (Dondozo: Greedent)
    978: (820, 55, ["BODY-SLAM", "BULLET-SEED", "TAIL-WHIP", "TAKE-DOWN"]),          # (Tatsugiri: Greedent)
}
# The Teal Mask's Titanic Loyal Three: Carmine battles beside you instead (Jordan 12-09: "add Carmine as the partner for
# the Loyal Three") - her whole team, from Bulbapedia's Paradise Barrens / Wistful Fields pages (the same team at both;
# Chilling Waterhead's page gives none, so Fezandipiti's is taken as the same): before The Way Home, and after it (Lv.70+)
CARMINE_LOOK = "sheet:b2_c15.png"   # (her walking stand-in, as on Kitakami's maps: standin_sprites/paldea.md)
CARMINE_TEAMS = {
    "story": ([877, 541, 262, 1012], 28, {
        "877": ["THUNDER-SHOCK", "POWER-TRIP", "BITE", "LEER"],                  # (Morpeko)
        "541": ["STRUGGLE-BUG", "STICKY-WEB", "RAZOR-LEAF", "TRAILBLAZE"],      # (Swadloon)
        "262": ["BITE", "TAKE-DOWN", "HOWL", "FIRE-FANG"],                       # (Mightyena)
        "1012": ["MEGA-DRAIN", "ASTONISH", "WITHDRAW", "STUN-SPORE"]}),         # (Poltchageist)
    "after": ([877, 541, 262, 1013], 70, {
        "877": ["AURA-WHEEL", "LASH-OUT", "THUNDER-WAVE", "SEED-BOMB"],
        "541": ["BUG-BUZZ", "STICKY-WEB", "ENERGY-BALL", "TRAILBLAZE"],
        "262": ["CRUNCH", "HOWL", "TAKE-DOWN", "FIRE-FANG"],
        "1013": ["MATCHA-GOTCHA", "SHADOW-BALL", "FOUL-PLAY", "STUN-SPORE"]}),  # (Sinistcha)
}
LOYAL_THREE = {1014, 1015, 1016}
TITAN_HP = 2   # (round two: twice the HP)
AURA = (255, 70, 120)   # (the Herba Mystica's light: Scarlet's pink-red)


def titan(info):
    """The Titan round a story battle is (1 or 2), or 0 when it is no Titan."""
    if not isinstance(info, dict):
        return 0
    if "titan" in info:   # (0: said not to be one - Area Zero's Great Tusk; F8 12-12)
        n = int(info["titan"] or 0)
        return 0 if n <= 0 else 2 if n >= 2 else 1
    team = list(info.get("team") or [])
    if str(info.get("class", "")).upper() != "POKEMON" or not info.get("no_catch") or len(team) != 1:
        return 0
    try:
        if int(team[0]) not in TITANS:
            return 0
    except (TypeError, ValueError):
        return 0
    return 2 if info.get("totem") else 1


def prepare(info):
    """A Titan's round two as a tag battle with Arven (his Pokemon for this Titan), unless the battle names its own partner
    or says "titan_partner": None. Returns the battle's info (a copy when changed)."""
    if titan(info) < 2:
        return info
    opts = dict(info.get("battle_options") or {})
    if opts.get("partner") or ("titan_partner" in info and not info["titan_partner"]):
        return info
    partner = partner_for(info)
    if partner is None:
        return info
    opts.update(double=True, partner=partner)
    out = dict(info, battle_options=opts)
    if partner["name"] == "Carmine" and "titan_partner" not in info:
        out["titan_partner"] = CARMINE_LOOK   # (she stands with you on the map)
    return out


def partner_for(info):
    """Who battles beside you in a Titan's round two: Carmine against the Loyal Three, Arven against the rest."""
    try:
        species = int((info.get("team") or [0])[0])
    except (TypeError, ValueError):
        return None
    if species in LOYAL_THREE:
        try:
            lv = int((info.get("levels") or [0])[0])
        except (TypeError, ValueError):
            lv = 0
        team, plv, moves = CARMINE_TEAMS["after" if lv >= 70 else "story"]
        return {"name": "Carmine", "class": "PKMN_TRAINER", "sprite": "carmine.png", "team": list(team),
                "levels": [plv] * len(team), "movesets": dict(moves)}
    if species not in ARVEN_TEAMS:
        return None
    pid, lv, moves = ARVEN_TEAMS[species]
    return {"name": "Arven", "class": "PKMN_TRAINER", "sprite": "arven.png", "team": [pid], "levels": [lv],
            "movesets": {str(pid): moves}}


def prepare_team(team, info):
    """Round two: the Titan with twice its HP (Pokemon.get_max_hp's "_hp_mult"), full. Any story battle's own "hp_mult"
    (the Indigo Disk's Terapagos: twice, then four times its HP - Paldea 12-10) does the same."""
    mult = info.get("hp_mult") if isinstance(info, dict) else None
    if mult:
        for mon in team:
            if mon is not None:
                mon.__dict__["_hp_mult"] = mult
                mon.current_hp = mon.get_max_hp()
        return
    if titan(info) < 2:
        return
    for mon in team:
        if mon is not None:
            mon.__dict__["_hp_mult"] = TITAN_HP
            mon.current_hp = mon.get_max_hp()


def find_play(game):
    """The map state the battle starts from (it draws the sprites): the screen on now, or one it came from."""
    st, seen = getattr(game, "current_state", None), set()
    while st is not None and id(st) not in seen:
        seen.add(id(st))
        if hasattr(st, "_follower_img") and hasattr(st, "_trainer_img"):
            return st
        st = getattr(st, "back", None) or getattr(st, "return_state", None) or getattr(st, "previous_state", None)
    st = (getattr(game, "states", None) or {}).get("play")
    return st if st is not None and hasattr(st, "_follower_img") else None


def on_map(game, info):
    """A story battle fought on the map in the OVERWORLD battle style ("on_map": the Starmobiles - Jordan 12-17: "I want to
    be able to do those types of battles in overworld mode as well"): this view, without a Titan's aura or partner."""
    story = getattr(game, "story_manager", None)
    return bool(isinstance(info, dict) and info.get("on_map") and getattr(story, "battle_style", "") == "OVERWORLD")


def start(game, battle, info):
    """Give a Titan's battle its view (nothing for any other, or with no map to draw it from); an "on_map" one in the
    OVERWORLD style gets it too (on_map)."""
    rnd = titan(info)
    big = not rnd and on_map(game, info)
    if not rnd and not big:
        return None
    play = find_play(game)
    if play is None:
        return None
    from src.vfx import animations
    view = OnMapView(play, battle) if big else TitanView(play, battle, rnd, info.get("titan_partner") or PARTNER)
    battle.titan_view = animations.LOOK = view
    try:
        battle.background = view.background()
    except Exception:   # (the map couldn't be drawn: the battle's own picture stays)
        pass
    return view


class TitanView(RaidView):
    GIANT = 0.44              # (round one: share of the screen's height - Scarlet's Titans tower over everything)
    GIANT_POWERED = 0.52      # (round two: grown on the Herba Mystica)
    SPOTS = {"opponent": (0.60, 0.56), "player": (0.40, 0.73)}   # (feet; the text box starts at 0.75)
    YOU = ((0.22, 0.745), PERSON_NEAR)
    HELPERS = []
    ARVEN = ((0.08, 0.70), PERSON_FAR * 1.1)   # (round two: Arven a little back on your left)
    PARTNER_MON = (0.53, 0.71)                  # (round two, a tag battle: Arven's Pokemon beside yours)
    PILLAR_MS = 2600          # (round two opens with the pillar of light)

    def __init__(self, play, battle, rnd=1, partner=PARTNER):
        super().__init__(play, None, battle)
        self.round, self.partner = rnd, partner
        if rnd >= 2:
            self.GIANT = self.GIANT_POWERED
        rng = random.Random(9)
        self.streaks = [(rng.uniform(-0.5, 0.5), rng.uniform(0, 1), rng.uniform(0.6, 1.4), rng.randrange(2, 5)) for _ in range(26)]
        self._born = None   # (when the battle first shows: the pillar's start)

    def _titan(self):
        """(the Titan, standing): None once it's down."""
        b = self.battle
        if getattr(b, "is_doubles", False):
            foe = next((m for m in (getattr(b, "opponent_team", None) or []) if m is not None), None)
            return foe if foe is not None and foe.current_hp > 0 else None
        foe = getattr(b, "opponent_pokemon", None)
        return foe if foe is not None and getattr(b, "opponent_hp", 1) > 0 else None

    def slot_feet(self, side, k):
        """A double battle's spots (battle_double asks): the Titan; your Pokemon, then Arven's beside it."""
        if side == "player" and k:
            return self.game.width * self.PARTNER_MON[0], self.game.height * self.PARTNER_MON[1]
        return self.feet(side)

    # ---------------------------------------------------------------- the place: the map you stood on
    def _snap(self):
        """The map as the camera behind you sees it, without you and your Pokemon (they're drawn big over it)."""
        play, screen = self.play, self.game.screen
        keep = screen.copy()
        had = play.__dict__.get("_player_img")
        play._player_img = lambda *a, **k: None   # (you off the map: the battle draws you)
        try:
            if hasattr(play, "draw_backdrop"):
                play.draw_backdrop(screen)
            else:
                play.draw()
            return screen.copy()
        finally:
            if had is None:
                play.__dict__.pop("_player_img", None)
            else:
                play._player_img = had
            screen.blit(keep, (0, 0))

    def background(self, stage=None):
        """The map you were walking (the live 3D place, the game's own ground), the camera a little closer and lower
        as Scarlet's battles bring it, a touch darker at the edges; round two lit pink-red round the Titan."""
        w, h = self.game.width, self.game.height
        try:
            snap = self._snap()
        except Exception:
            snap = None
        if snap is None:
            return stage if stage is not None else self._arena()
        # (closer: the middle of the view, the ground in front of you, filling the screen)
        k = 1.22
        try:   # (a walked town draws its map in a frame beside its buttons: only the map's own part - 12-09, Ogerpon's den)
            src = pygame.Rect(self.play._view()).clip(snap.get_rect()) if hasattr(self.play, "_view") else snap.get_rect()
        except Exception:
            src = snap.get_rect()
        if src.w < w // 3 or src.h < h // 3:
            src = snap.get_rect()
        cw, ch = min(src.w, int(src.h * w / h)), min(src.h, int(src.w * h / w))   # (the screen's shape)
        cw, ch = int(cw / k), int(ch / k)
        box = pygame.Rect(src.x + (src.w - cw) // 2, src.y + int((src.h - ch) * 0.35), cw, ch)
        pic = pygame.transform.smoothscale(snap.subsurface(box), (w, h))
        vig = pygame.Surface((w, h), pygame.SRCALPHA)   # (the edges a little darker: the fight in the middle)
        step = max(1, int(w * 0.004))
        for i in range(20):
            inset = i * step
            pygame.draw.rect(vig, (6, 6, 14, max(0, 64 - i * 3)), (inset, inset, w - 2 * inset, h - 2 * inset), step)
        pic.blit(vig, (0, 0))
        if self.round >= 2:
            glow = pygame.Surface((w, h), pygame.SRCALPHA)
            cx, cy = int(w * self.SPOTS["opponent"][0]), int(h * self.SPOTS["opponent"][1])
            for r in range(int(w * 0.45), 0, -10):
                pygame.draw.ellipse(glow, (*AURA, int(34 * (1 - r / (w * 0.45)) ** 2)), (cx - r, cy - r * 0.32, r * 2, r * 0.64))
            pic.blit(glow, (0, 0))
        return pic

    # ---------------------------------------------------------------- round two's aura
    def _halo(self, img):
        """The Titan's glow: its shape, pink-red, swollen and blurred."""
        key = ("halo", img.get_size())
        got = self._cache.get(key)
        if got is not None:
            return got
        sil = pygame.mask.from_surface(img).to_surface(setcolor=(*AURA, 255), unsetcolor=(0, 0, 0, 0))
        pad = int(img.get_height() * 0.10)
        big = pygame.Surface((img.get_width() + pad * 2, img.get_height() + pad * 2), pygame.SRCALPHA)
        big.blit(pygame.transform.smoothscale(sil, (img.get_width() + pad, img.get_height() + pad)), (pad // 2, pad // 2))
        small = pygame.transform.smoothscale(big, (max(1, big.get_width() // 10), max(1, big.get_height() // 10)))
        got = pygame.transform.smoothscale(small, big.get_size())
        self._cache[key] = got
        return got

    def draw_aura(self, screen):
        if self.round < 2:
            return
        foe = self._titan()
        if foe is None:
            return
        img = self.sprite(foe, "opponent")
        if img is None:
            return
        fx, fy = self.feet("opponent")
        t = pygame.time.get_ticks()
        halo = self._halo(img)
        pulse = 0.65 + 0.35 * math.sin(t / 260)
        h2 = halo.copy()
        h2.fill((255, 255, 255, int(255 * pulse)), special_flags=pygame.BLEND_RGBA_MULT)
        screen.blit(h2, h2.get_rect(midbottom=(int(fx), int(fy + img.get_height() * 0.05))))
        # (light rising off it, as the Herba Mystica's)
        H = img.get_height()
        for dx, ph, sp, wid in self.streaks:
            u = ((t / 1000.0) * sp * 0.5 + ph) % 1.0
            x = fx + dx * img.get_width() * 1.1
            y0 = fy - u * H * 1.25
            ln = H * 0.16
            a = int(200 * (1 - u) * min(1.0, u * 5))
            s = pygame.Surface((wid, int(ln)), pygame.SRCALPHA)
            for j in range(int(ln)):
                s.fill((255, 110 + int(90 * j / ln), 170, int(a * j / ln)), (0, j, wid, 1))
            screen.blit(s, (int(x), int(y0 - ln)))
        # (the pillar of light, as round two opens)
        if self._born is None:
            self._born = t
        age = t - self._born
        if 0 <= age < self.PILLAR_MS:
            k = age / self.PILLAR_MS
            a = 210 * min(1.0, k * 6) * (1 - k) ** 1.2
            pw = int(img.get_width() * (0.45 + 0.2 * math.sin(k * math.pi)))
            col = self._cache.get(("pillar", pw, int(fy)))
            if col is None:   # (soft-edged, pink-red, white at its heart, fading out toward the sky)
                col = pygame.Surface((pw, int(fy)), pygame.SRCALPHA)
                for i in range(pw):
                    e = max(0.0, 1 - abs(i - pw / 2) / (pw / 2))
                    col.fill((255, int(90 + 150 * e ** 3), int(140 + 100 * e ** 3), int(255 * e ** 2)), (i, 0, 1, int(fy)))
                fade = pygame.Surface((pw, int(fy)), pygame.SRCALPHA)
                for y in range(0, int(fy), 4):
                    fade.fill((255, 255, 255, int(255 * min(1.0, 0.25 + y / max(1, fy)))), (0, y, pw, 4))
                col.blit(fade, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
                self._cache[("pillar", pw, int(fy))] = col
            c2 = col.copy()
            c2.fill((255, 255, 255, int(a)), special_flags=pygame.BLEND_RGBA_MULT)
            screen.blit(c2, (int(fx - pw / 2), 0))

    # ---------------------------------------------------------------- over the map, under the battlers
    def draw_field(self, screen):
        w, h = self.game.width, self.game.height
        clip = screen.get_clip()
        screen.set_clip(pygame.Rect(0, 0, w, Utils.get_full_dialogue_rect(self.game).top))
        try:
            # (the Titan's shadow on the ground)
            foe = self._titan()
            img = self.sprite(foe, "opponent") if foe is not None else None
            if img is not None:
                fx, fy = self.feet("opponent")
                sw = int(img.get_width() * 0.9)
                sh = pygame.Surface((sw, max(4, sw // 5)), pygame.SRCALPHA)
                pygame.draw.ellipse(sh, (0, 0, 0, 90), sh.get_rect())
                screen.blit(sh, sh.get_rect(center=(int(fx), int(fy - sw * 0.02))))
            self.draw_aura(screen)
            drawn = []
            if self.round >= 2 and self.partner:
                (ax, ay), person = self.ARVEN
                pimg = None
                try:
                    if str(self.partner).startswith(("sheet:", "mon:", "ow:")):
                        pimg = self.play._stand_in_img(self.partner, {"face": "u"}) if hasattr(self.play, "_stand_in_img") else None
                    else:   # (a trainer class's sprite: "hiker.png")
                        pimg = self.play._trainer_img({"sprite": self.partner}, (0, -1))
                except Exception:
                    pimg = None
                pimg = self._scaled(("partner", self.partner), pimg, h * person) if pimg is not None else None
                if pimg is not None:
                    drawn.append((ay, pimg, pimg.get_rect(midbottom=(int(w * ax), int(h * ay)))))
            play, face = self.play, self.play.facing
            had = play.__dict__.get("_player_img")
            try:
                play.__dict__.pop("_player_img", None)
                play.facing = (0, -1)
                me = play._player_img()
            finally:
                play.facing = face
                if had is not None:
                    play._player_img = had
            (yx, yy), person = self.YOU
            me = self._scaled(("you",), me, h * person)
            if me is not None:
                drawn.append((yy, me, me.get_rect(midbottom=(int(w * yx), int(h * yy)))))
            for _y, im, r in sorted(drawn, key=lambda e: e[0]):
                screen.blit(im, r)
        finally:
            screen.set_clip(clip)


class OnMapView(TitanView):
    """An "on_map" story battle in the OVERWORLD style (on_map): a Titan's view, round one - the map behind, you and your
    Pokemon from behind, the foe's walking sprite facing you - with no aura or partner. A Starmobile stands a little lower
    than a Titan towers: its sheet is wide (dev/builders/starmobile_walks.py)."""
    GIANT = 0.34

    def __init__(self, play, battle):
        super().__init__(play, battle, 1)
