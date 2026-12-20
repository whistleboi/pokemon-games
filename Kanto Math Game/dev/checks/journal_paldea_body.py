# Paldea's Journal (12-12, Paldea's hand-over; Scarlet / Violet with the Teal Mask, the Indigo Disk and Mochi Mayhem on the
# walked maps): every story and DLC page in turn, each step's way-point the one the Journal shows, and every step led to from
# the one before, one place at a time, by the maps' own ways out (guide.MAP_LINKS) and the parts of each place you can walk,
# swim or climb to then (journal_parts.json). Also the Quest Book's three paths and its three DLC arcs.
#   bash dev/checks/run.sh journal_paldea
import time
exec(open("dev/checks/quest_book_lib.py", encoding="utf-8").read())
from src.world import quest_book as qb
g.live3d_headless = True; g.dungeon_routes = True; g.walk_towns = True

pm = [m for m in g.loader.area_data["JOURNAL_MISSIONS"] if (m.get("condition") or {}).get("required_region") == "PALDEA" and m.get("steps")]
byid = {m["id"]: m for m in pm}
main = [m["id"] for m in pm if str(m["type"]).upper() == "MAIN"]
DLC = ["kitakami_m1", "kitakami_m2", "kitakami_m3", "kitakami_m4", "kitakami_m5", "kitakami_m6", "kitakami_m7",
       "indigo_m0", "indigo_m1", "indigo_m2", "indigo_m3", "rift_m1", "rift_m2", "rift_m3"]
tm = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
print("Paldea: the pages")
check("PALDEA" in guide.WALKED_REGIONS and "PALDEA" in guide.PEOPLE_LINKS, "Paldea is on the walked marker, its flights and buses count as ways")
bad = [(m["id"], s["area"], s.get("room"), s["at"]) for m in pm for s in m["steps"]
       if s["area"] not in tm or (s.get("room") and s["room"] not in (tm[s["area"]].get("rooms") or {}))]
check(not bad, f"every step is on a walked map ({bad[:4]})")
chs = {c["mission"] for a in book["PALDEA"] for c in a["chapters"]}
check(set(main) <= chs, f"every story page is a Quest Book chapter ({sorted(set(main) - chs)})")
check({"kitakami_m1", "kitakami_m2", "kitakami_m3", "kitakami_m4", "indigo_m0", "indigo_m1", "indigo_m2", "indigo_m3"} <= chs,
      "the Teal Mask, the Indigo Disk and Mochi Mayhem are in the book")
split = [(a["title"], m, [c.get("steps") for c in a["chapters"] if c["mission"] == m]) for a in book["PALDEA"] for m in {c["mission"] for c in a["chapters"]}
         if any(c.get("steps") for c in a["chapters"] if c["mission"] == m)]
check(all(sorted(sum(p, [])) == list(range(len(byid[m]["steps"]))) for t, m, p in split), f"a page told in chapters has each step in one ({[x[:2] for x in split]})")


def fresh(*on):
    for k in [k for k in flags if str(k).startswith(("pd_", "bb_", "beat_paldea", "received_starter_paldea", "path_of", "starfall"))]:
        flags.pop(k)
    for f in on:
        flags[f] = True
    story.starting_region = "PALDEA"; story.badges["PALDEA"] = []; story.tracked_mission = None
    story.current_area_key = "CABO_POCO"; story.last_area_key = None
    guide._CACHE.clear()


def put(d):
    for f in (d if isinstance(d, list) else [d]):
        f = (f.get("any") or [None])[0] if isinstance(f, dict) else f
        if f:
            flags[f] = True


def page_done(mid):
    for s in byid[mid]["steps"]:
        put(s["done"])
    put(byid[mid]["completed_flag"])


def taken_to(s):
    """Where a step's person takes you, if they do (a bus, a flight, the way home)."""
    for part in [tm[s["area"]]] + list((tm[s["area"]].get("rooms") or {}).values()):
        for p in part.get("people") or []:
            for c in (p if isinstance(p, list) else [p]):
                ev = (c or {}).get("event") or {} if isinstance(c, dict) else {}
                if isinstance(s["done"], str) and s["done"] in [ev.get("flag")] + list(ev.get("also_flags") or []):
                    to = guide.travel_targets(g, ev, s["area"])
                    if to:
                        return to[0]
    return None


