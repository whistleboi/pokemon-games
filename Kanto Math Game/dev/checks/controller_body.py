# ---- Controllers (12-15, Systems 2; Jordan: a Switch Pro Controller / Joy-Cons on Scarlet and Violet's default buttons;
#      src/core/pad.py, src/ui/pad_letters.py, CONTROLLER.md): the pad's presses, sent as SDL's own controller events
#      through the game's real frame, walk, talk, open the menus, pick answers, type and point. And the arrows reach the
#      screens that move their own cursor (src/ui/keyboard.py OWN_ARROWS).
#   bash dev/checks/run.sh controller
import ast
import glob

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


import src.core.pad as padlib
from src.ui import keyboard as kb

P = g.pad
NAMES = {v: k for k, v in padlib.BUTTONS.items()}
AX = {v: k for k, v in padlib.AXES.items()}


def frame(n=1):
    for _ in range(n):
        g._frame()


def send(kind, **kw):
    pygame.event.post(pygame.event.Event(kind, **kw))


def press(name, hold=False):
    if name in ("ZL", "ZR"):
        stick(name, 1.0)
        if not hold:
            stick(name, 0.0)
        return
    send(pygame.CONTROLLERBUTTONDOWN, button=NAMES[name], instance_id=0); frame()
    if not hold:
        let(name)


def let(name):
    send(pygame.CONTROLLERBUTTONUP, button=NAMES[name], instance_id=0); frame()


def stick(axis, v, n=1):
    send(pygame.CONTROLLERAXISMOTION, axis=AX[axis], value=int(v * 32767), instance_id=0); frame(n)


g.area_wipe = None


def go(st):
    g.change_state(st); g.state_changed_at = -10**6; g.area_wipe = None; frame(2)
    g.area_wipe = None
    return g.current_state


def name():
    return type(g.current_state).__name__


def settle(n=60):
    """Till the screen is ready, B moving any text on (the season's greeting in town)."""
    for _ in range(n):
        frame(); g.state_changed_at = -10**6
        if name() != "WalkTownState":
            if _ > 3:
                return
        elif P.walking() and g.area_wipe is None:
            return
        elif P._text() is not None:
            press("B")


print("1) Walking in town: the stick, the D-pad, A talks, the field's buttons")
from src.states.overworld.walk_town import WalkTownState
story.current_area_key = "LITTLEROOT_TOWN"; story.story_flags["hoenn_version"] = "OMEGA_RUBY"
me = mk(6); me.level = 50; me.current_hp = me.get_max_hp()
story.player_team = [me, mk(25)]
town = go(WalkTownState(g))
settle()
check(P.walking(), f"on the map, walking ({name()})")


def open_way(st):
    for n, (dx, dy) in padlib.DIRS.items():
        a, b = (st.player[0] + dx, st.player[1] + dy), (st.player[0] + 2 * dx, st.player[1] + 2 * dy)
        if st._open(a) and st._open(b) and a not in st.doors and b not in st.doors and a not in st._people() and b not in st._people():
            return n, (dx, dy)
    return None, None


way, d = open_way(town)
if way is None:
    town.player = next((x, y) for y in range(2, town.h - 2) for x in range(2, town.w - 2)
                       if all(town._open((x + i, y)) and (x + i, y) not in town.doors and (x + i, y) not in town._people() for i in range(3)))
    way, d = open_way(town)
