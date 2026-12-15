# Kalos canon gap G10 (12-14, ROADMAP_KALOS "Canon gaps"): Legends: Z-A's Wild Zones on our Lumiose - five gates on its
# streets, each opening one of its four zones a day (src/world/kalos_wild_zones.py, Bulbapedia's tables); each zone a
# fenced park with its fixed Alphas (back each day) and the zone TMs; MM40's three Alphas and Xerneas in their zones.
# Glue after harness_head.py:
#   bash dev/checks/run.sh kalos_g10
import datetime
import json
import os
import random as _rnd
import re

from src.states.overworld import CityState, PlayState   # noqa: F401 (unova_lib's town() / walked() use them)
from src.world import kalos_wild_zones as wz, kalos_story

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


g.live3d_headless = True; g.dungeon_routes = True; g.walk_towns = True; g.player_character = "calem"
g.data.save = lambda *a, **k: None
said = []
exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())
flags = story.story_flags
_tm = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
_ad = json.load(open("assets/data/kalos_area_data.json", encoding="utf-8"))
_tms = json.load(open("assets/data/tms.json", encoding="utf-8"))


def shot(name):
    import pygame
    g.current_state.draw()
    pygame.image.save(pygame.display.get_surface(), f"{S}/kalos_g10_{name}.png")


def opts(m):
    for o in m.get("people") or []:
        for c in (o if isinstance(o, list) else [o]):
            if isinstance(c, dict):
                yield c


def person(area, text):
    return next((c for c in opts(_tm[area]) if str(c.get("text", "")).rstrip() == text), None)


def near(area, text):
    m = _tm[area]
    ns = [(x, y) for y, r in enumerate(m["art"]) for x, c in enumerate(r) if c == "N"]
    for (x, y), o in zip(ns, m["people"]):
        if any(isinstance(c, dict) and str(c.get("text", "")).rstrip() == text for c in (o if isinstance(o, list) else [o])):
            return next((a, b) for a, b in ((x, y + 1), (x - 1, y), (x + 1, y), (x, y - 1)) if m["art"][b][a] == ".")
    return None


print("1) the data: twenty zones, five gates")
check(sorted(wz.ZONES) == list(range(1, 21)) and len(wz.GATES) == 5
      and all(sum(1 for n in wz.ZONES if wz.gate_of(n) == gt) == 4 for gt in range(5)), "20 zones, 4 to each of 5 gates")
bad = [pid for z in wz.ZONES.values() for pid, lo, hi in z["mons"] + z["alphas"] if not g.loader.fetch_specific(pid)]
check(not bad, f"every species loads ({bad})")
check(all(lo <= hi for z in wz.ZONES.values() for _p, lo, hi in z["mons"] + z["alphas"]), "every level range in order")
check(wz.ZONES[8]["mons"][0] == [552, 29, 30] and [323, 39, 40] in wz.ZONES[8]["alphas"], "Zone 8 as Bulbapedia's: Krokorok 29-30, Alpha Camerupt 39-40")
check([373, 61, 62] in wz.ZONES[18]["alphas"] and [653, 20, 25] in wz.ZONES[18]["mons"], "Zone 18: Alpha Salamence 61-62, a Fennekin 20-25")
for n in wz.ZONES:
    a = _ad["STORY_PROGRESSION"].get(wz.area(n)) or {}
    if not (wz.area(n) in _tm and a.get("area_type") == "wild_route" and a["wild_tables"] == json.loads(json.dumps(wz.wild_tables(n)))
            and _ad.get(a.get("wild_pool_percentages"))):
        check(False, f"{wz.area(n)}: a map, an area, its table")
        break
else:
    check(True, "each zone has its map, its area and its own table")
for n, (tm, mv) in wz.TMS.items():
    ball = next((c for c in opts(_tm[wz.area(n)]) if tm in ((c.get("event") or {}).get("gift_item") or {})), None)
    check(ball and _tms[tm]["move"] == mv.upper().replace(" ", "-"), f"Zone {n}: {tm} {mv} in a Poke Ball")

looks = set()
for n in wz.ZONES:
    art = _tm[wz.area(n)]["art"]
    open_ = [(x, y) for y, r in enumerate(art) for x, c in enumerate(r) if c != "c"]
    xs, ys = [x for x, _y in open_], [y for _x, y in open_]
    box = (max(xs) - min(xs) + 1) * (max(ys) - min(ys) + 1)
    looks.add((_tm[wz.area(n)]["roofs"]["_picture"]["f"], min(xs), min(ys)))
    if not (len(open_) >= 3 * 182 and len(open_) < 0.85 * box and art[wz.ENTRY[n][1]][wz.ENTRY[n][0]] in '."'):
        check(False, f"Zone {n}'s park: {len(open_)} tiles (3x the old square), not a box ({len(open_)}/{box}), you come in on open ground")
        break
else:
    check(True, "every zone's park: 3x the old square at least, not a box, you come in on open ground")
