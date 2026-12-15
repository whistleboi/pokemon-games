"""ORAS's own scenes as our maps' scenes (12-14, Hoenn gap G10; Jordan 12-13: "all scenes using the games files. the only
changes would be 2d sprites instead of 3d models for characters and pokemon").

hoenn_oras_scenes.json is what kanto_handoff/hoenn_rom_tools/h_g10_scenes.py reads out of Omega Ruby: each zone's people
(model, tile), triggers, warps, and each of its scripts as steps (who moves where, who turns, the "!", who appears and
goes, where the camera looks, the cries, the waits, which of the zone's lines is said; ORAS's own words are not kept).
cast(...) turns one script into a scene's "cast" (src/dungeon/npc.py): the same people doing the same things, on our map,
drawn with our 2D walking sheets, saying our own words.

Where things stand: ORAS's towns are a little bigger than Emerald's, so a zone's tiles are fitted to our map's tiles by
its doors - fit(pairs): each axis a straight line through (ORAS door, our door) pairs (Littleroot: its three doors give
x * 0.75, y * 0.67). A step's tile is rounded onto ours.

    cast(zone, script, fit, who, words, pick=None)
      zone    the zone's number (str or int) in hoenn_oras_scenes.json
      script  the script's number
      fit     fit([(oras x, y), (our x, y)], ...) for the zone
      who     {ORAS person number: our walking sheet ("b2_mom.png"), or "person:<an option's text>" someone of the map};
              anyone not in it is drawn by their model: looks() (hoenn_oras_looks.json, G10 part 2)
      words   {ORAS line number: [our lines]}: what is said there (a line with no words here is left out)
      pick    {"gender": 0 / 1, "<label>": True ...}: which way a branch goes (else straight on: an "if" not taken, a
              switch's first case); our player's house is always Littleroot's west one, as a boy's is in ORAS
      start   {ORAS person: our tile}: where they come on, when ours is not where ORAS puts them (out of our own door)
Steps not played on our maps: flags and vars (the scene's own "flag" stands for them), the camera's height and angle (the
view moves to the tile it looks at), ORAS's music and sounds (the scene's "music" is ours). A fade is the cast's "fade":
the view goes dark and comes back, the step happening at the darkest.

hoenn_oras_looks.json (kanto_handoff/hoenn_rom_tools/h_g10_looks.py): ORAS model number -> our sheet. Its people carry a
model and no name; Emerald's carry a graphics id (our em_<n>.png). Trainers by name (a trainer's script is 3000 + its
number; Emerald's trainer of that name has the sheet), Pokemon by the cry in their script ("mon:<species>"), people of a
town paired by its doors with Emerald's map, and the story's cast from their own lines (Mom, Birch, Steven, Wally, the
Elite Four, Leaders, the admins, Zinnia). Models with no sure sign are left out: give them in "who".

hoenn_oras_places.json (h_g10_places.py, G10 part 3): every ORAS zone with where it is on our maps - "ours" (["KEY"],
["KEY:room"], ["KEY#floor"]) or, by its name alone, "town"; "doors" ([[ORAS x, y], [our x, y]]...) when the doors fitted
(zone_fit(zone) makes the fit); "sure" false for a guess; "scenes": its scripts that do more than talk. places_of(key)
lists the zones of one of our places (G11 works through them).
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
YOU = 255
WAY = {"n": "u", "s": "d", "w": "l", "e": "r", "nw": "u", "ne": "u", "sw": "d", "se": "d"}
STEP = {"n": (0, -1), "s": (0, 1), "w": (-1, 0), "e": (1, 0), "nw": (-1, -1), "ne": (1, -1), "sw": (-1, 1), "se": (1, 1)}
FRAMES_A_BEAT = 8          # (an ORAS "pause" step: about 8 frames)

_DATA = None


def data():
    global _DATA
    if _DATA is None:
        with open(os.path.join(HERE, "hoenn_oras_scenes.json"), encoding="utf-8") as f:
            _DATA = json.load(f)
    return _DATA


_LOOKS = None


def looks():
    """{ORAS model number (str): our sheet}."""
    global _LOOKS
    if _LOOKS is None:
        with open(os.path.join(HERE, "hoenn_oras_looks.json"), encoding="utf-8") as f:
            _LOOKS = json.load(f)
    return _LOOKS


_PLACES = None


def places():
    """[{zone, emerald, ours, town?, doors?, sure, how, scenes}] (hoenn_oras_places.json)."""
    global _PLACES
    if _PLACES is None:
        with open(os.path.join(HERE, "hoenn_oras_places.json"), encoding="utf-8") as f:
            _PLACES = json.load(f)
    return _PLACES


def places_of(key):
    """The ORAS zones on one of our places ("LITTLEROOT_TOWN", "LITTLEROOT_TOWN:home", or a whole town with its rooms)."""
    return [p for p in places() if key in p["ours"] or any(o.split(":")[0].split("#")[0] == key for o in p["ours"])
            or p.get("town") == key]


def zone_fit(zone):
    """The fit of a zone's tiles onto ours by its doors (None when the doors gave none)."""
    p = next((p for p in places() if p["zone"] == int(zone)), None)
    return fit([tuple(map(tuple, d)) for d in p["doors"]]) if p and p.get("doors") else None


