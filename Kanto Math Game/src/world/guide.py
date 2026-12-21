# [REF-0081: Route guide]
"""Route guidance (Jordan): the Journal mission you track (or, if you haven't picked one, your
first active story mission) has a goal town or route, and the game points the way there:

- goal_area: the mission's own "target" area, else the place named in its title / description
  ("Defeat Roxanne at the Rustboro City Gym" -> RUSTBORO_CITY);
- next_hop: the next area on the shortest way from where you are (a search over the town travel
  options and route exits; ways you can't take yet are avoided when another way exists).

Towns and routes highlight that exit in gold, the HUD shows GOAL / NEXT, and the Town Map marks
the goal."""
import re
from collections import deque

from src.world import think

_NAMES = {}


def _name_index(game):
    """(lowercase place name, area key) for every area, longest names first."""
    key = id(game.loader)
    if key not in _NAMES:
        out = []
        for k, a in game.loader.area_data.get("STORY_PROGRESSION", {}).items():
            name = str(a.get("route_name") or "").strip()
            if len(name) >= 4:
                out.append((name.lower(), k))
                if (a.get("area_type") == "town" and name.lower().endswith((" city", " town"))
                        and len(name) - 5 >= 4):  # "Saffron" for Saffron City (missions say it that way)
                    out.append((name[:-5].lower(), k))
        _NAMES[key] = sorted(out, key=lambda x: -len(x[0]))
    return _NAMES[key]


_HITS = {}


def _text_hits(game, text):
    """The place names in a mission's text, longest first. Kept per text: every region's names are more
    patterns than re's own cache holds, and a town's guide asks this for each person and door
    (Lilycove, 11-13: a second's freeze every second)."""
    key = (id(game.loader), text)
    if key not in _HITS:
        if len(_HITS) > 256:
            _HITS.clear()
        _HITS[key] = [(name, k) for name, k in _name_index(game) if re.search(r"\b" + re.escape(name) + r"\b", text)]
    return _HITS[key]


def mission_target(game, mission):
    """The area a mission is about: the first of its "targets" ([area, done-when condition]) not done
    yet (the Silph Scope's hideout before the Tower), else its "target", else the longest place name in
    its text (an area of the current region wins over a same-named one elsewhere)."""
    story = game.story_manager
    for area, done in mission.get("targets") or []:
        if not _ok(story, done):
            return area
    step = current_step(game, mission)
    if step and step.get("area"):  # (its next way-point is in a place of its own: Mr. Fuji's house after the Tower)
        return step["area"]
    if mission.get("target"):
        return mission["target"]
    text = " ".join(str(mission.get(k) or "") for k in ("title", "text", "description", "desc")).lower()
    region = story.get_current_region()
    hits = _text_hits(game, text)
    if not hits:
        return None
    longest = len(hits[0][0])
    best = [k for name, k in hits if len(name) == longest]
    return next((k for k in best if story.area_region(k) == region), best[0])


# Unova-14 (Jordan 12-01): a White 2 player's "two years ago" is Pokemon Black's - N wakes Zekrom and the Light Stone wakes
# Reshiram. The past missions (w1_*) are written as a Black 2 player's past; the Journal swaps the pair as it shows them.
_PAST_SWAP = {"Reshiram": "Zekrom", "Zekrom": "Reshiram", "Dark Stone": "Light Stone", "Light Stone": "Dark Stone",
              "dark stone": "light stone", "light stone": "dark stone", "DARK STONE": "LIGHT STONE", "LIGHT STONE": "DARK STONE",
              "white dragon": "black dragon", "black dragon": "white dragon", "White dragon": "Black dragon",
              "Black dragon": "White dragon",
              "Tornadus": "Thundurus", "Thundurus": "Tornadus", "Cyclone Pok\u00e9mon": "Bolt Strike Pok\u00e9mon"}   # (12-15: the storm's pair too)
_PAST_RE = re.compile("|".join(re.escape(k) for k in sorted(_PAST_SWAP, key=len, reverse=True)))


# Galar (12-06): the Journal's Galar chapters are written for Shield; a Sword save (galar_version, src/world/galar_version.py)
# reads Sword's Leaders, their types and badges; the legends and the brothers trade places (both ways, in one pass:
# Shield fights Shielbert and Zacian and catches Zamazenta, Sword the other way round - batch 9's post-game).
_SWORD_SWAP = {"Allister": "Bea", "Melony": "Gordie", "Ghost-type": "Fighting-type", "Ice-type": "Rock-type",
               "Ghost Badge": "Fighting Badge", "Ice Badge": "Rock Badge", "Zamazenta": "Zacian", "Zacian": "Zamazenta",
               "Shielbert": "Sordward", "Sordward": "Shielbert",
               "Avery": "Klara"}   # (the Isle of Armor's rival student, batch 10)
_SWORD_RE = re.compile(r"\b(" + "|".join(re.escape(k) for k in sorted(_SWORD_SWAP, key=len, reverse=True)) + r")\b")


def mission_words(story, mission_id, text):
    """A mission's words as this save sees them: a White 2 player's past (w1_*) names its own dragons and stone; a Sword
    save's Galar chapters (galar_*) its own Leaders and legend."""
    if isinstance(text, str) and str(mission_id or "").startswith("galar_"):
        if str((getattr(story, "story_flags", None) or {}).get("galar_version") or "").upper() == "SWORD":
            return _SWORD_RE.sub(lambda m: _SWORD_SWAP[m.group(0)], text)
        return text
    if not isinstance(text, str) or not (str(mission_id or "").startswith("w1_") or mission_id == "unova_s9"):
        return text
    if str((getattr(story, "story_flags", None) or {}).get("unova_version") or "").upper() != "WHITE_2":
        return text
    return _PAST_RE.sub(lambda m: _PAST_SWAP[m.group(0)], text)


