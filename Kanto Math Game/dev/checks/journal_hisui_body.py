# Hisui's Journal (12-02, the hub's card; Legends: Arceus on the walked maps): the story missions in order, each
# step's way-point the one the Journal shows, and every step reachable from the one before over the ways open then
# (the maps' own exits, the gate guards', wardens' and Volo's lifts - guide.PEOPLE_LINKS). Also the book and Feats.
#   bash dev/checks/run.sh journal_hisui
from collections import deque

exec(open("dev/checks/quest_book_lib.py", encoding="utf-8").read())
g.live3d_headless = True; g.dungeon_routes = True; g.walk_towns = True   # (the walked maps, as Hisui's own suites)

hm = [m for m in g.loader.area_data["JOURNAL_MISSIONS"] if (m.get("condition") or {}).get("required_region") == "HISUI"]
main = [m for m in hm if str(m.get("type")).upper() == "MAIN"]
PLATES = {"hisui_m21", "hisui_m22", "hisui_m23", "hisui_m24", "hisui_m25"}
print("Hisui: the missions")
check(len(main) >= 30 and len(hm) - len(main) >= 50, f"Hisui has its story and side pages ({len(main)} MAIN, {len(hm) - len(main)} SIDE)")
check("HISUI" in guide.WALKED_REGIONS and "HISUI" in guide.PEOPLE_LINKS, "Hisui is on the walked marker, its lifts count as ways")
tm = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
bad = [(m["id"], s["area"], s["at"]) for m in hm for s in m.get("steps") or []
       if s["area"] not in tm or not s.get("at") or len(s["at"]) != 2]
check(not bad, f"every step is on a walked map, at a tile ({bad[:4]})")
chs = {c["mission"] for a in book["HISUI"] for c in a["chapters"]}
check({m["id"] for m in main} <= chs, "every story mission is a Quest Book chapter")
check(any(f["id"] == "variants" for f in ft["HISUI"]), "Hisui has its Hisuian Variants Feat")
_done = [json.dumps(m.get("completed_flag")) for m in hm]
check(len(_done) == len(set(_done)), f"no two Hisui pages end on the same flag ({sorted({d for d in _done if _done.count(d) > 1})})")
_names = {k: str(a.get("route_name") or "") for k, a in g.loader.area_data["STORY_PROGRESSION"].items() if isinstance(a, dict)}
_wrong = [m["id"] for m in hm if m["id"].startswith("hisui_rq") and _names.get(m["target"]) and _names[m["target"]] not in m["description"]]
check(not _wrong, f"every request page names its giver's own place ({_wrong[:5]})")
_plates = ["hi_draco_plate", "hi_iron_plate", "hi_dread_plate", "hi_blank_plate", "hi_fist_plate"]
_m26 = next(m for m in main if m["id"] == "hisui_m26")
check(sorted(_m26["condition"]["flag"]) == sorted(_plates) and all(next(m for m in main if m["id"] == i)["condition"]["flag"] == "hi_plate_tasks"
      for i in PLATES), "the five Plate missions open together; Volo's waits on all five Plates (as Cogita's Pixie Plate)")


def open_path(a, b):
    if a == b:
        return [a]
    prev, q = {a: None}, deque([a])
    while q:
        cur = q.popleft()
        for n in guide.neighbours(g, cur, True):
            if n not in prev:
                prev[n] = cur
                if n == b:
                    out = [b]
                    while prev[out[-1]] is not None:
                        out.append(prev[out[-1]])
                    return out[::-1]
                q.append(n)
    return None


def hop_walk(a, b, came):
    """Follow the marker from a to b one place at a time, as a player does (guide.path_to with the place you came in
    from: the part of a cliff-cut map you stand in - assets/data/journal_parts.json). (the place you arrive from, or None: a
    loop or no way.)"""
    seen = set()
    while a != b:
        if (a, came) in seen or len(seen) > 40:
            return None
        seen.add((a, came))
        p = guide.path_to(g, a, b, came=came)
        if not p or len(p) < 2:
            return None
        came, a = a, p[1]
        story.current_area_key = a
    return came


def set_flag(f):
    if isinstance(f, dict):
        f = (f.get("any") or [None])[0]
    if not f:
        return
    flags[f] = True
    if f.startswith("hi_rank"):
        story.badges["HISUI"] = ["STAR_%d" % i for i in range(1, int(f[7:]) + 1)]


