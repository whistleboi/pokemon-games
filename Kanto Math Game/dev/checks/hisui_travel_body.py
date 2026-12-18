# Fly to and from Hisui (Jordan 12-17, src/world/hisui_travel.py, src/states/systems/rift_scene.py): shut both ways till
# Hisui's title and a second one; then every camp, both settlements and Jubilife are Fly spots, you land at the camp, and
# crossing into or out of Hisui plays the space-time rift. A Hisui-first save, then an all-champions one.
#   bash dev/checks/run.sh hisui_travel
import os
fails = 0


def check(c, m):
    global fails
    print(("   ok  " if c else "   FAIL ") + m)
    fails += 0 if c else 1


from src.states import region_map as rm
from src.states.systems import fly_map as fm
from src.states.systems.fly_scene import FlyScene
from src.states.systems.rift_scene import RiftScene
from src.world import hisui_travel as ht
from src.states import hisui_map as hm
SHOTS = os.path.join(S, "hisui_travel")
os.makedirs(SHOTS, exist_ok=True)
g.dungeon_routes = True; g.walk_towns = True; g.live3d_headless = True
prog = g.loader.area_data["STORY_PROGRESSION"]
starts = g.loader.area_data["REGION_START"]
HISUI = [k for k, a in prog.items() if str(a.get("region")).upper() == "HISUI"]
CAMP_NAMES = {"Fieldlands Camp", "Heights Camp", "Mirelands Camp", "Bogbound Camp", "Beachside Camp", "Coastlands Camp",
              "Highlands Camp", "Mountain Camp", "Summit Camp", "Snowfields Camp", "Icepeak Camp"}


def frame(n=1):
    for _ in range(n):
        g._frame()


def shot(n):
    frame(2); pygame.image.save(g.screen, os.path.join(SHOTS, n + ".png"))


def titles_off():
    for r in starts:
        story.story_flags.pop(story.champion_flag(r), None)


def fly_list():
    """FlyState's places: {key: name}."""
    return dict(fm.FlyState(g, g.current_state).cities)


def arrive(key, n=400):
    """Fly there (its landing, as the trip's end does) and wait for the walked map."""
    fm.fly_land(g, key)
    for _ in range(n):
        frame(); g.state_changed_at = -10**6
        st = g.current_state
        if type(st).__name__ in ("WalkTownState", "DungeonState") and getattr(st, "area_key", None) == key \
                and getattr(g, "area_wipe", None) is None:
            return st
    return g.current_state


def where(st):
    return tuple(getattr(getattr(st, "run", None) or st, "player", None) or ())


print("1) A Hisui-first save, before its title: shut both ways")
titles_off()
story.starting_region = "HISUI"
story.visited_region_set = {"HISUI"}
story.linked_regions = set()
for k in HISUI:
    story.story_flags[f"visited_{k}"] = True
story.story_flags["hi_ride_braviary"] = True
story.current_area_key = "HISUI_JUBILIFE"
story.use_region_store("HISUI")
story.player_team = [mk(724)]
check(story.can_fly(), "Braviary's Fly in hand")
check(not ht.open_(g), "not open: no title")
check(not fly_list(), f"the Fly list is empty in Hisui ({len(fly_list())})")
story.story_flags["visited_PALLET_TOWN"] = True   # (as if somewhere else were known: still no way out)
check(not fm.fly_ok(g, "PALLET_TOWN"), "no Fly out of Hisui")
m = rm.RegionMapState(g, g.current_state, fly=True)
check("HISUI" not in m.views and not m.visited, f"the Fly map has no Hisui page, nothing to tap ({m.views}, {len(m.visited)})")
story.story_flags.pop("visited_PALLET_TOWN")

print("2) Hisui's title: still shut - a Hisui-first player leaves through the portal to the next region")
story.story_flags[story.champion_flag("HISUI")] = True
check(ht.titles(g) == 1 and not ht.open_(g), "one title: not open yet")
check(not fly_list(), "the Fly list still empty")
nxt = story.move_to_region("KANTO")
check(story.get_current_region() == "KANTO", f"out by the portal's move: in Kanto ({story.current_area_key}, {type(nxt).__name__})")
story.visited_region_set.add("KANTO")
for k in ("PALLET_TOWN", "VIRIDIAN_CITY", "PEWTER_CITY"):
    story.story_flags[f"visited_{k}"] = True
story.current_area_key = "VIRIDIAN_CITY"
story.inventory["HM_FLY"] = 1
for k in ("ASPIRATION_HILL", "HISUI_JUBILIFE"):
    check(not fm.fly_ok(g, k), f"from Kanto with one title: no Fly into Hisui ({k})")
check(not any(ht.in_hisui(g, k) for k in fly_list()), "...and none of Hisui on the Fly list")

print("3) A second title: Hisui opens to Fly")
story.story_flags[story.champion_flag("KANTO")] = True
story.link_champion_regions()
check(ht.titles(g) == 2 and ht.open_(g), "two titles, Hisui's among them: open")
lst = fly_list()
mine = {k: v for k, v in lst.items() if ht.in_hisui(g, k)}
check(set(mine) == set(ht.spots(g)) and len(mine) == 14, f"every Hisui spot on the Fly list ({len(mine)}): {sorted(mine.values())}")
check(CAMP_NAMES <= set(mine.values()), f"...all 11 camps by name {sorted(CAMP_NAMES - set(mine.values()))}")
check({"Jubilife Village", "Diamond Settlement", "Pearl Settlement"} <= set(mine.values()), "...the village and both settlements")
check(not set(HISUI) - set(ht.spots(g)) & set(lst), "no other Hisui area (a route, a cave) is a Fly spot")
check(isinstance(fm.flight(g, lambda: None, "ASPIRATION_HILL"), RiftScene), "into Hisui: the space-time rift")
check(isinstance(fm.flight(g, lambda: None, "PALLET_TOWN"), FlyScene), "within Kanto: the usual flight")
m = rm.RegionMapState(g, g.current_state, fly=True); g.change_state(m); frame(20)
check("HISUI" in m.views, "the Fly map has Hisui's page")
pages = []
for _ in range(len(m.views) + 1):   # (Jordan 12-17: only the whole of Hisui in the rotation, no land maps)
    pages.append((m.view, m.land)); m.turn(1); frame(1)
