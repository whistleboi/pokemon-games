# Animated scenery on the walked maps (Jordan 12-13, region/systems; src/world/scenery.py): tall grass hides your legs
# and throws up its leaves as you step in. Pictures in the run's folder: scenery/.
#   bash dev/checks/run.sh scenery
exec(open("dev/checks/dungeon_lib.py", encoding="utf-8").read())
import os as _os
from src.world import scenery

SHOTS = _os.path.join(S, "scenery")
_os.makedirs(SHOTS, exist_ok=True)
g.dungeon_routes = True
g.walk_towns = True


def shot(name):
    g.current_state.draw()
    pygame.image.save(g.screen, _os.path.join(SHOTS, name + ".png"))


def grass_step(p, tiles):
    """Stand you on open ground beside tall grass, facing it: (from, to) or None."""
    for (x, y) in tiles:
        for dx, dy in core.DIRS:
            fr = (x - dx, y - dy)
            if fr in tiles or not scenery.is_grass(p, (x, y)) or scenery.is_grass(p, fr):
                continue
            if _walk_ok(p, fr) and _walk_ok(p, (x, y)):
                return fr, (dx, dy)
    return None


def _walk_ok(p, t):
    if hasattr(p, "run"):
        f = p.run.floor
        return f.walkable(*t) and not f.occupied(*t) and f.tile(*t) != core.SURF
    x, y = t
    return 0 <= y < len(p.rows) and 0 <= x < len(p.rows[y]) and p.rows[y][x] not in "#o"


print("1) The cut: legs left out along the blades, the figure's size and feet kept")
img = pygame.Surface((32, 64), pygame.SRCALPHA)
img.fill((200, 40, 40, 255), pygame.Rect(4, 4, 24, 56))
c = scenery.cut(img)
check(c.get_size() == img.get_size(), "the same size as the figure (its feet where they were)")
check(c.get_at((16, 58)).a == 0 and c.get_at((16, 10)).a == 255, "legs gone, head and body kept")
check(scenery.cut(img) is c, "one copy per pose (cached), not a new picture every frame")
_tops = {min(y for y in range(10, 64) if c.get_at((x, y)).a == 0) for x in range(4, 28)}
check(len(_tops) > 2, f"a ragged line of blades, not a straight cut ({sorted(_tops)})")

print("2) A route: Kanto's Route 1, flat view")
p = kanto("KANTO_ROUTE_1")
frames(p, 2)
f = p.run.floor
f.movers[:] = [m for m in f.movers if m.kind != "wild"]

tiles = {(x, y) for y in range(f.h) for x in range(f.w) if f.tile(x, y) == core.GRASS}
check(len(tiles) > 10, f"Route 1 has tall grass ({len(tiles)} tiles)")
got = grass_step(p, tiles)
check(got is not None, "a grass edge to walk into")
if got:
    (fx, fy), (dx, dy) = got
    p.run.player = p.anim_from = p.partner = p.partner_from = (fx, fy)
    p.anim = 0
    p.run.pp_encounter = 0
    story.repel_steps = 999
    img0 = p._player_img()
    check(scenery.grass_hide(p, img0) is img0, "on open ground: your whole figure")
    p.step(dx, dy)
    check(tuple(p.run.player) == (fx + dx, fy + dy), "stepped into the grass")
    st = getattr(p, "_sc", None)
    check(bool(st and st["bursts"]), "the step threw up leaves on that tile")
    check(scenery.grass_hide(p, img0) is img0, "the first half of the step: legs still showing")
    shot("route_mid")
    for _ in range(8):
        p.update()
    check(p.anim == 0 and scenery.in_grass(p), "standing in the grass")
    hid = scenery.grass_hide(p, p._player_img())
    check(hid is not p._player_img() and hid.get_size() == p._player_img().get_size(), "your legs hidden")
    shot("route_grass")
    t0 = pygame.time.get_ticks()
    while pygame.time.get_ticks() - t0 < 700:
        p.update(); p.draw()
    check(not p._sc["bursts"], "the leaves settle (the burst is over)")
    p.step(-dx, -dy)
    for _ in range(8):
        p.update()
    if not scenery.is_grass(p, tuple(p.run.player)):
        check(scenery.grass_hide(p, p._player_img()) is p._player_img(), "back out: your whole figure again")

def open_town(area, came, reg):
    story.enter_region(reg)
    story.current_area_key, story.last_area_key = area, came
    g.walk_town_pos = None
    g.change_state(_CS(g))
    t = g.current_state
    frames(t, 2)
    t = g.current_state
    for _ in range(40):
        if not t._busy():
            break
        _tap_through(t, 50)
        frames(t, 5)
    return t


def town_grass(t, area, tag):
    """Step into the town's grass from beside it; a picture mid-burst and one standing in it."""
    tt = {(x, y) for y, row in enumerate(t.grid) for x, ch in enumerate(row) if ch == '"'}
    got = grass_step(t, tt) if tt else None
    if not got:
        return False
    (fx, fy), (dx, dy) = got
    t.player = t.anim_from = t.partner = t.partner_from = (fx, fy)
    t.anim = 0
    story.repel_steps = 999
    t.step(dx, dy)
    check(tuple(t.player) == (fx + dx, fy + dy), f"{area}{tag}: stepped into its grass")
    check(bool(getattr(t, "_sc", None) and t._sc["bursts"]), f"{area}{tag}: leaves fly up")
    t.update(); t.update()
    shot(f"town_{area.lower()}{tag}_burst")
    for _ in range(12):
        t.update()
    check(scenery.grass_hide(t, t._player_img()) is not t._player_img(), f"{area}{tag}: your legs hidden in the grass")
    pygame.time.wait(600)
    shot(f"town_{area.lower()}{tag}")
    return True