check(len(looks) == 20, f"twenty parks, each its own stretch of X's maps ({len(looks)})")

print("2) the gates turn with the light")
# (only flags the story really sets - 12-15: za_mm09 and za_mm18, set here by hand, hid five zones that never opened)
SET = set(re.findall(r'"flag": "(za_[a-z0-9_]+)"', open("assets/data/town_maps.json", encoding="utf-8").read()))
NEED = set(wz.OPENS.values())
check(not NEED - SET, f"every flag a zone waits for is set by the story ({sorted(NEED - SET)})")
ZA_DONE = {f for f in SET if re.fullmatch(r"za_mm([0-2]\d|3[0-8])", f)} | {f for f in SET if f.startswith("za_rogue_")}
story.starting_region = "LUMIOSE"
flags.update({"lumiose_active": True, "za_started": True})
check(all(wz.today(story, gt) is None for gt in range(5)), "before the story: every gate shut")
flags.update({f: True for f in ZA_DONE})
d0 = datetime.datetime(2026, 12, 14, 4, 0)   # (a dawn)
H8 = datetime.timedelta(hours=8)
for gt in range(5):
    seen = [wz.today(story, gt, d0 + H8 * i) for i in range(4)]
    want = {n for n in wz.ZONES if wz.gate_of(n) == gt}
    if set(seen) != want or wz.today(story, gt, d0 + H8 * 4) != seen[0]:
        check(False, f"gate {gt}: four turns, its four zones, then round again ({seen} vs {want})")
        break
else:
    check(True, "each gate: its own four zones (1, 6, 11, 16 from the first), round in four turns - a game-day and a third")
check(sorted({n for n in wz.ZONES if wz.gate_of(n) == 0}) == [1, 6, 11, 16], "the first gate's: 1, 6, 11, 16")
check(wz.today(story, 0, d0) == wz.today(story, 0, d0 + datetime.timedelta(hours=7, minutes=59))
      and wz.today(story, 0, d0) != wz.today(story, 0, d0 + H8), "it turns at dawn, midday and nightfall, not between")
check([wz.until(d0.replace(hour=h)) for h in (3, 4, 12, 20)] == ["dawn", "midday", "nightfall", "dawn"], "the gate says when it turns")
for k in list(flags):
    if k.startswith("za_mm") and k[5:7].isdigit() and int(k[5:7]) > 4:
        flags.pop(k)
    elif k.startswith("za_rogue_"):
        flags.pop(k)
check(wz.open_zones(story, 1) == [2] and wz.open_zones(story, 0) == [1], f"after MM04: Zone 1 and 2-4 open, the rest not yet ({wz.open_zones(story, 1)})")
flags.update({f: True for f in ZA_DONE})
gates = [c for k, _s in wz.GATES for c in opts(_tm[k]) if (c.get("event") or {}).get("wild_zone") is not None]
check(sorted(c["event"]["wild_zone"] for c in gates) == [0, 1, 2, 3, 4], "a gate on each of the five boulevard maps")

flags.pop("za_mm19")
check(not wz.opened(story, 14) and wz.opened(story, 8), "Zones 14-15 after MM19 (Bulbapedia, Part 15)")
flags["za_mm19"] = True

print("2b) a Lumiose game's party comes along (no Kalos game played; 12-15, the encyclopedia)")
_sp = _ad["STORY_PROGRESSION"]
ZA_PLACES = [k for k in _sp if k.startswith(("WILD_ZONE_", "HYPERSPACE_"))]
_links, story.linked_regions = story.linked_regions, set()   # (the harness links every region's storage: that hid it)
_rk = {k: flags.pop(k, None) for k in ("received_starter_kalos", "pending_starter")}
story.current_area_key = "LUMIOSE_CITY"
_where = [story.prepare_travel(k) for k in ZA_PLACES]
check(len(ZA_PLACES) >= 28 and [w for w, _l in _where] == ZA_PLACES and not any(l for _w, l in _where),
      f"to each Wild Zone and Hyperspace place: there, no 'Welcome to Kalos' ({[k for k, (w, _l) in zip(ZA_PLACES, _where) if w != k][:4]})")
_stores = set()
for k in ZA_PLACES:
    story.current_area_key = k
    _stores.add((story.get_current_region(), story.active_store))
check(_stores == {("LUMIOSE", "LUMIOSE")}, f"the same party, Bag and clock inside ({_stores})")
flags["lumiose_active"] = False
check(story.get_current_region() == "KALOS", "a Kalos game: still Kalos's")
flags["lumiose_active"] = True
story.current_area_key = "LUMIOSE_CITY"
story.linked_regions = _links
flags.update({k: v for k, v in _rk.items() if v is not None})

