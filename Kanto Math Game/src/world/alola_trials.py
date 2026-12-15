"""
Kiawe's and Sophocles' trials as Ultra Sun / Ultra Moon plays them (Alola gap G5, 12-14: Jordan - canon, no maths;
Tip H 12-15: played on Wela's summit and in Hokulani's trial room in live 3D from Ultra Moon's own maps, the Pokemon as
2D sprites on them - STAGES):

  {"world": "alola_trials", "dance": n, ...}   Kiawe's trial on Wela's summit: the Marowak dance, then dance again -
      which dancer changed? (1: one Marowak does another step - Kiawe's own, who then leaps at you; 2: someone
      dancing in a Marowak's place - Hiker David; 3: the Totem's dance, five dancers.)
  {"world": "alola_trials", "lights": n, ...}  Sophocles' trial at Hokulani Observatory: Pokemon show up on the big
      screen one by one, the lights go out, and Sophocles asks about them (1: which one did you see? 2: which one
      did NOT show up? 3: which one came last?).

The scene plays in TrialShowState, then the question (PickListState). A right answer sets the event's "flag" and
says its "after" lines; a wrong one says "wrong" and sets nothing, so you watch it again next time.
"""
import math
import os
import random

import pygame

from src.states.base import GameState

EVENT_HANDLES = ("flag",)
RNG = random          # (a check sets its own random.Random here)
FPS = 60
STEPS = ("spin", "hop", "sway", "bow")
STEP_NAME = {"spin": "spins its bone", "hop": "hops", "sway": "sways", "bow": "bows"}
DANCERS = {1: 4, 2: 4, 3: 5}
MAROWAK = 2018            # (Alolan Marowak)
LIGHTS_POOL = (25, 81, 125, 170, 172, 239, 587, 702, 736, 737, 777, 82, 100, 179, 309)
LIGHTS_SHOWN = {1: 3, 2: 4, 3: 5}
ORDINAL = ("1st", "2nd", "3rd", "4th", "5th", "6th")
# the stages, in live 3D from Ultra Moon's own maps (Alola Tip H, 12-15: "everything always 3d with 2d sprites") - the
# scene (its map's "_picture"), where the camera looks (tiles), and its angle; the dancers stand in a row across the
# summit's ring, the Pokemon show up over the trial room's screen. Without a 3D card: the battle backdrop as before.
STAGES = {
    "kaza": {"f": "sm_ground/A_WELA_SUMMIT.png", "look": (18.0, 12.0), "lift": 1.2, "pitch": 16.0, "dist": 9.5, "fov": 45.0,
             "row": (14.0, 22.0, 12.0), "h": 2.6},
    "heya": {"f": "sm_ground/A_HOKULANI_ROOM_245.png", "look": (7.0, 5.0), "lift": 1.0, "pitch": 15.0, "dist": 8.0, "fov": 60.0,
             "screen": (7.0, 4.4, 0.4), "h": 2.4, "indoor": True},   # (standing on the room's glowing pink pad)
}
DARK = (0.10, 0.10, 0.16)   # (the lights out: the stage under a night tint, not a black screen)


def _mon_image(game, pid):
    from src.pokemon.data import Pokemon
    try:
        return Pokemon(game.loader.fetch_specific(pid), game.assets, size_mult=2.5).image
    except Exception:
        return None


def _name(game, pid):
    try:
        return str(game.loader.fetch_specific(pid).get("name", pid)).upper()
    except Exception:
        return str(pid)


def _backdrop(game, key, size):
    path = os.path.join(game.assets.assets_dir, "graphics", "battle_bg", "ALOLA", key + ".jpg")
    try:
        return pygame.transform.smoothscale(pygame.image.load(path).convert(), size)
    except (pygame.error, FileNotFoundError):
        s = pygame.Surface(size)
        s.fill((60, 40, 50))
        return s


# ------------------------------------------------------------------------------------------------ the puzzles
def dance_puzzle(n, rnd=random):
    """(steps before, steps after, the dancer that changed, the stranger's spot or None)."""
    k = DANCERS.get(int(n), 4)
    first = [rnd.choice(STEPS) for _ in range(k)]
    odd = rnd.randrange(k)
    second = list(first)
    stranger = None
    if int(n) == 2:
        stranger = odd                      # (Hiker David slips into the line in a Marowak mask)
    else:
        second[odd] = rnd.choice([s for s in STEPS if s != first[odd]])
    return first, second, odd, stranger


