# [REF-0098: Controllers]
"""Playing with a Switch Pro Controller or Joy-Cons (or any other pad SDL knows), USB or Bluetooth (Jordan, 12-15).
Nothing to install: pygame's own controller support reads them. See CONTROLLER.md for the whole layout.

Everything goes through here. Game._frame gives each frame's events to filter(), which turns the pad's into the key
presses and taps the screens already read; install() makes pygame.key.get_pressed() / get_mods() and
pygame.mouse.get_pressed() / get_pos() answer for the pad too, so the places that read a held key need nothing.

The buttons follow Scarlet and Violet's default controls, by their names (A is the right one on a Switch pad):
  left stick walk / move the cursor      stick pressed in: dash      right stick: the camera
  A talk, confirm    B back    X the menu (in battle: a Ball, the Bag)    Y the map    - the Pokedex    + ride
  L the camera back behind you    R Let's Go (in battle: Terastallize, and our other once-a-battle buttons)
  right stick pressed in, ours: the camera's distance, where the camera is yours (third_cam.SWING_REGIONS)
  ZL lock on, here: held on the map it goes to the buttons beside it    ZR ours: the guide arrow (a Ball there)
Read 12-15 at gamepedia.jp/pokemon-sv/archives/7099 (field, battle, map screen) and
shortcutposters.com/games/pokemon-scarlet-violet (L, R, and the same for the rest). Ours, as those games have no such
thing: the D-pad does what the stick does, L / R turn pages, the right stick moves a pointer where there's no camera
to turn (so every tap-only screen works), Y / X / A for the three answers in the action minigames.
"""
import math

import pygame

from src.ui.keyboard import BACK_WORDS

C = pygame
BUTTONS = {C.CONTROLLER_BUTTON_A: "A", C.CONTROLLER_BUTTON_B: "B", C.CONTROLLER_BUTTON_X: "X", C.CONTROLLER_BUTTON_Y: "Y",
           C.CONTROLLER_BUTTON_BACK: "-", C.CONTROLLER_BUTTON_START: "+",
           C.CONTROLLER_BUTTON_LEFTSHOULDER: "L", C.CONTROLLER_BUTTON_RIGHTSHOULDER: "R",
           C.CONTROLLER_BUTTON_LEFTSTICK: "L3", C.CONTROLLER_BUTTON_RIGHTSTICK: "R3",
           C.CONTROLLER_BUTTON_DPAD_UP: "UP", C.CONTROLLER_BUTTON_DPAD_DOWN: "DOWN",
           C.CONTROLLER_BUTTON_DPAD_LEFT: "LEFT", C.CONTROLLER_BUTTON_DPAD_RIGHT: "RIGHT"}
AXES = {C.CONTROLLER_AXIS_LEFTX: "lx", C.CONTROLLER_AXIS_LEFTY: "ly", C.CONTROLLER_AXIS_RIGHTX: "rx",
        C.CONTROLLER_AXIS_RIGHTY: "ry", C.CONTROLLER_AXIS_TRIGGERLEFT: "ZL", C.CONTROLLER_AXIS_TRIGGERRIGHT: "ZR"}
DIRS = {"UP": (0, -1), "DOWN": (0, 1), "LEFT": (-1, 0), "RIGHT": (1, 0)}
WAY_KEY = {(0, -1): pygame.K_UP, (0, 1): pygame.K_DOWN, (-1, 0): pygame.K_LEFT, (1, 0): pygame.K_RIGHT}

STICK_ON, STICK_OFF = 0.5, 0.35      # (how far the stick goes before it counts, and back before it stops)
DEAD = 0.2                           # (the right stick: less than this is nothing)
TRIGGER = 0.4
REPEAT_WAIT, REPEAT_EVERY = 380, 110   # (ms: a held direction moves the cursor again)
POINTER_SPEED = 620                  # (pixels a second, the stick all the way over)
CAM_TURN, CAM_TILT = 130, 70         # (degrees a second)

# What L / R send, by screen: each already turns its pages some way. Others: Page Up / Page Down.
PAGES = {"BagState": "wheel", "JournalState": "wheel", "PCState": "wheel", "PokemonDetailState": "arrows",
         "RegionMapState": "arrows", "DexEntryState": "arrows", "PoketchState": "arrows", "OptionsState": "tabs",
         "PickListState": "scroll", "CraftState": "scroll", "HisuiResearchState": "scroll"}