at = tuple(town.player)
press(way, hold=True); frame(12); let(way); frame(20)
check(tuple(town.player) != at, f"the D-pad held {way} walks: {at} -> {tuple(town.player)}")
check(not g.keyboard.active, "no button is highlighted while walking")
town.player = at; town.anim = 0
axis = "lx" if d[0] else "ly"
stick(axis, 0.9 * (d[0] or d[1]), 12); stick(axis, 0.0, 20)
check(tuple(town.player) != at, f"the left stick walks: {at} -> {tuple(town.player)}")
still = tuple(town.player); frame(20)
check(tuple(town.player) == still and not P.keys, "let go, you stop")
read = []
town._talk, town._read, keep = (lambda t: read.append(t)), (lambda t: read.append(t)), (town._talk, town._read)
front = town._facing_tile()
town.signs = dict(town.signs) if isinstance(town.signs, dict) else town.signs
people = town._people
town._people = lambda: {front: {}}
press("A")
check(read == [front], f"A talks to who's in front ({read})")
town._people, town._talk, town._read = people, *keep
opened = []
town._open_pokedex = lambda: opened.append("dex")
press("-")
check(opened == ["dex"], "- opens the Pokedex")
press("B")
check(name() == "WalkTownState", "B does nothing on foot (it doesn't open the menu)")
press("+")
check(P.ride and pygame.key.get_mods() & pygame.KMOD_SHIFT, "+ rides / runs till it's pressed again")
press("+")
check(not P.ride and not pygame.key.get_mods() & pygame.KMOD_SHIFT, "+ again: walking")
stick(axis, 0.9); press("L3")
check(P.dash and pygame.key.get_mods() & pygame.KMOD_SHIFT, "the stick pressed in while walking: dash")
stick(axis, 0.0)
check(not P.dash, "the stick let go: no dash")
town.anim = 0; town._cam_swing = 90.0
press("L")
check(town._cam_swing == 0.0, "L puts the camera back")
ones = town._buttons()
hit = []
town._buttons = lambda: [(r, l, c, (lambda l=l: hit.append(l))) for r, l, c, _f in ones]
from src.world import journal_news   # (the Journal's little book is one of them while it's up, 12-20)
book_up = journal_news.rect(town)
stick("ZL", 1.0)
check(g.keyboard.only is not None and len(g.keyboard.only) == len(ones) + bool(book_up), "ZL held: the map's own buttons")
at = tuple(town.player)
press("DOWN"); press("A")
check(len(hit) == 1 and tuple(town.player) == at, f"the D-pad and A press one, without walking ({hit})")
press("LEFT")
check(not book_up or g.keyboard.focus[1] == book_up, "LEFT: over to the Journal's little book")
stick("ZL", 0.0)
check(g.keyboard.only is None and P.walking(), "ZL let go: the field again")
del town._buttons
press("X"); settle()
check(name() == "HomeMenuState", f"X opens the menu ({name()})")
press("X"); settle()
check(name() == "WalkTownState", f"X closes it ({name()})")
g.current_state.menu_entries = [type("E", (), {"text": "MAP", "callback": staticmethod(lambda: opened.append("map"))})]
press("Y")
check(opened[-1] == "map", "Y opens the map, where the menu has one")

print("2) The menus: the cursor, A, B, L and R")
from src.states.region_map import RegionMapState
back = go(WalkTownState(g)); settle()
go(RegionMapState(g, back)); press("Y"); settle()
check(name() == "WalkTownState", f"Y on the map closes it ({name()})")
from src.states.systems.options import OptionsState
o = go(OptionsState(g, back, lambda: g.change_state(back)))
tabs = [o.tab]
for b in ("R", "R", "L", "L", "L"):
    press(b); tabs.append(o.tab)
check(tabs == [0, 1, 2, 1, 0, len(o.tabs) - 1], f"L / R turn the Options' tabs ({tabs})")
o.tab = 0; o.row = 0
from src.states.systems import BagState
bag = go(BagState(g, back))
turned = []
bag.turn_item_page = turned.append
press("R"); press("L")
check(turned == [1, -1], f"L / R turn the Bag's page ({turned})")
press("DOWN")
check(g.keyboard.active and g.keyboard.focus, "the D-pad highlights a button")
first = g.keyboard.focus[0]
P.way_at = 0
press("DOWN", hold=True); P.way_at = 0; frame(); P.way_at = 0; frame(); let("DOWN")
check(g.keyboard.focus[0] != first, "held, the cursor goes on")
press("B"); settle()
check(name() != "BagState", f"B goes back ({name()})")
from src.states.systems.pokedex import PokedexState
for _pid in range(1, 12):
    g.data.data.setdefault("pokedex", {})