check(("HISUI", None) in pages and not any(v == "HISUI" and l is not None for v, l in pages),
      f"Fly's pages: Hisui only as its whole map ({[p for p in pages if p[0] == 'HISUI']})")
while m.view != "HISUI":
    m.turn(1); frame(1)
shot("0_fly_map_whole_hisui")
mid = hm.lands(g)[1]["mid"]
pos = (int(m.map_rect.x + mid[0] * m.scale), int(m.map_rect.y + mid[1] * m.scale))
pygame.event.post(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=pos)); frame()
pygame.event.post(pygame.event.Event(pygame.MOUSEBUTTONUP, button=1, pos=pos)); frame(5)
check(m.view == "HISUI" and m.land == 1, f"a tap on the Fieldlands opens its map, its camps to pick ({m.view}, {m.land})")
m.turn(1); frame(2)
check(m.view != "HISUI" and m.land is None, f"> from a land: the next region's page ({m.view})")
m.turn(-1); frame(2)
check(m.view == "HISUI" and m.land is None, "< back: the whole of Hisui again")
m.open_land(1); frame(5)
check({"ASPIRATION_HILL", "DEERTRACK_HEIGHTS"} <= m.visited, "the Fieldlands' camps can be tapped")
m.selected = "ASPIRATION_HILL"; m.btn_fly.set_visibility(True)
shot("1_fly_map_fieldlands")
fs = fm.FlyState(g, g.current_state); g.change_state(fs); frame(10)
shot("2_fly_list")
r = RiftScene(g, lambda: None); g.change_state(r)
for i in range(60):
    frame()
    if i == 40:
        shot("3_rift_into_hisui")

print("4) Flying in: down at the camp")
for key in ("ASPIRATION_HILL", "WHITEOUT_VALLEY", "PEARL_SETTLEMENT", "HISUI_JUBILIFE"):
    st = arrive(key)
    want = ht.spots(g)[key][1]
    got = where(st)
    near = len(got) == 2 and abs(got[0] - want[0]) + abs(got[1] - want[1]) <= 3
    check(getattr(st, "area_key", None) == key and near and story.get_current_region() == "HISUI",
          f"{ht.spots(g)[key][0]}: {type(st).__name__} at {got} (the camp's spot {want})")
    if key == "ASPIRATION_HILL":
        shot("4_landed_fieldlands_camp")
check(bool(story.player_team), f"a team in hand in Hisui ({len(story.player_team)}: the titles link the storage)")

print("5) Flying out of Hisui")
check(fm.fly_ok(g, "PALLET_TOWN") and "PALLET_TOWN" in fly_list(), "Kanto's towns on Hisui's Fly list")
check(isinstance(fm.flight(g, lambda: None, "PALLET_TOWN"), RiftScene), "out of Hisui: the rift again")
check(isinstance(fm.flight(g, lambda: None, "GOLDEN_LOWLANDS"), FlyScene), "camp to camp: Braviary's flight")
st = arrive("PALLET_TOWN")
check(getattr(st, "area_key", None) == "PALLET_TOWN" and story.get_current_region() == "KANTO", f"back in Kanto ({type(st).__name__})")

print("6) A player who came to Hisui later: open once Hisui is won (already a second title)")
titles_off()
story.story_flags[story.champion_flag("KANTO")] = True
check(not ht.open_(g) and not fm.fly_ok(g, "ASPIRATION_HILL"), "Kanto's title alone: Hisui shut")
story.story_flags[story.champion_flag("HISUI")] = True
check(ht.open_(g) and fm.fly_ok(g, "ASPIRATION_HILL"), "then Hisui's: open")

print("7) All the titles: in and out")
for r, c in starts.items():
    if not c.get("travel_only"):
        story.story_flags[story.champion_flag(r)] = True
story.link_champion_regions()
check(ht.titles(g) >= 13 and ht.open_(g), f"{ht.titles(g)} titles: open")
story.story_flags["visited_MESAGOZA"] = True
for k in [k for k, a in prog.items() if str(a.get("region")).upper() == "PALDEA" and a.get("area_type") == "town"][:6]:
    story.story_flags[f"visited_{k}"] = True
story.current_area_key = "PALLET_TOWN"
lst = fly_list()
check(set(ht.spots(g)) <= set(lst), "from Kanto: all of Hisui's spots listed")
st = arrive("GINKGO_LANDING")
check(getattr(st, "area_key", None) == "GINKGO_LANDING", f"into Hisui: Beachside Camp ({type(st).__name__} at {where(st)})")
out = next((k for k in fly_list() if str(prog[k].get("region")).upper() == "PALDEA"), None)
check(out and fm.fly_ok(g, out) and isinstance(fm.flight(g, lambda: None, out), RiftScene), f"and out to Paldea ({out}) by the rift")
print("##### %d failures" % fails)
