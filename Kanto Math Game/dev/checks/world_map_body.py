# The world map (12-21, Jordan: "Yes put it in"): the Town Map's last page, every region painted together (dev/builders/painted_world.py).
# From Jordan's frozen Paldea save (read, never written): the page is there after the regions you've been to; you're shown in the region
# you're in, at your own place (Kitakami's and the Terarium's too); a tap opens a region you've been to, never one you haven't.
#   bash dev/checks/run.sh world_map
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
SHOTS = os.path.join(S, "world_map")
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


from src.states import world_map as wm

print("1) The entry: the picture, a box for every region")
e = wm.entry(g)
pic = pygame.image.load(os.path.join(g.assets.assets_dir, e["file"]))
check(pic.get_size() == tuple(e["size"]) == (2560, 1440), f"the world picture ({e['file']}, {pic.get_size()})")
regions = set(rm.map_data(g)["views"]) - {"HISUI"}
check(set(e["boxes"]) == regions, f"every region has its land on it {sorted(set(e['boxes']) ^ regions)}")
clash = [(a, b) for a in e["boxes"] for b in e["boxes"] if a < b for p in e["boxes"][a] for q in e["boxes"][b]
         if (a, b) != ("JOHTO", "KANTO") and p[0] < q[2] and q[0] < p[2] and p[1] < q[3] and q[1] < p[3] and min(p[2], q[2]) - max(p[0], q[0]) > 12 and min(p[3], q[3]) - max(p[1], q[1]) > 12]
check(not clash, f"no two regions' lands overlap much, but Johto and Kanto, joined {clash}")

print("2) From a save: the last page, you on it")
name = load("paldea", "paldea_menu_glaseado_1210")
story = g.story_manager
story.current_area_key = "PALDEA_AREA_TWO"
w = WalkTownState(g); g.change_state(w); ready()
w = g.current_state
m = town_map(w)
check(m.views[-1] == wm.VIEW and m.views[0] == "PALDEA", f"the world is the last page ({m.views})")
m.turn(-1)
check(m.view == wm.VIEW and m.map_img is not None and m.towns() == [], f"one turn back from Paldea is the world ({m.view})")
area_w, area_h = g.width - m.SIDE_W - 64, g.height - m.TOP - m.BAR_H - 2 * m.PAD
check(abs(m.map_rect.w - area_w) <= 2 or abs(m.map_rect.h - area_h) <= 2, f"the world fills the space beside the panel ({m.map_rect.size})")
inside = lambda r, p: any(b[0] <= p[0] <= b[2] and b[1] <= p[1] <= b[3] for b in e["boxes"][r])
for key, region in (("PALDEA_AREA_TWO", "PALDEA"), ("MOSSUI_TOWN", "PALDEA"), ("POLAR_BIOME", "PALDEA"), ("PALDEA_AREA_ZERO_DEPTHS", "PALDEA")):
    story.current_area_key = key
    m = town_map(w); m.turn(-1)
    at = wm.here(m)
    check(at is not None and inside(region, at), f"in {key}, you're on {region}'s land ({at})")
story.current_area_key = "MOSSUI_TOWN"; m = town_map(w); m.turn(-1); kit = wm.here(m)
story.current_area_key = "PALDEA_AREA_TWO"; m = town_map(w); m.turn(-1); main_ = wm.here(m)
check(kit[0] > 1350 and main_[0] < 700, f"Kitakami is far east of Paldea, as on the world ({kit}, {main_})")
shot("world_map")

print("3) A tap opens a region you've been to, never another")
sc = lambda region: wm.to_screen(m, *wm.middle(g, region))
move(sc("KANTO"))
check(m.hover_region == "KANTO" and "KANTO" in wm.hint(m).upper(), f"Kanto under the pointer ({m.hover_region}: {wm.hint(m)})")
shut = next(r for r in ("DECOLORE", "ORRE", "GALAR") if r in m.views)   # (one region taken off the pages: not visited, whatever the save)
m.views.remove(shut); m.view_idx = m.views.index(wm.VIEW); m._layout()
move(sc(shut))
check("not visited" in wm.hint(m), f"{shut}, not visited: said so ({wm.hint(m)})")
tap(sc(shut))
check(m.view == wm.VIEW, f"{shut}, not visited: a tap keeps the page ({m.view})")
tap(sc("PALDEA"))
check(m.view == "PALDEA" and m.map_img is not None, f"Paldea opens with a tap ({m.view})")
kept = dict(story.story_flags)
pts = rm.map_data(g)["points"]
story.story_flags.update({f"visited_{k}": True for e2 in rm.map_data(g)["region_maps"].values() for k in rm.all_points(e2)} | {f"visited_{k}": True for k in pts})
m = town_map(w)
m.view_idx = m.views.index(wm.VIEW); m._layout()
bad = []
for r in e["boxes"]:
    m.view_idx = m.views.index(wm.VIEW); m._layout()
    tap(sc(r))
    if m.view != r:
        bad.append((r, m.view))
check(not bad, f"every region visited: a tap on each opens its own map {bad}")
f = town_map(w, fly=True)
check(f.views[-1] == wm.VIEW, "Fly has the world page too")
f.view_idx = f.views.index(wm.VIEW); f._layout(); tap(wm.to_screen(f, *wm.middle(g, "KANTO")))
check(f.view == "KANTO", f"from it Fly turns to Kanto ({f.view})")
story.story_flags.clear(); story.story_flags.update(kept)

print(f"##### {fails} failures")
