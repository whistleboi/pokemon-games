# Every region's Town Map in its own game's look (Jordan 12-17, Systems 2: "Could all the town maps get that rework so the
# look is consistent?" - as Hisui's). Each region's map opens from a playthrough save (read, never written) and you, the
# goal and the Fly spots stand on the map's own points; pointing names a place; before/after pictures in out/town_maps.
#   bash dev/checks/run.sh town_maps
import glob
import json
import os
fails = 0


def check(c, m):
    global fails
    print(("   ok  " if c else "   FAIL ") + m)
    fails += 0 if c else 1


from src.states import frlg_map as fm
from src.states import region_map as rm
from src.states.overworld.walk_town import WalkTownState
from src.states.systems.fly_map import fly_ok
SHOTS = os.path.join(S, "town_maps")
os.makedirs(SHOTS, exist_ok=True)
g.dungeon_routes = True; g.walk_towns = True; g.live3d_headless = True
prog = g.loader.area_data["STORY_PROGRESSION"]


def frame(n=1):
    for _ in range(n):
        g._frame()


def ready(n=240):
    for _ in range(n):
        frame(); g.state_changed_at = -10**6
        if type(g.current_state).__name__ in ("WalkTownState", "DungeonState") and getattr(g, "area_wipe", None) is None:
            if g.pad.walking():
                return True
            if g.pad._text() is not None:
                g.keyboard._select()
    return False


def move(pos):
    pygame.event.post(pygame.event.Event(pygame.MOUSEMOTION, pos=pos, rel=(0, 0), buttons=(0, 0, 0))); frame()


def tap(pos):
    pygame.event.post(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=pos)); frame()
    pygame.event.post(pygame.event.Event(pygame.MOUSEBUTTONUP, button=1, pos=pos)); frame()


def shot(n):
    frame(2); pygame.image.save(g.screen, os.path.join(SHOTS, n + ".png"))


def town_map(back, fly=False):
    m = rm.RegionMapState(g, back, fly=fly); g.change_state(m)
    for _ in range(30):
        frame()
    g.state_changed_at = -10**6
    return m


def saves_dir():
    d = os.path.abspath(os.getcwd())
    for _ in range(8):
        if os.path.isdir(os.path.join(d, "kanto_handoff")):
            return os.path.join(d, "kanto_handoff", "playthrough_saves")
        d = os.path.dirname(d)
    return None


def load(suite, mid):
    """A playthrough save, read into the game (the file is only read)."""
    found = sorted(glob.glob(os.path.join(saves_dir() or "", suite, mid + ".*.json")), key=os.path.getmtime)
    if not found:
        return None
    sv = json.load(open(found[-1], encoding="utf-8"))
    g.data.data = sv["data"]
    g.load_game_data()
    g.player_name, g.player_character = sv["player"]
    return os.path.basename(found[-1])


def walk_in(key, at=None):
    story = g.story_manager
    story.current_area_key = key
    w = WalkTownState(g); g.change_state(w); ready()
    w = g.current_state
    if at and hasattr(w, "player"):
        w.player = at
    return w


def on_own_square(m, e, key, pos):
    """A point of the screen lies on one of key's squares (or, for a place inside a town, the town's square)."""
    c = fm.cell_at(m, pos)
    if c is None:
        return False
    v = e["cells"][f"{c[0]},{c[1]}"]
    return key in v or not fm.squares(e, key)


