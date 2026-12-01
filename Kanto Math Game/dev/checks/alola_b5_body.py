# Alola batch 5 (alola-ahead, 11-30): Route 6, Royal Avenue (+ the Pokemon Center, the Battle Royal Dome, the Thrifty
# Megamart, two houses), Route 7 walkable from Ultra Moon's own floor, walls and 3D scenes; USUM parts 8-9's story: the
# Skull grunts harassing Hapu on Route 6, the Battle Royal Dome's demonstration round, Kiawe sending you to Wela.
# (Wela Volcano Park + Kiawe's trial, the Dividing Peak Tunnel, Route 8, Lush Jungle + Mallow's trial: next parts.)
# Screenshots: dev/checks/out/alola_b5_*.png. Glue after harness_head.py:
#   bash dev/checks/run.sh alola_b5
import json
from src.states.overworld.walk_town import WalkTownState as _WTS
from src.states.overworld import CityState, PlayState   # noqa: F401 (unova_lib uses them)

fails = []
said = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())
g.live3d_headless = True; g.dungeon_routes = True; g.walk_towns = True
story.starting_region = "ALOLA"
_tm = json.load(open("assets/town_maps.json", encoding="utf-8"))
_geo = json.load(open("dev/builders/town_maps/alola_geo.json", encoding="utf-8"))
_ad = json.load(open("assets/alola_area_data.json", encoding="utf-8"))
_sp = _ad["STORY_PROGRESSION"]
TOWNS = {"ROYAL_AVENUE", "HEAHEA_CITY", "PANIOLA_TOWN"}


def _opts_of(people):
    return [c for o in people for c in (o if isinstance(o, list) else [o]) if isinstance(c, dict)]


def through(key, ch, want, shot=None):
    """From the open tile beside key's exit ch, step onto it: are we in want?"""
    art = _tm[key]["art"]
    ex = next(((x, y) for y, r in enumerate(art) for x, c in enumerate(r) if c == ch), None)
    nb = None
    if ex:
        for dx, dy in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            x, y = ex[0] + dx, ex[1] + dy
            if 0 <= y < len(art) and 0 <= x < len(art[0]) and art[y][x] in '.",s':
                nb = (x, y, -dx, -dy)
                break
    if not nb:
        check(False, f"{key} -> {want}: no open tile beside its '{ch}' ({ex})")
        return None
    if key in TOWNS:
        town(key, nb[:2], face=nb[2:])
    else:
        walked(key, nb[:2])
    for _ in range(2):
        if getattr(g.current_state, "area_key", None) != key or not hasattr(g.current_state, "step"):
            break
        go(*nb[2:])
    settle(60)
    st = g.current_state
    now = getattr(st, "area_key", None)
    check(now == want, f"{key} '{ch}' -> {want} ({type(st).__name__}, {now})")
    if shot and hasattr(st, "draw"):
        st.draw(); pygame.image.save(pygame.display.get_surface(), f"{S}/alola_b5_{shot}.png")
    return st


print("1) the maps from the file: their scenes, ways and rooms")
for key in ("ALOLA_ROUTE_6", "ROYAL_AVENUE", "ALOLA_ROUTE_7"):
    m = _tm.get(key) or {}
    pic = (m.get("roofs") or {}).get("_picture", {}).get("f", "")
    open_ = sum(r.count(".") + r.count('"') + r.count("s") for r in m.get("art", []))
    check(len(m.get("art", [])) == _geo[key]["h"] and pic == "sm_ground/A_%s.png" % key and open_ > 150,
          f"{key}: field set {_geo[key]['world']}, {_geo[key]['w']} x {_geo[key]['h']}, {open_} open tiles, its scene")
check(_tm["ALOLA_ROUTE_6"]["exits"] == {"^": "PANIOLA_RANCH", "v": "HEAHEA_CITY", ">": "ROYAL_AVENUE"},
      "Route 6: Paniola Ranch north, Heahea south, Royal Avenue east")
RA = _tm["ROYAL_AVENUE"]
check(set(RA["rooms"]) == {"center", "dome", "megamart", "house_155", "house_143"} and _sp["ROYAL_AVENUE"]["area_type"] == "town",
      "Royal Avenue: a walkable town - the Center, the Dome, the Thrifty Megamart, two houses")
check(set(_tm["ALOLA_ROUTE_7"]["exits"].values()) == {"ROYAL_AVENUE", "WELA_VOLCANO_PARK", "DIVIDING_PEAK_TUNNEL"},
      "Route 7: Royal Avenue, Wela Volcano Park, the Dividing Peak Tunnel")
