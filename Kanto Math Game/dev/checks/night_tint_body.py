# A story night over outdoor maps (12-10, region-paldea: the Mochi Mayhem epilogue's one night in Kitakami): src/world/
# night_tint.py + assets/data/night_tint.json. While a rule's flag is set its outdoor maps draw at night - live 3D through
# cam["night"] (lamps kept lit; 12-14 window panes darken too), flat through a multiply overlay; flag clear, rooms, other maps unchanged.
#   bash dev/checks/run.sh night_tint
import json
from src.states.overworld import CityState
from src.world import night_tint as NT

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


FLAG = "pd_mochi_night"
g.dungeon_routes = True; g.walk_towns = True; g.live3d_headless = True
story.starting_region = "PALDEA"; story.story_flags["paldea_version"] = "SCARLET"
story.day_night = False   # (12-14: the hour's light off - this suite compares a story night with the day look, whatever the clock says)
tm = json.load(open("assets/data/town_maps.json", encoding="utf-8"))

# --- the data ---
rule = next((r for r in NT.rules(g) if r.get("flag") == FLAG), None)
maps = (rule or {}).get("maps") or []
check(rule is not None and len(maps) == 12, f"the Mochi night rule: {FLAG} over Kitakami's 12 outdoor maps ({len(maps)})")
check(all(m in tm for m in maps), f"every listed map is a walkable map ({[m for m in maps if m not in tm]})")
check(not any(m in maps for m in ("ONI_MOUNTAIN_CAVE", "ONI_MOUNTAIN_CAVE_MIDDLE", "ONI_MOUNTAIN_CAVE_TOP", "CHILLING_WATERHEAD", "ONIS_MAW", "DREADED_DEN")), "no cave on the list")
for want in ("MOSSUI_TOWN", "KITAKAMI", "APPLE_HILLS", "MOSSFELL_CONFLUENCE", "KITAKAMI_HALL", "KITAKAMI_REVELERS_ROAD", "ONI_MOUNTAIN"):
    check(want in maps, f"  {want} listed")

# --- when ---
story.story_flags.pop(FLAG, None)
check(NT.tint_for(g, "MOSSUI_TOWN") is None, "flag clear: no night")
story.story_flags[FLAG] = True
t = NT.tint_for(g, "MOSSUI_TOWN")
check(t == NT.NIGHT and t[2] > t[0] and t[2] > t[1], f"flag set: Mossui at night, a dark blue ({t})")
check(NT.tint_for(g, "MOSSUI_TOWN", room="MOSSUI_COMMUNITY_CENTER") is None, "never inside a room")
check(NT.tint_for(g, "MESAGOZA") is None and NT.tint_for(g, "PALLET_TOWN") is None, "maps not listed stay by day")
check(NT.tint_for(g, "PALLET_TOWN", {"night_tint": {"flag": FLAG, "tint": [0.2, 0.2, 0.5]}}) == (0.2, 0.2, 0.5),
      "a map's own night_tint key (with its own colour)")
# 12-14 rooms: a listed room takes the tint (Paldea's schoolyard), every other room stays as it is
_rm = {"night_tint": {"flag": FLAG, "rooms": ["schoolyard"]}}
check(NT.tint_for(g, "PALDEA_ACADEMY", _rm, room="schoolyard") == NT.NIGHT, "a room the rule lists: at night too")
check(NT.tint_for(g, "PALDEA_ACADEMY", _rm, room="cafeteria") is None, "  - a room it doesn't list: unchanged")
check(NT.tint_for(g, "PALDEA_ACADEMY", _rm) == NT.NIGHT, "  - and the map outdoors as before")
NT._RULES["_rooms_t"] = [{"flag": FLAG, "maps": ["PALDEA_ACADEMY"], "rooms": ["schoolyard"]}]
_ga = type("G", (), {"assets": type("A", (), {"assets_dir": "_rooms_t"})(), "story_manager": story})()
check(NT.tint_for(_ga, "PALDEA_ACADEMY", {}, room="schoolyard") == NT.NIGHT and NT.tint_for(_ga, "PALDEA_ACADEMY", {}, room="dorm") is None,
      "  - the same from the rules file")
