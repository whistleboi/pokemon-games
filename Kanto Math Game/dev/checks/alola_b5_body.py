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

print(f"\n##### {len(fails)} failures")