STAGES = os.path.join(HERE, "..", "..", "..", "assets", "3d", "hoenn_scenes")


def stage(name, pairs, **more):
    """A scene's "stage3d" (src/world/oras_stage.py, 12-14 - Jordan: "everything always 3d with 2d sprites"): Omega
    Ruby's own map of the place (assets/3d/hoenn_scenes/<name>.npz, kanto_handoff/oras_map_tools/scene_stages.py) and
    the straight line on each axis from our tile to its stage tile, through pairs [((ORAS x, y), (our x, y)), ...] (the
    same pairs the scene's steps were fitted by). more: "cam" {"up", "back", "fov"}, "indoor", "sky", "ground"."""
    with open(os.path.join(STAGES, name + ".json"), encoding="utf-8") as f:
        ox, oy = json.load(f)["origin"]

    def line(us, them):
        n = len(us)
        mu, mt = sum(us) / n, sum(them) / n
        var = sum((u - mu) ** 2 for u in us)
        a = sum((u - mu) * (t - mt) for u, t in zip(us, them)) / var if var else 1.0
        return round(a, 4), round(mt - a * mu, 3)
    ax, bx = line([p[1][0] + 0.5 for p in pairs], [p[0][0] + 0.5 - ox for p in pairs])
    ay, by = line([p[1][1] + 0.5 for p in pairs], [p[0][1] + 0.5 - oy for p in pairs])
    return dict({"stage": name, "fit": [ax, bx, ay, by]}, **more)


def zone_pairs(zone):
    """The (ORAS, ours) door pairs a zone's tiles were fitted by (hoenn_oras_places.json), or []."""
    p = next((p for p in places() if p["zone"] == int(zone)), None)
    return [tuple(map(tuple, d)) for d in p["doors"]] if p and p.get("doors") else []


def fit(pairs):
    """Our tile from an ORAS tile: a straight line on each axis through the (ORAS, ours) pairs (least squares)."""
    def line(us, them):
        n = len(us)
        mu, mt = sum(us) / n, sum(them) / n
        var = sum((u - mu) ** 2 for u in us)
        a = sum((u - mu) * (t - mt) for u, t in zip(us, them)) / var if var else 1.0
        return a, mt - a * mu
    ax, bx = line([p[0][0] for p in pairs], [p[1][0] for p in pairs])
    ay, by = line([p[0][1] for p in pairs], [p[1][1] for p in pairs])
    return lambda xy: (int(round(ax * xy[0] + bx)), int(round(ay * xy[1] + by)))


def steps_of(zone, script, pick=None):
    """The script's steps, its branches followed: an "if" goes on (not taken) unless pick names its label; a switch takes
    pick's value for its test ("gender": 0) or its first case; a "goto" jumps; a "return" ends it."""
    st = data()[str(zone)]["scripts"][str(script)]
    pick = pick or {}
    at = {x["label"]: i for i, x in enumerate(st) if "label" in x}
    out, i, guard = [], 0, 0
    while i < len(st) and guard < 5000:
        guard += 1
        x = st[i]
        if "return" in x:
            break
        if "goto" in x:
            i = at.get(x["goto"], len(st))
            continue
        if "if" in x:
            i = at[x["to"]] if pick.get(x["to"]) else i + 1
            continue
        if "switch" in x:
            want = pick.get(x["switch"][0])
            to = next((lb for v, lb in x["cases"] if v == want), None) if want is not None else None
            if to is None and want is not None:        # (no case for it: the default)
                to = next((lb for v, lb in x["cases"] if v == "*"), None)
            to = to or x["cases"][0][1]
            i = at.get(to, i + 1)
            continue
        if "label" not in x:
            out.append(x)
        i += 1
    return out