def current_step(game, mission):
    """A mission's next way-point: the first of its "steps" ({"area", "room" / "floor", "at", "label", "done", "when"})
    not done yet and, if it has a "when", whose time has come. None: no steps, or all done. (11-17: towns and their
    rooms read these too, and a step's "area" is where the Journal leads while it is the next one.)"""
    story = game.story_manager
    for s in (mission or {}).get("steps") or []:
        if s.get("done") and _ok(story, s["done"]):
            continue
        if s.get("when") and not _ok(story, s["when"]):
            continue
        if s.get("rift_core"):   # (a Hyperspace rift's core, somewhere new each visit - the survey's goal; 12-15)
            core = (story.story_flags.get("hyperspace_run") or {}).get("core")
            if not core:
                continue
            s = dict(s, area=core[0], at=[core[1], core[2]])
        label = mission_words(story, (mission or {}).get("id"), s.get("label"))
        s = dict(s, label=label) if label != s.get("label") else s
        _mi = ((game.loader.area_data.get("STORY_PROGRESSION", {}).get(s.get("area")) or {}).get("mirage") or {}).get("area")
        if _mi and getattr(story, "mirage_day", None) and story.mirage_day():   # (a Mirage day: Route 130 is walked as Mirage
            s = dict(s, area=_mi)                                                 #  Island's map, same shape - its way-points there; 12-14)
        return s
    return None


WALKED_REGIONS = {"KANTO", "ORANGE", "JOHTO", "HOENN", "ORRE", "UNOVA", "SINNOH", "KALOS", "ALOLA", "LUMIOSE", "HISUI", "GALAR", "PALDEA"}  # (Paldea: 12-12, every story, Teal Mask, Indigo Disk and Mochi Mayhem step led to from the one before - journal_paldea; Galar: 12-08, its full playthrough Postwick to Leon passed with 0 stuck on region/galar 82df42a80; Hisui: 12-02, its story on the walked maps (main b9b102e72), the Journal over its own lifts and gate guards - the hub; Lumiose: 12-01, Legends Z-A as its own region on Kalos's walked Lumiose maps, its missions moved from Kalos (Jordan via the hub; claude/lumiose-region); Alola: 12-01, its full playthrough (a Moon game, bedroom to the Hall of Fame) passed with 0 stuck on region/alola-ahead-2 10ca40dfa, main 26c2fa9dd - Jordan's "merge whenever safe" via the hub; Kalos: 12-01, its full playthrough Vaniville to Diantha passed with 0 STUCK on region/kalos b51f20e4d; Sinnoh: 11-25, its full playthrough Twinleaf to Cynthia passed with 0 stuck, 0 skips on main 8e3ee2763 - Journal J3; Unova: 11-25, its full playthrough Aspertia to Iris and the Hall of Fame passed with 0 stuck points on main 5c7fe040 - Journal J4; Orre: 11-24, its playthrough to the Champion passed with 0 stuck points, main 3a633ad5d - Journal J5; Orange: 11-17, its walked maps from 5.7, batch by batch; Johto: 11-22, after its playthrough passed, Jordan: "Yes, add Johto"; Hoenn: 11-24, its playthrough Littleroot to Steven passed with 0 stuck points - Dev Map M6) (regions whose Journal is led over the walked maps' own ways out, not the old menus' jumps: each joins after its own scripted playthrough)
MAP_LINKS = {"PALDEA"}   # (regions whose walked maps' own ways out are the only links: Paldea's menu buttons are older than its maps - Los Platos' led to Area Three, and the marker went round by sea; 12-12)
PEOPLE_LINKS = {"UNOVA", "ALOLA", "HISUI", "GALAR", "PALDEA", "LUMIOSE"}  # (Lumiose 12-15: the Wild Zone gates' staff and Hyperspace's portal; Galar 12-08: its Gym Receptionists, League staff, Rose Tower's monorail and lifts, the trains and the Flying Taxi are people with a "travel"; Hisui 12-02: its gate guards, wardens and Volo's lifts; Alola 12-01: its ferries, boats and rides are people with a "travel"; regions whose walked maps' people with a "travel" count as ways in the Journal's plan: Unova, built map-first; 11-25)
_WAYS = {}


def map_ways(game, area_key):
    """The areas a walked map leads to by its own ways out (its rooms' and floors' too), or None: no walked map here,
    or its region still goes by the menus' links."""
    try:
        from src.states.overworld.walk_town import story_map, available
    except Exception:
        return None
    if not available(game, area_key) or game.story_manager.area_region(area_key) not in WALKED_REGIONS:
        return None
    m = story_map(game, area_key)   # (the map the story walks it on now: Shamouti in the storm, 11-18)
    if not isinstance(m, dict):
        return None
    key = (id(m), area_key)
    if key not in _WAYS:
        out = set()

        def take(part):
            for tg in (part.get("exits") or {}).values():
                if isinstance(tg, str) and not tg.startswith(("OUT:", "ROOM:")):
                    out.add(tg)
            for room in (part.get("rooms") or {}).values():
                if isinstance(room, dict):
                    take(room)
            for f in part.get("floors") or []:
                if isinstance(f, dict):
                    take(f)
        take(m)
        _WAYS[key] = out
    return _WAYS[key]


_PARTS = {}
_PARTSETS = {}
_GROUPS = {}


def _season_entry(game, entry):
    """A place's table entry for today: its season's own ("seasons": {"WINTER": {...}}) when that season's map is the one
    walked (12-01: past Twist Mountain's winter map has its own walls; Unova's seasons turn by the month)."""
    for season, own in ((entry or {}).get("seasons") or {}).items():
        if _ok(game.story_manager, "season:" + season):
            return own
    return entry


_KIT_HMS = ("HM_SURF", "HM_STRENGTH", "HM_CUT", "HM_ROCK_SMASH", "HM_WATERFALL", "HM_ROCK_CLIMB", "HM_DIVE", "HM_WHIRLPOOL",
            "HM_DEFOG", "HM_FLASH", "BICYCLE")   # (the parts builder's kit: dev/builders/journal_parts_body.py HMS)


def _kit(game):
    """The HMs you carry now, as the parts table's sets go by them (12-03): items, and Hisui's rides - its story flags,
    hms.RIDE_FLAGS: Basculegion swims, Sneasler climbs, anywhere in Hisui (other regions' rides are one route's)."""
    story = game.story_manager
    inv = story.inventory
    out = {h for h in _KIT_HMS if inv.get(h, 0) > 0}
    try:
        from src.world import hms
        if str(story.get_current_region()).upper() == "HISUI":
            flags = story.story_flags or {}
            out |= {h for h, f in hms.RIDE_FLAGS.get("HISUI", {}).items() if isinstance(f, str) and flags.get(f)}
        elif str(story.get_current_region()).upper() == "PALDEA":   # (Koraidon / Miraidon swims and climbs once the Titans are beaten; 12-12)
            out = {h for h in out if h not in hms.RIDE_FLAGS["PALDEA"]} | {h for h in hms.RIDE_FLAGS["PALDEA"] if hms.usable(story, h)}
    except Exception:
        pass
    return frozenset(out)