def lift(s):
    """Where a step's person takes you, if they do (their event's "travel")."""
    for part in [tm[s["area"]]] + list((tm[s["area"]].get("rooms") or {}).values()):
        for p in part.get("people") or []:
            for c in (p if isinstance(p, list) else [p]):
                ev = (c or {}).get("event") or {} if isinstance(c, dict) else {}
                if ev.get("travel") and isinstance(s["done"], str) and s["done"] in [ev.get("flag")] + list(ev.get("also_flags") or []):
                    return ev["travel"]
    return None


KNOWN = {}   # (way gaps in Hisui's own maps: none open - the sky temple's ways up and down, region/hisui 83d500c45, main 813b6b5d0)


print("Hisui: the story, step by step")
for k in [k for k in flags if str(k).startswith(("hi_", "beat_hisui", "received_starter_hisui", "received_pokedex_hisui"))]:
    flags.pop(k, None)
story.badges["HISUI"] = []
story.starting_region = "HISUI"
story.current_area_key = here = "PRELUDE_BEACH"
flags["male_player"] = True
stuck, order, came = [], [], None
byid = {m["id"]: m for m in main}
for _ in range(len(main) + 2):   # (follow the mission the Journal tracks, as a player would: the last open story mission)
    story.current_area_key = here
    m = guide.tracked_mission(g)
    if not m or m["id"] in order:
        if m:
            stuck.append((m["id"], "tracked again"))
        break
    m = byid.get(m["id"], m)
    order.append(m["id"])
    for s in m.get("steps") or []:
        cur = guide.current_step(g, m)
        if not cur or (cur.get("area"), cur.get("at")) != (s["area"], s["at"]):
            stuck.append((m["id"], s["label"], "shown", cur and (cur.get("area"), cur.get("at"))))
        if open_path(here, s["area"]) is None:
            stuck.append((m["id"], s["label"], "no way", here, "->", s["area"]))
        elif here != s["area"]:
            c = hop_walk(here, s["area"], came)
            if c is None:
                stuck.append((m["id"], s["label"], "marker loops", here, "->", s["area"]))
            came = c
        to = lift(s)   # (a step whose person takes you somewhere - Volo's hideout, the summit lift)
        if to:
            came = None
        here = to or s["area"]
        story.current_area_key = here
        set_flag(s["done"])
    set_flag(m["completed_flag"])
print("   order:", " ".join(i.replace("hisui_", "") for i in order))
left = [m["id"] for m in main if m["id"] not in order]
check(not left, f"the Journal leads to every story mission in turn ({left})")
open_now = [x for x in stuck if x[:2] not in KNOWN]
for x in stuck:
    print("   open " if x[:2] in KNOWN else "   stuck", x)
check(not open_now, f"the Journal leads through Hisui's story, Prelude Beach to Daybreak ({len(open_now)} stuck)")
for k, why in sorted(KNOWN.items()):
    print(f"   open  {k[0]} {k[1]}: {why}")

print("Hisui: the marker's part-by-part trip is quick (12-03: it froze the game on Aspiration Hill after the trial)")
import time
for k in [k for k in flags if str(k).startswith(("hi_", "beat_hisui"))]:
    flags.pop(k, None)
for f in ("hi_met_laventon", "hi_to_village", "hi_village_seen", "hi_kamado_met", "hi_rested", "received_starter_hisui",
          "hi_volo_battled", "hi_trial_brief", "hi_trial_given", "hi_trial_caught"):
    flags[f] = True
story.badges["HISUI"] = []
story.current_area_key = "ASPIRATION_HILL"
guide._TRIPS.clear(); guide._LANDS.clear(); guide._SIGS.clear(); guide._OUTS.clear()
_art = tm["ASPIRATION_HILL"]["art"]
_edge = [(x, y) for y in range(len(_art)) for x in range(len(_art[0])) if x in (0, len(_art[0]) - 1) or y in (0, len(_art) - 1)]
_hops = [h for h in sorted(set(guide.neighbours(g, "ASPIRATION_HILL", True))) if guide.place_groups(g, h)]
_t0 = time.time()
_v = [guide.part_trip(g, "ASPIRATION_HILL", t, h, "HISUI_JUBILIFE") for h in _hops for t in _edge]
_first = time.time() - _t0
_t0 = time.time()
for h in _hops:
    for t in _edge:
        guide.part_trip(g, "ASPIRATION_HILL", t, h, "HISUI_JUBILIFE")
