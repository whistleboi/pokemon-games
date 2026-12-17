# Places in parts, for the Journal marker (Journal branch J7, 11-24; Jordan: "build part-level reach").
# A walked place whose ways out don't all join (Mt. Coronet: the south rooms reach Route 216 only with Rock Climb; Hoenn's
# Routes 129-131: two seas each; Team Galactic HQ: the warehouse side and the front door) - which ways out join which,
# for each set of the HMs that change it. Worked out with the walker's own reach (DungeonState._step_route, loose: as the
# marker plans, people and Strength boulders don't count), once, here; the game only reads assets/journal_parts.json.
#   cat dev/checks/harness_head.py dev/builders/journal_parts_body.py > dev/checks/out/jparts.py
#   python dev/checks/out/jparts.py dev/checks/out [AREA ...]       (no areas: every walked place; rerun when maps change)
import json, itertools, time, copy
from src.states.overworld.dungeon import DungeonState
from src.states.overworld.walk_town import custom
from src.world import guide, hms

story = g.story_manager
g.walk_towns = True
g.dungeon_routes = True
prog = g.loader.area_data["STORY_PROGRESSION"]
REGIONS = {"KANTO", "JOHTO", "ORANGE", "HOENN", "SINNOH", "UNOVA", "ORRE", "KALOS", "HISUI", "PALDEA"}   # (PALDEA 12-12: big_entry)  # (HISUI 12-02: its cliff-cut maps, the rides as HMs - hms.RIDE_FLAGS; KALOS 11-30: Route 8, Connecting Cave... the playthrough took the wrong half)
HMS = ["HM_SURF", "HM_STRENGTH", "HM_CUT", "HM_ROCK_SMASH", "HM_WATERFALL", "HM_ROCK_CLIMB", "HM_DIVE", "HM_WHIRLPOOL",
       "HM_DEFOG", "HM_FLASH", "BICYCLE"]
hms.usable = lambda st, item: st.inventory.get(item, 0) > 0   # (badges: a kit counts as usable here)
areas = sys.argv[2:] or sorted(k for k, a in custom(g).items() if isinstance(a, dict) and k in prog
                               and (prog[k].get("area_type") != "town") and str(story.area_region(k)).upper() in REGIONS)
guide.WALKED_REGIONS |= REGIONS
base_flags, base_inv = dict(story.story_flags), dict(story.inventory)
saved = {k: getattr(g, k, None) for k in ("arrive_edge", "arrive_floor", "walk_town_pos", "walk_town_room")}


def groups(area, kit, open_bars=True, each=True):
    """open_bars: every story bar on the place's floors taken away (its gates, doors and people that stand aside later), so
    what stays in parts is split by its own walls (11-29: Twist Mountain's floors, split the same with every HM and none).
    (12-03: the default - a bar shut on a new game is a way the story opens later, and read as a wall it made a part never
    reach it: Hisui's Stone Portal door, barred till you're taken back, cut every part of Celestica Ruins off from it, so
    the marker sent you home by the Summit Camp's lift at mission 17. The planner tells a shut way by its conditions.)"""
    story.story_flags.clear(); story.story_flags.update(base_flags)
    story.inventory.clear(); story.inventory.update(base_inv)
    for h in kit:
        story.inventory[h] = 1
    for k, v in saved.items():
        setattr(g, k, v)
    story.current_area_key = area
    st = DungeonState(g)
    run = st.run
    if open_bars:
        art = copy.deepcopy(run.recipe.get("art") or {})
        for plan in (art.get("floors") or [art]):
            if isinstance(plan, dict):
                plan["barred"] = []
        run.recipe = dict(run.recipe, art=art)
    outs = {}
    for i in range(run.n_floors):
        for (x, y), t in run.made(i).exits.items():
            if isinstance(t, str) and t in prog and t != area:
                outs[(i, x, y)] = t
    got, seen, frm = [], set(), {}
    for node in sorted(outs):   # (from each way in, the ways out you can walk to: one way over ledges - 11-29, past Twist
        if not each and node in seen:   # (each=False: once a part - big_entry)
            continue
        reach = st._step_route(node, frozenset(), None, reach=True, loose=True)   #  Mountain going back south looped in
        frm[node] = sorted(n for n in outs if n in reach and n != node)            #  a pocket a ledge drops you into)
        if node in seen:
            continue
        grp = frozenset(n for n in outs if n in reach or n == node)
        seen |= grp
        got.append(grp)
    groups.last_from = frm
    groups.last = (st, outs)
    return outs, frozenset(got)


STEPS = {}   # (every Journal way-point, by place: [(floor or room, (x, y))] - 12-11, the steps' parts below)
for _m in g.loader.area_data.get("JOURNAL_MISSIONS") or []:
    for _s in _m.get("steps") or []:
        if _s.get("area") and isinstance(_s.get("at"), list) and len(_s["at"]) == 2:
            STEPS.setdefault(_s["area"], set()).add((_s.get("room") or _s.get("floor", 0), tuple(_s["at"])))