def cast(zone, script, fitted, who, words, pick=None, start=None):
    z = data()[str(zone)]
    home = {p["i"]: (p["x"], p["y"]) for p in z["people"]}
    model = {p["i"]: str(p["model"]) for p in z["people"]}
    who = dict(who or {})
    for p, mo in model.items():           # (anyone not given: their model's sheet)
        if p not in who and mo in looks():
            who[p] = looks()[mo]
    pos = {}                  # (an ORAS person's tile now, ORAS's own tiles)
    entry_of = {}             # (ORAS person -> index of their cast entry, for "as")
    out = []
    pend = {}                 # (what goes on the next entry: look, wait, cry)
    speaker = [None]

    def ours(t):
        return list(fitted(t))

    def entry(p, **more):
        e = dict(more)
        e.update(pend)
        pend.clear()
        if p == YOU:
            out.append(e)
            return e
        if p in entry_of:
            e["as"] = entry_of[p]
        else:
            sheet = who.get(p)
            if sheet is None:
                return None
            if str(sheet).startswith("person:"):
                e["person"] = sheet[7:]
            else:
                e["sheet"] = sheet
                e["from"] = list((start or {}).get(p) or ours(pos.get(p) or home.get(p, (0, 0))))
        e.setdefault("stay", True)
        out.append(e)
        entry_of.setdefault(p, len(out) - 1)
        return e

    last_mover = None         # (moves back to back, nothing between: ORAS starts them together - "concurrent")
    for x in steps_of(zone, script, pick):
        if not ("move" in x and x.get("steps")) and not any(k in x for k in ("native", "label", "set_flag", "clear_flag", "set_var")):
            last_mover = None
        if "say" in x:
            lines = words.get(x["say"]) or words.get(str(x["say"]))
            if not lines:
                continue
            p = speaker[0]
            if p is None or (p not in entry_of and p not in who):   # (nobody here yet: heard from off the screen, as you stand)
                out.append(dict(pend, you_by=[], lines=list(lines)))
                pend.clear()
                continue
            entry(p, lines=list(lines))
        elif "move" in x and x.get("steps"):
            p = x["move"]
            here = pos.get(p) or home.get(p) or (0, 0)
            path, by, face, emote = [], [], None, False
            for kind, way, n, *_ in x["steps"]:
                if kind == "walk" and way in STEP:
                    for _ in range(n):
                        was = ours(here)
                        here = (here[0] + STEP[way][0], here[1] + STEP[way][1])
                        now = ours(here)
                        if now != was:      # (ORAS's tiles are smaller: some of its steps are none of ours)
                            path.append(now)
                            by.append([now[0] - was[0], now[1] - was[1]])
                    face = None
                elif kind == "turn" and way in WAY:
                    face = WAY[way]
                elif kind == "emote":
                    emote = True
                elif kind == "pause":
                    pend["wait"] = pend.get("wait", 0) + n * FRAMES_A_BEAT
            pos[p] = here
            more = {}
            if face:
                more["face"] = face
            if emote:
                more["emote"] = True
            if p == YOU:               # (you: steps from where you stand - the scene starts wherever you walked in)
                if not more and not by:
                    continue
                more["you_by"] = by
                entry(YOU, **more)
            else:
                if path:
                    more["path"] = path
                if more:
                    e = entry(p, **more)
                    if e is not None:
                        speaker[0] = p
                        if last_mover is not None and last_mover != p:
                            e["concurrent"] = True
                        last_mover = p
        elif "walk_to" in x:
            p = x["walk_to"]
            if p == YOU:
                entry(YOU, you=[ours(x["to"])])
            elif entry(p, path=[ours(x["to"])]) is not None:
                speaker[0] = p
            pos[p] = tuple(x["to"])
        elif "place" in x:
            pos[x["place"]] = tuple(x["at"])
        elif "show" in x:               # (they come on with their next step, where they are put by then)
            entry_of.pop(x["show"], None)
            speaker[0] = x["show"]
        elif "hide" in x:
            p = x["hide"]
            if p in entry_of:
                out.append({"as": entry_of.pop(p)})     # (no "stay": gone where they stand)
        elif "camera" in x:
            pend["look"] = ours(x["camera"][:2])
        elif "camera_take" in x:
            pass
        elif "face_to" in x:
            pass
        elif "wait" in x:
            pend["wait"] = pend.get("wait", 0) + int(x["wait"] or 0)
        elif "fade" in x:
            pend["fade"] = max(pend.get("fade", 0), int(x.get("frames") or 0))
        elif "cry" in x:
            pend["cry"] = x["cry"]
    for p in list(entry_of):            # (anyone still on when it ends: they go where they stand)
        out.append({"as": entry_of[p]})
    # the "as" entries point at the first entry of that person: the engine takes them up again from there
    return out
