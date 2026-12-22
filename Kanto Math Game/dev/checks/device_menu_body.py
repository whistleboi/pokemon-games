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
check("FLY" not in want and "MAP" in want, "no FLY entry: you fly from the MAP (Jordan 12-21)")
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

print("6) Every other region's own device")
story.story_flags.update({"hoenn_version": "OMEGA_RUBY", "unova_version": "BLACK_2", "kalos_version": "X", "alola_version": "ULTRA_MOON", "galar_version": "SHIELD", "paldea_version": "VIOLET", "got_poketch": True, "sm_rotom_dex": True, "orre_kids_grid": True, "orre_beluh_tablet": True, "xy_holo_clip": True})
for k in ("POKE_NAV", "C_GEAR", "HOLO_CASTER", "O_POWERS", "ROTOM_PHONE"):
    story.inventory[k] = 1
story.player_team = [mk(25), mk(6), mk(134), mk(143), mk(94)]
for i, p_ in enumerate(story.player_team):
    p_.level = 40; p_.current_hp = max(1, p_.get_max_hp() * (5 - i) // 5)
story.player_team[0].condition = {"COOL": 200, "BEAUTY": 90, "CUTE": 240, "SMART": 120, "TOUGH": 60}
story.player_team[0].affection = 160
story.player_team[0].evs = {"HP": 40, "ATTACK": 120, "SPEED": 252}
g.data.data["seen_pokemon"] = list(range(1, 60)); g.data.data["pokedex"] = {str(i): {"id": i} for i in range(1, 30)}
HAND = {"HOENN": ("POKE_NAV", None), "SINNOH": (None, "got_poketch"), "UNOVA": ("C_GEAR", None), "KALOS": ("HOLO_CASTER", None),
        "ALOLA": (None, "sm_rotom_dex"), "PALDEA": ("ROTOM_PHONE", None)}
TOWNS = {"KANTO": "VIRIDIAN_CITY", "SEVII": "ONE_ISLAND", "ORANGE": "VALENCIA_ISLAND", "HOENN": "OLDALE_TOWN", "SINNOH": "SANDGEM_TOWN",
         "UNOVA": "ACCUMULA_TOWN", "KALOS": "AQUACORDE_TOWN", "ALOLA": "IKI_TOWN", "GALAR": "WEDGEHURST", "PALDEA": "LOS_PLATOS",
         "HISUI": "HISUI_JUBILIFE", "ORRE": "PHENAC_CITY"}
EXTRA_OPENS = {"C-GEAR": "PickListState", "PSS": "PssState", "HOLO CASTER": "PickListState", "O-POWERS": None, "ROTOM PHONE": "PickListState", "MAIL": "JournalState",
               "SNAG LIST": "JournalState"}
prog = g.loader.area_data["STORY_PROGRESSION"]
for region, town in TOWNS.items():
    if town not in prog:
        check(False, f"{region}: no area {town}")
        continue
    story.current_area_key = town
    here = str(story.get_current_region()).upper()
    b = WalkTownState(g); g.change_state(b); ready(); pause()
    d = dm.device_for(g)
    check(d is dm.DEVICES[here], f"{region} ({here}): {d and d['title']}")
    item, flag = HAND.get(here, (None, None))
    if item or flag:   # (not before you have it)
        bag, flags = dict(story.inventory), dict(story.story_flags)
        if item: story.inventory[item] = 0
        if flag: story.story_flags[flag] = False
        check(dm.device_for(g) is None, "   without it, the pop-up list")
        story.inventory.clear(); story.inventory.update(bag); story.story_flags.clear(); story.story_flags.update(flags)
    if not b.hud_buttons or not hasattr(b, "menu_entries"):
        check(False, "   no MENU here"); continue
    m = dm.menu_for(g, b, entries_for(b)); g.change_state(m); pause(); frame(dm.RISE + 1); pause()
    check(g.current_state is m and m.up() == 1, "   up")
    shot("6_" + region.lower())
    rects = [x.rect for x in m.tiles + [m.btn_close]]
    check(all(any(q.contains(r) for q in m.glasses) for r in rects) and not any(x.colliderect(y) for i, x in enumerate(rects) for y in rects[i + 1:]),
          "   all on its screen, none over another")
    check(not m.empty, f"   every card is something you have {sorted(m.empty)}")
    small = [x.label for x in m.rest if x is not m.btn_close and f["caption"].size(x.label)[0] > x.rect.w - x.rect.h - 14]
    check(not small and min(x.rect.h for x in m.rest) >= 24, f"   every word fits, rows {min(x.rect.h for x in m.rest)} high {small}")
    check(all(r.x >= m.body.get_bounding_rect().x for r in m.glasses), "   on the device")
    for label in list(m.cards) + [e for e in d.get("extra", ()) if e not in m.cards]:   # (each card, and what only it does, opens and comes back)
        x = next(t for t in m.tiles if t.label == label)
        pause(); tap(x.rect.center); pause(); frame(2)
        got = name(); want_ = EXTRA_OPENS.get(label)
        for _ in range(6):
            if g.current_state is m and g.keyboard._dialogue() is None:
                break
            (g.current_state.leave() if name() in ("AmieState", "SuperTrainingState") else g.keyboard._select() if g.keyboard._dialogue() is not None else key(pygame.K_ESCAPE)); pause(); frame(2)
        check(g.current_state is m and (want_ is None or got == want_), f"   {label}: {got}, then {name()}")
        if g.current_state is not m:
            g.change_state(m); pause(); frame()
    m.close(); frame(dm.SINK + 2)
    check(g.current_state is b, f"   away again ({name()})")

print("7) Unova's C-Gear, for a save already past Bianca")
story.current_area_key = "ACCUMULA_TOWN"
for k in ("b2_bianca_tm274", "b2_cgear_given", "beat_unova_champion"):
    story.story_flags.pop(k, None)
story.inventory.pop("C_GEAR", None)
check(dm.device_for(g) is None, "before her: the pop-up list")
story.story_flags["b2_bianca_tm274"] = True
check((dm.device_for(g) or {}).get("title") == "C-GEAR" and story.inventory.get("C_GEAR") == 1, "past her without one: the MENU opens on it, and it's in the Bag")

print(f"##### {fails} failures")