def _step_ways():
    """{"floor,x,y": [[floor, x, y], ...]} for the last groups() read: from each Journal way-point in the place, the ways out
    you can walk to (12-11, J7: the marker going into the goal place picks a way in that lands where its way-point can be
    walked to, before you've been there - Hoenn's Route 131, where Route 130's top sea lands by Wallace and its bottom one
    in a pocket; till now it learned that only on coming in the wrong way). Only way-points that can't reach every way out."""
    st, outs = groups.last
    rooms = (st.run.recipe.get("art") or {}).get("room_floors") or {}
    got = {}
    for fl, at in sorted(STEPS.get(st.area_key, ()), key=str):
        fl = rooms.get(fl) if isinstance(fl, str) else fl
        if not isinstance(fl, int) or not 0 <= fl < st.run.n_floors:
            continue
        reach = st._step_route((fl, *at), frozenset(), None, reach=True, loose=True) or ()
        ways = sorted([*n] for n in outs if n in reach)
        if len(ways) < len(outs):
            got["%d,%d,%d" % (fl, *at)] = ways
    return got


def _from(outs, frm):
    """{"floor,x,y": [[floor, x, y, area], ...]}: from each way in, the ways out you can walk to."""
    return {"%d,%d,%d" % n: [[*m, outs[m]] for m in ms] for n, ms in sorted(frm.items())}


def entry_for(area):
    """The place's table entry as its map stands today, or None: all one (or can't be built headless)."""
    try:
        outs, every = groups(area, HMS)
        _, none = groups(area, [])
    except Exception as e:   # (a place the walker can't build headless: left to the marker as before)
        print(f"   skip {area}: {type(e).__name__}: {e}")
        return None
    entry_for.read += 1
    if len(every) <= 1 and len(none) <= 1:
        return None
    rel = [h for h in HMS if every != none and groups(area, [x for x in HMS if x != h])[1] != every]
    frm_all = {}
    if not rel:   # (a place split the same with every HM and none: a story gate the new game sees shut - Route 23's badge
        #           checks - or a door inside: left whole, so the planner never avoids a way the story opens; 11-24.
        #           Unless it stays split with every bar open too: then its own walls split it, and that goes in the table
        #           with no HMs - past Twist Mountain's floors, whose bottom pocket can't reach the north side; 11-29)
        _, walls = groups(area, HMS, open_bars=True)
        if len(walls) > 1:   # (with the bars open: coarser than with them, so it never shuts a way the story opens)
            sw = _step_ways()
            return dict({"hms": [], "sets": {"": [sorted([*n, outs[n]] for n in gr) for gr in sorted(walls, key=lambda s: sorted(s))]},
                         "from": {"": _from(outs, groups.last_from)}}, **({"steps": {"": sw}} if sw else {}))
        return None
    sets, stp = {}, {}
    for n in range(len(rel) + 1):
        for kit in itertools.combinations(rel, n):
            _, grp = groups(area, list(kit) + [x for x in HMS if x not in rel])   # (the HMs that don't change it: held)
            if len(grp) > 1:
                sets[",".join(sorted(kit))] = [sorted([*n, outs[n]] for n in gr) for gr in sorted(grp, key=lambda s: sorted(s))]
                frm_all[",".join(sorted(kit))] = _from(outs, groups.last_from)
                sw = _step_ways()
                if sw:
                    stp[",".join(sorted(kit))] = sw
    return dict({"hms": rel, "sets": sets, "from": frm_all}, **({"steps": stp} if stp else {})) if sets else None


entry_for.read = 0


def big_entry(area):
    """Paldea (12-12): whole-area maps of up to 600,000 tiles whose edges are hundreds of ways out each. Only its ride's two
    skills change a place (swim, climb: hms.RIDE_FLAGS), a reach is worked out once per part, not per tile, and the table
    keeps the parts alone (no "from": hardly a ledge there, and a list per edge tile would be 100 MB)."""
    rides, sets, steps = ["HM_ROCK_CLIMB", "HM_SURF"], {}, {}
    town = prog[area].get("area_type") == "town"
    for n in range(3):
        for kit in itertools.combinations(rides, n):
            try:
                outs, grp = town_groups(area, kit) if town else groups(area, kit, each=False)
            except Exception as e:
                print(f"   skip {area}: {type(e).__name__}: {e}")
                return None
            if len(grp) > 1:
                sets[",".join(kit)] = [sorted([*m, outs[m]] for m in gr) for gr in sorted(grp, key=lambda s: sorted(s))]
                # (a way-point off the place's main part: the ways in that reach it - Raikou's corner of West Province (Area One),
                #  in only by four tiles off its south side; the rest need none. 12-12)
                most = max(len(gr) for gr in grp)   # (and the main part too when it holds nine in ten of the ways in or fewer (half till 12-17) - Area Zero's
                if most * 10 <= 9 * sum(len(gr) for gr in grp):   # Lower Field, Station 2: in from the Upper Field by a pocket
                    most += 1                                 # first, back up and round; 12-13)
                sw = {} if town else {k: w for k, w in _step_ways().items() if w and len(w) < most}
                if sw:
                    steps[",".join(kit)] = sw
    entry_for.read += 1
    return dict({"hms": rides, "sets": sets}, **({"steps": steps} if steps else {})) if sets else None


