# Trading in every region (12-15; src/world/trading.py, src/states/trading.py): the Wonder Trade's odds by base stats, Legendaries,
# the Version Trade in Alola, Galar and Paldea, the MENU's TRADE and its screen, and Hisui's notice board.
#   bash dev/checks/run.sh trading
import json
import os
import random
fails = 0


def check(c, m):
    global fails
    print(("   ok  " if c else "   FAIL ") + str(m))
    fails += 0 if c else 1


from src.states.overworld.walk_town import WalkTownState
from src.states.systems import device_menu as dm
from src.states.systems.home_menu import entries_for
from src.world import trading as tr
SHOTS = os.path.join(S, "trading")
os.makedirs(SHOTS, exist_ok=True)
g.dungeon_routes = True; g.walk_towns = True; g.live3d_headless = True
prog = g.loader.area_data["STORY_PROGRESSION"]
DAY = ["2026-12-15"]
tr.today = lambda: DAY[0]


def name():
    return type(g.current_state).__name__


def frame(n=1):
    for _ in range(n):
        g._frame()


def pause():
    g.state_changed_at = -10**6; g.area_wipe = None


def ready(n=240):
    for _ in range(n):
        frame(); pause()
        if name() in ("WalkTownState", "DungeonState"):
            if g.pad.walking():
                return True
            if g.pad._text() is not None:
                g.keyboard._select()
    return False


def key(k):
    pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=k, mod=0, unicode="")); frame()
    pygame.event.post(pygame.event.Event(pygame.KEYUP, key=k, mod=0)); frame()


def press(word):
    st = g.current_state
    b = next(x for x in (st.box_buttons if st.ask else st.buttons) if x.text == word)
    pause()
    pygame.event.post(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=b.rect.center)); frame()
    pygame.event.post(pygame.event.Event(pygame.MOUSEBUTTONUP, button=1, pos=b.rect.center)); frame(); pause()


def shot(n):
    g.current_state.draw(); pygame.image.save(g.screen, os.path.join(SHOTS, n + ".png"))


def mon(i, lv=30):
    p = mk(i); p.level = lv; p.current_hp = p.get_max_hp()
    return p


def champ(region, on):
    story.story_flags[story.champion_flag(region)] = on
    story.story_flags["move_offer_" + region.lower()] = True


TOWN = {"KANTO": "VIRIDIAN_CITY", "JOHTO": "VIOLET_CITY", "HOENN": "PETALBURG_CITY", "SINNOH": "JUBILIFE_CITY", "UNOVA": "CASTELIA_CITY",
        "KALOS": "AQUACORDE_TOWN", "ALOLA": next(k for k, a in prog.items() if a.get("region") == "ALOLA" and k in ("HAUOLI_CITY", "ILIMA_TOWN", "IKI_TOWN")),
        "GALAR": next(k for k in ("MOTOSTOKE", "WEDGEHURST", "POSTWICK") if k in prog), "PALDEA": next(k for k in ("MESAGOZA", "LOS_PLATOS") if k in prog),
        "ORANGE": next(k for k, a in prog.items() if a.get("region") == "ORANGE"), "ORRE": "PYRITE_TOWN", "HISUI": "HISUI_JUBILIFE"}
HISUI_AREA = next((k for k in ("HISUI_JUBILIFE", "JUBILIFE_VILLAGE") if k in prog), "HISUI_JUBILIFE")
TOWN["HISUI"] = HISUI_AREA


def go(region):
    story.starting_region = region; story.current_area_key = TOWN[region]
    flag = (story.get_region_start(region) or {}).get("catch_flag")
    if flag:
        story.story_flags[flag] = True


story.story_flags.update({"alola_version": "SUN", "galar_version": "SWORD", "paldea_version": "SCARLET", "unova_version": "BLACK_2",
                          "kalos_version": "X", "hoenn_version": "RUBY"})
story.player_team = [mon(25), mon(16)]
story.pc_pokemon = [None] * 300