def lights_puzzle(n, rnd=random):
    """(the Pokemon shown in order, the question, the options, the right option's index)."""
    k = LIGHTS_SHOWN.get(int(n), 3)
    pool = list(LIGHTS_POOL)
    rnd.shuffle(pool)
    shown, others = pool[:k], pool[k:]
    if int(n) == 1:
        opts = [shown[rnd.randrange(k)]] + others[:2]
        q = "Sophocles: Which Pokemon did you see on the screen?"
    elif int(n) == 2:
        opts = [others[0]] + rnd.sample(shown, 3)
        q = "Sophocles: One of these did NOT show up. Which one?"
    else:
        opts = [shown[-1]] + rnd.sample(shown[:-1], 2)
        q = "Sophocles: Which Pokemon came up LAST?"
    want = opts[0]
    rnd.shuffle(opts)
    return shown, q, opts, opts.index(want)


# ------------------------------------------------------------------------------------------------ the scene
class TrialShowState(GameState):
    """Plays `frames` one after another, then done(). Each frame: {"caption", "dancers": [(img, step)], "dur": ticks,
    "dark": bool}. Taps do nothing - it's the test."""

    def __init__(self, game, back, bg, frames, done):
        super().__init__(game)
        self.back, self.frames, self.done = back, frames, done
        self.stage, self.scene = STAGES.get(bg), None
        self.scene = self._scene(game, self.stage)
        self.bg = None if self.scene is not None else _backdrop(game, bg, game.screen.get_size())
        self.i, self.t = 0, 0
        self.font = game.assets.fonts.get("label") if hasattr(game.assets, "fonts") else None

    @staticmethod
    def _scene(game, stage):
        if not stage or getattr(game, "live3d", True) is False:
            return None
        try:
            from src.dungeon import live3d
            if not live3d.available(game):
                return None
            return live3d.scene_of(game, stage["f"], [0, 0])
        except Exception:
            return None

    def _cam(self, dark=False):
        from src.dungeon import live3d
        st, sc = self.stage, self.scene
        x, y = st["look"]
        gy = sc.ground_at(int(x), int(y)) or 0.0
        cam = live3d.follow(x, gy + st["lift"], sc.wz(x, y), st["pitch"], st["dist"], 0.0, st["fov"])
        if st.get("indoor"):
            cam["indoor"] = True
        if dark:
            cam["night"] = DARK
        return cam

    def _spots(self, n):
        """Where each of n figures stands on the stage: (x, ground height, z) in the scene's tiles."""
        st, sc = self.stage, self.scene
        if "screen" in st:   # (on the trial room's glowing pad)
            x, y, up = st["screen"]
            return [(x, (sc.ground_at(int(x), int(y)) or 0.0) + up, sc.wz(x, y))] * n
        x0, x1, y = st["row"]
        gy = sc.ground_at(int((x0 + x1) / 2), int(y)) or 0.0   # (all on the ring's one floor)
        return [(x0 + (x1 - x0) * (k + 0.5) / n, gy, sc.wz(x0 + (x1 - x0) * (k + 0.5) / n, y)) for k in range(n)]

    def _draw_3d(self, screen, f):
        size = screen.get_size()
        row = [d for d in (f.get("dancers") or [])]
        spots = self._spots(len(row))
        th = self.stage["h"]
        px = max(64, int(size[1] * 0.4))
        sprites = []
        for k, (img, step) in enumerate(row):
            if img is None:
                continue
            pic, dx, dy = self.pose(img, step, self.t, px)
            x, gy, z = spots[k]
            k_t = th / px   # (tiles a pixel of the pose)
            sprites.append((pic, (x + dx * k_t, gy - dy * k_t, z), th * pic.get_height() / px))
        cam = self._cam(dark=bool(f.get("dark")))
        screen.blit(self.scene.render(size, cam, sprites), (0, 0))
        if f.get("numbers") and self.font and not f.get("dark"):
            from src.utils import Utils
            for k, (x, gy, z) in enumerate(spots):
                at = self.scene.project(size, cam, (x, gy, z))
                if at:
                    Utils.draw_text_outline(screen, str(k + 1), self.font, (255, 255, 255), int(at[0]), int(at[1]) + 26)

    def handle_events(self, events):
        pass

    def update(self):
        self.t += 1
        if self.t >= self.frames[self.i].get("dur", FPS * 2):
            self.i, self.t = self.i + 1, 0
            if self.i >= len(self.frames):
                self.i = len(self.frames) - 1
                self.finish()

    def finish(self):
        if getattr(self, "_done", False):
            return
        self._done = True
        if hasattr(self.back, "is_resuming"):
            self.back.is_resuming = True
        self.game.change_state(self.back)
        self.done()

    @staticmethod
    def pose(img, step, t, h):
        img = pygame.transform.smoothscale(img, (max(1, int(img.get_width() * h / img.get_height())), h))
        dx = dy = 0
        a = t / FPS * math.pi * 2
        if step == "spin":
            img = pygame.transform.rotate(img, 25 * math.sin(a))
        elif step == "hop":
            dy = -int(abs(math.sin(a)) * h * 0.25)
        elif step == "sway":
            dx = int(math.sin(a) * h * 0.18)
        elif step == "bow":
            k = 0.78 + 0.22 * abs(math.cos(a / 2))
            img = pygame.transform.smoothscale(img, (img.get_width(), max(1, int(img.get_height() * k))))
        return img, dx, dy

    def draw(self):
        from src.utils import Utils
        screen = self.game.screen
        sw, sh = screen.get_size()
        f = self.frames[self.i]
        if self.scene is not None:   # (the stage in live 3D, the Pokemon on it as 2D sprites)
            self._draw_3d(screen, f)
        elif f.get("dark"):
            screen.fill((0, 0, 0))
        else:
            screen.blit(self.bg, (0, 0))
            row = f.get("dancers") or []
            h = int(sh * (0.32 if len(row) > 4 else 0.38))
            for k, (img, step) in enumerate(row):
                if img is None:
                    continue
                pic, dx, dy = self.pose(img, step, self.t, h)
                cx = int(sw * (k + 1) / (len(row) + 1))
                screen.blit(pic, pic.get_rect(midbottom=(cx + dx, int(sh * 0.72) + dy)))
                if f.get("numbers"):
                    Utils.draw_text_outline(screen, str(k + 1), self.font, (255, 255, 255), cx, int(sh * 0.78))
        if f.get("caption") and self.font:
            Utils.draw_text_outline(screen, f["caption"], self.font, (255, 230, 120), sw // 2, 40)


def _dance_frames(game, n, first, second, stranger):
    mw = _mon_image(game, MAROWAK)
    hiker = game.assets.get_trainer_image("sm_hiker_gen7.png") if stranger is not None else None
    row1 = [(mw, s) for s in first]
    row2 = [((hiker or mw) if k == stranger else mw, s) for k, s in enumerate(second)]
    beat = FPS * 3
    return [{"caption": "The dance!", "dancers": row1, "dur": beat * 2, "numbers": True},
            {"caption": "...", "dark": True, "dur": FPS},
            {"caption": "Once more!", "dancers": row2, "dur": beat * 2, "numbers": True}]


def _lights_frames(game, shown):
    out = [{"caption": "The big screen flickers on...", "dur": FPS}]
    for pid in shown:
        out.append({"caption": "", "dancers": [(_mon_image(game, pid), "hop")], "dur": int(FPS * 1.6)})
    out.append({"caption": "The lights went out!", "dark": True, "dur": FPS * 2})
    return out


# ------------------------------------------------------------------------------------------------ the event
def event(state, ev, lines, show):
    from src.states.overworld.common import _resolve_lines
    from src.states.systems.pick_list import PickListState
    game = state.game
    story = game.story_manager

    if ev.get("dance"):
        n = int(ev["dance"])
        first, second, odd, stranger = dance_puzzle(n, RNG)
        frames, bg = _dance_frames(game, n, first, second, stranger), "kaza"
        q = ("Kiawe: Someone in the line wasn't a Marowak! Which dancer?" if stranger is not None
             else "Kiawe: One Marowak danced differently the second time! Which one?")
        opts = [f"The {ORDINAL[k]} from the left" for k in range(len(first))]
        right = odd
    else:
        n = int(ev.get("lights") or 1)
        shown, q, ids, right = lights_puzzle(n, RNG)
        frames, bg = _lights_frames(game, shown), "heya"
        opts = [_name(game, pid) for pid in ids]

    def chose(v):
        if v == right:
            if ev.get("flag"):
                story.story_flags[ev["flag"]] = True
            for f in ev.get("also_flags") or []:
                story.story_flags[f] = True
            show(_resolve_lines(game, ev.get("after") or ["Right!"]))
        else:
            show(_resolve_lines(game, ev.get("wrong") or ["Not quite! Watch again."]))

    def ask():
        game.change_state(PickListState(game, state, q, [(o, k) for k, o in enumerate(opts)], chose))

    def play():
        game.change_state(TrialShowState(game, state, bg, frames, ask))

    say = getattr(state, "show_message", None) or getattr(state, "show_dialogue", None)
    if lines and say:
        say(lines, callback=play)
    else:
        play()


def condition(story, arg):
    return False