SCENES = {"pd_ud_stellar": "TERARIUM_CENTRAL_PLAZA"}   # (a scene that sets you down elsewhere: home from the crystal chamber)
here, came, stuck, swam, slow = "CABO_POCO", None, [], [], []


def walk(goal):
    """Follow the marker to goal, a place at a time, as a player does: the places crossed, or None."""
    global here, came
    seen, trip = set(), [here]
    while here != goal:
        if (here, came) in seen or len(seen) > 40:
            return None
        seen.add((here, came))
        t0 = time.process_time()   # (12-12: the game's own work, not the wait for other programs; it counts every thread)
        p = guide.path_to(g, here, goal, came=came)
        if time.process_time() - t0 > 1.5:
            slow.append((here, goal, round(time.process_time() - t0, 1)))
        if not p or len(p) < 2 or p[1] not in guide.neighbours(g, here, True):   # (a way that isn't open now is no way)
            return None
        came, here = here, p[1]
        story.last_area_key, story.current_area_key = came, here
        trip.append(here)
    return trip


def play(m):
    global here, came
    for s in m["steps"]:
        cur = guide.current_step(g, m)
        if not cur or (cur.get("area"), cur.get("at")) != (s["area"], s["at"]):
            stuck.append((m["id"], s["label"], "shown", cur and (cur.get("area"), cur.get("at"))))
        start = here
        trip = walk(s["area"])
        if trip is None:
            stuck.append((m["id"], s["label"], "no way", start, "->", s["area"], "lost at", here))
        elif len(trip) > 1:
            if V:
                print("     ", m["id"], s["label"], " > ".join(trip))
            if any("_SEA_" in a for a in trip) and not flags.get("pd_bombirdier"):
                swam.append((m["id"], s["label"], trip))
        put(s["done"])
        to = taken_to(s) or SCENES.get(s["done"] if isinstance(s["done"], str) else None)
        came, here = (None, to) if to else (came if trip else None, s["area"])
        story.last_area_key, story.current_area_key = came, here
    put(m["completed_flag"])


V = bool(os.environ.get("JP_V"))
print("Paldea: the story, step by step")
fresh()
order = []
for _ in range(len(main) + 2):
    m = guide.tracked_mission(g)
    if not m or m["id"] in order or m["id"] not in byid or m["id"] in DLC:
        break
    order.append(m["id"])
    play(byid[m["id"]])
check(sorted(order) == sorted(main), f"the Journal leads to every story page in turn (left: {[i for i in main if i not in order]})")
for x in stuck:
    print("   stuck", x)
check(not stuck, f"the marker leads through Paldea's story, Cabo Poco to the Ace Tournament ({len(stuck)} stuck)")
check(not swam, f"no way goes by sea before Koraidon can swim ({swam[:3]})")

print("Paldea: the Teal Mask, the Indigo Disk, Mochi Mayhem")
stuck.clear()
for k in DLC:
    if k == "indigo_m3":
        flags["pd_mochi_berry"] = True
    story.tracked_mission = k
    t = guide.tracked_mission(g)
    if not t or t["id"] != k:
        stuck.append((k, "not offered", t and t["id"]))
    play(byid[k])
for x in stuck:
    print("   stuck", x)
check(not stuck, f"the marker leads through all three DLC stories ({len(stuck)} stuck)")
check(not slow, f"no way takes over 1.5 s to work out ({slow[:4]})")
a = qb.arcs(g, "PALDEA")
check(all(x["state"] == "done" for x in a), f"the whole book is finished ({[(x['title'], x['state']) for x in a if x['state'] != 'done']})")

print("Paldea: the book's paths side by side")


def look():
    return {x["title"]: (x["state"], [c["state"] for c in x["chapters"]]) for x in qb.arcs(g, "PALDEA")}