print("1) The Wonder Trade's odds")
N = 4000
for region in TOWN:
    go(region); champ(region, False)
    check(tr.region_of(story) == region, "%s: in %s" % (region, TOWN[region]))
    rng = random.Random(region)
    got = [tr.wonder_species(g, region, 60, rng) for _ in range(N)]
    low = sum(1 for p in got if tr.total(g, p) < 400); high = sum(1 for p in got if tr.total(g, p) >= 500)
    check(low > 0.6 * N and 0.01 * N < high < 0.15 * N, "   under 400: %.0f%%, 500 and over: %.0f%%, %d kinds" % (100 * low / N, 100 * high / N, len(set(got))))
    check(not [p for p in got if tr.legendary(g, p) or p in tr.PARADOX], "   before the title: nothing Legendary, no Paradox Pokemon")
    champ(region, True)
    rng = random.Random(region)
    n = sum(1 for _ in range(N) if tr.legendary(g, tr.wonder_species(g, region, 60, rng)))
    check(0.004 * N < n < 0.02 * N, "   the Champion: %d Legendaries in %d" % (n, N))
    champ(region, False)
a, b = 129, 130   # (Magikarp, Gyarados)
check(abs(tr.weight(g, a) / tr.weight(g, b) - 2 ** ((tr.total(g, b) - tr.total(g, a)) / tr.HALF)) < 1e-6 and tr.weight(g, a) > 8 * tr.weight(g, b),
      "Magikarp %d, Gyarados %d: %.0f times as likely" % (tr.total(g, a), tr.total(g, b), tr.weight(g, a) / tr.weight(g, b)))
from src.pokemon import evolution
low = evolution._data(g).get("min_level", {})
go("KANTO")
got = [tr.wonder_species(g, "KANTO", 10, random.Random(i)) for i in range(400)]
check(not [p for p in got if int(low.get(str(p), 1)) > 10], "for a Lv. 10, nothing grown past Lv. 10")

print("2) Once a day, each region its own")
story.story_flags.pop(tr.KEY, None)
story.pc_pokemon[0] = mon(19, 12)
check(tr.wonder_ready(g), "ready")
got = tr.wonder(g, "pc", 0, random.Random(5))
check(got and got[0].id == 19 and story.pc_pokemon[0] is got[1] and got[1].level == 12 and got[1].traded, "a Rattata for %s, from %s" % (got[1].display_name, got[2]))
check(not tr.wonder_ready(g) and tr.wonder(g, "pc", 0) is None, "once a day")
go("JOHTO"); check(tr.wonder_ready(g), "Johto's is its own"); go("KANTO")
DAY[0] = "2026-12-16"; check(tr.wonder_ready(g), "again tomorrow")

