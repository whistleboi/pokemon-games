# Kalos's Town Map painted in Hisui's style (12-21, Jordan: "yes" to the painting): its land and places from Pokemon X's own Town Map
# screen, built by dev/builders/painted_map.py (painted_maps/kalos.py). From Kalos saves (read, never written): every area has its spot
# (Lumiose's parts, gates and Wild Zones at their city), stands on land, can be pointed at; the secret places wait till you've been or
# the story sends you; no name covers a landmark; the roaming bird's routes; Fly picks a town you've been to.
#   bash dev/checks/run.sh kalos_painted_map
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
from src.world import roamers
SHOTS = os.path.join(S, "kalos_painted_map")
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


def saves_dir():
    d = os.path.abspath(os.getcwd())
    for _ in range(8):
        if os.path.isdir(os.path.join(d, "kanto_handoff")):
            return os.path.join(d, "kanto_handoff", "playthrough_saves")
        d = os.path.dirname(d)
    return None


def load(suite, mid):
    found = sorted(glob.glob(os.path.join(saves_dir() or "", suite, mid + ".*.json")), key=os.path.getmtime)
    if not found:
        return None
    sv = json.load(open(found[-1], encoding="utf-8"))
    g.data.data = sv["data"]
    g.load_game_data()
    g.player_name, g.player_character = sv["player"]
    return os.path.basename(found[-1])


print("1) The entry: the painted picture, every point on it")
e = rm.map_data(g)["region_maps"]["KALOS"]
pic = pygame.image.load(os.path.join(g.assets.assets_dir, e["file"]))
W, H = pic.get_size()
check(e.get("look") == "painted" and e["file"].endswith("kalos_painted.jpg") and W == 1920 and 1200 < H < 1350, f"Kalos's map is the painting ({e['file']}, {W}x{H})")
areas = json.load(open(os.path.join(g.assets.assets_dir, "data", "kalos_area_data.json"), encoding="utf-8"))["STORY_PROGRESSION"]
every = rm.all_points(e)
check(set(areas) == set(every), f"every Kalos area has its spot: {len(e['points'])} places, {len(e['same'])} parts of one {sorted(set(areas) ^ set(every))}")
check(not [k for k in areas if rm.view_of(g, k) != "KALOS"], "every area opens Kalos's map")
off = [k for k, (x, y) in every.items() if not (0 <= x < W and 0 <= y < H)]
check(not off, f"no spot off the picture {off}")


def share(x, y, n=20):   # (the sea is blue-green: more blue than red)
    dots = [pic.get_at((min(W - 1, max(0, int(x + dx))), min(H - 1, max(0, int(y + dy)))))[:3] for dx in range(-n, n + 1, 4) for dy in range(-n, n + 1, 4)]
    return sum(r > b + 12 for r, _g, b in dots) / len(dots)


other = {"AZURE_BAY", "LUMIOSE_CITY", "KALOS_ROUTE_17", "FROST_CAVERN", "SEA_SPIRITS_DEN", "POKEBALL_FACTORY", "PARFUM_PALACE", "KALOS_POWER_PLANT",
         "SNOWBELLE_CITY", "KALOS_POKEMON_LEAGUE", "BATTLE_CHATEAU"}   # (at sea, in snow, or grey, white and blue walls)
wet = [(k, round(share(*p), 2)) for k, p in e["points"].items() if k not in other and share(*p) < .55]
check(not wet, f"each place on land {wet}")
check(share(*e["points"]["AZURE_BAY"], n=12) < .5, "Azure Bay is sea")
check(all(k in roamers.MAP_AT and roamers.MAP_AT[k] == tuple(e["points"][k]) for k in roamers.ROUTES["KALOS"]), "the roaming bird's routes stand where the map's do")

print("2) From a save: the map opens painted, pointing")
name = load("kalos_playthrough", "kalos_m9")
check(name is not None, f"a Kalos save loads ({name})")
story = g.story_manager
SECRET = ("SEA_SPIRITS_DEN", "UNKNOWN_DUNGEON", "POKEMON_VILLAGE", "GEOSENGE_FLARE_HQ")
for k in SECRET:
    story.story_flags.pop("visited_" + k, None)
story.current_area_key = "CAMPHRIER_TOWN"
w = WalkTownState(g); g.change_state(w); ready()
w = g.current_state
m = town_map(w)
check(m.view == "KALOS" and m.map_img is not None, f"the Town Map opens on Kalos ({m.view})")
area_h = g.height - m.TOP - m.BAR_H - 2 * m.PAD
check(m.scale < 1 and abs(m.map_rect.h - area_h) <= 2, f"the whole painting fills the space under the title ({m.scale:.2f}, {m.map_rect.size})")
pt = lambda k: (round(m.map_rect.x + every[k][0] * m.scale), round(m.map_rect.y + every[k][1] * m.scale))
from src.states import map_names