print("3) A walked town with tall grass: Eterna City (Sinnoh), flat")
g.live3d = False
t = open_town("ETERNA_CITY", "SINNOH_ROUTE_205", "SINNOH")
check(hasattr(t, "grid") and town_grass(t, "ETERNA_CITY", ""), "Eterna City: grass to step into")

print("4) The same in the live 3D view (Platinum's scene), and a live route: Route 201")
from src.dungeon import live3d as _l3
g.live3d = True; g.live3d_headless = True
if not _l3.available(g):
    print("   (no OpenGL 3.3 here: the live view isn't drawn)")
else:
    t = open_town("ETERNA_CITY", "SINNOH_ROUTE_205", "SINNOH")
    check(bool(t._live()), "Eterna City: live")
    town_grass(t, "ETERNA_CITY", "_live")
    story.current_area_key, story.last_area_key = "SINNOH_ROUTE_201", "TWINLEAF_TOWN"
    p = PlayState(g); g.states["play"] = p; g.change_state(p)
    frames(p, 2)
    p = g.current_state
    check(type(p).__name__ == "DungeonState" and bool(p._dl_live()), "Route 201: live")
    f = p.run.floor
    f.movers[:] = [m for m in f.movers if m.kind != "wild"]
    got = grass_step(p, {(x, y) for y in range(f.h) for x in range(f.w) if f.tile(x, y) == core.GRASS})
    if got:
        (fx, fy), (dx, dy) = got
        p.run.player = p.anim_from = p.partner = p.partner_from = (fx, fy)
        p.anim = 0
        p.run.pp_encounter = 0
        p.step(dx, dy)
        p.update(); p.update()
        shot("route201_live_burst")
        for _ in range(10):
            p.update()
        pygame.time.wait(600)
        check(scenery.in_grass(p), "Route 201: standing in its grass")
        shot("route201_live")

print("5) Water on a flat route: Kanto's Route 19 - your wake as you surf, glints drifting over the sea")
g.live3d = False
story.enter_region("KANTO")
story.inventory["HM_SURF"] = 1
for b in ("has_soul_badge", "has_boulder_badge"):
    story.story_flags[b] = True
p = kanto("KANTO_ROUTE_19", "FUCHSIA_CITY")
frames(p, 2)
f = p.run.floor
f.movers[:] = [m for m in f.movers if m.kind != "wild"]
sea = [(x, y) for y in range(1, f.h - 1) for x in range(1, f.w - 1) if f.tile(x, y) == core.SURF]
check(len(sea) > 20, f"Route 19 has sea to surf ({len(sea)} tiles)")
pair = next(((a, (a[0] + dx, a[1] + dy)) for a in sea for dx, dy in core.DIRS
             if f.tile(a[0] + dx, a[1] + dy) == core.SURF and not f.occupied(a[0] + dx, a[1] + dy)), None)
if pair:
    a, b = pair
    p.run.player = p.anim_from = p.partner = p.partner_from = a
    p.anim = 0
    p.run.pp_encounter = 0
    check(scenery.is_surf(p, a) and scenery.is_surf(p, b), "on the sea, more sea ahead")
    p.step(b[0] - a[0], b[1] - a[1])
    check(tuple(p.run.player) == b, "a stroke across the sea")
    st = getattr(p, "_sc", None) or {}
    check(any(k == "wake" and t == a for t, _b, k in st.get("bursts", [])), "a wake left where you were")
    shot("route19_wake")
    pygame.time.wait(700)
    before = g.screen.copy()
    pygame.time.wait(500)
    p.draw()
    moved = sum(1 for x in range(320, 1100, 8) for y in range(100, 700, 8) if before.get_at((x, y)) != g.screen.get_at((x, y)))
    check(moved > 0, f"the sea shimmers: glints move between frames ({moved} spots changed)")
    shot("route19_glints")

print("6) A puddle splashes: Pastoria City (Platinum's rain)")
t = open_town("PASTORIA_CITY", "SINNOH_ROUTE_210", "SINNOH")
wet = scenery._puddles(t) if hasattr(t, "grid") else set()
check(len(wet) > 5, f"Pastoria's puddles ({len(wet)})")
got = None
for w in sorted(wet):
    for dx, dy in core.DIRS:
        fr = (w[0] - dx, w[1] - dy)
        if fr not in wet and _walk_ok(t, fr) and _walk_ok(t, w) and t._open(w):
            got = (fr, (dx, dy))
            break
    if got:
        break
if got:
    (fx, fy), (dx, dy) = got
    t.player = t.anim_from = t.partner = t.partner_from = (fx, fy)
    t.anim = 0
    t.step(dx, dy)
    check(tuple(t.player) == (fx + dx, fy + dy), "stepped into a puddle")
    check(any(k == "splash" for _t, _b, k in (getattr(t, "_sc", None) or {}).get("bursts", [])), "it splashes")
    t.update(); t.update()
    shot("pastoria_splash")
else:
    check(False, "a puddle to step into")

print(f"##### {fails} failures")