print("3) The Version Trade")
PAIR = {"ALOLA": ("alola_version", "SUN", "MOON"), "GALAR": ("galar_version", "SWORD", "SHIELD"), "PALDEA": ("paldea_version", "SCARLET", "VIOLET")}
for region, (flag, one, two) in PAIR.items():
    go(region)
    for k in list(story.story_flags):
        if k.startswith("visited_"):
            del story.story_flags[k]
    x, y = tr.exclusives(g, region, one), tr.exclusives(g, region, two)
    check(x and y and not set(x) & set(y) and not [p for p in (*x, *y) if p in tr.PARADOX or tr.legendary(g, p)], "%s: %d of %s's own, %d of %s's" % (region, len(x), one, len(y), two))
    story.story_flags.pop(tr.KEY, None)
    check(tr.day(g)["offer"] is None, "   no offer before you've been anywhere")
    for mine, hers, theirs in ((one, x, y), (two, y, x)):
        story.story_flags[flag] = mine
        for k in prog:
            if prog[k].get("region") == region:
                story.story_flags["visited_" + k] = True
        story.story_flags.pop(tr.KEY, None)
        seen = set()
        for d in range(60):
            DAY[0] = "2027-%02d-%02d" % (1 + d // 28, 1 + d % 28)
            o = tr.day(g)["offer"]
            seen.add(o["give"]) if o else None
            if not o or o["give"] not in theirs or o["want"] not in hers:
                check(False, "   %s: %s" % (mine, o)); break
        check(len(seen) >= min(len(theirs), 2), "   %s: sixty days, %d of the other's %d offered, each for one of yours" % (mine, len(seen), len(theirs)))
    story.story_flags[flag] = one
    story.story_flags.pop(tr.KEY, None)
    last = sorted(y)[0]
    real = tr._caught
    tr._caught = lambda game: set(y) - {last}
    check(all((DAY.__setitem__(0, "2027-05-%02d" % d), tr.day(g)["offer"]["give"] == last)[1] for d in range(1, 10)), "   the one you're missing comes first")
    tr._caught = real
    o = tr.day(g)["offer"]
    n0 = tr.missing(g, region)
    story.pc_pokemon[1] = mon(o["want"], 20)
    check(tr.take_offer(g, "party", 0) is None, "   not for something else")
    got = tr.take_offer(g, "pc", 1)
    check(got and got[1].id == o["give"] and got[1].level == 20 and tr.day(g)["offer"] is None, "   traded for %s" % got[1].display_name)
    check(tr.missing(g, region)[0] == n0[0] + 1 and tr.day(g)["offer"] is None, "   counted (%d of %d), and no second offer today" % tr.missing(g, region))
go("KANTO"); check(tr.day(g)["offer"] is None and tr.missing(g, "KANTO") is None, "Kanto: no versions, no Version Trade")

print("4) The MENU and the screen")
for it in ("POKEGEAR", "POKE_NAV", "C_GEAR", "HOLO_CASTER", "ROTOM_PHONE", "SNAG_MACHINE"):
    story.inventory[it] = 1
story.story_flags.update({"got_poketch": True, "sm_rotom_dex": True})
cap = g.assets.fonts["caption"]
story.story_flags.update({"visited_" + k: True for k in prog})
for region in TOWN:
    go(region); story.story_flags.pop(tr.KEY, None)
    field = WalkTownState(g) if region == "KANTO" else field
    rows = [e[0] for e in entries_for(field)]
    check(("TRADE" in rows) == (region not in tr.OWN_SCREEN), "%s: TRADE %s the MENU" % (region, "on" if "TRADE" in rows else "not on"))
    if region == "KALOS":
        continue
    menu = None
    if region != "HISUI":
        menu = dm.menu_for(g, field, entries_for(field)); g.change_state(menu); pause(); frame(dm.RISE + 2); pause()
        tile = next(t for t in menu.tiles if t.label == "TRADE")
        others = [t.rect for t in menu.tiles if t is not tile]
        check(not any(tile.rect.colliderect(r) for r in others) and tile.rect.h >= 18, "   its tile has its own place (%d x %d)" % tile.rect.size)
        shot(region + "_1_menu")
        tile.callback()
    else:
        tr.event(field, {}, [], None)
    pause(); frame(3); pause()
    st = g.current_state
    check(name() == "TradeState" and st.region == region, "   opens: " + name())
    shot(region + "_2_trade")
    check(all(st.glass.contains(b.rect) for b in st.buttons) and all(b.font.size(b.text)[0] <= b.rect.w - 8 for b in st.buttons), "   buttons fit")
    if region in PAIR:
        check(any(b.text == "MAKE THIS TRADE" for b in st.buttons) and len(st.cards) == 2, "   with today's Version Trade")
    press("HELP"); shot(region + "_3_help"); check(st.ask is not None, "   help"); press("OK")
    key(pygame.K_ESCAPE)
    check(g.current_state is (menu or field), "   ESC goes back")

print("5) Lumiose City, its own region on Kalos's maps")
g.change_state(field)
for k in list(story.story_flags):
    if k.startswith(("visited_", "hyperspace_")):
        del story.story_flags[k]
story.starting_region = "LUMIOSE"; story.current_area_key = "LUMIOSE_NORTH_EAST"
story.story_flags.pop(tr.KEY, None); story.story_flags["lumiose_active"] = True; champ("LUMIOSE", False)
check(tr.region_of(story) == "LUMIOSE" and tr.NAMES["LUMIOSE"][0] == "LINK PLAY", "Lumiose, not Kanto")
check(tr.waiting(g, "LUMIOSE") and tr.wonder_species(g, "LUMIOSE", 30) is None, "nothing before you've been to a Wild Zone")


def brings(lv, n=1500):
    rng = random.Random(lv)
    return {tr.wonder_species(g, "LUMIOSE", lv, rng) for _ in range(n)}


def lives(name):
    return {int(x) for x in g.loader.area_data[name]}


dex = set(story.get_region_start("LUMIOSE")["dex_list"])
story.story_flags["visited_WILD_ZONE_1"] = True
one = brings(5)
check(one and one <= lives("WILD_ZONE_1_PERCENTAGES"), "Wild Zone 1 visited, for a Lv. 5: only what lives there %s" % sorted(one))
check(181 in brings(60) and 181 not in one and brings(60) <= dex, "for a Lv. 60, what they grow into too (Ampharos)")
check(120 not in brings(60), "nothing from a zone you haven't been to (Staryu, Wild Zone 2)")
from src.world import donuts
check(682 not in brings(60) and not donuts.opened(g, "HYPERSPACE_VERDANT"), "nor from a rift you haven't opened (Spritzee, the Verdant Rift)")
donuts.start_run(g, "HYPERSPACE_VERDANT", {"taste": "SWEET", "stars": 0})
check(donuts.opened(g, "HYPERSPACE_VERDANT") and 682 in brings(60) and not donuts.opened(g, "HYPERSPACE_EMBER"), "the rift opened: Spritzee comes")
story.story_flags.pop(donuts.RUN, None)
check(not [p for p in brings(60) if tr.legendary(g, p)] and 142 not in brings(60), "before its last mission: no Legendary, no fossil")
champ("LUMIOSE", True)
rng = random.Random(9)
many = [tr.wonder_species(g, "LUMIOSE", 60, rng) for _ in range(4000)]
n = sum(1 for p in many if tr.legendary(g, p))
check(0.004 * 4000 < n < 0.02 * 4000 and 142 in many and 120 not in many, "after it: %d Legendaries in 4000, fossils, still no Staryu" % n)
champ("LUMIOSE", False)
story.player_team = [mon(25), mon(16)]
menu = dm.menu_for(g, field, entries_for(field)); g.change_state(menu); pause(); frame(dm.RISE + 2); pause()
shot("LUMIOSE_1_menu")
next(t for t in menu.tiles if t.label == "TRADE").callback(); pause(); frame(3); pause(); shot("LUMIOSE_2_trade")
st = g.current_state
check(name() == "TradeState" and st.region == "LUMIOSE", "the MENU's TRADE opens Lumiose's")
press("SEND A POKEMON"); frame(2); g.current_state.rows[0].callback(); pause(); frame(2); press("YES"); frame(110); press("OK")
check(not tr.wonder_ready(g, "LUMIOSE") and tr.wonder_ready(g, "KANTO") and tr.wonder_ready(g, "KALOS"), "its own day: Kanto's and Kalos's are still to come")
story.story_flags["lumiose_active"] = False
check(tr.region_of(story) == "KALOS" and not tr.open_here(story), "the same streets in Kalos's game: Kalos, the PSS")

print("6) Every place's answer, on purpose")
SIDE = {"ONE_ISLAND": "KANTO", "RESORT_GORGEOUS": "KANTO", "DECOLORE_FERRY": "UNOVA", "HONEY_ISLAND": "UNOVA", "SINJOH_CABIN": "SINNOH",
        "ISLE_OF_ARMOR": "GALAR", "CROWN_TUNDRA": "GALAR", "KITAKAMI": "PALDEA", "TERARIUM_CENTRAL_PLAZA": "PALDEA", "ULTRA_RUIN": "ALOLA",
        "WILD_ZONE_1": "KALOS", "HYPERSPACE_LUMIOSE": "KALOS", "HYPERSPACE_LUMIOSE_CITY": "KALOS", "GIANT_VOLCANO": "KANTO", "VIRIDIAN_CITY": "KANTO"}
for k, want in SIDE.items():
    if k not in prog:
        check(False, "%s isn't a place" % k); continue
    story.current_area_key = k
    check(tr.region_of(story) == want, "%s: %s" % (k, tr.region_of(story)))
story.story_flags["lumiose_active"] = True
shares = story.get_region_start("LUMIOSE")["shares_areas"]["areas"]
bad = []
for k in shares:
    story.current_area_key = k
    if tr.region_of(story) != "LUMIOSE":
        bad.append(k)
check(not bad, "Lumiose's game: its %d places are all its own %s" % (len(shares), bad))
story.story_flags["lumiose_active"] = False
bad, seen = [], set()
for k, a in prog.items():
    story.current_area_key = k
    got = tr.region_of(story)
    seen.add(got)
    if got not in tr.NAMES or (a.get("region") and not a.get("border") and got != a["region"]) or (not a.get("region") and got != "KANTO"):
        bad.append((k, got))
check(not bad, "all %d places: their own region's, each with a line in NAMES %s" % (len(prog), sorted(seen)))
check({r for r in story.game.loader.area_data["REGION_START"]} == set(tr.NAMES), "NAMES has every region that can be played, and no other")
gate = next((k for k, a in prog.items() if a.get("border")), None)
if gate:
    story.current_area_key = gate
    for come in ("KANTO", "JOHTO"):
        story.story_flags["border_region"] = come
        check(tr.region_of(story) == come, "%s from %s: %s" % (gate, come, tr.region_of(story)))
    story.story_flags.pop("border_region", None)
real = story.get_current_region
story.get_current_region = lambda: "NOWHERE"
check(not tr.open_here(story), "a region nobody has named: no TRADE, not Kanto's")
del story.get_current_region
check(len(tr._areas(g, "KANTO")) > 80 and "VIRIDIAN_FOREST" in tr._areas(g, "KANTO"), "Kanto's own routes count (%d places)" % len(tr._areas(g, "KANTO")))
check(not [k for k in tr._areas(g, "KALOS") if k.startswith(("WILD_ZONE", "HYPERSPACE"))], "Kalos's PSS brings nothing from the Wild Zones or Hyperspace")
story.story_flags.update({"visited_" + k: True for k in prog})

print("7) Trading on it")
go("PALDEA"); story.story_flags.pop(tr.KEY, None)
g.change_state(field)
from src.states.trading import TradeState
g.change_state(TradeState(g, field, field)); pause(); frame(2)
st = g.current_state
o = st.rec["offer"]
story.player_team = [mon(25), mon(o["want"])]
press("MAKE THIS TRADE"); shot("5_offer"); check(st.ask and st.ask.get("yes"), "the Version Trade asks first")
press("NO"); check(story.player_team[1].id == o["want"], "NO keeps it")
press("MAKE THIS TRADE"); press("YES"); frame(110); check(story.player_team[1].id == o["give"] and st.ask, "YES trades it"); press("OK")
press("SEND A POKEMON"); frame(2); check(name() == "PickListState", "the surprise asks which")
g.current_state.rows[0].callback(); pause(); frame(2); pause()
check(g.current_state is st and st.ask.get("yes"), "and asks first"); press("YES"); frame(40); shot("6_trade"); frame(70); shot("7_got"); press("OK"); shot("8_done")
check(not tr.wonder_ready(g) and [b.text for b in st.buttons] == ["BACK", "HELP"], "both done for today")

print("8) Hisui's notice board")
g.change_state(field)
go("HISUI"); story.story_flags.update({"hi_joined": True}); story.story_flags.pop(tr.KEY, None)
story.player_team = [mon(25), mon(722)]
tm = json.load(open(os.path.join("assets", "data", "town_maps.json"), encoding="utf-8"))["HISUI_JUBILIFE"]
spots = sorted((y, x) for y, r in enumerate(tm["art"]) for x, c in enumerate(r) if c == "N")
at = [(x, y) for (y, x), o in zip(spots, tm["people"]) if isinstance(o, dict) and o.get("_trade_board")]
check(len(at) == 1, "one board, at %s" % at)
bx, by = at[0]
st = WalkTownState(g); g.change_state(st); ready(); pause()
st.player = [bx, by + 1] if isinstance(st.player, list) else (bx, by + 1)
st.facing = (0, -1)
frame(4); pause(); shot("9_board")
key(pygame.K_SPACE); pause(); frame(3); pause()
check(name() == "TradeState" and g.current_state.board, "SPACE in front of it opens it: " + name())
if name() == "TradeState":
    shot("10_notices")
    press("PIN UP A NOTICE"); frame(2); g.current_state.rows[-1].callback(); pause(); frame(2); press("YES"); frame(110)
    check(not tr.wonder_ready(g), "a swap off the board"); press("OK"); shot("11_swapped"); press("BACK"); frame(3)
    check(name() == "WalkTownState" and tuple(g.current_state.player) == (bx, by + 1), "and back where you stood")
json.dumps(story.story_flags[tr.KEY]); check(True, "the records save")

print(f"##### {fails} failures")