_mus = json.load(open("assets/audio/music/lumiose/music.json", encoding="utf-8"))
_trk = [t for part in ("areas", "rooms", "kinds") for t in _mus[part].values()]
check(all(k in _mus["areas"] for k in ZA_PLACES) and all(os.path.isfile(f"assets/audio/music/lumiose/{t}.ogg") for t in _trk if isinstance(t, str)),
      f"Lumiose's own music list: Kalos's tracks, every file there ({len(_trk)})")

print("3) through a gate, into today's zone")
st = town("LUMIOSE_CITY", near("LUMIOSE_CITY", "Wild Zone gate"))
n0 = wz.today(story, 0)
talk(st, "Wild Zone gate")
until(("PlayState", "DungeonState"), 900); settle(60)
check(story.current_area_key == wz.area(n0), f"into Wild Zone {n0} ({story.current_area_key})")
got = [p for p in (g.current_state._from_wild_tables(_rnd.Random(i)) for i in range(20)) if p is not None]
want = {pid: (lo, hi) for pid, lo, hi in wz.ZONES[n0]["mons"]}
check(got and all(p.id in want and want[p.id][0] <= p.level <= want[p.id][1] for p in got),
      f"its own Pokemon at its own levels ({sorted({(p.id, p.level) for p in got})[:6]})")
shot("01_zone")
for n in wz.ZONES:
    walked(wz.area(n), wz.ENTRY[n]); settle(30)
    if story.current_area_key != wz.area(n):
        check(False, f"walk into Zone {n}'s park ({story.current_area_key})")
    shot("02_park%02d" % n)
check(True, "walked into all twenty parks")

print("4) an Alpha, back tomorrow")
n0 = 8   # (Zone 1 has none: Zone 8's Krokorok and Camerupt)
area = wz.area(n0)
alpha = next(c for c in opts(_tm[area]) if str(c.get("text", "")).startswith("Alpha "))
k = alpha["event"]["wz_alpha"][1]
check(kalos_story.condition(story, "wz_alpha:%d:%d" % (n0, k)), "it stands there today")
st = walked(area, near(area, alpha["text"]))
from src.states.overworld.common import _run_story_event
_run_story_event(st, alpha["event"], lambda c: True, lambda lines: said.extend(lines)); settle(60)
cur = until(("WildBattleState",), 600)
opp = getattr(getattr(cur, "next_state", None) or cur, "wild_pokemon", None) or getattr(cur, "opponent_pokemon", None)
pid, lo, hi = wz.ZONES[n0]["alphas"][k]
check(opp is not None and opp.id == pid and getattr(opp, "alpha", False) and lo <= opp.level <= hi,
      f"an Alpha {alpha['text'][6:]}, Lv. {lo}-{hi} ({getattr(opp, 'id', None)}, {getattr(opp, 'level', None)}, alpha {getattr(opp, 'alpha', None)})")
check(not kalos_story.condition(story, "wz_alpha:%d:%d" % (n0, k)), "gone for the rest of today")
flags.pop(wz.alpha_flag(n0, k))
flags[wz.alpha_flag(n0, k, datetime.date.today() - datetime.timedelta(days=1))] = True
check(kalos_story.condition(story, "wz_alpha:%d:%d" % (n0, k)), "met yesterday: back today")

print("5) MM40 in the zones, the gates held open")
for n, nm in ((3, "Steelix"), (5, "Gallade"), (9, "Pangoro")):
    check(person(wz.area(n), "Alpha " + nm) is not None and not any(person(a, "Alpha " + nm) for a, _s in wz.GATES),
          f"MM40's Alpha {nm} in Zone {n}, not on the street")
check(person(wz.area(11), "Xerneas") is not None and person("LUMIOSE_NORTH_EAST", "Xerneas") is None, "Xerneas in Zone 11")
for f in ("za_alpha_steelix", "za_alpha_gallade", "za_alpha_pangoro", "za_xerneas", "za_mm40_report"):
    flags.pop(f, None)
flags["za_mm40_mable"] = True
held = [wz.today(story, wz.gate_of(n), d0 + H8 * i) for n in (3, 5, 9) for i in range(4)]
check(held == [3] * 4 + [5] * 4 + [9] * 4, f"while MM40 needs them, the three gates open Zones 3, 5, 9 every day ({held})")
flags.update({"za_alpha_steelix": True, "za_alpha_gallade": True, "za_alpha_pangoro": True, "za_mm40_report": True})
check(all(wz.today(story, 0, d0 + H8 * i) == 11 for i in range(4)), "then Zone 11 for Xerneas")
flags["za_xerneas"] = True
check(len({wz.today(story, 0, d0 + H8 * i) for i in range(4)}) == 4, "caught: the gate turns again")

print("6) Zone 1's first Poke Balls")
sc = next((s for s in _tm[wz.area(1)].get("scenes") or [] if s.get("flag") == "za_wz1_balls"), None)
check(sc and (sc.get("event") or {}).get("gift_item") == {"balls": 10}, "your partner's 10 Poke Balls in Zone 1")

print(f"##### {len(fails)} failures")
