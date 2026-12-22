# Hisui on the Town Map and the Arc Phone (Jordan 12-15, Systems 2; src/states/hisui_map.py, dev/builders/hisui_map.py): every
# area has its place, its land's own map opens on your own tile, clouds cover the lands you can't enter yet, today's mass
# outbreaks and the goal show, a tap, the keys and BACK work it, and the Pokedex and Fly still do.
#   bash dev/checks/run.sh hisui_map
import os
fails = 0


def check(c, m):
    global fails
    print(("   ok  " if c else "   FAIL ") + m)
    fails += 0 if c else 1


from src.states import hisui_map as hm
from src.states import region_map as rm
from src.states.overworld.walk_town import WalkTownState
from src.states.systems import device_menu as dm
from src.states.systems.home_menu import entries_for
from src.world import hisui_outbreaks as ob
SHOTS = os.path.join(S, "hisui_map")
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


def key(k):
    pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=k, mod=0, unicode="")); frame()
    pygame.event.post(pygame.event.Event(pygame.KEYUP, key=k, mod=0)); frame()


def tap(pos):
    pygame.event.post(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=pos)); frame()
    pygame.event.post(pygame.event.Event(pygame.MOUSEBUTTONUP, button=1, pos=pos)); frame()


def shot(n):
    frame(2); pygame.image.save(g.screen, os.path.join(SHOTS, n + ".png"))


def town_map(back, fly=False):
    m = rm.RegionMapState(g, back, fly=fly); g.change_state(m)
    for _ in range(30):
        frame()
    g.state_changed_at = -10**6   # (30 headless frames can pass inside the 150 ms a new screen ignores taps)
    return m


print("1) Every area has its place")
areas = [k for k, a in prog.items() if a.get("region") == "HISUI"]
lands = hm.lands(g)
check(len(lands) == 7, f"{len(lands)} lands")
lost = [k for k in areas if hm.land_of(g, k) is None]
check(not lost, f"{len(areas)} areas on a land's map {lost}")
pts = rm.map_data(g)["region_maps"]["HISUI"]["points"]
check(set(pts) == set(areas), "...and on the painting of all Hisui (the Pokedex's)")
off = [k for k, (x, y) in pts.items() if hm.land_at(g, x, y) != hm.land_of(g, k)]
check(not off, f"each inside its own land's outline {off}")
bad = [k for l in lands for k, (x, y) in l["points"].items() if not (0 <= x < 1024 and 0 <= y < 1024)]
check(not bad, f"none off its map {bad}")
# the pictures and our maps agree: open water on ours is blue on theirs
from src.states.overworld import walk_town
for i, l in enumerate(lands[:5]):
    img, wet = hm.pic(g, f"land{i}.jpg"), [0, 0]
    for k, (x0, y0, s) in l["maps"].items():
        if (walk_town.custom(g).get(k) or {}).get("theme") == "cave" or k in ("OREBURROW_TUNNEL", "SOLACEON_RUINS_INSIDE"):
            continue
        for y, row in enumerate(walk_town.custom(g)[k]["art"]):
            for x, c in enumerate(row):
                if c == "o" and x % 3 == 0 and y % 3 == 0:
                    px, py = int(x0 + (x + .5) * s), int(y0 + (y + .5) * s)
                    if 40 < px < 984 and 40 < py < 984:
                        c = img.get_at((px, py)); wet[c[2] > c[0] + 15] += 1
    check(wet[1] > 2.5 * wet[0],   # (the Mirelands' bogs are mud on the picture)
           f"{l['name']}: our water is the picture's water ({wet[1]} of {sum(wet)})")

print("2) The map where you stand")
for k in [k for k in story.story_flags if str(k).startswith("visited_")]:
    story.story_flags.pop(k)
story.badges.pop("HISUI", None)
story.current_area_key = "HISUI_JUBILIFE"
b = WalkTownState(g); g.change_state(b); ready()
m = town_map(b)
check(m.view == "HISUI" and m.land == 0, f"Jubilife's own map ({m.view}, {m.land})")
i, at = hm.here(g, b)
x0, y0, s = lands[0]["maps"]["HISUI_JUBILIFE"]
check(i == 0 and abs(at[0] - (x0 + (b.player[0] + .5) * s)) < 1, f"you're on your own tile {tuple(b.player)} -> {tuple(map(int, at))}")
shot("1_jubilife")
tap(m.btn_whole.rect.center)
check(m.land is None and not m.btn_whole.visible, "ALL HISUI: the whole region")
shut = [i for i in range(7) if not hm.is_open(g, i)]
check(shut == [1, 2, 3, 4, 5, 6], f"a new arrival's clouds: {shut}")
story.story_flags["visited_ASPIRATION_HILL"] = True
check([i for i in range(7) if not hm.is_open(g, i)] == [2, 3, 4, 5, 6], "once you've set foot in the Fieldlands, they're clear")
shot("2_clouds")
at = lambda i: (int(m.map_rect.x + lands[i]["mid"][0] * m.scale), int(m.map_rect.y + lands[i]["mid"][1] * m.scale))
tap(at(5))
check(m.land is None and "surveyed" in hm.hint(m), f"a land under clouds stays shut ({hm.hint(m)})")
tap(at(1))
check(m.land == 1, "a tap on the Fieldlands opens its map")
tap(m.btn_prev.rect.center); tap(m.btn_prev.rect.center)
check(m.land is None, "< steps back out to all Hisui")
tap(m.btn_next.rect.center)
check(m.land == 0, "> steps in")
tap(m.btn_prev.rect.center); tap(m.btn_prev.rect.center)
check(m.land == 1 and m.view == "HISUI", "...and round again, past the closed ones")