print("1) KANTO: FireRed's own map, every area on its own square")
e = rm.map_data(g)["region_maps"]["KANTO"]
check(e.get("look") == fm.LOOK and e["file"].endswith("frlg/kanto.png"), f"Kanto's map is FireRed's ({e['file']})")
kanto = [k for k, a in prog.items() if str(a.get("region", "KANTO")).upper() == "KANTO" and not a.get("subregion")]
lost = sorted(set(kanto) - set(e["points"]) - {"GIANT_VOLCANO"})
check(not lost, f"{len(e['points'])} of Kanto's areas have their place {lost}")
x0, y0, size = e["grid"]
off = [k for k, (x, y) in e["points"].items() if fm.squares(e, k) and (int((x - x0) // size), int((y - y0) // size)) not in fm.squares(e, k)]
check(not off, f"each point on one of its own squares {off}")
towns = ["PALLET_TOWN", "VIRIDIAN_CITY", "PEWTER_CITY", "CERULEAN_CITY", "VERMILLION_CITY", "LAVENDER_TOWN", "CELADON_CITY",
         "SAFFRON_CITY", "FUCHSIA_CITY", "CINNABAR_ISLAND", "INDIGO_PLATEAU"]
check(all(len(fm.squares(e, t)) == 1 for t in towns), "each town is one square, as the game's")
check(len(fm.squares(e, "KANTO_ROUTE_17")) >= 5 and len(fm.squares(e, "DIGGLETT_CAVE")) == 2, "a long route has many squares; Diglett's Cave its two ends")

print("2) From a save: you, the goal and the Fly spots on the map's own points")
name = load("kanto_playthrough", "k_ssanne")
check(name is not None, f"Kanto's S.S. Anne save loads ({name})")
story = g.story_manager
w = walk_in("VERMILLION_CITY")
m = town_map(w)
check(m.view == "KANTO" and m.map_img is not None, f"the Town Map opens on Kanto ({m.view})")
check(m.scale == int(m.scale) and m.scale >= 3, f"the game's pixels grown whole ({m.scale}x)")
me = fm.here(m, e)
check(me is not None and on_own_square(m, e, "VERMILLION_CITY", me), f"you: your head on Vermilion's square {me}")
check(m.goal is None or (m.goal in e["points"] and on_own_square(m, e, m.goal, (m.map_rect.x + e['points'][m.goal][0] * m.scale, m.map_rect.y + e['points'][m.goal][1] * m.scale))),
      f"the goal on its own square ({m.goal})")
spots = fm.fly_spots(m, e)
want = [k for k in e["points"] if story.story_flags.get(f"visited_{k}") and fm.squares(e, k) and fly_ok(g, k)]
check(spots == want and "PALLET_TOWN" in spots and "VERMILLION_CITY" in spots, f"the wing on every town you can fly to {spots}")
check("LAVENDER_TOWN" not in spots, "...and not on one you haven't been to")
shot("kanto_after")

print("3) Pointing names a place, the square's dungeon first")
pt = lambda k: (round(m.map_rect.x + e["points"][k][0] * m.scale), round(m.map_rect.y + e["points"][k][1] * m.scale))
move(pt("KANTO_ROUTE_6"))
check(m.hover == "KANTO_ROUTE_6", f"Route 6 under the pointer ({m.hover})")
move(pt("MT_MOON"))
check(m.hover == "MT_MOON", f"Mt. Moon's square over Route 4 ({m.hover})")
move(pt("CERULEAN_CAVE"))
check(m.hover != "CERULEAN_CAVE", f"Cerulean Cave's square not shown before you've been in ({m.hover})")
move(pt("CELADON_CITY"))
shot("kanto_after_point")
tap(pt("CELADON_CITY"))
check(m.selected == "CELADON_CITY" and "Celadon" in m._hint(), f"a tap picks the town ({m.selected}: {m._hint()})")

print("4) Fly: only the wings")
f = town_map(w, fly=True)
tap(pt("PALLET_TOWN"))
check(f.selected == "PALLET_TOWN" and f.btn_fly.visible, f"Pallet picked, FLY shown ({f.selected})")
tap(pt("LAVENDER_TOWN"))
check(f.selected == "PALLET_TOWN", f"Lavender (not been) can't be picked ({f.selected})")
shot("kanto_fly")

print("5) On a long route, your head moves with you")
story.story_flags["visited_KANTO_ROUTE_17"] = True
r = walk_in("KANTO_ROUTE_17")
hs = []
for y in (2, max(3, getattr(r, "h", 40) - 3)):
    if hasattr(r, "player"):
        r.player = (getattr(r, "w", 10) // 2, y)
    mm = town_map(r)
    hs.append(fm.here(mm, e))
check(all(hs) and hs[1][1] > hs[0][1] and all(on_own_square(mm, e, "KANTO_ROUTE_17", h) for h in hs),
      f"north end, south end: two squares of Route 17 ({type(r).__name__}: {hs})")
shot("kanto_route17")

print("6) The Pokedex's and the device's maps still find Kanto's places")
dm = rm.RegionMapState(g, w)
check(dict(dm.towns()).get("VIRIDIAN_CITY") is not None, "towns() has Viridian (the device menu's map card)")

if os.environ.get("BEFORE"):   # (the old look, for the before/after picture: the old map entry put back)
    old = json.loads(os.environ["BEFORE"])
    rm.map_data(g)["region_maps"]["KANTO"] = old
    w = walk_in("VERMILLION_CITY")
    m = town_map(w)
    shot("kanto_before")

print(f"##### {fails} failures")