dex = go(PokedexState(g, back))
moved = []
for attr in ("move_cursor", "move", "_move", "step"):
    if hasattr(dex, attr):
        setattr(dex, attr, lambda *a, _f=getattr(dex, attr): (moved.append(a), _f(*a))[1])
before = {k: v for k, v in vars(dex).items() if isinstance(v, int)}
press("DOWN")
after = {k: v for k, v in vars(dex).items() if isinstance(v, int)}
check(moved or before != after, "the D-pad moves the Pokedex's own cursor (the arrows never reached it before)")
press("-"); settle()
check(name() != "PokedexState", "- closes the Pokedex")

print("3) In battle: FIGHT, a move, B back, X the Bag, R the once-a-battle button, the answer")
story.current_area_key = "ROUTE_101"
foe = mk(19); foe.level = 5; foe.current_hp = foe.get_max_hp()
b = WildBattleState(g, foe, "ROUTE_101")
go(b)
for _ in range(900):
    if b.phase == "MENU" and not b.dialogue_box.visible and b.action_menu.visible:
        break
    if b.dialogue_box.visible:
        press("B")
    frame()
check(b.phase == "MENU", f"B moves the text on, to the menu ({b.phase})")
g.keyboard.active, g.keyboard.focus = False, None
press("A")
check(g.keyboard.active, "A once: the first button is highlighted")
press("A")
check(b.phase == "MOVE_SELECT", f"A on FIGHT: the moves ({b.phase})")
press("B")
check(b.phase == "MENU", f"B: back to the menu ({b.phase})")
used = []
b.action_menu.special_buttons = [type("S", (), {"callback": staticmethod(lambda: used.append("TERA")), "rect": pygame.Rect(400, 600, 180, 60)})()]
press("R")
check(used == ["TERA"], "R: Terastallize (Mega, Z, Dynamax)")
b.action_menu.special_buttons = []
bagged = []
b._open_bag = lambda: bagged.append(1)
press("X")
check(bagged == [1], "X: the Bag")
b.open_move_menu(); g.state_changed_at = -10**6
g.keyboard.active, g.keyboard.focus = False, None
press("A"); press("A"); frame(5)
check(b.math_ui is not None and b.math_ui.visible, "a move picked: the question")
picked = []
b.math_ui.answer_grid.callback = picked.append
for attr in vars(b.math_ui.answer_grid):
    if callable(getattr(b.math_ui.answer_grid, attr)) and attr not in ("callback",):
        setattr(b.math_ui.answer_grid, attr, picked.append)
b.math_ui.answer_callback = picked.append
g.keyboard.active, g.keyboard.focus = False, None
press("A")
check(not picked, "A mashed doesn't answer: it shows the cursor first")
press("RIGHT"); press("A")
check(len(picked) == 1, f"the D-pad and A answer ({picked})")

print("4) The minigames: the arrows, Y / X / A for the answers, B never quits, + does")
from src.minigames.mantine_surf import MantineSurf
from src.minigames.arcade import PonytaDash, RouteCrossing
done = []
m = MantineSurf(g, done.append); go(m); m._play()
m.question = ["1 + 1 = ?", 2, [1, 2, 3], None]
took = []
m._answer = took.append
m.step = lambda: None
for n_ in "YXA":
    press(n_)
check(took == [0, 1, 2], f"Y, X, A are the three answers, left to right ({took})")
jumps = []
m.question = None; m.jump = lambda: jumps.append(1)
press("A")
check(jumps == [1], "no question: A jumps")
press("UP", hold=True)
check(m.lean == 1, "the D-pad leans (an arrow a minigame never got before)")
let("UP")
check(m.lean == 0, "let go, it levels out")
press("B")
check(not done, "B doesn't leave the game")
press("+")
check(done == [False], "+ leaves it")
c = RouteCrossing(g, done.append); go(c); c._play(); c.step = lambda: None
keys = []
c.on_key = keys.append
press("LEFT"); press("UP")
check(keys == [pygame.K_LEFT, pygame.K_UP], "each D-pad press is one step")
from src.minigames.kanto import SurgeCans
s = SurgeCans(g, done.append); go(s); s._play(); frame()
chosen = []
s._choose = chosen.append
press("RIGHT"); press("RIGHT"); press("A")
check(chosen == [1], f"choices that are only drawn take the cursor ({chosen})")