_again = time.time() - _t0
print(f"   {len(_v)} ways out: {_first:.2f} s the first time, {_again:.3f} s the next frame")
check(_first < 15 and _again < 0.5, f"every way out of Aspiration Hill, part by part to Jubilife, in time ({_first:.1f} s, then {_again:.2f} s)")
check(any(v not in (None, float("inf")) for v in _v), "and the trips are told (not all given up)")

print("Hisui: home from the Highlands by Moonview's lift (12-03: the marker bounced Celestica Ruins <-> Moonview Arena)")
from src.states.overworld.dungeon import DungeonState
for k in [k for k in flags if str(k).startswith(("hi_", "beat_hisui"))]:
    flags.pop(k, None)
for _m in main:
    if _m["id"] == "hisui_m12":
        for _s in _m["steps"]:
            if _s["done"] == "hi_rank5":
                break
            set_flag(_s["done"])
        break
    for _s in _m.get("steps") or []:
        set_flag(_s["done"])
    set_flag(_m["completed_flag"])
story.badges["HISUI"] = ["STAR_%d" % i for i in range(1, 5)]
guide._TRIPS.clear()


def _way(area, came, at):
    story.current_area_key, story.last_area_key = area, came
    g.arrive_floor = at
    st = DungeonState(g)
    return st._guide_way(at, guide.next_hop(g, area), guide.tracked_mission(g))


check(guide.goal_area(g) == "HISUI_JUBILIFE", f"after Electrode the marker heads home to Cyllene ({guide.goal_area(g)})")
_w = _way("CELESTICA_RUINS", "CELESTICA_TRAIL", (0, 138, 128))
check(_w and _w[1] == "Moonview Arena", f"Celestica Ruins, in from the Trail: on to Moonview Arena, Sneasler climbing ({_w})")
_w = _way("MOONVIEW_ARENA", "CELESTICA_RUINS", (0, 148, 94))
check(_w and _w[0] == (68, 82), f"Moonview Arena, in from the Ruins: to the Summit Camp guard's lift home ({_w})")

print("Hisui: Volo's pick of the lakes is a way on (12-03: no marker in the Ancient Retreat at mission 16)")
for k in [k for k in flags if str(k).startswith(("hi_", "beat_hisui"))]:
    flags.pop(k, None)
for _m in main:
    if _m["id"] == "hisui_m16":
        for _s in _m["steps"]:
            if _s["done"] == "hi_goodra_beaten":
                break
            set_flag(_s["done"])
        break
    for _s in _m.get("steps") or []:
        set_flag(_s["done"])
    set_flag(_m["completed_flag"])
story.badges["HISUI"] = ["STAR_%d" % i for i in range(1, 7)]
guide._TRIPS.clear()
check(guide.goal_area(g) == "HISUI_VERITY_CAVERN", f"after the ally's pick the Journal leads to Lake Verity's cavern ({guide.goal_area(g)})")
_w = _way("ANCIENT_RETREAT", "OBSIDIAN_FALLS", (0, 46, 26))
check(_w and _w[0] == (47, 27), f"the Ancient Retreat's marker: Volo, whose pick of the lakes goes there ({_w})")

print("Hisui: after Volo at the summit, on to the Stone Portal (12-03: the marker sent you home by the Summit Camp's lift)")
for k in [k for k in flags if str(k).startswith(("hi_", "beat_hisui"))]:
    flags.pop(k, None)
for _m in main:
    if _m["id"] == "hisui_m17":
        for _s in _m["steps"]:
            if _s["done"] == "hi_beni_battled":
                break
            set_flag(_s["done"])
        break
    for _s in _m.get("steps") or []:
        set_flag(_s["done"])
    set_flag(_m["completed_flag"])
story.badges["HISUI"] = ["STAR_%d" % i for i in range(1, 7)]
guide._TRIPS.clear()
check(guide.goal_area(g) == "STONE_PORTAL", f"the Journal leads to Beni at the Stone Portal ({guide.goal_area(g)})")
_w = _way("MOONVIEW_ARENA", "SACRED_PLAZA", (0, 73, 80))
check(_w and _w[1] == "Celestica Ruins", f"Moonview Arena, in from the Sacred Plaza: on to Celestica Ruins, not the lift home ({_w})")

print(f"##### {fails} failures")
