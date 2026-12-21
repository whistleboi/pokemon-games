# UI polish batch 10 (Jordan 12-20, region/ui-polish): the Town Map, Fly's map and list, and the flight itself - always three
# parts: Pikachu lifts you out of the map you're on, one random place in the middle, down onto your spot in the town.
# From playthrough saves (read, never written), through Game._frame as the game runs it; pictures in out/ui_fly.
#   bash dev/checks/run.sh ui_fly
import glob
import json
import os
from src.states import region_map as rm
from src.states.systems import fly_map as fm
from src.states.systems import fly_scene as fs
from src.states.systems import fly_stages as fst

fails = []
OUT = os.path.join(S, "ui_fly")
os.makedirs(OUT, exist_ok=True)
g.dungeon_routes = True; g.walk_towns = True; g.live3d_headless = True


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


def frame(n=1):
    for _ in range(n):
        g._frame()


def snap(name):
    pygame.image.save(g.screen, os.path.join(OUT, name + ".png"))


def saves_dir():
    d = os.path.abspath(os.getcwd())
    for _ in range(8):
        if os.path.isdir(os.path.join(d, "kanto_handoff")):
            return os.path.join(d, "kanto_handoff", "playthrough_saves")
        d = os.path.dirname(d)
    return ""


def load(region):
    """The furthest of a region's playthrough saves, on the map it stands on."""
    found = glob.glob(os.path.join(saves_dir(), region + "_playthrough", "*.json"))
    if not found:
        return False
    num = lambda p: int("".join(c for c in os.path.basename(p).split(".")[0].rsplit("_", 1)[-1] if c.isdigit()) or 0)
    sv = json.load(open(max(found, key=lambda p: (num(p), os.path.getmtime(p))), encoding="utf-8"))
    g.data.data = sv["data"]
    g.load_game_data()
    g.player_name, g.player_character = sv["player"]
    return True


def enter(key):
    from src.states.overworld import AreaTransitionState
    g.fly_arrival = None
    fm.fly_land(g, key)
    for _ in range(200):
        frame()
        if fs.is_map(g.current_state) and getattr(g, "area_wipe", None) is None:
            break
    for _ in range(40):
        frame()
    return g.current_state


def magenta():
    a = pygame.surfarray.array3d(g.screen)
    return int(((a[:, :, 0] > 250) & (a[:, :, 1] < 5) & (a[:, :, 2] > 250)).sum())


def trip(tag, to, style, pics=True):
    """Fly there for real; the state you land in, and what was seen on the way."""
    old = g.current_state
    pick, fst.pick = fst.pick, lambda game: style
    seen = {"parts": [], "still": True, "lift": 0}
    try:
        sc = fm.flight(g, lambda: fm.fly_land(g, to), to)
    finally:
        fst.pick = pick
    g.change_state(sc)
    want_up = {10: "1a_down_to_you", fs.DOWN_TO_YOU + 3: "1b_catch", fs.DOWN_TO_YOU + fs.GRAB + 14: "1c_up"}
    want_over = {20: "2a_over", 50: "2b_over", 74: "2c_over"}
    want_down = {14: "3a_down", 26: "3b_down", fs.LOWER + 1: "3c_landed", fs.LOWER + 12: "3d_away"}
    for _ in range(600):
        was = g.current_state
        t = sc.t
        frame()
        if g.current_state is sc:
            seen["parts"].append(sc.part)
            n = want_up.get(sc.t) if sc.part == "up" else want_over.get(sc.t - fs.UP)
        else:
            arr = getattr(g, "fly_arrival", None)
            if arr is None:
                break
            if arr.t:
                seen["parts"].append("down")
            n = want_down.get(arr.t - 1)
        if n and pics:
            snap(f"{tag}_{n}")
    seen["at"] = sc.at
    return g.current_state, sc, seen


def page(name, st):
    g.change_state(st)
    for _ in range(60):   # (the page's opening wipe, over)
        frame()
        if getattr(g, "area_wipe", None) is None:
            break
    g._fade_left = 0
    pygame.mouse.set_pos((2, 2))
    before = [pygame.Rect(b.rect) for b in g.ui_manager.elements if getattr(b, "visible", False) and hasattr(b, "rect")]
    g.current_state.draw()
    snap(name)
    clash = [(a, b) for i, a in enumerate(before) for b in before[i + 1:] if a.colliderect(b)]
    off = [r for r in before if not g.screen.get_rect().contains(r)]
    check(g.current_state is st and not clash and not off, f"{name}: drawn, no button over another or off the screen {clash[:1] or off[:1] or ''}")
    return st


def click(pos):
    g.state_changed_at = -10 ** 6
    for k in (pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP):
        pygame.event.post(pygame.event.Event(k, button=1, pos=(int(pos[0]), int(pos[1]))))
        frame()