def preload(game):
    """journal_parts.json read now (0.2 s), at a screen change - not on the first step of a walk, the seamless world's
    no-screen crossings included (12-18, Jordan "cut pauses")."""
    if "table" not in _GROUPS:
        place_groups(game, None)


def place_groups(game, area_key, kit=None):
    """A walked place whose ways out don't all join (assets/data/journal_parts.json, made by dev/builders/journal_parts_body.py
    with the walker's own reach; Jordan 11-24): its groups of ways out as they stand with the HMs you carry now -
    [[[floor, x, y, area], ...], ...]. None: the place is all one (or isn't in the table). (kit: _kit(game), worked out
    once by a caller asking many times - part_trip.)"""
    if "table" not in _GROUPS:
        import json, os
        try:
            with open(os.path.join(game.assets.assets_dir, "data", "journal_parts.json"), encoding="utf-8") as f:
                _GROUPS["table"] = json.load(f)
        except (OSError, ValueError, AttributeError):
            _GROUPS["table"] = {}
    entry = _season_entry(game, _GROUPS["table"].get(area_key))
    if not entry or map_ways(game, area_key) is None:
        return None
    kit = _kit(game) if kit is None else kit
    held = sorted(h for h in entry.get("hms") or [] if h in kit)
    return (entry.get("sets") or {}).get(",".join(held))


def good_ways(game, here, tiles, hop, nxt):
    """Of the ways out of here (tiles: (x, y) on here's own map) to hop, a place in parts, the ones that don't land in a
    part of hop with no way on to nxt (Pastoria's sea edge lands in Route 213's sea, which doesn't reach Valor Lakefront;
    its gatehouse rows do). Where you land: the map's own edge pairing ("edge_to"), else the tile of hop's ground floor
    in the same row (out by a side edge) or column (top or bottom). A way whose landing can't be told is kept. None:
    hop isn't in parts, or nothing to drop."""
    groups = place_groups(game, hop)
    if not groups or not nxt:
        return None
    from src.states.overworld.walk_town import story_map
    m = story_map(game, here)
    if not isinstance(m, dict):
        return None
    plan = (m.get("floors") or [m])[0]
    art = plan.get("art") or m.get("art") or []
    H, W = len(art), len(art[0]) if art else 0
    side = {}   # (hop's ground-floor ways back here -> leads on?)
    for grp in groups:
        on = any(e[3] == nxt for e in grp)
        for e in grp:
            if e[3] == here and e[0] == 0:
                side[(e[1], e[2])] = on
    if not side or all(side.values()):
        return None
    pairs = m.get("edge_to") or {}
    keep = []
    for t in tiles:
        to = pairs.get(f"{t[0]},{t[1]}")
        if to:
            land = min(side, key=lambda b: abs(b[0] - to[0]) + abs(b[1] - to[1]))
        elif t[0] in (0, W - 1):
            land = next((b for b in side if b[1] == t[1]), None)
        elif t[1] in (0, H - 1):
            land = next((b for b in side if b[0] == t[0]), None)
        else:
            land = None
        if land is None or side[land]:
            keep.append(t)
    return keep if keep and len(keep) < len(tiles) else None


def place_from(game, area_key, kit=None):
    """A place in parts' one-way reach (journal_parts.json "from", 11-29): {"floor,x,y": [[floor, x, y, area], ...]} - from
    each way in, the ways out you can walk to with the HMs you carry (ledges drop you into pockets). None: not in the table."""
    kit = _kit(game) if kit is None else kit
    if place_groups(game, area_key, kit) is None:
        return None
    entry = _season_entry(game, _GROUPS["table"].get(area_key)) or {}
    held = ",".join(sorted(h for h in entry.get("hms") or [] if h in kit))
    got = (entry.get("from") or {}).get(held)
    ways = entry.get("ways")
    if got is None or ways is None:
        return got
    key = (id(entry), held)   # (12-11: the table keeps each place's ways out once, "ways", and each reach as their numbers -
    if key not in _FROMX:      #  97 MB down to 14, GitHub's 100 MB limit; read back here once)
        _FROMX[key] = {k: [ways[i] for i in idx] for k, idx in got.items()}
    return _FROMX[key]


_FROMX = {}   # (place_from's reach, read back from the table's numbers: kept, the table doesn't change)


def step_ways(game, area_key, step, floor=None):
    """A Journal way-point in a place in parts: the ways out of the place (frozenset of (floor, x, y)) you can walk to from
    it, with the HMs you carry (journal_parts.json "steps", 12-11). The marker coming into the goal place picks a way in that
    lands where these can be walked to - before you've been in (Hoenn's Route 131: Route 130's top sea lands by Wallace, its
    bottom one in a pocket). floor: the step's floor as the place numbers it (a room's). None: not told."""
    if not step or not isinstance(step.get("at"), (list, tuple)) or place_groups(game, area_key) is None:
        return None
    entry = _season_entry(game, _GROUPS["table"].get(area_key)) or {}
    kit = _kit(game)
    held = sorted(h for h in entry.get("hms") or [] if h in kit)
    fl = step.get("floor", 0) if floor is None else floor
    if not isinstance(fl, int):
        return None
    ways = ((entry.get("steps") or {}).get(",".join(held)) or {}).get("%d,%d,%d" % (fl, *step["at"]))
    return frozenset(tuple(w) for w in ways) if ways else None