SPACE_SCREENS = ("AthlonState", "DreamRadarState", "OgreOustinState", "SuperContestState")   # (their action key is Space)

_PAD = None      # the game's pad, for the wrapped pygame calls
_REAL = {}


class _Keys:
    """pygame.key.get_pressed(), with the keys the pad is holding."""
    def __init__(self, real, held):
        self.real, self.held = real, held

    def __getitem__(self, key):
        return key in self.held or bool(self.real[key])

    def __len__(self):
        return len(self.real)

    def __iter__(self):
        return iter(self.real)


def install(pad):
    """The wrapped pygame calls answer for this pad (done once; a new Game's pad takes over)."""
    global _PAD
    _PAD = pad
    if _REAL:
        return
    _REAL.update(keys=pygame.key.get_pressed, mods=pygame.key.get_mods, buttons=pygame.mouse.get_pressed, pos=pygame.mouse.get_pos)

    def keys():
        real = _REAL["keys"]()
        return _Keys(real, _PAD.keys) if _PAD.keys else real

    def mods():
        return _REAL["mods"]() | (pygame.KMOD_LSHIFT if pygame.K_LSHIFT in _PAD.keys else 0)

    def buttons(*a, **k):
        real = _REAL["buttons"](*a, **k)
        return (True,) + tuple(real[1:]) if _PAD.clicking else real

    def pos(*a, **k):
        return (int(_PAD.at[0]), int(_PAD.at[1])) if _PAD.pointing else _REAL["pos"](*a, **k)
    pygame.key.get_pressed, pygame.key.get_mods = keys, mods
    pygame.mouse.get_pressed, pygame.mouse.get_pos = buttons, pos