fresh()
for k in ("paldea_m1", "paldea_m2", "paldea_m3", "paldea_m4", "paldea_m5", "paldea_m6", "paldea_m7", "paldea_m8"):
    page_done(k)
L = look()
check(all(L[t][0] == "now" for t in ("Victory Road", "Path of Legends", "Starfall Street", "The Teal Mask")), f"the Treasure Hunt opens the three paths and the Teal Mask ({L})")
check(L["The Indigo Disk"][0] == L["Mochi Mayhem"][0] == L["The Way Home"][0] == "later", "what comes after isn't in the book yet")
page_done("paldea_m16"); page_done("kitakami_m1")
L = look()
check("done" not in L["Victory Road"][1] and "done" not in L["Path of Legends"][1], f"a base and a school trip pass no Gym or Titan ({L['Victory Road'][1]}, {L['Path of Legends'][1]})")
check(L["Starfall Street"][1].count("done") == 1 and L["The Teal Mask"][1][:2] == ["done", "now"], f"and their own pages are told ({L['Starfall Street'][1]}, {L['The Teal Mask'][1]})")
story.current_area_key = "PALDEA_MESAGOZA"
city = CityState(g)
jn = JournalState(g, city); g.change_state(jn); jn.draw()
r = jn.rows[jn.selected]
check(r["kind"] == "chapter" and str(r["mission"]["type"]).upper() == "MAIN", f"STORY opens on the main story's page ({r['title']})")
i = next(i for i, x in enumerate(jn.rows) if x["title"] == "The Mask Festival")
jn.selected = i; jn._guide_layout()
check(jn.btn_guide.visible, "GUIDE ME is offered on the Teal Mask's page")
jn.toggle_guide()
check(guide.tracked_mission(g)["id"] == "kitakami_m2", "and leads there")
for k in ("kitakami_m2", "kitakami_m3", "kitakami_m4"):
    page_done(k)
put(byid["indigo_m0"]["steps"][0]["done"])
L = look()
check(L["The Teal Mask"][0] == "done" and L["The Indigo Disk"][1] == ["now", "later", "later", "later", "later"], f"the Indigo Disk starts on its first chapter ({L['The Indigo Disk']})")
for s in byid["indigo_m0"]["steps"][:7]:
    put(s["done"])
L = look()
check(L["The Indigo Disk"][1][:3] == ["done", "now", "later"], f"then the Elite Trials ({L['The Indigo Disk'][1]})")

print("Paldea: the marker on its big maps (a search crosses 100,000s of tiles: the open-ground table, and no new search a step)")
from src.states.overworld import PlayState
import random
fresh()
for k in main[:8]:
    page_done(k)
story.current_area_key = "PALDEA_AREA_ONE_ROAD"
st = PlayState(g); g.change_state(st); st.draw()
f, rnd = st.run.floor, random.Random(3)
ground = [(x, y) for y in range(f.h) for x in range(f.w) if f.walkable(x, y) and (x, y) not in f.decor and (x, y) not in f.exits]
n, diff = 0, []
for _ in range(6):
    a_, b_ = (0, *rnd.choice(ground)), (0, *rnd.choice(ground))
    for kw in ({"reach": True, "loose": True}, {}, {"loose": True}):
        goal_ = frozenset() if kw.get("reach") else b_
        st._open_ground = lambda *a: None
        want = st._step_route(a_, goal_, "x", **kw)
        del st._open_ground
        n += 1
        if st._step_route(a_, goal_, "x", **kw) != want:
            diff.append((a_, b_, kw))
check(not diff and st._open_kept.get(0, (0, 0, None))[2], f"the table's searches find what the long way round finds ({n} searches, {diff[:2]})")
story.current_area_key, story.last_area_key = "PALDEA_AREA_TWO", "PALDEA_MESAGOZA_WEST"
st = PlayState(g); g.change_state(st)
searches = []
real = st._step_route
st._step_route = lambda *a, **k: (searches.append(1), real(*a, **k))[1]