def names_clash():
    """(names over one another or off the map, towns whose name stands nearer another town, names over a landmark, how many names)"""
    said = map_names.place(g, e, m.map_rect, m.scale)
    bodies = [r.inflate(-8, -10) for _i, r in said]
    over = [(a, b) for a in range(len(bodies)) for b in range(a) if bodies[a].colliderect(bodies[b])] + [r for _i, r in said if not m.map_rect.contains(r)]
    at_ = {l[0]: map_names.home(l, m.map_rect, m.scale) for l in e["labels"] if l[3] in ("city", "town")}
    hid = []
    for a, b, c, d in e["pictures"]:
        box = pygame.Rect(m.map_rect.x + a * m.scale, m.map_rect.y + b * m.scale, (c - a) * m.scale, (d - b) * m.scale)
        hid += [(n, round(share_, 2)) for n, r in map_names.NAMED.items() if n in {l[0] for l in e["labels"]}
                for part in [r.inflate(-6, -10).clip(box)] for share_ in [part.w * part.h / max(1, box.w * box.h)] if share_ > .3]
    return over, [n for n in at_ if min(at_, key=lambda o: map_names.far(map_names.NAMED[n], at_[o])) != n], hid, len(said)


map_names.NAMED.clear(); map_names._PLACED.clear()
over, lost, hid, n = names_clash()
check(n == len(e["labels"]) - 1 and not over and not lost and not hid, f"{n} names (Pokemon Village's waits), none over another, a landmark or off the map, each by its own town {over} {lost} {hid}")
kept = dict(story.story_flags)
story.story_flags.update({f"visited_{k}": True for k in every})   # (late in the game: a marker on every place)
over, lost, hid, n = names_clash()
check(n == len(e["labels"]) and not over and not lost and not hid, f"every place visited: still so, {n} names {over} {lost} {hid}")
story.story_flags.clear(); story.story_flags.update(kept)
m.goal = m.goal_at = None
check(not [k for k in SECRET if k in dict(m.towns())], "the secret places have no marker till you've been")
m.goal_at = "GEOSENGE_FLARE_HQ"
check([k for k in SECRET if k in dict(m.towns())] == ["GEOSENGE_FLARE_HQ"], "...but one the story sends you to shows")
for k in SECRET:
    story.story_flags["visited_" + k] = True
m = town_map(w)
at = dict(m.towns())
check(all(k in at for k in SECRET), "...and all of them once you've been")
sp = [(a, b) for a in at for b in at if a < b and (at[a][0] - at[b][0]) ** 2 + (at[a][1] - at[b][1]) ** 2 < 144]
bad = [k for k in at if m._hit(at[k]) != k]
check(not bad and not sp, f"all {len(at)} places can be pointed at, none on top of another {bad} {sp}")
move(pt("PARFUM_PALACE"))
check(m.hover == "PARFUM_PALACE", f"Parfum Palace under the pointer ({m.hover})")
move((2, 2))
shot("kalos_town_map")
real = roamers.loose, roamers.field_open
roamers.loose, roamers.field_open = (lambda *a, **k: {145: {"area": "KALOS_ROUTE_13"}}), (lambda *a, **k: True)
birds = roamers.markers(story, "KALOS"); shot("kalos_bird")
roamers.loose, roamers.field_open = real
check(birds == [(145, tuple(e["points"]["KALOS_ROUTE_13"]))], f"Zapdos on Route 13 {birds}")

print("3) In a part of Lumiose, a gate, Terminus Cave's depths")
for part, where in (("LUMIOSE_NORTH", "LUMIOSE_CITY"), ("WILD_ZONE_7", "LUMIOSE_CITY"), ("AMBRETTE_GATE", "KALOS_ROUTE_9"), ("TERMINUS_DEPTHS", "TERMINUS_CAVE"), ("FRIEND_SAFARI", "KILOUDE_CITY")):
    story.current_area_key = part
    m = town_map(w)
    check(m.view == "KALOS" and m.here_at == where and m._picked()[2] == where, f"in {part}, you stand at {where} ({m.here_at})")
shot("kalos_part")

print("4) Fly")
story.current_area_key = "CAMPHRIER_TOWN"
f = town_map(w, fly=True)
been = [k for k in ("LUMIOSE_CITY", "SANTALUNE_CITY", "CYLLAGE_CITY", "SHALOUR_CITY") if k in f.flyable]
check(f.view == "KALOS" and len(been) >= 3, f"Fly opens on Kalos: towns you've been to {been}")
tap(pt(been[0]))
check(f.selected == been[0] and f.btn_fly.visible, f"{been[0]} picked, FLY shown ({f.selected})")
stuck = []
nope = [k for k in e["points"] if k not in f.flyable]
for k in (nope[0], nope[-1], "PARFUM_PALACE"):
    tap(pt(k))
    stuck += [k] if f.btn_fly.visible else []   # (any place can be picked and seen; only a blue town flies - 12-21)
check(not stuck, f"a place without a Center or not visited can't be flown to {stuck}")
shot("kalos_fly")

print(f"##### {fails} failures")