print("3) Outbreaks and the goal")
story.badges["HISUI"] = [f"STAR_{n}" for n in range(1, 11)]
check(all(hm.is_open(g, i) for i in range(6)) and not hm.is_open(g, 6), "ten stars: every land but the Ancient Retreat, which you must find")
story.story_flags[ob.MO_STATE] = {"date": ob._today().isoformat(), "areas": {}}
for n in range(1, 6):
    spots = ob.data(g)[f"ha_area0{n}"]["spots"]
    q = next(q for q in spots if hm.land_of(g, q[0]) == n)
    story.story_flags[ob.MO_STATE]["areas"][f"ha_area0{n}"] = {"species": [399, 453, 55, 74, 220][n - 1], "map": q[0], "at": [q[1], q[2]], "left": 8}
out = hm.outbreaks(g)
check(sorted(o[0] for o in out) == [1, 2, 3, 4, 5], f"today's five outbreaks, each in its land ({[(o[0], o[3]) for o in out]})")
check(sorted((o[2], o[3]) for o in out) == sorted(ob.markers(story)), "the same ones the game has today")
wrong = [o for o in out if abs(o[1][0] - lands[o[0]]["points"][o[3]][0]) > 330 or abs(o[1][1] - lands[o[0]]["points"][o[3]][1]) > 330]
check(not wrong, f"each on its own map's ground {wrong}")
for k in areas:
    if hm.land_of(g, k) in (1, 3):
        story.story_flags[f"visited_{k}"] = True
from src.states.overworld import PlayState
story.current_area_key = "HORSESHOE_PLAINS"
p = PlayState(g); g.states["play"] = p; g.change_state(p); ready()
m = town_map(p)
m.goal = "DEERTRACK_HEIGHTS"
check(m.land == 1, "on Horseshoe Plains: the Fieldlands")
shot("3_fieldlands")
i, at_ = hm.here(g, p)
check(tuple(map(int, at_)) != tuple(lands[1]["points"]["HORSESHOE_PLAINS"]) and 496 <= at_[0] <= 724 and 20 <= at_[1] <= 300, f"your own tile there ({tuple(map(int, at_))})")
(x0, y0, s_), q = lands[1]["maps"]["HORSESHOE_PLAINS"], p.run.player
check(abs(at_[0] - (x0 + (q[0] + .5) * s_)) < 1 and abs(at_[1] - (y0 + (q[1] + .5) * s_)) < 1, f"...exactly {q}")
x, y = dict(m.towns())["OBSIDIAN_FALLS"]
tap((x, y))
check(m.selected == "OBSIDIAN_FALLS" and "Obsidian Falls" in hm.hint(m), f"a tap names a place ({hm.hint(m)})")
for n in range(2, 6):
    m.open_land(n); shot(f"4_land{n}")
m.open_land(None); shot("5_all_open")
key(pygame.K_ESCAPE); frame(40)
check(g.current_state is p, f"Esc: back on the plains ({type(g.current_state).__name__})")
for k in ("ANCIENT_RETREAT", "SNOWPOINT_TEMPLE_B1"):
    story.current_area_key = k
    m = rm.RegionMapState(g, p); g.change_state(m); frame(20)
    i, at_ = hm.here(g, m)
    check(m.land == hm.land_of(g, k) and list(map(int, at_)) == lands[i]["points"][k], f"{k}: its place on {lands[i]['name']}")
    shot("6_" + k.lower())

print("4) The Arc Phone")
story.current_area_key = "HORSESHOE_PLAINS"
g.change_state(p); ready()
d = dm.menu_for(g, p, entries_for(p)); g.change_state(d); frame(dm.RISE + 2)
check("MAP" in d.cards and "MAP" not in d.empty and d._parts.get("land"), "its MAP card is the ground around you")
shot("7_arc_phone")
box = next(t for t in d.tiles if t.label == "MAP")
tap(box.rect.center); frame(40)
m = g.current_state
check(type(m).__name__ == "RegionMapState" and m.land == 1, f"tap it: the Fieldlands' map ({type(m).__name__})")
i, b_ = hm.here(g, m.previous_state)
check(i == 1 and tuple(b_) == tuple(hm.here(g, p)[1]), "...with you on the same tile")

print("5) The rest of the game")
story.story_flags["visited_HISUI_JUBILIFE"] = True
m = rm.RegionMapState(g, p, fly=True)
check(not any(rm.view_of(g, k) == "HISUI" for k in m.flyable), "no Fly on Hisui's map (its page still there to look at - one map, 12-21)")
story.current_area_key = "PALLET_TOWN"; story.story_flags["visited_PALLET_TOWN"] = True
m = rm.RegionMapState(g, p); g.change_state(m); frame(20)
check(m.view == "KANTO" and m.land is None and not m.btn_whole.visible, "in Kanto: Kanto's map, as before")
m.turn(m.views.index("HISUI")); frame(3)
check(m.view == "HISUI" and m.land is None, "Hisui is a page away")
n = 0
while m.view == "HISUI" and n < 9:
    m.turn(1); frame(1); n += 1
check(m.view != "HISUI" and n == 1, f"> goes on to the next region; a land opens by a tap (Jordan 12-17) ({n}, {m.view})")
from src.states.systems.pokedex import DexEntryState
check(hasattr(DexEntryState, "_area_map") and DexEntryState._area_map(type("D", (), {"game": g})(), "HISUI")[0] is not None, "the Pokedex's AREA page has Hisui")
print("##### %d failures" % fails)