def marker():
    st._guide_key = None
    guide._CACHE.clear()
    return st._guide_spot()


hit = marker()
first_ = len(searches)
x, y = st.run.player
for _ in range(10):   # (ten steps about on open ground)
    x, y = next(((x + dx, y + dy) for dx, dy in ((0, 1), (-1, 0), (1, 0), (0, -1)) if st.run.floor.walkable(x + dx, y + dy)
                 and (x + dx, y + dy) not in st.run.floor.exits), (x, y))
    st.run.player = (x, y)
    again = marker()
check(hit and again == hit and first_ and len(searches) == first_, f"ten steps on Area Two: the same marker, no new search ({hit}, {first_} at first, {len(searches) - first_} after)")
flags["zz_changed"] = True
marker()
check(len(searches) > first_, "a flag set: searched afresh")
flags.pop("zz_changed")

# (a map drawn again leaves a way-point in the rock: the Dreaded Den's and Chilling Waterhead's, 12-12)
rock = []
for k in [*main, *DLC]:
    for s_ in byid[k]["steps"]:
        art_ = tm[s_["area"]]["art"]
        if not s_.get("room") and not any(0 <= s_["at"][1] + dy < len(art_) and 0 <= s_["at"][0] + dx < len(art_[0]) and art_[s_["at"][1] + dy][s_["at"][0] + dx] not in "co"
                   for dx, dy in ((0, 0), (0, 1), (0, -1), (1, 0), (-1, 0))):
            rock.append((k, s_["label"], s_["area"], s_["at"]))
check(not rock, f"no way-point is left inside the rock ({rock[:3]})")


def sets(o):
    """The flags a person (an option, or a list of them) sets when you're done with them."""
    out = set()
    for x in (o if isinstance(o, list) else [o]):
        ev = x.get("event") or {} if isinstance(x, dict) else {}
        out |= {ev.get("flag"), (ev.get("battle") or {}).get("victory_flag"), *(ev.get("also_flags") or [])}
    return out - {None}


off = []
for k in [*main, *DLC]:
    for s_ in byid[k]["steps"]:
        m_ = (tm[s_["area"]].get("rooms") or {}).get(s_["room"]) if s_.get("room") else tm[s_["area"]]
        want = set(s_["done"]) if isinstance(s_["done"], list) else {str(s_["done"])}
        spots = [(x, y) for y, r in enumerate((m_ or {}).get("art") or []) for x, c in enumerate(r) if c == "N"]
        who = [t for t, o in zip(spots, (m_ or {}).get("people") or []) if sets(o) & want]
        if who and min(abs(x - s_["at"][0]) + abs(y - s_["at"][1]) for x, y in who) > 2:
            off.append((k, s_["label"], s_["at"], who[:2]))
check(not off, f"each way-point stands by the person its step is done with ({off[:3]})")
hall = guide.place_groups(g, "KITAKAMI_HALL")
check(hall and any({e[3] for e in grp} == {"FELLHORN_GORGE"} for grp in hall), "Kitakami Hall's pocket on Fellhorn Gorge's side is known as one")

print("Paldea: Snacksworth and the 25 legends his treats call")
from src.world import paldea_snacks as sn
spot = {}
for k, m_ in tm.items():
    N = [(x, y) for y, r in enumerate(m_.get("art") or []) for x, c in enumerate(r) if c == "N"]
    for t, o in zip(N, m_.get("people") or []):
        for f_ in sets(o):
            spot[f_] = (k, t)
        for c in (o if isinstance(o, list) else [o]):
            lg = ((c.get("event") or {}).get("legend") or {}) if isinstance(c, dict) else {}
            if isinstance(lg, dict) and lg.get("victory_flag"):
                spot[lg["victory_flag"]] = (k, t)
bad = [r[0] for r in sn.LEGENDS if "snack_" + r[0] not in byid or (byid["snack_" + r[0]]["steps"][0]["area"], tuple(byid["snack_" + r[0]]["steps"][0]["at"])) != spot.get(sn.flag(r[0]))
       or r[2] not in byid["snack_" + r[0]]["title"] or r[7] not in byid["snack_" + r[0]]["description"]]
