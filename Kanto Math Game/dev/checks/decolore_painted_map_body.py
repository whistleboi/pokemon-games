# Decolore's Town Map painted in Hisui's style (12-21, Jordan: "Wire it in"): the islands in a ring round a lagoon, Paladin's Tournament
# in the middle, built by dev/builders/painted_map.py (painted_maps/decolore.py). From Jordan's Unova Champion save (read, never written)
# set on the islands: every area opens this map, stands on its island, can be pointed at; Fly picks islands you've been to.
#   bash dev/checks/run.sh decolore_painted_map
import glob
import json
import os
fails = 0


def check(c, m):
    global fails
    print(("   ok  " if c else "   FAIL ") + m)
    fails += 0 if c else 1


from src.states import region_map as rm
from src.states.overworld.walk_town import WalkTownState
SHOTS = os.path.join(S, "decolore_painted_map")
os.makedirs(SHOTS, exist_ok=True)
g.dungeon_routes = True; g.walk_towns = True; g.live3d_headless = True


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


def load(suite, mid):
    found = os.path.join("dev", "checks", "old_saves", suite, mid + ".json")
    sv = json.load(open(found, encoding="utf-8"))
    g.data.data = sv["data"]
    g.load_game_data()
    g.player_name = g.player_name or "RED"
    return os.path.basename(found)


print("1) The entry: the painted picture, every point on it")
e = rm.map_data(g)["region_maps"]["DECOLORE"]
pic = pygame.image.load(os.path.join(g.assets.assets_dir, e["file"]))
W, H = pic.get_size()
check(e.get("look") == "painted" and e["file"].endswith("decolore_painted.jpg") and W == 1920, f"Decolore's map is the painting ({e['file']}, {W}x{H})")
areas = set(json.load(open(os.path.join(g.assets.assets_dir, "data", "decolore_area_data.json"), encoding="utf-8"))["STORY_PROGRESSION"])
every = rm.all_points(e)
check(areas == set(every), f"every Decolore area has its spot {sorted(areas ^ set(every))}")
check(not [a for a in areas if rm.view_of(g, a) != "DECOLORE"], f"every Decolore area opens Decolore's map {[a for a in areas if rm.view_of(g, a) != 'DECOLORE']}")


def land(x, y):   # (the sea is blue-green: more blue than red)
    r, gg, b = pic.get_at((int(x), int(y)))[:3]
    return r > b + 12


def share(x, y, n=14):
    dots = [(x + dx, y + dy) for dx in range(-n, n + 1, 4) for dy in range(-n, n + 1, 4)]
    return sum(land(*p) for p in dots) / len(dots)


SEA = {k for k in areas if "FERRY" in k or "QUEEN" in k}   # (the ship: at sea)
wet = [(k, round(share(*p), 2)) for k, p in e["points"].items() if k not in SEA and share(*p) < .3]
check(not wet, f"each island place on its island {wet}")

print("2) From a save, set on the islands: the map opens painted, pointing")
name = load("unova", "unova_champion_1129")
story = g.story_manager
story.current_area_key = "HONEY_ISLAND"
w = WalkTownState(g); g.change_state(w); ready()
w = g.current_state
m = town_map(w)
check(m.view == "DECOLORE" and m.map_img is not None, f"the Town Map opens on Decolore ({m.view})")
pt = lambda k: (round(m.map_rect.x + every[k][0] * m.scale), round(m.map_rect.y + every[k][1] * m.scale))
kept = dict(story.story_flags)
story.story_flags.update({f"visited_{k}": True for k in every})
m = town_map(w)
at = dict(m.towns())
sp = [(a, b) for a in at for b in at if a < b and (at[a][0] - at[b][0]) ** 2 + (at[a][1] - at[b][1]) ** 2 < 144]
bad = [k for k in at if m._hit(at[k]) != k]
check(not bad and not sp, f"all {len(at)} places can be pointed at, none on top of another {bad} {sp}")
move(pt("PALADIN_ISLAND"))
check(m.hover == "PALADIN_ISLAND", f"Paladin Island under the pointer ({m.hover})")
move(pt("BUTTERFREE_ISLE"))   # (D13, hub 12-21: its own islet, no longer Wayfarer's stand-in)
check(m.hover == "BUTTERFREE_ISLE" and "BUTTERFREE_ISLE" in at and at["BUTTERFREE_ISLE"] != at.get("WAYFARER_ISLAND"),
      f"Butterfree Isle: its own islet, under the pointer ({m.hover})")
move((2, 2))
shot("decolore_town_map")
for part in ("PALADIN_ISLAND", "DESERTED_ISLAND", "DECOLORE_OLD_FERRY"):
    story.current_area_key = part
    m = town_map(w)
    check(m.view == "DECOLORE" and m.here_at in at, f"in {part}, the map shows you ({m.view}, {m.here_at})")

print("3) Fly")
story.current_area_key = "HONEY_ISLAND"
f = town_map(w, fly=True)
from src.states.systems.fly_map import fly_ok
sites = [k for k in e["points"] if fly_ok(g, k)]
check(f.view == "DECOLORE" and sites, f"Fly opens on Decolore: islands with a Center {sites}")
miss = []
for k in sites:
    f.selected = None; tap(pt(k)); miss += [] if f.selected == k else [(k, f.selected)]
check(not miss, f"each can be picked for Fly {miss}")
shot("decolore_fly")
story.story_flags.clear(); story.story_flags.update(kept)

print(f"##### {fails} failures")
