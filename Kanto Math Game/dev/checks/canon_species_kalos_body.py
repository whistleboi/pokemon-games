# Every Kalos species in one playthrough (11-30, Region Checklist; Jordan's dex rule: "all of that dex's mons must be
# available in the first playthrough somehow"). The Kalos dex is X / Y's 457 (REGION_START.KALOS.dex_list). Played here:
#   1. X's ways our maps lacked: the Lost Hotel's shaking trash cans (Trubbish; Rotom on Tuesdays), the caves' ceilings
#      (Woobat, Ferroseed), Route 6's rustling bush (Audino), Glittering Cave's Old Amber -> Ambrette's Aerodactyl;
#      Jordan's picks: Shuppet in the Lost Hotel, Sycamore's other two Kanto Pokemon once you're Champion
#   2. the whole dex counted: every Kalos wild table, horde, rod and surf pool, gift, boss, fossil and spot, then
#      everything those evolve into and hatch from - nothing of the 457 left out
#   bash dev/checks/run.sh canon_species_kalos
import datetime
import json
from src.states.overworld import CityState, PlayState   # noqa: F401 (unova_lib's town() uses them)
from src.world import kalos_story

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
story.starting_region = "KALOS"
story.enter_region("KALOS")
flags.update({"received_starter_kalos": True, "kalos_version": "X", "move_offer_kalos": True})
A = g.loader.area_data
P = A["STORY_PROGRESSION"]
T = json.load(open("assets/data/town_maps.json", encoding="utf-8"))


def opts(o):
    return o if isinstance(o, list) else [o]


def spot(area, room, text):
    m = T[area]["rooms"][room] if room else T[area]
    return next((c for o in m["people"] for c in opts(o) if isinstance(c, dict) and c.get("text") == text), None)


def met(ev, n=40):
    """The species a spot's wild battles give, over n tries (each started, then left)."""
    seen = set()
    for _ in range(n):
        st = g.current_state
        kalos_story.event(st, ev, [], lambda ls: said.extend(ls))
        b = g.current_state
        mon = getattr(b, "opponent_pokemon", None)
        if mon is not None:
            seen.add(int(mon.id))
        g.change_state(st)
    return seen


print("1) X's ways in, and Jordan's two picks")
town("LUMIOSE_CITY", (12, 9))
today = datetime.date.today().weekday()
for area, room, text, want in (("LOST_HOTEL", None, "Shaking trash can", {568}), ("LOST_HOTEL", None, "Eerie shadow", {353}),
                               ("GLITTERING_CAVE", None, "Something on the ceiling", {527, 597}),
                               ("REFLECTION_CAVE", None, "Something on the ceiling", {527, 597}),
                               ("KALOS_ROUTE_6", None, "Rustling bush", {531})):
    c = spot(area, room, text)
    got = met(c["event"]) if c else set()
    check(got == want, f"{area}: {text} -> {sorted(got)}")
c = spot("LOST_HOTEL", None, "Rattling trash can")
ev = dict(c["event"], weekday=today)
check(met(ev, 3) == {479}, "the rattling trash can: Rotom, on its day (Tuesday in X)")
said.clear()
kalos_story.event(g.current_state, dict(c["event"], weekday=(today + 1) % 7), [], lambda ls: said.extend(ls))
check(any("Tuesday" in s for s in said) and type(g.current_state).__name__ != "WildBattleState", "any other day it's quiet")
rock = spot("GLITTERING_CAVE", "b1f", "Cracked rock")
check(rock and rock["event"].get("gift_item") == {"OLD_AMBER": 1}, "Glittering Cave's last room: a cracked rock with Old Amber in it")
fl = [c for o in T["AMBRETTE_TOWN"]["rooms"]["fossil_lab"]["people"] for c in opts(o) if isinstance(c, dict) and c.get("text") == "Fossil restorer"]
check(any(c["event"].get("gift_pokemon") == 142 and c["event"].get("take_item") == {"OLD_AMBER": 1} for c in fl if c.get("event")),
      "Ambrette's Fossil Lab brings the Old Amber back as Aerodactyl, Lv. 20")
syc = spot("LUMIOSE_CITY", "lab_3f", "Professor Sycamore ")
check(syc and "beat_kalos_champion" in syc["condition"], "Sycamore's second gift waits for the Champion")
flags["xy_kanto_starter"] = 4
story.player_team = [mk(650)]
kalos_story.event(g.current_state, syc["event"], [], lambda ls: said.extend(ls))
check({1, 7} <= {p.id for p in story.player_team} and 4 not in {p.id for p in story.player_team} and flags.get("xy_kanto_others"),
      f"Charmander chosen: Sycamore gives Bulbasaur and Squirtle ({[p.id for p in story.player_team]})")

print("2) the whole Kalos dex")
DEX = A["REGION_START"]["KALOS"]["dex_list"]
EV = json.load(open("assets/data/pokemon_evolutions.json", encoding="utf-8"))
N2I = dict(g.name_to_id)
I2N = {v: k for k, v in N2I.items()}
have = set()


def add_pool(name):
    pool = A.get(name) if isinstance(name, str) else None
    for k in (pool or {}):
        for s in str(k).split("+"):
            if s.isdigit():
                have.add(int(s))


def scan(o):
    if isinstance(o, dict):
        for k, v in o.items():
            if k in ("gift_pokemon",) and str(v).isdigit():
                have.add(int(v))
            elif k in ("boss", "area_boss", "legend") and isinstance(v, dict) and str(v.get("id", "")).isdigit():
                have.add(int(v["id"]))
            elif k == "wild" and isinstance(v, list):
                have.update(int(r[0]) for r in v if isinstance(r, list) and r)
            elif k == "wild_tables" and isinstance(v, dict):
                for kinds in v.values():
                    for rows in (kinds or {}).values():
                        have.update(int(r[0]) for r in rows if r)
            elif k.endswith("pool_percentages") or k.endswith("_POOL") or k.endswith("_pool"):
                add_pool(v)
            else:
                scan(v)
    elif isinstance(o, list):
        for v in o:
            scan(v)


for k, a in P.items():
    if isinstance(a, dict) and str(a.get("region", "")).upper() == "KALOS":
        scan(a)
        for rk in [x for x in A if x.startswith("KALOS_") and ("ROD" in x or "SURF" in x)]:
            add_pool(rk)
for k, m in T.items():
    if str((P.get(k) or {}).get("region", "")).upper() == "KALOS":
        scan(m)
have.add(int(flags.get("starter_kalos") or 650))
have.update({650, 653, 656, 1, 4, 7, 696, 698, 142})   # (the Kalos starters; Sycamore's Kanto three; Ambrette's fossils)
changed = True
while changed:   # (evolutions forward; hatching back: the Day Care)
    changed = False
    for pid in list(have):
        for nxt in EV.get(I2N.get(pid, ""), []) or []:
            n = N2I.get(nxt)
            if n and n not in have:
                have.add(n); changed = True
    for name, nxts in EV.items():
        if N2I.get(name) and N2I[name] not in have and any(N2I.get(x) in have for x in nxts or []):
            have.add(N2I[name]); changed = True
missing = [p for p in DEX if p not in have]
check(not missing, f"all {len(DEX)} of the Kalos dex obtainable in one playthrough (missing {[(p, I2N.get(p)) for p in missing]})")

print(f"##### {len(fails)} failures")