check(not bad and len([k for k in byid if k.startswith("snack_")]) == len(sn.LEGENDS), f"a page each, at the legend's own spot ({len(sn.LEGENDS)}; {bad})")


def side():
    return {m["id"]: m["status"] for m in story.get_all_journal_entries() if m["id"] == "indigo_m4" or m["id"].startswith("snack_")}


fresh(); flags.pop("pd_bbq", None)
check(not side(), f"nothing of his before the Indigo Disk's story is told ({side()})")
flags["pd_ud_done"] = True
check(side() == {"indigo_m4": "ACTIVE"}, f"then Snacksworth alone ({side()})")
at_ = lambda k: (lambda s_: s_ and (s_["area"], tuple(s_["at"])))(guide.current_step(g, byid[k]))
check(at_("indigo_m4") == ("TERARIUM_CENTRAL_PLAZA", (62, 37)), "his page leads to him")
flags["pd_snacksworth_met"] = True
check(at_("indigo_m4") is None, "met, and no treat ready: nowhere to lead")
flags["pd_bbq"] = {"done": 20}
check(at_("indigo_m4") == ("TERARIUM_CENTRAL_PLAZA", (62, 37)), "ten quests done: back to him")
flags[sn.FLAG] = ["lugia", "zapdos"]
check(side() == {"indigo_m4": "ACTIVE", "snack_zapdos": "ACTIVE", "snack_lugia": "ACTIVE"}, f"a treat handed over opens its legend's page, no other's ({side()})")
check(at_("snack_lugia") == spot[sn.flag("lugia")], "which leads to it")
import datetime
flags[sn.flag("lugia")] = True; flags["legend_rematch_" + sn.flag("lugia")] = datetime.date.today().toordinal()
check(side()["snack_lugia"] == "ACTIVE" and at_("snack_lugia") is None, "beaten, not caught: still open, nothing to lead to today")
flags["legend_rematch_" + sn.flag("lugia")] -= 1
check(at_("snack_lugia") == spot[sn.flag("lugia")], "the next day: there again")
flags.pop("legend_rematch_" + sn.flag("lugia"))
e = next(m for m in story.get_all_journal_entries() if m["id"] == "indigo_m4")
check(side()["snack_lugia"] == "COMPLETED" and "1/25" in e["desc"], f"caught: done, and counted on his page ({e['desc'][-20:]})")
flags["pd_ride_climb"] = flags["pd_bombirdier"] = True
flags[sn.FLAG] = [r[0] for r in sn.LEGENDS]
flags.pop("pd_snacksworth_met")
lost = [r[0] for r in sn.LEGENDS if not guide.path_to(g, "CABO_POCO", byid["snack_" + r[0]]["steps"][0]["area"], came=None)]
check(not lost, f"the marker finds a way to every one's place from Cabo Poco ({lost})")
for r in sn.LEGENDS:
    flags[sn.flag(r[0])] = True
check(set(side().values()) == {"COMPLETED"} and len(side()) == 26, "all 25 caught: every page done")

print("Paldea: the marker followed over the borders to a legend off its place's main part (12-12: it sent you back and forth)")


def trip(key, here):
    """The places the on-screen marker takes you through from here to this legend, in at each border's own tile."""
    fresh("pd_ud_done", "pd_ride_climb", "pd_bombirdier", "pd_snacksworth_met", "pd_treasure_hunt", "pd_champion")
    for r in sn.LEGENDS:
        flags.pop(sn.flag(r[0]), None)   # (all caught by the checks above)
    flags[sn.FLAG] = [key]
    story.tracked_mission = "snack_" + key
    goal, came, at, through = byid["snack_" + key]["steps"][0], None, None, []
    while len(through) < 8:
        through.append(here)
        story.current_area_key, story.last_area_key = here, came
        g.arrive_floor = None
        g.arrive_edge = (came, here, tuple(at)) if at and came else None
        guide._CACHE.clear()
        s_ = PlayState(g)
        g.change_state(s_)
        hit = s_._guide_spot()
        if not hit or (here == goal["area"] and abs(hit[0][0] - goal["at"][0]) + abs(hit[0][1] - goal["at"][1]) <= 1):
            return through if hit else through + [None]
        to = s_.run.floor.exits.get(tuple(hit[0]))
        if to not in prog:
            return through + [hit]
        at, came, here = (tm[here].get("edge_to") or {}).get("%d,%d" % tuple(hit[0])), here, to
    return through + ["..."]