def _landing(game, here, tile, hop, kit=None):
    """Where here's ground-floor way out at tile lands in hop (a place in parts): hop's way back to here nearest the
    landing, as (floor, x, y, part index), as good_ways tells the landing. None: can't be told."""
    groups = place_groups(game, hop, kit)
    if not groups:
        return None
    from src.states.overworld.walk_town import story_map
    m = story_map(game, here)
    if not isinstance(m, dict):
        return None
    plan = (m.get("floors") or [m])[0]
    art = plan.get("art") or m.get("art") or []
    H, W = len(art), len(art[0]) if art else 0
    side = {(e[1], e[2]): (e[0], e[1], e[2], gi) for gi, grp in enumerate(groups) for e in grp if e[3] == here and e[0] == 0}
    if not side:
        return None
    to = (m.get("edge_to") or {}).get(f"{tile[0]},{tile[1]}")
    if to:
        land = min(side, key=lambda b: abs(b[0] - to[0]) + abs(b[1] - to[1]))
    elif tile[0] in (0, W - 1):
        land = next((b for b in side if b[1] == tile[1]), None)
    elif tile[1] in (0, H - 1):
        land = next((b for b in side if b[0] == tile[0]), None)
    else:
        land = None
    return None if land is None else side[land]


def landing_part(game, here, tile, hop):
    """Which part of hop (a place in parts) you land in by here's ground-floor way out at tile: its index in
    place_groups(hop). None: hop isn't in parts, or the landing can't be told."""
    got = _landing(game, here, tile, hop)
    return None if got is None else got[3]


def part_trip(game, here, tile, hop, goal, limit=40, goal_tiles=None):
    """How many places it is from where here's way out at tile lands in hop, to goal, going part by part through places
    in parts (11-29, past Twist Mountain: its floors are pockets, and two ways out of the middle floor's bottom pocket
    both go to Twist Mountain - one back to where you came in, one on round to the far side; place by place they look
    the same). Where the table has a place's one-way reach, from the way in you landed by (going back south, a ledge
    drops you into a pocket whose only way out is back up). None: the landing can't be told; inf: no way on from it.
    (goal_tiles: a part of goal, by its own ways out (floor, x, y) - the trip ends only on coming into goal where those can
    be walked to: back round into the part of a place a way-point is in; Hisui's Diamond Settlement 12-03.)"""

    # (12-03, Hisui froze on Aspiration Hill: its cut maps have a "from" entry for every edge tile, so each tile was a state
    #  of its own - thousands, each reading the Bag again - and the marker asks for every way out, every frame. Now: the
    #  HMs worked out once; a way in is told by where it reaches (tiles reaching the same ways are one state); the ways
    #  out of a state go by place and landing part, not tile by tile; and a trip, once worked out, is kept.)
    kit = _kit(game)
    flags = game.story_manager.story_flags or {}
    gt = frozenset(goal_tiles) if goal_tiles else None
    key = (here, tile, hop, goal, limit, kit, len(flags), gt)
    if key in _TRIPS:
        return _TRIPS[key]
    pg, pf = {}, {}

    def PG(n):
        if n not in pg:
            pg[n] = place_groups(game, n, kit)
        return pg[n]

    def PF(n):
        if n not in pf:
            pf[n] = place_from(game, n, kit) if PG(n) else None
        return pf[n]

    def LAND(frm_area, t, n):
        k = (frm_area, t, n, kit)
        if k not in _LANDS:
            _LANDS[k] = _landing(game, frm_area, t, n, kit)
        return _LANDS[k]

    lifts = {}

    def LIFTS(n):
        """Where a place's people take you (not its map's own ways out): its lifts, as they stand now."""
        if n not in lifts:
            own = map_ways(game, n) or set()
            people = str(game.story_manager.area_region(n)).upper() in PEOPLE_LINKS
            lifts[n] = [t for t in neighbours(game, n, True) if t not in own] if people else []
        return lifts[n]

    def SIG(n, at):
        """The number of what a way in at (floor, x, y) reaches in n (ways in reaching the same ways out: one state)."""
        k = (n, kit)
        if k not in _SIGS:
            ids, by = {}, {}
            for fk, reach in (PF(n) or {}).items():
                _rest()
                ids[fk] = by.setdefault(tuple(tuple(e) for e in reach), len(by))
            _SIGS[k] = (ids, {i: [list(r) for r in rs] for rs, i in by.items()})
        return _SIGS[k][0].get("%d,%d,%d" % tuple(at))

    def node(frm_area, t, n):
        """The states you can be in, in n, come in from frm_area by its way out at t."""
        if not PG(n) or (PF(n) is None and not (gt and str(game.story_manager.area_region(n)).upper() in MAP_LINKS)):   # (an entry built before its one-way reach, 11-29: as one place - its old groups
            return [(n, None)]              #  miss ledges; Sinnoh's Route 213. Paldea's are whole parts, no "from" on
            #                                  purpose: read when the goal's way-point is off its place's main part - Raikou's
            #                                  corner of West Province (Area One), 12-12)
        got = LAND(frm_area, t, n) if t else None
        if got is not None:
            if PF(n):
                return [(n, ("x", SIG(n, got[:3])))]   # (by what it reaches, not by its tile)
            return [(n, ("p", got[3]))]
        return [(n, ("p", i)) for i, grp in enumerate(PG(n)) if any(e[3] == frm_area for e in grp)] or [(n, None)]

    def outs(area, at):
        """A state's next states (the ways out of it, each landing told; an edge's many tiles landing in the same state
        count once). Kept: the table doesn't change."""
        k = (area, kit, at)
        if k in _OUTS:
            return _OUTS[k]
        ways = (_SIGS[(area, kit)][1].get(at[1], []) if at[0] == "x" else PG(area)[at[1]])
        got, seen = [], set()
        for e in ways:
            _rest()
            for st in node(area, (e[1], e[2]) if e[0] == 0 else None, e[3]):
                if st not in seen:
                    seen.add(st)
                    got.append(st)
        _OUTS[k] = got
        return got
    def arrived(area, at):
        """In goal, in the part goal_tiles are in (a state that can't be told: taken as there)."""
        if not at:
            return True
        ways = _SIGS[(area, kit)][1].get(at[1], []) if at[0] == "x" else PG(area)[at[1]]
        left = gt - {(e[0], e[1], e[2]) for e in ways}
        if len(left) == 1 and ways and at[0] == "x" and SIG(area, next(iter(left))) == at[1]:   # (a way in's reach leaves
            return True   # itself out: a two-tile lane's own way in - Decolore's Route 24, the lookout; 12-21)
        return not left   # (all of them: what reaches the way-point reaches all it reaches - a
        #  way out two parts both touch tells neither: Area Zero's Lower Field, Station 3's corner and the pocket beside it; 12-13)
    start = node(here, tile, hop)
    skey = (tuple(start), goal, limit, kit, len(flags), gt)   # (tiles landing in the same state: one search)
    if start == [(hop, None)] and PG(hop):
        out = None
    elif skey in _TRIPS:
        out = _TRIPS[skey]
    else:
        out = float("inf")   # (no way on from that landing: a dead end, told apart from None - can't be told)
        prev, q = {s: 0 for s in start}, deque(start)
        while q:
            _rest()
            cur = q.popleft()
            area, at = cur
            if area == goal and (gt is None or arrived(area, at)):
                out = prev[cur]
                break
            if prev[cur] >= limit:
                continue
            if len(prev) > 20000:   # (a guard: a table this search can't finish quickly - told as "can't be told")
                out = None
                break
            nexts = outs(area, at) if at else [st for n in neighbours(game, area, True) for st in node(area, None, n)]
            if at:   # (a place in parts' lifts - a camp guard's "Back to Jubilife", Volo's hideout: one step on from any part of
                nexts = nexts + [st for n in LIFTS(area) for st in node(area, None, n)]   # it; Hisui 12-03, Moonview's guard)
            for s in nexts:
                if s not in prev:
                    prev[s] = prev[cur] + 1
                    q.append(s)
    if len(_TRIPS) > 4000:
        _TRIPS.clear()
    _TRIPS[key] = _TRIPS[skey] = out
    return out


