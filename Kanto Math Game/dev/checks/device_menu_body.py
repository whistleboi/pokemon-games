# The MENU on the region's own device (12-15, Systems 2; src/states/systems/device_menu.py): Johto's Pokegear rises over the map,
# everything the MENU has is on its screen, the map / radio / phone cards are live, and a tap, the keys and a controller work it.
#   bash dev/checks/run.sh device_menu
import os
fails = 0


def check(c, m):
    global fails
    print(("   ok  " if c else "   FAIL ") + m)
    fails += 0 if c else 1


from src.states.overworld.walk_town import WalkTownState
from src.states.systems import device_menu as dm
from src.states.systems.home_menu import entries_for
SHOTS = os.path.join(S, "device_menu")
os.makedirs(SHOTS, exist_ok=True)
g.dungeon_routes = True; g.walk_towns = True; g.live3d_headless = True


def name():
    return type(g.current_state).__name__


def frame(n=1):
    for _ in range(n):
        g._frame()


def ready(n=240):
    """On the map with nothing to say (the season's word read)."""
    for _ in range(n):
        frame(); g.state_changed_at = -10**6
        if name() in ("WalkTownState", "DungeonState") and g.area_wipe is None:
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
    g.current_state.draw(); pygame.image.save(g.screen, os.path.join(SHOTS, n + ".png"))


def pause():
    g.state_changed_at = -10**6; g.area_wipe = None


story.starting_region = "JOHTO"; g.area_wipe = None
story.current_area_key = "CHERRYGROVE_CITY"
story.player_team = [mk(155), mk(16)]
for p in story.player_team:
    p.level = 20; p.current_hp = p.get_max_hp()
story.inventory["TOWN_MAP"] = 1
back = WalkTownState(g); g.change_state(back)
check(ready(), "Cherrygrove City")

print("1) Without a Pokegear: the pop-up list")
story.inventory["POKEGEAR"] = 0
key(pygame.K_m)
check(name() == "HomeMenuState", name())
key(pygame.K_ESCAPE); ready()

print("2) With one: it comes up from the bottom")
story.inventory["POKEGEAR"] = 1; story.inventory["TOWN_MAP"] = 1; story.inventory["RADIO_CARD"] = 1
story.story_flags["radio_station"] = "march"
story.story_flags["phone_contacts"] = {"JOHTO_ROUTE_30|Youngster Joey": -1}
key(pygame.K_m); pause()
m = g.current_state
check(name() == "DeviceMenuState", name())
ups = [m.up()]
while m.t < dm.RISE:
    frame(); ups.append(m.up())
    if m.t == 4:
        shot("1_rising")
check(0 <= ups[0] < 0.5 and ups == sorted(ups) and ups[-1] == 1, f"smoothly, in {dm.RISE} frames")
shot("2_open")
want = [e[0] for e in entries_for(back)]
check([b.label for b in m.tiles] == want, f"everything the MENU has ({len(want)})")
rects = [b.rect for b in m.tiles + [m.btn_close]]
check(all(m.glass.contains(r) for r in rects) and not any(a.colliderect(b) for i, a in enumerate(rects) for b in rects[i + 1:]),
      "all on its screen, none over another")
check(set(m.cards) == {"MAP", "RADIO", "PHONE"}, f"the Pokegear's own: {sorted(m.cards)}")
check(m._parts["map"][0] is not None and m._parts["map"][1] is not None, "Johto's map, and where you are on it")
check(m._parts["phone"][2] >= 1, f"your numbers ({m._parts['phone'][2]})")
f = g.assets.fonts
small = [b.label for b in m.rest if f["caption"].size(b.label)[0] > b.rect.w - b.rect.h - 14]
check(not small, f"every word fits its button {small}")

print("3) Each opens, and BACK comes back to the device, already up")
from src.states.region_map import RegionMapState
for label, screen in (("MAP", "RegionMapState"), ("RADIO", "RadioState"), ("PHONE", "PhoneState"), ("POKEMON", "PokemonPartyMenuState"),
                      ("BAG", "BagState"), ("OPTIONS", "OptionsState"), ("STATS", "StatsState")):
    b = next(b for b in m.tiles if b.label == label)
    pause(); tap(b.rect.center); pause(); frame(2)
    got = name()
    key(pygame.K_ESCAPE); pause(); frame(2)
    check(got == screen and g.current_state is m and m.up() == 1, f"{label}: {got}, then {name()}")
    if g.current_state is not m:
        g.change_state(m); pause(); frame()
pause(); tap(pygame.Rect(m.dev["keys"]["MAP"]).center); pause()
check(name() == "RegionMapState", "the [MAP] button printed on it opens the map")
key(pygame.K_ESCAPE); pause(); frame(2)

tap(pygame.Rect(m.dev["keys"]["CLOCK"]).center)
check(story.story_flags.get("clock_24h") and g.current_state is m, "[CLOCK]: a 24 hour clock")
tap(pygame.Rect(m.dev["keys"]["CLOCK"]).center)

print("4) The arrows and a controller")
from src.core import pad as padlib
N = {v: k for k, v in padlib.BUTTONS.items()}


def press(b):
    pygame.event.post(pygame.event.Event(pygame.CONTROLLERBUTTONDOWN, button=N[b], instance_id=0)); frame()
    pygame.event.post(pygame.event.Event(pygame.CONTROLLERBUTTONUP, button=N[b], instance_id=0)); frame()


g.keyboard.active, g.keyboard.focus = False, None
seen = set()
for way in ["RIGHT", "DOWN", "DOWN", "DOWN", "LEFT", "LEFT", "UP", "UP", "RIGHT"] + ["DOWN"] * 9:
    press(way)
    hit = next((b.label for b in m.tiles + [m.btn_close] if g.keyboard.focus and b.rect == g.keyboard.focus[1]), None)
    seen.add(hit)
check(None not in seen and len(seen) >= 8 and seen & set(m.cards), f"the D-pad moves over it ({sorted(map(str, seen))})")
frame(); pygame.image.save(g.screen, os.path.join(SHOTS, "3_cursor.png"))
m.ask_quit()
nav = {t[1].topleft for t in g.keyboard._targets()}
check(nav == {b.rect.topleft for b in m.quit_buttons}, "QUIT's box up: the cursor is on it alone")
m.cancel_quit()
press("X")
check(m.closing is not None, "X puts it away")
for _ in range(dm.SINK + 3):
    frame()
check(name() == "WalkTownState", f"...and you're on the map ({name()})")
ready()
g.keyboard.active = True
press("X"); pause()
m2 = g.current_state
check(name() == "DeviceMenuState" and g.keyboard.focus and g.keyboard.focus[1] == m2.tiles[0].rect, "X again: the cursor waits on POKEMON")
frame(dm.RISE)
pause(); tap((4, 4))
check(m2.closing is not None, "a tap off it puts it away")
key(pygame.K_ESCAPE)
frame(dm.SINK + 3)
check(name() == "WalkTownState", name())

print("5) On a route in 3D")
ready()
from src.states.overworld import PlayState
story.current_area_key = "JOHTO_ROUTE_29"
p = PlayState(g); g.states["play"] = p; g.change_state(p); ready(); frame(5)
key(pygame.K_m); pause(); frame(dm.RISE)
check(name() == "DeviceMenuState", name())
shot("4_route_29")
press("B"); frame(dm.SINK + 3)
check(name() == "DungeonState" and g.current_state is p, f"B: back on the route ({name()})")

print(f"##### {fails} failures")