def town_groups(area, kit):
    """groups() for a town (12-12: Kitakami Hall's east side, a pocket Fellhorn Gorge's road lands in that only leads back
    out): its ways out by the ground you can walk between them on the town's own map, as the town's walker tells it."""
    from src.states.overworld import CityState
    story.story_flags.clear(); story.story_flags.update(base_flags)
    story.inventory.clear(); story.inventory.update(base_inv)
    for h in kit:
        story.inventory[h] = 1
    for k, v in saved.items():
        setattr(g, k, v)
    story.current_area_key, story.last_area_key = area, None
    st = CityState(g)
    outs = {(0, *t): a for t, a in st.exits.items() if isinstance(a, str) and a in prog and a != area}
    got, seen = [], set()
    for node in sorted(outs):
        if node in seen:
            continue
        reach, todo = {node[1:]}, [node[1:]]
        while todo:
            x, y = todo.pop()
            for t in ((x, y + 1), (x, y - 1), (x + 1, y), (x - 1, y)):
                if t not in reach and st._open(t):
                    reach.add(t)
                    if t not in st.exits:
                        todo.append(t)
        grp = frozenset(n for n in outs if n[1:] in reach)
        seen |= grp
        for other in [o for o in got if o & grp]:   # (an edge tile behind another: the same ground)
            got.remove(other)
            grp |= other
        got.append(grp)
    return outs, frozenset(got)


# (12-01: Unova's seasons turn by the month - past Twist Mountain's winter map has its own walls, and December put the
#  marker on the plain map's parts. A place with season maps ("season:<S>" story_maps) is read once on its plain map and
#  once per season map; a season whose parts differ goes in the entry's "seasons", read by guide.place_groups.)
from src.world import seasons as _seasons
_real_today = _seasons._today


def _season_whens(area):
    m = custom(g).get(area) or {}
    out = set()
    for sm in m.get("story_maps") or []:
        w = sm.get("when") or []
        for c in (w if isinstance(w, list) else [w]):
            if str(c).startswith("season:"):
                out.add(str(c)[7:])
    return out


def _on(season):
    import datetime
    month = _seasons.SEASONS.index(season) + 1   # (current_season: SEASONS[(month - 1) % 4])
    _seasons._today = lambda: datetime.date(2026, month, 15)


out, t0 = {}, time.time()
for area in areas:
    own = _season_whens(area)
    if not own:
        _seasons._today = _real_today
        e = big_entry(area) if str(story.area_region(area)).upper() == "PALDEA" else entry_for(area)
    else:
        _on(next(x for x in _seasons.SEASONS if x not in own))   # (the plain map: a season with no map of its own)
        e = entry_for(area)
        per = {}
        for sn in sorted(own):
            _on(sn)
            se = entry_for(area)
            if se != e:
                per[sn] = se or {"hms": [], "sets": {}, "from": {}}   # (all one in that season)
        _seasons._today = _real_today
        if per:
            e = dict(e or {"hms": [], "sets": {}, "from": {}}, seasons=per)
    if e:
        out[area] = e
        print(f"   {area}: in parts (HMs that change it {e.get('hms')}, kits {sorted(e.get('sets') or {})}, seasons {sorted(e.get('seasons') or {})})")
done = entry_for.read
story.story_flags.clear(); story.story_flags.update(base_flags)
story.inventory.clear(); story.inventory.update(base_inv)
path = "assets/data/journal_parts.json"


def compact(e):
    """An entry with its "from" reach as numbers into "ways" (each way out once): 12-11, the table was 97 MB (GitHub refuses
    100), 14 this way. guide.place_from reads it back. Already compact (merged from the file): left as it is."""
    if not isinstance(e, dict):
        return e
    if "seasons" in e:
        e = dict(e, seasons={k: compact(v) for k, v in e["seasons"].items()})
    if "ways" in e or not e.get("from"):
        return e
    ways = sorted({tuple(w) for m in e["from"].values() for r in m.values() for w in r})
    at = {w: i for i, w in enumerate(ways)}
    return dict(e, ways=[list(w) for w in ways],
                **{"from": {kit: {k: [at[tuple(w)] for w in r] for k, r in m.items()} for kit, m in e["from"].items()}})


if sys.argv[2:]:   # (some areas: merge into the file)
    try:
        old = json.load(open(path, encoding="utf-8"))
    except (OSError, ValueError):
        old = {}
    for a in sys.argv[2:]:
        old.pop(a, None)
    old.update(out)
    out = old
with open(path, "w", encoding="utf-8", newline="\n") as f:
    f.write("{\n" + ",\n".join(f"  {json.dumps(k)}: {json.dumps(compact(v), separators=(',', ':'))}" for k, v in sorted(out.items())) + "\n}\n")
print(f"{done} places read, {len(out)} in parts, {time.time() - t0:.0f} s")
print("##### 0 failures")