_TRIPS = {}   # (part_trip's answers, kept while the flags and the HMs you carry stand: the marker asks every frame)
_LANDS, _SIGS, _OUTS = {}, {}, {}   # (part_trip's table work, kept for good: landings, reach numbers, a state's ways out)


def map_parts(game, area_key):
    """A walked place made of rooms that don't all join up (the Underground Path: one tunnel north-south, another
    east-west): [the areas each joined-up group of its rooms leads to, ...]. None: one group, or no walked map."""
    if map_ways(game, area_key) is None:
        return None
    groups = place_groups(game, area_key)   # (a place in parts by its own floors and seas: the table, 11-24)
    if groups:
        if id(groups) not in _PARTSETS:   # (kept: the table's groups don't change; Paldea's long edges, 12-12)
            _PARTSETS[id(groups)] = [{e[3] for e in grp} for grp in groups]
        return _PARTSETS[id(groups)]
    from src.states.overworld.walk_town import story_map
    m = story_map(game, area_key)
    key = (id(m), area_key)
    if key not in _PARTS:
        rooms = m.get("rooms") or {}
        group = {None: None}
        group.update({n: n for n in rooms})

        def find(a):
            while group[a] != a:
                a = group[a]
            return a

        def join(a, b):
            if a in group and b in group:
                group[find(a)] = find(b)
        out = None
        if rooms and not m.get("floors"):
            for door, room in (m.get("inside") or {}).items():
                join(None, room)
            for name, part in [(None, m)] + list(rooms.items()):
                for tg in list((part.get("exits") or {}).values()) + [v[0] for v in (part.get("links") or {}).values() if isinstance(v, list) and v and isinstance(v[0], str)]:
                    tg = str(tg)
                    if tg.startswith("OUT:"):
                        join(name, None)
                    elif tg.startswith("ROOM:"):
                        join(name, None if tg[5:] == "MAIN" else tg[5:])
                    elif tg in rooms:
                        join(name, tg)
            sets = {}
            for name, part in [(None, m)] + list(rooms.items()):
                for tg in (part.get("exits") or {}).values():
                    if isinstance(tg, str) and not tg.startswith(("OUT:", "ROOM:")):
                        sets.setdefault(find(name), set()).add(tg)
            if len(sets) > 1:
                out = list(sets.values())
        _PARTS[key] = out
    return _PARTS[key]


_TRACKED = {}   # (12-18, "cut pauses": the answer kept for the frame - asked 3-4 times a frame, 5-10 ms each)


def tracked_mission(game):
    """The Journal mission being guided to: the one the player picked, else the first active
    story mission (None when there's nothing to do)."""
    story = game.story_manager
    try:
        fl = story.story_flags
        key = (think._BEGUN, id(story), len(fl), sum(1 for v in fl.values() if v), getattr(story, "tracked_mission", None),
               str(story.current_area_key), str(story.get_current_region()), len(story.inventory or ()),
               sum(len(b) for b in story.badges.values()))   # (12-21: a badge won moves the story on too)
    except Exception:
        key = None
    if key is not None and _TRACKED.get("key") == key:
        return _TRACKED["m"]
    m = _tracked(game)
    if key is not None:
        _TRACKED["key"], _TRACKED["m"] = key, m
    return m


def _tracked(game):
    story = game.story_manager
    try:
        active = [m for m in story.get_all_journal_entries() if m.get("status") == "ACTIVE"]
    except Exception:
        return None
    picked = getattr(story, "tracked_mission", None)
    if picked == "off":
        return None
    for m in active:
        if m.get("id") == picked:
            return m
    main = [m for m in active if str(m.get("type", "")).upper() == "MAIN"]
    return (main or [None])[0]


def goal_area(game):
    m = tracked_mission(game)
    return mission_target(game, m) if m else None


def _event_flags(event):
    """Every flag a story event (src/world/story_events.py, or an EVENT button's own) can set."""
    if not isinstance(event, dict):
        return set()
    out = {event.get("flag"), (event.get("battle") or {}).get("victory_flag")}
    for stage in event.get("stages") or []:
        out |= _event_flags(stage)
    return out - {None}


def _plain(text):
    return str(text or "").lower().replace("é", "e").replace("{", "").replace("}", "")


def _named_in_mission(game, mission, area_key, item):
    """A town's building or person the mission names (Jordan, 11-02: "guide them directly to the
    building"): a button in the mission's own area whose words are in its title or text ("Fighting
    Dojo", "Copycat", "Bill's House"). Gyms, healing and shops go by their own rules."""
    if item.get("action") in ("GYM", "HEAL", "SHOP", "EXIT", "ZONE", "CATCH", "BATTLE", "FISH"):
        return False
    label = _plain(item.get("text"))
    for word in ("visit ", "talk to ", "go to ", "enter "):
        label = label[len(word):] if label.startswith(word) else label
    if len(label) < 4 or mission_target(game, mission) != area_key:
        return False
    text = _plain(" ".join(str(mission.get(k) or "") for k in ("title", "text", "description", "desc")))
    return bool(re.search(r"\b" + re.escape(label) + r"\b", text))


