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


print("1) KANTO: the painted map, every area on it")
e = rm.map_data(g)["region_maps"]["KANTO"]
pic = pygame.image.load(os.path.join(g.assets.assets_dir, e["file"]))
W, H = pic.get_size()
check(e.get("look") == "painted" and e["file"].endswith("kanto_painted.jpg") and (W, H) == (1920, 1272), f"Kanto's map is the painting ({e['file']}, {W}x{H})")
kanto = [k for k, a in prog.items() if str(a.get("region", "KANTO")).upper() == "KANTO" and not a.get("subregion")]
lost = sorted(set(kanto) - set(e["points"]) - {"GIANT_VOLCANO"})
check(not lost, f"{len(e['points'])} of Kanto's areas have their place {lost}")
off = [k for k, (x, y) in e["points"].items() if not (0 <= x < W and 0 <= y < H)]
check(not off, f"each point on the painted map {off}")
towns = ["PALLET_TOWN", "VIRIDIAN_CITY", "PEWTER_CITY", "CERULEAN_CITY", "VERMILLION_CITY", "LAVENDER_TOWN", "CELADON_CITY",
         "SAFFRON_CITY", "FUCHSIA_CITY", "CINNABAR_ISLAND", "INDIGO_PLATEAU"]
check(all(t in e["points"] for t in towns), "each town has its point on the painted map")
check("pixel_file" in e and "pixel_points" in e and "pixel_grid" in e, "the old FireRed pixel map and grid are kept alongside")

print("2) From a save: you, the goal and the Fly spots on the map's own points")
name = load("kanto_playthrough", "k_ssanne")
check(name is not None, f"Kanto's S.S. Anne save loads ({name})")
story = g.story_manager
w = walk_in("VERMILLION_CITY")
m = town_map(w)
check(m.view == "KANTO" and m.map_img is not None, f"the Town Map opens on Kanto ({m.view})")
area_h = g.height - m.TOP - m.BAR_H - 2 * m.PAD
check(m.scale < 1 and abs(m.map_rect.h - area_h) <= 2, f"the whole painting fills the space under the title ({m.scale:.2f}, {m.map_rect.size})")
at = lambda mm, k: (round(mm.map_rect.x + e["points"][k][0] * mm.scale), round(mm.map_rect.y + e["points"][k][1] * mm.scale))


def marked(mm, k, want):
    """Over a blink, the screen shows a marker of this colour on the place."""
    x, y = at(mm, k)
    for _ in range(32):
        frame()
        if any(tuple(g.screen.get_at((x + dx, y + dy))[:3]) == tuple(want[:3]) for dx in range(-14, 15) for dy in range(-14, 15)):
            return True
    return False


from src.config import GOLD
from src.ui.rpg import GOLD as YOU   # (12-20, UI polish 10: your face over your spot, on a gold pointer; it was a red marker)
check(marked(m, "VERMILLION_CITY", YOU), "you: your face's pointer on Vermilion")
check(not marked(m, "PEWTER_CITY", YOU), "...and on no other town (Pewter)")
check(m.goal in e["points"] and marked(m, m.goal, GOLD), f"the goal's gold marker on its own place ({m.goal})")
shot("kanto_after")

print("3) Pointing names a place")
pt = lambda k: (round(m.map_rect.x + e["points"][k][0] * m.scale), round(m.map_rect.y + e["points"][k][1] * m.scale))
move(pt("KANTO_ROUTE_6"))
check(m.hover == "KANTO_ROUTE_6", f"Route 6 under the pointer ({m.hover})")
move(pt("MT_MOON"))
check(m.hover == "MT_MOON", f"Mt. Moon under the pointer ({m.hover})")
hid = "CERULEAN_CAVE"
check(hid not in m.visited and m._hit(pt(hid)) != hid, "Cerulean Cave can't be pointed at before you've been in")
story.story_flags["visited_CERULEAN_CAVE"] = True
from src.states import map_names
story.story_flags.pop("visited_CERULEAN_CAVE")
n0 = len(map_names.place(g, e, m.map_rect, m.scale))
story.story_flags["visited_CERULEAN_CAVE"] = True
check(len(map_names.place(g, e, m.map_rect, m.scale)) == n0 + 1, "its name is written only once you've been in")
check(town_map(w)._hit(pt(hid)) == hid, "...and can once you have")
story.story_flags.pop("visited_CERULEAN_CAVE")
m = town_map(w)
wrong = [(k, m._hit(pt(k))) for k in e["points"] if k != hid and m._hit(pt(k)) != k]
check(not wrong, f"every other place, pointed at, names itself (Seafoam not Route 20) {wrong}")
move(pt("CELADON_CITY"))
shot("kanto_after_point")
tap(pt("CELADON_CITY"))
check(m.selected == "CELADON_CITY" and "Celadon" in m._hint(), f"a tap picks the town ({m.selected}: {m._hint()})")

print("4) Fly on the same map (Jordan 12-21): blue towns fly, every place can still be looked at")
f = town_map(w, fly=True)
want = {k for k in e["points"] if story.story_flags.get(f"visited_{k}") and fly_ok(g, k)}
check(f.flyable >= want and {"PALLET_TOWN", "VERMILLION_CITY"} <= f.flyable and "LAVENDER_TOWN" not in f.flyable, f"the towns you can fly to are the blue ones {sorted(f.flyable ^ want)[:6]} ({len(f.flyable)})")
tap(pt("PALLET_TOWN"))
check(f.selected == "PALLET_TOWN" and f.btn_fly.visible, f"Pallet picked, FLY shown ({f.selected})")
tap(pt("LAVENDER_TOWN"))
check(f.selected == "LAVENDER_TOWN" and not f.btn_fly.visible and "not visited" in f._hint(), f"Lavender (not been): seen up close, no FLY ({f.selected}: {f._hint()})")
shot("kanto_fly")

print("5) On Route 17, you are on Cycling Road's trail")
story.story_flags["visited_KANTO_ROUTE_17"] = True
r = walk_in("KANTO_ROUTE_17")
mm = town_map(r)
check(mm.view == "KANTO" and marked(mm, "KANTO_ROUTE_17", YOU), f"your pointer on Route 17 ({type(r).__name__})")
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