print("5) The right stick: a pointer, so every tap-only screen works")
t = go(OptionsState(g, back, lambda: None))
taps = []
t._tap = taps.append
P.at = [640, 360]
stick("rx", 1.0, 8)
check(P.pointing and pygame.mouse.get_pos() == (int(P.at[0]), int(P.at[1])), f"the pointer is where pygame's mouse says ({pygame.mouse.get_pos()})")
stick("rx", 0.0)
press("A", hold=True)
check(len(taps) == 1 and pygame.mouse.get_pressed()[0], "A taps there, and holds")
let("A")
check(not pygame.mouse.get_pressed()[0], "A let go")
press("DOWN")
check(not P.pointing, "the D-pad puts the pointer away")
send(pygame.KEYDOWN, key=pygame.K_DOWN, unicode="", mod=0); frame()
check(not P.in_use, "a key on the keyboard: the pad's hints go")

print("6) Typing a name")
from src.states.systems.text_prompt import TextPromptState
got = []
tp = go(TextPromptState(g, back, "NAME", "What name?", got.append, max_len=8))
press("X")
check(P.letters is not None, "X opens the letters")
frame(); press("A"); press("RIGHT"); press("A"); press("L"); press("A")
check(tp.text.upper() == "QWW", f"A types ({tp.text})")
press("B")
check(tp.text.upper() == "QW", f"B takes one back ({tp.text})")
press("Y"); press("+")
check(P.letters is None and tp.text.upper() == "QW ", "Y a space, + done")
press("A")
check(got and got[0].upper() == "QW", f"A confirms the name ({got})")

print("7) Nothing stays held")
story.current_area_key = "LITTLEROOT_TOWN"
go(WalkTownState(g)); settle()
press("RIGHT", hold=True)
check(pygame.K_RIGHT in P.keys, "held")
P._unplug(0); frame()
check(not P.keys and not P.held and not pygame.key.get_pressed()[pygame.K_RIGHT], "unplugged while walking: you stop")


class Fake:   # (a pad whose button came up while the screens changed and the event was thrown away)
    def get_button(self, b):
        return False

    def get_axis(self, a):
        return 0


press("LEFT", hold=True)
P.pads[0] = Fake(); frame(2)
check(not P.held and not P.keys, "a lost let-go is noticed")
P.pads.clear()
g.pad.let_go(); P._away()

print("8) Every screen that reads the arrows gets them, or is listed as leaving them to its buttons")
A = {"K_LEFT", "K_RIGHT", "K_UP", "K_DOWN"}
bases, reads, uses = {}, set(), set()
for path in glob.glob("src/**/*.py", recursive=True):
    tree = ast.parse(open(path, encoding="utf-8").read())
    for n in ast.walk(tree):
        if isinstance(n, ast.ClassDef):
            bases[n.name] = [ast.unparse(x).split(".")[-1] for x in n.bases]
            for x in ast.walk(n):
                if isinstance(x, ast.Attribute) and x.attr in A:
                    reads.add(n.name)
                if isinstance(x, (ast.Name,)) and x.id in ("uses_keyboard", "own_arrows") or isinstance(x, ast.FunctionDef) and x.name == "uses_keyboard":
                    uses.add(n.name)


def above(n, seen=()):
    return {n} | {u for x in bases.get(n, []) if x not in seen for u in above(x, (*seen, n))}


lost = [n for n in sorted(reads) if "GameState" in above(n) and "Minigame" not in above(n) and not above(n) & (uses | set(kb.OWN_ARROWS))
        and n not in kb.BUTTONS_FIRST and n != "WalkTownState"]
check(not lost, f"no screen's arrows are swallowed {lost}")
gone = [n for n in list(kb.OWN_ARROWS) + list(kb.BUTTONS_FIRST) if n not in bases]
check(not gone, f"the list names real screens {gone}")

print(f"##### {len(fails)} failures")