# People whose talk sets a story flag in the game's own code, not in their story event (11-29, the AI playtest: Oak with
# the Parcel, town_story's professor_oak branch, gives the Pokedex - his button wasn't lit gold as the next step).
TALK_SETS = {"professor_oak": {"received_pokedex_kanto"}}


def advances_goal(game, area_key, item, mission=None):
    """True when using this menu button is what the tracked Journal mission needs (Jordan, 11-01): a
    trainer here whose win sets its flag, a story event or legendary that sets it, or the Gym of a
    badge mission. The button is then shown in gold. (mission: the tracked one, when the caller has it.)"""
    mission = mission or tracked_mission(game)
    if not mission:
        return False
    story = game.story_manager
    flags = story.mission_flags(mission)
    left = [f for f in flags if not story.story_flags.get(f)]  # (a list: the ones not done yet)
    need = left[0] if len(left) == 1 else (set(left) or None)
    action = item.get("action")
    area = game.loader.area_data.get("STORY_PROGRESSION", {}).get(area_key, {})
    if action == "GYM":
        return bool(mission.get("completed_badge") or str(need or "").startswith("badge_"))             and mission_target(game, mission) == area_key
    if action == "LEAGUE":  # (an Elite Four member in their own room: the next one to battle, while the mission is the League's)
        i = int(item.get("index", 0))
        won = lambda n: bool(story.story_flags.get(f"league_won_{area_key}_{n}"))
        return mission_target(game, mission) == area_key and not won(i + 1) and all(won(n) for n in range(1, i + 1))
    if action in ("NPC", "EVENT") and item.get("target"):   # (11-24, Hoenn: someone whose talk waits on a step not done yet is
        from src.world import story_events               # not the next step, though the mission names them: Mr. Stone
        _ev = story_events.get(item.get("target")) or {}   # before the Devon Parts are back; unless what the talk sets
        req = _ev.get("requires") or []                    # when it can't go on is what the mission waits for)
        if any(not story.story_flags.get(f) for f in (req if isinstance(req, list) else [req])) \
                and not (need and _ev.get("fail_flag") and _needs(need, _ev["fail_flag"])):
            return False
    if _named_in_mission(game, mission, area_key, item):
        return True  # the building or person the mission names, in its town (the Fighting Dojo)
    if not need:
        return False
    if action == "TRAINER":
        done = story.defeated_trainers.get(area_key, set())
        return any(_needs(need, t.get("victory_flag")) for i, t in enumerate(area.get("trainer_pool") or [])
                   if i not in done)
    if action == "BOSS":
        boss = item.get("boss") or area.get("area_boss") or {}
        return _needs(need, boss.get("victory_flag", f"{area_key}_boss_defeated"))
    if action in ("NPC", "EVENT"):
        from src.world import story_events
        got = _event_flags(item.get("event")) | _event_flags(story_events.get(item.get("target"))) | TALK_SETS.get(item.get("target"), set())
        return bool(got & need) if isinstance(need, set) else need in got
    return False


def _needs(need, flag):
    """Is flag what the mission needs (need: a flag, or the set of a mission's flags not done yet)?"""
    return flag in need if isinstance(need, set) else flag == need


def _ok(story, cond, area=None):
    """A rough menu-condition check without a town/route screen: flags, items and badges.
    Things only a screen can judge (rounds played, balls left) count as open. (area: the place whose button it is, for
    the conditions that mean "this route's": its Pokemon in the way, its trainers.)"""
    if not cond:
        return True
    if isinstance(cond, (list, tuple)):
        return all(_ok(story, c, area) for c in cond)
    if isinstance(cond, dict):
        return any(_ok(story, c, area) for c in cond.get("any", [])) if "any" in cond else True
    c = str(cond)
    if c.startswith("not:"):
        return not _ok(story, c[4:], area)
    if c in ("can_exit", "can_battle", "has_balls", "has_trainers", "can_fish"):
        return True
    if c.startswith("here:"):   # (a way-point only while you're in that place - "here:HYPERSPACE_LUMIOSE_*": any of them; 12-15)
        at = str(story.current_area_key or "")
        return at.startswith(c[5:-1]) if c.endswith("*") else at == c[5:]
    if c.startswith("num:"):   # (a flag that keeps a count or a list - "num:gl_bike_up:3", "num:gl_spar.five:1" - is at least that; 12-15)
        v, (path, n) = story.story_flags, c[4:].rsplit(":", 1)
        for k in path.split("."):
            v = v.get(k) if isinstance(v, dict) else None
        return (v if isinstance(v, (int, float)) else len(v) if isinstance(v, (dict, list, tuple, set, str)) else 0) >= int(n)
    if c.startswith("in:"):   # (a flag that keeps a list has this in it - "in:xy_opower.have:exp"; J14 12-15)
        v, (path, what) = story.story_flags, c[3:].rsplit(":", 1)
        for k in path.split("."):
            v = v.get(k) if isinstance(v, dict) else None
        return isinstance(v, (dict, list, tuple, set)) and what in v
    if c == "boss_defeated" and area:  # (the route's own Pokemon asleep across the way: Route 12's Snorlax)
        return bool(story.story_flags.get(f"{area}_boss_defeated"))
    if c == "no_trainers" and area:  # (every trainer of the route beaten: Nugget Bridge)
        pool = (story.game.loader.area_data.get("STORY_PROGRESSION", {}).get(area) or {}).get("trainer_pool") or []
        return len(story.defeated_trainers.get(area, ())) >= len(pool)
    if c.startswith("has_item:"):
        return story.inventory.get(c[9:], 0) > 0
    if ":" in c and hasattr(story, "special_condition"):   # (the screens' own "kind:arg" conditions: Black 2 / White 2
        try:                                                  #  ("unova_version:WHITE_2"), "world:<module>:<arg>"... - a step's
            got = story.special_condition(c)                  #  when / done can name a version; Unova's card, 11-24)
        except Exception:
            got = None
        if got is not None:
            return bool(got)
    if c.startswith("has_") and c.endswith("_badge"):
        return story.has_badge(c[4:-6])
    if c.startswith("has_") and story.inventory.get(c[4:].upper(), 0) > 0:
        return True
    return bool(story.story_flags.get(c, False))