print("1) The Town Map, Fly's map and its list")
SPOTS = {"johto": ("NEW_BARK_TOWN", "GOLDENROD_CITY"), "kanto": ("PALLET_TOWN", "CELADON_CITY"), "hoenn": ("LITTLEROOT_TOWN", "SLATEPORT_CITY")}
backs = {}
for region, (home, town) in SPOTS.items():
    check(load(region), f"{region}: a save")
    back = enter(home)
    m = page(f"map_{region}", rm.RegionMapState(g, back))
    got = m._picked()
    check(bool(got) and got[2] == home, f"the panel opens on where you are ({got and got[0]})")
    check(not m.map_rect.inflate(18, 18).colliderect(m.side_rect) and m.map_rect.bottom + 9 <= m.bar_rect.y,
          "the map, its panel and the line of words stand apart")
    m = page(f"fly_{region}", rm.RegionMapState(g, back, fly=True))
    check(not m.btn_fly.visible, "no FLY button till a town is picked")
    click(dict(m.towns())[town])
    check(m.selected == town and m.btn_fly.visible and m._picked()[2] == town, f"a tap picks {town}, the panel shows it, FLY is there")
    page(f"fly_{region}_picked", m)
f = page("fly_list", fm.FlyState(g, back))
check(len(f.cell_buttons) > 5, f"the town list ({len(f.cell_buttons)} towns)")
check(load("hisui"), "hisui: a save")
back = enter("ASPIRATION_HILL")
m = page("map_hisui", rm.RegionMapState(g, back))
check(m.land is not None and m._picked()[2] == "ASPIRATION_HILL", "Hisui: your land's own map, the panel on your camp")
m.open_land(None)
page("map_hisui_all", m)
load("johto")
back = enter("JOHTO_ROUTE_29")
g.story_manager.current_area_key = "JOHTO_ROUTE_29"
nav = page("pokenav", fm.PokeNavState(g, back))
check(len(nav.pool) > 2, f"the PokeNav lists the route's wild Pokemon ({len(nav.pool)})")

print("2) The flight: out of the map, over, down onto your spot")
load("johto")
g.data.data["pokedex"] = {}
back = enter("NEW_BARK_TOWN")
check(fs.carrier(g) is not None, "no Pikachu caught yet: your own Pokemon carries you")
g.data.data["pokedex"]["25-normal"] = {"id": 25, "name": "Pikachu"}
check(fs.carrier(g) is None, "a Pikachu caught: its balloons")
st, sc, seen = trip("johto", "VIOLET_CITY", "seabed")
order = [p for i, p in enumerate(seen["parts"]) if not i or p != seen["parts"][i - 1]]
check(order == ["up", "over", "down"], f"three parts, in order ({order})")
check(getattr(st, "area_key", None) == "VIOLET_CITY" and g.fly_arrival is None, "you land in the town you picked")
check(sc.waited == 0, f"no wait for the middle place ({sc.waited} frames)")
check(seen["at"] is not None and 40 < seen["at"].h < 300, f"you're found on the map ({seen['at']})")
frame(3)
check(not getattr(g, "fly_lift", None) and not getattr(g, "fly_bare", False) and magenta() == 0, "the map is itself again after")
last = [fst.pick(g) for _ in range(40)]
check(all(a != b for a, b in zip(last, last[1:])) and len(set(last)) > 5, f"the middle is random, never the same twice running ({len(set(last))} places)")

print("3) Every middle place is there and drawn")
check(sorted(fst.usable(g)) == sorted(fst.STAGES), f"all {len(fst.STAGES)} on disk")
for key in fst.STAGES:
    s = fst.Stage(g, key)
    for _ in range(400):
        if s.ready:
            break
        s.step(0.2)
    looks = []
    for u in (0.1, 0.5, 0.9):
        pic = s.draw((g.width, g.height), u, u * 3.7, None)
        small = pygame.surfarray.array3d(pygame.transform.smoothscale(pic.convert(), (64, 36))).astype("i2")
        dark = float((small.sum(axis=2) < 30).mean())
        looks.append((float(small.std()), dark))
    pygame.image.save(pic, os.path.join(OUT, f"over_{key}.png"))
    s.release()
    check(s is not None and all(a > 12 and d < 0.12 for a, d in looks), f"{key}: a full picture all the way ({', '.join(f'{a:.0f}/{d:.2f}' for a, d in looks)})")

print("4) A tap skips on; without live 3D; more than one of you; a guest")
sc = fm.flight(g, lambda: fm.fly_land(g, "NEW_BARK_TOWN"), "NEW_BARK_TOWN")
g.change_state(sc)
frame(12)
click((400, 300))
for _ in range(120):
    frame()
    if fs.is_map(g.current_state) and g.fly_arrival is not None and g.fly_arrival.t > 4:
        break
check(sc.done and g.fly_arrival is not None, "a tap goes straight to the landing")
click((400, 300))
check(g.fly_arrival is None and g.current_state.area_key == "NEW_BARK_TOWN", "a tap there sets you down")
g.live3d = False
sc = fm.flight(g, lambda: None, "VIOLET_CITY")
check(sc.style in fs.FLAT and sc.stage is None, f"no live 3D: the flat {sc.style}")
sc.t = fs.UP + 40
sc.draw()
snap("flat")
g.live3d = True
host = g.current_state
g.fly_arrival = None
sc = fs.FlyScene(g, lambda: g.change_state(host), "peaks", ["red", "leaf", "male"], pump=lambda: True)
g.change_state(sc)
parts = []
for _ in range(500):
    frame()
    if sc.t == fs.UP + 45:
        snap("three_riders")
    parts.append(sc.part if g.current_state is sc else "down")
    if g.current_state is not sc and g.fly_arrival is None:
        break
check(sc.style == "peaks" and g.current_state is host and g.fly_arrival is None and {"up", "over", "down"} <= set(parts),
      "a guest sees the host's same flight, three on the rope, and lands")
print(f"##### {len(fails)} failures")