class Pad:
    def __init__(self, game):
        self.game = game
        self.pads = {}               # instance id -> Controller
        self.held = set()            # the pad's buttons down now, by name
        self.axis = dict.fromkeys(AXES.values(), 0.0)
        self.keys = set()            # the keys it is holding for the screens
        self.way = (0, 0)            # the direction held, one way at a time
        self.way_at = 0
        self.sent = {}               # button -> the key it pressed (let go as the same one)
        self.ride = False            # + : riding / running until it's pressed again
        self.dash = False            # the stick pressed in: until it's let go
        self.in_use = False          # the pad was the last thing touched (its pointer and hints show)
        self.pointing, self.clicking = False, False
        self.at = [game.width // 2, game.height // 2]
        self.letters = None          # the on-screen letters (src/ui/pad_letters.py)
        self.last = pygame.time.get_ticks()
        self.out = []
        try:
            from pygame._sdl2 import controller
            controller.init()
            self.sdl = controller
            for i in range(controller.get_count()):
                self._plug(i)
        except (ImportError, pygame.error):
            self.sdl = None
        install(self)

    # ------------------------------------------------------------------ plugged in, taken out
    def _plug(self, index):
        try:
            if self.sdl is not None and self.sdl.is_controller(index):
                c = self.sdl.Controller(index)
                self.pads[c.as_joystick().get_instance_id()] = c
        except (pygame.error, AttributeError, ValueError):
            pass

    def _unplug(self, instance):
        self.pads.pop(instance, None)
        self.let_go()

    def let_go(self):
        """Nothing is held any more (unplugged, or the window is away)."""
        for name in list(self.held):
            self._up(name)
        self.axis = dict.fromkeys(self.axis, 0.0)
        self._steer()
        self.held.clear()
        self.dash = False

    def _truth(self):
        """A button let go while its event was thrown away (a new screen clears the queue) comes up here."""
        if not self.pads:
            return
        try:
            down = {name for c in self.pads.values() for b, name in BUTTONS.items() if c.get_button(b)}
            axes = [{n: c.get_axis(a) / 32767.0 for a, n in AXES.items()} for c in self.pads.values()]
        except pygame.error:
            return
        for name in [n for n in self.held if n not in down and n not in ("ZL", "ZR")]:
            self._up(name)
        for n in self.axis:
            self._axis(n, max((a[n] for a in axes), key=abs))

    # ------------------------------------------------------------------ each frame
    def filter(self, events):
        """The frame's events with the pad's made into keys and taps."""
        self.out = out = []
        now = pygame.time.get_ticks()
        dt, self.last = min(0.1, (now - self.last) / 1000.0), now
        for e in events:
            if e.type == pygame.CONTROLLERDEVICEADDED:
                self._plug(e.device_index)
            elif e.type == pygame.CONTROLLERDEVICEREMOVED:
                self._unplug(e.instance_id)
            elif e.type == pygame.CONTROLLERBUTTONDOWN:
                if e.button in BUTTONS:
                    self._down(BUTTONS[e.button])
            elif e.type == pygame.CONTROLLERBUTTONUP:
                if e.button in BUTTONS:
                    self._up(BUTTONS[e.button])
            elif e.type == pygame.CONTROLLERAXISMOTION:
                if e.axis in AXES:
                    self._axis(AXES[e.axis], max(-1.0, min(1.0, e.value / 32767.0)))
            elif e.type in (pygame.JOYAXISMOTION, pygame.JOYBUTTONDOWN, pygame.JOYBUTTONUP, pygame.JOYHATMOTION):
                pass   # (the same presses again, under the pad's raw numbers)
            else:
                if e.type in (pygame.KEYDOWN, pygame.MOUSEBUTTONDOWN) or (
                        e.type == pygame.MOUSEMOTION and self.in_use and math.hypot(*getattr(e, "rel", (0, 0))) > 3):
                    self._away()
                out.append(e)
        self._truth()
        self._repeat(now)
        self._right_stick(dt)
        self._hold_keys()
        self._focus()
        return out

    def _away(self):
        """The keyboard, the mouse or a finger is in use again."""
        self.in_use = self.pointing = self.clicking = False
        self.letters = None
        pygame.mouse.set_visible(True)

    def _touched(self):
        self.in_use = True

    # ------------------------------------------------------------------ what's on screen
    @property
    def state(self):
        return self.game.current_state

    def _name(self):
        return type(self.state).__name__

    def walking(self):
        """On a walked map with nothing else going on: the field's buttons."""
        s = self.state
        if self._name() not in ("WalkTownState", "DungeonState") or getattr(s, "mode", "MAP") != "MAP":
            return False
        if self._text() is not None or getattr(s, "qp_open", False):
            return False
        busy = getattr(s, "_busy", None)
        return not (callable(busy) and busy())

    def minigame(self):
        from src.minigames.base import Minigame
        return isinstance(self.state, Minigame) and self.state.phase == "PLAY"

    def _text(self):
        return self.game.keyboard._dialogue()

    def answers(self):
        """An action minigame's answers on screen (the stick is busy steering): Y, X, A, B pick them, left to right."""
        s = self.state
        if not self.minigame():
            return []
        if type(s).__name__ == "TargetPractice":
            return [t[0] for t in s.targets][:4]
        q = getattr(s, "question", None)
        fn = getattr(s, "_answer_rects", None) or getattr(s, "answer_rects", None)
        if not q or fn is None or (len(q) > 3 and q[3] is not None):
            return []
        return list(fn())[:4]

    def choices(self):
        """Things to pick that are drawn, not buttons: the cursor goes between these only (None: the screen's own buttons)."""
        s, name = self.state, self._name()
        if self.minigame():
            if hasattr(s, "choice_rects"):
                return list(s.choice_rects())
            if name == "TypeClash":
                return [r for r, _t in s._buttons()]
            return None
        mode = getattr(s, "mode", None)
        if name in ("DungeonState", "SafariState") and mode == "MATH" or name == "BerryCrushState" and mode == "SUM":
            return list(s._answer_rects())
        if mode == "SWARM" and (getattr(s, "_sw", None) or {}).get("phase") == "ASK":
            return list(s._sw_answer_rects())
        if name == "MovieState" and s.stage in ("pick", "beat"):
            return list(s.buttons)
        if name == "MusicalState" and s.stage in ("pick_mon", "pick_show", "dress"):
            return [b[0] for b in s.buttons]
        if name == "OgreOustinState" and s.phase == "MENU":
            return list(s._mode_rects().values())
        if name in ("RadarState", "DowseState") and s.spots:
            return [r for r, _cb in s.spots] + [pygame.Rect(b.rect) for b in self.game.ui_manager.elements
                                                if getattr(b, "callback", None) and getattr(b, "visible", False)]
        if "ZL" in self.held and self.walking():   # (the map's own buttons: the Bag, the party, FISH, MEGA...)
            from src.world import journal_news   # (and what's new in the Journal: 12-20)
            _new = self.game.keyboard.aside = journal_news.rect(s)
            return [pygame.Rect(b[0]) for b in s._buttons()] + ([_new] if _new else [])   # (not MENU: that is X)
        return None

    def _focus(self):
        nav = self.game.keyboard
        rects = self.choices() if self.in_use else None
        if (rects is None) != (nav.only is None):
            nav.focus, nav.active = None, False
        nav.only = rects

    # ------------------------------------------------------------------ sending keys and taps
    def _key(self, key, direct=False, up=False, mod=0):
        """direct: straight to the screen, past the on-screen buttons' highlight (src/ui/keyboard.py)."""
        self.out.append(pygame.event.Event(pygame.KEYUP if up else pygame.KEYDOWN, key=key, unicode="", mod=mod, scancode=0, pad=True, direct=direct))

    def _mouse(self, kind, pos, button=1):
        kinds = {"down": pygame.MOUSEBUTTONDOWN, "up": pygame.MOUSEBUTTONUP}
        self.out.append(pygame.event.Event(kinds[kind], button=button, pos=(int(pos[0]), int(pos[1])), pad=True))

    def _tap(self, pos):
        self._mouse("down", pos)
        self._mouse("up", pos)

    def _press(self, name, key, direct=False):
        self.sent[name] = key
        self._key(key, direct)

    # ------------------------------------------------------------------ the buttons
    def _down(self, name):
        if name in self.held:
            return
        self.held.add(name)
        self._touched()
        if name in DIRS:
            return self._steer()
        if self.letters is not None and self.letters.button(name):
            return
        fn = {"A": self._a, "B": self._b, "X": self._x, "Y": self._y, "+": self._plus, "-": self._minus, "L": self._l, "R": self._r,
              "L3": self._l3, "R3": self._r3, "ZR": self._zr}.get(name)
        if fn:
            fn()

    def _up(self, name):
        self.held.discard(name)
        if name in DIRS:
            return self._steer()
        if name == "A" and self.clicking:
            self.clicking = False
            self._mouse("up", self.at)
        key = self.sent.pop(name, None)
        if key is not None:
            self._key(key, up=True)

    def _a(self):
        s, picks = self.state, self.answers()
        if len(picks) > 2:
            return self._tap(picks[2].center)
        if self.pointing:
            self.clicking = True
            return self._mouse("down", self.at)
        if self._name() == "PracticeState":   # (Dendra's poses are these four buttons)
            return self._press("A", pygame.K_2, True)
        space = self.minigame() or self._name() in SPACE_SCREENS
        self._press("A", pygame.K_SPACE if space else pygame.K_RETURN)
        if self._name() == "AthlonState" and getattr(s, "phase", "") == "play":
            self._key(pygame.K_3)   # (the third Pokemon or lane, in the events that have three)

    def _b(self):
        s, name, picks = self.state, self._name(), self.answers()
        if picks:
            return self._tap(picks[3].center) if len(picks) > 3 else None
        if self.minigame():
            return None   # (a slip of the thumb doesn't leave the game: + does)
        own = {"PracticeState": pygame.K_3, "OgreOustinState": pygame.K_b, "AthlonState": pygame.K_s}.get(name)
        if own is not None and getattr(s, "phase", "") not in ("MENU", "END"):
            return self._press("B", own, True)
        nav = self.game.keyboard
        if self._text() is not None and not any(t[2] in BACK_WORDS for t in nav._targets()):
            return self._press("B", pygame.K_RETURN)   # (B moves the text on too)
        if self.walking():
            return self._press("B", pygame.K_b, True)   # (the Rotom Bike's turbo; Koraidon / Miraidon's jump)
        if name in ("WalkTownState", "DungeonState") and getattr(s, "mode", "MAP") in ("MAP", "CHOICE", "MATH", "SWARM") and not getattr(s, "qp_open", False) \
                and not any(t[2] in BACK_WORDS for t in nav._targets()):
            return None   # (Esc would open the menu there)
        self._press("B", pygame.K_ESCAPE)

    def _x(self):
        s, name, picks = self.state, self._name(), self.answers()
        if picks:
            return self._tap(picks[1].center) if len(picks) > 1 else None
        if self._box() is not None:
            return self._open_letters()
        own = {"PracticeState": pygame.K_1, "AthlonState": pygame.K_2, "MusicalState": pygame.K_s}.get(name)
        if own is not None:
            return self._press("X", own, True)
        if self.walking():
            return self._press("X", pygame.K_m, True)
        if name in ("HomeMenuState", "DeviceMenuState", "MenuGridState"):
            return self._press("X", pygame.K_ESCAPE)
        if name == "DungeonState" and s.mode == "CHOICE":   # (which Ball)
            return self._press("X", pygame.K_b, True)
        ball = getattr(s, "btn_ball", None)
        if ball is not None and ball.visible and ball in self.game.ui_manager.elements:
            return ball.callback()
        bag = self._menu_button("BAG")
        if bag is not None:
            bag.callback()

    def _y(self):
        name, picks = self._name(), self.answers()
        if picks:
            return self._tap(picks[0].center)
        own = {"PracticeState": pygame.K_4, "AthlonState": pygame.K_1, "MusicalState": pygame.K_a}.get(name)
        if own is not None:
            return self._press("Y", own, True)
        if name == "RegionMapState":   # (Y opens the map and closes it)
            return self._press("Y", pygame.K_ESCAPE)
        if self.walking():
            for b in getattr(self.state, "menu_entries", None) or []:
                if getattr(b, "text", "") == "MAP" and b.callback:
                    return b.callback()

    def _minus(self):
        if self._name() == "PokedexState":
            return self._press("-", pygame.K_ESCAPE)
        if self.walking() and hasattr(self.state, "_open_pokedex"):
            self.state._open_pokedex()

    def _plus(self):
        if self.minigame() or self._name() == "AthlonState":
            return self._press("+", pygame.K_ESCAPE)
        if self.walking() or self._name() == "Soaring3DState":
            from src.world import paldea_jump   # (Koraidon / Miraidon: on, or off - 12-20)
            if self.walking() and paldea_jump.ride_button(self.state):
                self.ride = False
                return self._press("+", pygame.K_r, True)
            self.ride = not self.ride

    def _r3(self):
        """The right stick pressed in: the camera further back, further still, close, then its own distance (12-16)."""
        from src.world import third_cam
        if self._camera() and third_cam.free(self.state):
            third_cam.next_distance(self.state)

    def _zr(self):
        if self.walking():   # (the guide arrow: the way to the Journal's next stop, 12-16)
            self._press("ZR", pygame.K_q, True)

    def _l3(self):
        self.dash = bool(self._stick())

    def _menu_button(self, word):
        """The battle menu's button of that name, while the menu is up."""
        menu = getattr(self.state, "action_menu", None)
        if menu is None or not getattr(menu, "visible", False) or menu not in self.game.ui_manager.elements:
            return None
        return next((b for b in menu.buttons if str(b.text).upper() == word and b.callback), None)

    def _l(self):
        if self.walking():
            from src.world import third_cam
            third_cam.reset(self.state)
            return
        self._page(-1)

    def _r(self):
        if self.walking():
            go = getattr(self.state, "lets_go", None)
            return go() if callable(go) else None
        menu = getattr(self.state, "action_menu", None)
        if self._menu_button("BAG") is not None:
            special = next((b for b in getattr(menu, "special_buttons", []) if b.callback), None)
            return special.callback() if special else None
        self._page(1)

    def _page(self, n):
        how = PAGES.get(self._name(), "keys")
        mid = (self.game.width // 2, self.game.height // 2)
        if how == "wheel":
            self._mouse("down", mid, 4 if n < 0 else 5)
        elif how == "scroll":
            self.out.append(pygame.event.Event(pygame.MOUSEWHEEL, x=0, y=-n * 3, flipped=False, pad=True))
        elif how == "arrows":
            self._key(pygame.K_LEFT if n < 0 else pygame.K_RIGHT, direct=True)
        elif how == "tabs":   # (Tab only goes on: once for the next, all the way round for the last)
            for _ in range(1 if n > 0 else len(self.state.tabs) - 1):
                self._key(pygame.K_TAB, direct=True)
        else:
            self._key(pygame.K_PAGEUP if n < 0 else pygame.K_PAGEDOWN, direct=True)

    # ------------------------------------------------------------------ the sticks
    def _axis(self, name, value):
        self.axis[name] = value
        if name in ("ZL", "ZR"):
            if value > TRIGGER:
                self._down(name)
            elif name in self.held and value < TRIGGER / 2:
                self._up(name)
        elif name in ("lx", "ly"):
            self._steer()
        elif abs(value) > DEAD:
            self._touched()

    def _stick(self):
        """The way the left stick or the D-pad points: one of eight, or None."""
        d = [DIRS[n] for n in DIRS if n in self.held]
        x, y = sum(a for a, _ in d), sum(b for _, b in d)
        if x or y:
            return (x, y)
        lx, ly = self.axis["lx"], self.axis["ly"]
        if math.hypot(lx, ly) < (STICK_OFF if self.way != (0, 0) else STICK_ON):
            return None
        k = round(math.degrees(math.atan2(ly, lx)) / 45) % 8
        return ((1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1))[k]

    def _one_way(self, way):
        """A diagonal as the straight way it leans to (the one already going, when it's even)."""
        if way is None:
            return (0, 0)
        if 0 in way:
            return way
        parts = ((way[0], 0), (0, way[1]))
        lx, ly = abs(self.axis["lx"]), abs(self.axis["ly"])
        if self.way in parts and abs(lx - ly) < 0.25:
            return self.way
        return parts[0] if lx >= ly else parts[1]

    def _steer(self):
        new = self._one_way(self._stick())
        if new == self.way:
            return
        old, self.way = self.way, new
        self.way_at = pygame.time.get_ticks() + REPEAT_WAIT
        if old != (0, 0):
            self._key(WAY_KEY[old], up=True)
        if new == (0, 0):
            self.dash = False
            return
        self._touched()
        self._move(new)

    def _move(self, way):
        self.pointing = False
        if self.letters is not None:
            return self.letters.move(*way)
        self._hold_keys()
        s = self.state
        if way[0] and hasattr(s, "rect_left") and self._box() is not None and self._name() == "CharacterSelectionState":
            return self._tap((s.rect_left if way[0] < 0 else s.rect_right).center)   # (its < and > are only taps)
        self._key(WAY_KEY[way])

    def _repeat(self, now):
        if self.way == (0, 0) or now < self.way_at or self.walking() or self.minigame():
            return
        self.way_at = now + REPEAT_EVERY
        self._move(self.way)

    def _live_map(self):
        s = self.state
        fn = getattr(s, "_dl_live", None) if hasattr(s, "run") else getattr(s, "_live", None)
        try:
            return bool(callable(fn) and fn())
        except Exception:
            return False

    def _hold_keys(self):
        """The keys held for the screens that read them each frame."""
        keys, way = set(), self._stick()
        if way is not None and self.letters is None and self.game.keyboard.only is None:
            flat = self._name() in ("WalkTownState", "DungeonState", "CoopWorldState") and not self._live_map()
            if flat:   # (a tile map seen from above: four ways)
                keys.add(WAY_KEY[self.way if self.way != (0, 0) else self._one_way(way)])
            else:
                keys.update(WAY_KEY[w] for w in ((way[0], 0), (0, way[1])) if w != (0, 0))
        if "A" in self.held and self.sent.get("A"):
            keys.add(self.sent["A"])
        if "B" in self.held and self.sent.get("B") == pygame.K_b:   # (held: Koraidon / Miraidon flies higher)
            keys.add(pygame.K_b)
        if (self.dash or self.ride) and self._name() in ("WalkTownState", "DungeonState", "Soaring3DState"):
            keys.add(pygame.K_LSHIFT)
        self.keys = keys

    def _camera(self):
        """Can the right stick turn the camera here?"""
        from src.world import third_cam
        return self.walking() and "ZL" not in self.held and self._live_map() and third_cam.can_swing(self.game) and not third_cam.locked(self.state)

    def _right_stick(self, dt):
        x, y = self.axis["rx"], self.axis["ry"]
        size = math.hypot(x, y)
        if size < DEAD:
            return
        k = min(1.0, (size - DEAD) / (1 - DEAD)) / size
        x, y = x * k, y * k
        if self._camera():
            from src.world import third_cam
            s = self.state
            s._cam_swing = (float(getattr(s, "_cam_swing", 0) or 0) - x * CAM_TURN * dt) % 360
            lo, hi = third_cam.TILT_RANGE
            s._cam_tilt = max(lo, min(hi, float(getattr(s, "_cam_tilt", 0.0) or 0.0) + y * CAM_TILT * dt))
            return
        if not self.pointing:
            self.pointing = True
            self.at = list(_REAL["pos"]())
            self.game.keyboard.active = False
            pygame.mouse.set_visible(False)   # (the pad's own pointer is drawn instead)
        old = tuple(self.at)
        self.at = [max(0, min(self.game.width - 1, self.at[0] + x * POINTER_SPEED * dt)),
                   max(0, min(self.game.height - 1, self.at[1] + y * POINTER_SPEED * dt))]
        rel = (int(self.at[0]) - int(old[0]), int(self.at[1]) - int(old[1]))
        self.out.append(pygame.event.Event(pygame.MOUSEMOTION, pos=(int(self.at[0]), int(self.at[1])), rel=rel,
                                           buttons=(1 if self.clicking else 0, 0, 0), pad=True))

    # ------------------------------------------------------------------ typing
    def _box(self):
        """The box to type in on this screen, or None (as the phone's keyboard finds it: src/core/android.py)."""
        get = getattr(self.state, "text_input_rect", None)
        try:
            return pygame.Rect(get()) if callable(get) and get() else None
        except (TypeError, ValueError):
            return None

    def _open_letters(self):
        from src.ui.pad_letters import PadLetters
        if self._name() == "PCState":
            self.state.search_active = True
        self.letters = PadLetters(self)

    def type(self, ch):
        self.out.append(pygame.event.Event(pygame.KEYDOWN, key=0, unicode=ch, mod=0, scancode=0, pad=True, direct=True))

    # ------------------------------------------------------------------ drawing
    def draw(self, screen):
        if not self.in_use:
            return
        if self.letters is not None and (self.letters.state is not self.state or self._box() is None):
            self.letters = None
        if self.letters is not None:
            return self.letters.draw(screen)
        for r, name in zip(self.answers(), "YXAB"):
            self.badge(screen, name, (r.left + 4, r.top + 4))
        box = self._box()
        if box is not None:
            self.badge(screen, "X", (box.right - 4, box.top + 4))
        if "ZL" in self.held and self.walking():
            self._legend(screen)
        if self.pointing:
            x, y = int(self.at[0]), int(self.at[1])
            pts = [(x, y), (x, y + 28), (x + 8, y + 21), (x + 20, y + 20)]
            pygame.draw.polygon(screen, (255, 214, 64) if self.clicking else (255, 255, 255), pts)
            pygame.draw.polygon(screen, (20, 20, 28), pts, 3)

    def badge(self, screen, name, at):
        """A button's letter in a round badge."""
        from src.ui import theme
        pygame.draw.circle(screen, (28, 30, 40), at, 19)
        pygame.draw.circle(screen, (255, 255, 255), at, 19, 3)
        f = self.game.assets.fonts["label"]
        theme.shadow_text(screen, name, f, at[0], at[1], color=(255, 255, 255), shadow=(0, 0, 0), align="center")

    LEGEND = (("A", "Talk"), ("X", "Menu"), ("Y", "Map"), ("-", "Pokedex"), ("+", "Run, ride"), ("L", "Camera"), ("ZR", "Guide"))

    def _legend(self, screen):
        f = self.game.assets.fonts["label"]
        from src.ui import theme
        from src.world import third_cam
        legend = [x for x in self.LEGEND if x[0] != "L" or (self._live_map() and third_cam.can_swing(self.game))]
        widths = [58 + f.size(t)[0] for _n, t in legend]
        bar = pygame.Rect(0, 0, sum(widths) + 30, 56)
        bar.midbottom = (self.game.width // 2, self.game.height - 12)
        theme.draw_panel(screen, bar, radius=12)
        x = bar.x + 34
        for (name, text), w in zip(legend, widths):
            self.badge(screen, name, (x, bar.centery))
            theme.shadow_text(screen, text, f, x + 26, bar.centery - f.get_height() // 2, color=(255, 255, 255), shadow=(0, 0, 0))
            x += w