def _flag_ok(story, fc):
    """An option's "flag_condition" ("flag" or "not flag"), as the town screens read it."""
    parts = str(fc or "").split()
    if len(parts) == 2 and parts[0] == "not":
        return not story.story_flags.get(parts[1])
    return not parts or bool(story.story_flags.get(parts[0]))


def leads_to(game, area_key, opt):
    """The area a town or route button takes you to, or None: a way out, or a building that is an area
    of its own (Celadon's Game Corner, with the Rocket Hideout under it)."""
    if opt.get("action") in ("TRAVEL", "EXIT") or (opt.get("target_area") and not opt.get("action")):
        return opt.get("target_area") or opt.get("target")
    if opt.get("leads_to"):   # (someone at a door who takes you in after a battle: the Radio Tower's guard in the takeover, 11-22)
        return opt["leads_to"]
    if opt.get("action") == "GAMECORNER":
        key = area_key.replace("_CITY", "").replace("_TOWN", "") + "_GAME_CORNER"
        return key if key in game.loader.area_data.get("STORY_PROGRESSION", {}) else None
    return None


def travel_targets(game, ev, area_key=None, open_only=True):
    """Where a person's event takes you: its "travel", and each of its "travel_choices" ([{"text", "to", "requires"}] -
    a pick of places: Volo's lakes, Hisui 12-03) you may take now (open_only: its "requires", as common.py checks)."""
    if not isinstance(ev, dict):
        return []
    out = [ev["travel"]] if isinstance(ev.get("travel"), str) else []
    if ev.get("world") == "blueberry_story" and ev.get("fly"):   # (the flight between the academies: Cyrano, Blueberry's desk; 12-12)
        from src.world.blueberry_story import DEST
        out += [DEST[ev["fly"]]] if ev["fly"] in DEST else []
    if ev.get("world") == "kalos_story" and ev.get("wild_zone") is not None:   # (Lumiose's Wild Zone gates: the zone open now -
        from src.world import kalos_wild_zones as _wz                           #  a mission's own zone is held open; 12-15)
        _n = _wz.today(game.story_manager, int(ev["wild_zone"]))
        out += [_wz.area(_n)] if _n else []
    if _GOAL_NOW.get("boats"):   # (Kiloude City's train: a cab's rows, [name, area, x, y])
        out += [c[1] for c in ev.get("cab") or [] if c[1] not in out]
    for c in ev.get("travel_choices") or []:
        if isinstance(c, dict) and isinstance(c.get("to"), str) and c["to"] not in out \
                and (not open_only or _ok(game.story_manager, c.get("requires"), area_key)):
            out.append(c["to"])
    return out


def neighbours(game, area_key, open_only=True, came=None):
    """Areas you can go to from area_key (town travel / explore travel / route exits). (came: the area you came in
    from, when the place is rooms that don't all join up: only where that part of it leads.)"""
    parts = map_parts(game, area_key) if came else None
    if parts:
        mine = [p for p in parts if came in p]
        if mine:   # (every part a way in from there opens into: Mt. Coronet has two from Route 207)
            joined = set().union(*mine)
            own = map_ways(game, area_key) or set()   # (and its lifts, from any part: a camp guard's "Back to Jubilife"
            return [n for n in neighbours(game, area_key, open_only) if n in joined or n not in own]   # - Hisui 12-03, Moonview)
    story = game.story_manager
    area = game.loader.area_data.get("STORY_PROGRESSION", {}).get(area_key, {})
    ways = map_ways(game, area_key)  # (a walked map: only where its own ways out and doors lead, not the menu's jumps)
    out = []
    own_links = ways is not None and str(story.area_region(area_key)).upper() in MAP_LINKS
    for opt in [] if own_links else (area.get("travel_options") or []):
        if opt.get("target_area") and (ways is None or opt["target_area"] in ways or opt.get("door")) \
                and (not open_only or (_ok(story, opt.get("condition"), area_key) and _flag_ok(story, opt.get("flag_condition"))
                                       and (ways is None or not opt.get("item_condition") or story.inventory.get(opt["item_condition"], 0) > 0
                                            or __import__("src.world.hms", fromlist=["field"]).field(story, opt["item_condition"])))):   # (a ride doing an HM's job: Orange's Lapras, 12-13)
            out.append(opt["target_area"])
    for opt in [] if own_links else (area.get("explore_options") or []) + (area.get("route_menu") or []):
        target = leads_to(game, area_key, opt)
        if target and (ways is None or target in ways or opt.get("door") or opt.get("action") == "GAMECORNER") \
                and (not open_only or (_ok(story, opt.get("condition"), area_key) and _flag_ok(story, opt.get("flag_condition")))):
            out.append(target)
        elif _GOAL_NOW.get("boats") and (not open_only or _ok(story, opt.get("condition"), area_key)):   # (the S.S. Tidal's sailor)
            out += [t for t in travel_targets(game, opt.get("event"), area_key) if t not in out]
    if ways is not None and (_GOAL_NOW.get("boats") or str(story.area_region(area_key)).upper() in PEOPLE_LINKS):
        # (a walked map's people who take you somewhere - Virbank's ship to Castelia, Black 2: "travel" in their event - as
        #  ways on, when they show; 11-25, the Journal led nowhere from Aspertia after the title)
        try:
            from src.states.overworld.walk_town import story_map
            sm = story_map(game, area_key) or {}
        except Exception:
            sm = {}
        prog = game.loader.area_data.get("STORY_PROGRESSION", {})
        _past = lambda k: str(k).startswith("PAST_")   # (11-29: a ride between today and two years ago - the C-Gear trainer in
        _g = _GOAL_NOW.get("goal")                       #  past Icirrus's Center - isn't a way while the goal is in the era
        for part in [sm] + list((sm.get("rooms") or {}).values()):   #  you're in: the marker sent you home and back)
            _rest()
            for who in (part.get("people") or []) if isinstance(part, dict) else []:
                for o in (who if isinstance(who, list) else [who]):
                    _ev = (o.get("event") or {}) if isinstance(o, dict) else {}
                    for t in travel_targets(game, _ev, area_key, open_only):   # (a lift, or a pick of places: Volo's lakes)
                        if _g and _past(t) != _past(area_key) and _past(_g) == _past(area_key):
                            continue
                        if isinstance(t, str) and t in prog and t != area_key and t not in out                             and (not open_only or _ok(story, o.get("condition"), area_key)):
                            out.append(t)
    if ways and (own_links or not (area.get("travel_options") or area.get("explore_options") or area.get("route_menu"))):
        # (a walked place with no menu links at all - Unova's later routes: Route 11-13, the Marine Tube, Victory Road -
        #  is joined by its map's own ways out, less any its map gates shut ("gated_exits": {area: [conditions]}); 11-25)
        try:
            from src.states.overworld.walk_town import story_map
            gates = (story_map(game, area_key) or {}).get("gated_exits") or {}
        except Exception:
            gates = {}
        for t in sorted(ways):
            if t not in out and t in game.loader.area_data.get("STORY_PROGRESSION", {}) and (not open_only or _ok(story, gates.get(t))):
                out.append(t)
    return out