_r6c = _tm["ALOLA_ROUTE_6"]["art"]
check(sum(r[1:7].count(".") for r in _r6c[25:33]) >= 15, "Route 6 holds Paniola Town's fenced corner (walked from here)")
check(any(c.get("action") == "HEAL" for c in _opts_of(RA["rooms"]["center"]["people"]))
      and sum(1 for c in _opts_of(RA["rooms"]["megamart"]["people"]) if c.get("action") == "SHOP") >= 3,
      "the Pokemon Center's nurse, the Megamart's checkouts")

print("2) the story: Route 6's grunts, the Battle Royal, Kiawe")
R6 = _tm["ALOLA_ROUTE_6"]
_gr = [c for c in _opts_of(R6["people"]) if (c.get("event") or {}).get("flag") == "al_r6_grunt"]
check(len(_gr) == 1 and _gr[0]["event"]["battle"]["team"] == [96] and _gr[0]["event"]["battle"]["levels"] == [17],
      "Route 6's Skull grunt: Drowzee Lv. 17 (trainer 80)")
check(any(b.get("until", {}).get("condition") == ["al_r6_grunt"] for b in R6.get("barred", [])),
      "the way to Royal Avenue is crowded till the grunt is beaten")
check(R6.get("trainer_spots") == ["Office Worker Jen", "Preschooler Fumiko", "Pokemon Breeder William", "Beauty Brittney",
                                  "Dancer Maika"]
      and [t["name"] for t in _sp["ALOLA_ROUTE_6"]["trainer_pool"]][:5] == R6["trainer_spots"], "Route 6's trainers (Ultra Moon's teams)")
_sc = RA["rooms"]["dome"].get("scenes") or []
check(len(_sc) == 1 and _sc[0]["cast"][0]["then"] == "event:al_battle_royal", "the Dome: the Masked Royal's demonstration round")
from src.world.story_events import EVENTS
_br = EVENTS["al_battle_royal"]["battle"]
check(_br["team"] == [744] and _br["levels"] == [20], "the Royal: Rockruff Lv. 20 (trainer 81)")
from src.states.overworld import common as _cm
from types import SimpleNamespace as _NS
try:
    st = _cm._start_event_battle(g, "ROYAL_AVENUE", dict(_br), "al_battle_royal")
    _ot = getattr(getattr(st, "next_state", None), "opponent_team", None) or []
    check([(p.id, p.level) for p in _ot] == [(744, 20)], f"the Battle Royal starts ({[(p.id, p.level) for p in _ot]})")
except Exception as e:
    check(False, f"the Battle Royal starts ({e!r})")
check(any(b.get("until", {}).get("condition") == ["al_battle_royal"] for b in RA.get("barred", [])),
      "Route 7 opens after the Battle Royal")
check(any(b.get("until", {}).get("condition") == ["al_kiawe_trial"] for b in _tm["ALOLA_ROUTE_7"].get("barred", [])),
      "the Dividing Peak Tunnel waits for Kiawe's trial")
_mm = [c for c in _opts_of(RA["rooms"]["megamart"]["people"]) if (c.get("event") or {}).get("gift_item") == {"TM085": 1}]
check(len(_mm) == 1 and _mm[0]["event"]["pay"] == 1000, "the Megamart's Hypno: TM44 Rest (our TM085) for $1,000")

print("3) wild Pokemon from the file")
check("506" in _ad.get("ALOLA_ROUTE_6_PERCENTAGES", {}) and "741" in _ad["ALOLA_ROUTE_6_PERCENTAGES"],
      "Route 6: Ultra Sun + Ultra Moon's table (Lillipup, Oricorio)")
check(_ad.get("ALOLA_ROUTE_7_PERCENTAGES") == {"2008": 100}, "Route 7's beach: Alolan Diglett's dirt clouds")

print("4) walking: Heahea -> Route 6 -> Royal Avenue -> Route 7, and back")
story.story_flags.update({"al_grand_trial": True, "al_heahea_lillie": True, "al_heahea_tourist": True,
                          "al_hotel_lillie": True, "al_lana_trial": True})
through("HEAHEA_CITY", ">", "ALOLA_ROUTE_6", "01_route6")
through("PANIOLA_RANCH", ">", "ALOLA_ROUTE_6")
through("ALOLA_ROUTE_6", "^", "PANIOLA_RANCH")
through("ALOLA_ROUTE_6", "v", "HEAHEA_CITY")
story.story_flags.pop("al_r6_grunt", None)
through("ALOLA_ROUTE_6", ">", "ALOLA_ROUTE_6")
story.story_flags["al_r6_grunt"] = True
through("ALOLA_ROUTE_6", ">", "ROYAL_AVENUE", "02_royal_avenue")
through("ROYAL_AVENUE", "<", "ALOLA_ROUTE_6")
story.story_flags["al_battle_royal"] = True
through("ROYAL_AVENUE", "^", "ALOLA_ROUTE_7", "03_route7")
through("ALOLA_ROUTE_7", "v", "ROYAL_AVENUE")