for who, via in (("raikou", ["PALDEA_ASADO_DESERT", "PALDEA_WEST_ONE_NORTH", "PALDEA_WEST_ONE_SOUTH", "PALDEA_WEST_ONE_NORTH"]),
                 ("necrozma", ["PALDEA_WEST_THREE", "PALDEA_CASSEROYA", "PALDEA_SOCARRAT_TRAIL"])):
    got = trip(who, via[0])
    check(got == via, f"to {who}: {got}")


def trip_to(mid, upto, here, at):
    """The places (and floors) the marker takes you through from tile at in here to a story page's step, upto."""
    fresh("pd_ceremony", "pd_treasure_hunt", "pd_ride_climb", "pd_bombirdier")
    for k in main:
        if int(k.split("_m")[1]) < int(mid.split("_m")[1]):
            page_done(k)
    for s_ in byid[mid]["steps"][:upto]:
        put(s_["done"])
    story.tracked_mission = mid
    goal, came, through = byid[mid]["steps"][upto], None, []
    while len(through) < 8:
        story.current_area_key, story.last_area_key = here, came
        g.arrive_floor = None
        g.arrive_edge = (came, here, tuple(at)) if at and came else None
        guide._CACHE.clear()
        s_ = PlayState(g)
        g.change_state(s_)
        if not came:
            s_.run.player = tuple(at)
        gf = ((s_.run.recipe.get("art") or {}).get("room_floors") or {}).get(goal.get("room"), 0)
        hit = s_._guide_spot()
        through.append(here)
        if not hit or (here == goal["area"] and s_.run.index == gf and abs(hit[0][0] - goal["at"][0]) + abs(hit[0][1] - goal["at"][1]) <= 1):
            return through if hit else through + [None]
        to = s_.run.floor.exits.get(tuple(hit[0]))
        if to not in prog:
            return through + [hit]
        at, came, here = (tm[here].get("edge_to") or {}).get("%d,%d" % tuple(hit[0])), here, to
    return through + ["..."]


got = trip_to("paldea_m32", 4, "PALDEA_AREA_ZERO_LOWER", (123, 202))   # (out of Station 2 to Station 3)
check(got == ["PALDEA_AREA_ZERO_LOWER"],   # (12-17: one floor now, the Lower Field's whole ground - till then up and down by the Upper Field)
      f"Area Zero, Station 2 to Station 3: straight over the Lower Field ({got})")
got = trip_to("paldea_m32", 2, "PALDEA_AREA_ZERO_UPPER", (414, 225))
check(got == ["PALDEA_AREA_ZERO_UPPER", "PALDEA_AREA_ZERO_LOWER"], f"Station 1 to Station 2: down by a way that reaches it ({got})")
print("Los Platos to Mesagoza, Scarlet's order (hub 12-19: the town's edges all lead into Area One)")
fresh("pd_legend", "pd_lp")
story.current_area_key = "LOS_PLATOS"
guide._CACHE.clear()
_m = guide.tracked_mission(g)
_p = guide.path_to(g, "LOS_PLATOS", guide.goal_area(g)) or []
check(_m and _m["id"] == "paldea_m5" and _p[:2] == ["LOS_PLATOS", "PALDEA_AREA_ONE_ROAD"] and "PALDEA_AREA_THREE" not in _p,
      f"after Los Platos the Journal leads into South Province (Area One), not Area Three ({_m and _m['id']}: {_p})")
print(f"##### {fails} failures")