def _avoided(game, mission=None):
    """Areas the tracked mission's way must not pass through (its "avoid": [area, ...] or [[area, till-condition], ...]):
    a road the map blocks though its links look open (Route 12's Snorlax before the Poke Flute)."""
    mission = mission or tracked_mission(game)
    out = set()
    for a in (mission or {}).get("avoid") or []:
        if isinstance(a, (list, tuple)):
            if not _ok(game.story_manager, a[1]):
                out.add(a[0])
        else:
            out.add(a)
    return out


def _rest():
    """A pause in a long search (src/world/think.py), the goal it's looking for kept for it meanwhile."""
    if not think.due():
        return
    mine = dict(_GOAL_NOW)
    _GOAL_NOW.pop("boats", None)
    try:
        think.tick()
    finally:
        _GOAL_NOW.clear()
        _GOAL_NOW.update(mine)


_GOAL_NOW = {}   # (the goal path_to is looking for, read by neighbours: see its era rule)


def path_to(game, start, goal, avoid=None, came=None):
    """Shortest list of areas from start to goal (both included), or None. (avoid: areas not to pass through, the
    tracked mission's own by default; ignored if there is no other way.)"""
    path = _path_to(game, start, goal, avoid, came)
    if path is None and map_ways(game, goal) is not None and not _GOAL_NOW.get("boats"):
        _GOAL_NOW["boats"] = True   # (no road at all: the people who take you there count too - Hoenn's ferry to the Battle
        try:                        #  Frontier, Kalos's train to Kiloude City: their pages had no marker; J14 12-15)
            path = _path_to(game, start, goal, avoid, came)
        finally:
            _GOAL_NOW.pop("boats", None)
    return path


def _path_to(game, start, goal, avoid=None, came=None):
    _GOAL_NOW["goal"] = goal
    avoid = _avoided(game) if avoid is None else set(avoid)
    _rest()
    avoid -= {start, goal}
    for parts in (True, False):   # (places in parts: their own parts first; with no way at all that way, as one place -
     for skip in ((avoid, set()) if avoid else (set(),)):   #  a door the table, made from a new game, saw shut; 11-24)
        for open_only in (True, False):  # the way you can take now, else any way
            first = (start, came if parts and came and map_parts(game, start) else None)   # (an area, and the one you came into it from)
            prev, q = {first: None}, deque([first])
            while q:
                _rest()
                cur = q.popleft()
                if cur[0] == goal:
                    path = []
                    while cur is not None:
                        path.append(cur[0])
                        cur = prev[cur]
                    return path[::-1]
                for n in neighbours(game, cur[0], open_only, cur[1]):
                    state = (n, cur[0] if parts and map_parts(game, n) else None)
                    if state not in prev and n not in skip:
                        prev[state] = cur
                        q.append(state)
    return None


def next_hop(game, here=None):
    """The next area toward the goal from here, or None (no goal, already there, no way)."""
    here = here or game.story_manager.current_area_key
    goal = goal_area(game)
    if not goal or goal == here:
        return None
    think.tick()   # (12-18: a long look as you walk takes its turns here too - src/world/think.py)
    path = path_to(game, here, goal, came=getattr(game.story_manager, "last_area_key", None))
    return path[1] if path and len(path) > 1 else None


_CACHE = {}


def cached(game, what):
    """hud_lines / next_hop, worked out at most every 2 s (screens draw every frame)."""
    import pygame
    key = (game.story_manager.current_area_key, getattr(game.story_manager, "tracked_mission", None),
           pygame.time.get_ticks() // 2000, len(game.story_manager.story_flags))   # (and at once when a flag is set: a mission's last step done mid-cave, 11-22)
    hit = _CACHE.get(what)
    if not hit or hit[0] != key:
        hit = _CACHE[what] = (key, hud_lines(game) if what == "hud" else next_hop(game))
    return hit[1]


def map_hop(game, targets):
    """Of the ways out a walked map has (their area keys), the one to take toward the goal: the
    next hop if it's one of them, else the one with the shortest trip from there (a town's menu can
    jump further than its map: Pallet's TRAVEL goes to Viridian, its map only to Route 1)."""
    targets = set(t for t in targets if t)
    hop = cached(game, "hop")
    if not hop or hop in targets:
        return hop
    goal = goal_area(game)
    here = game.story_manager.current_area_key
    story = game.story_manager
    key = ("map_hop", here, goal, frozenset(targets), len(story.story_flags), sum(1 for v in story.inventory.values() if v),
           sum(len(b) for b in story.badges.values()), (tracked_mission(game) or {}).get("id"))
    if key not in _CACHE:
        best = None
        for t in sorted(targets):
            path = [t] if t == goal else path_to(game, t, goal, came=here)
            if path and here not in path and (best is None or len(path) < best[0]):
                best = (len(path), t)
        _CACHE[key] = best and best[1]
    return _CACHE[key]


def hud_lines(game):
    """'GOAL: Rustboro City' and 'NEXT: Route 104' for the town / route HUD (empty if none)."""
    goal = goal_area(game)
    if not goal:
        return []
    prog = game.loader.area_data.get("STORY_PROGRESSION", {})
    name = lambda k: prog.get(k, {}).get("route_name") or k.replace("_", " ").title()
    if goal == game.story_manager.current_area_key:
        return [f"GOAL: {name(goal)} (you're here!)"]
    hop = next_hop(game)
    return [f"GOAL: {name(goal)}"] + ([f"NEXT: {name(hop)}"] if hop else [])