NT._RULES.pop("_rooms_t", None)
story.story_flags.pop(FLAG, None)
check(NT.tint_for(g, "PALLET_TOWN", {"night_tint": {"flag": FLAG}}) is None, "  - and only while its flag is set")
cam = {"eye": (0, 0, 0)}


class _St:
    game, area_key, town_map, room = g, "MOSSUI_TOWN", {}, None


check(NT.dress(_St(), cam) is cam and "night" not in cam, "by day the live camera is left as it was")


def settle(n=20):
    for _ in range(n):
        g.current_state.update(); g.current_state.draw()


def town(key):
    story.current_area_key = key; story.story_flags["visited_" + key] = True
    g.walk_town_pos = None; g.walk_town_room = None
    g.change_state(CityState(g)); settle()
    return g.current_state


def mean(surf, rect):
    a = pygame.surfarray.array3d(surf.subsurface(rect))
    return tuple(float(a[..., i].mean()) for i in range(3))


# --- flat ---
g.live3d = False
st = town("MOSSUI_TOWN")
check(type(st).__name__ != "PlayState" and getattr(st, "area_key", None) == "MOSSUI_TOWN", f"Mossui's walking map ({type(st).__name__})")
view = st._view()
_ticks, _t0 = pygame.time.get_ticks, pygame.time.get_ticks()
pygame.time.get_ticks = lambda: _t0   # (both pictures at one moment: the Journal's marker by the HUD glows and hops, 12-20)
st.draw(); day = g.screen.copy()
story.story_flags[FLAG] = True
st.draw(); nite = g.screen.copy()
pygame.time.get_ticks = _ticks
pygame.image.save(day, f"{S}/night_flat_day.png"); pygame.image.save(nite, f"{S}/night_flat_night.png")
d, n = mean(day, view), mean(nite, view)
check(sum(n) < 0.6 * sum(d) and n[2] / max(1, sum(n)) > d[2] / max(1, sum(d)), f"flat: the map darker and bluer ({[round(v) for v in d]} -> {[round(v) for v in n]})")
hud = pygame.Rect(0, 0, g.screen.get_width(), max(1, view.top))
check(view.top <= 0 or mean(day, hud) == mean(nite, hud), "flat: the HUD above the map untouched")
story.story_flags.pop(FLAG, None)
st.draw()
check(mean(g.screen, view) == d, "flat: flag cleared, the map as by day again")

# --- live 3D ---
g.live3d = True
st = town("MOSSUI_TOWN")
st._guide_spot = lambda *a, **k: None   # (the Journal marker bobs: not in a picture held against another; Paldea has one since 12-12)
if not st._live():
    print("   (no live 3D here - moderngl / OpenGL 3.3 missing: the 3D checks skipped)")
else:
    _cam0 = st._live_cam
    st._live_cam = lambda *a, **k: dict(_cam0(*a, **k), t=1.0)   # (one moment for every picture: Paldea's water moves since 12-15)
    view = st._view()
    check("night" not in st._live_cam(), "3D by day: no night on the camera")
    st.draw(); day = g.screen.copy()
    story.story_flags[FLAG] = True
    check(st._live_cam().get("night") == NT.NIGHT, "3D at night: the camera carries the night")
    st.draw(); nite = g.screen.copy()
    pygame.image.save(day, f"{S}/night_3d_day.png"); pygame.image.save(nite, f"{S}/night_3d_night.png")
    d, n = mean(day, view), mean(nite, view)
    check(sum(n) < 0.6 * sum(d) and n[2] / max(1, sum(n)) > d[2] / max(1, sum(d)), f"3D: the place darker and bluer ({[round(v) for v in d]} -> {[round(v) for v in n]})")
    sc = st._live()[0]
    cam = st._live_cam()
    a = pygame.surfarray.array3d(sc.render((320, 180), dict(cam, sky=True), backdrop=False))
    check(tuple(int(v) for v in a[160, 2]) != (150, 190, 235), f"3D: the sky dark too ({tuple(int(v) for v in a[160, 2])})")
    story.story_flags.pop(FLAG, None)
    st.draw()
    check(mean(g.screen, view) == d, "3D: flag cleared, the same picture as by day")

print(f"##### {len(fails)} failures")