print("5) Wela Volcano Park: its pieces, tunnels and slopes; Kiawe's trial on the summit")
W = _tm["WELA_VOLCANO_PARK"]
check(W["roofs"]["_picture"]["f"] == "sm_ground/A_WELA_VOLCANO_PARK.png" and W["exits"] == {"e": "ALOLA_ROUTE_7"}
      and "summit" in W["rooms"], "Wela: field set 83, Route 7 below, the summit (set 84) up the Captain's Gate")
check(len(W.get("warps") or []) == 6, "two tunnels (303 <-> 304, 305 <-> 306) and two slopes join its four pieces")
check([t["name"] for t in _sp["WELA_VOLCANO_PARK"]["trainer_pool"]] == W.get("trainer_spots")
      == ["Ace Trainer Jim", "Hiker Calhoun", "Sightseer Mariah"] or set(W.get("trainer_spots") or []) ==
      {"Ace Trainer Jim", "Hiker Calhoun", "Sightseer Mariah"}, f"Wela's trainers ({W.get('trainer_spots')})")
check("661" in _ad.get("ALOLA_WELA_VOLCANO_PERCENTAGES", {}) and "757" in _ad["ALOLA_WELA_VOLCANO_PERCENTAGES"],
      "Wela's table from the file (Fletchling, Salandit...)")
_kt = next(c for c in _opts_of(W["rooms"]["summit"]["people"]) if c.get("text") == "Captain Kiawe")
_stg = _kt["event"]["stages"]
check([bool(x.get("quiz")) for x in _stg] == [True, False, True, False, True, False, False], "Kiawe: three dances, two battles, the Totem, the gifts")
_tb = _stg[5]["battle"]
check(_tb["team"] == [2018] and _tb["levels"] == [22] and _tb["totem"]["aura"] == {"SPE": 2} and _tb["totem"]["ally"]["id"] == 758
      and _tb["held"] == ["THICK_CLUB"], "Totem Alolan Marowak Lv. 22 (+2 Speed, Thick Club), ally Salazzle")
check(_stg[3]["battle"]["team"] == [126] and _stg[3]["battle"]["levels"] == [19], "Hiker David: Magmar Lv. 19 (trainer 186)")
check(_stg[6]["gift_item"] == {"FIRIUM_Z": 1, "QUICK_BALL": 10} and "al_ride_charizard" in _stg[6]["also_flags"],
      "Kiawe's gifts: the Firium Z, ten Quick Balls, Charizard")
picked = []
from src.states.systems.pick_list import PickListState as _PLS
story.story_flags["al_battle_royal"] = True
for f in ("al_wela_d1", "al_wela_m1", "al_wela_d2", "al_wela_david", "al_wela_d3", "al_kiawe_trial", "al_firium"):
    story.story_flags.pop(f, None)
_cm._run_story_event(_NS(game=g), dict(_kt["event"]), lambda c: (story.story_flags.get(c[4:]) is None) if c.startswith("not:")
                     else bool(story.story_flags.get(c)), lambda ls: picked.extend(ls))
check(isinstance(g.current_state, _PLS), f"talk to Kiawe: the first dance's question ({type(g.current_state).__name__})")
story.story_flags["al_wela_d1"] = True
try:
    st = _cm._start_event_battle(g, "WELA_VOLCANO_PARK", dict(_tb), "al_kiawe_trial")
    _ot = getattr(getattr(st, "next_state", None), "opponent_team", None) or []
    check([(p.id, p.level) for p in _ot][:1] == [(2018, 22)], f"the Totem's battle starts ({[(p.id, p.level) for p in _ot]})")
except Exception as e:
    check(False, f"the Totem's battle starts ({e!r})")
through("ALOLA_ROUTE_7", "e", "WELA_VOLCANO_PARK", "04_wela")
through("WELA_VOLCANO_PARK", "e", "ALOLA_ROUTE_7")
_w = {tuple(x["at"]): tuple(x["to"]) for x in W["warps"]}
_a = sorted(_w)[0]
_nb = next(((_a[0] + dx, _a[1] + dy, -dx, -dy) for dx, dy in ((0, 1), (0, -1), (1, 0), (-1, 0))
            if W["art"][_a[1] + dy][_a[0] + dx] in '.",s' and (_a[0] + dx, _a[1] + dy) not in _w), None)
walked("WELA_VOLCANO_PARK", _nb[:2])
go(*_nb[2:])
settle(80)
_pl = tuple(getattr(getattr(g.current_state, "run", None), "player", None) or ())
check(_pl == _w[_a], f"a tunnel carries you across the mountain ({_a} -> {_pl}, want {_w[_a]})")

print(f"\n##### {len(fails)} failures")
