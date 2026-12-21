"""Kalos's walkable maps (11-29, the pilot): Pokemon X's own walk grids, drawn by X's own 3D models (live 3D only).

The layout comes from kalos_geo.json, which kanto_handoff/kalos_map_tools/kalos_import.py writes from Jordan's X file:
the walk grid (X's tile codes as our map characters), doors (X's warps), people, signs and step triggers by X's own
numbers, and the live 3D scene each map stands in (assets/3d/kalos, xexport3d.py: "xy_ground/<scene>.png" is its key).
This file adds what the file can't say in our words: who each person is and what they say, what each door opens, and
the story's scenes (X's, in our own words). People are X's models drawn with fan-made 2D sprites (Jordan 11-29:
dev/builders/kalos_people.py, kx_*.png). A person or sign left out of the tables below is not placed.

Version (Jordan 11-29): X or Y picked at the start; the story's two versions differ only in a few lines (XY_DIFFS.md)."""
import json
import os

GEO = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "kalos_geo.json"), encoding="utf-8"))
# 12-14 gap G6: X's ledges where its floor heights couldn't tell the way down (Victory Road's and Terminus Cave's flat floor
# models, parts of Routes 13 and 18) - oriented by X's own ledge tag instead (kanto_handoff/kalos_map_tools/xledges.py)
# Left walls: the few that drop into a stretch whose way back X has off its grid (stairs it draws but doesn't list) - with
# them you'd be stuck there (checked: no tile you can reach that you can't walk back out of; kalos_g6).
LEDGE_SKIP = {"326": {(26, 7), (27, 7), (28, 7), (29, 15), (29, 16), (29, 17), (32, 25), (33, 25), (34, 25)},   # (Victory Road)
              "344": {(9, 30), (10, 30), (11, 30), (29, 38), (30, 38), (31, 38)}}                            # (Terminus Cave)
for _z, _ls in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "kalos_ledges.json"),
                              encoding="utf-8"))["ledges"].items():
    _rows = [list(r) for r in GEO[_z]["rows"]]
    for _x, _y, _ch in _ls:
        if (_x, _y) not in LEDGE_SKIP.get(_z, ()):
            _rows[_y][_x] = _ch
    GEO[_z]["rows"] = ["".join(r) for r in _rows]


# ---------------------------------------------------------------------------- 12-14 gap G6: X's items off our old grid
# X's own ways to the balls and hidden items once left out (CANON.md's "agreed differences"), read off X's 3D beside its grid
# (kalos_map_tools answer_key views) and Bulbapedia's item notes. Here the tiles; the rides (grind rails, the bike path) and
# the stepping pillars are in the G6 block at the end.
def _g6_set(z, tiles, ch):
    rows = [list(r) for r in GEO[z]["rows"]]
    for x, y in tiles:
        rows[y][x] = ch
    GEO[z]["rows"] = ["".join(r) for r in rows]


_g6_set("157", [(72, 69), (72, 70)], ".")   # (Cyllage: "X Defense - west of the Gym, down the dirt ramp": X's 3D has the dirt
#                                             strip and the broad dirt below it as one slope there; its grid shuts two tiles)
_g6_set("222", [(19, 39), (20, 39)], ".")   # (Snowbelle: the frozen pond joins the icy strip to the square - the Full Restore)
_g6_set("344", [(x, 27) for x in range(37, 45)], ".")   # (Terminus Cave: the rope bridge to the Star Piece - in X's 3D, off
#                                                         its grid, as the Power Plant's bridge)
_g6_set("326", [(44, 9), (45, 9)], ".")   # (Victory Road cave 5: the Dragon Fang's pocket, "reached from above" - the drop
_g6_set("326", [(44, 10), (45, 10)], "_")   #  off the ledge over it, two tiles, its grid doesn't list)
# Route 8's HP Up: "among the maze of ledges west of the entrance to Connecting Cave ... staying along the cliff edge" - X's
# record puts it inside the cliff itself (no tile beside it); here on that cliff edge, at the maze's west side.
next(p for p in GEO["266"]["items"] if p["n"] == 3).update(x=60, y=27)

# X's field obstacles on the grid (gap G6): its rocks to smash (script 10000) and cracked walls (10006), small trees to
# cut (10002), each on its
# own tile as X stands it, opened by its HM (walk_town: "0" / "2"; the rocks broken one by one, some hiding a wild
# Pokemon from the area's Rock Smash pool - "smash_wild", set below). (X's Strength boulders, 10004, aren't: the walked
# maps have no boulder to push yet.) Only on open ground - a few of X's stand in rock our grid shuts.
# X's waterfalls (tile kind 0x03): climbed and come down with Waterfall ("$") - Route 22's two (the river's drop at row 44
# and the side river's), Couriway's, Route 15's and 16's, Frost Cavern's, the Pokemon Village's, Victory Road's.
G6_FALLS = {"38": [(50, 67), (50, 68), (50, 69)], "275": [(81, 32), (82, 32), (83, 32)], "276": [(48, 7), (48, 8), (48, 9)],
            "285": [(46, 44), (47, 44), (48, 44), (67, 56), (67, 57), (67, 58)], "313": [(54, 62), (54, 63), (54, 64)],
            "318": [(11, 6), (12, 6), (13, 6)], "327": [(13, 29), (14, 29), (15, 29), (16, 29), (17, 29)]}
for _z, _ts in G6_FALLS.items():
    _g6_set(_z, _ts, "$")
G6_FIELD = {10000: "0", 10002: "2", 10006: "0"}   # (10006: a cracked wall - X's "kudakikabe" - smashed the same way)
G6_PLACED = {}
for _z, _g in GEO.items():
    if not isinstance(_g, dict) or not _g.get("people"):
        continue
    _rows = [list(r) for r in _g["rows"]]
    for _p in _g["people"]:
        _ch = G6_FIELD.get(_p.get("script"))
        if _ch and 0 <= _p["y"] < len(_rows) and 0 <= _p["x"] < len(_rows[0]) and _rows[_p["y"]][_p["x"]] in '."':
            _rows[_p["y"]][_p["x"]] = _ch
            G6_PLACED[_z] = G6_PLACED.get(_z, 0) + 1
    _g["rows"] = ["".join(r) for r in _rows]
# X's item balls: person script -> what it holds (11-30: X's own table, kalos_map_tools/xscript.py export). Every ball
# placed below takes its contents from here, whatever its entry says; X's balls an entry leaves out are placed too (on
# an open tile), but for those in NO_BALL.
BALLS = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "kalos_balls.json"), encoding="utf-8"))["balls"]
NO_BALL = {(285, 7), (285, 8),            # (Route 22 past the river: shut till Surf)
           (334, 7)}                      # (Connecting Cave's TM40, up past its Strength boulder)
# (12-14 gap G6: Route 8's HP Up, Cyllage's X Defense and X Sp. Atk, Route 13's Smooth Rock, Sun Stone and Flame Plate and
#  the others left out before are placed - the G6 block below opens X's ways to them)
# ((zone, person n): a ball X has that our map can't reach yet)

# X's post-game Mega Stone glints (12-01, the encyclopedia card): X stands each as a person of model 8258 with a flag of its
# own (1015-1026 in kalos_geo's people); the stone is the one Serebii's area page names there (Pokearth: "where the skaters
# are", "behind Abomasnow", "in pool of light", "by a tower", "up the stairs", "on back wall", "in front of well").
# They shine once you're Champion. The ones built earlier as balls (Santalune's, Glittering Cave's, the Chateau's, the
# Unknown Dungeon's Mewtwonites) keep their own spots; these were only on the old menus' buttons.
_XV, _YV = "world:kalos_story:version_x", "world:kalos_story:version_y"
GLINT = {38: [("GYARADOSITE", None)], 200: [("MEDICHAMITE", None)], 316: [("SCIZORITE", None)],
         307: [("ALAKAZITE", None)], 325: [("GARCHOMPITE", None)], 350: [("BANETTITE", None)],
         276: [("MANECTITE", _XV), ("HOUNDOOMINITE", _YV)], 160: [("TYRANITARITE", _XV), ("AGGRONITE", _YV)],
         286: [("PINSIRITE", _XV), ("HERACRONITE", _YV)]}   # (12-14 gap G1: Santalune's stone glints in the grass north of
#  Route 2's way in after the League, as X; its ball #8 holds X's Potion again)


# (Reflection Cave B2F's pool of light, X's (6, 23), is in the west pocket X reaches through zone 308 - built 12-14 (gap
#  G2): the Alakazite glints at X's own spot again)
GLINT_AT = {}


def _glint(zone, p):
    """The stone glint at X's own record (model 8258) for this zone, or None."""
    if p.get("model") != 8258 or zone not in GLINT:
        return None
    if zone in GLINT_AT:
        p["x"], p["y"] = GLINT_AT[zone]
    out = []
    for item, ver in GLINT[zone]:
        flag = "xy_glint_%d" % p["flag"]
        out.append({"text": "Something sparkling", "action": "EVENT", "no_tag": True, "_look": "sheet:b2_item_ball.png",
                    "condition": ["beat_kalos_champion"] + ([ver] if ver else []), "flag_condition": "not " + flag,
                    "event": {"lines": ["Something glints... It's a Mega Stone!",
                                        "You found the %s!" % item.replace("_", " ").title()],
                              "gift_item": {item: 1}, "flag": flag}})
    return out if len(out) > 1 else out[0]

# X's hidden items (11-30: kalos_map_tools/xhidden.py export - the 151 from X's own table, zone -> [x, y, ITEM, count, kind,
# index] on the zone's crop): each map built from a zone gets that zone's, found as X's are - with the Dowsing Machine, or by
# stepping on the spot / walking into it where it's solid (a rock): walk_town / dungeon's "hidden".
HIDDEN = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "kalos_hidden.json"), encoding="utf-8"))["hidden"]
NO_HIDDEN = set()
# (12-14 gap G6: the six hidden items once left out are found. X finds a hidden item from beside it as well as on it; these
#  four sit a step past the ground we walk (a cliff arm, a rock top, a cliff edge, the ice wall), so each is found in the
#  wall tile next to it you can face - X's index -> that tile. Victory Road's (142) is reached by X's ledges now (below) and
#  Route 22's (133) up the ridge by the falls - G6 too.)
HIDDEN_AT = {18: (46, 64), 71: (102, 35), 76: (93, 1), 80: (55, 1)}


def _hidden(z, g):
    """{"x,y": ITEM} for zone z's hidden items inside this map's crop (g["cut"]: a room cut from a wider zone)."""
    out = {}
    for x, y, item, _count, _kind, i in HIDDEN.get(str(z), []):
        if i in NO_HIDDEN:
            continue
        x, y = HIDDEN_AT.get(i, (x, y))
        cx, cy = x - g["cut"][0], y - g["cut"][1]
        if 0 <= cx < g["w"] and 0 <= cy < g["h"]:
            out["%d,%d" % (cx, cy)] = "POKE_BALLS" if item == "balls" else item
    return out


LETTERS = "ABCEFGHIJKLMOPQRSTUVWYZ"          # (building letters: not D, N or X)
FACE = {0: "u", 1: "d", 2: "l", 3: "r"}

# X's people models -> their walking sheets (kalos_people.py). 122 and 123 are X's stand-ins it swaps while playing:
# your rival (Serena for a boy, Calem for a girl) and Mom's Rhyhorn. Mom (7) is Black 2's Mom, b2_mom.png (Jordan 12-08:
# "For mom, use the BW2 mom overworld sprite" - Kalos's Mom only; the other regions keep pm_mom.png, Jordan 11-29).
LOOK = {3: "kx_shauna.png", 4: "kx_tierno.png", 5: "kx_trevor.png", 7: "b2_mom.png", 39: "kx_schoolgirl.png",
        40: "kx_lass.png", 41: "kx_schoolboy.png", 42: "kx_teenager.png", 43: "kx_stylist.png", 47: "kx_woman.png",
        56: "kx_pokefan_f.png", 60: "kx_clerk.png", 66: "kx_backpacker.png", 67: "kx_youngster.png", 68: "kx_man.png",
        71: "kx_preschooler.png", 83: "kx_man_1.png", 112: "kx_gardener.png", 123: "mon:111", 4107: "mon:661"}
# X's models whose trainer class X's own trainers name (11-30, step 0f: every person model X uses, matched by the class of
# the trainers standing in it; kalos_check/PEOPLE_LOOKS.md): these win over the batches' guesses in LOOK below.
CLASS_LOOK = {56: "kx_beauty_t.png", 70: "kx_twins.png", 74: "kx_battle_girl.png", 80: "kx_veteran_f.png",
              91: "kx_veteran_m.png", 83: "kx_artist_m.png", 84: "kx_artist_f.png", 86: "kx_breeder_m.png",
              87: "kx_breeder_f.png", 88: "kx_psychic.png", 92: "kx_ranger_m.png", 93: "kx_ranger_f.png",
              97: "kx_worker_1.png", 98: "kx_worker_2.png", 99: "kx_hex_maniac.png", 100: "kx_fairy_tale_girl.png",
              104: "kx_furisode_1.png", 105: "kx_furisode_2.png", 106: "kx_furisode_3.png", 107: "kx_furisode_4.png",
              112: "kx_hiker.png", 113: "kx_blackbelt.png", 18: "kx_ramos.png", 24: "kx_aliana.png",
              32: "kx_flare_admin_m.png", 25: "kx_flare_admin_f.png", 33: "kx_az.png", 8: "kx_dexio.png", 9: "kx_sina.png"}
BOY, GIRL = "world:kalos_story:male_player", "world:kalos_story:female_player"


def _say(text, *lines, **kw):
    out = {"text": text, "action": "EVENT", "event": {"lines": list(lines)}}
    out.update(kw)
    return out


def _rival(text, *lines, **kw):
    """Your rival, by your character: Serena for a boy, Calem for a girl (X / Y's own rule)."""
    out = []
    for cond, sheet in ((BOY, "kx_serena.png"), (GIRL, "kx_calem.png")):
        o = _say(text, *lines, **kw)
        o["condition"] = [cond] + list(kw.get("condition") or [])
        o["_look"] = "sheet:" + sheet
        out.append(o)
    return out


def _geo(z, box=None):
    """A zone's geo; box (x0, y0, x1, y1) cuts one room out of a zone that holds two (your house: both floors)."""
    g = GEO[str(z)]
    if not box:
        return dict(g, cut=(0, 0))
    x0, y0, x1, y1 = box
    inb = lambda p: x0 <= p["x"] < x1 and y0 <= p["y"] < y1   # noqa: E731
    mv = lambda p: dict(p, x=p["x"] - x0, y=p["y"] - y0)        # noqa: E731
    return dict(g, w=x1 - x0, h=y1 - y0, rows=[r[x0:x1] for r in g["rows"][y0:y1]], cut=(x0, y0),
                doors=[mv(d) for d in g["doors"] if inb(d)], people=[mv(p) for p in g["people"] if inb(p)],
                items=[mv(p) for p in g["items"] if inb(p)], signs=[mv(s) for s in g["signs"] if inb(s)],
                triggers=[mv(t) for t in g["triggers"] if inb(t)])


def _place(g, people, signs, extra_people=()):
    rows = [list(r) for r in g["rows"]]
    w, h = g["w"], g["h"]
    spots = []
    for p in g["people"] + g["items"]:
        opt = people.get(p["n"])
        if opt is None:
            opt = _glint(int(g["scene"][1:]), p)
        ball = BALLS.get(str(p["script"]))
        if ball and opt is None and (int(g["scene"][1:]), p["n"]) not in NO_BALL and 0 <= p["x"] < w and 0 <= p["y"] < h                 and rows[p["y"]][p["x"]] != "c":   # (one an entry left out)
            flag = "xy_ball_x%d" % p["script"]
            opt = {"text": "Poke Ball", "action": "EVENT", "no_tag": True, "flag_condition": "not " + flag,
                   "event": {"lines": [], "gift_item": {}, "flag": flag}}
        if ball and isinstance(opt, dict) and str(opt.get("event", {}).get("flag", "")).startswith("xy_ball_"):
            opt = dict(opt, event=dict(opt["event"], gift_item={ball["item"]: ball["count"]},
                                       lines=["You found %s!" % ball["name"]]))
        if opt is None or not (0 <= p["x"] < w and 0 <= p["y"] < h):
            continue
        opts = [dict(o) for o in opt] if isinstance(opt, list) else [dict(opt)]
        for o in opts:
            look = CLASS_LOOK.get(p["model"]) or LOOK.get(p["model"])
            if look and "_look" not in o:
                o["_look"] = look if look.startswith("mon:") else "sheet:" + look
        spots.append((p["y"], p["x"], opts if isinstance(opt, list) else opts[0]))
    for x, y, opt in extra_people:
        spots.append((y, x, opt))
    for y, x, _o in spots:
        rows[y][x] = "N"
    sg, seen = [], set()
    for s in g["signs"]:
        lines = signs.get((s["x"], s["y"])) or signs.get(s["script"])
        if lines and 0 <= s["x"] < w and 0 <= s["y"] < h and (s["x"], s["y"]) not in seen:
            seen.add((s["x"], s["y"]))
            rows[s["y"]][s["x"]] = "!"
            sg.append((s["y"], s["x"], lines))
    return rows, [o for _y, _x, o in sorted(spots, key=lambda t: (t[0], t[1]))], [l for _y, _x, l in sorted(sg)]


def _picture(g):
    """The map's live 3D scene: X's own models (assets/3d/kalos/<scene>.npz), the map's crop of it at "at"."""
    at = [g["scene_at"][0] + g["cut"][0], g["scene_at"][1] + g["cut"][1]]
    return {"_picture": {"f": "xy_ground/%s.png" % g["scene"], "at": at, "px": 32}, "_buildings_in_picture": True,
            "_signs_in_picture": True, "_shadows": True}


def _edges(z, g, rows, targets):
    """The map's ways out at its edges into a neighbouring zone (X's zone grid): an exit letter on each such tile, and
    edge_to: the partner tile on the next map. targets: {zone: area key}."""
    exits, edge_to = {}, {}
    for zone, tiles in g["edges"].items():
        target = targets.get(int(zone))
        if not target:
            continue
        og = GEO[zone]
        for x, y in tiles:
            X, Y = g["origin"][0] + g["cut"][0] + x, g["origin"][1] + g["cut"][1] + y
            for (dx, dy), ch in (((0, -1), "^"), ((0, 1), "v"), ((-1, 0), "<"), ((1, 0), ">")):
                ox, oy = X + dx - og["origin"][0], Y + dy - og["origin"][1]
                if 0 <= ox < og["w"] and 0 <= oy < og["h"] and og["rows"][oy][ox] != "c":
                    rows[y][x] = ch
                    exits[ch] = target
                    edge_to["%d,%d" % (x, y)] = [ox, oy]
                    break
    return exits, edge_to


def _out_door(z):
    """Where a room's way out leaves you in its town: the tile below the town's door warp into it (X's warps)."""
    town_z = OUTSIDE[z]
    while town_z in OUTSIDE:            # (an upstairs: its way out is downstairs' door in the town)
        z, town_z = town_z, OUTSIDE[town_z]
    d = next(d for d in GEO[str(town_z)]["doors"] if d["to"] == z)
    return d["x"], d["y"] + 1


def room(z, people, signs, box=None, stairs=None, links=None, scenes=None, extra_people=()):
    """A building's room: its way out ("v", across X's door warp to the town) leads back below the town's door into it;
    links {zone: (char, "ROOM:name")}: X's warps to another room (a house's upstairs); stairs {(x, y) in the room:
    (char, "ROOM:name")}: X's stairs that are step triggers inside one zone (your house)."""
    g = _geo(z, box)
    rows, ppl, sg = _place(g, people, signs, extra_people)
    exits = {}
    for d in g["doors"]:
        if d["to"] in (OUTSIDE.get(z), X_OUT.get(z)) and OUTSIDE.get(z) not in OUTSIDE:
            ch, tgt = "v", "OUT:%d,%d" % _out_door(z)
        elif links and d["to"] in links:
            ch, tgt = links[d["to"]]
        else:
            continue
        for k in range(max(1, d["w"])):
            if 0 <= d["x"] + k < g["w"] and 0 <= d["y"] < g["h"]:
                rows[d["y"]][d["x"] + k] = ch
        exits[ch] = tgt
    for (x, y), (ch, tgt) in (stairs or {}).items():
        rows[y][x] = ch
        exits[ch] = tgt
    m = {"theme": "room", "art": ["".join(r) for r in rows], "exits": exits, "buildings": {}, "roofs": _picture(g),
         "people": ppl}
    if _hidden(z, g):
        m["hidden"] = _hidden(z, g)
    if sg:
        m["signs"] = sg
    if scenes:
        m["scenes"] = scenes
    return m


def town(z, people, signs, doors, rooms, edges=None, extra_people=(), box=None, **more):
    """A town: each of X's door warps named in doors {zone: (kind, room)} becomes a one-row building round its door;
    edges {zone: area}: the ways out into the neighbouring zones."""
    g = _geo(z, box)   # (box: a room-sized place cut from a zone X crops too wide: the Battle Chateau)
    rows, ppl, sg = _place(g, people, signs, extra_people)
    exits, edge_to = _edges(z, g, rows, edges or {})
    buildings, inside = {}, {}
    letters = iter(LETTERS)
    for d in g["doors"]:
        if d["to"] not in doors:
            continue
        kind, rname = doors[d["to"]][:2]
        L = next(letters)
        x, y = d["x"], d["y"]
        rows[y][x] = "D"
        if len(doors[d["to"]]) > 2 and not any(0 <= xx < g["w"] and rows[y][xx] == "c" for xx in (x - 1, x + 1)):
            if y + 1 < g["h"] and rows[y + 1][x] == "c":   # (a way out with open ground both sides: an edge door - the wall
                rows[y + 1][x] = L                          #  below it is its building, as art.doors reads a pier's mat;
            elif y > 0 and rows[y - 1][x] == "c":           #  else the door goes up into the wall above, walked into from
                rows[y][x], y = ".", y - 1                  #  below. Without its letter the door led nowhere: Lumiose's
                rows[y][x] = "D"                            #  Route 14 gate, Dendemille's east gate)
        for xx in (x - 1, x + 1):
            if 0 <= xx < g["w"] and rows[y][xx] == "c":
                rows[y][xx] = L
        buildings[L] = kind
        if len(doors[d["to"]]) > 2:
            exits[L] = doors[d["to"]][2]
        if rname:
            inside["%d,%d" % (x, y)] = rname
    m = {"art": ["".join(r) for r in rows], "exits": exits, "buildings": buildings, "roofs": _picture(g), "signs": sg,
         "people": ppl, "rooms": rooms, "inside": inside, "edge_to": edge_to}
    if _hidden(z, g):
        m["hidden"] = _hidden(z, g)
    m.update(more)
    return m


def route(z, people, signs, edges=None, exits=None, trainers=None, scenes=None, **more):
    """A route, walked on the route maps (dungeon.py). edges {zone: area}; exits {letter: (area, [(x, y), ...])} (a gate
    door); trainers {person n: (name in the area's trainer_pool, sight)}: they stand where X has them."""
    g = _geo(z)
    rows, ppl, sg = _place(g, people, signs)
    out, edge_to = _edges(z, g, rows, edges or {})
    for ch, (target, tiles) in (exits or {}).items():
        for x, y in tiles:
            rows[y][x] = ch
        out[ch] = target
    spots, moves = [], {}
    for p in g["people"]:
        t = (trainers or {}).get(p["n"])
        if t:
            name, sight = t
            rows[p["y"]][p["x"]] = "X"
            spots.append((p["y"], p["x"], name))
            moves["%d,%d" % (p["x"], p["y"])] = {"m": "face", "d": FACE.get(p["dir"], "d"), "s": max(1, int(sight))}
    m = {"art": ["".join(r) for r in rows], "exits": out, "roofs": _picture(g), "signs": sg, "people": ppl,
         "edge_to": edge_to}
    if _hidden(z, g):
        m["hidden"] = _hidden(z, g)
    if g.get("patches"):   # (X's flower patches: each colour its own wild table, xwild.py)
        m["wild_patches"] = g["patches"]
    if spots:
        m["trainer_spots"] = [n for _y, _x, n in sorted(spots)]
        m["moves"] = moves
    if scenes:
        m["scenes"] = scenes
    m.update(more)
    return m


OUTSIDE = {}   # (room zone -> the zone its way out leads to)
X_OUT = {}     # (room zone -> the zone X's own door names, where the door stands in the next zone's crop: batch 7)

# ------------------------------------------------------------------------------------------------------- Vaniville Town
# Zones (X): 0 the town; 2 your house (both floors in one zone: the bedroom top-left, downstairs bottom-right, X's stairs
# are step triggers); 4 / 5 the neighbours' house (Serena's or Calem's) and its upstairs; 6 / 7 the house by the road.
OUTSIDE.update({2: 0, 4: 0, 5: 4, 6: 0, 7: 6})
HOME_BOX, BEDROOM_BOX = (21, 17, 38, 30), (0, 0, 18, 9)

HOME_SCENES = [
    {"who": "Mom", "trigger": {"zone": [8, 8, 12, 10]}, "condition": "not:xy_mom_morning", "flag": "xy_mom_morning",
     "approach": True,
     "lines": ["Mom: Morning, sleepyhead! That Fletchling of ours got you up, did it?",
               "Mom: Go on and say hello to the neighbours. New town, new friends!",
               "Mom: And whatever you do, don't wake Rhyhorn."]},
    {"who": "Mom", "trigger": "enter", "condition": ["xy_letter", "not:xy_letter_given"], "flag": "xy_letter_given",
     "approach": True,
     "lines": ["Mom: You're back! What's that you've got? A letter for me, from a... Professor Sycamore?",
               "Mom: My, what lovely handwriting. Let's see... Oh! He'd like you to travel around Kalos with your Pokemon.",
               "Mom: Well, I think that's wonderful. Here, take these for the road. And a Potion. You've got your Town Map already, of course!",
               "Mom: Go for broke, that's my motto! Have a wonderful journey."],
     "then": "event:xy_mom_gifts"},
]

BEDROOM_SCENES = [
    {"trigger": "enter", "condition": "not:xy_woke", "flag": "xy_woke", "cast": [],
     "call": ["(Cheerp! A Fletchling swoops in and dives at your pillow. You're wide awake now!)"]},
]

VANIVILLE_PEOPLE = {
    0: _say("Old man by the path", "Kalos has so many towns to see. Vaniville's a fine one to start from, mind."),
    1: _say("Boy by the hedge", "I reeeally want a Pokemon! Then I could go anywhere I like!"),
    2: _say("Girl by the fountain", "Vaniville's pretty nice, right? When I'm older I'm going to visit every town in Kalos!"),
    6: _say("Rhyhorn", "Rhyhorn: Grr... Groo...", condition=["xy_met_neighbors"]),
}
VANIVILLE_SIGNS = {9: ["Serena's House"], 10: ["Calem's House"], 11: ["VANIVILLE TOWN", "A town whose flower is about to bloom."]}

TOWN_SCENES = [
    {"trigger": {"zone": [24, 9, 29, 10]}, "condition": ["xy_mom_morning", "not:xy_met_neighbors", BOY],
     "flag": "xy_met_neighbors",
     "cast": [{"sheet": "kx_serena.png", "from": [25, 6], "to": "player", "stay": True,
               "lines": ["Serena: Welcome to Vaniville Town! I'm Serena, your neighbour."]},
              {"sheet": "kx_shauna.png", "from": [24, 10], "to": "player", "stay": True,
               "lines": ["Shauna: And I'm Shauna! Great to meet you! Guess what? We came to get you!",
                         "Serena: Professor Sycamore, the famous one, asked for five kids. Us included... and you.",
                         "Serena: Funny that he's heard of you, when you've only just moved here.",
                         "Shauna: We'll wait for you in Aquacorde, the next town north. We're getting Pokemon! Hurry!"],
               "leave": [20, 0]},
              {"as": 0, "lines": ["(Roaaaah! Rhyhorn's awake...)",
                                  "Mom: Ha ha! Rhyhorn just wanted to see you off. It has known you since you were born!"],
               "leave": [20, 0]}]},
    {"trigger": {"zone": [24, 9, 29, 10]}, "condition": ["xy_mom_morning", "not:xy_met_neighbors", GIRL],
     "flag": "xy_met_neighbors",
     "cast": [{"sheet": "kx_calem.png", "from": [25, 6], "to": "player", "stay": True,
               "lines": ["Calem: Welcome to Vaniville Town! The name's Calem. I live next door."]},
              {"sheet": "kx_shauna.png", "from": [24, 10], "to": "player", "stay": True,
               "lines": ["Shauna: And I'm Shauna! Great to meet you! Guess what? We came to get you!",
                         "Calem: Professor Sycamore, the famous one, asked for five kids. Us included... and you.",
                         "Calem: Funny that he's heard of you, when you've only just moved here.",
                         "Shauna: We'll wait for you in Aquacorde, the next town north. We're getting Pokemon! Hurry!"],
               "leave": [20, 0]},
              {"as": 0, "lines": ["(Roaaaah! Rhyhorn's awake...)",
                                  "Mom: Ha ha! Rhyhorn just wanted to see you off. It has known you since you were born!"],
               "leave": [20, 0]}]},
]

VANIVILLE = town(
    0, VANIVILLE_PEOPLE, VANIVILLE_SIGNS, {2: ("home", "home"), 4: ("house", "neighbors"), 6: ("house", "house_road")},
    rooms={
        "home": room(2, {6: [_say("Mom", "Mom: Say hello to the neighbours! They're right outside, I bet.",
                                  condition=["not:xy_letter"]),
                             _say("Mom ", "Mom: Our Rhyhorn and I used to race, you know. I want you to feel that close to your Pokemon.",
                                  condition=["xy_letter"])],
                         5: _say("Fletchling", "Fletchling: Cheerp cheerp!")},
                     {}, box=HOME_BOX, stairs={(10, 9): ("^", "ROOM:bedroom"), (11, 9): ("^", "ROOM:bedroom")},
                     scenes=HOME_SCENES),
        "bedroom": room(2, {}, {}, box=BEDROOM_BOX,
                        stairs={(9, 6): ("v", "ROOM:home"), (9, 7): ("v", "ROOM:home")}, scenes=BEDROOM_SCENES),
        "neighbors": room(4, {0: [_say("Neighbour", "Welcome to Vaniville! We have a daughter about your age, Serena. I hope you'll be friends.",
                                       condition=[BOY]),
                                  _say("Neighbour ", "Welcome to Vaniville! We have a son about your age, Calem. I hope you'll be friends.",
                                       condition=[GIRL])]},
                          {}, links={5: ("^", "ROOM:neighbors_2f")}),
        "neighbors_2f": room(5, {}, {}, links={4: ("v", "ROOM:neighbors")}),
        "house_road": room(6, {0: _say("Old man", "Running Shoes! When I see a pair I can't help humming that old jingle: dash, dash, dash!"),
                               1: _say("Dad", "When the time comes, I hope my son gets a Pokemon too. A journey helps you grow up.")},
                           {}, links={7: ("^", "ROOM:house_road_2f")}),
        "house_road_2f": room(7, {0: _say("Mother upstairs", "My boy adores that Rhyhorn your mother brought along. That's how children come to admire Trainers, isn't it?", _look="sheet:kx_woman.png"),
                                  1: _say("Boy upstairs", "That Rhyhorn's super-duper big! I wonder how it does in battle!", _look="sheet:kx_schoolboy.png")},
                              {}, links={6: ("v", "ROOM:house_road")}),
    },
    edges={258: "KALOS_ROUTE_1"},
    scenes=TOWN_SCENES,
)

# ----------------------------------------------------------------------------------------------------------- Route 1
ROUTE_1 = route(258, {}, {}, edges={0: "VANIVILLE_TOWN", 8: "AQUACORDE_TOWN"})

# ---------------------------------------------------------------------------------------------------- Aquacorde Town
# Zones (X): 8 the town; 9 the house with the healer, 10 the Potion shop (east), 11 the Poke Ball shop (west).
OUTSIDE.update({9: 8, 10: 8, 11: 8})
TABLE = ["not:xy_aquacorde_done"]
AQUACORDE_PEOPLE = {
    1: _say("Boy by the river", "Hey, Trainer! Step into tall grass and wild Pokemon jump out. Your partner will battle for you!"),
    2: _say("Girl on the bridge", "Do you love Pokemon? Me too! Aren't they great?"),
    7: _say("Shop helper", "Want to look fashionable? The boutique in Santalune City has all the newest things!"),
    8: _say("Old man by the fountain", "If you see a sign, read it! The photo spot ones are my favourite."),
    9: _say("Woman on the square", "My Pokemon and I are going to train really hard!"),
    10: _say("Woman by the cafe", "I play with my Pokemon and pet it every day!"),
}
AQUACORDE_SIGNS = {17: ["AQUACORDE TOWN", "Water and civilization in harmony."],
                   16: ["TRAINER TIPS", "Pokemon gain Experience Points and grow stronger by battling."]}
AQUACORDE_SCENES = [
    {"trigger": {"zone": [18, 57, 23, 66]}, "condition": ["xy_met_neighbors", "not:received_starter_kalos"],
     "flag": "xy_meeting_place",
     "cast": [{"sheet": "kx_shauna.png", "from": [9, 57], "to": "player", "stay": True,
               "lines": ["Shauna: Hey, over here! We were just talking about you! Come and sit down.",
                         "Shauna: Everyone, this is our new neighbour! And this is Tierno, he's a dancer.",
                         "Shauna: And Trevor. He gets perfect scores on every test, but he's a little shy.",
                         "Tierno: Nice to meet ya! Hey, can we see the Pokemon now?",
                         "Tierno: The professor sent three. You get to pick first!"],
               "then": "event:xy_starter"}]},
    {"trigger": "enter", "condition": ["received_starter_kalos", "not:xy_pokedex_given"], "flag": "xy_pokedex_given",
     "cast": [{"sheet": "kx_trevor.png", "from": [11, 58], "to": "player", "stay": True,
               "lines": ["Shauna: I'll take the one that's weak to yours. And the last one's for our friend!",
                         "Trevor: Um, pardon me... the professor asked me to give you this. A Pokedex!",
                         "Trevor: It records every Pokemon you meet. He hopes we'll all travel Kalos and fill ours in."],
               "then": "event:xy_pokedex"},
              {"sheet": "kx_tierno.png", "from": [10, 58], "to": "player",
               "lines": ["Tierno: Lighten up, Trevs! Oh, and take this too. A letter from the professor, for your mom.",
                         "Tierno: OK! Errand done. Trevs and I are off to find some Pokemon!"],
               "then": "event:xy_letter", "leave": [20, 0]},
              {"as": 0, "lines": ["Trevor: In Kalos, the kids the professor chooses carry a Pokedex. But give that letter to your mom first!"],
               "leave": [20, 0]}]},
    {"trigger": {"zone": [18, 63, 23, 66]}, "condition": ["xy_pokedex_given", "not:xy_shauna_battle", "not:xy_shauna_battled"],
     "flag": "xy_shauna_battle",
     "cast": [{"sheet": "kx_shauna.png", "from": [9, 57], "to": "player",
               "lines": ["Shauna: Wait up! You're going to be my first ever opponent!",
                         "Shauna: OK, partner, it's our first battle. Let's win it with style!"],
               "then": "event:xy_shauna_battle", "stay": True}]},
    {"trigger": "enter", "condition": ["xy_shauna_battled", "not:xy_aquacorde_done"], "flag": "xy_aquacorde_done",
     "cast": [{"sheet": "kx_shauna.png", "from": [9, 57], "to": "player", "heal": True,
               "lines": ["Shauna: You're amazing! Here, let me fix up your Pokemon.",
                         "Shauna: Say hi to your mom for me! I'm off to battle some wild Pokemon."],
               "leave": [20, 0]}]},
]

AQUACORDE = town(
    8, AQUACORDE_PEOPLE, AQUACORDE_SIGNS,
    {9: ("house", "healer"), 10: ("mart", "potion_shop"), 11: ("mart", "ball_shop")},
    rooms={
        "healer": room(9, {0: {"text": "Healer", "action": "HEAL"},
                           1: _say("Boy by the table", "A person whose Pokemon battle is called a Pokemon Trainer!"),
                           2: _say("Traveller", "Greetings, young traveller! Have you enough Potions?")},
                       {}),
        "potion_shop": room(10, {2: {"text": "Shop", "action": "SHOP"},
                                 0: _say("Woman by the shelves", "Give Potions to weakened Pokemon!"),
                                 1: _say("Girl by the door", "The Pokemon Center past Santalune Forest heals Pokemon for free!")},
                            {3: ["The shelves are packed with Potions!"]}),
        "ball_shop": room(11, {2: {"text": "Shop", "action": "SHOP"},
                               0: _say("Girl by the counter", "Bags are great! They sort everything you put in them by kind."),
                               1: _say("Boy by the door", "Pokemon you catch in a Poke Ball become your friends!")},
                          {}),
    },
    edges={258: "KALOS_ROUTE_1", 259: "KALOS_ROUTE_2"},
    scenes=AQUACORDE_SCENES,
)

# ----------------------------------------------------------------------------------------------------------- Route 2
ROUTE_2_SCENES = [
    {"trigger": {"zone": [3, 37, 15, 38]}, "condition": ["received_starter_kalos", "not:xy_route2_lesson", BOY],
     "flag": "xy_route2_lesson",
     "cast": [{"sheet": "kx_serena.png", "from": [6, 30], "to": "player", "stay": True,
               "lines": ["Serena: Oh, hi! Come and learn how to catch Pokemon with me.",
                         "Shauna: Serena's mom and dad are amazing Trainers! That's why she knows so much.",
                         "Serena: My parents have nothing to do with it. Now watch carefully, you two.",
                         "(Serena throws a Poke Ball at a wild Pokemon... and catches it!)",
                         "Serena: Here, I'll share some Poke Balls with you both. Throw one near the Pokemon around here and you'll likely catch it."],
               "then": "event:xy_route2_balls", "leave": [8, 0]}]},
    {"trigger": {"zone": [3, 37, 15, 38]}, "condition": ["received_starter_kalos", "not:xy_route2_lesson", GIRL],
     "flag": "xy_route2_lesson",
     "cast": [{"sheet": "kx_calem.png", "from": [6, 30], "to": "player", "stay": True,
               "lines": ["Calem: Hi. Come and learn how to catch Pokemon with me.",
                         "Shauna: Calem's mom and dad are amazing Trainers! That's why he knows so much.",
                         "Calem: My parents have nothing to do with it. Now watch carefully, you two.",
                         "(Calem throws a Poke Ball at a wild Pokemon... and catches it!)",
                         "Calem: Here, I'll share some Poke Balls with you both. Throw one near the Pokemon around here and you'll likely catch it."],
               "then": "event:xy_route2_balls", "leave": [8, 0]}]},
]
ROUTE_2 = route(259, {1: _say("Shauna", "Shauna: If I find a cute Pokemon, I'll throw lots of Poke Balls at it! Then we'll be friends!",
                               condition=["xy_route2_lesson"])},
                {5: ["ROUTE 2", "Avance Trail"], 4: ["SANTALUNE FOREST AHEAD"]},
                edges={8: "AQUACORDE_TOWN"},
                exits={"^": ("SANTALUNE_FOREST", [(x, 2) for x in range(6, 11)])},
                trainers={0: ("Youngster Austin", 3)}, scenes=ROUTE_2_SCENES)

# ====================================================================================================== batch 1 (11-29)
# Santalune Forest to Viola's Gym, Route 3, Santalune City, Route 22's open part, Route 4 to Lumiose's gate. X's own
# grids, people, doors and scenes; what people say is X's, in our own words. Item balls: Serebii's PokeEarth lists
# (X keeps no ball contents in its data), matched to X's balls by where Serebii says they lie.
LOOK.update({40: "kx_preschooler_f.png", 42: "kx_preschooler_m.png", 71: "kx_lass.png", 68: "kx_pokefan_m.png",
             44: "kx_school_girl_t.png", 48: "kx_school_boy_t.png", 69: "kx_pokefan_f.png", 75: "kx_roller_f.png",
             76: "kx_roller_m.png", 78: "kx_rising_star_f.png", 89: "kx_rising_star_m.png", 79: "kx_ace_f.png",
             90: "kx_ace_m.png", 103: "kx_gardener.png", 15: "kx_viola.png", 59: "kx_nurse.png", 61: "kx_gym_guide.png",
             139: "kx_sina.png", 140: "kx_dexio.png", 154: "kx_alexa.png", 52: "kx_man_2.png", 55: "kx_woman_1.png",
             63: "kx_stylist_1.png", 64: "kx_man_1.png", 70: "kx_schoolgirl.png", 124: "kx_stylist.png",
             125: "kx_beauty.png", 8192: "b2_item_ball.png"})
# (11-29: X's trainers name these models' classes - Lass is 71, Preschoolers 40 / 42, Poke Fan 68 / 69 - so the pilot's
# guesses for 40, 42, 68 and 71 were put right here)


def _ball(label, item, flag, count=1, name=None, **kw):
    out = {"text": label, "action": "EVENT", "no_tag": True, "flag_condition": "not " + flag,
           "event": {"lines": ["You found %s!" % (name or item.replace("_", " ").title())], "gift_item": {item: count},
                     "flag": flag}}
    out.update(kw)
    return out


def _gift(text, lines, item, flag, done, count=1, **kw):
    out = {"text": text, "action": "EVENT", "event": {"lines": list(lines), "gift_item": {item: count}, "flag": flag,
                                                      "done": list(done)}}
    out.update(kw)
    return out


def _take(opt, item, count=1):
    """A gift that is a swap: the item you hand over goes from the Bag."""
    opt["event"]["take_item"] = {item: count}
    return opt


def _gym_trainer(n, name, cls, sprite, team, levels, intro, won, moves=None):
    b = {"name": name, "class": cls, "sprite": sprite, "team": team, "levels": levels, "rewards": {"balls": 2},
         "dialogue": {"player_won": [won]}}
    if moves:
        b["movesets"] = moves
    return {"text": name, "action": "EVENT", "event": {"lines": [intro], "battle": b,
                                                       "flag": "gym_trainer_SANTALUNE_CITY_%d" % n, "done": [won]}}


def _wall_from(m, y0):
    """Shut a map off from row y0 down (the part past the water: a later batch, Surf)."""
    m["art"] = [r if y < y0 else "c" * len(r) for y, r in enumerate(m["art"])]
    return m


def _stairstep(m, y0=0):
    """Viola's web: X's strands run on the slant, tile corner to tile corner, and X walks them in eight directions. Ours
    walks in four, so each slanted step gets the one tile beside it opened (the side that touches no other strand),
    keeping X's way through the web - Jordan's rule: follow the game where we can, decide from the game where we can't."""
    rows = [list(r) for r in m["art"]]
    h, w = len(rows), len(rows[0])
    op = lambda x, y: 0 <= x < w and 0 <= y < h and rows[y][x] != "c"   # noqa: E731
    for y in range(max(0, y0), h - 1):
        for x in range(w):
            if not op(x, y):
                continue
            for dx in (-1, 1):
                X, Y = x + dx, y + 1
                if not op(X, Y) or op(X, y) or op(x, Y):
                    continue
                def crowd(cx, cy):
                    return sum(op(cx + a, cy + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))
                cx, cy = min(((x, Y), (X, y)), key=lambda c: crowd(*c))
                rows[cy][cx] = "."
    m["art"] = ["".join(r) for r in rows]
    return m


# --------------------------------------------------------------------------------------------------- Santalune Forest
# Zone 286: in from Route 2 (south, X's warp 0), out to Route 3 (north-west, warp 1). Your friends spread out through
# the trees; Shauna catches you up at the way in, your rival waits by the way out with Tierno and Trevor.
FOREST_FRIENDS = ["xy_forest_entered", "not:xy_forest_done"]
FOREST_PEOPLE = {
    0: _say("Schoolboy by the path", "If your Pokemon are getting weak, give them a Potion. That's what they're for!"),
    1: _say("Youngster in the grass", "The Pokemon around here keep jumping out at me! A forest is great for training."),
    3: _say("Tierno", "Tierno: The way Pokemon move is incredible! I want to put that spirit into my dancing!",
            condition=FOREST_FRIENDS),
    4: _say("Trevor", "Trevor: First I'll observe. Then... into the tall grass!", condition=FOREST_FRIENDS),
    5: _rival("Rival", "Do you have enough Poke Balls? Here, take one. No need to be shy.",
              condition=FOREST_FRIENDS + ["not:xy_forest_ball"]) +
       _rival("Rival ", "Santalune Forest... a good place to test my skills.", condition=FOREST_FRIENDS + ["xy_forest_ball"]),
    6: _ball("Poke Ball deep in the trees", "POTION", "xy_ball_forest_1", name="a Potion"),
    7: _ball("Poke Ball beside the lass", "balls", "xy_ball_forest_2", name="a Poke Ball"),
    8: _ball("Poke Ball near the way in", "POTION", "xy_ball_forest_3", name="a Potion"),
    9: _ball("Poke Ball by the grass", "POTION", "xy_ball_forest_4", name="a Potion"),
    10: _ball("Poke Ball in the corner", "ANTIDOTE", "xy_ball_forest_5", name="an Antidote"),
}
# (the rival's Poke Ball: X's gift, given as the one ball it is)
for _o in FOREST_PEOPLE[5][:2]:
    _o["event"].update({"gift_item": {"balls": 1}, "flag": "xy_forest_ball"})
FOREST_SCENES = [
    {"trigger": {"zone": [32, 64, 37, 67]}, "condition": ["not:xy_forest_entered"], "flag": "xy_forest_entered",
     "cast": [{"sheet": "kx_shauna.png", "from": [34, 69], "to": "player",
               "lines": ["Shauna: Wait up! Let's walk through together. I bet something exciting happens if I stick with you!",
                         "Shauna: Oh, and look what I found! Here, it's for you. A Paralyze Heal!",
                         "Shauna: If your Pokemon get hurt, come and find me. I'll be around!"],
               "then": "event:xy_forest_paralyze_heal", "leave": [20, 40]}]},
    {"trigger": {"zone": [1, 8, 6, 12]}, "condition": ["xy_forest_entered", "not:xy_forest_done", BOY],
     "flag": "xy_forest_done",
     "cast": [{"sheet": "kx_serena.png", "from": [3, 4], "to": "player", "stay": True,
               "lines": ["Serena: So you got here first. Seems my new neighbour has a lot of potential."]},
              {"sheet": "kx_tierno.png", "from": [2, 4], "to": "player", "stay": True,
               "lines": ["Tierno: Pokemon move so well! I want to dance like that!",
                         "Trevor: Tierno... could you think about something besides how Pokemon move, for once?",
                         "Shauna: We're all here! Let's go to Santalune City!"], "leave": [3, 0]},
              {"as": 0, "leave": [3, 0]}]},
    {"trigger": {"zone": [1, 8, 6, 12]}, "condition": ["xy_forest_entered", "not:xy_forest_done", GIRL],
     "flag": "xy_forest_done",
     "cast": [{"sheet": "kx_calem.png", "from": [3, 4], "to": "player", "stay": True,
               "lines": ["Calem: So you're the first to arrive. My new neighbour has a lot of potential."]},
              {"sheet": "kx_tierno.png", "from": [2, 4], "to": "player", "stay": True,
               "lines": ["Tierno: Pokemon move so well! I want to dance like that!",
                         "Trevor: Tierno... could you think about something besides how Pokemon move, for once?",
                         "Shauna: We're all here! Let's go to Santalune City!"], "leave": [3, 0]},
              {"as": 0, "leave": [3, 0]}]},
]
SANTALUNE_FOREST = route(
    286, FOREST_PEOPLE, {15: ["SANTALUNE FOREST", "Keep an eye out for dropped items!"]},
    exits={"v": ("KALOS_ROUTE_2", [(x, 70) for x in range(32, 37)]), "^": ("KALOS_ROUTE_3", [(x, 2) for x in range(1, 6)])},
    trainers={12: ("Lass Anna", 3), 13: ("Lass Lise", 3), 14: ("Youngster Joey", 3)}, scenes=FOREST_SCENES)

# ----------------------------------------------------------------------------------------------------------- Route 3
# Zone 260 (Ouvert Way): out of the forest (south-east, warp 0) to Santalune City (north). Your friends talk plans just
# outside the forest; your rival hands out the Adventure Rules, then everyone goes their own way.
ROUTE_3_SCENES = [
    {"trigger": "enter", "condition": ["xy_forest_done", "not:xy_route3_rules", BOY], "flag": "xy_route3_rules",
     "cast": [{"sheet": "kx_serena.png", "from": [23, 29], "to": "player", "stay": True,
               "lines": ["Shauna: What are you all going to do now?",
                         "Trevor: Look for Pokemon, of course! The professor asked us to fill the Pokedex, and different Pokemon live in different places.",
                         "Serena: I'm going to Santalune City's Gym to battle the Gym Leader. That's how Trainers find out how good they really are.",
                         "Shauna: Wow! You sure know a lot!",
                         "Serena: My mom and dad taught me a lot. Here: I wrote down ten tips every Trainer should know. The Adventure Rules!",
                         "Serena: If something puzzles you, look in those."],
               "then": "event:xy_adventure_rules", "leave": [4, 0]}]},
    {"trigger": "enter", "condition": ["xy_forest_done", "not:xy_route3_rules", GIRL], "flag": "xy_route3_rules",
     "cast": [{"sheet": "kx_calem.png", "from": [23, 29], "to": "player", "stay": True,
               "lines": ["Shauna: What are you all going to do now?",
                         "Trevor: Look for Pokemon, of course! The professor asked us to fill the Pokedex, and different Pokemon live in different places.",
                         "Calem: I'm going to Santalune City's Gym to take on the Gym Leader. That's how Trainers test their strength.",
                         "Shauna: Wow! You sure know a lot!",
                         "Calem: I learned a lot from others. Here: ten tips every Trainer should know. The Adventure Rules.",
                         "Calem: Look in those if you're ever confused."],
               "then": "event:xy_adventure_rules", "leave": [4, 0]}]},
]
ROUTE_3 = route(
    260, {0: _say("Girl by the path", "They say having Pokemon at your side broadens your horizons. What could that mean?"),
          6: _ball("Poke Ball below the ledge", "SUPER_POTION", "xy_ball_route3_1", name="a Super Potion"),
          7: _ball("Poke Ball by the north exit", "REVIVE", "xy_ball_route3_2", name="a Revive"),
          8: _ball("Poke Ball across the pond", "DAWN_STONE", "xy_ball_route3_3", name="a Dawn Stone")},
    {6: ["ROUTE 3", "Ouvert Way"]},
    edges={53: "SANTALUNE_CITY"}, exits={"v": ("SANTALUNE_FOREST", [(x, 35) for x in range(22, 27)])},
    trainers={10: ("Schoolboy Brighton", 3), 11: ("Preschooler Oliver", 3), 12: ("Preschooler Ella", 3),
              13: ("Schoolgirl Bridget", 3)}, scenes=ROUTE_3_SCENES)

# ---------------------------------------------------------------------------------------------------- Santalune City
# Zones (X): 53 the city; 54 the Pokemon Center; 55 the Gym's front hall, 56 Viola's Gym (up the pole); 57 the
# boutique (walk in, no clothes yet: Jordan 11-29); 58-61 houses; 62 the Trainers' School.
OUTSIDE.update({54: 53, 55: 53, 57: 53, 58: 53, 59: 53, 60: 53, 61: 53, 62: 53})
RINKA = {"text": "Roller Skater Rinka", "action": "EVENT", "_look": "sheet:kx_roller_f.png", "event": {
    "lines": ["Rinka: Hey, stranger! Isn't zooming round town on Roller Skates the best?",
              "Rinka: ...Wait, you don't even own a pair? Then beat me in a battle and they're yours!"],
    "battle": {"name": "Roller Skater Rinka", "class": "ROLLER_SKATER", "sprite": "triathlete_f.png",
               "team": [263], "levels": [7], "rewards": {"balls": 2, "ROLLER_SKATES": 1},
               "dialogue": {"player_won": ["Rinka: W-wow! You might be stronger than a Gym Leader! Here: one spiffy pair of Roller Skates, as promised!",
                                           "Rinka: They snap right onto your shoes. Off you go: glide!"]}},
    "flag": "xy_rinka_skates", "done": ["Rinka: Pokemon or Roller Skates, speed is everything!"]}}
ALEXA_SCENE = {"trigger": {"zone": [16, 4, 22, 7]}, "condition": ["has_bug_badge", "not:xy_alexa"], "flag": "xy_alexa",
               "cast": [{"sheet": "kx_alexa.png", "from": [21, 8], "to": "player",
                         "lines": ["???: Oh, you're one of the kids Professor Sycamore gave a Pokemon to, aren't you?",
                                   "???: And you've a Bug Badge! To beat Viola at your age... you really are something.",
                                   "Alexa: I'm Alexa, a journalist. The Gym Leader you just beat, Viola, is my younger sister.",
                                   "Alexa: Here's something to celebrate your first Badge!",
                                   "Alexa: Switch it on (it's in your Options) and your whole team earns Exp. Points, even those who never battle.",
                                   "Alexa: I work at the big publishing house in Lumiose City. Drop by if you have a scoop for me!"],
                         "leave": [20, 0]}]}
SANTALUNE_PEOPLE = {
    0: _say("Little girl in the square", "Walking through tall grass is so much fun! All kinds of Pokemon jump out at you!"),
    1: _say("Schoolgirl by the cafe", "Pokemon sure are mysterious! I learned all kinds of things at the Trainers' School."),
    2: _say("Schoolgirl on the corner", "Master the type matchups, and even strong opponents will be a breeze!"),
    3: _say("Poke Fan by the gate", "Pokemon love yummy treats just as much as you or me!"),
    6: _say("Man by the Pokemon Center", "Have you peeked into the boutique beside the Pokemon Center? They have lovely hats!"),
    7: _say("Lass by the school", "What can Trainers do to reward their Pokemon for working hard?"),
}
SANTALUNE_SIGNS = {11: ["SANTALUNE CITY", "A traditional city."],
                   12: ["SANTALUNE CITY POKEMON GYM", "Leader: Viola",
                        "The camerawoman who never lets a single smile escape her focus."],
                   13: ["TRAINERS' SCHOOL", "Brush up on Pokemon basics!"],
                   10: ["TRAINER TIPS", "The Pokemon at the top of your list is the first one out in battle!"],
                   14: ["DRINKS", "Cafe au lait - Chocolat chaud - Limonade"]}

GYM_LOBBY = room(55, {0: [_say("Gym guide", "Welcome to Santalune City's Gym, future Champ! Your first Gym, huh? Thrilled? Pumped?",
                                "Hop on that pole there and it'll take you up to the Gym Leader.",
                                "Oh, and everyone in this Gym uses Bug-type Pokemon. Got it?", condition=["not:has_bug_badge"]),
                           _say("Gym guide ", "Whoa-ho-ho! Look at that Bug Badge! Nice, future Champ!",
                                "Heal up at the Pokemon Center, then head to the Pokemon Lab in Lumiose City and show the professor!",
                                condition=["has_bug_badge"])]},
                 {5: ["SANTALUNE CITY POKEMON GYM", "Gym Leader: Viola"],
                  9: ["Viola's photographs are on show in the gallery."],
                  10: ["\"Nectar's Siren Song\"", "Photographer: Viola"], 11: ["\"To Be Evolved\"", "Photographer: Viola"]},
                 box=(14, 19, 27, 33), stairs={(6, 6): ("^", "ROOM:gym")})
GYM = room(56, {0: [{"text": "Gym", "action": "GYM", "_look": "sheet:kx_viola.png", "condition": ["not:has_bug_badge"]},
                    _say("Viola", "Viola: The world you see through a lens, and the world you see with a Pokemon by your side...",
                         "Viola: The same world can look completely different, depending on your view.",
                         condition=["has_bug_badge"])],
                6: _gym_trainer(1, "Lass Charlotte", "LASS", "lass.png", [14, 415], [7, 9],
                                "Lass Charlotte: Caught in the web? Then you're my prey!",
                                "Lass Charlotte: My Bug Pokemon got squashed...", {"14": ["HARDEN", "POISON-STING"], "415": ["GUST"]}),
                7: _gym_trainer(2, "Youngster David", "YOUNGSTER", "youngster.png", [165], [10],
                                "Youngster David: Bug Pokemon are the coolest! Let me show you!",
                                "Youngster David: Aww... I'll catch a stronger Bug next time."),
                8: _gym_trainer(3, "Youngster Zachary", "YOUNGSTER", "youngster.png", [665], [10],
                                "Youngster Zachary: Viola's web is tough to get across, and so am I!",
                                "Youngster Zachary: You got through me... Viola's waiting at the top.",
                                {"665": ["HARDEN", "TACKLE"]})},
           {1: ["Viola's latest photograph: a Vivillon on the wing."]},
           stairs={(16, 3): ("^", "ROOM:gym_lobby"), (16, 60): ("v", "ROOM:gym_lobby")})
_stairstep(GYM, 30)

SANTALUNE = town(
    53, SANTALUNE_PEOPLE, SANTALUNE_SIGNS,
    {54: ("center", "center"), 55: ("gym", "gym_lobby"), 57: ("house", "boutique"), 58: ("house", "house_cafe"),
     59: ("house", "house_badges"), 60: ("house", "house_trade"), 61: ("house", "house_east"), 62: ("house", "school")},
    rooms={
        "center": room(54, {3: {"text": "Nurse", "action": "HEAL"}, 1: {"text": "Shop", "action": "SHOP"},
                            6: {"text": "Shop ", "action": "SHOP"},
                            0: _say("Gardener at the PC", "Pokemon Centers are great! The lady at the counter heals your Pokemon, and that PC keeps the ones you catch."),
                            2: _say("Tierno", "Tierno: Oh, hey! I'm going to teach my Pokemon some sweet new dance moves!",
                                    condition=["not:has_bug_badge"]),
                            7: _say("Girl by the window", "Did you see any Pikachu in Santalune Forest? I really want to be friends with one!"),
                            8: _say("Girl by the window ", "I found my Pikachu in Santalune Forest! Pika, pika!", _look="sheet:kx_lass.png"),
                            9: _say("Woman by the sofa", "Pokemon are easier to catch if you put them to sleep or paralyze them first!")},
                       {}),
        "gym_lobby": GYM_LOBBY,
        "gym": GYM,
        "boutique": room(57, {0: _say("Girl by the hats", "This shop does hats and accessories. Should I get one with a little something on it? I can't decide..."),
                              1: _say("Woman by the mirror", "Every boutique in Kalos stocks something different, you know."),
                              2: _say("Shop assistant", "Welcome! Our new season's collection is still on its way, I'm afraid.",
                                      "Do look around in the meantime!")},
                         {}),
        "house_cafe": room(58, {0: _say("Woman in the kitchen", "When a Pokemon starts evolving and you don't want it to, press B! It gets a surprise and stops."),
                                1: _say("Poke Fan by the table", "If you love your Pokemon, you'll stay close even when it changes its look.",
                                        "You and your partner? Just getting to know each other, I'd say. You'll understand each other much better soon!")},
                           {}),
        "house_badges": room(59, {0: _say("Boy who knows Badges", "So many great Gym Badges to earn in Kalos!",
                                          "With a Bug Badge, Pokemon up to Lv. 30 will obey you without question."),
                                  1: _say("Girl by the shelf", "Santalune's Gym Leader is the fantastic photographer Viola!",
                                          "I'll have to find some Bug Pokemon if I want my pictures shown in the Gym!")},
                             {}),
        "house_trade": room(60, {0: {"text": "Trader", "action": "EVENT", "event": {
                                      "lines": ["Trading Pokemon makes us acquaintances! How about it? Your Bunnelby for my Farfetch'd?",
                                                "Pokemon trade! Off they go, and back they come!"],
                                      "trade": {"want": 659, "give": 83}, "flag": "xy_trade_farfetchd",
                                      "fail": ["What I'm really looking for is a Bunnelby. If you ever find one, come see me!"],
                                      "done": ["Pokemon and their Trainers are like two hearts beating as one. I'll take great care of your Bunnelby!"]}},
                                 1: _say("Boy by the door", "Traded Pokemon grow fast! But without enough Gym Badges, they might not listen to you.", _look="sheet:kx_schoolboy.png"),
                                 2: _say("Poke Fan by the window", "Nothing to buy at the shops? Get more Gym Badges! The more you have, the more you can buy!")},
                            {}),
        "house_east": room(61, {0: _say("Man by the stairs", "I still remember my first adventure: all the way to the next town with my Pokemon. My heart's still racing!"),
                                1: _gift("Grown-up by the window",
                                         ["I'm a real grown-up, you see, so I've picked up lots of Great Balls. Here, I'll share one!"],
                                         "GREAT_BALL", "xy_great_ball_santalune",
                                         ["A Great Ball is just a really great Poke Ball! It makes Pokemon even easier to catch!"])},
                           {}),
        "school": room(62, {3: {"text": "Teacher", "action": "EVENT", "event": {
                                 "lines": ["Teacher: Oho! A new face! Take these with you on your way: an X Attack, and an X Defense!",
                                           "Teacher: They're for battles. Use the right item at the right moment and you can save your partner in a pinch!"],
                                 "gift_item": {"X_ATTACK": 1, "X_DEFENSE": 1}, "flag": "xy_school_gift",
                                 "done": ["Teacher: Knowing your items is half of every battle!"]}},
                            0: _say("Student at the back", "Even when you catch a wild Pokemon, the Pokemon in your team still grow!"),
                            1: _say("Schoolboy by the desk", "Type matchups... Water beats Fire, Fire beats Grass, and Grass beats Water. Right!"),
                            2: _say("Schoolgirl at the board", "Your Pokemon are holding items, right? You know what you're doing!"),
                            4: _say("Girl by the shelf", "Moves have types too! When a Pokemon uses a move of its own type, the move gets stronger!")},
                       {1: ["The whiteboard explains status problems.",
                            "POISON: loses HP as it battles, even after. Cure it with an Antidote.",
                            "PARALYSIS: slower, and sometimes can't move. Paralyze Heal.",
                            "SLEEP: can't attack until it wakes. Awakening.",
                            "BURN: weaker attacks, loses HP. Burn Heal.  FROZEN: can't move at all. Ice Heal."]}),
    },
    edges={261: "KALOS_ROUTE_4", 285: "KALOS_ROUTE_22", 260: "KALOS_ROUTE_3"},
    extra_people=[(54, 4, RINKA)],
    scenes=[ALEXA_SCENE],
)

# ----------------------------------------------------------------------------------------------------------- Route 4
# Zone 261 (Parterre Way): the garden road north from Santalune to Lumiose's gate (X's warp to zone 70; Lumiose is
# batch 2). Sina and Dexio wait by the gate to take you to the professor's lab.
ROUTE_4_SCENES = [
    {"trigger": {"zone": [13, 11, 22, 12]}, "condition": ["not:xy_sina_dexio"], "flag": "xy_sina_dexio",
     "cast": [{"sheet": "kx_sina.png", "from": [16, 6], "to": "player", "stay": True,
               "lines": ["???: Hello there! Have you ever heard of a Pokemon called Flabebe?",
                         "???: It's a Fairy-type Pokemon! Fairy is a new type, only just classified, and it turned the whole type-matchup chart on its head!",
                         "Sina: I'm Sina! It's a beautiful name for a beautiful lady!"]},
              {"sheet": "kx_dexio.png", "from": [18, 6], "to": "player", "stay": True,
               "lines": ["Dexio: I'm Dexio. Two years ago, Professor Sycamore gave me a Pokedex. You could call me a veteran.",
                         "Dexio: We're battling Fairy-type Pokemon against the other types, at the professor's request.",
                         "Dexio: The lab is in Lumiose City, just through this gate. We'll show you the way. Come along!"]}]},
]
ROUTE_4 = route(
    261, {8: _say("Sina", "Sina: Lumiose City is just through that gate! Come on!", condition=["xy_sina_dexio"]),
          9: _say("Dexio", "Dexio: The professor is expecting you.", condition=["xy_sina_dexio"]),
          1: _ball("Poke Ball in the east maze", "SUPER_POTION", "xy_ball_route4_1", name="a Super Potion"),
          2: _ball("Poke Ball in the west maze", "REPEL", "xy_ball_route4_2", name="a Repel"),
          3: _ball("Poke Ball in the east maze ", "GREAT_BALL", "xy_ball_route4_3", name="a Great Ball"),
          4: _ball("Poke Ball in the west maze ", "ANTIDOTE", "xy_ball_route4_4", name="an Antidote"),
          5: _ball("Poke Ball in the flowerbed", "POISON_BARB", "xy_ball_route4_5", name="a Poison Barb"),
          6: _ball("Poke Ball in the north-west", "NET_BALL", "xy_ball_route4_6", name="a Net Ball"),
          7: _ball("Poke Ball in the north-east", "ETHER", "xy_ball_route4_7", name="an Ether")},
    {3: ["PERLE FOUNTAIN", "Acceptance creates harmony."]},
    edges={53: "SANTALUNE_CITY"}, exits={"^": ("LUMIOSE_GATE_SOUTH", [(x, 1) for x in range(16, 19)])},
    trainers={10: ("Roller Skater Roland", 3), 11: ("Roller Skater Calida", 3), 12: ("Poke Fan Gabe", 3),
              13: ("Poke Fan Agnes", 3), 14: ("Gardener Wheaton", 3), 15: ("Gardener Fabian", 3),
              16: ("Gardener Grover", 3), 17: ("Preschooler Adrian", 3), 18: ("Preschooler Mia", 3)},
    scenes=ROUTE_4_SCENES)

# ---------------------------------------------------------------------------------------------------------- Route 22
# Zone 285 (Detourner Way): east from Santalune to the gate for Lumiose (X's warp to zone 321). Only its open part for
# now: south of the river (the Ace Trainers, the Chamber of Emptiness's side) needs Surf - shut off till that batch.
ROUTE_22 = _wall_from(route(
    285, {2: _say("Rising Star by the trees", "Want to raise a weak Pokemon fast? Put it at the top of your team, then switch it out for a strong one as soon as the battle starts!"),
          3: _say("Rising Star by the bank", "I was Grace's biggest fan, the famous Rhyhorn racer! I followed her races all over the world!"),
          4: _say("Rising Star by the ledge", "See this little ledge? Jump it for a shortcut!",
                  "But it's one way! Hop over by accident and you'll have to go the long way back."),
          5: _ball("Poke Ball between the ledges", "SUPER_POTION", "xy_ball_route22_1", name="a Super Potion"),
          6: _ball("Poke Ball by the west exit", "ELIXIR", "xy_ball_route22_2", name="an Elixir")},
    {1: ["ROUTE 22", "Detourner Way"], 4: ["TRAINER TIPS", "In battle, check your moves' power and accuracy before you choose!"]},
    edges={53: "SANTALUNE_CITY"}, exits={">": ("LUMIOSE_CITY", [(66, y) for y in range(25, 30)])},
    trainers={13: ("Lass Elin", 3), 14: ("Lass Elsa", 3), 16: ("Rising Star Loic", 3), 17: ("Rising Star Louise", 3),
              18: ("Schoolboy Rabbie", 3), 19: ("Schoolgirl Mackenzie", 3)}), 35)

# ====================================================================================================== batch 2 (11-29)
# Lumiose City, first visit (X's south side: a blackout keeps the north and the avenues shut). As X splits it (Jordan
# 11-29): South Boulevard's two zones from X's rails (63: from Route 4's gate round to the Lab and the Center; 64: the west
# side, Cafe Soleil, round to Route 5's gate), each a walked town; the gates are places of their own. The avenues' and
# North Boulevard's mouths are left shut (the blackout), as X has them on a first visit; Vernal Avenue and the rest of the
# plaza grid come with batch 7, with the north.
LOOK.update({6: "kx_sycamore.png", 10: "kx_diantha.png", 23: "kx_lysandre.png", 53: "kx_backpacker.png",
             62: "kx_clerk.png", 95: "kx_scientist_f.png", 96: "kx_scientist_m.png", 119: "kx_mr_bonding.png",
             49: "kx_waitress.png", 114: "kx_gentleman.png", 58: "kx_punk_f.png", 65: "kx_stylist_1.png",
             85: "kx_tourist_m.png", 101: "kx_man_1.png", 102: "kx_beauty.png", 166: "kx_woman.png", 88: "kx_man.png",
             92: "kx_beauty_t.png"})
OUTSIDE.update({75: 63, 83: 63, 86: 63, 88: 63, 107: 63, 141: 63, 124: 64, 125: 64, 142: 64, 91: 64, 144: 64})
LAB_DONE = ["xy_lab_done"]


def gate(z, people, exits, scenes=None):
    """A gate building as its own place (X's gates hold story: Dexio's TM, Mr. Bonding): the room's tiles, its two ways
    out ({char: (area, [(x, y)...])}) straight onto the places either side."""
    g = _geo(z)
    rows, ppl, sg = _place(g, people, {})
    out = {}
    for ch, (target, tiles) in exits.items():
        for x, y in tiles:
            rows[y][x] = ch
        out[ch] = target
    m = {"theme": "room", "art": ["".join(r) for r in rows], "exits": out, "buildings": {}, "roofs": _picture(g),
         "people": ppl, "signs": sg, "rooms": {}, "inside": {}, "edge_to": {}}
    if scenes:
        m["scenes"] = scenes
    return m


# ------------------------------------------------------------------------------------------- the gate from Route 4 (70)
GATE_SOUTH = gate(
    70, {0: _say("Backpacker", "Lumiose is the biggest city in Kalos... and there's still so much of it I haven't seen."),
         1: _say("Gate guard", "Welcome to Lumiose City, the City of Light!"),
         2: _say("Sina", "Sina: Right through this gate and you're in Lumiose! Go on!", condition=["xy_dexio_tm"]),
         3: _say("Dexio", "Dexio: The lab is on South Boulevard. Sina will show you.", condition=["xy_dexio_tm"])},
    {"^": ("LUMIOSE_CITY", [(x, 0) for x in range(4, 7)]), "v": ("KALOS_ROUTE_4", [(x, 15) for x in range(4, 7)])},
    scenes=[{"trigger": "enter", "condition": ["xy_sina_dexio", "not:xy_dexio_tm"], "flag": "xy_dexio_tm",
             "cast": [{"sheet": "kx_dexio.png", "from": [6, 5], "to": "player", "stay": True,
                       "lines": ["Dexio: So, how are you and your partner getting along? ...I can tell. You're close already.",
                                 "Dexio: Then this is for you: TM274, Return. The stronger your bond, the stronger the move."],
                       "then": "event:xy_dexio_tm"}]}])

# ----------------------------------------------------------------------------------- South Boulevard, east half (63)
LAB = room(83, {6: _say("Receptionist", "Welcome to the Sycamore Pokemon Laboratory. The professor researches Pokemon Evolution."),
                0: _say("Assistant by the shelves", "The professor has taught so many people about Pokemon!"),
                7: _say("Dexio", "Dexio: The professor is on the third floor. Hop in the lift!", condition=["not:xy_lab_done"])},
           {}, stairs={(9, 1): ("g", "ROOM:lab_3f"), (13, 1): ("h", "ROOM:lab_2f")},
           scenes=[{"trigger": "enter", "condition": LAB_DONE + ["not:xy_met_lysandre", cond], "flag": "xy_met_lysandre",
                    "cast": [{"sheet": "kx_lysandre.png", "from": [4, 9], "to": "player",
                              "lines": ["???: Ah, and here is one of them now... You have a Pokedex from the professor.",
                                        "???: How wonderful. You are one of the chosen ones.",
                                        "Lysandre: I am Lysandre. I've learned all I can about Pokemon, to help build a brighter future.",
                                        "Lysandre: Professor Sycamore has taught me so much. This world must become a better place...",
                                        "Lysandre: ...and those chosen to make it so must work tirelessly. My wish? A more beautiful world.",
                                        "Lysandre: I'll be off. Give the professor my best."], "leave": [11, 12]},
                             {"sheet": "kx_sina.png", "from": [5, 10], "leave": [10, 12],
                              "lines": ["Sina: ...I wonder what kind of beautiful world Lysandre wants."]},
                             {"sheet": sheet, "from": [10, 4], "to": "player", "leave": [12, 12],
                              "lines": ["%s: There's something I want to talk to you about. I'll wait for you at Cafe Soleil, neighbour!" % who]}]}
                   for cond, sheet, who in ((BOY, "kx_serena.png", "Serena"), (GIRL, "kx_calem.png", "Calem"))])
LAB_2F = room(84, {1: _gift("Scientist by the plants", ["Being with Pokemon all the time is how you become good friends. Please use these!"],
                            "LUXURY_BALL", "xy_lab_luxury",
                            ["A Pokemon caught in a Luxury Ball becomes friendly more quickly."], count=5),
                   0: _say("Researcher", "The professor studies Evolution and change. They say he learned a lot from Professor Rowan in Sinnoh."),
                   2: [_say("Inventor", "I'm developing a tool for my research. It's hard work! Please be patient.",
                            condition=["not:beat_kalos_champion"]),
                       _gift("Inventor", ["Oh, the Champion! Perfect timing - my tool is finished at last!",   # (X: the Lab 2F
                                          "It's called the Poke Radar. Use it in tall grass and the grass nearby shakes.",   #  Scientist,
                                          "Keep meeting the same kind of Pokemon and you'll build a chain... and rare ones may turn up!"],  # after the League)
                             "POKE_RADAR", "xy_poke_radar",
                             ["The Poke Radar charges as you walk. Chain the same Pokemon and see what turns up!"],
                             condition=["beat_kalos_champion"])],
                   3: _say("Researcher by the desk", "Some Pokemon look different depending on whether they're male or female."),
                   4: _say("Boy by the machine", "Every Pokemon has an Ability. Some work in battle, some out in the field."),
                   5: _say("Girl by the window", "Battling in perfect step with my favourite Pokemon gives me chills!")},
              {}, stairs={(9, 1): ("g", "ROOM:lab_3f"), (13, 1): ("h", "ROOM:lab")})
SYCAMORE_HELLO = [
    "Sycamore: Fantastic! You're here! Thank you for coming all the way from Vaniville Town.",
    "Sycamore: I'm Professor Sycamore! How is your journey going? Met lots of Pokemon? Let me see your Pokedex...",
    "Sycamore: Well now, you DO have a certain je ne sais quoi! I have a good feeling about you.",
    "Sycamore: When I heard the Rhyhorn racer Grace and her family were moving to Vaniville, I thought: you should have a Pokemon and travel Kalos too!",
]
SHAUNA_LAB = {"sheet": "kx_shauna.png", "from": [18, 12], "to": "player", "stay": True,   # (the encyclopedia's card: she spoke unseen)
              "lines": ["Shauna: Hi, Professor! Sorry to keep you waiting!"]}
LAB_3F_SCENES = [
    {"trigger": "enter", "condition": ["not:xy_sycamore_battled", BOY], "flag": "xy_sycamore_hello",
     "cast": [{"person": "Sycamore", "lines": SYCAMORE_HELLO}, SHAUNA_LAB,
              {"sheet": "kx_serena.png", "from": [19, 12], "to": "player", "stay": True,
               "lines": ["Serena: Sorry to have kept you waiting.",
                         "Sycamore: Fantastic! Now, let's all have a Pokemon battle! And your opponent... shall be me!",
                         "Shauna: A battle in the lab?! Why do YOU get to battle the professor?",
                         "Sycamore: Just so you know, I'm not that tough!"],
               "then": "event:xy_sycamore_battle"}]},
    {"trigger": "enter", "condition": ["not:xy_sycamore_battled", GIRL], "flag": "xy_sycamore_hello",
     "cast": [{"person": "Sycamore", "lines": SYCAMORE_HELLO}, SHAUNA_LAB,
              {"sheet": "kx_calem.png", "from": [19, 12], "to": "player", "stay": True,
               "lines": ["Calem: Sorry to have kept you waiting.",
                         "Sycamore: Fantastic! Now, let's all have a Pokemon battle! And your opponent... shall be me!",
                         "Shauna: A battle in the lab?! Why do YOU get to battle the professor?",
                         "Sycamore: Just so you know, I'm not that tough!"],
               "then": "event:xy_sycamore_battle"}]},
    {"trigger": "enter", "condition": ["xy_sycamore_battled", "not:xy_kanto_starter"], "who": "Sycamore",
     "lines": ["Sycamore: I think I've about figured you out! It'd be fantastic if you took another Pokemon along.",
               "Sycamore: Bulbasaur, Charmander and Squirtle, from the Kanto region. Pick one! One that complements your team, perhaps."],
     "then": "event:xy_kanto_starter"},
    {"trigger": {"zone": [0, 0, 23, 14]}, "condition": ["xy_kanto_starter", "not:xy_lab_done"], "flag": "xy_lab_done",
     "cast": [{"sheet": "kx_tierno.png", "from": [10, 3], "to": "player", "stay": True,
               "lines": ["Tierno: Hi, Professor Sycamore! Huh, everyone's already here.",
                         "Sycamore: Wonderful! Now that we're all here, a few words.",
                         "Sycamore: Be the best Trainer you can be - and have fun travelling with your Pokemon!",
                         "Sycamore: And help me solve the Kalos region's greatest mystery: Mega Evolution, a new kind of Evolution that happens in battle.",
                         "Trevor: Mega Evolution? And the Pokedex?",
                         "Sycamore: Trevor, my lad, if that's what being the best means to you, go out there and complete it!",
                         "Sycamore: If you're looking into Mega Evolution, try Camphrier Town. A town with a lot of history - you might find a hint there.",
                         "Sycamore: Out there you'll meet Pokemon and people with all sorts of ways of living. Accept them, and think about what really matters."],
               "leave": [10, 1]},
              {"sheet": "kx_trevor.png", "from": [11, 3], "to": "player", "leave": [12, 1],
               "lines": ["Trevor: Oh! Uh... I'll complete the Pokedex, then!"]}]},
]
LAB_3F = room(85, {4: [_say("Sycamore", "Sycamore: Fantastic! Make yourself at home.", condition=["not:xy_lab_done"]),
                       _say("Sycamore ", "Sycamore: Mega Evolution is waiting to be understood. Camphrier Town might hold a hint!",
                            condition=LAB_DONE)],
                   0: _gift("Scientist by the desk", ["The professor asked me to give you this: TM057, False Swipe!",
                                                      "It leaves a Pokemon with 1 HP instead of knocking it out. Great for catching!"],
                            "TM057", "xy_false_swipe", ["False Swipe never knocks a Pokemon out. Handy, isn't it?"],
                            condition=LAB_DONE)},
              {}, stairs={(9, 1): ("g", "ROOM:lab_2f"), (13, 1): ("h", "ROOM:lab")}, scenes=LAB_3F_SCENES)
LUMIOSE_SCENES = [
    {"trigger": "enter", "condition": ["xy_dexio_tm", "not:xy_lumiose_arrived"], "flag": "xy_lumiose_arrived",
     "cast": [{"sheet": "kx_sina.png", "from": [130, 62], "to": "player",
               "lines": ["Sina: Welcome to Lumiose, the City of Light! The professor's lab is along South Boulevard. Follow me that way!",
                         "Sina: I'll wait in front of the lab for you!"], "leave": [47, 72]}]},
]
LUMIOSE_SOUTH = town(
    63, {11: _say("Tourist", "Pokemon Centers look the same everywhere... but Lumiose's somehow looks so fashionable!"),
         10: _say("Man by the restaurant", "Over here! You can enjoy battles and food at this restaurant!")},
    {},
    {75: ("center", "center"), 83: ("lab", "lab"), 86: ("house", "transport"), 88: ("house", "cafe_introversion"),
     107: ("house", "pr_studio"), 141: ("house", "le_nah"), 70: ("gate", None, "LUMIOSE_GATE_SOUTH")},
    rooms={
        "center": room(75, {4: {"text": "Nurse", "action": "HEAL"}, 10: {"text": "Shop", "action": "SHOP"},
                            11: {"text": "Shop ", "action": "SHOP"},
                            0: _say("Backpacker by the window", "So many moves! Pokemon learn new ones as they level up - I always try them straight away!"),
                            2: _say("Lass by the sofa", "With the Exp. Share on, your whole team gets Exp. Points, even those that never battle!")},
                       {}),
        "lab": LAB, "lab_2f": LAB_2F, "lab_3f": LAB_3F,
        "transport": room(86, {4: [_say("Clerk", "Welcome to the Lumiose Transportation Office!",
                                        "The Gogoat Shuttle, the Lumi Cabs and the TMV are all stopped by the blackout, I'm afraid.",
                                        condition=["not:kalos_power_plant_cleared"]),
                                   _say("Clerk", "Welcome to the Lumiose Transportation Office!",
                                        "The power's back, so the Lumi Cabs are running again - hail one by the boulevards!",
                                        condition=["kalos_power_plant_cleared"])],
                               3: _say("Woman by the map", "Lumiose is so big... the cabs make it easy to get around. When they're running!")},
                          {}),
        "cafe_introversion": room(88, {1: _say("Quiet man", "This is a cafe for shy people who still love to talk to others."),
                                       0: _say("Man by the wall", "Trading Pokemon with someone you've never met... it's wonderful..."),
                                       5: _say("Woman at the table", "A Pokemon from someone I passed by came and played with mine once!")},
                                  {}),
        "pr_studio": room(107, {0: _say("Studio clerk", "Welcome to the PR Video Studio! We make promotional videos for Trainers.",
                                        "Our cameras are being serviced right now - come back another time!"),
                                1: _say("Gardener by the set", "I hope my video gets seen by lots of people!"),
                                2: _say("Man on the set", "Ten seconds of pure me. That's what a PR video is!"),
                                6: _say("Stylist", "You'd look great on camera, you know!"),
                                7: _say("Woman by the door", "Making my own video! It's a dream come true!")},
                           {}),
        "le_nah": room(141, {2: _say("Gentleman at the table", "We're enjoying the flavours and the atmosphere. And looking good doing it."),
                             8: _say("Waiter", "So what if we've only one star? We'll be the best one-star restaurant there is!"),
                             9: _say("Diner", "The heart of a Double Battle is the bond between two Pokemon.")},
                        {}),
    },
    edges={64: "LUMIOSE_SOUTH_WEST"},
    scenes=LUMIOSE_SCENES,
    extra_people=[(45, 72, _say("Sina", "Sina: This is the Sycamore Pokemon Lab! In you go!", condition=["xy_lumiose_arrived", "not:xy_lab_done"], _look="sheet:kx_sina.png")),
                  (47, 72, _say("Dexio", "Dexio: The professor can't wait to meet you.", condition=["xy_lumiose_arrived", "not:xy_lab_done"], _look="sheet:kx_dexio.png")),
                  (57, 54, _say("Guard", "I'm sorry. There's a blackout - you can't go any farther until it's fixed.", _look="sheet:kx_man.png"))],
)

# ----------------------------------------------------------------------------------- South Boulevard, west half (64)
CAFE_SOLEIL_CAST = lambda rival, sheet: [   # noqa: E731
    {"sheet": "kx_lysandre.png", "from": [8, 2], "stay": True,
     "lines": ["%s: Oh, it's Lysandre... and is that Diantha? Lysandre heads Lysandre Labs - they made the Holo Caster." % rival,
               "%s: And Diantha's one of the most famous movie stars in the world!" % rival,
               "Lysandre: You were wonderful as a young girl in your first film. Wouldn't you rather stay young and beautiful forever?"]},
    {"sheet": "kx_diantha.png", "from": [6, 3], "stay": True,
     "lines": ["Diantha: What a strange question. Why would I want to play the same roles forever?",
               "Diantha: Everything changes. I want to change too - I look forward to new roles as I grow older.",
               "Lysandre: Everything beautiful should stay that way forever. I can't bear to watch the world grow uglier.",
               "Lysandre: ...Oh. Hello. This is Diantha: she gives her life to making others happy. If only everyone were like her.",
               "Lysandre: If you'll excuse me."]},
    {"as": 0, "leave": [6, 12]},
    {"as": 1, "lines": ["Diantha: And who are you two? ...A Trainer myself, in my free time. I look forward to battling you someday!"],
     "leave": [6, 13]},
    {"sheet": sheet, "from": [7, 9], "to": "player",
     "lines": ["%s: Oh, right! I wanted to ask you something, neighbour." % rival,
               "%s: How about a competition - you and me - to see who ends up stronger? Just so you know, I won't lose." % rival],
     "leave": [6, 13]},
]
CAFE_SOLEIL = room(125, {6: _say("Woman by the window", "This cafe is Diantha's favourite! I come every day hoping to see her..."),
                         2: _say("Man with the espresso", "The only thing that matters about espresso is whether it's delicious."),
                         5: _say("Waitress", "Lysandre's gathering young people to help society, I hear.")},
                   {},
                   scenes=[{"trigger": "enter", "condition": ["xy_met_lysandre", "not:xy_cafe_soleil", BOY], "flag": "xy_cafe_soleil",
                            "cast": CAFE_SOLEIL_CAST("Serena", "kx_serena.png")},
                           {"trigger": "enter", "condition": ["xy_met_lysandre", "not:xy_cafe_soleil", GIRL], "flag": "xy_cafe_soleil",
                            "cast": CAFE_SOLEIL_CAST("Calem", "kx_calem.png")}])
LUMIOSE_SOUTH_W = town(
    64, {5: _say("Boy on the corner", "Huh? Have you been to the cafe already?")},
    {},
    {125: ("house", "cafe_soleil"), 124: ("house", "salon"), 142: ("house", "shutterbug"), 91: ("house", "office_west"),
     144: ("house", "office_south"), 71: ("gate", None, "LUMIOSE_GATE_WEST")},
    rooms={
        "cafe_soleil": CAFE_SOLEIL,
        "salon": room(124, {0: _say("Stylist", "Welcome to Coiffure Clips! We're fully booked today, I'm afraid - do come back!"),
                            1: _say("Customer", "They do the perfect cut here. I come every month.")},
                      {}),
        "shutterbug": room(142, {0: _say("Photographer", "Our customers love taking photos - and having theirs taken!"),
                                 1: _say("Boy with a camera", "Long lens or short? Long, of course! You can zoom right in on far-off things."),
                                 2: _say("Gentleman", "Focal length decides what's in focus. Photography is a science!"),
                                 7: _say("Girl by the window", "I'm hopeless at photography... but I love getting my picture taken!")},
                            {}),
        "office_west": room(91, {0: _say("Receptionist", "The lift takes you up to the floor where they study how to catch Pokemon."),
                                 1: _say("Gardener in the lobby", "Give a Pokemon a Miracle Seed to hold, and its Grass-type moves get stronger.")},
                            {}),
        "office_south": room(144, {0: _gift("Receptionist", ["Hello. How are you and your Pokemon? Here, take this. A Quick Claw!"],
                                            "QUICK_CLAW", "xy_quick_claw", ["Even Pokemon of one species each have their own strengths."]),
                                   2: _say("Roller Skater", "There are other cool skaters around Lumiose. Talk to them - you'll love skating even more!"),
                                   5: _say("Woman by the PC", "Pokemon raised by people grow stronger than wild ones.")},
                              {}),
    },
    edges={63: "LUMIOSE_CITY"},
    extra_people=[(42, 94, _rival("Rival", "This way - Cafe Soleil! Come on in.", condition=["xy_met_lysandre", "not:xy_cafe_soleil"])),
                  (10, 4, _say("Guard", "I'm sorry. There's a blackout - you can't go any farther until it's fixed.", _look="sheet:kx_man.png"))],
)

# ------------------------------------------------------------------------------------------- the gate to Route 5 (71)
GATE_WEST = gate(
    71, {0: _say("Gate guard", "Through here is Route 5, Versant Road. It leads to Parfum Palace and Camphrier Town."),
         2: _say("Man by the door", "Sometimes it's nice to take the long way round. You never know what you'll find."),
         3: _say("Woman by the window", "Lost in Lumiose? Pop into a shop and get your bearings!")},
    {">": ("LUMIOSE_SOUTH_WEST", [(15, y) for y in range(4, 7)]), "<": ("KALOS_ROUTE_5", [(0, y) for y in range(4, 7)])},
    scenes=[{"trigger": "enter", "condition": ["not:xy_mr_bonding"], "flag": "xy_mr_bonding",
             "cast": [{"sheet": "kx_mr_bonding.png", "from": [7, 4], "to": "player",
                       "lines": ["???: Hey! Nice to meet you, friend! They call me Mr. Bonding.",
                                 "Mr. Bonding: Pokemon and people grow strong together. Bonds are a power all their own!",
                                 "Mr. Bonding: Well then, I do believe I'll take my leave. Hope to see you around!"],
                       "leave": [15, 5]}]}])

# ====================================================================================================== batch 3 (11-29)
# Route 5, Camphrier Town (Shabboneau Castle), Route 6, Parfum Palace (the Poke Flute), Route 7 (Snorlax, the Day Care,
# the Battle Chateau's welcome, the tag battle), Connecting Cave. X's grids, people and doors; ball contents from
# Serebii's PokeEarth lists, matched by where Serebii says they lie.
LOOK.update({17: "kx_korrina.png", 4105: "mon:448", 4106: "mon:676", 4108: "mon:143", 113: "kx_gentleman.png",
             94: "kx_gentleman.png", 57: "kx_punk_m.png", 100: "kx_tourist_m.png", 51: "kx_tourist_m.png",
             86: "kx_woman_1.png", 87: "kx_woman.png", 123: "kx_gentleman.png", 124: "kx_lady.png", 125: "kx_gentleman.png",
             126: "kx_gentleman.png", 50: "kx_gardener.png", 54: "kx_waitress.png", 66: "kx_backpacker.png",
             83: "kx_man_1.png", 84: "kx_woman.png", 89: "kx_rising_star_m.png", 90: "kx_ace_m.png", 4115: "mon:183"})
OUTSIDE.update({13: 12, 14: 12, 15: 14, 16: 15, 17: 12, 18: 17, 19: 12, 20: 12, 265: 264, 352: 264, 353: 352,
                288: 287, 289: 288, 290: 288, 291: 288, 292: 288, 293: 288, 295: 288, 294: 293, 297: 293, 299: 295,
                301: 294, 302: 288, 330: 329, 332: 329, 333: 329, 331: 333})


def _door(m, x, y, name):
    """A route's door into one of its rooms (dungeon.with_rooms): a door tile and the room it opens."""
    m["art"][y] = m["art"][y][:x] + "D" + m["art"][y][x + 1:]
    m.setdefault("inside", {})["%d,%d" % (x, y)] = name


# ----------------------------------------------------------------------------------------------------------- Route 5
ROUTE_5_SCENES = [
    {"trigger": "enter", "condition": ["not:xy_korrina_met"], "flag": "xy_korrina_met",
     "cast": [{"sheet": "mon:448", "from": [103, 18], "to": "player", "stay": True, "lines": ["Lucario: Carrrr!"]},
              {"sheet": "kx_korrina.png", "from": [101, 16], "to": "player",
               "lines": ["???: Wait! Lucario!! ...Sorry about that! Are you OK?",
                         "???: We were training and it suddenly dashed off. Huh... I think it likes you! Lucario can read auras, you know.",
                         "Korrina: Oops, I never introduced myself! I'm Korrina, the Shalour City Gym Leader.",
                         "Korrina: If you're collecting Badges, we'll battle someday. Lucario and I will be waiting!"],
               "leave": [90, 20]},
              {"as": 0, "leave": [90, 20]}]},
    {"trigger": {"zone": [60, 24, 75, 34]}, "condition": ["xy_korrina_met", "not:xy_r5_tierno"], "flag": "xy_r5_tierno",
     "cast": [{"sheet": "kx_trevor.png", "from": [66, 27], "stay": True,
               "lines": ["Trevor: Pokemon hordes are certainly intense...", "Tierno: Like a whole dance team of Pokemon!"]},
              {"sheet": "kx_tierno.png", "from": [68, 29], "to": "player", "stay": True,
               "lines": ["Tierno: Oh, hey! My dream's the world's best Pokemon dance. Let me show you my moves - battle time!"],
               "then": "event:xy_r5_tierno_battle"}]},
    {"trigger": {"zone": [55, 20, 80, 38]}, "condition": ["xy_r5_tierno_battled", "not:xy_r5_honey"], "flag": "xy_r5_honey",
     "cast": [{"sheet": "kx_trevor.png", "from": [66, 27], "to": "player",
               "lines": ["Trevor: Honey brings out hordes of wild Pokemon. Moves that hit several at once are best against them.",
                         "Trevor: Here, take three. I'll go and complete the Pokedex... seriously!"],
               "then": "event:xy_r5_honey", "leave": [40, 30]},
              {"sheet": "kx_tierno.png", "from": [68, 29], "leave": [40, 32],
               "lines": ["Tierno: Next time I'll have a whole dance team!"]}]},
]
ROUTE_5 = route(
    262, {4: _ball("Poke Ball by the east exit", "SUPER_POTION", "xy_ball_r5_1", name="a Super Potion"),
          5: _ball("Poke Ball above the hill", "TM289", "xy_ball_r5_2", name="TM289 (Hone Claws)"),
          6: _ball("Poke Ball by the flowers", "X_ATTACK", "xy_ball_r5_3", name="an X Attack"),
          8: _ball("Poke Ball south of the skaters", "GREAT_BALL", "xy_ball_r5_4", name="a Great Ball"),
          9: _ball("Poke Ball by the rail", "SUPER_POTION", "xy_ball_r5_5", name="a Super Potion")},
    {7: ["ROUTE 5", "Versant Road"], 6: ["SKATE PARK"],
     5: ["TRAINER TIPS", "Register items you use a lot - one press and they're ready!"]},
    edges={12: "CAMPHRIER_TOWN"}, exits={">": ("LUMIOSE_GATE_WEST", [(117, y) for y in range(17, 20)])},
    trainers={14: ("Backpacker Heike", 3), 15: ("Twins Faith & Joy", 3), 17: ("Rising Star Hamish", 3),
              18: ("Rising Star Tyson", 3), 19: ("Roller Skater Florin", 3), 20: ("Roller Skater Winnie", 3),
              21: ("Youngster Keita", 3), 22: ("Youngster Anthony", 3)},
    scenes=ROUTE_5_SCENES)

# ---------------------------------------------------------------------------------------------------- Camphrier Town
CASTLE_SCENE = {"trigger": "enter", "condition": ["not:xy_castle_done"], "flag": "xy_castle_done",
                "cast": [{"sheet": "kx_shauna.png", "from": [16, 23], "to": "player", "stay": True,
                          "lines": ["Shauna: Hi! Isn't this castle amazing? Well... a bit run-down."]},
                         {"sheet": "kx_gentleman.png", "from": [15, 21], "to": "player", "stay": True,
                          "lines": ["Caretaker: Two visitors! I can't remember the last time we were this busy.",
                                    "Caretaker: This chateau was a lord's manor. The family gave nearly everything away - that's why it's so empty.",
                                    "Shauna: That's it?! Nothing about Mega Evolution?",
                                    "Caretaker: Mega... what?"]},
                         {"sheet": "kx_waitress.png", "from": [15, 25], "to": "player",
                          "lines": ["Maid: Sir! It's back again!",
                                    "Caretaker: Already? Then I'm needed on Route 7. Do look around as long as you like."],
                          "leave": [15, 26]},
                         {"as": 1, "leave": [15, 26]},
                         {"as": 0, "lines": ["Shauna: I wonder what that's about. Let's go to Route 7 too!"], "leave": [15, 26]}]}
CAMPHRIER = town(
    12, {0: _say("Man by the castle road", "Come all this way and not visit Shabboneau Castle?! It's free to go in!"),
         1: _gift("Waitress by the Center", ["Welcome, welcome! Here, take this for your Pokemon!"], "ULTRA_BALL",
                  "xy_camphrier_ultra", ["Tell all your friends to come to Camphrier Town!"]),
         5: _say("Woman by the well", "Shabboneau Castle must look different to you than to me. We're different people, after all."),
         2: _say("Old maid", "No one wishes more than us that we could give Snorlax gobs of Berries, like we used to."),
         3: _ball("Poke Ball south-west", "X_ATTACK", "xy_ball_camphrier_1", name="an X Attack"),
         4: _ball("Poke Ball south of town", "STAR_PIECE", "xy_ball_camphrier_2", name="a Star Piece")},
    {7: ["CAMPHRIER TOWN", "A town where you can taste the ages."], 8: ["SHABBONEAU CASTLE"]},
    {13: ("center", "center"), 14: ("house", "castle"), 17: ("house", "hotel"), 19: ("house", "cassius"),
     20: ("house", "treats")},
    rooms={
        "center": room(13, {3: {"text": "Nurse", "action": "HEAL"}, 9: {"text": "Shop", "action": "SHOP"},
                            0: {"text": "Name Rater", "action": "EVENT", "event": {
                                "lines": ["I'm the official Name Rater! Shall I look at your Pokemon's nicknames?"], "name_rater": True}},
                            1: _say("Stylist", "Are red suits the new hot trend?")},
                       {}),
        "castle": room(14, {}, {4: ["A beautiful display case."]}, links={15: ("^", "ROOM:castle_2f")}, scenes=[CASTLE_SCENE]),
        "castle_2f": room(15, {0: _ball("Poke Ball on the floor", "ESCAPE_ROPE", "xy_ball_castle_1", name="an Escape Rope"),
                               1: _ball("Poke Ball by the shelves", "MAWILITE", "xy_ball_castle_2", name="the Mawilite")},
                          {1: ["Recent magazines line the bookshelf."]},
                          links={14: ("v", "ROOM:castle"), 16: ("^", "ROOM:castle_3f")}),
        "castle_3f": room(16, {}, {2: ["\"Berry Paradise\""], 3: ["\"Shabboneau's Past\""]}, links={15: ("v", "ROOM:castle_2f")}),
        "hotel": room(17, {0: _say("Hotel owner", "Welcome to Hotel Camphrier! I'm the owner, doorman, concierge, bellhop... and right now, the cook."),
                           1: _gift("Sky Trainer in the lobby", ["Since you came all the way to Camphrier Town... take this with you."],
                                    "FULL_HEAL", "xy_hotel_full_heal", ["Battling again and again helps Trainers understand one another."]),
                           2: _say("Fletchling", "Fletchling: Cheep chirp chiirp!")},
                      {}, links={18: ("^", "ROOM:hotel_2f")}),
        "hotel_2f": room(18, {1: _say("Mr. Bonding", "Mr. Bonding: Hello again, friend! Bonds make you stronger - remember that!"),
                              2: _say("Guest", "Lovely and quiet up here.")},
                         {}, links={17: ("v", "ROOM:hotel")}),
        "cassius": room(19, {2: _say("Cassius", "Cassius: Yo! I'm Cassius. I keep the PC Boxes running - Bill over in Kanto asked me to. No, seriously!",
                                     "Cassius: Boxes hold thirty Pokemon each. The more you deposit, the more Boxes you get!"),
                             0: _gift("Punk girl", ["Take this! It's Thief."], "TM018", "xy_tm_thief",
                                      ["Thief steals the target's held item as it hits - if you aren't holding one yourself."]),
                             1: _say("Punk girl by the rack", "Every Pokemon Center PC links to this very server. Wild, huh?")},
                        {3: ["A server rack. There's a PC, too!"]}),
        "treats": room(20, {0: _gift("Maid", ["Tee hee! Here, take this - a Sweet Heart!"], "SWEET_HEART", "xy_sweet_heart",
                                     ["Come back again, now!"]),
                            1: _say("Woman", "The old manor lord was very generous - nothing like the king who lived in the palace."),
                            3: _say("Meowth", "Meowth: Meowha?")},
                       {}),
    },
    edges={262: "KALOS_ROUTE_5", 264: "KALOS_ROUTE_7"},
)

# ----------------------------------------------------------------------------------------------------------- Route 6
ROUTE_6 = route(
    263, {3: _say("Backpacker", "Palais Lane has two faces: this easy stroll, and... well, you'll see on your way back."),
          4: _ball("Poke Ball south-west", "X_SP_ATK", "xy_ball_r6_1", name="an X Sp. Atk"),
          5: _ball("Poke Ball in the east garden", "TM045", "xy_ball_r6_2", name="TM045 (Venoshock)"),
          6: _ball("Poke Ball by the north exit", "ANTIDOTE", "xy_ball_r6_3", name="an Antidote"),
          7: _ball("Poke Ball beside the grass", "X_SPEED", "xy_ball_r6_4", name="an X Speed"),
          9: _ball("Poke Ball in a clearing", "AWAKENING", "xy_ball_r6_5", name="an Awakening"),
          10: _ball("Poke Ball in the west", "ULTRA_BALL", "xy_ball_r6_6", name="an Ultra Ball"),
          11: _ball("Poke Ball by the grass", "PARALYZE_HEAL", "xy_ball_r6_7", name="a Paralyze Heal")},
    {10531: ["ROUTE 6", "Palais Lane"]},
    exits={"^": ("PARFUM_PALACE", [(x, 1) for x in range(36, 43)]), "v": ("KALOS_ROUTE_7", [(x, 75) for x in range(37, 42)])},
    trainers={13: ("Beauty Brigitte", 3), 14: ("Backpacker Jerome", 3), 15: ("Backpacker Roderick", 3),
              16: ("Youngster Jacob", 3), 17: ("Youngster Tyler", 3), 18: ("Tourist Takemi", 3), 19: ("Tourist Mari", 3),
              20: ("Tourist Eriko", 3), 21: ("Tourist Hiroko", 3), 22: ("Poke Fan Family Jan & Erin", 3)})

# ------------------------------------------------------------------------------------------------------ Parfum Palace
PALACE_GATE = {"trigger": {"zone": [28, 30, 38, 36]}, "condition": ["not:xy_palace_fee"], "flag": "xy_palace_fee",
               "cast": [{"sheet": "kx_shauna.png", "from": [34, 37], "to": "player", "stay": True,
                         "lines": ["Shauna: There you are! Let's go and get that Poke Flute!"]},
                        {"sheet": "kx_man_1.png", "from": [30, 31], "to": "player",
                         "lines": ["Gatekeeper: The entrance fee is $1,000 a person.",
                                   "Shauna: It costs money to go in?! ...Fine. Here's ours!",
                                   "Gatekeeper: It goes toward repairing the palace. Probably."],
                         "then": "event:xy_palace_fee"},
                        {"as": 0, "leave": [33, 2]}]}
HALL_SCENE = {"trigger": "enter", "condition": ["not:xy_furfrou_search"], "flag": "xy_furfrou_search",
              "cast": [{"sheet": "kx_pokefan_m.png", "from": [45, 17], "to": "player", "stay": True,
                        "lines": ["Palace owner: Where is it? Where could it be?! My beloved Furfrou has disappeared!",
                                  "Palace owner: After I told it not to go outside and dirty its feet!"]},
                       {"sheet": "kx_shauna.png", "from": [46, 20], "to": "player",
                        "lines": ["Shauna: Let's help find it! Then maybe he'll lend us the Poke Flute. To the garden!"],
                        "leave": [45, 3]},
                       {"as": 0, "leave": [45, 3]}]}
FURFROU = {"text": "Furfrou", "action": "EVENT", "_look": "mon:676", "condition": ["xy_furfrou_search", "not:xy_furfrou_found"],
           "event": {"lines": ["Furfrou: Ouaf!", "Shauna: That path's a dead end! You go round, I'll cover the gap...",
                               "(Furfrou dashes north... and runs straight into Shauna. Got it!)",
                               "Palace owner: My Furfrou! Bless you both. Come to the balcony tonight - you shall see my fireworks!"],
                     "flag": "xy_furfrou_found"}}
BALCONY_SCENE = {"trigger": "enter", "condition": ["xy_furfrou_found", "not:xy_fireworks"], "flag": "xy_fireworks",
                 "cast": [{"sheet": "kx_shauna.png", "from": [7, 2], "to": "player", "stay": True,
                           "lines": ["Shauna: I've never watched fireworks with a friend before...",
                                     "(Fireworks burst over the palace gardens, one after another.)",
                                     "Shauna: That. Was. AMAZING! I'm keeping this one in an album in my heart!"]},
                          {"sheet": "kx_pokefan_m.png", "from": [9, 9], "to": "player", "stay": True,
                           "lines": ["Palace owner: My wonderfrou fireworks show! For my Furfrou, of course.",
                                     "Shauna: Um... could we borrow the Poke Flute? A Snorlax is blocking Route 7.",
                                     "Palace owner: Butler, give them that dusty old flute."],
                           "then": "event:xy_poke_flute", "leave": [9, 9]}]}
PALACE = town(
    287, {0: _say("Punk by the fountain", "Old buildings matter more than people living now? Tch!"),
          5: _say("Tourist", "I wonder how much money it takes to build a palace like that."),
          6: _say("Tourist ", "I'd like to live in that kind of palace!"),
          7: _gift("Tourist on the path", ["Hey, Trainer! I'll share an Oran Berry with you."], "ORAN_BERRY", "xy_palace_oran",
                   ["Give an Oran Berry to a Pokemon to hold, and it eats it in battle when it needs it!"]),
          4: _ball("Poke Ball north-west", "GUARD_SPEC", "xy_ball_palace_1", name="a Guard Spec.")},
    {10441: ["PARFUM PALACE"]},
    {288: ("house", "hall")},
    rooms={
        "hall": room(288, {5: _say("Butler", "Welcome to Parfum Palace."),
                           2: _say("Backpacker by the stairs", "Whoa... look at that ceiling!"),
                           0: _say("Guide", "This palace was built by a king who wished to show his power to all."),
                           1: _say("Guide ", "Kings of old held Pokemon battles in these halls.")},
                     {}, links={302: ("^", "ROOM:garden"), 289: ("g", "ROOM:room_w1"), 290: ("h", "ROOM:room_w2"),
                                291: ("i", "ROOM:room_e1"), 292: ("j", "ROOM:room_e2"), 293: ("<", "ROOM:wing_w"),
                                295: (">", "ROOM:wing_e")}, scenes=[HALL_SCENE]),
        "room_w1": room(289, {0: _say("Gentleman", "Great parents don't guarantee great children. Often the opposite!"),
                              1: _say("Lady", "The owner only inherited the palace, you know. He didn't earn it.")},
                        {}, links={288: ("v", "ROOM:hall")}),
        "room_w2": room(290, {}, {}, links={288: ("v", "ROOM:hall")}),
        "room_e1": room(291, {0: _say("Poke Fan", "This room was a waiting room for Pokemon before their battles."),
                              1: _say("Girl", "Pokemon just waited here calmly? Pokemon are so funny!")},
                        {}, links={288: ("v", "ROOM:hall")}),
        "room_e2": room(292, {1: _say("Beauty", "This room was once covered in gold and silver works, jewels and medals!")},
                        {}, links={288: ("v", "ROOM:hall")}),
        "wing_w": room(293, {2: _say("Rising Star", "The view from the balcony is absolutely stunning!"),
                             4: _say("Tourist", "I wonder if Pokemon slept in this bed...")},
                       {}, links={288: (">", "ROOM:hall"), 294: ("^", "ROOM:corridor"), 297: ("g", "ROOM:library")}),
        "library": room(297, {1: _ball("Poke Ball in the back room", "AMULET_COIN", "xy_ball_palace_2", name="an Amulet Coin"),
                              0: _say("Scholar", "They say a forbidden tome once held the secret of bringing Pokemon back to life...")},
                        {}, links={293: ("v", "ROOM:wing_w")}),
        "wing_e": room(295, {1: _say("Woman by the mirrors", "The hallway mirrors make it look like there are two balconies!"),
                             0: _say("Girl", "These chairs are absolutely chairrific!")},
                       {}, links={288: ("<", "ROOM:hall"), 294: ("^", "ROOM:corridor")}),
        "corridor": room(294, {}, {}, links={293: ("<", "ROOM:wing_w"), 295: (">", "ROOM:wing_e"), 301: ("^", "ROOM:balcony")}),
        "balcony": room(301, {}, {}, links={294: ("v", "ROOM:corridor")}, scenes=[BALCONY_SCENE]),
        "garden": room(302, {0: _say("Gardener", "The hedges are trimmed every single day."),
                             4: _say("Gardener ", "Those hedges make a maze. Easy to get lost!"),
                             13: _say("Beauty", "I could stroll these gardens all day."),
                             10: _ball("Poke Ball in the maze", "HM_CUT", "xy_ball_palace_cut", name="HM01 (Cut)"),
                             8: _ball("Poke Ball at the maze's edge", "SUPER_POTION", "xy_ball_palace_3", name="a Super Potion"),
                             6: _ball("Poke Ball by the hedges", "ANTIDOTE", "xy_ball_palace_5", name="an Antidote"),
                             7: _ball("Poke Ball in the east", "REVIVE", "xy_ball_palace_4", name="a Revive")},
                        {}, links={288: ("v", "ROOM:hall")}, extra_people=[(23, 36, FURFROU)]),
    },
    scenes=[PALACE_GATE],
)
for (x, y) in ((3, 71), (4, 71), (5, 71)):   # (the way back down Route 6: X's avenues south are rail strips that
    #  don't join up on the walk grid, so the forecourt's south-west corner leads straight onto Route 6)
    PALACE["art"][y] = PALACE["art"][y][:x] + "v" + PALACE["art"][y][x + 1:]
PALACE["exits"]["v"] = "KALOS_ROUTE_6"

# ----------------------------------------------------------------------------------------------------------- Route 7
SNORLAX_SCENE = {"trigger": {"zone": [138, 19, 152, 27]}, "condition": ["xy_castle_done", "not:xy_snorlax_seen"],
                 "flag": "xy_snorlax_seen",
                 "cast": [{"sheet": "kx_gentleman.png", "from": [149, 22], "to": "player", "stay": True,
                           "lines": ["Caretaker: Here we go again. It's sleeping so soundly the end of the world wouldn't wake it.",
                                     "Caretaker: We used to wake it with the Poke Flute... but the palace owner took it."]},
                          {"sheet": "kx_shauna.png", "from": [146, 22], "to": "player",
                           "lines": ["Shauna: Then we just go and get it! Parfum Palace is up Route 6. Come on!"],
                           "leave": [173, 13]},
                          {"as": 0, "leave": [149, 22]}]}
MULTI_SCENE = [{"trigger": {"zone": [30, 18, 50, 28]}, "condition": ["route7_boss_defeated", "not:xy_r7_multi", cond],
                "flag": "xy_r7_multi",
                "cast": [{"sheet": sheet, "from": [40, 22], "to": "player", "stay": True,
                          "lines": ["%s: Let's all have a Pokemon battle! You and me against Tierno and Trevor." % who,
                                    "%s: We're neighbours - I thought we'd make a good team." % who],
                          "then": "event:xy_r7_multi"}]}
               for cond, sheet, who in ((BOY, "kx_serena.png", "Serena"), (GIRL, "kx_calem.png", "Calem"))]
ROUTE_7 = route(
    264, {8: _ball("Poke Ball by the flowers", "X_SP_DEF", "xy_ball_r7_1", name="an X Sp. Def"),
          9: _ball("Poke Ball by the cave", "TINY_MUSHROOM", "xy_ball_r7_2", name="a Tiny Mushroom"),
          10: _ball("Poke Ball in the yellow flowers", "PP_UP", "xy_ball_r7_3", name="a PP Up"),
          11: _ball("Poke Ball near the cave", "TINY_MUSHROOM", "xy_ball_r7_4", name="a Tiny Mushroom"),
          12: _ball("Poke Ball north of the bridge", "HEAL_BALL", "xy_ball_r7_5", name="a Heal Ball"),
          22: _say("Grower", "Snorlax used to eat our Berries all day... then sleep right on the bridge.")},
    {27: ["ROUTE 7", "Riviere Walk"], 28: ["POKEMON DAY CARE", "We take care of your precious Pokemon."],
     29: ["BATTLE CHATEAU", "Show your strength with a title!"], 30: ["CONNECTING CAVE AHEAD", "The shortcut to Cyllage City."],
     31: ["CONNECTING CAVE AHEAD", "The shortcut to Ambrette Town."]},
    edges={12: "CAMPHRIER_TOWN"},
    exits={"^": ("KALOS_ROUTE_6", [(151, 2)]),   # (X's warp sits at 173, 12, off the path: the path north is column 151)
           "<": ("CONNECTING_CAVE", [(25, 24), (4, 45)]),
           "v": ("BATTLE_CHATEAU", [(62, 17), (63, 17), (64, 17)])},
    trainers={18: ("Artist Pierre", 3), 19: ("Artist Georgia", 3), 20: ("Artist Family Mona & Paolo", 3)},
    scenes=[SNORLAX_SCENE] + MULTI_SCENE,
    boss_spot=[147, 23],
    barred=[{"tiles": [[147, 22], [147, 24]], "look": "unseen", "until": {"flag_condition": "route7_boss_defeated"},
             "lines": ["Snorlax is sound asleep, sprawled right across the bridge!"]}],
    rooms={
        "daycare": room(265, {0: {"text": "Day Care lady", "action": "DAYCARE"},
                              3: _say("Day Care man", "Leave two Pokemon here and sometimes we find an Egg!", _look="sheet:kx_man_1.png"),
                              1: _say("Tierno", "Tierno: The same Pokemon with the same moves... my dance team could use that!",
                                      condition=["route7_boss_defeated", "not:xy_r7_multi"])},
                        {}),
        "berry_fields": room(352, {}, {}, links={353: ("^", "ROOM:berry_house")},
                             scenes=[{"trigger": "enter", "condition": ["not:xy_berry_fields"], "flag": "xy_berry_fields",
                                      "cast": [{"sheet": "kx_man_1.png", "from": [18, 6], "to": "player",
                                                "lines": ["Grower: Would you help us look after the Berry fields?",
                                                          "Grower: Here - five Oran Berries, five Pecha Berries, and a Sprinklotad for watering!"],
                                                "then": "event:xy_berry_fields"}]}]),
        "berry_house": room(353, {1: _say("Girl", "Berries planted side by side sometimes mutate into new kinds!"),
                                  2: _say("Grower's wife", "Thank you for helping with the fields!")},
                            {}, links={352: ("v", "ROOM:berry_fields")}),
    },
)
_door(ROUTE_7, 133, 18, "daycare")
_door(ROUTE_7, 172, 31, "berry_fields")

# ---------------------------------------------------------------------------------------------------- Battle Chateau
CHATEAU = town(
    329, {0: _say("Guest", "Your title shows everyone how strong you are. Rise high enough and you'll face Gym Leaders here!"),
          2: _say("Guest ", "The nobles here battle with such grace.")},
    {}, {330: ("house", "salon_w"), 332: ("house", "salon_e"), 333: ("house", "gallery")},
    rooms={"salon_w": room(330, {0: _say("Baron", "Good day! Earn your title and we may battle.")}, {}),
           "salon_e": room(332, {0: _say("Baroness", "Such a lovely chateau, isn't it?", _look="sheet:kx_lady.png")}, {}),
           "gallery": room(333, {3: _say("Marquis", "Only the finest Trainers reach the higher ranks.")}, {},
                           links={331: ("^", "ROOM:tower")}),
           "tower": room(331, {0: _say("Duke", "Few ever climb this far.")}, {}, links={333: ("v", "ROOM:gallery")})},
    box=(8, 10, 33, 29),
    scenes=[{"trigger": "enter", "condition": ["not:xy_chateau_baron"], "flag": "xy_chateau_baron",
             "cast": [{"sheet": "kx_viola.png", "from": [21, 20], "to": "player", "stay": True,
                       "lines": ["Viola: Oh, if it isn't you! Welcome to the Battle Chateau."]},
                      {"sheet": "kx_gentleman.png", "from": [19, 20], "to": "player",
                       "lines": ["Hennessy: Lady Viola, you know this young Trainer? Ah - the Bug Badge.",
                                 "Hennessy: I am Hennessy. On Lady Viola's word, I grant you the title of Baron. Battle well, and rise!"],
                       "leave": [19, 18]},
                      {"as": 0, "leave": [21, 18]}]}],
)

for x in range(10, 15):   # (out the front doors onto Route 7: X's warp to zone 264, 18-22 x 27 before the box)
    CHATEAU["art"][17] = CHATEAU["art"][17][:x] + "v" + CHATEAU["art"][17][x + 1:]
CHATEAU["exits"]["v"] = "KALOS_ROUTE_7"

# --------------------------------------------------------------------------------------------------- Connecting Cave
CONNECTING_CAVE = route(
    334, {0: _say("Gardener", "Your Pokemon are so full of energy!"),
          1: _say("Backpacker", "Heading to Ambrette Town? Keep on through the cave - it comes out on Route 8."),
          2: _say("Scientist", "You can only go up there with Strength.")},
    {},
    exits={">": ("KALOS_ROUTE_7", [(55, 17), (34, 38)]), "<": ("KALOS_ROUTE_8", [(3, 38)]), "^": ("CYLLAGE_CITY", [(0, 3)])},
    trainers={6: ("Pokemon Breeder Mercy", 3)},
    split=True, landings=[(54, 17), (33, 37)])   # (X's cave is two halves joined only past a Strength boulder: the upper one, to Cyllage, has its
#  own mouth onto Route 7 - in by it, a half of its own)

# ====================================================================================================== batch 4 (11-29)
# Route 8 (Muraille Coast), Ambrette Town (the Fossil Lab, the Aquarium), Route 9 on Rhyhorn's back, Glittering Cave
# (Team Flare, the tag battle, the Jaw / Sail Fossil), Cyllage City (the Bicycle, Grant's Strength) and Grant's climbing
# Gym. Ball contents from Serebii, matched by where it says they lie.
LOOK.update({16: "kx_grant.png", 26: "kx_flare_m.png", 27: "kx_flare_f.png", 77: "kx_fisher.png", 82: "kx_swimmer_f.png",
             163: "kx_swimmer_m.png", 108: "kx_man.png", 109: "kx_man_1.png", 113: "kx_blackbelt.png", 117: "kx_gentleman.png",
             93: "kx_backpacker.png", 165: "kx_fisher.png", 4111: "mon:111", 73: "kx_waitress.png", 72: "kx_gentleman.png"})
OUTSIDE.update({47: 45, 48: 45, 49: 45, 50: 45, 51: 45, 52: 51, 159: 157, 160: 157, 161: 157, 162: 161, 163: 157,
                165: 157, 166: 157, 167: 157, 168: 157, 169: 157, 170: 157, 171: 157, 304: 303})

def _gym_trainer4(n, name, cls, sprite, team, levels, intro, won):
    """A Cyllage Gym trainer (its flag counts toward the Gym, as Santalune's)."""
    b = {"name": name, "class": cls, "sprite": sprite, "team": team, "levels": levels, "rewards": {"balls": 2},
         "dialogue": {"player_won": [won]}}
    return {"text": name, "action": "EVENT", "event": {"lines": [intro], "battle": b,
                                                       "flag": "gym_trainer_CYLLAGE_CITY_%d" % n, "done": [won]}}


# ----------------------------------------------------------------------------------------------------------- Route 8
ROUTE_8 = route(
    266, {15: _gift("Swimmer on the beach", ["You've got the look of a treasure hunter! Here - a Dowsing Machine. It finds hidden items."],
                    "DOWSING_MACHINE", "xy_dowsing", ["Hidden items are everywhere, if you know where to look!"]),
          # (X's ball 3, the HP Up "among the ledges" by the cave, sits on a tile its grid shuts: left out)
          4: _ball("Poke Ball beyond the pillars", "LEAF_STONE", "xy_ball_r8_2", name="a Leaf Stone"),
          5: _ball("Poke Ball on the cliff", "WATER_STONE", "xy_ball_r8_3", name="a Water Stone"),
          6: _ball("Poke Ball on the cliffside", "HEART_SCALE", "xy_ball_r8_4", name="a Heart Scale")},
    {},
    edges={157: "CYLLAGE_CITY", 45: "AMBRETTE_TOWN"},
    exits={">": ("CONNECTING_CAVE", [(77, 13)]), "v": ("AMBRETTE_TOWN", [(45, y) for y in range(117, 120)])},   # (the Aquarium's back door)
    trainers={16: ("Fisherman Wharton", 3), 17: ("Fisherman Shad", 3), 18: ("Rising Star Rhys", 3), 19: ("Rising Star Paulette", 3),
              20: ("Black Belt Cadoc", 3), 23: ("Swimmer Genevieve", 3), 24: ("Swimmer Marissa", 3),
              21: ("Swimmer Ramses", 3), 22: ("Swimmer Estaban", 3)},   # (out at sea: Surf)
    split=True, landings=[(76, 13), (44, 1)],   # (two halves, as X: the upper one from Connecting Cave down to Ambrette's east side,
    #  the lower one from Ambrette's west side up to Cyllage)
    scenes=[{"trigger": {"zone": [58, 16, 70, 24]}, "condition": ["not:xy_coastal_dex"], "flag": "xy_coastal_dex",
             "cast": [{"sheet": "kx_sina.png", "from": [63, 19], "to": "player", "stay": True,
                       "lines": ["Sina: Stop right there! Ah ha ha, didn't mean to scare you!",
                                 "Dexio: Have you wondered how one Pokedex could cover a region as big as Kalos? It can't.",
                                 "Sina: So we're here to power it up! Now it holds the Coastal Kalos Pokedex too."]},
                      {"sheet": "kx_dexio.png", "from": [63, 20], "leave": [63, 0],
                       "lines": ["Dexio: The professor would want you to see as many Pokemon as you can. Good luck!"]},
                      {"as": 0, "leave": [62, 0]}]}])

_stairstep(ROUTE_8)   # (X walks on the slant: its paths down from Connecting Cave meet corner to corner)
_r8 = [list(r) for r in ROUTE_8["art"]]   # (the stepping pillars south of the cliffs, every other tile: hopped in X - the gaps
for _y in range(86, 112):                 #  between two pillars are stepped over here)
    for _x in range(60, 76):
        if _r8[_y][_x] == "c" and ((_r8[_y][_x - 1] != "c" and _r8[_y][_x + 1] != "c") or (_r8[_y - 1][_x] != "c" and _r8[_y + 1][_x] != "c")):
            _r8[_y][_x] = "."
ROUTE_8["art"] = ["".join(r) for r in _r8]

# ---------------------------------------------------------------------------------------------------- Ambrette Town
FOSSIL_LAB_SCENE = {"trigger": "enter", "condition": ["not:xy_fossil_lab"], "flag": "xy_fossil_lab",
                    "cast": [{"person": "Scientist",
                              "lines": ["Scientist: Welcome, future archaeologists! The mystique of Fossils drew you here, no doubt!"]},
                             {"sheet": "kx_serena.png", "from": [8, 9], "to": "player",
                              "lines": ["{rival_name}: Do you know anything about the stones Professor Sycamore mentioned? Mega Evolution?",
                                        "Scientist: Stones... we know Fossils, I'm afraid. But our assistant is digging in Glittering Cave, past Route 9.",
                                        "{rival_name}: Then that's where we'll look. See you there, neighbour!"],
                              "leave": [9, 18]}]}
FOSSIL = [{"text": "Fossil restorer", "action": "EVENT", "condition": ["world:kalos_story:item:%s" % item], "event": {
               "lines": ["The lab's restorer: A %s! Leave it with us... There! Your Pokemon is alive again!" % name.title()],
               "take_item": {item: 1}, "gift_pokemon": pid, "gift_level": 20, "flag": "xy_fossil_%d" % pid}}
          for item, name, pid in (("JAW_FOSSIL", "Jaw Fossil", 696), ("SAIL_FOSSIL", "Sail Fossil", 698))] + \
         [_say("Fossil restorer ", "The lab's restorer: Bring me a Fossil, and I'll bring it back to life!",
               condition=["not:world:kalos_story:item:JAW_FOSSIL", "not:world:kalos_story:item:SAIL_FOSSIL"])]
AMBRETTE = town(
    45, {7: _gift("Girl by the Pokemon Center", ["You look like you could use this. HM Rock Smash!"], "HM_ROCK_SMASH",
                  "xy_rock_smash", ["Rock Smash breaks cracked rocks - sometimes there's something inside!"]),
         8: _say("Woman by the steps", "Ambrette's Aquarium is the way through to Route 8. It's lovely inside!"),
         1: [_take(_gift("Punk Guy", ["Got a Poke Ball? I'll trade you a Dive Ball for it. ...Deal!"], "DIVE_BALL", "xy_dive_ball_swap",
                         ["Dive Balls work best on Pokemon in the water. Enjoy!"], condition=["world:kalos_story:item:POKE_BALLS"]), "POKE_BALLS"),
             _say("Punk Guy", "Got a Poke Ball? I'll trade you a Dive Ball for it. ...Come back with one!",
                  condition=["not:world:kalos_story:item:POKE_BALLS", "not:xy_dive_ball_swap"])],
         0: _ball("Poke Ball down by the shore", "PEARL", "xy_ball_ambrette_1", name="a Pearl")},
    {},
    {47: ("center", "center"), 48: ("house", "aquarium"), 49: ("lab", "fossil_lab"), 50: ("house", "house_speed"),
     51: ("house", "hotel"), 46: ("gate", None, "AMBRETTE_GATE")},
    rooms={
        "center": room(47, {2: {"text": "Nurse", "action": "HEAL"}, 8: {"text": "Shop", "action": "SHOP"},
                            0: _say("Backpacker", "Pokemon Fossils... what do you think they dream about?")}, {}),
        "aquarium": room(48, {4: _say("Aquarium guide", "Thanks for visiting our aquarium! Your interest means so much to us!"),
                              2: _gift("Fisherman by the Magikarp statue", ["Ever tried fishing? Take this Old Rod and give it a go!"],
                                       "OLD_ROD", "xy_old_rod", ["Fish where the water's deep enough - you never know what bites!"]),
                              3: _say("Girl at the glass", "Wowzers! A fish Pokemon just hid behind that rock!"),
                              7: _say("Woman by the tank", "The Pokemon behind the glass see nothing but our strange faces all day.")},
                         {}, extra_people=[]),
        "fossil_lab": room(49, {3: FOSSIL, 0: _say("Scientist", "Fossils are rare, but the standing stones on Route 10 are rarer still."),
                                4: _gift("Scientist on the right", ["You found the assistant? Splendid. Here - we dug this up. A Mega Stone, I think!"],
                                         "AERODACTYLITE", "xy_aerodactylite", ["An Aerodactyl could use that stone..."],
                                         condition=["xy_fossil_got"])},
                           {}, scenes=[FOSSIL_LAB_SCENE]),
        "house_speed": room(50, {1: _say("Ace Trainer", "Some Pokemon evolve in the middle of a battle! Did you know?"),
                                 2: _say("Girl", "I'm very particular about speed! Show me a really fast Pokemon some time.")}, {}),
        "hotel": room(51, {0: _say("Hotel clerk", "Welcome to Hotel Ambrette."),
                           4: _gift("Girl in the lobby", ["I got something rare from a guest - take it! TM287, Nature Power."],
                                    "TM287", "xy_nature_power", ["Nature Power turns into a different move depending on where you battle."]),
                           1: _say("Furfrou", "Furfrou: Ouaf!")},
                      {}, links={52: ("^", "ROOM:hotel_2f")}),
        "hotel_2f": room(52, {1: _say("Mr. Bonding", "Mr. Bonding: Hello again! Every bond you make is a power of its own.")}, {},
                         links={51: ("v", "ROOM:hotel")}),
    },
    edges={266: "KALOS_ROUTE_8"},
    landings=[(41, 3), (7, 1)],   # (two halves, as X: the town from Route 8's east side, and the beach off its west side -
    #  joined through the Aquarium, whose back door opens onto Route 8)
    extra_people=[(41, 2, _rival("Rival", "Hi there, neighbour! The aquarium leads on to Cyllage City... but let's ask the Fossil Lab about those stones first.",
                                 condition=["not:xy_fossil_lab"]))],   # (X stands your rival at 41, 0, on the way in from Route 8)
)
_aq = AMBRETTE["rooms"]["aquarium"]   # (the Aquarium's back door, X's warp to zone 266: straight out onto Route 8)
for _y in range(5, 10):
    _aq["art"][_y] = "<" + _aq["art"][_y][1:] if _aq["art"][_y][0] == "c" else _aq["art"][_y]
    _aq["art"][_y] = _aq["art"][_y][:1] + "<" + _aq["art"][_y][2:]
_aq["exits"]["<"] = "KALOS_ROUTE_8"

GATE_AMBRETTE = gate(
    46, {0: _say("Gate guard", "You'd normally ride a Rhyhorn to Glittering Cave. They're very gentle!"),
         1: _gift("Scientist", ["A Pokemon holding this hurts anyone who hits it. A Rocky Helmet - take it along!"], "ROCKY_HELMET",
                  "xy_rocky_helmet", ["Direct attacks against a Rocky Helmet hurt the attacker too!"]),
         2: _say("Woman", "Riding Rhyhorn... it takes a bit of practice!")},
    {"<": ("AMBRETTE_TOWN", [(0, y) for y in range(4, 7)]), ">": ("KALOS_ROUTE_9", [(15, y) for y in range(4, 7)])})

# ----------------------------------------------------------------------------------------------------------- Route 9
ROUTE_9 = route(
    267, {16: {"text": "Rhyhorn", "action": "EVENT", "_look": "mon:111", "event": {
              "lines": ["Rhyhorn: Groo... (It kneels down. Climb on - the rocky path is too rough to cross on foot!)"], "flag": "xy_rhyhorn_ride"}},
          0: _say("Hiker by the cave", "It's easy to get lost inside this cave. Take it one step at a time."),
          1: {"text": "Hiker", "action": "EVENT", "event": {"lines": ["Hail, Trainer. Allow me to restore your Pokemon to full health."], "heal": True}},
          12: _ball("Poke Ball on a ledge", "X_DEFENSE", "xy_ball_r9_1", name="an X Defense"),
          13: _ball("Poke Ball on a ledge ", "PARALYZE_HEAL", "xy_ball_r9_2", name="a Paralyze Heal"),
          14: _ball("Poke Ball at the junction", "FIRE_STONE", "xy_ball_r9_3", name="a Fire Stone"),
          15: _ball("Poke Ball in a dead end", "HARD_STONE", "xy_ball_r9_4", name="a Hard Stone")},
    {1: ["ROUTE 9", "Spikes Passage"]},
    exits={"<": ("AMBRETTE_GATE", [(1, y) for y in range(12, 15)]), "^": ("GLITTERING_CAVE", [(88, 1)])})

# --------------------------------------------------------------------------------------------------- Glittering Cave
GRUNTS = {3: "Team Flare Grunt A", 4: "Team Flare Grunt B", 5: "Team Flare Grunt C", 6: "Team Flare Grunt D",
          7: "Team Flare Grunt E", 8: "Team Flare Grunt F", 9: "Team Flare Grunt G"}
for _n in GRUNTS:
    LOOK.setdefault(149, "kx_flare_m.png")
GLITTERING = route(
    303, {0: _ball("Poke Ball by the first turning", "KANGASKHANITE", "xy_ball_glitter_1", name="the Kangaskhanite")},
    {},
    exits={"v": ("KALOS_ROUTE_9", [(22, 71)])},
    trainers={n: (name, 3) for n, name in GRUNTS.items()},
    rooms={"b1f": room(304, {13: _ball("Poke Ball in a dead end", "TM061", "xy_ball_glitter_2", name="TM061 (Shadow Claw)"),
                             0: [{"text": "Fossil assistant", "action": "EVENT", "condition": ["xy_glitter_tag", "not:xy_fossil_got"],
                                  "event": {"lines": ["Assistant: Team Flare are gone? You saved me! I found two Fossils - take one!"],
                                            "choose": {"flag": "xy_fossil_pick", "ask": "WHICH FOSSIL?", "gift": True,
                                                       "choices": [{"text": "JAW FOSSIL", "value": "JAW_FOSSIL"},
                                                                   {"text": "SAIL FOSSIL", "value": "SAIL_FOSSIL"}],
                                                       "done": ["Take it to the Fossil Lab in Ambrette - they'll restore it!"]},
                                            "flag": "xy_fossil_got"}},
                                 _say("Fossil assistant ", "Assistant: The lab in Ambrette will bring your Fossil back to life!",
                                      condition=["xy_fossil_got"])]},
                        {}, box=(0, 0, 40, 40),
                        scenes=[{"trigger": "enter", "condition": ["not:xy_glitter_tag", cond], "flag": "xy_glitter_tag",
                                 "cast": [{"sheet": "kx_flare_m.png", "from": [19, 19], "to": "player", "stay": True,
                                           "lines": ["Team Flare Grunt: Well, well. A nosy little Trainer, poking around!",
                                                     "Team Flare Grunt: We're Team Flare - the most fashionable team there is. We'll make sure only WE are happy!"]},
                                          {"sheet": sheet, "from": [19, 34], "to": "player", "stay": True,
                                           "lines": ["%s: Two of them? Then two of us. I'll help!" % who],
                                           "then": "event:xy_glitter_tag"}]}
                                for cond, sheet, who in ((BOY, "kx_serena.png", "Serena"), (GIRL, "kx_calem.png", "Calem"))])},
    inside={"40,0": "b1f"})
GLITTERING["art"][0] = GLITTERING["art"][0][:40] + "D" + GLITTERING["art"][0][41:]

# ------------------------------------------------------------------------------------------------------ Cyllage City
GRANT_SCENE = {"trigger": {"zone": [70, 60, 82, 70]}, "condition": ["not:xy_grant_strength"], "flag": "xy_grant_strength",
               "cast": [{"sheet": "kx_grant.png", "from": [74, 65], "to": "player",
                         "lines": ["Grant: If you're here for the Bicycle race, I'm afraid you're too late. It's over - I won.",
                                   "Grant: Here, take this Strength HM as a consolation prize.",
                                   "Grant: To use it outside battle you'll need my Gym's Badge, though. I'll be waiting!"],
                         "then": "event:xy_strength", "leave": [80, 69]}]}
CYLLAGE = town(
    157, {16: _say("Waiter at the cafe", "Cyllage's cafes are the place to swap news. Sit down, traveller!"),
          8: _say("Rising Star", "Steelix is a great match for the Cyllage Gym, you know."),
          10: _say("Rising Star by the cliff", "Luvdisc are everywhere in these waters!"),
          14: _ball("Poke Ball at the race start", "X_SPEED", "xy_ball_cyllage_3", name="an X Speed")},
    # (X's balls 12 and 13 sit up the cycle hill's slopes, off our grid's paths: left out till the Bicycle's slopes are walked)
    {},
    {159: ("center", "center"), 160: ("gym", "gym"), 161: ("house", "hotel"), 163: ("house", "cafe"), 165: ("mart", "cycle_shop"),
     166: ("house", "boutique"), 167: ("house", "massage"), 168: ("house", "house_dex"), 169: ("house", "house_gts"),
     170: ("house", "house_cream"), 171: ("house", "house_sea")},
    rooms={
        "center": room(159, {2: {"text": "Nurse", "action": "HEAL"}, 8: {"text": "Shop", "action": "SHOP"},
                             9: {"text": "Shop ", "action": "SHOP"},
                             0: _say("Schoolboy", "I've got Potions... I'm ready! Brace yourself, Grant!")}, {}),
        "gym": room(160, {1: [{"text": "Gym", "action": "GYM", "_look": "sheet:kx_grant.png", "condition": ["not:has_cliff_badge"]},
                              _say("Grant", "Grant: Some things seem out of reach, however hard you try. Never give up - keep climbing!",
                                   condition=["has_cliff_badge"])],
                          0: _say("Gym guide", "Welcome to Cyllage Gym! Grant uses Rock types - climb the wall to reach him!"),
                          3: _gym_trainer4(1, "Hiker Bernard", "HIKER", "hiker.png", [111, 299, 95], [21, 21, 21],
                                           "Hiker Bernard: The wall's steep, but my Pokemon are steeper!", "Hiker Bernard: Rock bottom..."),
                          4: _gym_trainer4(2, "Hiker Craig", "HIKER", "hiker.png", [524], [24],
                                           "Hiker Craig: Keep climbing - if you can get past me!", "Hiker Craig: You're a natural climber."),
                          5: _gym_trainer4(3, "Rising Star Didier", "ACE_TRAINER", "acetrainer_m.png", [557, 369], [21, 23],
                                           "Rising Star Didier: Grant taught me everything about rocks!", "Rising Star Didier: Crumbled..."),
                          6: _gym_trainer4(4, "Rising Star Manon", "ACE_TRAINER", "acetrainer_f.png", [338, 337], [22, 22],
                                           "Rising Star Manon: Sun and moon, rock and stone!", "Rising Star Manon: Eclipsed!")},
                    {}),
        "hotel": room(161, {2: _say("Hotel clerk", "Welcome to Hotel Cyllage."),
                            5: _gift("Maid", ["A guest left this - please take it! A Destiny Knot."], "DESTINY_KNOT", "xy_destiny_knot",
                                     ["It just seems wrong to throw away a gift, doesn't it?"])},
                       {}, links={162: ("^", "ROOM:hotel_2f")}),
        "hotel_2f": room(162, {2: _gift("Gentleman", ["Hiya! Would you take this? A guest gave it to me. TM085, Rest."], "TM085",
                                        "xy_tm_rest", ["Rest heals a Pokemon fully - but it falls asleep."])}, {},
                         links={161: ("v", "ROOM:hotel")}),
        "cafe": room(163, {0: _say("Cafe owner", "A sophisticated Pokemon cafe, where you brag about your Pokemon. Sophisticated because I say so!"),
                           8: _say("Waitress", "For people in Kalos, a cafe is a place to swap news.")}, {}),
        "cycle_shop": room(165, {0: {"text": "Cycle shop owner", "action": "EVENT", "event": {
                                      "lines": ["Welcome! You're our first customer since we opened!",
                                                "Answer my question and win a Bicycle! ...Which do you like, green or yellow? Either way - it's yours!"],
                                      "gift_item": {"BICYCLE": 1}, "flag": "xy_bicycle",
                                      "done": ["Enjoy the ride! Cyllage's slopes are made for Bicycles."]}}}, {}),
        "boutique": room(166, {2: _say("Girl", "Colourful clothes make everything seem brighter!"),
                               9: _say("Shop assistant", "Welcome! Our new collection is still on its way, I'm afraid. Do look around!")}, {}),
        "massage": room(167, {2: {"text": "Masseuse", "action": "EVENT", "event": {
                                   "lines": ["Why, hello there! Would you like me to massage your Pokemon? ...There! Happy and relaxed!"]}}}, {}),
        "house_dex": room(168, {0: _say("Lass", "Kalos is so big it has three different Pokedexes!"),
                                2: _say("Poke Fan", "Pokemon and people are good at different things. Together, we can do anything!")}, {}),
        "house_gts": room(169, {0: _say("Scientist", "Pokemon trading all around the world! Isn't that something?"),
                                2: _say("Woman", "Even a Pokemon you've only heard the name of shows up in your Pokedex!")}, {}),
        "house_cream": room(170, {1: [   # (Jordan 12-01: both items in both versions - your version's first, the other's after a few
                                      #  more Badges: the Voltage Badge, your fifth)
            _gift("Gentleman", ["Back again! You've earned a few more Badges since. Then take this one too!"], "SACHET", "xy_cream_other",
                  ["Whipped cream and perfume - now you have both. Some Pokemon evolve holding them when traded!"],
                  condition=["xy_whipped_dream", "has_voltage_badge", "world:kalos_story:version_x"]),
            _gift("Gentleman", ["Back again! You've earned a few more Badges since. Then take this one too!"], "WHIPPED_DREAM", "xy_cream_other",
                  ["Whipped cream and perfume - now you have both. Some Pokemon evolve holding them when traded!"],
                  condition=["xy_whipped_dream", "has_voltage_badge", "world:kalos_story:version_y"]),
            _say("Gentleman", "Some Pokemon like whipped cream; others like perfumes. I have the other one too - come back once you've a few more Badges!",
                 condition=["xy_whipped_dream", "not:has_voltage_badge"]),
            _gift("Gentleman", ["Hi, Trainer! Take this with you!"], "WHIPPED_DREAM", "xy_whipped_dream",
                  ["Some Pokemon like whipped cream; others like perfumes. I have a perfume too - come back once you've a few more Badges!"],
                  condition=["not:xy_whipped_dream", "world:kalos_story:version_x"]),
            _gift("Gentleman", ["Hi, Trainer! Take this with you!"], "SACHET", "xy_whipped_dream",
                  ["Some Pokemon like perfumes; others like whipped cream. I have some cream too - come back once you've a few more Badges!"],
                  condition=["not:xy_whipped_dream", "world:kalos_story:version_y"])],
                                  2: _say("Woman", "Some Pokemon evolve when they're traded holding an item!")}, {}),
        "house_sea": room(171, {1: _gift("Child", ["Trainer! Please have this! A Charti Berry."], "CHARTI_BERRY", "xy_charti",
                                         ["A Charti Berry weakens a super-effective Rock-type move!"]),
                                0: _say("Old man", "Pokemon could live without us. We couldn't live as we do without them.")}, {}),
    },
    edges={266: "KALOS_ROUTE_8", 268: "KALOS_ROUTE_10"},
    scenes=[GRANT_SCENE],
)


# ====================================================================================================== batch 5 (11-29)
# Route 10 (the menhirs, Team Flare), Geosenge Town (Korrina's Lucario pair), Route 11 (Sycamore's Holo Clip), Reflection
# Cave (Tierno's Flash), Shalour City (the Intriguing Stone), the Tower of Mastery (the guru, your rival's battle for the
# Mega Ring), Korrina's roller Gym, and the Mega Ring and Lucario on the tower's balcony. Story from Bulbapedia's X and Y
# walkthrough, part 6; balls where its area pages put them; X's own people, doors and trainers.
LOOK.update({4105: "mon:448", 53: "kx_backpacker.png", 151: "kx_gentleman.png", 17: "kx_korrina.png"})
OUTSIDE.update({24: 21, 25: 21, 26: 25, 27: 21, 28: 21, 306: 305, 307: 306, 174: 172, 175: 172, 176: 172, 177: 172,
                178: 172, 179: 172, 180: 172, 181: 172, 182: 181, 183: 181, 184: 181, 185: 181, 186: 181})


def _gym_trainer5(n, name, team, levels, intro, won):
    """A Shalour Gym roller skater (its flag counts toward the Gym, as Santalune's): each one beaten raises a rail."""
    b = {"name": name, "class": "ROLLER_SKATER", "sprite": "rollerskater.png", "team": team, "levels": levels,
         "rewards": {"balls": 2}, "dialogue": {"player_won": [won]}}
    return {"text": name, "action": "EVENT", "event": {"lines": [intro], "battle": b,
                                                       "flag": "gym_trainer_SHALOUR_CITY_%d" % n, "done": [won]}}


def _room_trainers(rm, z, trainers):
    """A route room's own trainers (a cave's lower floor), standing where X has them, as route() does for the map itself."""
    g = _geo(z)
    rows = [list(r) for r in rm["art"]]
    spots, moves = [], {}
    for p in g["people"]:
        t = trainers.get(p["n"])
        if t:
            rows[p["y"]][p["x"]] = "X"
            spots.append((p["y"], p["x"], t[0]))
            moves["%d,%d" % (p["x"], p["y"])] = {"m": "face", "d": FACE.get(p["dir"], "d"), "s": max(1, int(t[1]))}
    rm.update(art=["".join(r) for r in rows], trainer_spots=[n for _y, _x, n in sorted(spots)], moves=moves)
    return rm


# ---------------------------------------------------------------------------------------------------------- Route 10
ROUTE_10 = route(
    268, {0: _say("Backpacker", "There are more and more of these big stones the closer you get to Geosenge Town!"),
          1: _say("Schoolboy", "People and Pokemon long ago must have been amazing to raise stones like these."),
          16: _say("Woman by the stones", "Nobody knows who lined these stones up, or why. You can almost feel them humming."),
          6: _ball("Poke Ball in the southern field", "MIND_PLATE", "xy_ball_r10_1", name="the Mind Plate"),
          7: _ball("Poke Ball in the middle field", "THUNDER_STONE", "xy_ball_r10_2", name="a Thunder Stone"),
          8: _ball("Poke Ball past the boulders", "TM082", "xy_ball_r10_3", name="TM082 (Thunder Wave)")},
    {},
    edges={157: "CYLLAGE_CITY"}, exits={"^": ("GEOSENGE_TOWN", [(x, 1) for x in range(12, 16)])},
    trainers={10: ("Psychic Sayid", 3), 11: ("Psychic Robert", 3), 12: ("Team Flare Grunt (menhirs)", 3),
              13: ("Team Flare Grunt (stones)", 3), 14: ("Tourist Fumiko", 3), 15: ("Tourist Tomoko", 3)})

# --------------------------------------------------------------------------------------------------- Geosenge Town
KORRINA_GEOSENGE = {"trigger": {"zone": [44, 54, 56, 62]}, "condition": ["not:xy_korrina_geosenge"], "flag": "xy_korrina_geosenge",
                    "cast": [{"sheet": "kx_korrina.png", "from": [46, 58], "to": "player", "stay": True,
                              "lines": ["Korrina: Hey! Wait up! You're the Trainer who's been collecting Badges, right?",
                                        "Korrina: Then let's see what you've got - me and my two Lucario, right here!"],
                              "then": "event:xy_korrina_geosenge"}]}
GEOSENGE = town(
    21, {7: _say("Team Flare Grunt", "Team Flare Grunt: These stones... so this is the place! I'd better hurry!",
                 condition=["not:xy_korrina_geosenge"]),
         4: _say("Backpacker", "Geosenge's stones are older than anyone can remember. People come from all over Kalos to see them."),
         27: _say("Woman", "They say the stones once held some terrible power. I'd rather not find out."),
         28: _say("Man", "Shalour City is past Route 11 and Reflection Cave. Its tower is famous!"),
         22: _ball("Poke Ball behind the hotel", "TIMER_BALL", "xy_ball_geosenge_1", name="a Timer Ball"),
         23: _ball("Poke Ball in the southwest corner", "SOFT_SAND", "xy_ball_geosenge_2", name="Soft Sand")},
    {},
    {24: ("center", "center"), 25: ("house", "hotel"), 27: ("house", "house_stone"), 28: ("house", "house_old"),
     268: ("gate", None, "KALOS_ROUTE_10"), 269: ("gate", None, "KALOS_ROUTE_11")},
    rooms={
        "center": room(24, {3: {"text": "Nurse", "action": "HEAL"}, 9: {"text": "Shop", "action": "SHOP"},
                            0: _say("Backpacker", "The big stones hardly weather at all. People here say they stand for forever."),
                            1: _gift("Monsieur", ["Payback hits twice as hard if the foe moves first. Take this TM and see for yourself!"],
                                     "TM247", "xy_tm_payback", ["Payback hits twice as hard if the foe moves first. Remember that, young Trainer!"])}, {}),   # (X's TM66 Payback; the Journal's Old Rivals Feat moved off TM247, main 10910960b)
        "hotel": room(25, {2: _say("Hotel owner", "Welcome to Hotel Marine Snow, in Geosenge - the town of stones!"),
                           5: _say("Backpacker", "I came all this way just to see the stones. Worth it!")},
                      {}, links={26: ("^", "ROOM:hotel_2f")}),
        "hotel_2f": room(26, {1: _say("Mr. Bonding", "Mr. Bonding: Hello again!")},
                         {}, links={25: ("v", "ROOM:hotel")}),
        "house_stone": room(27, {0: _gift("Scientist", ["A Pokemon holding an Everstone won't evolve. I've plenty - have one!"],
                                          "EVERSTONE", "xy_everstone", ["Stones and Pokemon... connected somehow, don't you think?"]),
                                 1: _say("Researcher", "The town's history goes back to ancient times. Nobody knows all of it.")}, {}),
        "house_old": room(28, {0: _say("Old man", "Someone wandering for three thousand years, looking for a Pokemon... I've heard tales like that.")}, {}),
    },
    scenes=[KORRINA_GEOSENGE],
)

# ---------------------------------------------------------------------------------------------------------- Route 11
ROUTE_11 = route(
    269, {0: _say("Backpacker", "These crystals glow with their own light. Pretty, huh?"),
          1: _say("Hiker", "Reflection Cave's walls shine like mirrors. Don't get lost looking at yourself!"),
          4: _ball("Poke Ball at the foot of the stairs", "HYPER_POTION", "xy_ball_r11_1", name="a Hyper Potion")},
    {},
    exits={"<": ("GEOSENGE_TOWN", [(0, 11)]), "^": ("REFLECTION_CAVE", [(29, 7)])},
    trainers={7: ("Battle Girl Gerardine", 3), 8: ("Psychic Emanuel", 3), 9: ("Brains & Brawn Frank & Sly", 3)},
    scenes=[{"trigger": {"zone": [26, 16, 33, 20]}, "condition": ["not:xy_holo_clip"], "flag": "xy_holo_clip", "cast": [],
             "call": ["(Your Holo Caster chimes: a Holo Clip from Professor Sycamore!)",
                       "Sycamore: Shalour City is just past Reflection Cave! The Mega Evolution guru lives there - do go and see him!"]}])

# -------------------------------------------------------------------------------------------------- Reflection Cave
# (1F is the route; B1F and B2F are its rooms. B1F's second stairs up and B2F's hidden tunnel (TM74, and the Alakazite
#  after the League) wait for the cave's own pass.)
# (The tower: X's hall (181) holds the statue and the ramp; its side floors are 2F (183) and 4F (185), the top floor 5F
#  (184) opens north onto the balcony (182), where Bulbapedia's walkthrough has Korrina.)
REFL_B1F = _room_trainers(
    room(306, {1: _gift("Tierno", ["Tierno: Hey! It's dark down here, huh? Flash lights the way - take TM291!"],
                        "TM291", "xy_flash", ["Tierno: Flash makes your foe miss more, too. Nice, right?"]),
               0: _say("Pokemon Breeder", "Check how your Pokemon are doing before you go any deeper."),
               4: _ball("Poke Ball on the middle hill", "BLACK_BELT", "xy_ball_refl_4", name="a Black Belt"),
               5: _ball("Poke Ball on the southern hill", "ESCAPE_ROPE", "xy_ball_refl_5", name="an Escape Rope"),
               2: _ball("Poke Ball in the northeast corner", "HYPER_POTION", "xy_ball_refl_6", name="a Hyper Potion"),
               7: _ball("Poke Ball in the northwest corner", "IRON", "xy_ball_refl_7", name="an Iron")},
         {}, links={307: ("^", "ROOM:b2f")}),
    306, {15: ("Ace Trainer Emil", 3), 16: ("Psychic Franz", 3), 17: ("Black Belt Igor", 3), 18: ("Tourist Haruto", 3),
          19: ("Tourist Monami", 3), 20: ("Honeymooners Yuu & Ami", 3)})
REFLECTION = route(
    305, {0: _say("Scientist", "Three Pokemon from far-off Unova can change their form... if you have the Reveal Glass."),
          3: _ball("Poke Ball up the northern branch", "NEST_BALL", "xy_ball_refl_1", name="a Nest Ball"),
          1: _ball("Poke Ball along the thin path", "REVIVE", "xy_ball_refl_2", name="a Revive"),
          5: _ball("Poke Ball on the southern hill", "MOON_STONE", "xy_ball_refl_3", name="a Moon Stone")},
    {},
    exits={"<": ("KALOS_ROUTE_11", [(4, 38)]), ">": ("SHALOUR_CITY", [(44, 23)])},
    trainers={13: ("Backpacker Lane", 3), 14: ("Battle Girl Hedvig", 3), 15: ("Hiker Dunstan", 3), 16: ("Ace Trainer Monique", 3)},
    rooms={"b1f": REFL_B1F,
           "b2f": room(307, {3: _ball("Poke Ball over the hill", "EARTH_PLATE", "xy_ball_refl_8", name="the Earth Plate")},
                       {}, links={306: ("v", "ROOM:b1f")})},
    inside={"42,51": "b1f"})
REFLECTION["art"][51] = REFLECTION["art"][51][:42] + "D" + REFLECTION["art"][51][43:]
# B2F's west pocket (12-14 gap G2, as X): X's zone 308, a passage from B2F's top walkway (its door at 17,4) down to the
# pocket's door (17,24), where the pool of light is. Two doors into one room: pads to each other's exact spots (the room
# "links", as Alola's castle wings).
REFLECTION["rooms"]["pocket"] = room(308, {}, {})
REFLECTION["rooms"]["pocket"]["title"] = "Reflection Cave B2F"
for _rm, _pads in (("b2f", {(17, 4): ("pocket", 7, 1), (17, 24): ("pocket", 7, 16)}),
                   ("pocket", {(7, 0): ("b2f", 17, 3), (7, 17): ("b2f", 17, 25)})):
    _r = REFLECTION["rooms"][_rm]
    for (_x, _y), _to in _pads.items():
        _r["art"][_y] = _r["art"][_y][:_x] + "." + _r["art"][_y][_x + 1:]
        _r.setdefault("links", {})["%d,%d" % (_x, _y)] = list(_to)
REFLECTION["rooms"]["pocket"]["landings"] = [[7, 1], [7, 16]]
REFLECTION["rooms"]["b2f"]["landings"] = [[17, 25]]   # (the pocket's side of B2F, reached from the passage: the map check's start)

# ----------------------------------------------------------------------------------------------------- Shalour City
INTRIGUING = {"trigger": {"zone": [30, 109, 41, 113]}, "condition": ["not:xy_intriguing_stone"], "flag": "xy_intriguing_stone",
              "cast": [{"sheet": "kx_tierno.png", "from": [40, 105], "to": "player",
                        "lines": ["Tierno: Hey! A wandering stone collector gave me this for showing off my dance moves!",
                                  "Tierno: It's an Intriguing Stone. Maybe it's a Mega Stone? You have it!",
                                  "Tierno: The Mega Evolution guru's in the Tower of Mastery, north of here. Let's go!"],
                        "then": "event:xy_intriguing_stone", "leave": [36, 60]}]}
TOWER_GURU = [{"trigger": "enter", "condition": ["not:xy_tower_rival_battled", cond], "flag": "xy_guru_met",
               "cast": [{"sheet": "kx_gentleman.png", "from": [7, 6], "to": "player", "stay": True,
                         "lines": ["Guru: So you are the one who found the Intriguing Stone. Hmm... I'm sorry, it's an ordinary rock.",
                                   "Korrina: Grandpa here is the Mega Evolution guru - and I'm his successor!"]},
                        {"sheet": sheet, "from": [6, 11], "to": "player", "stay": True,
                         "lines": ["%s: There you are! Shauna and I came as fast as we could." % who,
                                   "Guru: Mega Evolution needs two things: a Mega Stone, and a Mega Ring. I have one Mega Ring to give.",
                                   "(Tierno, Shauna and Trevor all shake their heads. That leaves you and %s.)" % who,
                                   "%s: Then let's settle it the Trainer way. A battle!" % who],
                         "then": "event:xy_tower_rival"}]}
              for cond, sheet, who in ((BOY, "kx_serena.png", "Serena"), (GIRL, "kx_calem.png", "Calem"))]
BALCONY = {"trigger": "enter", "condition": ["has_rumble_badge", "not:xy_mega_ring"], "flag": "xy_mega_ring",
           "cast": [{"person": "Korrina",
                     "lines": ["Korrina: You made it to the top! This is where the Mega Ring has always been handed on.",
                               "Korrina: Here - your very own Mega Ring! A Pokemon holding its Mega Stone will answer it in battle.",
                               "Korrina: Huh? One of my Lucario wants to go with you! ...Okay, then. It's yours - Lucarionite and all!",
                               "Korrina: Now, Mega Evolution against Mega Evolution! Talk to me when you're ready!"],
                     "then": "event:xy_mega_ring"}]}
KORRINA_MEGA = {"flag": "xy_korrina_mega_battled", "battle": {   # (X's trainer 188: Successor Korrina, Mega Lucario)
    "name": "Successor Korrina", "class": "GYM_LEADER", "sprite": "korrina.png", "team": [448], "levels": [32], "mega": 448,
    "movesets": {"448": ["SWORDS-DANCE", "POWER-UP-PUNCH", "METAL-SOUND", "BONE-RUSH"]}, "is_boss_battle": True,
    "rewards": {"balls": 3},
    "dialogue": {"player_won": ["Korrina: Your bond with Lucario is the real thing! Take good care of each other!"],
                 "player_lost": ["Korrina: Mega Evolution is all about the bond. Keep at it!"]}},
    "lines": ["Korrina: Ready? Mega Evolution against Mega Evolution!"],
    "done": ["Korrina: Your Lucario looks happy with you. I knew it would!"]}
# ====================================================================================================== batch 6 (11-30)
# Shalour's gate to Route 12 (173): a room of Shalour's, its far door straight onto Route 12. Your rival meets you here
# after Korrina's Mega Lucario and hands over HM03 Surf (Bulbapedia's walkthrough: "near the east gate").
OUTSIDE.update({173: 172})


def _door_tiles(rm, z, to, ch, target):
    """Every tile of X's door warp from zone z to zone to (a gate's wide doors) becomes the way out ch -> target."""
    d = next(d for d in _geo(z)["doors"] if d["to"] == to)
    rows = [list(r) for r in rm["art"]]
    for k in range(max(1, d["w"])):
        for j in range(max(1, d["h"])):
            rows[d["y"] + j][d["x"] + k] = ch
    rm["art"] = ["".join(r) for r in rows]
    rm["exits"][ch] = target
    return rm


SURF_SCENE = [{"trigger": "enter", "condition": ["xy_korrina_mega_battled", "not:xy_surf", cond], "flag": "xy_surf",
               "cast": [{"sheet": sheet, "from": [1, 5], "to": "player", "stay": True,
                         "lines": ["%s: There you are! That was some battle up on the tower." % who,
                                   "%s: Route 12 is all water and fields from here. You'll want this - HM03, Surf!" % who],
                         "then": "event:xy_surf", "leave": [0, 5]}]}
              for cond, sheet, who in ((BOY, "kx_serena.png", "Serena"), (GIRL, "kx_calem.png", "Calem"))]
SHALOUR_GATE = _door_tiles(_door_tiles(
    room(173, {0: _say("Gate guard", "Welcome. Route 12 is just outside."),
               2: _say("Clerk", "You know what? The Skiddo at the ranch out there are surprisingly comfy to ride!")},
         {}, scenes=SURF_SCENE),
    173, 172, "v", "OUT:78,136"), 173, 270, ">", "KALOS_ROUTE_12")

SHALOUR = town(
    172, {0: _say("Backpacker", "The Tower of Mastery holds the secret of Mega Evolution, they say."),
          3: _say("Backpacker", "The beach is the best place to watch the tide come in."),
          5: _say("Trevor", "Trevor: Let's compare Pokedexes! ...Hmm, you've seen a lot. I'll catch up - I won't give up!",
                  condition=["not:xy_guru_met"]),
          11: [_take(_gift("Hiker", ["An Intriguing Stone? Would you swap it for my Sun Stone? ...Thanks!"], "SUN_STONE", "xy_sun_stone",
                           ["A stone for a stone. Fair's fair!"], condition=["world:kalos_story:item:INTRIGUING_STONE", "xy_tower_rival_battled"]),
                     "INTRIGUING_STONE"),   # (a swap: the Intriguing Stone goes, 12-01)
               _say("Hiker", "I collect odd stones. Find any, come and see me!",
                    condition=["not:world:kalos_story:item:INTRIGUING_STONE", "not:xy_sun_stone"]),
               _say("Hiker", "That Intriguing Stone of yours... show it to the guru first, then come back!",
                    condition=["world:kalos_story:item:INTRIGUING_STONE", "not:xy_tower_rival_battled"]),
               _say("Hiker", "A stone for a stone. Fair's fair!", condition=["xy_sun_stone"])],
          9: _ball("Poke Ball by the tower wall", "MAX_ETHER", "xy_ball_shalour_1", name="a Max Ether")},
    {},
    {174: ("center", "center"), 175: ("gym", "gym"), 176: ("house", "house_far"), 177: ("house", "house_bell"),
     178: ("house", "house_dex"), 179: ("house", "house_berry"), 180: ("house", "house_moves"), 181: ("house", "tower"),
     305: ("gate", None, "REFLECTION_CAVE"), 173: ("gate", "gate")},
    rooms={
        "gate": SHALOUR_GATE,
        "center": room(174, {4: {"text": "Nurse", "action": "HEAL"}, 10: {"text": "Shop", "action": "SHOP"},
                             11: {"text": "Shop ", "action": "SHOP"},
                             3: _say("Mr. Bonding", "Mr. Bonding: Hello once more!"),
                             0: _say("Backpacker", "A shining stone was found here long ago, and the tower was built to guard it.")}, {}),
        "gym": room(175, {1: [{"text": "Gym", "action": "GYM", "_look": "sheet:kx_korrina.png", "condition": ["not:has_rumble_badge"]},
                              _say("Korrina", "Korrina: Meet me at the top of the Tower of Mastery!", condition=["has_rumble_badge"])],
                          0: _say("Gym guide", "Welcome to Shalour Gym! Beat each roller skater and a rail rises toward Korrina!"),
                          8: _gym_trainer5(1, "Roller Skater Shun", [674, 538, 67], [27, 27, 27],
                                           "Roller Skater Shun: Can you keep up with me?", "Roller Skater Shun: Wiped out!"),
                          9: _gym_trainer5(2, "Roller Skater Rolanda", [539, 297], [27, 29],
                                           "Roller Skater Rolanda: Roll with the punches!", "Roller Skater Rolanda: Knocked flat!"),
                          10: _gym_trainer5(3, "Roller Skater Dash", [214], [30],
                                            "Roller Skater Dash: Nobody's faster on wheels!", "Roller Skater Dash: Too fast for me..."),
                          11: _gym_trainer5(4, "Roller Skater Kate", [307, 619], [28, 28],
                                            "Roller Skater Kate: Spin, skate, strike!", "Roller Skater Kate: I'm spun out!")}, {}),
        "house_far": room(176, {1: _say("Girl", "I left my luggage somewhere far away. I'll just have to go back for it someday..."),
                                2: _say("Rising Star", "A Pokemon that's grown a lot since you met it - now that's something.")}, {}),
        "house_bell": room(177, {3: _gift("Madame", ["Oh my! Your Pokemon looks so happy. Take this Soothe Bell!"], "SOOTHE_BELL",
                                          "xy_soothe_bell", ["A Pokemon holding a Soothe Bell grows friendly faster."],
                                          _look="sheet:g5_kalos_madame.png"),   # (Jordan 12-10: Kalos's Madame, Gen 5)
                                 1: _say("Battle Girl", "Battles aren't the only thing. I'm the best at eating, for one!")}, {}),
        "house_dex": room(178, {0: _gift("Scientist", ["A Coastal Kalos Pokedex! Let me see... Splendid. Take this Eviolite!"],
                                         "EVIOLITE", "xy_eviolite", ["An Eviolite toughens a Pokemon that can still evolve."]),
                                1: _say("Black Belt", "Train hard, eat well, sleep well. That's all there is to it!")}, {}),
        "house_berry": room(179, {0: [_take(_gift("Psychic", ["Got a Sitrus Berry? I'd swap you a Leppa Berry for it. ...Thanks!"], "LEPPA_BERRY",
                                              "xy_leppa_swap", ["A Leppa Berry restores PP. Good trade!"],
                                              condition=["world:kalos_story:item:SITRUS_BERRY"]), "SITRUS_BERRY"),
                                  _say("Psychic", "Got a Sitrus Berry? I'd swap you a Leppa Berry for it. ...Another time, then.",
                                       condition=["not:world:kalos_story:item:SITRUS_BERRY", "not:xy_leppa_swap"])],
                                  1: _say("Battle Girl", "I wish I could Fly to the Berry fields every day.")}, {}),
        "house_moves": room(180, {0: _say("Man", "I want to see every single move a Pokemon can learn..."),
                                  1: _say("Punk", "All the time you spend with your Pokemon - it all counts for something!")}, {}),
        "tower": room(181, {6: _say("Black Belt", "This Lucario statue has stood here since ancient times."),
                            5: _say("Guru", "Guru: Korrina waits for you at the very top of the tower. Go on up!",
                                    condition=["has_rumble_badge", "not:xy_mega_ring"]),
                            4: _say("Korrina", "Korrina: Beat me at my Gym first - then come back, and we'll talk Mega Rings!",
                                    condition=["xy_tower_rival_battled", "not:has_rumble_badge"])},
                      {}, box=(0, 0, 40, 38), links={186: ("g", "ROOM:guru"), 184: ("^", "ROOM:tower_5f")},
                      stairs={(19, 27): ("h", "ROOM:tower_2f"), (21, 27): ("i", "ROOM:tower_4f")}),
        "guru": room(186, {3: [_gift("Guru", ["Guru: You hold a Mega Ring now. Then this stone belongs with you too.",
                                              "Guru: It came to the tower from far away - the stone of the forest's other bug."],
                                     "HERACRONITE", "xy_guru_forest_mega", ["Guru: Mega Evolution is a bond between Trainer and Pokemon."],
                                     condition=["xy_mega_ring_got", "world:kalos_story:version_x"]),
                               _gift("Guru", ["Guru: You hold a Mega Ring now. Then this stone belongs with you too.",
                                              "Guru: It came to the tower from far away - the stone of the forest's other bug."],
                                     "PINSIRITE", "xy_guru_forest_mega", ["Guru: Mega Evolution is a bond between Trainer and Pokemon."],
                                     condition=["xy_mega_ring_got", "world:kalos_story:version_y"]),
                               _say("Guru", "Guru: Mega Evolution is a bond between Trainer and Pokemon. Never forget it.",
                                    condition=["xy_tower_rival_battled", "not:xy_mega_ring_got"])]},   # (12-01: the version
                     #  exclusives - Santalune Forest has your version's stone, the guru the other's after the Mega Ring)
                     {}, links={181: ("v", "ROOM:tower")}, scenes=TOWER_GURU),
        "tower_2f": room(183, {1: _say("Roller Skater", "Want to know a secret? The guru's real name is Gurkinn!"),
                               0: _say("Man", "Long ago, a Trainer and a Lucario found two strange stones here...")}, {},
                         links={181: ("v", "ROOM:tower")}),
        "tower_5f": room(184, {0: _say("Backpacker", "The guru's family has guarded Mega Evolution for generations."),
                               1: _say("Woman", "Professor Sycamore studied here once, to learn about Mega Evolution."),
                               2: _say("Lucario", "Lucario: Luccaaar!")}, {},
                         links={181: ("v", "ROOM:tower")}, stairs={(4, 1): ("^", "ROOM:tower_top")}),
        "tower_4f": room(185, {0: _gift("Ace Trainer", ["You climbed all this way! Here, take TM039, Low Sweep."], "TM039",
                                        "xy_low_sweep", ["Low Sweep lowers the foe's Speed, too."]),
                               1: _say("Poke Fan", "From up here you can see all of Shalour!")}, {},
                         links={181: ("v", "ROOM:tower")}),
        "tower_top": room(182, {2: {"text": "Korrina", "action": "EVENT", "event": KORRINA_MEGA, "condition": ["has_rumble_badge"]},
                                0: _say("Lucario", "Lucario: Gwaar!"), 1: _say("Lucario", "Lucario: Gwaar!")},
                          {}, links={181: ("v", "ROOM:tower_5f")}, scenes=[BALCONY]),
    },
    scenes=[INTRIGUING],
)


# (Korrina stands on the Gym's middle floor; X's rails reach it from the ring once the four skaters are beaten - here
#  one rail row from the west ring, and Korrina's battle still waits on all four, as Santalune's and Cyllage's do)
_GYM5 = SHALOUR["rooms"]["gym"]
_GYM5["art"][26] = _GYM5["art"][26][:9] + "." * 16 + _GYM5["art"][26][25:]
_HALL = SHALOUR["rooms"]["tower"]   # (three tiles at the crop's edge over gaps in X's floor mesh: shut, as live3d's covers() asks)
for _x, _y in ((10, 0), (10, 29), (10, 30)):
    _HALL["art"][_y] = _HALL["art"][_y][:_x] + "c" + _HALL["art"][_y][_x + 1:]


# ====================================================================================================== batch 6 (11-30)
# Route 12 (Lapras, the Baa de Mer Ranch), Azure Bay, Coumarine City (the bay below, Hillcrest above, the monorail
# between: Sycamore's Fly, your rival's battle, Ramos's vine Gym), Coumarine's gate (the Mountain Pokedex), Route 13 (the
# Power Plant Pass) and the Kalos Power Plant (Team Flare, Aliana). X's grids, people, doors and trainers; the order of
# events from Bulbapedia's walkthrough Part 7; ball contents from Serebii / Bulbapedia, matched by where they lie.
LOOK.update({4104: "mon:672", 4113: "mon:672", 18: "kx_gardener.png", 61: "kx_gym_guide.png", 80: "kx_ace_f.png",
             97: "kx_man_2.png", 98: "kx_woman_1.png", 164: "kx_swimmer_f.png", 152: "kx_man_2.png", 165: "kx_fisher.png"})
OUTSIDE.update({271: 270, 188: 187, 189: 188, 190: 188, 191: 188, 192: 187, 193: 188, 194: 187, 195: 194, 196: 187,
                197: 188, 198: 188, 199: 188, 336: 335, 337: 336, 338: 336})


def _gym_trainer6(n, name, team, levels, intro, won, girl=False):
    """A Coumarine Gym Pokemon Ranger (its flag counts toward the Gym, as Santalune's)."""
    b = {"name": name, "class": "POKEMON_RANGER", "sprite": "pt_ranger_f.png" if girl else "pt_ranger_m.png", "team": team,
         "levels": levels, "rewards": {"balls": 2}, "dialogue": {"player_won": [won]}}
    return {"text": name, "action": "EVENT", "_look": "sheet:" + ("kx_ranger_f.png" if girl else "kx_ranger_m.png"),
            "event": {"lines": [intro], "battle": b, "flag": "gym_trainer_COUMARINE_CITY_%d" % n, "done": [won]}}


# ----------------------------------------------------------------------------------------------------------- Route 12
ROUTE_12 = route(
    270, {0: [{"text": "Pokemon Breeder", "action": "EVENT", "flag_condition": "not xy_lapras_got",
               "event": {"lines": ["This kind Lapras once saved me from drowning. I can't afford to show it the wide world...",
                                   "Would you take it with you? Lapras! Off you go - swim all across Kalos!"],
                         "gift_pokemon": 131, "gift_level": 30, "flag": "xy_lapras_got"}},
              _say("Pokemon Breeder", "Raise Pokemon while you travel. They get all kinds of experiences that way!",
                   condition=["xy_lapras_got"])],
          1: _say("Woman by the gate", "Not a good idea to leave Shalour while you've still got business with Korrina!",
                  condition=["not:xy_korrina_mega_battled"]),
          12: _say("Skiddo", "Snrff snarf... It's a sleeping Skiddo."),
          13: _say("Skiddo", "Grffoo... It's a sleeping Skiddo."),
          14: _say("Skiddo", "Snrffoo... It's a sleeping Skiddo."),
          15: _say("Skiddo", "Skiddo: Baaah! (It looks happy to see you.)"),
          16: _say("Skiddo", "Skiddo: Meeeh! (It nuzzles your hand.)"),
          19: _say("Skiddo", "Skiddo: Baa! (It's munching on the grass.)"),
          5: _ball("Poke Ball north of the cottage", "SACHET", "xy_ball_r12_1", name="a Sachet"),
          7: _ball("Poke Ball by the three ledges", "SHINY_STONE", "xy_ball_r12_2", name="a Shiny Stone"),
          6: _ball("Poke Ball east of the ranch", "WHIPPED_DREAM", "xy_ball_r12_3", name="a Whipped Dream"),
          4: _ball("Poke Ball southwest of the ranch", "LEFTOVERS", "xy_ball_r12_4", name="Leftovers")},
    {2: ["ROUTE 12", "Fourrage Road"], 3: ["TRAINER TIPS", "Pokemon can use moves like Surf outside battle even when they're too tired to fight!"],
     6: ["Baa de Mer Ranch"]},
    edges={187: "COUMARINE_CITY"},
    exits={"<": ("SHALOUR_CITY", [(1, y) for y in range(28, 31)]), "^": ("AZURE_BAY", [(x, 0) for x in range(97, 102)])},
    trainers={20: ("Backpacker Joren", 3), 21: ("Pokemon Breeder Foster", 3), 22: ("Pokemon Breeder Amala", 3),
              23: ("Fisherman Murray", 3), 24: ("Swimmer Alessandro", 3), 25: ("Youngster Aidan", 3)},
    rooms={"cottage": room(271, {0: _gift("Girl", ["I love Skiddo so much, it's like I've been hit by Attract! Here - this TM, so you know how I feel!"],
                                          "TM240", "xy_tm_attract",
                                          ["Under Attract, a Pokemon often can't bring itself to attack one of the other gender."]),
                                 1: _say("Ranch hand", "You can't pick things up off the ground while riding a Skiddo. It'd be rude!")}, {})},
    inside={"35,20": "cottage"})
ROUTE_12["art"][20] = ROUTE_12["art"][20][:35] + "D" + ROUTE_12["art"][20][36:]

# ---------------------------------------------------------------------------------------------------------- Azure Bay
# (The Sea Spirit's Den in the middle, 351, waits for the post-game legends' batch; Sky Trainers Indra and Elata (Sky
#  Battles) are left out: no Sky Battles yet.)
AZURE_BAY = route(
    357, {0: [_gift("Old man", ["Do you have a Mega Ring? Is that what this stone is reacting to?",
                                "I see... Then you should take it with you. An Ampharosite!"],
                    "AMPHAROSITE", "xy_ampharosite",
                    ["If Korrina and the guru trust you, you'll master the bond with your Pokemon."],
                    condition=["world:kalos_story:item:MEGA_RING"]),
              _say("Old man", "This stone of mine reacts to something... but not to you, it seems.",
                   condition=["not:world:kalos_story:item:MEGA_RING"])],
          # (X's 13 and 14 stand on rock islets its walk grid rings shut: left out)
          11: _ball("Poke Ball on the northwest isle", "DIVE_BALL", "xy_ball_azure_1", name="a Dive Ball"),
          10: _ball("Poke Ball by the cave", "SPLASH_PLATE", "xy_ball_azure_2", name="the Splash Plate"),
          9: _ball("Poke Ball on the east isle", "BIG_PEARL", "xy_ball_azure_3", name="a Big Pearl"),
          7: _ball("Poke Ball on the southwest island", "DEEP_SEA_TOOTH", "xy_ball_azure_4", name="a Deep Sea Tooth"),
          12: _ball("Poke Ball in the island's middle", "DEEP_SEA_SCALE", "xy_ball_azure_5", name="a Deep Sea Scale"),
          8: _ball("Poke Ball on the island's south side", "TM105", "xy_ball_azure_6", name="TM105 (X-Scissor)")},
    {1: ["ADVANCED TIPS", "You can fish from your Pokemon's back while you Surf!"]},
    exits={"v": ("KALOS_ROUTE_12", [(x, 192) for x in range(97, 102)])},
    trainers={15: ("Fisherman Ewan", 3), 16: ("Swimmer Kieran", 3), 17: ("Swimmer Romy", 3), 18: ("Swimmer Isla", 3)})

# ----------------------------------------------------------------------------------------------------- Coumarine City
# The bay (187) is the map; Hillcrest (188, the city's upper half on the butte) is a room of it, reached by the monorail:
# Seaside Station (192) and Hillcrest Station (193) are joined by their platforms. The Pokemon Center, Ramos's Gym and
# the gate to Route 13 (189) open off Hillcrest.
SYC_FLY = {"trigger": "enter", "condition": ["xy_mega_ring_got", "not:xy_fly"], "flag": "xy_fly",
           "cast": [{"person": "Professor Sycamore",
                     "lines": ["Sycamore: Why hello! Congratulations - you've got everything Mega Evolution needs!",
                               "Sycamore: A Mega Stone for the Pokemon, a Mega Ring for the Trainer... and a strong bond between them.",
                               "Diantha: A strong bond... like Kalos's Legendary Pokemon, found here and nowhere else?",
                               "Sycamore: What an excellent point! The more you know, the more there is to research!",
                               "Sycamore: Oh, that's right! I came to give you this. Fly takes you to any Pokemon Center you've been to!"],
                     "then": "event:xy_fly"}]}
RIVAL_COUMARINE = [{"trigger": {"zone": [5, 9, 7, 9]}, "condition": ["not:xy_coumarine_rival_battled", cond],
                    "flag": "xy_coumarine_rival",
                    "cast": [{"sheet": sheet, "from": [6, 15], "to": "player", "stay": True,
                              "lines": ["%s: Sorry I'm late! So... will you show me Mega Evolution?" % who,
                                        "%s: Whether you use it is up to you. But I want to know everything that makes Pokemon special." % who],
                              "then": "event:xy_coumarine_rival"}]}
                   for cond, sheet, who in ((BOY, "kx_serena.png", "Serena"), (GIRL, "kx_calem.png", "Calem"))]
HILLCREST_SCENES = RIVAL_COUMARINE + [
    {"trigger": {"zone": [3, 40, 9, 40]}, "condition": ["has_plant_badge", "not:xy_lysandre_clip"], "flag": "xy_lysandre_clip",
     "cast": [], "call": ["(Your Holo Caster chimes: a Holo Clip from Lysandre!)",
                          "Lysandre: So you have learned to use Mega Evolution. Splendid.",
                          "Lysandre: Use that power well... for a more beautiful world."]}]
MOUNTAIN_DEX = {"trigger": {"zone": [2, 8, 6, 8]}, "condition": ["has_plant_badge", "not:xy_mountain_dex"], "flag": "xy_mountain_dex",
                "cast": [{"sheet": "kx_sina.png", "from": [4, 13], "to": "player", "stay": True,
                          "lines": ["Sina: How dare you keep us waiting! ...Ha! Just kidding.",
                                    "Dexio: The professor sent us to the Power Plant. But the gate to Lumiose is shut - a power cut.",
                                    "Sina: So there's Central Kalos and Coastal Kalos. What comes next? ...Mountain Kalos!",
                                    "Sina: Let me power up your Pokedex again!"],
                          "then": "event:xy_mountain_dex", "leave": [5, 15]},
                         {"sheet": "kx_dexio.png", "from": [6, 13], "to": "player",
                          "lines": ["Dexio: You look more grown-up somehow. ...Bon voyage!"], "leave": [5, 15]}]}
COUMARINE_GATE = _door_tiles(
    room(189, {0: _say("Gate guard", "Hi there! You'll find Route 13 right through this gate!"),
               1: _gift("Punk", ["Hey, yo! Take this!"], "BLACK_SLUDGE", "xy_black_sludge",
                        ["Give Black Sludge to a Poison-type and see what happens. Or Trick it onto a foe!"]),
               2: [_say("Man", "I need to get to Lumiose, but its gate's closed. A power cut! How?",
                        condition=["not:kalos_power_plant_cleared"]),
                   _say("Man", "Team Flare was stealing the Power Plant's energy? What thugs!",
                        condition=["kalos_power_plant_cleared"])]},
         {}, links={188: ("^", "ROOM:hillcrest")}, scenes=[MOUNTAIN_DEX]),
    189, 272, "v", "KALOS_ROUTE_13")
COUMARINE_GYM = room(
    191, {1: [{"text": "Gym", "action": "GYM", "_look": "sheet:kx_ramos.png", "condition": ["not:has_plant_badge"]},
              _say("Ramos", "Ramos: A frail blade o' grass can break through concrete. I can't help admirin' that strength.",
                   condition=["has_plant_badge"], _look="sheet:kx_ramos.png")],
          0: _say("Gym guide", "Ramos's Gym is all about Grass! See a vine, grab it and swing on up - Rangers wait on the way.")},
    {}, links={188: ("v", "ROOM:hillcrest")},
    extra_people=[(66, 73, _gym_trainer6(1, "Pokemon Ranger Chaise", [512], [32], "Pokemon Ranger Chaise: Swing by, will you?",
                                         "Pokemon Ranger Chaise: I lost my grip!")),
                  (75, 64, _gym_trainer6(2, "Pokemon Ranger Brooke", [315, 413], [30, 30],
                                         "Pokemon Ranger Brooke: The tree is our home - and our battlefield!",
                                         "Pokemon Ranger Brooke: Withered...", girl=True)),
                  (70, 72, _gym_trainer6(3, "Pokemon Ranger Twiggy", [44, 103], [29, 31],
                                         "Pokemon Ranger Twiggy: You'll have to get past me first!",
                                         "Pokemon Ranger Twiggy: Snapped like a twig!", girl=True)),
                  (74, 66, _gym_trainer6(4, "Pokemon Ranger Maurice", [597, 455, 271], [29, 29, 29],
                                         "Pokemon Ranger Maurice: Ramos is just above. Not so fast!",
                                         "Pokemon Ranger Maurice: Go on, he's waiting."))])
# (X's Gym is a great tree climbed by ropes and swinging vines on several floors, which one flat walk grid can't hold:
#  its grid lays Ramos's floor over the entrance. Here the Rangers stand on the ground floor, and Ramos where X has him.)

COUMARINE = town(
    187, {0: _say("Man on the square", "When I was a child, I saw a Trainer with a great Ampharos out on Azure Bay..."),
          1: _gift("Fisherman", ["A wandering young Trainer! I bet you want to fish for every Pokemon in the water.",
                                 "Then how about a rod? Here you are - one Good Rod!"],
                   "GOOD_ROD", "xy_good_rod", ["Take that Good Rod for a spin, all right?"]),
          2: {"text": "Incense vendor", "action": "EVENT",   # (X's stall: all nine incenses, $9600 each; 12-17)
              "event": {"lines": ["I've travelled all over the world collecting incenses! Each one helps a baby Pokemon hatch.",
                                  "Have the right parent hold one at the Day Care, and see what its Egg holds!"],
                        "stock": ["SEA_INCENSE$9600", "LAX_INCENSE$9600", "ROSE_INCENSE$9600", "PURE_INCENSE$9600", "ROCK_INCENSE$9600",
                                  "ODD_INCENSE$9600", "LUCK_INCENSE$9600", "FULL_INCENSE$9600", "WAVE_INCENSE$9600"]}},
          3: _gift("Ace Trainer", ["Totally random TM quiz! Which move makes the target lose focus and lowers its Sp. Atk?",
                                   "Confide! Correct, correct, CORRECT! As promised, a TM!"],
                   "TM288", "xy_tm_quiz", ["That was my only question - and you aced it!"]),
          4: _say("Woman by the hotel", "My Magikarp is so cute when it gobbles up Poke Puffs..."),
          5: _say("Worker", "What's going on at the Kalos Power Plant? Lumiose City is getting less power than usual."),
          6: _say("Woman by the station", "The Power Plant on Route 13 is the pride of Kalos!")},
    {7: ["SEASIDE STATION", "Take the monorail to the Pokemon Center and the Gym!"],
     8: ["The sign on the table says: \"I'll place one Berry here a day.\""]},
    {192: ("house", "seaside"), 194: ("house", "hotel"), 196: ("house", "house_scarf")},
    rooms={
        "seaside": room(192, {1: _say("Professor Sycamore", "Sycamore: Bonds... the more you learn, the more there is to research!",
                                      condition=["xy_fly"]),
                              0: _say("Diantha", "Diantha: Let's have a battle the next time we meet! I'm looking forward to it."),
                              3: _say("Attendant", "Welcome. Will you be riding the monorail? The platform's right behind me."),
                              2: _say("Waitress", "Even the movie star Diantha rides the monorail! It's a one-track mind around here!"),
                              4: _say("Boy", "Monorails are cool! You can see really far from the window!")},
                        {}, stairs={(6, 1): ("t", "ROOM:hill_station")}, scenes=[SYC_FLY]),
        "hill_station": room(193, {0: _gift("Man", ["The monorail going back and forth reminds me of a Metronome. Here - take one!"],
                                            "METRONOME", "xy_metronome",
                                            ["A Pokemon holding a Metronome gets stronger using one move over and over!"]),
                                   1: _say("Woman", "The view from Hillcrest is the best in Coumarine."),
                                   2: _say("Boy", "Which is cooler: Pokemon or monorails? I say both!"),
                                   3: _say("Girl", "The monorail runs all day long!"),
                                   4: _say("Attendant", "Hello! The monorail down to the bay leaves from the platform behind me.")},
                             {}, links={188: ("v", "ROOM:hillcrest")}, stairs={(6, 1): ("t", "ROOM:seaside")}),
        "hillcrest": room(188, {0: _say("Girl", "Having lots of Poke Miles will give you a big smile!"),
                                1: _say("Girl by the steps", "Rain Dance makes Thunder never miss! Drizzle, you're fantastic!"),
                                2: _say("Tierno", "Tierno: If you've got a Pokemon that knows a cool move, show it to me! It'll take my dancing to the next level!"),
                                6: _say("Man", "The legends say Kalos's Legendary Pokemon is in a deep, deep sleep."),
                                7: _say("Woman", "I met my Helioptile near the Power Plant on Route 13!"),
                                5: _ball("Poke Ball on the cliff by the Gym", "SKY_PLATE", "xy_ball_coumarine_1", name="the Sky Plate")},
                          {5: ["COUMARINE CITY", "The city where bay and butte are bound."],
                           6: ["COUMARINE CITY POKEMON GYM", "Leader: Ramos", "The old growth is still in bloom!"],
                           7: ["HILLCREST STATION", "The monorail leaves from here."]},
                          links={191: ("g", "ROOM:gym"), 190: ("k", "ROOM:center"), 193: ("q", "ROOM:hill_station"),
                                 197: ("h", "ROOM:house_sync"), 198: ("i", "ROOM:house_treats"), 199: ("j", "ROOM:house_song"),
                                 189: ("v", "ROOM:gate")},
                          scenes=HILLCREST_SCENES),
        "center": room(190, {3: {"text": "Nurse", "action": "HEAL"},
                             2: _say("Mr. Bonding", "Mr. Bonding: Hello again!"),
                             0: _say("Rising Star", "Pokemon from a Trainer in another country are a little easier to raise!"),
                             1: _say("Ace Trainer", "I hear some Pokemon in hordes have rare Abilities!"),
                             4: _say("Woman", "Pokemon-Amie lets you play with your Pokemon anywhere!"),
                             8: _say("Man", "The Player Search System links you with Trainers all over the world!")},
                       {}, links={188: ("v", "ROOM:hillcrest")},
                       extra_people=[(12, 3, {"text": "Shop", "action": "SHOP", "_look": "sheet:kx_clerk.png"})]),
        "gym": COUMARINE_GYM,
        "house_sync": room(197, {0: _say("Scientist", "Do you know Dr. Fennel from Unova? She made the amazing Game Sync!"),
                                 1: _say("Lass", "Pokemon with Insomnia or Vital Spirit just won't fall asleep for you."),
                                 2: _say("Poke Fan", "Pokemon dream when they're tucked in with Game Sync. Amazing!")},
                           {}, links={188: ("v", "ROOM:hillcrest")}),
        "house_treats": room(198, {1: _say("Man", "Sharing treats, having fights... things that seem a loss can't be done alone."),
                                   2: _say("Man", "If there are leftover treats, the stronger one gets them!"),
                                   0: _say("Furfrou", "Furfrou: Ghe he he!")},
                             {}, links={188: ("v", "ROOM:hillcrest")}),
        "house_song": room(199, {0: _say("Singer", "Got to get it to get it! That's my song. Thanks for listening - come again!"),
                                 2: _say("Ace Trainer", "Triple Battles and Rotation Battles started in Unova, I heard."),
                                 3: _gift("Girl", ["I'll mimic a Pokemon's cry! ...Correct! You know your partner's voice. A little gift!"],
                                          "POKE_TOY", "xy_poke_toy", ["You can recognise the Pokemon you always hear, right?"])},
                           {}, links={188: ("v", "ROOM:hillcrest")}),
        "gate": COUMARINE_GATE,
        "hotel": room(194, {2: _say("Receptionist", "Welcome to the Coumarine Hotel!"),
                            3: _say("Marill", "Marill: Rrr rill!"),
                            4: _say("Tourist", "I'm just like Ramos! I always keep a Gogoat with me too!"),
                            5: _say("Tourist", "Diantha the movie star stays at this hotel often. Imagine!")},
                      {}, links={195: ("^", "ROOM:hotel_2f")}),
        "hotel_2f": room(195, {0: {"text": "Game Director", "action": "EVENT", "event": {   # (X: the Oval Charm for the Kalos
                                   "stages": [                                            #  Pokedex, the Shiny Charm for the National)
                                       {"flag": "xy_oval_charm", "ready": ["dex_caught:KALOS"], "gift_item": {"OVAL_CHARM": 1},
                                        "lines": ["Game Director: Is that... the Kalos Pokedex? Every page filled in! Splendid work!",
                                                  "Game Director: A game is only as good as its players. Please take this Oval Charm.",
                                                  "Game Director: It's said Eggs turn up at the Day Care more often for whoever carries it.",
                                                  "You received the Oval Charm!"]},
                                       {"flag": "xy_shiny_charm", "ready": ["dex_caught:NATIONAL:721"], "gift_item": {"SHINY_CHARM": 1},
                                        "lines": ["Game Director: The National Pokedex, complete?! You've met every Pokemon there is!",
                                                  "Game Director: This is the Shiny Charm. With it, Pokemon in rare colours are said to appear more often.",
                                                  "You received the Shiny Charm!"]}],
                                   "then": {"lines": ["Game Director: Hello! I am the Game Director. Fill in your Pokedex and come and show me!"]}}},
                               1: _say("Gentleman", "Team Flare are out and about causing a ruckus. Nothing good comes of that lot."),
                               2: _say("Tourist", "Give a Pokemon a Lucky Egg and it earns a bit more Exp.!")},
                         {}, links={194: ("v", "ROOM:hotel")}),
        "house_scarf": room(196, {0: _say("Lady", "Well, a travelling Trainer. Walking all over the place - how terrible."),
                                  1: _gift("Gentleman", ["Don't mind my wife. I used to buy Silk Scarves for her...",
                                                         "But I think one would do more good with someone like you."],
                                           "SILK_SCARF", "xy_silk_scarf", ["Your youth is too much for us older folks!"]),
                                  2: _say("Furfrou", "Furfrou: Ouaf-ouaf-fouaf!")}, {}),
    },
    edges={270: "KALOS_ROUTE_12"},
    scenes=[{"trigger": {"zone": [8, 21, 8, 28]}, "condition": ["not:xy_coumarine_call"], "flag": "xy_coumarine_call",
             "cast": [], "call": ["(Your Holo Caster chimes: a Holo Clip from your rival!)",
                                  "{rival_name}: I'm in Coumarine too! Meet me outside the Gym - I want to see your Mega Evolution!"]}],
)

# ----------------------------------------------------------------------------------------------------------- Route 13
# (The way down to Lumiose, X's gate 72, opens with the city: batch 7. Its grind rails, Rock Smash rocks and most hidden
#  items wait too.)
R13_GRUNT = {"flag": "xy_r13_grunt_battled", "battle": {   # (X's trainer 308)
    "name": "Team Flare Grunt", "class": "TEAM_FLARE", "sprite": "flare_grunt.png", "team": [229, 42], "levels": [31, 33],
    "rewards": {"balls": 3},
    "dialogue": {"player_won": ["Team Flare Grunt: This is stylishly bad! Fine - go on in, if you're so stylish!"],
                 "player_lost": ["Team Flare Grunt: A stylish deduction - and a stylish win!"]}},
    "lines": ["Team Flare Grunt: H-how do you have a Power Plant Pass?!",
              "Team Flare Grunt: Aha - a stylish deduction! You picked up the one I dropped by that boulder! Hand it over!"],
    "done": ["Team Flare Grunt: I'll stylishly run away now!"]}
ROUTE_13 = route(
    272, {2: [_say("Team Flare Grunt", "Team Flare Grunt: I'm stylishly looking for something so I can join the mission at the Power Plant.",
                   condition=["not:world:kalos_story:item:POWER_PLANT_PASS"], _look="sheet:kx_flare_m.png"),
              {"text": "Team Flare Grunt", "action": "EVENT", "event": R13_GRUNT, "_look": "sheet:kx_flare_m.png",
               "condition": ["world:kalos_story:item:POWER_PLANT_PASS", "not:xy_r13_grunt_battled"]}],
          0: _say("Scientist", "Those people in red suits... nobody worth anything hangs out with a group in outfits like that."),
          25: _say("Worker", "Pokemon around here pop out at you. Maybe the Power Plant's electricity does something to them..."),
          13: [_say("Worker", "Is the power not getting through? The gate to Lumiose won't open...", condition=["not:kalos_power_plant_cleared"]),
               _say("Worker", "Were the folks at the Power Plant on holiday or something?", condition=["kalos_power_plant_cleared"])],
          9: _ball("Poke Ball in the northwest", "TM023", "xy_ball_r13_1", name="TM023 (Charge Beam)"),
          8: _ball("Poke Ball by the middle rocks", "BURN_HEAL", "xy_ball_r13_3", name="a Burn Heal"),
          11: _ball("Poke Ball east of the Lumiose gate", "RARE_CANDY", "xy_ball_r13_4", name="a Rare Candy"),
          # (X's 7, 10 and 12 - the Smooth Rock, Sun Stone and Flame Plate - lie past its grind rails and Rock Smash
          #  rocks: with those, later)
          },
    {1: ["ROUTE 13", "Lumiose Badlands"], 2: ["TRAINER TIPS", "Electric-type Pokemon can't be paralysed!"],
     6: ["Scratched into the rock: \"The flower Pokemon... the Pokemon given eternal life...\""]},
    exits={"^": ("COUMARINE_CITY", [(x, 1) for x in range(91, 94)]), "p": ("KALOS_POWER_PLANT", [(20, 52)])},
    barred=[{"tiles": [[20, 52]], "item": "POWER_PLANT_PASS",
             "lines": ["The Power Plant's door is shut tight.", "A pass is needed to unlock this door..."]}])

# ------------------------------------------------------------------------------------------------- Kalos Power Plant
# 335 the long hall in (the route), 336 the first room, 337 the generator hall (its walkway round, the bridge out to the
# middle where the Admin and Aliana wait), 338 the workers' room.
PLANT_ADMIN = {"flag": "xy_plant_admin_battled", "battle": {   # (X's trainer 174)
    "name": "Team Flare Admin", "class": "FLARE_ADMIN", "sprite": "g5_flare_admin_m.png", "team": [229], "levels": [36],
    "rewards": {"balls": 4}, "is_boss_battle": True,
    "dialogue": {"player_won": ["Team Flare Admin: Grr... Aliana! Your turn!"], "player_lost": ["Team Flare Admin: Nobody gets in our way!"]}},
    "lines": ["Team Flare Admin: I didn't think anyone was left after we dealt with the workers. Let's see what you've got!"],
    "done": ["Team Flare Admin: We already have enough energy for the device anyway..."]}
PLANT_ALIANA = {"flag": "kalos_power_plant_cleared", "battle": {   # (X's trainer 175)
    "name": "Team Flare Aliana", "class": "FLARE_ADMIN", "sprite": "scientist.png", "team": [262], "levels": [38],
    "movesets": {"262": ["ROAR", "SWAGGER", "ASSURANCE", "SCARY-FACE"]}, "rewards": {"balls": 6}, "is_boss_battle": True,
    "dialogue": {"player_won": ["Aliana: Ah ha ha! I didn't expect you to be so interesting. I do hope we meet again!"],
                 "player_lost": ["Aliana: Just as the facts predicted."]}},
    "lines": ["Aliana: Allow me to introduce myself, intruder. My name is Aliana, one of Team Flare's Scientists.",
              "Aliana: I'm researching a certain something you wouldn't understand. Come on, little Trainer!"],
    "done": ["Aliana: Au revoir!"]}
DEFENDERS = {"lines": ["Masked man: Oh my! You chased off that mysterious bunch before we even got here?",
                       "Masked woman: Then there's always room for more defenders of Kalos! Let us heal your Pokemon.",
                       "Masked man: You and your Pokemon are the ultimate team. Don't push yourself too hard - take these.",
                       "{player_name} received 2 Full Restores!"],
             "heal": True, "gift_item": {"FULL_RESTORE": 2}, "flag": "xy_defenders",
             "done": ["Masked woman: Thanks to you, the power is back on in Lumiose. Au revoir!"]}
PLANT_HALL = room(337, {0: [{"text": "Team Flare Admin", "action": "EVENT", "event": PLANT_ADMIN, "_look": "sheet:kx_flare_admin_m.png",
                             "condition": ["not:xy_plant_admin_battled"]},
                            {"text": "Masked man", "action": "EVENT", "event": DEFENDERS, "_look": "sheet:kx_dexio.png",
                             "condition": ["kalos_power_plant_cleared"]}],
                        4: [{"text": "Aliana", "action": "EVENT", "event": PLANT_ALIANA, "_look": "sheet:kx_aliana.png",
                             "condition": ["not:kalos_power_plant_cleared"]},
                            _say("Masked woman", "Masked woman: We mysterious people leave before being left. Au revoir!",
                                 condition=["kalos_power_plant_cleared"], _look="sheet:kx_sina.png")]},
                  {}, links={336: ("v", "ROOM:lobby")})
for _y, _x0, _x1 in [(3, 24, 27), (3, 36, 39), (37, 24, 27), (37, 36, 39), (19, 29, 34), (21, 29, 34)] + \
                    [(_yy, 30, 33) for _yy in range(22, 35)]:
    # (the walkway's gates round the hall, open; the bridge out to the middle - X's grid has it shut, its trigger on it)
    PLANT_HALL["art"][_y] = PLANT_HALL["art"][_y][:_x0] + "." * (_x1 - _x0) + PLANT_HALL["art"][_y][_x1:]
_r20 = PLANT_HALL["art"][20]
PLANT_HALL["art"][20] = _r20[:29] + "." + _r20[30] + "." + _r20[32] + "." + _r20[34:]
PLANT_HALL = _room_trainers(PLANT_HALL, 337, {5: ("Team Flare Grunt (generators)", 3), 6: ("Team Flare Grunt (west walkway)", 3),
                                              7: ("Team Flare Grunt (north walkway)", 3), 8: ("Team Flare Grunt (northeast)", 3),
                                              9: ("Team Flare Grunt (east walkway)", 3)})
POWER_PLANT = route(
    335, {}, {},
    exits={"v": ("KALOS_ROUTE_13", [(x, 63) for x in range(3, 6)])},
    rooms={"lobby": _room_trainers(room(336, {0: _say("Team Flare Grunt", "Team Flare Grunt: Knock, knock. Who's there? ...Only staff allowed in here!",
                                                      condition=["not:kalos_power_plant_cleared"], _look="sheet:kx_flare_m.png")},
                                        {}, links={337: ("^", "ROOM:hall"), 338: ("e", "ROOM:workers")}),
                                   336, {1: ("Team Flare Grunt (power plant door)", 3)}),
           "hall": PLANT_HALL,
           "workers": room(338, {0: [_say("Scientist", "That blasted Team Flare! They came to steal the electricity we send to Lumiose!",
                                          condition=["not:kalos_power_plant_cleared"]),
                                     _gift("Scientist", ["Thanks to you and your Pokemon, everything's running again! Please, take this!"],
                                           "MAGNET", "xy_magnet", ["A Magnet powers up a Pokemon's Electric-type moves!"],
                                           condition=["kalos_power_plant_cleared"])],
                                 1: _say("Scientist", "Space-based solar power! And it fell into the hands of villains!"),
                                 3: {"text": "Man in a suit", "action": "SHOP", "stock": ["FRESH_WATER"]},   # (X's price-gouging seller: sold, 12-01)
                                 4: _say("Worker", "Whaddya mean you're here to rescue us? You're just a kid..."),
                                 5: [_say("Worker", "I tried to hide in here...", condition=["not:kalos_power_plant_cleared"]),
                                     _gift("Worker", ["I knew you'd save us! Here - TM038, Flame Charge!"], "TM038", "xy_flame_charge",
                                           ["The more a Pokemon uses Flame Charge, the faster it gets!"],
                                           condition=["kalos_power_plant_cleared"])],
                                 6: _say("Worker", "I'm not stuck! A pleasantly cool breeze just drifts through here."),
                                 2: _ball("Poke Ball by the panels", "ZAP_PLATE", "xy_ball_plant_1", name="the Zap Plate")},
                           {}, links={336: ("v", "ROOM:lobby")})},
    inside={"4,0": "lobby"})
POWER_PLANT["art"][0] = POWER_PLANT["art"][0][:4] + "D" + POWER_PLANT["art"][0][5:]

for _rm in (COUMARINE["rooms"]["gym"], POWER_PLANT["rooms"]["lobby"]):
    # (X's grid fills the unused part of these indoor zones with its tall-grass code, where no floor is drawn: shut)
    _rm["art"] = [r.replace('"', "c") for r in _rm["art"]]


def _cave_floors(m, area, names):
    """A cave's lower floors (its rooms) keep the cave's wild Pokemon: X gives each cave one table for every floor; rooms
    are otherwise free of wild Pokemon (dungeon.py's with_rooms). From the area's wild_tables (xwild.py)."""
    import json as _json
    import os as _os
    p = _os.path.join(_os.path.dirname(__file__), "..", "..", "..", "assets", "data", "kalos_area_data.json")
    wt = _json.load(open(p, encoding="utf-8"))["STORY_PROGRESSION"].get(area, {}).get("wild_tables")
    for n in names if wt else ():
        m["rooms"][n]["wild_tables"] = wt
    return m


_cave_floors(GLITTERING, "GLITTERING_CAVE", ["b1f"])
_cave_floors(REFLECTION, "REFLECTION_CAVE", ["b1f", "b2f", "pocket"])

MAPS = {"VANIVILLE_TOWN": VANIVILLE, "KALOS_ROUTE_1": ROUTE_1, "AQUACORDE_TOWN": AQUACORDE, "KALOS_ROUTE_2": ROUTE_2}
MAPS.update({"SANTALUNE_FOREST": SANTALUNE_FOREST, "KALOS_ROUTE_3": ROUTE_3, "SANTALUNE_CITY": SANTALUNE,
             "KALOS_ROUTE_4": ROUTE_4, "KALOS_ROUTE_22": ROUTE_22})
MAPS.update({"LUMIOSE_GATE_SOUTH": GATE_SOUTH, "LUMIOSE_CITY": LUMIOSE_SOUTH, "LUMIOSE_SOUTH_WEST": LUMIOSE_SOUTH_W,
             "LUMIOSE_GATE_WEST": GATE_WEST})
MAPS.update({"KALOS_ROUTE_5": ROUTE_5, "CAMPHRIER_TOWN": CAMPHRIER, "KALOS_ROUTE_6": ROUTE_6, "PARFUM_PALACE": PALACE,
             "KALOS_ROUTE_7": ROUTE_7, "BATTLE_CHATEAU": CHATEAU, "CONNECTING_CAVE": CONNECTING_CAVE})
MAPS.update({"KALOS_ROUTE_8": ROUTE_8, "AMBRETTE_TOWN": AMBRETTE, "AMBRETTE_GATE": GATE_AMBRETTE, "KALOS_ROUTE_9": ROUTE_9,
             "GLITTERING_CAVE": GLITTERING, "CYLLAGE_CITY": CYLLAGE})
MAPS.update({"KALOS_ROUTE_10": ROUTE_10, "GEOSENGE_TOWN": GEOSENGE, "KALOS_ROUTE_11": ROUTE_11, "REFLECTION_CAVE": REFLECTION,
             "SHALOUR_CITY": SHALOUR})
MAPS.update({"KALOS_ROUTE_12": ROUTE_12, "AZURE_BAY": AZURE_BAY, "COUMARINE_CITY": COUMARINE, "KALOS_ROUTE_13": ROUTE_13,
             "KALOS_POWER_PLANT": POWER_PLANT})

# ===================================================================================== Lumiose, the rest (batch 7, 11-30)
# Zones (X): 65 / 66 North Boulevard (matrix 129, X's rails: kalos_import), 67 / 68 the plaza grid (130: avenues, alleys
# and the five plazas, traced from X's own model: xtrace.py), 69 Centrico Plaza (131: the ring road round Prism Tower,
# xtrace.centrico). Gates 72 (Route 13), 73 (Route 14), 74 (Route 16). Prism Tower: 77 1F, 79-82 the quiz floors 2F-5F,
# 78 Clemont's roof. The rooms' people: kalos_lumiose_people.json (X's lines in our words), specials wired below.
# X's warps between these zones come in pairs: each door is a way out (its letter in LINK) whose edge_to is the partner
# warp's tile, so you come out where X puts you. A warp another zone lists but whose spot is in this crop is that
# zone's ("of"): its partner is found by (zone, warp) on whichever map holds it. The ring's two joins (63 <-> 66,
# 64 <-> 65) lie off both crops: the far map's last band row is the way through.
LUMI = {63: "LUMIOSE_CITY", 64: "LUMIOSE_SOUTH_WEST", 65: "LUMIOSE_NORTH", 66: "LUMIOSE_NORTH_EAST",
        67: "LUMIOSE_PLAZAS", 68: "LUMIOSE_PLAZAS_SOUTH", 69: "LUMIOSE_CENTRICO"}
LINK = {63: "g", 64: "h", 65: "i", 66: "j", 67: "k", 68: "l", 69: "q"}
JOIN = {(66, 63), (65, 64)}   # (far map, near map)
POWER = "kalos_power_plant_cleared"
BLACKOUT = {"flag": POWER, "look": "unseen",
            "lines": ["A guard waves you back: There's a blackout. You can't go any farther until it's fixed."]}
PEOPLE7 = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "kalos_lumiose_people.json"),
                         encoding="utf-8"))["rooms"]
CHAMPION = "beat_kalos_champion"


def _join_tiles(z):
    g = GEO[str(z)]
    for y in range(g["h"] - 1, -1, -1):
        xs = [x for x, c in enumerate(g["rows"][y]) if c != "c"]
        if xs:
            return [(x, y) for x in xs]
    return []


def _partner(z, d):
    """(map zone, x, y) of the warp X pairs door d of zone z with, or None."""
    to = d["to"]
    for mz in LUMI:
        for p in GEO[str(mz)]["doors"]:
            if p.get("of", mz) == to and p["warp"] == d["to_warp"] and p["to"] == d.get("of", z):
                return mz, p["x"], p["y"]
    if (to, z) in JOIN:
        jt = _join_tiles(to)
        return to, jt[len(jt) // 2][0], jt[len(jt) // 2][1]
    return None


def _main_ground(rows):
    """The biggest piece of walkable ground on a map's rows (flood fill over open tiles)."""
    H, W = len(rows), len(rows[0])
    ok = lambda c: c in '."o'   # noqa: E731
    seen, best = set(), set()
    for y in range(H):
        for x in range(W):
            if (x, y) in seen or not ok(rows[y][x]):
                continue
            comp, st = set(), [(x, y)]
            seen.add((x, y))
            while st:
                cx, cy = st.pop()
                comp.add((cx, cy))
                for nx, ny in ((cx + 1, cy), (cx - 1, cy), (cx, cy + 1), (cx, cy - 1)):
                    if 0 <= nx < W and 0 <= ny < H and (nx, ny) not in seen and ok(rows[ny][nx]):
                        seen.add((nx, ny))
                        st.append((nx, ny))
            if len(comp) > len(best):
                best = comp
    return best


def _links(m, z, shut=None):
    """X's warps on zone z's map m to the other Lumiose maps as ways out, each with its partner tile (edge_to). shut:
    {map zone, or (map zone, x, y) of the door here: a bar} - the blackout: an unseen bar on those tiles till its flag."""
    g = GEO[str(z)]
    rows = [list(r) for r in m["art"]]
    m.setdefault("edge_to", {})
    bars = {}
    main = _main_ground(rows)
    near = lambda x, y: any((x + dx, y + dy) in main for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))   # noqa: E731
    for y, r in enumerate(rows):   # (an edge tile in a walled-off pocket: no way through there)
        for x, c in enumerate(r):
            if c in "^v<>" and not near(x, y) and (x, y) not in main:
                r[x] = "c"

    def _bar(target, x, y):
        b = (shut or {}).get((target, x, y), (shut or {}).get(target))
        if b:
            bars.setdefault(id(b), (b, []))[1].append([x, y])
    for d in g["doors"]:
        if d["to"] not in LUMI:
            continue
        part = _partner(z, d)
        if part is None or part[0] == z:
            continue
        mz, px, py = part
        if not near(d["x"], d["y"]):   # (a warp with no street beside it on our grid: the avenue's other tiles serve)
            continue
        rows[d["y"]][d["x"]] = LINK[mz]
        m["exits"][LINK[mz]] = LUMI[mz]
        m["edge_to"]["%d,%d" % (d["x"], d["y"])] = [px, py]
        _bar(mz, d["x"], d["y"])
    for far, near in JOIN:
        if far != z:
            continue
        nd = [d for d in GEO[str(near)]["doors"] if d["to"] == z]
        mid = nd[len(nd) // 2]
        for x, y in _join_tiles(z):
            rows[y][x] = LINK[near]
            m["edge_to"]["%d,%d" % (x, y)] = [mid["x"], mid["y"]]
            _bar(near, x, y)
        m["exits"][LINK[near]] = LUMI[near]
    for ch, target in list(m["exits"].items()):   # (an edge into another Lumiose map, closed in the blackout too)
        zt = next((k for k, v in LUMI.items() if v == target), None)
        if ch in "^v<>" and zt and (shut or {}).get(zt):
            for y, r in enumerate(rows):
                for x, c in enumerate(r):
                    if c == ch:
                        _bar(zt, x, y)
    m["art"] = ["".join(r) for r in rows]
    if bars:
        m.setdefault("barred", []).extend(dict(b, tiles=t) for b, t in bars.values())
    return m


def _talk(z, extra=None, skip=()):
    """A room's people from kalos_lumiose_people.json: {n: option}; extra {n: option or list} replaces / adds (gifts,
    staff); the post-game ones turn up once you're Champion."""
    out, seen = {}, set()
    at = {p["n"]: (p["x"], p["y"]) for p in GEO[str(z)]["people"]}
    for n, p in sorted((PEOPLE7.get(str(z)) or {}).items(), key=lambda kv: int(kv[0])):
        if int(n) in skip or at.get(int(n)) in seen:   # (two of X's on one tile - a pair carrying a table: one of them)
            continue
        seen.add(at.get(int(n)))
        kw = {"condition": [CHAMPION]} if p.get("post_game") else {}
        out[int(n)] = _say(p["who"], *p["lines"], **kw)
    out.update(extra or {})
    return out


def _lift(rooms, order, spots):
    """A lift through floors (X's lift trigger in each): order [room names, bottom up], spots {room: (x, y)} - the lift
    tile there; up from it goes the next floor, and a tile beside it (the first open one) goes down."""
    for i, name in enumerate(order):
        rm = rooms[name]
        rows = [list(r) for r in rm["art"]]
        if spots.get(name) is None or rows[spots[name][1]][spots[name][0]] != ".":   # (X's lift is a menu at its door:
            w = len(rows[0])   # a free tile against the top wall, nearest the middle)
            x, y = min(((a, b) for b, r in enumerate(rows) for a, c in enumerate(r) if c == "." and b > 0 and rows[b - 1][a] == "c"
                        and all(rows[b][q] not in "N!" for q in (a - 1, a + 1) if 0 <= q < w)),
                       key=lambda t: (t[1], abs(t[0] - w // 2)))
        else:
            x, y = spots[name]
        if i + 1 < len(order):
            rows[y][x] = "g"
            rm["exits"]["g"] = "ROOM:" + order[i + 1]
        if i > 0:
            down = (x, y) if i + 1 == len(order) else next(
                (q for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)) if rows[q[1]][q[0]] not in "cND!g"), (x, y))
            rows[down[1]][down[0]] = "h"
            rm["exits"]["h"] = "ROOM:" + order[i - 1]
        rm["art"] = ["".join(r) for r in rows]


def _trig(z, script=None):
    t = [t for t in GEO[str(z)]["triggers"] if script is None or t["script"] == script]
    return (t[0]["x"], t[0]["y"]) if t else None


# --------------------------------------------------------------------------------------- the gates north of the ring
GATE_R13 = gate(
    72, {0: _say("Furfrou", "Fouaf?"),
         1: [_say("Gate guard", "Word just came through: the power is back on!", condition=[POWER]),
             _say("Gate guard", "Lumiose doesn't feel like itself with the tower dark.", condition=["not:" + POWER])],
         2: _say("Pokemon Ranger", "They say Clemont ran all over town doing what he could while the power was out.")},
    {"v": ("LUMIOSE_NORTH", [(4, 15)]), "^": ("KALOS_ROUTE_13", [(4, 0)])})
GATE_R14 = gate(
    73, {0: _say("Gate guard", "Good day! This is the gate to Route 14."),
         1: _say("Tourist", "Cafes are funny. The people inside watch the passers-by, and the passers-by watch them right back."),
         2: [_say("Worker", "The blackout scrambled something in this gate. Clemont's busy at the Gym, so it's up to me to fix it.",
                  condition=["not:has_voltage_badge"]),
             _say("Worker", "All of Lumiose's power lines run underground. Keeps the city looking beautiful!",
                  condition=["has_voltage_badge"])]},
    {"v": ("LUMIOSE_NORTH", [(4, 15)]), "^": ("KALOS_ROUTE_14", [(4, 0)])})
GATE_R14["barred"] = [{"tiles": [[4, 0]], "until": {"condition": ["has_voltage_badge"]},
                       "look": "unseen", "lines": ["The gate's doors won't open. The blackout scrambled something in them..."]}]
GATE_R16 = gate(
    74, {2: _say("Gate guard", "Good day! This is the gate to Route 16."),
         0: _say("Veteran", "I saw a giant of a man - nine feet tall! They say he's wandered for 3,000 years looking for a Pokemon."),
         1: _say("Veteran by the window", "Route 15 sits between Routes 14 and 16... by number, anyway."),
         3: _say("Girl in a kimono", "My Espurr keeps clawing at my sleeves. It must be the way they sway!"),
         4: _say("Espurr", "Myaow myaow!"),
         5: _say("Roller Skater", "Anyone tough enough to reach Route 15 can pass right through here!")},
    {"<": ("LUMIOSE_NORTH_EAST", [(0, y) for y in range(4, 7)]), ">": ("KALOS_ROUTE_16", [(15, y) for y in range(4, 7)])})
# (X's two doors are three tiles tall: with one tile each, the Veteran by the window at (14, 4) stood in front of the
#  Route 16 door and nobody coming in from Route 16 could take a step, 11-30)
GATE_R16["barred"] = [{"tiles": [[15, y] for y in range(4, 7)], "until": {"condition": ["visited_KALOS_ROUTE_15"]}, "look": "unseen",
                       "lines": ["Gate guard: Only those who've made it to Route 15 can pass. Come back once you have!"]}]
# (12-01: as X, the gate stays shut while Lumiose is dark - the Coumarine gate's man, Dexio and Sina, Route 13's worker all
#  say so; it opens once the Power Plant's fixed)
GATE_R13["barred"] = [{"tiles": [[4, 15]], "until": {"condition": [POWER]}, "look": "unseen",
                       "lines": ["The gate's doors won't open. With the power out, the whole gate's dead..."]}]
ROUTE_13["art"] = [r[:67] + "w" + r[68:] if y == 98 else r for y, r in enumerate(ROUTE_13["art"])]
ROUTE_13["exits"]["w"] = "LUMIOSE_GATE_R13"

# ----------------------------------------------------------------------------------------- North Boulevard, west (65)
SHAUNA_NORTH = [{"trigger": "enter", "condition": [POWER, "not:xy_shauna_north"], "flag": "xy_shauna_north",
                 "cast": [{"sheet": "kx_shauna.png", "from": [70, 40], "to": "player",
                           "lines": ["Shauna: {player_name}! I ran after you the second I saw you!",
                                     "Shauna: Guess what - the power's back on in Lumiose! Some bad guys were stealing electricity from the Power Plant...",
                                     "Shauna: ...and somebody stopped them! Nobody knows who. ...Wait, it was YOU?! No way!",
                                     "Shauna: And they're going to light Prism Tower! Let's go watch, {player_name} - it's the best sight in the city!",
                                     "Shauna: Straight down the avenue and you'll run right into Prism Tower!"],
                           "leave": [63, 63]}]}]
GALETTE = {"text": "Galette stand", "action": "EVENT", "_look": "sheet:kx_waitress.png",
           "event": {"world": "kalos_story", "galette": True}}
LUMIOSE_NORTH = town(
    65, {0: _say("Skiddo", "Snrff... A Skiddo is dozing here. It looks like it's waiting for someone."),
         3: _say("Woman", "It only ever rains for a moment in Lumiose. The showers pass before you notice."),
         5: _say("Gentleman", "Shopping in Lumiose ought to count as self-improvement!"),
         6: _say("Tourist", "There's where I'm meant to go... and there's where the alleys lead. Don't you wonder?"),
         7: _say("Tourist by the stand", "A Lumiose Galette with a Shalour Sable - that's the dream pairing!"),
         8: GALETTE,
         9: _say("Beauty", "My Pokemon keeps nudging me toward the art museum. Not in words - I can just tell."),
         10: _say("Pyroar", "Bawarr!")},
    {}, {72: ("gate", None, "LUMIOSE_GATE_R13"), 73: ("gate", None, "LUMIOSE_GATE_R14"), 114: ("house", "office2"),
         149: ("house", "office1"), 151: ("house", "cafe_triste")},
    rooms={}, edges={66: "LUMIOSE_NORTH_EAST"}, scenes=SHAUNA_NORTH)

# ----------------------------------------------------------------------------------------- North Boulevard, east (66)
LUMIOSE_NORTH_E = town(
    66, {1: _say("Espurr", "Myaow?"),
         2: _say("Woman by the museum", "\"Beauty and the Beast\": a prince turned into a Pokemon, and the woman who loved him anyway."),
         4: _say("Little girl", "I like, um, Marill and... Azumarill... and Marill!"),
         6: _say("Skiddo", "Two Skiddo sleep in front of the station every day, still waiting for the Trainer who left them..."),
         7: _say("Marill", "Ril-l-l-l!"),
         8: _say("Woman", "Lumiose is bursting with shops! I can never decide where to go next."),
         9: _say("Gentleman", "Hmm, trying to look stylish, are we? ...Oh my. You actually are!"),
         10: _say("Girl in a kimono", "Those two abandoned Skiddo by the station... isn't it sweet of me to think they're sweet?"),
         11: _say("Man by the cafe", "Every cafe on this street has its own crowd. Find yours!"),
         12: {"text": "Roller Skater", "action": "EVENT", "_look": "sheet:kx_roller_f.png",
              "event": {"lines": ["You... aren't half bad. Then I'll tell you something...",
                                  "Get up speed, then go off a ledge and... fwip! That's the backflip. Even you can do it."],
                        "flag": "xy_trick_backflip", "done": ["Fwip! Even you can do it..."]}},
         13: _say("Beauty", "Lumiose Station's high-speed trains will take you all over Kalos someday!")},
    {}, {74: ("gate", None, "LUMIOSE_GATE_R16"), 76: ("center", "center"), 104: ("house", "museum"),
         109: ("house", "station"), 110: ("house", "institute"), 111: ("house", "office3"), 120: ("house", "cafe_action"),
         121: ("house", "cafe_bataille"), 129: ("house", "cafe_ultimo"), 135: ("house", "hotel")},
    rooms={}, edges={65: "LUMIOSE_NORTH"})

# ------------------------------------------------------------------------------------------- the plaza grid (67, 68)
FLARE_CAFE_GRUNT = _say("Team Flare Grunt", "This flame-red cafe suits rising stars like us. We debate how to build a better tomorrow...",
                        "Bitter and dark - that's how espresso should be.", _look="sheet:kx_flare_f.png")
LUMIOSE_PLAZAS = town(
    67, {0: FLARE_CAFE_GRUNT,
         4: _say("Guard", "I'm sorry. There's a blackout - you can't go any farther until it's fixed.", condition=["not:" + POWER]),
         5: _say("Guard ", "I'm sorry. There's a blackout - you can't go any farther until it's fixed.", condition=["not:" + POWER])},
    {}, {359: ("center", "center"), 93: ("house", "lysandre_cafe"), 118: ("house", "trevor"), 122: ("house", "juice"),
         126: ("house", "le_yeah"), 127: ("house", "vacant"), 131: ("house", "ball_boutique"), 132: ("house", "cafe_amie"),
         140: ("house", "le_wow"), 146: ("house", "sushi"), 147: ("house", "cafe_gallant"), 148: ("house", "cafe_kizuna"),
         150: ("house", "cafe_rouleau"), 119: ("house", "loto"), 134: ("house", "press")},
    rooms={}, edges={68: "LUMIOSE_PLAZAS_SOUTH"},
    trainers_on_map=True)
LUMIOSE_PLAZAS_S = town(
    68, {0: {"text": "Roller Skater", "action": "EVENT", "_look": "sheet:kx_roller_m.png",
             "event": {"lines": ["Here's a super move: kick off the ground to double your speed - the drift-and-dash!",
                                 "Push the other way as you land. Go on - fly like the wind!"],
                       "flag": "xy_trick_drift", "done": ["Drift-and-dash! Fly like the wind!"]}}},
    {}, {89: ("house", "couture"), 117: ("house", "friseur"), 123: ("house", "herboriste"), 128: ("house", "stones"),
         130: ("house", "cafe_woof"), 133: ("house", "cafe_cyclone"), 143: ("house", "boutique_guide")},
    rooms={}, edges={67: "LUMIOSE_PLAZAS"})

# The alleys' ten trainers (X's 563-572, flags 936-945): placed where X has them; the three Beauties give X's items.
ALLEY = {(67, 1): "Punk Guy Faust", (67, 2): "Black Belt Killian", (67, 3): "Beauty Anais", (68, 1): "Chef Kamaboko",
         (68, 2): "Waitress Paget", (68, 3): "Garcon Jacopo", (68, 4): "Owner Toro", (68, 5): "Punk Girl Lillian",
         (68, 6): "Beauty Cassandra", (68, 7): "Beauty Aimee"}
ALLEY_AT = {(68, 2): (61, 62)}   # (X's Waitress Paget stands on a rail line that doesn't decode: here, in a back street)
for _m, _z in ((LUMIOSE_PLAZAS, 67), (LUMIOSE_PLAZAS_S, 68)):
    _m.pop("trainers_on_map", None)
    _g = GEO[str(_z)]
    _rows = [list(r) for r in _m["art"]]
    _spots, _moves = [], {}
    for _p in _g["people"] + [{"n": n, "x": x, "y": y, "dir": 1} for (z, n), (x, y) in ALLEY_AT.items() if z == _z]:
        _name = ALLEY.get((_z, _p["n"]))
        if _name and _rows[_p["y"]][_p["x"]] != "c":
            _rows[_p["y"]][_p["x"]] = "X"
            _spots.append((_p["y"], _p["x"], _name))
            _moves["%d,%d" % (_p["x"], _p["y"])] = {"m": "face", "d": FACE.get(_p["dir"], "d"), "s": 3}
    _m["art"] = ["".join(r) for r in _rows]
    _m["trainer_spots"] = [n for _y, _x, n in sorted(_spots)]
    _m["moves"] = _moves

# ---------------------------------------------------------------------------------- Centrico Plaza and Prism Tower (69)
RELIGHT = [{"trigger": "enter", "condition": [POWER, "not:xy_tower_lit"], "flag": "xy_tower_lit",
            "cast": [{"sheet": "kx_shauna.png", "from": [55, 72], "to": "player", "stay": True,
                      "lines": ["Shauna: Perfect timing! They're about to turn on the lights!",
                                "Shauna: Look - that's Clemont! He's Lumiose's Gym Leader, and he invents all kinds of gadgets!"]},
                     {"sheet": "kx_clemont.png", "from": [57, 77], "stay": True,
                      "lines": ["Bonnie: Aren't you done yet?",
                                "Clemont: Not quite... I just need to check the lighting circuit.",
                                "Clemont: Oh, Shauna! And you're... a challenger? Sorry - could you wait just a moment?",
                                "Clemont: Everything's ready! The future is now, thanks to science! Prism Tower lighting system... ACTIVATE!",
                                "Shauna: ...I think this feeling is called being \"entranced\". Another great memory with you, {player_name}!",
                                "Clemont: Excellent. My lighting system worked brilliantly, like all my inventions.",
                                "Bonnie: Yeah, yeah. There are challengers waiting for you, you know.",
                                "Bonnie: Prism Tower itself is Lumiose City's Pokemon Gym!"],
                      "leave": [55, 78]},
                     {"as": 0, "lines": ["Shauna: Good luck at the Gym! I'll be cheering for you!"], "leave": [40, 70]}]}]
GYM_ANSWERS = {"2f": 3, "3f": 1, "4f": 3, "5f": 2}   # (X's: Pikachu, Fletchling, Panpour, Vivillon - the walkthrough's)
GYM_QUIZ = {   # (X shows a silhouette or pictures on the big screen; ours says what's on it - 12-01)
    "2f": ["(The screen shows a silhouette: long pointed ears, round cheeks and a zigzag, lightning-bolt tail.)",
           "Who's that Pokemon?! 1. Emolga  2. Dedenne  3. Pikachu"],
    "3f": ["(The screen shows a silhouette: a plump little bird with a short beak and two long tail feathers.)",
           "Who's that Pokemon?! 1. Fletchling  2. Pidgey  3. Taillow"],
    "4f": ["(The screen shows a silhouette: a monkey with a big tuft of hair that curls up like a splash.)",
           "Who's that Pokemon?! 1. Pansage  2. Pansear  3. Panpour"],
    "5f": ["(The screen shows three pictures: 1. a fuzzy caterpillar, 2. a butterfly with big patterned wings, 3. a cocoon.)",
           "Which one is Vivillon? Number 1, number 2, or number 3?"]}
GYM_FLOOR = {"2f": (79, "SCHOOL_KID", "school_kid_m.png", "kx_schoolboy.png",
                    [("Schoolboy Arno", 417, 34), ("Schoolboy Sherlock", 618, 34), ("Schoolboy Finnian", 702, 34)]),
             "3f": (80, "ACE_TRAINER", "acetrainer_f.png", "kx_rising_star_f.png",
                    [("Rising Star Estel", 26, 35), ("Rising Star Nelly", 82, 35), ("Rising Star Helene", 310, 35)]),
             "4f": (81, "ACE_TRAINER", "acetrainer_m.png", "kx_ace_m.png",
                    [("Ace Trainer Mathis", 171, 36), ("Ace Trainer Maxim", 101, 36), ("Ace Trainer Rico", 181, 36)]),
             "5f": (82, "POKEFAN", "pokefan_f.png", "kx_pokefan_f.png",
                    [("Poke Fan Abigail", 312, 34), ("Poke Fan Lydie", 311, 34), ("Poke Fan Tara", 25, 34)])}
GYM_N = {14: 1, 19: 2, 24: 3}   # (X stands the three trainers at x 14 / 19 / 24: answers 1, 2, 3, the lifts behind them)


def _quiz_floor(fl, k):
    """A quiz floor: Bonnie asks; you answer by battling the trainer with that number. The right one's win opens the lift
    behind them; a wrong one is another battle (X: 4 to 12 battles in all)."""
    z, cls, sprite, sheet, trainers = GYM_FLOOR[fl]
    asked = "xy_gym_quiz_" + fl
    right = "xy_gym_floor_" + fl
    bonnie = [{"text": "Bonnie", "action": "EVENT", "_look": "sheet:kx_bonnie.png", "condition": ["not:" + asked],
                   "event": {"lines": (["Bonnie: You're that Trainer from before! I'm Bonnie, the Gym Leader's little sister. Quiz time!"]
                                       if fl == "2f" else ["Bonnie: Quiz time!"]) + GYM_QUIZ[fl] +
                                      ["Bonnie: Go and battle the Trainer with the same number as your answer!"],
                             "flag": asked}},
                  _say("Bonnie", GYM_QUIZ[fl][0], "Bonnie: " + GYM_QUIZ[fl][-1], "Bonnie: Battle the Trainer with your answer's number!",
                       condition=[asked, "not:" + right], _look="sheet:kx_bonnie.png"),
                  _say("Bonnie", "Bonnie: Ding-ding-ding! Correct! Up you go - the lift's open.", condition=[right],
                       _look="sheet:kx_bonnie.png")]
    people = {}
    for p in GEO[str(z)]["people"]:
        num = GYM_N.get(p["x"])
        if not num:
            continue
        name, mon, lv = trainers[num - 1]
        ok = num == GYM_ANSWERS[fl]
        won = "Bonnie: Ding-ding-ding! You're correct! Aren't you a clever one!" if ok else \
            "Bonnie: Buzz! Too bad, so sad - wrong answer! You'll have to battle another Trainer."
        b = {"name": name, "class": cls, "sprite": sprite, "team": [mon], "levels": [lv], "rewards": {"balls": 2},
             "dialogue": {"player_won": [won]}}
        flag = right if ok else "gym_trainer_LUMIOSE_CENTRICO_%d" % (k * 3 + num)   # (the right one's win opens the lift)
        ev = {"lines": ["I'm number %d! Is that your answer? Then let's battle!" % num], "battle": b, "flag": flag,
              "done": ["That was my number. Talk to Bonnie if you're stuck!"]}
        people[p["n"]] = [{"text": name, "action": "EVENT", "_look": "sheet:" + sheet, "condition": [asked, "not:" + flag],
                           "event": ev},
                          _say(name, "Talk to Bonnie first - she asks the questions!", condition=["not:" + asked], _look="sheet:" + sheet),
                          _say(name, "Up you go! I'm rooting for you.", condition=[flag], _look="sheet:" + sheet)]
    rm = room(z, people, {}, extra_people=[(16, 23, bonnie)])   # (X's Bonnie stands up on her quiz stand: here in front of it)
    up = next((t for t in GEO[str(z)]["triggers"] if t["script"] == 8), None)
    if up:   # (the lift up, behind the right answer's trainer: shut till they're beaten)
        rm["barred"] = [{"tiles": [[up["x"], up["y"]]], "flag": right, "look": "unseen",
                         "lines": ["The lift won't move. Answer Bonnie's quiz first!"]}]
    return rm


CLEMONT_SCENE = [{"trigger": {"zone": [15, 16, 23, 19]}, "condition": ["not:has_voltage_badge", "not:xy_clemont_hello"],
                  "flag": "xy_clemont_hello", "cast": [],
                  "call": ["Clemont: Oh! Thank you for coming. Allow me to introduce myself...",
                            "Bonnie: This is Lumiose City's Gym Leader, Clemont! Watch out - my brother's strong!",
                            "Clemont: Bonnie, how many times... It's not our own strength that matters. None of us would be here without our Pokemon.",
                            "Bonnie: I know, I know! Anyway, have an awesome battle, you two!",
                            "Clemont: She's right about that, at least. Let's both do our best!"]}]
OUTSIDE.update({77: 69})   # (before the tower's rooms are made: room() reads it for the ways out to the plaza)
PRISM_ROOMS = {
    "tower": room(77, {0: [_say("Gym guide", "What's cooking, future Champ? Lumiose's Gym is full of Electric types - you can feel the buzz!",
                                "It's a quiz Gym, too. Answer Bonnie's questions by battling the Trainer with the right number!",
                                "Ground moves hit Electric types hard. Water and Flying types... not so much!",
                                condition=["not:has_voltage_badge"]),
                           _say("Gym guide", "For beating Clemont, we've carved your name into those statues!",
                                condition=["has_voltage_badge"])],
                       1: _say("Rising Star", "Electric-type Pokemon don't have many weaknesses."),
                       3: _say("Bonnie", "Bonnie: You and your Pokemon are becoming such good friends! I can tell!",
                               condition=["has_voltage_badge"], _look="sheet:kx_bonnie.png"),
                       4: _say("Worker", "The lit tower is like a lighthouse for people's hearts. It looks wasteful, but it matters.")},
                  {2: ["LUMIOSE CITY POKEMON GYM", "Gym Leader: Clemont", "The inventor lighting up the world."]}),
    "roof": room(78, {0: [{"text": "Gym", "action": "GYM", "_look": "sheet:kx_clemont.png", "condition": ["not:has_voltage_badge"]},
                          _say("Clemont", "Clemont: All I want is to enjoy every day with my Pokemon, doing the science I love!",
                               condition=["has_voltage_badge"], _look="sheet:kx_clemont.png")],
                      1: [_say("Bonnie", "Bonnie: Go get him, challenger!", condition=["not:has_voltage_badge"], _look="sheet:kx_bonnie.png"),
                          _say("Bonnie", "Bonnie: You're a pretty amazing Trainer! Keep whipping my brother into shape!",
                               condition=["has_voltage_badge"], _look="sheet:kx_bonnie.png")]},
                 {}, scenes=CLEMONT_SCENE),
}
for _k, _fl in enumerate(("2f", "3f", "4f", "5f")):
    PRISM_ROOMS[_fl] = _quiz_floor(_fl, _k)
_lift(PRISM_ROOMS, ["tower", "2f", "3f", "4f", "5f", "roof"],
      {"tower": _trig(77, 3), "2f": _trig(79, 8), "3f": _trig(80, 8), "4f": _trig(81, 8), "5f": _trig(82, 8),
       "roof": _trig(78, 5)})
for _fl, _z in (("2f", 79), ("3f", 80), ("4f", 81), ("5f", 82), ("roof", 78)):   # (down: X's lift tile at the floor's foot)
    _t = _trig(_z, 7) or _trig(_z, 5)
    _rm = PRISM_ROOMS[_fl]
    _rows = [list(r) for r in _rm["art"]]
    for _y, _r in enumerate(_rows):
        for _x, _c in enumerate(_r):
            if _c == "h" and (_x, _y) != _t:
                _r[_x] = "."
    _rows[_t[1]][_t[0]] = "h"
    _rm["art"] = ["".join(r) for r in _rows]
CENTRICO = town(
    69, {}, {}, {77: ("house", "tower")}, rooms=PRISM_ROOMS, scenes=RELIGHT)   # (as X, Clemont goes into the tower after
#  the relighting: no Clemont left outside, who drew the Journal's marker to him and not up to his Gym on the roof)
CENTRICO["barred"] = [{"tiles": [[d["x"], d["y"]] for d in GEO["69"]["doors"] if d["to"] == 77], "flag": "xy_tower_lit",
                       "look": "unseen", "lines": ["Prism Tower is dark. Its doors won't open without power."]}]

# ------------------------------------------------------------------------------------------------- the rooms (batch 7)
OUTSIDE.update({114: 65, 149: 65, 151: 65, 115: 114, 116: 114, 87: 149,
                76: 66, 104: 66, 109: 66, 110: 66, 111: 66, 120: 66, 121: 66, 129: 66, 135: 66, 105: 104, 106: 104,
                112: 111, 113: 111, 136: 135, 137: 135, 138: 135, 139: 135,
                359: 67, 93: 67, 118: 67, 122: 67, 126: 67, 127: 67, 131: 67, 132: 67, 140: 67, 146: 67, 147: 67,
                148: 67, 150: 67, 119: 67, 134: 67,
                89: 68, 117: 68, 123: 68, 128: 68, 130: 68, 133: 68, 143: 68, 90: 89, 92: 91, 145: 144})
X_OUT.update({76: 65, 104: 65, 119: 68, 134: 68})
HEAL, SHOP = {"text": "Nurse", "action": "HEAL"}, {"text": "Shop", "action": "SHOP"}
STAR_PIECE = {"text": "Scientist", "action": "EVENT", "event": {
    "world": "kalos_story", "show_ability": ["AROMAVEIL", "FLOWERVEIL", "SWEETVEIL"], "gift": "STAR_PIECE", "flag": "xy_star_piece",
    "ask": ["Oh, if only I could see a Pokemon with Aroma Veil, Flower Veil or even Sweet Veil..."],
    "thanks": ["Oh my! It really has that Ability! Let me have a little look... Mm-hmm. Thank you! Please, take this."],
    "done": ["Combine Abilities wisely and you can do fantastic things in Double Battles!"]}}
GHOST = {"text": "Girl", "action": "EVENT", "condition": ["not:xy_ghost_girl"], "_look": "sheet:kx_schoolgirl.png",
         "event": {"lines": ["(Someone is standing right behind you...)", "Girl: ...No, you're not the one...",
                             "(You turn around - but there's no one there.)"], "flag": "xy_ghost_girl"}}
EERIE = [{"text": "Scientist", "action": "EVENT", "condition": ["party_move:EERIE-IMPULSE", "not:xy_eerie_revive"],
          "event": {"lines": ["Would you look at that! Your Pokemon knows Eerie Impulse! Won't you show me, just once?",
                              "(Your Pokemon used Eerie Impulse!)",
                              "Aha! So it's the wave's frequency! You've been a great help - please, take this."],
                    "gift_item": {"REVIVE": 1}, "flag": "xy_eerie_revive"}},
         _say("Scientist", "The Eerie Impulse some Pokemon give off... I wonder what's so eerie about it.",
              condition=["not:party_move:EERIE-IMPULSE", "not:xy_eerie_revive"]),
         _say("Scientist ", "Eerie Impulse lowers a target's Sp. Atk with its odd frequency. Science!", condition=["xy_eerie_revive"])]
HOTEL_DESK = {"text": "Front desk", "action": "EVENT",
              "event": {"lines": ["Welcome to Hotel Richissime. A night with us is $100,000. ...Thank you. Sleep well!",
                                  "(You and your Pokemon had a wonderful night's rest.)"], "pay": 100000, "heal": True}}
HERBS = {"text": "Herbalist", "action": "SHOP", "stock": ["HEAL_POWDER", "ENERGY_POWDER", "ENERGY_ROOT", "REVIVAL_HERB"]}
STONES = {"text": "Stone dealer", "action": "SHOP", "stock": ["FIRE_STONE", "WATER_STONE", "THUNDER_STONE", "LEAF_STONE",
                                                               "MOON_STONE", "SUN_STONE", "SHINY_STONE", "DUSK_STONE", "DAWN_STONE"]}
BALLS7 = {"text": "Poke Ball clerk", "action": "SHOP", "stock": ["QUICK_BALL", "DIVE_BALL", "TIMER_BALL", "PREMIER_BALL", "HEAL_BALL",
                                                                 "NET_BALL", "NEST_BALL", "DUSK_BALL", "REPEAT_BALL", "LUXURY_BALL"]}
BALL_GIRL = {"text": "Round-things girl", "action": "EVENT",
             "event": {"lines": ["Do you like round things? I knew it! Here - a little something round!"],
                       "daily_gift": {"key": "xy_ball_girl", "items": [{"HEAL_BALL": 3}, {"LUXURY_BALL": 1}], "order": False,
                                      "wait": ["Come back tomorrow for another round thing!"]}}}


def _gift7(z, n, item, flag, count=1):
    p = PEOPLE7[str(z)][str(n)]
    return _gift(p["who"], p["lines"], item, flag, [p["lines"][-1]], count=count)


LYSANDRE_CAFE_SCENE = [{"trigger": "enter", "condition": ["has_voltage_badge", "not:xy_kings_rock"], "flag": "xy_kings_rock",
                        "cast": [{"person": "Professor Sycamore",
                                  "lines": ["Sycamore: Over here! I was just talking with Lysandre about Mega Evolution.",
                                            "Lysandre: Congratulations to you as well. Mega Evolution is something I'd like to use, too.",
                                            "Sycamore: Lysandre is of royal blood, you know. A true chosen one.",
                                            "Lysandre: I descend from the king's younger brother. But that tale is 3,000 years old.",
                                            "Lysandre: People are of two kinds: those who give, and those who take. Like Kalos's two legends - one gave life, one took it.",
                                            "Lysandre: Long ago the king of Kalos made a terrible weapon, and the fire of destruction was unleashed.",
                                            "Lysandre: What he did was wrong... but it did wash that era clean of its filth.",
                                            "Lysandre: Thank you for listening. Take this, as an apology for your time.",
                                            "Sycamore: A passionate man - like a blazing flame. But his is only one way of seeing things.",
                                            "Sycamore: What truly matters is the time you spend with others, {player_name}. Treasure your journey!"],
                                  "then": "event:xy_kings_rock"}]}]
LUMIOSE_NORTH["rooms"].update({
    "office2": room(114, _talk(114), {}), "office2_2f": room(115, _talk(115, {0: GHOST}), {}),
    "office2_3f": room(116, _talk(116, {2: _gift7(116, 2, "PROTEIN", "xy_dojo_protein"),
                                        5: _gift7(116, 5, "EXPERT_BELT", "xy_dojo_expert_belt")}), {}),
    "office1": room(149, _talk(149), {}), "office1_2f": room(87, _talk(87), {}),
    "cafe_triste": room(151, _talk(151, {7: [_say("Waitress", "Hey, you! Quit standing there daydreaming! Order something or get lost!",
                                                  condition=["not:" + CHAMPION]),
                                             _say("Waitress", "Oh! I know you! You're why we're getting more customers lately.",
                                                  "Have a croque-monsieur on the house! ...(It's delicious.)", condition=[CHAMPION])]}), {}),
})
_lift(LUMIOSE_NORTH["rooms"], ["office2", "office2_2f", "office2_3f"],
      {"office2": _trig(114), "office2_2f": _trig(115), "office2_3f": _trig(116)})
_lift(LUMIOSE_NORTH["rooms"], ["office1", "office1_2f"], {"office1": _trig(111), "office1_2f": _trig(87)})
LUMIOSE_NORTH_E["rooms"].update({
    "center": room(76, _talk(76, {2: HEAL, 8: SHOP, 9: dict(SHOP, text="Shop ")}), {}),
    "museum": room(104, _talk(104, {9: _gift7(104, 9, "TM044", "xy_museum_tm82")}), {}, links={105: ("g", "ROOM:museum_2f")}),
    "museum_2f": room(105, _talk(105), {}, links={104: ("h", "ROOM:museum"), 106: ("g", "ROOM:museum_3f")}),
    "museum_3f": room(106, _talk(106), {}, links={105: ("h", "ROOM:museum_2f")}),
    "station": room(109, _talk(109, {7: [_say("Station attendant", "Sorry, the high-speed TMV isn't running yet.", "Please check back another time!",
                                              condition=["not:" + CHAMPION]),
                                         _say("Station attendant", "The TMV to Kiloude City is running! Show your TMV Pass at the gate.",
                                              condition=[CHAMPION])],
                                     5: [_say("Punk girl by the gate", "Ugh, these trains take forever. Not like anything's running anyway.",
                                              condition=["not:" + CHAMPION]),
                                         _say("Punk girl by the gate", "Kiloude, huh? Fine. Anywhere's better than this platform.",
                                              condition=[CHAMPION])],
                                     8: [_say("Traveler by the gate", "I came all this way and the trains are still stopped...",
                                              condition=["not:" + CHAMPION]),
                                         _say("Traveler by the gate", "The TMV's running at last! Next stop, Kiloude City.", condition=[CHAMPION])],
                                     10: {"text": "Dexio", "action": "EVENT", "condition": [CHAMPION],   # (X: the National Pokedex, 12-01)
                                          "event": {"lines": ["The professor forgot to give you something last time, so we brought it.",
                                                              "Your Pokedex now has the National Pokedex. Just tap it to have a look."],
                                                    "flag": "unlocked_national_dex",
                                                    "done": ["Keep cherishing the time with your Pokemon. You fought hard for it."]}}}), {}),
    "institute": room(110, _talk(110), {}),
    "office3": room(111, _talk(111, {0: STAR_PIECE}), {}), "office3_2f": room(112, _talk(112), {}),
    "office3_4f": room(113, _talk(113, {1: _gift7(113, 1, "PRISM_SCALE", "xy_prism_scale")}), {}),
    "cafe_action": room(120, _talk(120), {}), "cafe_bataille": room(121, _talk(121), {}),
    "cafe_ultimo": room(129, _talk(129), {}),
    "hotel": room(135, _talk(135, {7: HOTEL_DESK}, skip=(6,)), {}), "hotel_2f": room(136, _talk(136), {}),
    "hotel_3f": room(137, _talk(137), {}), "hotel_4f": room(138, _talk(138), {}),
    "hotel_5f": room(139, _talk(139, {18: _gift7(139, 18, "TM277", "xy_hotel_tm49")}), {}),
})
_lift(LUMIOSE_NORTH_E["rooms"], ["office3", "office3_2f", "office3_4f"],
      {"office3": _trig(111), "office3_2f": _trig(112), "office3_4f": _trig(113)})
_lift(LUMIOSE_NORTH_E["rooms"], ["hotel", "hotel_2f", "hotel_3f", "hotel_4f", "hotel_5f"],
      {"hotel": _trig(135), "hotel_2f": _trig(136), "hotel_3f": _trig(137), "hotel_4f": _trig(138), "hotel_5f": _trig(139)})
LUMIOSE_PLAZAS["rooms"].update({
    "center": room(359, _talk(359, {6: HEAL, 2: SHOP}), {}),
    "lysandre_cafe": room(93, {0: _say("Lysandre", "Lysandre: Kalos is beautiful now. Will it stay so? The future isn't decided...",
                                       condition=["has_voltage_badge", "not:xy_lysandre_broadcast"]),   # (gone once he shows
                               4: _say("Professor Sycamore", "Sycamore: Treasure the moments you spend travelling Kalos!",   # his hand, 12-01)
                                       condition=["has_voltage_badge", "not:xy_lysandre_broadcast"]),
                               10: _say("Waitress", "Welcome to Lysandre Cafe."),
                               13: _say("Waitress at the back", "Today's special is... get out of here, or else!"),
                               1: _say("Gentleman", "This red cafe is a favourite of Lysandre's people.")}, {},
                          scenes=LYSANDRE_CAFE_SCENE),
    "trevor": room(118, _talk(118, {0: EERIE}), {}),
    "juice": room(122, _talk(122, {3: {"text": "Drink seller", "action": "SHOP", "stock": ["FRESH_WATER", "SODA_POP", "LEMONADE"]}}), {}), "le_yeah": room(126, _talk(126), {}), "vacant": room(127, _talk(127), {}),
    "ball_boutique": room(131, _talk(131, {4: BALLS7, 2: BALL_GIRL}, skip=(5,)), {}),
    "cafe_amie": room(132, _talk(132), {}), "le_wow": room(140, _talk(140), {}), "sushi": room(146, _talk(146, {19: [_say("Bobby the bouncer", "Hold it! VIPs only in here! No rookies allowed!",
                                                 "Beat it before I toss you out. Get famous first, then come back!", condition=["not:" + CHAMPION]),
                                            _say("Bobby the bouncer", "Why, sir...? Yes sir! ...Hey, rookie, how's it going?", condition=[CHAMPION])]}), {}),
    "cafe_gallant": room(147, _talk(147), {}), "cafe_kizuna": room(148, _talk(148), {}),
    "cafe_rouleau": room(150, _talk(150, {6: {"text": "Skater", "action": "EVENT", "event": {
        "lines": PEOPLE7["150"]["6"]["lines"] + ["You learned a Roller Skate trick: the 360!"], "flag": "xy_trick_360",
        "done": ["Spin as you leave a ledge - that's the 360!"]}}}), {}),
    "loto": room(119, _talk(119), {}), "press": room(134, _talk(134), {}),
})
LUMIOSE_PLAZAS_S["rooms"].update({
    "couture": room(89, _talk(89), {}, links={90: ("g", "ROOM:couture_back")}),
    "couture_back": room(90, _talk(90), {}, links={89: ("h", "ROOM:couture")}),
    "friseur": room(117, _talk(117, skip=(1,)), {}), "herboriste": room(123, _talk(123, {4: HERBS}), {}),
    "stones": room(128, _talk(128, {3: STONES, 4: dict(STONES, text="Stone clerk")}), {}),
    "cafe_woof": room(130, _talk(130), {}), "cafe_cyclone": room(133, _talk(133, {n: {"text": PEOPLE7["133"][str(n)]["who"], "action": "EVENT",   # (X's tip jars: $100 a tip, 12-01)
                                               "event": {"lines": PEOPLE7["133"][str(n)]["lines"], "pay": 100,
                                                         "fail": ["(You don't have $100 to tip.)"]}} for n in (0, 1, 2)}), {}),
    "boutique_guide": room(143, _talk(143), {}),
})
LUMIOSE_SOUTH_W["rooms"]["office_west_2f"] = room(92, _talk(92), {})
LUMIOSE_SOUTH_W["rooms"]["office_south_2f"] = room(145, _talk(145), {})
_lift(LUMIOSE_SOUTH_W["rooms"], ["office_west", "office_west_2f"], {"office_west": _trig(111), "office_west_2f": _trig(92)})
_lift(LUMIOSE_SOUTH_W["rooms"], ["office_south", "office_south_2f"], {"office_south": _trig(111), "office_south_2f": _trig(145)})

# --------------------------------------------------------------------- the ring's new links, the blackout on the old maps
VERNAL = {"flag": "xy_lab_done", "look": "unseen",
          "lines": ["A worker blocks the way: Vernal Avenue opens once your business at the Lab is done!"]}
for _m, _z, _shut in ((LUMIOSE_SOUTH, 63, {66: BLACKOUT, 68: BLACKOUT, (68, 56, 53): VERNAL, (68, 43, 53): VERNAL,
                                            (68, 38, 53): VERNAL}),
                      (LUMIOSE_SOUTH_W, 64, {65: BLACKOUT, 68: BLACKOUT}),
                      (LUMIOSE_NORTH, 65, {}), (LUMIOSE_NORTH_E, 66, {}),
                      (LUMIOSE_PLAZAS, 67, {69: BLACKOUT, 65: BLACKOUT, 66: BLACKOUT, 68: BLACKOUT}),
                      (LUMIOSE_PLAZAS_S, 68, {69: BLACKOUT, 64: BLACKOUT, 66: BLACKOUT, 67: BLACKOUT}),
                      (CENTRICO, 69, {})):
    _links(_m, _z, _shut)
for _m in (LUMIOSE_PLAZAS, LUMIOSE_PLAZAS_S):   # (a door whose X tile faces a wall on our grid: its flank on the street
    _rows = [list(r) for r in _m["art"]]       #  side opened - Cafe Pokemon-Amie, Cafe Kizuna, Boutique Couture)
    _main = _main_ground(_rows)
    _nb = lambda x, y: any((x + a, y + b) in _main for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))   # noqa: E731
    for _k in _m["inside"]:
        _x, _y = (int(v) for v in _k.split(","))
        if _nb(_x, _y):
            continue
        for _a, _b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if _rows[_y + _b][_x + _a] in LETTERS and _nb(_x + _a, _y + _b):
                _rows[_y + _b][_x + _a] = "."
                break
    _m["art"] = ["".join(r) for r in _rows]
for _m in (LUMIOSE_SOUTH, LUMIOSE_SOUTH_W):   # (batch 2's guards stand only while the blackout lasts)
    for _p in _m["people"]:
        if isinstance(_p, dict) and _p.get("text") == "Guard":
            _p["condition"] = list(_p.get("condition") or []) + ["not:" + POWER]

MAPS.update({"LUMIOSE_GATE_R13": GATE_R13, "LUMIOSE_GATE_R14": GATE_R14, "LUMIOSE_GATE_R16": GATE_R16,
             "LUMIOSE_NORTH": LUMIOSE_NORTH, "LUMIOSE_NORTH_EAST": LUMIOSE_NORTH_E, "LUMIOSE_PLAZAS": LUMIOSE_PLAZAS,
             "LUMIOSE_PLAZAS_SOUTH": LUMIOSE_PLAZAS_S, "LUMIOSE_CENTRICO": CENTRICO})


# ------------------------------------------------------------------------- Lumiose's systems (batch 7c, Jordan 11-30)
# src/world/kalos_story.py: style, cabs, the Loto-ID, the Juice Shoppe, Hotel Richissime's jobs. The restaurants are
# events of their own: the host takes the fee, then three Double Battle courses, then the prize (repeatable).
def _near_open(m, x, y):
    rows = m["art"]
    best = min(((a, b) for b, r in enumerate(rows) for a, c in enumerate(r) if c == "."),
               key=lambda t: abs(t[0] - x) + abs(t[1] - y))
    return list(best)


def _door_spot(m, z, room_zone):
    d = next(d for d in GEO[str(z)]["doors"] if d["to"] == room_zone)
    return _near_open(m, d["x"], d["y"] + 1)


CAB_STOPS = [("South Blvd. Pokemon Center", LUMIOSE_SOUTH, 63, 75), ("Sycamore Pokemon Lab", LUMIOSE_SOUTH, 63, 83),
             ("Cafe Soleil", LUMIOSE_SOUTH_W, 64, 125), ("North Blvd. Pokemon Center", LUMIOSE_NORTH_E, 66, 76),
             ("Hotel Richissime", LUMIOSE_NORTH_E, 66, 135), ("Lysandre Cafe", LUMIOSE_PLAZAS, 67, 93),
             ("Vernal Avenue", LUMIOSE_PLAZAS_S, 68, 128), ("Prism Tower", CENTRICO, 69, 77),
             ("Route 4 Gate", LUMIOSE_SOUTH, 63, 70), ("Route 5 Gate", LUMIOSE_SOUTH_W, 64, 71),
             ("Route 13 Gate", LUMIOSE_NORTH, 65, 72), ("Route 16 Gate", LUMIOSE_NORTH_E, 66, 74)]
CAB = [[label, LUMI[z]] + _door_spot(m, z, rz) for label, m, z, rz in CAB_STOPS]
def _add_person(m, x, y, opt):
    """Someone more on a built map: an "N" at (x, y), its option slotted in the reading order the walker pairs them by."""
    ns = sorted((b, a) for b, r in enumerate(m["art"]) for a, c in enumerate(r) if c == "N")
    i = sum(1 for t in ns if t < (y, x))
    rows = [list(r) for r in m["art"]]
    rows[y][x] = "N"
    m["art"] = ["".join(r) for r in rows]
    m["people"].insert(i, opt)


for _m, _z, _at in ((LUMIOSE_SOUTH, 63, 75), (LUMIOSE_SOUTH_W, 64, 125), (LUMIOSE_NORTH, 65, 151), (LUMIOSE_NORTH_E, 66, 135)):
    _x, _y = _door_spot(_m, _z, _at)   # (a cab waits by the boulevard's Center or a cafe: X's cabs line the boulevards)
    _x, _y = _near_open(_m, _x + 2, _y + 1)
    _add_person(_m, _x, _y, {"text": "Lumi Cab", "action": "EVENT", "_look": "sheet:kx_man.png", "condition": [POWER],
                             "event": {"world": "kalos_story", "cab": CAB, "fare": 100}})
_PLAZA_ROOMS = LUMIOSE_PLAZAS["rooms"]
_PLAZA_ROOMS["press"]["people"] = [dict(o, action="EVENT", event={"world": "kalos_story", "cab": CAB, "free": True},
                                        _look="sheet:kx_alexa.png")
                                   if isinstance(o, dict) and o.get("text") == "Alexa" else o for o in _PLAZA_ROOMS["press"]["people"]]
# (Alexa's first words, if you sailed the Decolore Islands together: "Look me up at the Lumiose Press!" - their D8, 12-21; then her cab, as ever)
_PLAZA_ROOMS["press"]["people"] = [[{"text": "Alexa", "action": "EVENT", "_look": "sheet:kx_alexa.png", "condition": ["dc_pa_done", "not:xy_alexa_decolore"],
                                     "event": {"flag": "xy_alexa_decolore", "gift_item": {"RARE_CANDY": 1}, "lines": [
                                         "Alexa: {player_name}! You came! You found the Lumiose Press! Sit down! No, not there, that's Helioptile's chair.",
                                         "Alexa: I asked everybody at Holo Caster News about the star reporter's crew. Nobody had ever seen them. Not one of them!",
                                         "Alexa: Keep asking questions, partner. I'll do the same. Here: for the road!"]}},
                                    dict(o, condition=["xy_alexa_decolore"]), dict(o, condition=["not:dc_pa_done"])]
                                   if isinstance(o, dict) and o.get("text") == "Alexa" else o for o in _PLAZA_ROOMS["press"]["people"]]


def _staff(rm, who, ev, lines=None):
    """Turn a room's talker into a working one: their words first, then the event."""
    for i, o in enumerate(rm["people"]):
        if isinstance(o, dict) and str(o.get("text", "")).rstrip() == who:
            ev = dict(ev)
            if lines is not None:
                ev["lines"] = lines
            rm["people"][i] = dict(o, action="EVENT", event=ev)
            return
    raise KeyError(who)


_staff(_PLAZA_ROOMS["loto"], "Loto-ID clerk", {"world": "kalos_story", "loto": True},
       ["Welcome to the Loto-ID Center! One draw a day - let's see today's number!"])
_staff(_PLAZA_ROOMS["juice"], "Drink seller", {"world": "kalos_story", "juice": True})
_staff(LUMIOSE_NORTH_E["rooms"]["hotel"], "Hotel staff", {"world": "kalos_story", "hotel_job": True})
_staff(LUMIOSE_PLAZAS_S["rooms"]["couture"], "Doorman", {"world": "kalos_story", "style_door": 100})
_cb = [[x, y] for y, r in enumerate(LUMIOSE_PLAZAS_S["rooms"]["couture"]["art"]) for x, c in enumerate(r) if c == "g"]
LUMIOSE_PLAZAS_S["rooms"]["couture"]["barred"] = [{"tiles": _cb, "until": {"condition": ["world:kalos_story:style:100"]},
                                                   "look": "unseen", "lines": ["Doorman: I'm so sorry - the boutique is for the most stylish customers only."]}]


def _restaurant(rm, host, key, fee, prize, courses, champion=False, styles=None):
    """A restaurant (X): the host takes the fee and seats you; three battle courses (each waiter or diner pair is one host
    talk), then the prize, and you may come again. courses: [(name, cls, sprite, [two species], level[, third species])].
    styles (12-11, Jordan: "Maison + restaurants"): the battle styles it serves, as X - you pick one when seated
    (kalos_story's "restaurant" event); a Triple or Rotation course brings the third species too. None: Double Battles only."""
    seated, done = "xy_%s_seated" % key, ["xy_%s_c%d" % (key, i) for i in range(len(courses))]
    style_flags = ["xy_%s_%s" % (key, st) for st in styles or []]
    first = [CHAMPION] if champion else []
    opts = [dict(_say(host, "Welcome! I'm afraid only Champions dine with us.", condition=["not:" + CHAMPION]))] if champion else []
    if styles:
        opts.append({"text": host, "action": "EVENT", "condition": first + ["not:" + seated],
                     "event": {"world": "kalos_story", "restaurant": {"key": key, "fee": fee, "styles": list(styles), "seated": seated,
                                                                       "clear": done + style_flags},
                               "lines": ["Welcome! A table for you? That's $%s, and your Pokemon battle with every course. "
                                         "Which style of battle would you like?" % format(fee, ",")]}})
    else:
        opts.append({"text": host, "action": "EVENT", "condition": first + ["not:" + seated],
                     "event": {"lines": ["Welcome! A table for you? That's $%s, and your Pokemon battle with every course." % format(fee, ",")],
                               "pay": fee, "flag": seated, "clear": done}})
    kinds = {"double": ("a Double Battle", {"double": True}), "triple": ("a Triple Battle", {"triple": True}),
             "rotation": ("a Rotation Battle", {"rotation": True})}
    for i, course in enumerate(courses):
        name, cls, sprite, team, lv = course[:5]
        need = [seated] + ([done[i - 1]] if i else [])
        for st in styles or ["double"]:
            word, flag = kinds[st]
            mons = list(team) + ([course[5]] if st != "double" and len(course) > 5 else [])
            opts.append({"text": host, "action": "EVENT", "condition": first + need + (["xy_%s_%s" % (key, st)] if styles else []) + ["not:" + done[i]],
                         "event": {"lines": ["Course %d of %d: %s, %s!" % (i + 1, len(courses), name, word)], "flag": done[i],
                                   "battle": dict({"name": name, "class": cls, "sprite": sprite, "team": mons, "levels": [lv] * len(mons),
                                                   "rewards": {"balls": 0},
                                                   "dialogue": {"player_won": ["Magnifique! Your next course awaits."]}}, **flag)}})
    item, n = prize
    opts.append({"text": host, "action": "EVENT", "condition": first + [done[-1]],
                 "event": {"lines": ["What a meal! Please accept this, with our compliments."], "gift_item": {item: n},
                           "clear": [seated] + done + style_flags}})
    for i, o in enumerate(rm["people"]):
        if isinstance(o, dict) and str(o.get("text", "")).rstrip() == host or isinstance(o, list) and any(
                isinstance(c, dict) and str(c.get("text", "")).rstrip() == host for c in o):
            look = (o if isinstance(o, dict) else o[0]).get("_look")
            rm["people"][i] = [dict(c, _look=look) if look else c for c in opts]
            return
    raise KeyError(host)


# (X's fees and prizes where Bulbapedia's walkthrough gives them - Le Yeah $15,000 and Big Mushrooms, Le Wow $100,000 and
#  Balm Mushrooms, Sushi High Roller $500,000 and Big Nuggets; Le Nah's fee and the courses' teams are ours: X's are
#  not in the saved pages; each course's third Pokemon, for a Triple or Rotation course, is ours too. One prize a meal -
#  X's depends on how few turns you take. Le Nah serves only doubles in X; the others as X, 12-11.)
_restaurant(LUMIOSE_SOUTH["rooms"]["le_nah"], "Waiter", "le_nah", 3000, ("TINY_MUSHROOM", 5),
            [("Waiter Pierre", "WAITER", "b2_waiter.png", [427, 52], 26), ("Diner Luc", "GENTLEMAN", "gentleman.png", [300, 506], 27),
             ("Chef Jacques", "WAITER", "b2_waiter.png", [679, 676], 28)])
_restaurant(_PLAZA_ROOMS["le_yeah"], "Host", "le_yeah", 15000, ("BIG_MUSHROOM", 10),
            [("Garcon Andre", "WAITER", "b2_waiter.png", [585, 608], 36, 667), ("Waitress Odile", "WAITRESS", "b2_waitress.png", [676, 700], 37, 682),
             ("Chef Marcel", "WAITER", "b2_waiter.png", [668, 707], 38, 678)], styles=["triple", "rotation"])
_restaurant(_PLAZA_ROOMS["le_wow"], "Maitre d'", "le_wow", 100000, ("BALM_MUSHROOM", 10),
            [("Garcon Remy", "WAITER", "b2_waiter.png", [700, 683], 60, 685), ("Waitress Celine", "WAITRESS", "b2_waitress.png", [671, 681], 61, 695),
             ("Chef Bastien", "WAITER", "b2_waiter.png", [715, 706], 62, 697)], champion=True, styles=["double", "triple", "rotation"])
_restaurant(_PLAZA_ROOMS["sushi"], "Owner", "sushi", 500000, ("BIG_NUGGET", 5),
            [("Sushi Chef Ryo", "WAITER", "b2_waiter.png", [130, 319], 65, 691), ("Waitress Mai", "WAITRESS", "b2_waitress.png", [350, 593], 66, 689),
             ("Sushi Chef Ken", "WAITER", "b2_waiter.png", [134, 693], 67, 365)], champion=True, styles=["double", "triple", "rotation"])

# ====================================================================================================== batch 8 (11-30)
# Route 14 (the swamp, your rival's battle at the Lumiose gate, the Scary House), Laverre City (Valerie's doll-house Gym,
# the Fan Club), the Poke Ball Factory (Team Flare: the Admin, Celosia and Bryony beside your rival), Route 15, the Lost
# Hotel (two halves, as X), Route 16 (the Fishing Shack's Super Rod), Dendemille Town (Sycamore and the legend) and Frost
# Cavern (Trevor beside you, Mable, the Abomasite). X's grids, people, doors, trainers and balls; the order of events from
# Bulbapedia's X and Y walkthrough Parts 9 and 10, X's own lines in our words.
# Built a batch ahead of Lumiose (batch 7): the Lumiose gates X leads Route 14 (zone 73) and Route 16 (zone 74) into come
# with batch 7, so both ways out lead to LUMIOSE_B8 meanwhile; the Voltage Badge stands for "Lumiose done" (B7_DONE).
LUMIOSE_B8 = "LUMIOSE_CITY"        # (merged 11-30: Route 14's "v" and Route 16's "<" lead to batch 7's gates 73 / 74)
B7_DONE = "has_voltage_badge"
LOOK.update({20: "kx_valerie.png", 21: "kx_olympia.png", 29: "kx_mable.png", 30: "kx_celosia.png", 31: "kx_bryony.png", 4099: "mon:667",
             4103: "mon:473", 4109: "mon:677", 4112: "mon:460"})   # (4109: Espurr - Mimi, batch 13)
OUTSIDE.update({274: 273, 201: 200, 202: 200, 203: 200, 204: 200, 206: 200, 207: 200, 208: 200, 209: 200, 210: 200,
                310: 309, 311: 310, 312: 310, 277: 276, 33: 29, 34: 29, 35: 29, 36: 29, 37: 29,
                314: 313, 315: 314, 316: 315, 317: 315})
_RIVALS = ((BOY, "kx_serena.png", "Serena"), (GIRL, "kx_calem.png", "Calem"))


def _inward(g, d):
    """The tile you stand on after coming through X's warp d of geo g: beside it, on open ground, not on the warp."""
    tiles = {(d["x"] + k, d["y"] + j) for k in range(max(1, d["w"])) for j in range(max(1, d["h"]))}
    mid = sorted(tiles)[len(tiles) // 2]
    for dx, dy in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        x, y = mid[0] + dx, mid[1] + dy
        if (x, y) not in tiles and 0 <= x < g["w"] and 0 <= y < g["h"] and g["rows"][y][x] != "c":
            return [x, y]
    return list(mid)


def _pads(rm, z, names):
    """X's warps between a cave's floors, each to its own partner warp (Frost Cavern has four between 1F and 2F): every
    tile of a warp to a zone in names {zone: room} becomes a pad ("1", links {"x,y": [room, x, y]}) onto the tile in front
    of its partner. The room walks in parts (some floors only join through another)."""
    g = _geo(z)
    rows = [list(r) for r in rm["art"]]
    links = dict(rm.get("links") or {})
    for d in g["doors"]:
        name = names.get(d["to"])
        if not name:
            continue
        tg = _geo(d["to"])
        p = next(e for e in tg["doors"] if e["warp"] == d["to_warp"] and e["to"] == z)
        land = _inward(tg, p)
        for k in range(max(1, d["w"])):
            for j in range(max(1, d["h"])):
                rows[d["y"] + j][d["x"] + k] = "1"
                links["%d,%d" % (d["x"] + k, d["y"] + j)] = [name, land[0], land[1]]
    rm.update(art=["".join(r) for r in rows], links=links, parts=True)
    return rm


def _open(m, tiles, ch="."):
    rows = [list(r) for r in m["art"]]
    for x, y in tiles:
        rows[y][x] = ch
    m["art"] = ["".join(r) for r in rows]
    return m


def _gym_trainer8(n, name, team, levels, intro, won):
    """A Laverre Gym Furisode Girl (its flag counts toward the Gym, as Santalune's)."""
    b = {"name": name, "class": "FURISODE_GIRL", "sprite": "kimono_girl.png", "team": team, "levels": levels,
         "rewards": {"balls": 2}, "dialogue": {"player_won": [won]}}
    return {"text": name, "action": "EVENT", "event": {"lines": [intro], "battle": b,
                                                       "flag": "gym_trainer_LAVERRE_CITY_%d" % n, "done": [won]}}


# ----------------------------------------------------------------------------------------------------------- Route 14
# Zone 273 (Laverre Nature Trail): north from Lumiose's gate (X's warp to zone 73) to Laverre (the edge into zone 200);
# 274 the Scary House by the north end. Your friends wait at the gate: Trevor compares Pokedexes, your rival battles you
# (X's trainers 332-334 / 584-586), Tierno turns up late, and Shauna drags everyone off to the Scary House.
R14_GATE = [{"trigger": {"zone": [12, 104, 22, 114]}, "condition": [B7_DONE, "not:xy_r14_rival_battled", cond],
             "flag": "xy_r14_met",
             "cast": [{"sheet": "kx_shauna.png", "from": [15, 111], "to": "player", "stay": True,
                       "lines": ["Shauna: Hi, {player_name}! You got here really quickly!"]},
                      {"sheet": "kx_trevor.png", "from": [19, 105], "to": "player", "stay": True,
                       "lines": ["Trevor: {player_name}! Let's compare how many Pokemon we've seen, like always!",
                                 "Trevor: The Mountain Kalos Pokedex this time... Hmm. I'll win next time, I'm sure of it!",
                                 "Trevor: There really are so many different kinds of Pokemon in Kalos."]},
                      {"sheet": sheet, "from": [21, 109], "to": "player", "stay": True,
                       "lines": ["%s: Now it's my turn. {player_name}, I challenge you to a battle!" % who],
                       "then": "event:xy_r14_rival"}]}
            for cond, sheet, who in _RIVALS]
R14_AFTER = [{"trigger": {"zone": [12, 100, 22, 114]}, "condition": ["xy_r14_rival_battled", "not:xy_r14_friends", cond],
              "flag": "xy_r14_friends",
              "cast": [{"sheet": "kx_shauna.png", "from": [15, 111], "to": "player", "stay": True,
                        "lines": ["Shauna: Wow! That was a really intense battle!"]},
                       {"sheet": "kx_tierno.png", "from": [16, 114], "to": "player", "stay": True,
                        "lines": ["Tierno: Sorry I'm late, everybody! I got carried away with a sparring dance at the dojo!",
                                  "Tierno: My dance team's almost perfect now!"]},
                       {"sheet": "kx_shauna.png", "from": [15, 111], "to": "player",
                        "lines": ["Shauna: Hey, everybody! Let's go to the scary house up by Laverre City!",
                                  "%s: Just a rumour, isn't it? I'll pass - I'd rather spend some time with my Pokemon." % who,
                                  "Shauna: Oh! OK, bye! ...C'mon, you three! This way!"],
                        "leave": [16, 18]},
                       {"sheet": sheet, "from": [21, 109], "to": "player", "leave": [16, 115]}]}
             for cond, sheet, who in _RIVALS]
R14_HOUSE = {"trigger": {"zone": [13, 16, 18, 23]}, "condition": ["xy_r14_friends", "not:xy_scary_house"],
             "flag": "xy_scary_house_door",
             "cast": [{"sheet": "kx_shauna.png", "from": [6, 19], "to": "player", "stay": True,
                       "lines": ["Shauna: So this is the house... It IS a scary house, isn't it?",
                                 "Tierno: What?! You're going inside? Are you serious?",
                                 "Shauna: C'mon, let's see if the rumour's true! In we go!"]}]}
SCARY_TALE = {"trigger": "enter", "condition": ["not:xy_scary_house"], "flag": "xy_scary_house",
              "cast": [{"person": "Storyteller",
                        "lines": ["Storyteller: Let's get started, then... It was a dark and stormy night, many years ago.",
                                  "Storyteller: Lost, I came to this house. The lights would not turn on... In the kitchen stood a man.",
                                  "Storyteller: \"Stay back!\" he screamed - and not at me. Behind me stood... a horde of faceless men!",
                                  "Storyteller: Now then. For a story that will always haunt you... would you be so kind as to tip me?",
                                  "Shauna: You're charging us?!",
                                  "Storyteller: Even haunted houses aren't free, you know!",
                                  "Tierno: Sheesh! Let's get out of here!",
                                  "Trevor: Some things are best left unknown... I'll be heading to Laverre City. See you!"]}]}
ROUTE_14 = route(
    273, {13: _gift("Hex Maniac", ["When I look at the swamp, I can't help but think of Poison... Sorry! That wasn't very interesting.",
                                   "Here - take this as an apology."], "TM175", "xy_tm_toxic",
                    ["Toxic always hits a Poison-type's foe... and its poison gets worse every turn."]),
          9: _ball("Poke Ball south of the Fairy Tale Girl", "TM107", "xy_ball_r14_1", name="TM107 (Will-O-Wisp)"),
          4: _ball("Poke Ball west of the Ranger", "BIG_MUSHROOM", "xy_ball_r14_2", name="a Big Mushroom"),
          5: _ball("Poke Ball on the ledge by the house", "SPELL_TAG", "xy_ball_r14_3", name="a Spell Tag"),
          6: _ball("Poke Ball behind the swings", "RARE_CANDY", "xy_ball_r14_4", name="a Rare Candy"),
          7: _ball("Poke Ball west of the Ranger", "HYPER_POTION", "xy_ball_r14_5", name="a Hyper Potion"),
          8: _ball("Poke Ball north across the water", "DAMP_ROCK", "xy_ball_r14_6", name="a Damp Rock"),
          10: _ball("Poke Ball in the dead end", "CLEANSE_TAG", "xy_ball_r14_7", name="a Cleanse Tag")},
    {1: ["ROUTE 14", "Laverre Nature Trail"],
     2: ["ADVANCED TIPS", "A Pokemon with the Scrappy Ability can hit a Ghost type with Normal- and Fighting-type moves!"]},
    edges={200: "LAVERRE_CITY"}, exits={"v": ("LUMIOSE_GATE_R14", [(x, 115) for x in range(15, 18)])},
    trainers={14: ("Fairy Tale Girl Imogen", 3), 15: ("Hex Maniac Anina", 3), 16: ("Pokemon Ranger Reed", 3),
              17: ("Pokemon Ranger Nash", 3), 18: ("Pokemon Ranger Melina", 3)},
    scenes=R14_GATE + R14_AFTER + [R14_HOUSE],
    rooms={"scary_house": room(274, {3: _say("Storyteller", "Storyteller: Some things are best left unknown... The truth is best carried to the grave."),
                                     0: _say("Shauna", "Shauna: Brr... I think I've had enough of dark places!", condition=["not:xy_scary_house"]),
                                     1: _say("Tierno", "Tierno: I'd rather rehearse my dances...", condition=["not:xy_scary_house"]),
                                     2: _say("Trevor", "Trevor: Was that story really true?", condition=["not:xy_scary_house"])},
                               {}, scenes=[SCARY_TALE])})
_door(ROUTE_14, 4, 17, "scary_house")
# (X's 11 is a tree Cut clears and 12 a Berry tree: no Cut trees or Berry trees on Kalos's maps yet - the TM61 ball
#  behind the tree is reached round it on X's grid)

# ------------------------------------------------------------------------------------------------------ Laverre City
# Zone 200: the town round the great tree; 201 the gate to Route 15 (Team Flare blocks it till the factory is freed),
# 202 the Pokemon Center, 203 Valerie's Gym, 204 the cafe, 206 the boutique, 207 Gaddy's house, 208 the Pledge tutor,
# 209 the Pokemon Fan Club, 210 the Badge storyteller; north, the Poke Ball Factory (309, a place of its own).
LAVERRE_TOUR = {"trigger": {"zone": [20, 24, 27, 27]}, "condition": ["has_fairy_badge", "not:xy_laverre_tour"],
                "flag": "xy_laverre_tour",
                "cast": [{"sheet": "kx_shauna.png", "from": [22, 29], "to": "player", "stay": True,
                          "lines": ["Shauna: Hi, {player_name}! Hey, that's the Fairy Badge! It's so cute and sparkly!",
                                    "Shauna: Know what? We're going to tour the Poke Ball Factory, north of town! Come with us!"],
                          "leave": [13, 2]},
                         {"sheet": "kx_trevor.png", "from": [24, 29], "to": "player",
                          "lines": ["Trevor: Poke Balls are how we catch Pokemon... To put it another way, I'm utterly fascinated by them!"],
                          "leave": [13, 2]}]}
_SAY_GENGAR = ["I see... Perhaps a Trainer as accomplished as you can get the most out of this. A Gengarite!"]
GENGARITE = ([_gift("Hex Maniac", _SAY_GENGAR, "GENGARITE", "xy_gengarite",
                    ["Haunter evolves when it's traded, you know. I'm all on my own, so I use the GTS."], condition=c)
              for c in (["party_has:94"], ["party_has:93", "not:party_has:94"], ["party_has:92", "not:party_has:93", "not:party_has:94"])]
             + [_say("Hex Maniac", "You have a Pokedex, but you don't know anything about the Pokemon connected to Gengar, do you?",
                     "Well then, I'll just keep this wonderful item I was going to give you...",
                     condition=["not:xy_gengarite", "not:party_has:92", "not:party_has:93", "not:party_has:94"])])
LAVERRE_GATE = _door_tiles(_door_tiles(
    room(201, {0: _say("Backpacker", "This gate connects Laverre City with Route 15."),
               3: _say("Woman", "With the Fairy type found, type matchups have changed forever! One discovery can change the world."),
               4: _say("Rising Star", "I heard there's someone in Anistar City who can read the memories of Pokemon!"),
               5: _say("Gate guard", "Route 15 is right through here."),
               1: _say("Team Flare Grunt", "Team Flare Grunt: Hey, hey! Stop right there. Beyond here, you'll have to join Team Flare!",
                       "Team Flare Grunt: I'll let you in for a small fee... say, $5,000,000?", condition=["not:pokeball_factory_cleared"]),
               2: _say("Team Flare Grunt", "Team Flare Grunt: When you need something, just take it from someone who has it!",
                       condition=["not:pokeball_factory_cleared"])}, {}),
    201, 200, "v", "OUT:43,44"), 201, 275, ">", "KALOS_ROUTE_15")
LAVERRE_GATE["barred"] = [{"tiles": [[14, 4], [14, 5], [14, 6]], "until": {"flag_condition": "pokeball_factory_cleared"},
                           "lines": ["Team Flare Grunt: Hey, hey! Only Team Flare goes past here!"]}]
_GB = {"m": (10, 0, 21, 12), "l": (0, 0, 11, 12), "r": (20, 0, 31, 12)}   # (X's three room slots: middle, left, right)
LAVERRE_GYM_ROOMS = {
    "gym": room(203, {0: _say("Gym guide", "Well, howdy, future Champ! This here's a Fairy-type Gym - bet you've never seen one!",
                              "Step on a panel and you'll fly to another room. Take the one on the right side whenever you can!"),
                      3: _gym_trainer8(1, "Furisode Girl Kali", [702, 184], [38, 38],
                                       "Furisode Girl Kali: Have you come to see Valerie? You'll need to see me first!",
                                       "Furisode Girl Kali: My, how strong you are!")},
                {}, box=_GB["m"]),
    "gym_r": room(203, {2: _gym_trainer8(2, "Furisode Girl Katherine", [685], [40],
                                         "Furisode Girl Katherine: Our kimonos flutter like a fortunate wind!",
                                         "Furisode Girl Katherine: Blown away..."),
                        5: _gym_trainer8(3, "Furisode Girl Linnea", [683], [40],
                                         "Furisode Girl Linnea: A sweet scent, a fairy's dance - shall we?",
                                         "Furisode Girl Linnea: The fragrance fades...")},
                  {}, box=_GB["r"]),
    "gym_l": room(203, {4: _gym_trainer8(4, "Furisode Girl Blossom", [707, 281, 210], [37, 37, 37],
                                         "Furisode Girl Blossom: Valerie's room is just past this one!",
                                         "Furisode Girl Blossom: Go on - the panel in the corner.")},
                  {}, box=_GB["l"]),
    "gym_top": room(203, {1: [{"text": "Gym", "action": "GYM", "_look": "sheet:kx_valerie.png", "condition": ["not:has_fairy_badge"]},
                              _say("Valerie", "Valerie: What separates humans from Pokemon, I wonder? Is there need for such a thing?",
                                   condition=["has_fairy_badge"], _look="sheet:kx_valerie.png")]},
                    {}, box=_GB["m"]),
}
# (Valerie's doll house: X lays its nine rooms over three slots of one grid and swaps their furniture as you warp. Here
#  four rooms on X's three slots, joined by its corner panels both ways - the entrance, the right room, the left room,
#  Valerie's - and a wrong panel back to the entrance in each, as Bulbapedia's walkthrough has the way through.)
_PANELS = {"gym": {(9, 1): ("gym_r", (1, 2)), (1, 1): ("gym_l", (9, 8)), (5, 7): ("gym", (5, 9))},
           "gym_r": {(1, 1): ("gym", (9, 2)), (9, 9): ("gym_l", (1, 2)), (9, 1): ("gym", (5, 9))},
           "gym_l": {(1, 1): ("gym_r", (9, 8)), (9, 9): ("gym", (2, 1)), (1, 9): ("gym_top", (5, 6))},
           "gym_top": {(1, 9): ("gym_l", (1, 8))}}
for _rn, _pads_here in _PANELS.items():
    _r = LAVERRE_GYM_ROOMS[_rn]
    _open(_r, list(_pads_here), "1")
    _r["links"] = {"%d,%d" % xy: [to, at[0], at[1]] for xy, (to, at) in _pads_here.items()}
LAVERRE_GYM_ROOMS["gym_top"]["art"] = [r.replace("v", ".") for r in LAVERRE_GYM_ROOMS["gym_top"]["art"]]   # (out the way you came)
LAVERRE_GYM_ROOMS["gym_top"]["exits"].pop("v", None)
for _r in LAVERRE_GYM_ROOMS.values():   # (X fills the zone's unused part with the tall-grass code where no floor is drawn: shut)
    _r["art"] = [r.replace('"', "c") for r in _r["art"]]
LAVERRE = town(
    200, {1: _gift("Boy by the gate", ["Boing boing! Here! You can have this TM I found!"], "TM276", "xy_tm_torment",
                   ["A Pokemon hit by Torment can't use the same move twice in a row. What does \"torment\" even mean?"]),
          9: GENGARITE,
          0: _say("Man by the gate", "I like tiny things! A Pokemon 12 inches tall or less - now that's cute!"),
          5: _say("Lass by the cafe", "I love really big things! A Pokemon taller than 9'10\" - wouldn't that be something?"),
          2: _say("Team Flare Grunt", "Team Flare Grunt: Aaarrgh! Where did they go? I'll get that girl and that little smarty-pants!",
                  condition=["xy_factory_in", "not:pokeball_factory_cleared"]),
          7: _say("Waitress", "The building in the biggest tree in town is Laverre City's Pokemon Gym!"),
          10: [_say("Hex Maniac", "Poke Balls from the factory go to Poke Marts all over Kalos.", condition=["not:pokeball_factory_cleared"]),
               _say("Hex Maniac", "Team Flare stole the Poke Balls, but the factory people say it'll be OK!", condition=["pokeball_factory_cleared"])],
          11: _say("Pokemon Ranger", "It's mysterious... The Pixilate Ability turns Normal-type moves into Fairy-type moves."),
          12: _say("Pokemon Ranger", "Poke Balls don't hurt anything. People who misuse them do!"),
          13: _say("Woman", "My Pokemon seems to be getting stronger so fast. Could it be because we play together every day?"),
          6: _ball("Poke Ball between the shops", "ETHER", "xy_ball_laverre_1", name="an Ether")},
    {1: ["LAVERRE CITY", "The city of otherworldly dreams."], 2: ["LAVERRE CITY POKEMON GYM", "Leader: Valerie",
                                                                  "The maiden from a land with history."]},
    {201: ("gate", "gate"), 203: ("gym", "gym"), 202: ("center", "center"), 204: ("house", "cafe"), 206: ("house", "boutique"),
     207: ("house", "house_gaddy"), 208: ("house", "house_pledge"), 209: ("house", "fan_club"), 210: ("house", "house_badges"),
     309: ("gate", None, "POKEBALL_FACTORY")},
    rooms=dict(LAVERRE_GYM_ROOMS, **{
        "gate": LAVERRE_GATE,
        "center": room(202, {2: {"text": "Nurse", "action": "HEAL"}, 8: {"text": "Shop", "action": "SHOP"},
                             9: {"text": "Shop ", "action": "SHOP"},
                             1: _say("Mr. Bonding", "Mr. Bonding: Hello again!"),
                             0: _say("Pokemon Breeder", "Have you ever wondered just how many Poke Balls are used in a single day?"),
                             11: _say("Ace Trainer", "Neat, you've got a Pokedex! Coastal Kalos has lots of Water-type Pokemon in it, doesn't it?"),
                             10: _say("Ace Trainer", "Route 14 was a tough road. Rest up here before you take on Valerie!")}, {}),
        "cafe": room(204, {0: _say("Cafe owner", "With my memory, I'm in trouble whenever a customer says \"the usual\"."),
                           4: _say("Gardener", "A cup of something warm, under the great tree... Lovely."),
                           5: _say("Waitress", "Welcome! Please take a seat anywhere you like."),
                           6: _say("Customer", "Laverre feels like a city out of a dream, doesn't it?"),
                           7: _say("Gentleman", "I come here after every visit to the Gym. Valerie's designs are quite mystifying.")}, {}),
        "boutique": room(206, {9: _say("Clerk", "If you put together an outfit you really love, register it as a favourite!"),
                               0: _say("Lady", "I have plenty of acquaintances. Friends... well, that's a secret."),
                               1: _say("Gentleman", "Is this just Laverre style? Everything seems a bit... strange."),
                               2: _say("Furisode Girl", "I like wearing light clothes, so I always come to this place.")}, {}),
        "house_gaddy": room(207, {0: _say("Gaddy", "I'm Gaddy! I have a scintillating story for you... Lying back in the green grass - oh, it's so nice!"),
                                  1: _say("Fairy Tale Girl", "When you see the setting sun, does it make you want to go home?"),
                                  2: _say("Man", "My uncle lives in Hoenn. And after an Arbok sheds its skin, I make wallets from it!")}, {}),
        "house_pledge": room(208, {2: {"text": "Move tutor", "action": "EVENT", "event": {
                                       "lines": ["I teach the battle-combo moves to the Pokemon you start your journey with:",
                                                 "Grass Pledge, Fire Pledge and Water Pledge. Used together in a Double Battle, they grow stronger!"],
                                       "tutor": {"choices": ["GRASS-PLEDGE", "FIRE-PLEDGE", "WATER-PLEDGE"]}}},
                                   0: _say("Scientist", "Battle-combo moves change with the mix of Fire, Grass and Water. Great in Double and Triple Battles!"),
                                   1: _say("Battle Girl", "Fairy-type Pokemon... Fighting, Dark and Bug moves don't hurt them much, and Dragon moves not at all!")}, {}),
        "fan_club": room(209, {1: _say("Chairman", "Greetings, greetings! I am the head of the Kalos chapter of the Pokemon Fan Club!",
                                       "A Pokemon that makes a positively tremendous effort is a joy to behold!"),
                               0: _say("Pokemon Breeder", "What a lovely Trainer! Your Pokemon is so friendly toward you - it must be happy every day!"),
                               2: _say("Furfrou", "Sniffle, snoof..."), 3: _say("Fletchling", "Chii-cheerp!"),
                               4: _say("Espurr", "Myaaawn..."), 5: _say("Litleo", "Gwaaaoh!")}, {}),
        "house_badges": room(210, {0: _say("Hex Maniac", "Every Gym Badge tells the story of a hard-won victory. I can tell which Pokemon were with you!"),
                                   1: _say("Gardener", "They say in ancient days man and Pokemon were the same. Like the Froakie that became a human!"),
                                   2: _say("Fletchling", "Chiiirrup!")}, {}),
    }),
    edges={273: "KALOS_ROUTE_14"},
    scenes=[LAVERRE_TOUR],
)
# (X's 8 is one of the Mega Stones that sparkle after the League: with the post-game, batch 13)

# ------------------------------------------------------------------------------------------------- Poke Ball Factory
# 309 the grounds (hedge mazes) up from Laverre, 310 the factory floor (the conveyors), 311 the workers' office, 312 the
# president's office. A grunt keeps the door; Shauna lures him off, your rival fights the grunt inside for you, and in the
# president's office the Admin, then Celosia and Bryony with your rival beside you (X's trainers 304, 348 / 350).
FACTORY_DOOR = [{"trigger": {"zone": [58, 36, 72, 48]}, "condition": ["not:xy_factory_in", cond], "flag": "xy_factory_in",
                 "cast": [{"person": "Team Flare Grunt", "lines": ["Team Flare Grunt: Adults are talking inside. Scram, kid! Shoo! Shoo!"]},
                          {"sheet": sheet, "from": [62, 45], "to": "player", "stay": True,
                           "lines": ["%s: How vexing. He won't let us inside the Poke Ball Factory." % who]},
                          {"sheet": "kx_shauna.png", "from": [62, 48], "to": "player", "stay": True,
                           "lines": ["Shauna: He'll let us in. You'll see! I'll go talk to him again!", "Shauna: ...Eeeeek!",
                                     "Team Flare Grunt: Stop!", "Trevor: Shauna, wait!"]},
                          {"sheet": sheet, "from": [62, 45], "to": "player",
                           "lines": ["%s: Team Flare? There might be something going on inside. Let's check it out while the guard's gone!" % who],
                           "leave": [65, 34]}]}
                for cond, sheet, who in _RIVALS]
FACTORY_AFTER = {"trigger": {"zone": [58, 36, 72, 48]}, "condition": ["pokeball_factory_cleared", "not:xy_factory_after"],
                 "flag": "xy_factory_after",
                 "cast": [{"sheet": "kx_trevor.png", "from": [62, 45], "to": "player", "stay": True,
                           "lines": ["Trevor: Team Flare took all the Poke Balls by force? But they're for everybody to use!",
                                     "Shauna: We lost the guy in the red suit, but... huff, puff... According to the Town Map, Dendemille Town is next!",
                                     "Shauna: {player_name}, you're way stronger than those bad guys! Still, don't do anything crazy, OK? See yaaa!"],
                           "leave": [65, 79]}]}
FACTORY_RIVAL = [{"trigger": "enter", "condition": ["not:xy_factory_floor", cond], "flag": "xy_factory_floor",
                  "cast": [{"person": "Team Flare Grunt", "lines": ["Team Flare Grunt: Can't that idiot outside even handle guard duty?",
                                                                    "%s: That red suit means you're with Team Flare, right? Did you take a part-time job to pay for it?" % who,
                                                                    "Team Flare Grunt: How dare you mock Team Flare! Mightyena, get them!"]},
                           {"sheet": sheet, "from": [13, 32], "to": "player",
                            "lines": ["%s: Leave this to me! You go on ahead!" % who]}]}
                 for cond, sheet, who in _RIVALS]
F_ADMIN = {"flag": "xy_factory_admin_battled", "battle": {   # (X's trainer 304)
    "name": "Team Flare Admin", "class": "FLARE_ADMIN", "sprite": "g5_flare_admin_f.png", "team": [559, 229], "levels": [37, 38],
    "rewards": {"balls": 4}, "is_boss_battle": True,
    "dialogue": {"player_won": ["Team Flare Admin: Oh my, oh my?"], "player_lost": ["Team Flare Admin: Getting a little desperate, are we?"]}},
    "lines": ["Team Flare Admin: Well, what do we have here? An intruder?",
              "President: You! Please! Help me!",
              "Team Flare Admin: My oh my. Getting desperate, Mr. Company President? I'll just extinguish your little glimmer of hope."],
    "done": ["Team Flare Admin: How embarrassing..."]}
FACTORY_PRESIDENT = room(312, {
    0: {"text": "Team Flare Admin", "action": "EVENT", "event": F_ADMIN, "condition": ["not:xy_factory_admin_battled"]},
    3: {"text": "Celosia", "action": "EVENT", "event": "xy_factory_bosses",   # (story_events.py: your rival beside you)
        "condition": ["xy_factory_admin_battled", "not:pokeball_factory_cleared"]},
    4: _say("Bryony", "Bryony: When we fight together, our odds of victory increase exponentially.",
            condition=["not:pokeball_factory_cleared"]),
    1: [_say("President", "President: I'll never forgive any group that takes all the Poke Balls for itself! Help!",
             condition=["not:pokeball_factory_cleared"]),
        {"text": "President", "action": "EVENT", "event": "xy_factory_gift",
         "condition": ["pokeball_factory_cleared", "not:xy_factory_gift_got"]},
        _say("President", "President: Without Poke Balls, people can't make friends with Pokemon. What were they planning?",
             condition=["xy_factory_gift_got"])],
    2: _rival("Rival", "{rival_name}: They stole Poke Balls... and the trouble at the Power Plant was them too. Pokemon and electricity... what are they after?",
              condition=["pokeball_factory_cleared"])},
    {}, links={310: ("v", "ROOM:floor")})
FACTORY_FLOOR = _room_trainers(_open(room(310, {
    0: _say("Team Flare Grunt", "Team Flare Grunt: I love battles that just don't quit!", condition=["not:pokeball_factory_cleared"]),
    12: [_say("Worker", "So sorry, but we're not offering tours right now.", condition=["not:pokeball_factory_cleared"]),
         _say("Worker", "Everything's finally back to normal! Throw a Poke Ball at a Pokemon you want to travel with, OK?",
              condition=["pokeball_factory_cleared"])],
    5: _ball("Poke Ball in the far northwest", "QUICK_BALL", "xy_ball_factory_1", name="a Quick Ball"),
    6: _ball("Poke Ball by the second belt", "TIMER_BALL", "xy_ball_factory_2", name="a Timer Ball"),
    7: _ball("Poke Ball east of the middle stairs", "METAL_COAT", "xy_ball_factory_3", name="a Metal Coat")},
    {7: ["It's the conveyor switch. The direction of the conveyor has been reversed!"]},
    links={311: ("^", "ROOM:office"), 312: ("e", "ROOM:president")}, scenes=FACTORY_RIVAL), [(26, 4), (27, 4)]),
    310, {8: ("Team Flare Grunt (west belt)", 3), 9: ("Team Flare Grunt (middle belt)", 3),
          10: ("Team Flare Grunt (north office)", 3), 11: ("Team Flare Grunt (northeast)", 3)})
# (X's belts carry you, and a switch turns them round to reach the stairs up to the president's office; walked on foot
#  here, the two tiles to the office door opened)
POKEBALL_FACTORY = route(
    309, {0: _say("Team Flare Grunt", "Team Flare Grunt: Adults are talking inside. Scram, kid! Shoo! Shoo!",
                  condition=["not:xy_factory_in"], _look="sheet:kx_flare_m.png"),
          5: _ball("Poke Ball in the eastern hedge maze", "MAX_REVIVE", "xy_ball_factory_4", name="a Max Revive"),
          6: _ball("Poke Ball in the western hedge maze", "MAX_ETHER", "xy_ball_factory_5", name="a Max Ether")},
    {},
    exits={"v": ("LAVERRE_CITY", [(x, 79) for x in range(63, 68)])},
    scenes=FACTORY_DOOR + [FACTORY_AFTER],
    barred=[{"tiles": [[64, 35], [66, 35]], "look": "unseen", "until": {"flag_condition": "xy_factory_in"},
             "lines": ["Team Flare Grunt: Adults are talking inside. Scram, kid!"]}],
    rooms={"floor": FACTORY_FLOOR,
           "office": room(311, {4: {"text": "Worker", "action": "EVENT", "event": {
                                    "lines": ["Don't push yourself or your Pokemon too hard. Take a nice rest for a while."], "heal": True}},
                                0: _say("Scientist", "You're not wearing a red suit! Then - beat Team Flare! Change the conveyor's direction with the switch!"),
                                1: _say("Scientist", "We automated the factory to lighten the Pokemon's load... so there were fewer people to stop them."),
                                2: _say("Woman", "If every Poke Ball is stolen, just one might cost $1,000,000!"),
                                3: _say("Fletchling", "Chirp, chirp.")},
                          {}, links={310: ("v", "ROOM:floor")}),
           "president": FACTORY_PRESIDENT},
    inside={"64,34": "floor"})
POKEBALL_FACTORY["art"][34] = POKEBALL_FACTORY["art"][34][:64] + "D" + POKEBALL_FACTORY["art"][34][65:]

# ----------------------------------------------------------------------------------------------------------- Route 15
# Zone 275 (Brun Way): from Laverre's gate (west) east to the Lost Hotel's north door and Dendemille's gate (31); Route 16
# opens off its south edge (276). Lysandre's Holo Clip on the second bridge.
ROUTE_15 = route(
    275, {9: {"text": "Berry tree", "action": "EVENT", "no_tag": True, "_look": "sheet:obj_berry_ripe.png",   # (gap G6, 12-14:
              "event": {"lines": ["There's a Leppa Berry at the foot of the tree!", "You picked up the Leppa Berry."],   # X's tree,
                        "gift_item": {"LEPPA_BERRY": 1}, "flag": "xy_r15_berry", "daily": 7,             # regrowing in 7 days)
                        "done": ["There are no Berries at the foot of the tree.", "More should fall in a few days."]}},
          0: _ball("Poke Ball at the stream's north end", "PP_UP", "xy_ball_r15_1", name="a PP Up"),
          1: _ball("Poke Ball behind the cracked wall", "MACHO_BRACE", "xy_ball_r15_2", name="a Macho Brace"),
          2: _ball("Poke Ball north of the sisters", "PROTEIN", "xy_ball_r15_3", name="a Protein"),
          3: _ball("Poke Ball by the waterfall", "STONE_PLATE", "xy_ball_r15_4", name="the Stone Plate"),
          4: _ball("Poke Ball past the stepping stones", "FULL_HEAL", "xy_ball_r15_5", name="a Full Heal"),
          5: _ball("Poke Ball southwest of the second bridge", "TM094", "xy_ball_r15_6", name="TM094 (Dark Pulse)"),
          6: _ball("Poke Ball at the western bend", "NET_BALL", "xy_ball_r15_7", name="a Net Ball"),
          7: _ball("Poke Ball near the Laverre gate", "REVIVE", "xy_ball_r15_8", name="a Revive"),
          8: _ball("Poke Ball west of the first bridge", "DIRE_HIT", "xy_ball_r15_9", name="a Dire Hit")},
    {1: ["ROUTE 15", "Brun Way"], 2: ["TRAINER TIPS", "Grass-type Pokemon are unaffected by powder and spore moves!"]},
    edges={276: "KALOS_ROUTE_16"},
    exits={"<": ("LAVERRE_CITY", [(1, y) for y in range(7, 10)]), "e": ("LOST_HOTEL", [(105, y) for y in range(35, 38)]),
           ">": ("DENDEMILLE_GATE_WEST", [(108, y) for y in range(59, 62)])},
    trainers={10: ("Fairy Tale Girl Mahalyn", 3), 11: ("Hex Maniac Luna", 3), 12: ("Hex Maniac Carrie", 3),
              13: ("Pokemon Ranger Pedro", 3), 14: ("Pokemon Ranger Silas", 3), 15: ("Pokemon Ranger Keith", 3),
              16: ("Pokemon Ranger Dean", 3), 17: ("Mysterious Sisters Rune & Rime", 3)},
    scenes=[{"trigger": {"zone": [86, 39, 86, 44]}, "condition": ["not:xy_r15_clip"], "flag": "xy_r15_clip", "cast": [],
             "call": ["(Your Holo Caster chimes: a Holo Clip from Lysandre!)",
                      "Lysandre: Do all Pokemon - and all people - have the same potential? I wonder...",
                      "Lysandre: If not, then perhaps some should be chosen to carry the future."]}])
# (X's 9, the Berry tree, and 19-21 - cracked walls, X's model "kudakikabe": the Protein and the Macho Brace lie behind
#  them, Bulbapedia - and its waterfall: gap G6, 12-14, the G6 block at the top)

# ---------------------------------------------------------------------------------------------------------- Lost Hotel
# Zone 349: the north half from Route 15 (the boss of the skaters, the Punk Couple) and the south half from Route 16,
# which don't meet in X - a map in two parts.
LOST_HOTEL = route(
    349, {1: _say("Punk Guy", "Dude, kid... what's up with your crazy style? It's, like, out of this world! Go on - meet the boss."),
          0: _say("Punk Girl", "Go on with you. But don't say nothin' rude. He is the boss, y'know."),
          2: [{"text": "Boss", "action": "EVENT", "condition": ["not:xy_cosmic_flip"], "event": {
                  "lines": ["Boss: You've done well to come to me. I am the boss here. Call me Boss.",
                            "Boss: I've waited many years for one born to skate beautifully. You are the one!",
                            "{player_name} was taught the cosmic flip trick!",
                            "Boss: Off a ledge, in the middle of a drift-and-dash. Whenever you use it, I am right there with you in spirit."],
                  "flag": "xy_cosmic_flip"}},
              _say("Boss", "Boss: If you can land the cosmic flip, I'll have no regrets left in life.", condition=["xy_cosmic_flip"])],
          16: _say("Roller Skater", "I came because I heard there was a great Roller Skater here... You met the Twirling Whirlwind?! So jealous!"),
          15: _say("Roller Skater", "They say he once captivated all of Lumiose, dashing through her streets..."),
          17: _gift("Roller Skater", ["It's not for skating, but I've got a trick to teach ya. Try this move, would ya?"], "TM043",
                    "xy_tm_fling", ["Throw your item at a foe - or a Berry to a friend in a Double Battle!"]),
          10: _ball("Poke Ball in the north-central room", "TM030", "xy_ball_hotel_1", name="TM030 (Snarl)"),
          11: _ball("Poke Ball east of the boss", "TWISTED_SPOON", "xy_ball_hotel_2", name="a Twisted Spoon"),
          12: _ball("Poke Ball south of the Punk Girl", "SMOKE_BALL", "xy_ball_hotel_3", name="a Smoke Ball"),
          13: _ball("Poke Ball south of the Punk Girl", "PROTECTOR", "xy_ball_hotel_4", name="a Protector"),
          14: _ball("Poke Ball north of the Punk Guy", "DREAD_PLATE", "xy_ball_hotel_5", name="the Dread Plate")},
    {},
    exits={">": ("KALOS_ROUTE_15", [(38, y) for y in range(2, 5)]), "e": ("KALOS_ROUTE_16", [(35, y) for y in range(37, 40)])},
    trainers={18: ("Punk Guy Sid", 3), 19: ("Punk Guy Jacques", 3), 20: ("Punk Guy Slater", 3), 21: ("Punk Couple Zoya & Asa", 3),
              23: ("Punk Girl Jeanne", 3), 24: ("Punk Girl Cecile", 3)},
    split=True)
# (X's 3-9 are the shaking trash cans - Trubbish, Garbodor, Rotom on Tuesdays: not built yet; its five signs are shared
#  scripts not read)

# ----------------------------------------------------------------------------------------------------------- Route 16
# Zone 276 (Melancolie Path): from Route 15's south edge west to Lumiose's gate (X's warp to zone 74), the Lost Hotel's
# south door, and the Fishing Shack (277: the Super Rod).
ROUTE_16 = route(
    276, {6: _ball("Poke Ball in the northwest", "DIVE_BALL", "xy_ball_r16_1", name="a Dive Ball"),
          7: _ball("Poke Ball southeast of the shack", "FIST_PLATE", "xy_ball_r16_2", name="the Fist Plate"),
          8: _ball("Poke Ball southeast of the Berry tree", "MAX_POTION", "xy_ball_r16_3", name="a Max Potion"),
          9: _ball("Poke Ball northwest of the hotel ruins", "RARE_CANDY", "xy_ball_r16_4", name="a Rare Candy")},
    {1: ["ROUTE 16", "Melancolie Path"],
     2: ["ADVANCED TIPS", "With the Keen Eye Ability, a Pokemon's accuracy can't be lowered - and it ignores the foe's evasiveness!"],
     3: ["THE FISHING SHACK", "A life of fishing is a happy life."]},
    edges={275: "KALOS_ROUTE_15"},
    exits={"<": ("LUMIOSE_GATE_R16", [(1, y) for y in range(48, 51)]), "e": ("LOST_HOTEL", [(94, y) for y in range(1, 4)])},
    trainers={14: ("Fairy Tale Girl Alice", 3), 15: ("Fisherman Finn", 3), 16: ("Fisherman Seward", 3), 17: ("Fisherman Wade", 3),
              18: ("Hex Maniac Osanna", 3), 19: ("Pokemon Ranger Bjorn", 3), 20: ("Pokemon Ranger Lee", 3),
              21: ("Roller Skater Olle", 3), 22: ("Roller Skater Jet", 3), 23: ("Mysterious Sisters Achlys & Eos", 3)},
    rooms={"shack": room(277, {0: _gift("Fisherman", ["Hey there, travellin' Trainer! You look like someone who'd like to fish up underwater Pokemon.",
                                                      "I just so happen to have a spare rod. One Super Rod, comin' right at ya!"],
                                        "SUPER_ROD", "xy_super_rod", ["Go on out there and give it a try!"]),
                               1: _say("The General", "Ever heard of consecutive fishing? Reel one in again and again without a miss!",
                                       "They call me the General - my best is seven in a row. Nobody's beaten it yet!")},
                         {})},
    inside={"24,42": "shack"})
ROUTE_16["art"][42] = ROUTE_16["art"][42][:24] + "D" + ROUTE_16["art"][42][25:]
# (X's 12 and 13 are Sky Trainers' spots - Clara, Gavin: no Sky Battles yet; 0-2 Cut trees, 3-5 Strength boulders, 10 a
#  Berry tree, 11 a post-game Mega Stone: none on Kalos's maps yet)

# ------------------------------------------------------------------------------------------------- Dendemille Town
# Zone 29: the windmill town; 31 the gate from Route 15 (west), 32 the gate to Route 17 (east: batch 9, the Mamoswine
# ride), 33 the Pokemon Center, 34 the Move Reminder and Deleter, 35 the Mountain Pokedex judge, 36 TM42's house, 37 the
# Gourgeist boy. Frost Cavern is up the path north (X's warp at its top, past the crop: the path's dead end).
DENDEMILLE_GATE_WEST = gate(
    31, {0: _say("Clerk", "Keep on truckin', young adventurer."),
         1: _say("Woman", "What's nice about windmills is they can be turned by a breeze - or, in a pinch, by people or Pokemon."),
         2: [_say("Woman", "I hear your future is secure if you join Team Flare.", condition=["not:pokeball_factory_cleared"]),
             _say("Woman", "So Team Flare were just taking everything from everybody to spread around themselves.",
                  condition=["pokeball_factory_cleared"])]},
    {"<": ("KALOS_ROUTE_15", [(0, y) for y in range(4, 7)]), ">": ("DENDEMILLE_TOWN", [(15, y) for y in range(4, 7)])})
DENDEMILLE_GATE_EAST = gate(
    32, {0: _say("Hiker", "Without our friendly Mamoswine, you won't get over Route 17. But it seems distracted by something in Frost Cavern..."),
         1: _say("Pokemon Breeder", "How do you think we can repay our Mamoswine for all they do for us?"),
         2: _say("Clerk", "Tomorrow comes to you even if you do nothing. Everything else, you have to go out and get!")},
    {"<": ("DENDEMILLE_TOWN", [(0, y) for y in range(4, 7)])})
# (its east door, onto Route 17, opens with batch 9: the Mamoswine ride)
SYCAMORE_DEND = [{"trigger": {"zone": [15, 30, 15, 34]}, "condition": ["not:xy_dendemille_sycamore", ver],
                  "flag": "xy_dendemille_sycamore",
                  "cast": [{"sheet": "kx_sycamore.png", "from": [8, 34], "to": "player", "stay": True,
                            "lines": ["Sycamore: Why hello, {player_name}! How's your journey going?",
                                      "Dexio: Um... Professor...",
                                      "Sycamore: Come now, Dexio. Do you remember the Pokemon Lysandre mentioned in that cafe?",
                                      "Sycamore: Kalos's Legendary Pokemon is called... %s!" % legend,
                                      "Sycamore: Those who saw it were so overwhelmed that all they could say was it looked like the letter %s." % letter,
                                      "Sycamore: %s" % power,
                                      "Sycamore: When it loses all its vitality, it sleeps in a secret place. The writings are a thousand years old...",
                                      "Sycamore: Ah ha ha! It would be a thrill if you found it! But your journey is yours and your Pokemon's - enjoy it!"],
                            "leave": [3, 32]},
                           {"sheet": "kx_dexio.png", "from": [10, 34], "to": "player", "leave": [3, 32]},
                           {"sheet": "kx_trevor.png", "from": [9, 34], "to": "player",
                            "lines": ["Trevor: Is the Professor gone already? I wanted him to see my Pokedex in person...",
                                      "Trevor: Anyway, I'm off to look for Pokemon in Frost Cavern, up north of town!"],
                            "leave": [3, 2]}]}
                 for ver, legend, letter, power in (
                     ("world:kalos_story:version_x", "Xerneas", "X",
                      "Apparently it can give life energy to plants and Pokemon, filling them with vitality again."),
                     ("world:kalos_story:version_y", "Yveltal", "Y",
                      "Apparently it absorbs energy. At the end of its thousand-year life, it steals the spirits of everything around it."))]
DENDEMILLE = town(
    29, {0: _say("Schoolboy", "Mamoswine is amazing! It lived ten thousand years frozen in ice!"),
         7: _say("Hex Maniac", "Something about the word \"lost\" always piques my interest."),
         8: _say("Roller Skater", "Windmills turn just like the wheel of destiny! Rotation Battles are like windmills... I mean destiny!"),
         6: {"text": "Hex Maniac", "action": "SHOP", "stock": ["MOOMOO_MILK"]},   # (her Moomoo Milk, sold: 12-01)
         1: _say("Fisherman", "Frost Cavern's water flows in here, and the swimming Pokemon look so comfortable."),
         9: _say("Woman", "When I'm working in the fields and plowing the soil, I feel like part of nature."),
         4: _ball("Poke Ball at the south of the field", "BIG_ROOT", "xy_ball_dendemille_1", name="a Big Root")},
    {1: ["DENDEMILLE TOWN", "A town where fluff dances on the wind."],
     2: ["TRAINER TIPS", "Two Pokemon of the same species aren't always the same strength. One raised by a Trainer will be stronger than one from the wild!"]},
    {31: ("gate", None, "DENDEMILLE_GATE_WEST"), 32: ("gate", None, "DENDEMILLE_GATE_EAST"), 33: ("center", "center"),
     34: ("house", "house_moves"), 35: ("house", "house_dex"), 36: ("house", "house_facade"), 37: ("house", "house_gourgeist")},
    rooms={
        "center": room(33, {3: {"text": "Nurse", "action": "HEAL"}, 9: {"text": "Shop", "action": "SHOP"},
                            1: _say("Mr. Bonding", "Mr. Bonding: Hello once more!"),
                            2: _gift("Hex Maniac", ["You there! Use this Sitrus Berry on your Pokemon, won't you?"], "SITRUS_BERRY",
                                     "xy_dendemille_sitrus", ["A Delibird gave it to me - to save someone who might be stranded in the mountains."]),
                            0: _say("Artist", "Something nasty is afoot in Frost Cavern... It could be true, right?")}, {}),
        "house_moves": room(34, {1: {"text": "Move Reminder", "action": "EVENT", "event": {"lines": [], "quips": "move_reminder"}},
                                 2: {"text": "Move Deleter", "action": "EVENT", "event": {"lines": [], "quips": "move_deleter"}},
                                 0: _say("Preschooler", "Pokemon are amazing! They learn and forget moves right away!")}, {}),
        "house_dex": room(35, {1: _say("Monsieur", "Hoo ha! You have a Pokedex! The Mountain Kalos Pokedex is the finest of the three.",
                                       "Fill it, and you'll have seen the best of Kalos!"),
                               0: _say("Schoolboy", "Bad guys always say \"we'll take over the world\"... but looking after everybody sounds really hard."),
                               2: _say("Litleo", "Frrrahf.")}, {}),
        "house_facade": room(36, {0: _gift("Youngster", ["Even when it's cold, I wear shorts! But that's not a facade! This is Facade!"],
                                           "TM025", "xy_tm_facade",
                                           ["Facade doubles in power if the user is poisoned, paralysed or burned!"]),
                                  1: _say("Ace Trainer", "TMs make your Pokemon strong! Do you have the TM for a move I name? Show me one sometime!")}, {}),
        "house_gourgeist": room(37, {0: _say("Preschooler", "No one will believe that I saw a huge Gourgeist!"),
                                     2: _say("Poke Fan", "Poke Balls are so cool! Even huge Pokemon fit inside!"),
                                     1: _say("Pokemon Breeder", "Some people like big Pokemon, some like 'em small. Size is personal preference!")}, {}),
    },
    scenes=SYCAMORE_DEND,
)
DENDEMILLE = _open(DENDEMILLE, [(x, 1) for x in range(2, 5)], "^")
DENDEMILLE["exits"]["^"] = "FROST_CAVERN"

# ------------------------------------------------------------------------------------------------------ Frost Cavern
# 313 the snowy way up from Dendemille (the Mamoswine and its Trainer, Trevor); 314 1F (two parts: the way in, and Neil's
# side joined only through 2F), 315 2F (the ice), 316 3F (Team Flare and the Abomasnow, Mable), 317 the Ice Rock's room.
FC_OUTSIDE = {"trigger": {"zone": [73, 59, 75, 59]}, "condition": ["not:xy_fc_mamoswine"], "flag": "xy_fc_mamoswine",
              "cast": [{"person": "Mamoswine's Trainer",
                        "lines": ["Trainer: Is something wrong in Frost Cavern, Mamoswine?", "Mamoswine: Swi swi...",
                                  "Trainer: This Mamoswine usually loves giving people rides on Route 17, but it's too worried about something in there.",
                                  "Trevor: My name is Trevor. I'm studying where Pokemon live in Kalos for Professor Sycamore.",
                                  "Trainer: So that's why you've come all the way out here. Be careful.",
                                  "Trevor: I will. {player_name}, I'm going to get ready for my expedition!"]}]}
FC_3F_SCENE = {"trigger": {"zone": [15, 15, 17, 15]}, "condition": ["not:xy_fc_trevor"], "flag": "xy_fc_trevor",
               "cast": [{"sheet": "kx_trevor.png", "from": [15, 20], "to": "player", "stay": True,
                         "lines": ["Trevor: It's really cold in here, isn't it, {player_name}? ...Is something going on up ahead?",
                                   "Mable: This Abomasnow is a fine specimen! The angrier it gets, the harder its Snow Warning makes it snow.",
                                   "Trevor: Hey! You Poke Ball thieves! What are you doing here?!",
                                   "Mable: Catching Pokemon. Why else would we have taken all those Poke Balls? It's full of energy!",
                                   "Mable: Whoever has the most Pokemon and the most energy comes out on top - so only Team Flare survives!",
                                   "Trevor: {player_name}... These people have a few screws loose.",
                                   "Mable: You two - hurry up and send these kids packing!"]}]}
FC_GRUNTS = {"flag": "xy_fc_grunts_battled", "battle": {   # (X's trainer 317: its two Grunts' Golbat and Manectric)
    "name": "Team Flare Grunt", "class": "TEAM_FLARE", "sprite": "flare_grunt.png", "team": [42], "levels": [42], "rewards": {"balls": 3},
    "battle_options": {"double": True,
                       "partner": {"name": "Pokemon Trainer Trevor", "class": "PKMN_TRAINER", "sprite": "trevor.png", "team": [26, 142, 670],
                                   "levels": [43, 43, 43]},
                       "second_trainer": {"name": "Team Flare Grunt", "class": "TEAM_FLARE", "sprite": "flare_grunt.png",
                                          "team": [310], "levels": [42]}},
    "dialogue": {"player_won": ["Team Flare Grunt: I may have lost... but isn't this winter wonderland beautiful?"],
                 "player_lost": ["Team Flare Grunt: Let's go! Team Flare!"]}},
    "lines": ["Team Flare Grunt: Let's go! Team Flare! This is the trademark pose of Team Flare!",
              "Trevor: Yikes! Um... I'll fight with you, {player_name}!"],
    "done": ["Team Flare Grunt: You'd better chill it with the questions, kid."]}
FC_MABLE = {"flag": "frost_cavern_cleared", "battle": {   # (X's trainer 346)
    "name": "Team Flare Mable", "class": "FLARE_ADMIN", "sprite": "mable.png", "team": [229], "levels": [48],
    "movesets": {"229": ["EMBARGO", "FOUL-PLAY", "FIRE-FANG", "FEINT-ATTACK"]}, "rewards": {"balls": 6}, "is_boss_battle": True,
    "dialogue": {"player_won": ["Mable: Hrmph! I've no patience for losing. Let's get out of here!"],
                 "player_lost": ["Mable: There's plenty of energy inside you too, I see."]}},
    "lines": ["Mable: Hmm... You're more powerful than you look. I wonder how much energy there is inside you."],
    "done": ["Trevor: We protected Abomasnow by pitching in. I'm the reserved type... but it's important to be bold when it counts."]}
FC_3F = _room_trainers(_pads(room(316, {
    0: {"text": "Team Flare Grunt", "action": "EVENT", "event": FC_GRUNTS, "condition": ["xy_fc_trevor", "not:xy_fc_grunts_battled"]},
    1: _say("Team Flare Grunt", "Team Flare Grunt: Right away, ma'am!", condition=["not:xy_fc_grunts_battled"]),
    7: {"text": "Mable", "action": "EVENT", "event": FC_MABLE, "condition": ["xy_fc_grunts_battled", "not:frost_cavern_cleared"]},
    6: [_say("Abomasnow", "Abomasnow: Snowww... (It's agitated. The blizzard outside is its doing.)", condition=["not:frost_cavern_cleared"]),
        _gift("Abomasnow", ["Abomasnow: Snooowww! ...It looks like Abomasnow wants to give you something."], "ABOMASITE", "xy_abomasite",
              ["Abomasnow: Snowww! (It's calm now. Mamoswine won't have to worry any more.)"], condition=["frost_cavern_cleared"])],
    2: _say("Trevor", "Trevor: Doesn't battling Team Flare scare you, {player_name}? I'll admit it scares me...",
            condition=["xy_fc_trevor", "not:frost_cavern_cleared"]),
    3: _ball("Poke Ball west of the Black Belt", "ETHER", "xy_ball_fc_1", name="an Ether"),
    4: _ball("Poke Ball in the second dead end", "ZINC", "xy_ball_fc_2", name="a Zinc")},
    {}, scenes=[FC_3F_SCENE]), 316, {315: "2f"}),
    316, {8: ("Battle Girl Gabrielle", 3), 9: ("Hiker Brent", 3), 10: ("Black Belt Kenji", 3)})
FROST_CAVERN = route(
    313, {7: [_say("Mamoswine's Trainer", "Mamoswine seems worried about something over in Frost Cavern...",
                   condition=["not:frost_cavern_cleared"]),
              _say("Mamoswine's Trainer", "Mamoswine's back to its old self! It'll be giving rides on Route 17 again soon.",
                   condition=["frost_cavern_cleared"])],
          4: _say("Mamoswine", "Mamoswine: Swi swi..."),
          1: _say("Trevor", "Trevor: I'm getting ready for my expedition into Frost Cavern!",
                  condition=["xy_fc_mamoswine", "not:xy_fc_trevor"]),
          2: _ball("Poke Ball by the bridge", "HEART_SCALE", "xy_ball_fc_3", name="a Heart Scale"),
          3: _ball("Poke Ball at the river's east end", "TM150", "xy_ball_fc_4", name="TM150 (Stone Edge)")},
    {4: ["FROST CAVERN AHEAD"]},
    exits={"v": ("DENDEMILLE_TOWN", [(x, 83) for x in range(58, 61)])},
    trainers={8: ("Artist Salvador", 3), 9: ("Hiker Ross", 3)},
    scenes=[FC_OUTSIDE],
    rooms={"1f": _room_trainers(_pads(room(314, {
               0: {"text": "Ace Trainer", "action": "EVENT", "event": {
                   "lines": ["Let's make a bivouac, so we can rest and restore our Pokemon's health!"], "heal": True}},
               1: _ball("Poke Ball south of the Ace Trainer", "HYPER_POTION", "xy_ball_fc_5", name="a Hyper Potion")}, {}),
               314, {315: "2f"}), 314, {2: ("Hiker Alain", 3), 3: ("Ace Trainer Neil", 3), 4: ("Ace Trainer Cordelia", 3)}),
           "2f": _room_trainers(_pads(room(315, {
               0: _ball("Poke Ball south of the Battle Girl", "MAX_REPEL", "xy_ball_fc_6", name="a Max Repel"),
               1: _ball("Poke Ball on the river's south edge", "NEVER_MELT_ICE", "xy_ball_fc_7", name="a Never-Melt Ice"),
               2: _ball("Poke Ball north of the Hiker", "ICE_HEAL", "xy_ball_fc_8", name="an Ice Heal"),
               3: _ball("Poke Ball in the southeast chamber", "TM284", "xy_ball_fc_9", name="TM284 (Frost Breath)")}, {}),
               315, {314: "1f", 316: "3f", 317: "ice_room"}),
               315, {4: ("Battle Girl Kinsey", 3), 5: ("Hiker Delmon", 3), 6: ("Black Belt Alonzo", 3), 8: ("Brains & Brawn Eoin & Wolf", 3)}),
           "3f": FC_3F,
           "ice_room": _pads(room(317, {0: _ball("Poke Ball by the Ice Rock", "ICY_ROCK", "xy_ball_fc_10", name="an Icy Rock")},
                                  {1: ["It's a rock covered with ice. Touching it could make you freeze."]}), 317, {315: "2f"})},
    inside={"58,1": "1f"})
FROST_CAVERN["art"][1] = FROST_CAVERN["art"][1][:58] + "D" + FROST_CAVERN["art"][1][59:]
_open(FROST_CAVERN, [(x, y) for x in range(73, 76) for y in range(60, 67)], "|")   # (X's bridge over the river: its deck
#  ("|", the live walk's deck height), walked; the walk grid keeps the river under it)
_cave_floors(FROST_CAVERN, "FROST_CAVERN", ["1f", "2f", "3f", "ice_room"])
for _rm in (FROST_CAVERN, FROST_CAVERN["rooms"]["1f"], FROST_CAVERN["rooms"]["ice_room"], POKEBALL_FACTORY["rooms"]["floor"]):
    # (X fills these zones' unused parts with its tall-grass code where no floor is drawn: shut, as batch 6's)
    _rm["art"] = [r.replace('"', "c") for r in _rm["art"]]
# (X's ice slides you across its floors to the next rock: walked here. Its 5 / 6 are Sky Trainers' spots (no Sky Battles
#  yet), 0 a hiker on the bridge; 3F's 5 a post-game Mega Stone)

MAPS.update({"KALOS_ROUTE_14": ROUTE_14, "LAVERRE_CITY": LAVERRE, "POKEBALL_FACTORY": POKEBALL_FACTORY,
             "KALOS_ROUTE_15": ROUTE_15, "LOST_HOTEL": LOST_HOTEL, "KALOS_ROUTE_16": ROUTE_16,
             "DENDEMILLE_GATE_WEST": DENDEMILLE_GATE_WEST, "DENDEMILLE_TOWN": DENDEMILLE,
             "DENDEMILLE_GATE_EAST": DENDEMILLE_GATE_EAST, "FROST_CAVERN": FROST_CAVERN})

# ====================================================================================================== batch 9 (11-30)
# Route 17 (Mamoswine Road), Anistar City (the sundial, Sina's Repeat Balls, the legend's tale, your rival before the Gym,
# Olympia's sphere-maze Gym) and Lysandre's broadcast. X's grids, people, doors and trainers; the order of events from
# Bulbapedia's X and Y walkthrough Part 10, X's own lines in our words. Built ahead of batch 7 too (see batch 8's notes).
OUTSIDE.update({213: 211, 214: 211, 215: 211, 216: 211, 218: 211, 219: 211, 220: 211, 221: 211, 356: 211})
_DGE = DENDEMILLE_GATE_EAST   # (batch 8's gate: its east door onto Route 17, once Mamoswine can carry you - after Frost Cavern)
_open(_DGE, [(15, y) for y in range(4, 7)], ">")
_DGE["exits"][">"] = "KALOS_ROUTE_17"
_DGE["barred"] = [{"tiles": [[14, 4], [14, 5], [14, 6]], "until": {"flag_condition": "frost_cavern_cleared"},
                   "lines": ["The snow on Route 17 is too deep to walk through. Only a Mamoswine can get across..."]}]

# ----------------------------------------------------------------------------------------------------------- Route 17
# Zone 278 (Mamoswine Road): deep snow all year (X's 0x25 tiles: the rough-terrain table's Pokemon live in it), walked on
# foot here (X rides Mamoswine through it, as Route 9's Rhyhorn - not built). Your rival's Holo Clip near Anistar's gate.
ROUTE_17 = route(
    278, {15: [_say("Mamoswine's Trainer", "Ahoy there! Mamoswine came back after you went off to Frost Cavern. Did something happen?",
                    "They were using Abomasnow as an energy source? Our Mamoswine and that Abomasnow are old friends, you see.",
                    "Trainer, ride Mamoswine to the other side! Deep snow and rocks are nothing against its strength!",
                    condition=["frost_cavern_cleared"])],
          16: _say("Ace Trainer", "On the back of a Mamoswine, you can smash any rocks in your way!"),
          13: _say("Mamoswine", "Mamoswine: Swiii! (It looks eager to plow through the snow.)"),
          10: _ball("Poke Ball on the southwest path", "CALCIUM", "xy_ball_r17_1", name="a Calcium"),
          11: _ball("Poke Ball on the northern path", "ICICLE_PLATE", "xy_ball_r17_2", name="the Icicle Plate"),
          12: _ball("Poke Ball north of the Anistar gate", "RARE_CANDY", "xy_ball_r17_3", name="a Rare Candy")},
    {4: ["ROUTE 17", "Mamoswine Road"], 5: ["TRAINER TIPS", "Some Pokemon may evolve if they gain a level while it's raining."]},
    exits={"<": ("DENDEMILLE_GATE_EAST", [(47, y) for y in range(53, 56)]), ">": ("ANISTAR_GATE_WEST", [(145, y) for y in range(93, 96)])},
    scenes=[{"trigger": {"zone": [127, 92, 127, 96]}, "condition": ["not:xy_r17_clip"], "flag": "xy_r17_clip", "cast": [],
             "call": ["(Your Holo Caster chimes: a Holo Clip from {rival_name}!)",
                      "{rival_name}: You're nearly at Anistar, aren't you? Meet me in front of the Gym - let's battle!"]}])
ROUTE_17["art"] = [r.replace('"', "c") for r in ROUTE_17["art"]]   # (X's filler round the route: the tall-grass code, no floor)
# (X's 0-9 are the snow-covered rocks Mamoswine smashes and 14 a Sky Trainer's spot (Anila: no Sky Battles yet))

# ------------------------------------------------------------------------------------------------------ Anistar City
# Zone 211: the city on the cliffs; 212 the gate from Route 17 (a place), 213 the gate to Route 18 (its road torn up by
# Durant: batch 11), 214 the Pokemon Center, 215 Olympia's Gym, 216 the cafe, 218 the boutique, 219 the Hidden Power
# house, 220 the legend's storyteller, 221 the lonely old man, 356 the sundial's plaza (two doors).
ANISTAR_GATE_WEST = gate(
    212, {1: _say("Clerk", "Greetings. This is the gate to Route 17."),
          0: _say("Battle Girl", "No matter how far science goes, we may never understand everything that happened in the past."),
          2: _say("Hex Maniac", "Sunflora by Anistar's sundial... a Pokemon that follows the sun, by a dial that tells time by it. Sweet.")},
    {"<": ("KALOS_ROUTE_17", [(0, y) for y in range(4, 7)]), ">": ("ANISTAR_CITY", [(15, y) for y in range(4, 7)])})
SINA_ANISTAR = {"trigger": {"zone": [17, 41, 17, 45]}, "condition": ["not:xy_anistar_sina"], "flag": "xy_anistar_sina",
                "cast": [{"sheet": "kx_sina.png", "from": [21, 36], "to": "player", "stay": True,
                          "lines": ["Sina: You there! I came in place of Dexio to tell you something.",
                                    "Sina: Someone here in Anistar City knows about the Legendary Pokemon.",
                                    "Sina: Oh, I almost forgot - I brought you gifts! Repeat Balls make it easier to catch Pokemon you've caught before."],
                          "then": "event:xy_repeat_balls", "leave": [21, 36]}]}
RIVAL_ANISTAR = [{"trigger": {"zone": [53, 14, 58, 19]}, "condition": ["has_fairy_badge", "not:has_psychic_badge", "not:xy_anistar_rival_battled", cond],
                  "flag": "xy_anistar_rival",
                  "cast": [{"sheet": sheet, "from": [47, 6], "to": "player", "stay": True,
                            "lines": ["%s: {player_name}! I can't keep losing to someone who started out the same day as me!" % who,
                                      "%s: We said we'd be rivals, back in that cafe in Lumiose. Let's battle!" % who],
                            "then": "event:xy_anistar_rival"}]}
                 for cond, sheet, who in _RIVALS]
RIVAL_HEAL = [{"trigger": {"zone": [53, 14, 58, 19]}, "condition": ["xy_anistar_rival_battled", "not:xy_anistar_heal", cond],
               "flag": "xy_anistar_heal",
               "cast": [{"sheet": sheet, "from": [55, 18], "to": "player",
                         "lines": ["%s: My Pokemon are a lot stronger now, but you're still a step ahead. Here - let me heal your team." % who,
                                   "%s: You're good enough to beat the Gym Leader. Go for it!" % who],
                         "then": "event:xy_anistar_heal", "leave": [47, 6]}]}
              for cond, sheet, who in _RIVALS]
BROADCAST = [{"trigger": {"zone": [53, 13, 58, 19]}, "condition": ["has_psychic_badge", "not:xy_lysandre_broadcast", cond],
              "flag": "xy_lysandre_broadcast",
              "cast": [{"sheet": sheet, "from": [47, 6], "to": "player", "stay": True,
                        "lines": ["%s: I'm sure the Psychic Badge wasn't much trouble for you. Let's have a rematch!" % who,
                                  "(Every Holo Caster in town chimes at once: a broadcast to all of Kalos!)",
                                  "Lysandre: People of Kalos. I am Lysandre - the boss of Team Flare.",
                                  "Lysandre: The world's people and Pokemon grow ever more numerous, and its riches ever fewer.",
                                  "Lysandre: So we will use the ultimate weapon, and wipe the slate clean. Only Team Flare will be left.",
                                  "Lysandre: To everyone else... I am sorry. You will be gone.",
                                  "%s: What... was Lysandre saying? Eliminating everyone but Team Flare?!" % who,
                                  "%s: {player_name}! We first met him in Lumiose City... His cafe! Let's look for Team Flare's base there!" % who],
                        "leave": [5, 43]}]}
             for cond, sheet, who in _RIVALS]
_GYM9_PADS = {(17, 41): (17, 39), (17, 39): (17, 41), (34, 19): (45, 17), (45, 17): (34, 19), (50, 0): (42, 30),
              (42, 30): (50, 0), (48, 36): (37, 43), (37, 43): (48, 36)}


def _gym_trainer9(n, name, cls, sprite, team, levels, intro, won):
    """An Anistar Gym trainer (its flag counts toward the Gym, as Santalune's)."""
    b = {"name": name, "class": cls, "sprite": sprite, "team": team, "levels": levels, "rewards": {"balls": 2},
         "dialogue": {"player_won": [won]}}
    return {"text": name, "action": "EVENT", "event": {"lines": [intro], "battle": b,
                                                       "flag": "gym_trainer_ANISTAR_CITY_%d" % n, "done": [won]}}


ANISTAR_GYM = room(
    215, {6: [{"text": "Gym", "action": "GYM", "_look": "sheet:kx_olympia.png", "condition": ["not:has_psychic_badge"]},
              _say("Olympia", "Olympia: With your Pokemon. Countless stars light your way forth. You have no limits.",
                   condition=["has_psychic_badge"], _look="sheet:kx_olympia.png")],
          0: _say("Gym guide", "What do you know, future Champ! This place is a maze inside a ball - step on the panels to fly between its paths!"),
          1: _gym_trainer9(1, "Psychic Paschal", "PSYCHIC", "psychic_m.png", [103], [46], "Psychic Paschal: The stars foretold your coming...",
                           "Psychic Paschal: ...but not this."),
          4: _gym_trainer9(2, "Hex Maniac Melanie", "HEX_MANIAC", "hex_maniac.png", [282], [46],
                           "Hex Maniac Melanie: Lost in the maze? I'll help you get more lost!", "Hex Maniac Melanie: Ehehe... you found your way.")},
    {}, extra_people=[(26, 25, _gym_trainer9(3, "Psychic Harry", "PSYCHIC", "psychic_m.png", [308], [46],
                                             "Psychic Harry: Your path is written in the stars. It ends here!", "Psychic Harry: Misread...")),
                      (48, 33, _gym_trainer9(4, "Psychic Arthur", "PSYCHIC", "psychic_m.png", [579], [46],
                                             "Psychic Arthur: Olympia waits below. You'll go no farther!", "Psychic Arthur: Go on, then."))])
_open(ANISTAR_GYM, list(_GYM9_PADS), "1")
ANISTAR_GYM["links"] = {"%d,%d" % a: [0, b[0], b[1]] for a, b in _GYM9_PADS.items()}
# (X's Gym is a sphere of paths in space, walked on its rails, with warp panels between them from blue to green to pink;
#  here X's own path pieces, joined by four two-way panels from the entrance's ring to Olympia's pocket at the bottom.
#  Harry and Arthur stand on rail spots that land off the paths: moved onto the nearest piece of their own paths -
#  Arthur at (48, 33), beside the one-tile way down to Olympia's panel: at (49, 31) he stood across it, and nobody
#  got to Olympia, 11-30.)
ANISTAR = town(
    211, {10: {"text": "Memory Girl", "action": "EVENT", "event": {"lines": [], "memory": True}},   # (X's Memory Girl: ORAS's reading, 12-01)
          0: _say("Preschooler", "I hope I still have Pokemon when I grow up. Then I can trade with my kids!"),
          1: _say("Hiker", "Did you know there are moondials, too?"),
          2: _say("Hiker", "The tip of a sundial's shadow... In a mystery novel, there'd be something buried right there!"),
          3: _say("Black Belt", "If you just have Pokemon by your side, you'll be A-Inkay!"),
          4: _say("Black Belt", "Part of me wants to challenge the Gym, and part of me is scared of losing... so I never go in."),
          7: _say("Stylist", "Even if I lose something, my Luxray finds it! Pokemon are mysterious and amazing!"),
          8: _say("Stylist", "Those red suits would look dreadful on me, so I didn't join Team Flare."),
          12: _say("Hex Maniac", "I just want to give a big merci to a world filled with Pokemon."),
          5: _say("Team Flare Grunt", "Team Flare Grunt: Team Flare forever! This outfit adds pizzazz to espresso at Lysandre Cafe!",
                  condition=["xy_lysandre_broadcast"]),
          6: _say("Team Flare Grunt", "Team Flare Grunt: Know Magenta Plaza? By the Center at Prism Tower. Nothing beats the coffee at the cafe next to it.",
                  condition=["xy_lysandre_broadcast"])},
    {1: ["ANISTAR CITY", "The starry city marking the hours."],
     2: ["ANISTAR CITY POKEMON GYM", "Leader: Olympia", "The person who makes paths with starlight."],
     3: ["TRAINER TIPS", "Items you've used move to a place in the Bag where they're easy to reach!"]},
    {212: ("gate", None, "ANISTAR_GATE_WEST"), 213: ("gate", "gate_south"), 215: ("gym", "gym"), 214: ("center", "center"),
     216: ("house", "cafe"), 218: ("house", "boutique"), 219: ("house", "house_hp"), 220: ("house", "house_legend"),
     221: ("house", "house_lonely"), 356: ("house", "sundial")},
    rooms={
        "gym": ANISTAR_GYM,
        "gate_south": room(213, {0: _say("Clerk", "Greetings. This is the gate to Route 18."),
                                 1: _say("Worker", "Stop! The road up ahead was all torn up by Durant, and we're still fixing it."),
                                 2: _say("Worker", "I s'ppose from a Pokemon's point of view, human roads don't mean much.")}, {}),
        "center": room(214, {3: {"text": "Nurse", "action": "HEAL"}, 9: {"text": "Shop", "action": "SHOP"},
                             10: {"text": "Shop ", "action": "SHOP"},
                             1: _say("Mr. Bonding", "Mr. Bonding: Hello once more!"),
                             2: [_gift("Hex Maniac", ["I may not be able to share my love with you, but I can certainly share TMs! Here!"],
                                       "TM125", "xy_tm_flamethrower", ["Come back at another time of day, and I'll have another TM."],
                                       condition=["time:day"]),
                                 _gift("Hex Maniac", ["I may not be able to share my love with you, but I can certainly share TMs! Here!"],
                                       "TM103", "xy_tm_substitute", ["Come back at another time of day, and I'll have another TM."],
                                       condition=["time:night"])],
                             0: _say("Psychic", "Anistar's sundial couldn't be made with today's technology. How did people long ago build it?"),
                             11: _say("Beauty", "Whenever I meet a new word, I look it up right away! Learning words broadens your world!")}, {}),
        "cafe": room(216, {0: _say("Cafe owner", "If talking doesn't help, then just try listening."),
                           4: _say("Waitress", "Welcome! Sit anywhere you like."),
                           6: _say("Waitress", "The sundial glows at night, they say. Have you seen it?"),
                           7: _say("Gentleman", "A quiet cup with a view of the sundial. Anistar at its finest.")}, {}),
        "boutique": room(218, {8: _say("Clerk", "Welcome! Put together an outfit you love, and register it as a favourite!"),
                               0: _say("Lady", "Lace... Ribbons... I just can't get enough! I've gotta have more! MORE!"),
                               1: _say("Gentleman", "I changed my eye colour to match my outfit! Contacts are the best!")}, {}),
        "house_hp": room(219, {0: _gift("Psychic", ["I can see the hidden power within every Pokemon. Take this TM - Hidden Power!"],
                                        "TM272", "xy_tm_hidden_power",
                                        ["Hidden Power's type changes with the Pokemon that learns it. Its power stays the same."]),
                               1: _say("Hex Maniac", "Hidden Power's type depends on the Pokemon. Its power is the same whoever uses it.")}, {}),
        "house_legend": room(220, {0: [_say("Monsieur", "Why, hello. You must be Professor Sycamore's apprentice. You've come to hear of the Legendary Pokemon?",
                                            "It happened around 800 years ago. Xerneas raised its shining horns, and light spread across Kalos.",
                                            "People and Pokemon felt vitality surge through them, and a great forest grew with Xerneas at its heart.",
                                            "At the end of its thousand-year life, they say it gives away all its energy - and becomes a dried-up tree, deep in a forest.",
                                            condition=["world:kalos_story:version_x"]),
                                       _say("Monsieur", "Why, hello. You must be Professor Sycamore's apprentice. You've come to hear of the Legendary Pokemon?",
                                            "It happened around 800 years ago. Yveltal spread its wings, and darkness fell across Kalos.",
                                            "People and Pokemon fell one by one, and Yveltal cried out and vanished into the sky.",
                                            "At the end of its thousand-year life, they say it takes the life of all around it - and becomes a cocoon, deep in the mountains.",
                                            condition=["world:kalos_story:version_y"])],
                                   1: _say("Rising Star", "Three thousand years ago there was a terrible war in Kalos. The stories say a Pokemon came then, too...")}, {}),
        "house_lonely": room(221, {0: _say("Old man", "With my wife gone, life has become very lonely...",
                                           "Would you lend me a Pokemon to keep me company? Lv. 5 or under would suit an old man like me.")}, {}),
        "sundial": room(356, {1: _say("Waitress", "You know the Anistar Sundial? Not even the most cutting-edge science can break it."),
                              0: _say("Punk Girl", "Some call things like this \"OOPArt\". Made with the mysterious power of Pokemon, maybe."),
                              2: _say("Backpacker", "I came all the way up here just to see the sundial. They say it's been here 3,000 years!")}, {}),
    },
    scenes=[SINA_ANISTAR] + RIVAL_ANISTAR + RIVAL_HEAL + BROADCAST,
)
# (X's 9 and 11 are your rival's and Sina's stand-ins (the scenes'); in the plaza, 3 is Sycamore after the League, with
#  the Mega Ring's power-up - post-game. The Comet Shard in the lonely man's house and lending him a Pokemon: not built.)

MAPS.update({"KALOS_ROUTE_17": ROUTE_17, "ANISTAR_GATE_WEST": ANISTAR_GATE_WEST, "ANISTAR_CITY": ANISTAR})


# ==================================================================================== batch 10: Team Flare's end (11-30)
# Jordan 11-30 (questions/KALOS.md 17-19): Lysandre Labs' spin + warp panels as X; a ruined Geosenge story map; your
# version's legend. Zones (X): Lysandre Cafe 93's china cabinet -> Labs B1F 96 (the warp maze: its 14 self-warps are
# warp pads, paired by X's warp numbers; 34 spin panels, kalos_import SPIN) with rooms 97 (the Defenders), 98 (Celosia,
# Bryony), 99 (Mable: the Elevator Key), 100 (the break room), 101 (the reports); the lift (a menu, as X's) to 94 (AZ's
# hallway) and 95 (B3F: Xerosic and the two buttons). Geosenge 22 (the weapon risen: a story map of Geosenge's while
# lysandre_labs_cleared and not geosenge_flare_cleared) and 23 (the crater, after). The Secret HQ: 339 the lobby (an area of
# its own, GEOSENGE_FLARE_HQ), 340 the hall, 341 the legend's chamber (rooms). Trainers: X's (xcontent.trainers), teams
# by person script - 3000.
LABS_DONE, HQ_DONE = "lysandre_labs_cleared", "geosenge_flare_cleared"
GRUNT_F = {"class": "FLARE_GRUNT", "sprite": "flare_grunt.png"}


def _flare(name, team, levels, won, **kw):
    b = dict(GRUNT_F, name=name, team=team, levels=levels, rewards={"balls": 3}, dialogue={"player_won": [won]})
    if "class_" in kw:
        b["class"] = kw.pop("class_")
    b.update(kw)
    return b


def _warp_pads(m, z):
    """X's warp panels (a zone's warps to itself) as warp pads ("1"): each to its partner by X's warp number."""
    g = GEO[str(z)]
    rows = [list(r) for r in m["art"]]
    by = {d["warp"]: d for d in g["doors"] if d["to"] == z}
    m.setdefault("links", {})
    for d in by.values():
        p = by.get(d["to_warp"])
        if p:
            rows[d["y"]][d["x"]] = "1"
            m["links"]["%d,%d" % (d["x"], d["y"])] = [0, p["x"], p["y"]]
    m["art"] = ["".join(r) for r in rows]


def _town_trainers(m, z, names, sight=3):
    """X's trainers standing where X has them on a town map or room: {person n: name in the area's trainer_pool}."""
    rows = [list(r) for r in m["art"]]
    spots, moves = [], dict(m.get("moves") or {})
    for p in GEO[str(z)]["people"]:
        if p["n"] in names:
            rows[p["y"]][p["x"]] = "X"
            spots.append((p["y"], p["x"], names[p["n"]]))
            moves["%d,%d" % (p["x"], p["y"])] = {"m": "face", "d": FACE.get(p["dir"], "d"), "s": sight}
    m["art"] = ["".join(r) for r in rows]
    m["trainer_spots"] = [n for _y, _x, n in sorted(spots)]
    m["moves"] = moves
    return m


# ------------------------------------------------------------------------------ Lysandre Cafe: the grunts, the cabinet
CAFE7 = LUMIOSE_PLAZAS["rooms"]["lysandre_cafe"]
CAFE_GRUNTS = [{"text": "Team Flare Grunt", "action": "EVENT", "_look": "sheet:kx_flare_m.png",
                "condition": ["xy_lysandre_broadcast", "not:xy_cafe_grunt_1"],
                "event": {"lines": ["Team Flare Grunt: Our boss's lab? Never heard of it. Now get lost!"], "flag": "xy_cafe_grunt_1",
                          "battle": _flare("Team Flare Grunt", [560], [46], "Grunt: Tch... There's a secret door in here, sure. Not that you'll find it.")}},
               {"text": "Team Flare Grunt ", "action": "EVENT", "_look": "sheet:kx_flare_f.png",
                "condition": ["xy_cafe_grunt_1", "not:xy_cafe_grunt_2"],
                "event": {"lines": ["Team Flare Grunt: You beat him? Fine - but you'll never guess the password!"], "flag": "xy_cafe_grunt_2",
                          "battle": _flare("Team Flare Grunt ", [510], [46], "Grunt: Ugh... The password's \"open sesame\". Happy now?")}}]
_add_person(CAFE7, 6, 4, CAFE_GRUNTS[0])
_add_person(CAFE7, 8, 4, CAFE_GRUNTS[1])
_rows = [list(r) for r in CAFE7["art"]]
_rows[1][6] = "g"   # (X's door behind the china cabinet: to the Labs, once you say the password)
CAFE7["art"] = ["".join(r) for r in _rows]
CAFE7["exits"]["g"] = "LYSANDRE_LABS"
CAFE7["barred"] = [{"tiles": [[6, 1]], "flag": "xy_cafe_grunt_2", "look": "unseen",
                    "lines": ["A fine china cabinet stands against the wall. It doesn't budge."]}]

# ---------------------------------------------------------------------------------------------- Lysandre Labs, B1F (96)
LIFT_LABS = [["B1F", None, 25, 27], ["The hallway", "hall", 35, 5], ["B3F", "b3", 13, 31]]   # (B3F: you step out below its lift
#  tile at (13, 30) - (13, 29) was the wall above it, so the lift left you inside the wall with no way to Xerosic, 11-30)
LABS_SCENE = [{"trigger": "enter", "condition": ["not:xy_labs_lysandre"], "flag": "xy_labs_hello", "cast": [{"person": "Lysandre",
               "lines": ["Lysandre: Welcome. You are here to stop me. But I ask you to wait.",
                         "Lysandre: I tried to save people - the world - with this lab's profits. It changed nothing.",
                         "Lysandre: The world will soon reach the point of no return. Only the chosen will have a ticket to tomorrow.",
                         "Lysandre: Show me your convictions!"], "then": "event:xy_labs_lysandre"}]},
              {"trigger": "enter", "condition": ["xy_labs_lysandre", "not:xy_labs_key_told"], "flag": "xy_labs_key_told",
               "cast": [], "call": ["Lysandre: Stop the weapon if you must - but you'll have to search the whole lab.",
                                    "Lysandre: The Elevator Key? One of Team Flare's scientists has it."]}]
OUTSIDE.update({97: 96, 98: 96, 99: 96, 100: 96, 101: 96})
LABS = town(
    96, {0: _say("Lysandre", "Lysandre: ...", condition=["not:xy_labs_lysandre"], _look="sheet:kx_lysandre.png"),
         4: _say("Aliana", "Aliana: Ah ha ha! The little Trainer from the Power Plant! I don't have the key - but which warp panel is it? Which one?",
                 _look="sheet:kx_aliana.png")},
    {}, {93: ("gate", None, "LUMIOSE_PLAZAS"), 97: ("house", "defenders"), 98: ("house", "lab_ne"), 99: ("house", "mable"),
         100: ("house", "rest"), 101: ("house", "reports")},
    rooms={
        "defenders": room(97, {0: _say("Masked man", "No sign of him here either... We're looking for a really tall man. Team Flare is after him too."),
                               1: _gift("Masked woman", ["We came at a certain professor's request, to stop Team Flare. Don't do anything reckless!",
                                                          "Here - take these with you."], "REVIVE", "xy_defenders_revives",
                                        ["The professor is using every friend he has to stop Team Flare's plan."], count=3)}, {}),
        "lab_ne": room(98, {0: [{"text": "Celosia", "action": "EVENT", "_look": "sheet:kx_celosia.png", "condition": ["not:xy_celosia_labs"],
                                 "event": {"lines": ["Celosia: I've seen this kid somewhere before... Obviously not Team Flare. Let's get them!"],
                                           "flag": "xy_celosia_labs", "battle": _flare("Celosia", [310, 452], [46, 48],
                                                                                       "Celosia: Oh! What a brute!", class_="FLARE_ADMIN")}},
                                _say("Celosia", "Celosia: The stones on Route 10 are graves - of the Pokemon the weapon killed 3,000 years ago.",
                                     condition=["xy_celosia_labs"], _look="sheet:kx_celosia.png")],
                            1: [{"text": "Bryony", "action": "EVENT", "_look": "sheet:kx_bryony.png", "condition": ["xy_celosia_labs", "not:xy_bryony_labs"],
                                 "event": {"lines": ["Bryony: Look at poor Celosia! My turn!"], "flag": "xy_bryony_labs",
                                           "battle": _flare("Bryony", [510, 625], [46, 48],
                                                            "Bryony: A child beat us both? You and your Pokemon were utterly in sync...", class_="FLARE_ADMIN")}},
                                _say("Bryony", "Bryony: We used the Power Plant's electricity to ready the weapon. When it fires, those stones drink the Pokemon's energy.",
                                     condition=["xy_bryony_labs"], _look="sheet:kx_bryony.png")]}, {}),
        "mable": room(99, {0: [{"text": "Mable", "action": "EVENT", "_look": "sheet:kx_mable.png", "condition": ["not:xy_mable_labs"],
                                "event": {"lines": ["Mable: Oh-ho? The kid from Frost Cavern - on your lonesome? Your Pokemon don't count, then?",
                                                    "Mable: We know all about you Trainers through the Holo Caster. Let's see your bond!"],
                                          "flag": "xy_mable_labs",
                                          "battle": _flare("Mable", [229, 461], [46, 48], "Mable: Ding-ding-ding! To the victor, the spoils: the Elevator Key!",
                                                           class_="FLARE_ADMIN", rewards={"balls": 3, "XY_ELEVATOR_KEY": 1})}},
                               _say("Mable", "Mable: The legend's power... to give life to all around it. Even we can't explain it.",
                                    condition=["xy_mable_labs"], _look="sheet:kx_mable.png")]}, {}),
        "rest": room(100, {0: {"text": "Bed", "action": "EVENT", "no_tag": True,
                               "event": {"lines": ["The bed looks so comfortable... You and your Pokemon took a nap and feel refreshed!"], "heal": True}},
                           1: _gift("Team Flare Grunt", ["Taking off the suit so it won't wrinkle, eh? Here - think you can use this TM?"],
                                    "TM087", "xy_labs_taunt", ["Taunt leaves the foe only moves that hurt!"], _look="sheet:kx_flare_m.png")}, {}),
        "reports": room(101, {}, {1: ["A report on the desk: \"As a young man I travelled Kalos helping those with nothing...",
                                      "...but they came to take my help for granted, demanding more and more. This world cannot keep growing forever.\""],
                                  2: ["Research notes: \"People and Pokemon working side by side made many things... and the world filled up.\""],
                                  3: ["Research notes: \"The king's name was AZ. He was both the beginning and the end.\""],
                                  4: ["Research notes: \"Full of sorrow, AZ built the ultimate weapon.\""],
                                  5: ["Research notes: \"The king's younger brother told his heirs where the weapon lay, and died.\""],
                                  6: ["Research notes: \"When AZ vanished, he took the weapon's key with him.\""],
                                  7: ["Research notes: \"AZ's younger brother led those who wanted to seize Kalos.\""],
                                  8: ["Research notes: \"The king was proud of the technology that made Kalos rich - and used it for war.\""],
                                  9: ["Research notes: \"The war grew so ugly that the king...\" The rest is torn away."],
                                  10: ["Research notes: \"The mountains never meet, but people meet people.\""]}),
        "hall": room(94, {0: _say("AZ", "AZ: Get the key back. It must not be used. Everything will vanish again.", _look="sheet:kx_az.png"),
                          1: _say("Lysandre", "Lysandre: It's finally time. Follow me to my chambers.", condition=["not:xy_labs_az"],
                                  _look="sheet:kx_lysandre.png")}, {},
                     scenes=[{"trigger": {"zone": [8, 3, 12, 9]}, "condition": ["not:xy_labs_az"], "flag": "xy_labs_az", "cast": [],
                              "call": ["AZ: Listen, you who will face Lysandre.",
                                       "AZ: Take the key back. Do you want to know unending pain... like mine?",
                                       "Lysandre: That is AZ. He shares a name with a king of 3,000 years ago - and he wore the weapon's key round his neck.",
                                       "Lysandre: Come down to B3F. Your choice there will decide everything."]}]),
        "b3": room(95, {0: _say("Lysandre", "Lysandre: Whether we use the weapon or leave it buried rests with you, chosen one.",
                                condition=["not:" + LABS_DONE], _look="sheet:kx_lysandre.png"),
                        1: [{"text": "Xerosic", "action": "EVENT", "_look": "sheet:kx_scientist_m.png", "condition": ["not:xy_xerosic_labs"],
                             "event": {"lines": ["Xerosic: Oh ho ho! The one I've heard so much about! I must do a little research on you!"],
                                       "flag": "xy_xerosic_labs",
                                       "battle": _flare("Xerosic", [169, 687], [46, 48], "Xerosic: Wonderful! Amazing! Such skill and bravery!",
                                                        class_="FLARE_ADMIN", is_boss_battle=True)}},
                            {"text": "Xerosic ", "action": "EVENT", "_look": "sheet:kx_scientist_m.png",
                             "condition": ["xy_xerosic_labs", "not:" + LABS_DONE],
                             "event": {"world": "kalos_story", "buttons": True}},
                            _say("Xerosic  ", "Xerosic: The poisonous flower has bloomed in Geosenge Town! Oh ho ho!",
                                 condition=[LABS_DONE], _look="sheet:kx_scientist_m.png")]}, {}),
    },
)
_warp_pads(LABS, 96)
_town_trainers(LABS, 96, {5: "Team Flare Grunt (labs 1)", 6: "Team Flare Grunt (labs 2)", 7: "Team Flare Grunt (labs 3)",
                          8: "Team Flare Grunt (labs 4)", 9: "Team Flare Grunt (labs 5)", 10: "Team Flare Grunt (labs 6)",
                          11: "Team Flare Grunt (labs 7)", 12: "Team Flare Grunt (labs 8)"})
LABS["scenes"] = LABS_SCENE
def _add_sign(m, x, y, lines, event=None):
    """A sign more on a built map ("!" at (x, y), its lines slotted in reading order); event: what reading it does."""
    sg = sorted((b, a) for b, r in enumerate(m["art"]) for a, c in enumerate(r) if c == "!")
    i = sum(1 for t in sg if t < (y, x))
    rows = [list(r) for r in m["art"]]
    rows[y][x] = "!"
    m["art"] = ["".join(r) for r in rows]
    m.setdefault("signs", []).insert(i, lines)
    if event:
        m.setdefault("sign_events", {})["%d,%d" % (x, y)] = event


_add_sign(LABS, 25, 26, ["A lift. It needs a key."],   # (X's lift: a menu of floors, once you have the Elevator Key - no figure stands here)
          {"text": "Elevator", "action": "EVENT", "event": {"requires": ["world:kalos_story:item:XY_ELEVATOR_KEY"],
                                                           "fail": ["It won't move without the Elevator Key."],
                                                           "lift": LIFT_LABS}})   # (no "lines": a lift's lines come back up after the
#  ride and the game waits on them - the playthrough's HANG at B3F, 11-30; no other lift in the game has lines)
for _rn, _x, _y in (("hall", 36, 5), ("b3", 13, 30)):   # (the lift back down: B1F's lift menu picks the floor)
    _rows = [list(r) for r in LABS["rooms"][_rn]["art"]]
    _rows[_y][_x] = "h"
    LABS["rooms"][_rn]["art"] = ["".join(r) for r in _rows]
    LABS["rooms"][_rn]["exits"]["h"] = "OUT:25,25"

# ------------------------------------------------------------------------- Geosenge: the weapon risen (22), the crater (23)
def _geosenge_alt(z, people, scenes):
    """Geosenge as X redraws it: zone z's grid cut to today's frame (one row taller in X), today's doors (the Center,
    the hotel and the houses still stand), today's rooms."""
    k = "%d_geo21" % z
    g = dict(GEO[str(z)])
    g["rows"] = g["rows"][1:]
    g.update(h=g["h"] - 1, origin=[g["origin"][0], g["origin"][1] + 1], scene_at=[g["scene_at"][0], g["scene_at"][1] + 1],
             doors=GEO["21"]["doors"], people=[], items=[], signs=[], triggers=[], edges={})
    GEO[k] = g
    m = town(k, {}, {}, {24: ("center", "center"), 25: ("house", "hotel"), 27: ("house", "house_stone"), 28: ("house", "house_old"),
                         268: ("gate", None, "KALOS_ROUTE_10"), 269: ("gate", None, "KALOS_ROUTE_11")},
             rooms=GEOSENGE["rooms"], scenes=scenes, extra_people=people)
    return m


HQ_GRUNT = {"text": "Team Flare Grunt", "action": "EVENT", "_look": "sheet:kx_flare_m.png", "condition": ["not:xy_hq_door_grunt"],
            "event": {"lines": ["Team Flare Grunt: The flower has bloomed! Nobody gets into our base!"], "flag": "xy_hq_door_grunt",
                      "battle": _flare("Team Flare Grunt", [560], [48], "Grunt: No... The base... Lysandre...")}}
RIVAL_HQ = [{"trigger": {"zone": [1, 6, 4, 9]}, "condition": ["xy_hq_door_grunt", "not:xy_hq_rival", cond], "flag": "xy_hq_rival",
             "cast": [{"sheet": sheet, "from": [6, 20], "to": "player", "stay": True,
                       "lines": ["%s: {player_name}! Team Flare's base is up there, isn't it? I'm coming with you." % who,
                                 "%s: Whatever they're planning, we stop it - together." % who]}]}
            for cond, sheet, who in ((BOY, "kx_serena.png", "Serena"), (GIRL, "kx_calem.png", "Calem"))]
GEOSENGE_RUINED = _geosenge_alt(22, [(2, 5, HQ_GRUNT)], RIVAL_HQ)
_rows = [list(r) for r in GEOSENGE_RUINED["art"]]
for _x in (1, 2, 3):   # (the stair path at the northwest corner, open now: up to Team Flare's Secret HQ)
    _rows[0][_x] = "^"
GEOSENGE_RUINED["art"] = ["".join(r) for r in _rows]
GEOSENGE_RUINED["exits"]["^"] = "GEOSENGE_FLARE_HQ"
GEOSENGE_RUINED["barred"] = [{"tiles": [[1, 0], [2, 0], [3, 0]], "flag": "xy_hq_door_grunt", "look": "unseen",
                              "lines": ["A Team Flare Grunt blocks the stairs."]}]
AZ_CRATER = [{"trigger": "enter", "condition": [HQ_DONE, "not:xy_az_crater"], "flag": "xy_az_crater",
              "cast": [{"sheet": "kx_az.png", "from": [30, 60], "to": "player",
                        "lines": ["AZ: ...The weapon is gone. Long ago, I was a king.",
                                  "AZ: I had a Pokemon I loved. A war took it from me, and I built a machine to bring it back to life.",
                                  "AZ: It came back... but when it learned what I'd turned the machine into, it left me.",
                                  "AZ: The machine became the ultimate weapon. I ended the war - and have wandered ever since. 3,000 years...",
                                  "(A Holo Clip from Professor Sycamore: he wants to meet you in Couriway Town.)"],
                        "leave": [30, 101]}]}]
GEOSENGE_CRATER = _geosenge_alt(23, [], AZ_CRATER)
GEOSENGE["story_maps"] = [{"when": [LABS_DONE, "not:" + HQ_DONE], "map": GEOSENGE_RUINED},
                          {"when": [HQ_DONE], "map": GEOSENGE_CRATER}]

# ------------------------------------------------------------------------------------------- Team Flare's Secret HQ
LOBBY_SCENE = [{"trigger": "enter", "condition": ["not:xy_hq_lysandre", cond], "flag": "xy_hq_lobby",
                "cast": [{"person": "Lysandre",
                          "lines": ["Lysandre: The ultimate weapon has bloomed. As we speak it drinks the legendary Pokemon's energy.",
                                    "%s: We won't let you use it!" % who,
                                    "Lysandre: Resources are limited, yet people and Pokemon keep multiplying. Tell me - the Mega Ring. Did you share it?",
                                    "%s: That's different! We competed for it..." % who,
                                    "Lysandre: When there is one of something, it can't be shared. It is fought over. Pokemon too...",
                                    "Lysandre: Enough. I will not stop the weapon. I'll keep you busy for just a moment..."],
                          "then": "event:xy_hq_lysandre"}]}
               for cond, who in ((BOY, "Serena"), (GIRL, "Calem"))]
RIVAL_PARTNER = {"name": "{rival_name}", "class": "PKMN_TRAINER", "sprite": "{rival_character}", "team": [678, 135, 359, 655],
                 "levels": [45, 46, 46, 49], "team_choice": {"650": [678, 135, 359, 655], "653": [678, 136, 359, 658],
                                                             "656": [678, 134, 359, 652]}}   # (X's Serena 590-592 / Calem 338-340)


def _hq_pair(n, a, b, flag, after):
    """A tag battle in the hall: you and your rival against two of X's (a, b: name, team, levels)."""
    first = _flare(a[0], a[1], a[2], after, class_="FLARE_ADMIN", sprite="g5_flare_admin_m.png")
    first["battle_options"] = {"double": True, "partner": RIVAL_PARTNER,
                               "second_trainer": dict(GRUNT_F, name=b[0], team=b[1], levels=b[2])}
    return {"text": a[0], "action": "EVENT", "_look": "sheet:kx_flare_admin_m.png", "condition": ["xy_hq_shauna", "not:" + flag],
            "event": {"lines": ["%s: You won't get one step farther! Team Flare moves on to the next level!" % a[0]],
                      "flag": flag, "battle": first}}


HALL_SCENES = [{"trigger": "enter", "condition": ["xy_hq_lysandre", "not:xy_hq_shauna"], "flag": "xy_hq_shauna",
                "cast": [{"sheet": "kx_shauna.png", "from": [70, 10], "to": "player", "stay": True,
                          "lines": ["Shauna: {player_name}! Wait for me!", "Shauna: I know I'll just slow you down... but friends should stick together!",
                                    "(Your rival agrees: it's safer for her to come along than to go back alone.)", "Shauna: Thank you! Let's go!"]}]},
               {"trigger": {"zone": [38, 24, 42, 28]}, "condition": ["xy_hq_shauna", "not:xy_hq_unlocked"], "flag": "xy_hq_unlocked",
                "cast": [], "call": ["(An electronic lock seals the door.)",
                                     "Shauna: This might help! Clemont gave me a device for when you're stuck on a puzzle!",
                                     "Shauna: Ta-da! The lock's open! ...Oh, and the device broke.",
                                     "(Your rival: \"The legendary Pokemon is inside. Let's save it together!\")"]}]
LEGEND = {"X": (716, "Xerneas", "a great tree"), "Y": (717, "Yveltal", "a dark cocoon")}
LEGEND_BOSS = [{"text": name, "action": "BOSS", "color": "RED", "_look": "mon:%d" % pid,
                "condition": ["world:kalos_story:version_%s" % v.lower()] + ["xy_hq_admin_%d" % n for n in range(2, 8)] + [
                              {"any": ["not:xy_legend_caught", "legend_back:xy_legend_caught"]}],
                "boss": {"id": pid, "name": name, "level": 50, "victory_flag": "xy_legend_caught"}}
               for v, (pid, name, _what) in LEGEND.items()]
CHAMBER_SCENES = [{"trigger": "enter", "condition": ["xy_hq_unlocked", "not:xy_hq_lure"], "flag": "xy_hq_lure", "cast": [],
                   "call": ["Team Flare Admin: The weapon has 99 percent of the legend's energy. Take these runts out!",
                            "Shauna: Nooo! I hate being chased!",
                            "(Your rival: \"{player_name}, take care of things here - I'll protect Shauna!\")"]},
                  {"trigger": "enter", "condition": ["xy_legend_caught", "not:legend_back:xy_legend_caught", "not:" + HQ_DONE],
                   "flag": "xy_hq_final_seen", "cast": [],
                   "call": ["Lysandre: So THIS is the mighty legend? It needs help from a human?",
                            "Lysandre: For me, victory is using the weapon. I'll take its power back - and this time I too shall Mega Evolve!"],
                   "then": "event:xy_hq_final"}]
CHAMBER_SCENES.append({"trigger": {"zone": [0, 0, 255, 255]}, "condition": [HQ_DONE, "not:xy_hq_escape"], "flag": "xy_hq_escape", "cast": [],
                       "call": ["Lysandre: The weapon has one blast left!",
                                "(The weapon fires into the sky - and the blast crashes down on the weapon itself!)",
                                "(The Secret HQ shakes apart. You, your rival and Shauna run for the surface!)"],
                       "event": {"travel": "GEOSENGE_TOWN"}})
HQ_ADMINS = {2: ("Team Flare Admin", [454], 50), 3: ("Team Flare Admin ", [262], 50), 4: ("Team Flare Admin  ", [229], 50),
             5: ("Team Flare Admin   ", [42], 50), 6: ("Team Flare Admin    ", [560], 50), 7: ("Team Flare Admin     ", [510], 50)}


def _chamber():
    people = {}
    for n, (name, team, lv) in HQ_ADMINS.items():
        flag = "xy_hq_admin_%d" % n
        people[n] = [{"text": name, "action": "EVENT", "_look": "sheet:kx_flare_admin_%s.png" % ("m" if n < 5 else "f"),
                      "condition": ["not:" + flag],
                      "event": {"lines": ["%s: So you really think you can beat us?" % name.rstrip()], "flag": flag,
                                "also_flags": [],
                                "battle": _flare(name, team, [lv], "Admin: Contact Lysandre! Call for reinforcements!", class_="FLARE_ADMIN",
                                                 sprite="g5_flare_admin_%s.png" % ("m" if n < 5 else "f"))}}]
    rm = room(341, people, {}, links={340: ("h", "ROOM:hall")}, scenes=CHAMBER_SCENES,
              extra_people=[(5, 9, LEGEND_BOSS)])   # (X's legend hangs over the chamber's end: here, a step closer)
    rows = [list(r) for r in rm["art"]]
    rows[10][5] = "."
    rm["art"] = ["".join(r) for r in rows]
    return rm


HQ = town(
    339, {3: _say("Lysandre", "Lysandre: ...", condition=["not:xy_hq_lysandre"], _look="sheet:kx_lysandre.png")},
    {}, {340: ("house", "hall"), 342: ("gate", None, "GEOSENGE_TOWN")},
    rooms={"hall": room(340, {0: _hq_pair(0, ("Team Flare Admin", [510, 310], [47, 48]), ("Team Flare Grunt", [560], [48]),
                                          "xy_hq_pair_1", "Admin: Ugh... We worried about the future, and Lysandre showed us a certain one..."),
                              1: _hq_pair(1, ("Team Flare Admin ", [262, 229], [47, 48]), ("Team Flare Grunt ", [510], [48]),
                                          "xy_hq_pair_2", "Admin: Five million to join Team Flare... wasted?"),
                              2: _hq_pair(2, ("Team Flare Admin  ", [560], [50]), ("Team Flare Grunt  ", [262], [48]),
                                          "xy_hq_pair_3", "Admin: Who's got that flair? ...Not us, apparently.")},
                              {}, links={341: ("g", "ROOM:chamber")}, scenes=HALL_SCENES),
           "chamber": _chamber()},
    scenes=LOBBY_SCENE)
HQ["rooms"]["hall"]["barred"] = [{"tiles": [[d["x"], d["y"]] for d in GEO["340"]["doors"] if d["to"] == 341], "flag": "xy_hq_unlocked",
                                  "look": "unseen", "lines": ["An electronic lock seals the door."]}]
HQ.setdefault("barred", []).append({"tiles": [[d["x"], d["y"]] for d in GEO["339"]["doors"] if d["to"] == 340],
                                    "flag": "xy_hq_lysandre", "look": "unseen", "lines": ["Lysandre stands in the way."]})
OUTSIDE.update({340: 339})
MAPS.update({"LYSANDRE_LABS": LABS, "GEOSENGE_FLARE_HQ": HQ})
# ===================================================================================================== batch 11 (11-30)
# Route 18 (the Inverse Battle house, the old mine), Terminus Cave's open part, Couriway Town (Sycamore's battle by the
# falls), Route 19 (Shauna, Tierno and Trevor on the bridge: HM05 Waterfall), Snowbelle City (Wulfric's rotating Gym),
# Route 20 (the Winding Woods' looping paths) and the Pokemon Village (Wulfric). X's grids, people, doors and trainers;
# the order of events from Bulbapedia's X and Y walkthrough Parts 12 and 13, X's own lines in our words.
# Built a batch ahead of batch 10 (Team Flare's end): B10_DONE, the Journal's own flag for it, opens Route 18's road.
B10_DONE = "geosenge_flare_cleared"
# (12-14 gap G6: Route 18's PP Up, Terminus Cave's Star Piece, Route 19's Max Revive and Snowbelle's Full Restore, once left
#  out here, are placed - X's ways to them are opened in the G6 block at the top)
LOOK.update({22: "kx_wulfric.png", 4098: "mon:718"})
OUTSIDE.update({280: 279, 347: 279, 348: 279, 344: 343, 345: 344, 39: 38, 40: 38, 41: 38, 42: 41, 43: 38, 44: 38,
                223: 222, 224: 222, 225: 222, 226: 222, 227: 222, 228: 222, 229: 222, 230: 222, 231: 222, 232: 222})
_FRIENDS = ((BOY, "Serena"), (GIRL, "Calem"))


def _ledge_gaps(m):
    """Terminus Cave: X joins its mine's pieces by ledge tiles (tag 0x73) - one-tile walls between two floors, which the
    walk grid keeps shut. Opened both ways (walked, not hopped)."""
    rows = [list(r) for r in m["art"]]
    h, w = len(rows), len(rows[0])
    for y in range(h):
        for x in range(w):
            if rows[y][x] == "c" and ((0 < x < w - 1 and rows[y][x - 1] == "." and rows[y][x + 1] == ".") or
                                      (0 < y < h - 1 and rows[y - 1][x] == "." and rows[y + 1][x] == ".")):
                rows[y][x] = "+"
    m["art"] = ["".join(r).replace("+", ".") for r in rows]
    return m


def _self_pads(m, z):
    """A place whose warps lead back into itself (the Winding Woods: 29 of them): each warp's tiles a pad ("1", links
    {"x,y": [0, x, y]}) onto the tile in front of its partner warp."""
    g = _geo(z)
    rows = [list(r) for r in m["art"]]
    links = dict(m.get("links") or {})
    for d in g["doors"]:
        if d["to"] != z:
            continue
        p = next(e for e in g["doors"] if e["warp"] == d["to_warp"])
        land = _inward(g, p)
        for k in range(max(1, d["w"])):
            for j in range(max(1, d["h"])):
                rows[d["y"] + j][d["x"] + k] = "1"
                links["%d,%d" % (d["x"] + k, d["y"] + j)] = [0, land[0], land[1]]
    m.update(art=["".join(r) for r in rows], links=links)
    return m


def _gym_trainer11(n, name, team, levels, intro, won, girl=False):
    """A Snowbelle Gym Ace Trainer (its flag counts toward the Gym, as Santalune's)."""
    b = {"name": name, "class": "ACE_TRAINER", "sprite": "acetrainer_f.png" if girl else "acetrainer_m.png", "team": team,
         "levels": levels, "rewards": {"balls": 2}, "dialogue": {"player_won": [won]}}
    return {"text": name, "action": "EVENT", "event": {"lines": [intro], "battle": b,
                                                       "flag": "gym_trainer_SNOWBELLE_CITY_%d" % n, "done": [won]}}


# ----------------------------------------------------------------------------------------------- Anistar's south gate
# (batch 9's gate to Route 18: its far door opens now; X's workers keep the road shut, torn up by Durant, till Team
#  Flare is stopped)
_AGS = _door_tiles(ANISTAR["rooms"]["gate_south"], 213, 279, "<", "KALOS_ROUTE_18")
_AGS["barred"] = [{"tiles": [[4, 14], [5, 14], [6, 14]], "until": {"flag_condition": B10_DONE},
                   "lines": ["Worker: Stop! The road up ahead was all torn up by Durant, and we're still trying to fix it."]}]

# ----------------------------------------------------------------------------------------------------------- Route 18
# Zone 279 (Vallee Etroite Way): south from Anistar's gate past the old mine to Couriway (the edge into zone 38); 280 the
# Inverse Battle house, 347 / 348 two of the mine's side tunnels (route rooms), 343 the mine's mouth: Terminus Cave.
ROUTE_18 = _open(route(
    279, {18: _say("Worker", "Roads of rock, roads of steel! Here we walk, happy we feel!"),
          4: _ball("Poke Ball by the old cart track", "HYPER_POTION", "xy_ball_r18_1", name="a Hyper Potion"),
          6: _ball("Poke Ball by the southern rocks", "MAX_ETHER", "xy_ball_r18_3", name="a Max Ether"),
          7: _ball("Poke Ball near the mine", "X_DEFENSE", "xy_ball_r18_4", name="an X Defense")},
    {3: ["ROUTE 18", "Vallee Etroite Way"], 4: ["It's an abandoned mining cart."],
     2: ["TRAINER TIPS", "Grassy Terrain powers up Grass-type moves - for Pokemon touching the ground."]},
    edges={38: "COURIWAY_TOWN"},
    exits={"^": ("ANISTAR_CITY", [(x, 1) for x in range(3, 6)]), "e": ("TERMINUS_CAVE", [(x, 22) for x in range(50, 53)])},
    trainers={13: ("Battle Girl Justine", 3), 14: ("Hiker Orestes", 3), 15: ("Black Belt Yanis", 3), 16: ("Lass Sara", 3),
              17: ("Youngster Jayden", 3)},
    rooms={"inverse": room(280, {0: {"text": "Psychic Inver", "action": "EVENT",   # (Batch 15: his once-a-day Inverse Battle - kalos_story)
                                     "event": {"world": "kalos_story", "inverse": True}},
                                 1: _say("Hex Maniac", "Let me tell you about my brother's mysterious power! He can reverse Pokemon type matchups!")}, {}),
           "tunnel_w": room(347, {0: _ball("Poke Ball in the side tunnel", "DRAGON_SCALE", "xy_ball_r18_5", name="a Dragon Scale")}, {}),
           "tunnel_e": room(348, {0: _ball("Poke Ball in the side tunnel", "TM058", "xy_ball_r18_6", name="TM058 (Brick Break)")}, {})},
    inside={"44,20": "inverse", "47,33": "tunnel_w", "60,39": "tunnel_e"}),
    [(x, y) for x in range(27, 34) for y in range(23, 26) if (x, y) != (28, 24)], ";")   # (Justine stands on the bridge)
for _rn in ("tunnel_w", "tunnel_e"):   # (X's filler round the tunnels: the tall-grass code, no floor - shut)
    ROUTE_18["rooms"][_rn]["art"] = [r.replace('"', "c") for r in ROUTE_18["rooms"][_rn]["art"]]
for _x, _y in ((44, 20), (47, 33), (60, 39)):
    ROUTE_18["art"][_y] = ROUTE_18["art"][_y][:_x] + "D" + ROUTE_18["art"][_y][_x + 1:]
# (X's bridge over the gorge, rows 23-25: a deck (";") on the walk grid's gap. X's 0-2 Rock Smash rocks, 3 a Cut tree, 8 a
#  Berry tree, 10-12 the old mine carts, 9 a Sky Trainer's spot: not on Kalos's maps yet)

# ------------------------------------------------------------------------------------------------------ Terminus Cave
# 343 the mine's mouth (the route), 344 1F, 345 B1F (route rooms); X's pieces joined by its ledges (_ledge_gaps). The
# deepest chamber (346: Zygarde, the three orbs) stays shut behind X's Ace Trainer till you're Champion - post-game.
TC_1F = _room_trainers(_pads(_ledge_gaps(room(344, {
    17: _say("Ace Trainer", "It must be dangerous to go further ahead, unless you're as strong as the Champion."),
    8: _ball("Poke Ball in the northeast shaft", "REAPER_CLOTH", "xy_ball_tc_1", name="a Reaper Cloth"),
    10: _ball("Poke Ball in the southwest shaft", "HEAT_ROCK", "xy_ball_tc_3", name="a Heat Rock"),
    11: _ball("Poke Ball by the old tracks", "ESCAPE_ROPE", "xy_ball_tc_4", name="an Escape Rope")}, {})), 344, {345: "b1f"}),
    344, {18: ("Hiker Aaron", 3), 19: ("Hiker Bergin", 3), 20: ("Worker Dimitri", 3), 21: ("Worker Narek", 3), 22: ("Worker Yusif", 3)})
TC_B1F = _room_trainers(_pads(_ledge_gaps(room(345, {
    12: _ball("Poke Ball in the middle of B1F", "TM114", "xy_ball_tc_5", name="TM114 (Shadow Ball)"),
    8: _ball("Poke Ball in the north", "ELIXIR", "xy_ball_tc_6", name="an Elixir"),
    9: _ball("Poke Ball in the northwest", "X_ATTACK", "xy_ball_tc_7", name="an X Attack"),
    10: _ball("Poke Ball in the east", "FULL_HEAL", "xy_ball_tc_8", name="a Full Heal"),
    11: _ball("Poke Ball in the south", "IRON_PLATE", "xy_ball_tc_9", name="the Iron Plate"),
    13: _ball("Poke Ball in the far west", "DUSK_STONE", "xy_ball_tc_10", name="a Dusk Stone")}, {})), 345, {344: "1f"}),
    345, {18: ("Battle Girl Andrea", 3), 19: ("Battle Girl Hailey", 3), 20: ("Black Belt Ricardo", 3), 21: ("Black Belt Gunnar", 3),
          22: ("Rangers Fern & Lee", 3)})
TERMINUS_CAVE = _ledge_gaps(route(
    343, {}, {}, exits={"v": ("KALOS_ROUTE_18", [(x, 22) for x in range(4, 7)])},
    rooms={"1f": TC_1F, "b1f": TC_B1F}, inside={"22,2": "1f"}))
TERMINUS_CAVE["art"][2] = TERMINUS_CAVE["art"][2][:22] + "D" + TERMINUS_CAVE["art"][2][23:]
_cave_floors(TERMINUS_CAVE, "TERMINUS_CAVE", ["1f", "b1f"])
# (X's Rock Smash rocks and Strength boulders lie all through it: not on Kalos's maps yet)

# ----------------------------------------------------------------------------------------------------- Couriway Town
# Zone 38: the town by the great falls; 39 the gate to Route 19 (a room, its far door Route 19), 40 the Pokemon Center,
# 41 the hotel (42 upstairs: Mr. Bonding), 43 the Nuzzle girl's house, 44 the starter quiz house.
SYC_COURIWAY = {"trigger": {"zone": [18, 40, 20, 40]}, "condition": [B10_DONE, "not:xy_couriway_sycamore_battled"],
                "flag": "xy_couriway_sycamore",
                "cast": [{"sheet": "kx_sycamore.png", "from": [18, 36], "to": "player", "stay": True,
                          "lines": ["Sycamore: Hello... I have to apologise to you about Lysandre. I'm very sorry for the trouble he caused.",
                                    "Sycamore: And thank you. By stopping Team Flare, you saved every Pokemon and person - and Lysandre too.",
                                    "Sycamore: I always knew he wanted a beautiful world. I wish I'd talked with him while there was time.",
                                    "Sycamore: Well, enough of that. {player_name}! Take everything you learned and hit me with your very best shot!"],
                          "then": "event:xy_couriway_sycamore"}]}
COURIWAY_GATE = _door_tiles(room(39, {0: _say("Woman", "People who pass through this gate... I love to imagine what kinds of Trainers they are."),
                                      1: _say("Lady", "I let my dearest Furfrou lead the way, and we walked here all the way from Coumarine! My feet!"),
                                      2: _say("Furfrou", "Fouaf.")}, {}),
                            39, 281, "<", "KALOS_ROUTE_19")
COURIWAY = town(
    38, {7: _gift("Madame", ["I have two of the TM for U-turn. Here, I'll share one with you."], "TM060", "xy_tm_uturn",
                  ["That man is always changing his mind... Well, one U-turn deserves another."],
                  _look="sheet:g5_kalos_madame.png"),   # (Jordan 12-10: Kalos's Madame, Gen 5)
         5: {"text": "Fresh Water seller", "action": "SHOP", "stock": ["FRESH_WATER"]},   # (Couriway's famous water, sold: 12-01)
         8: _say("Hex Maniac", "Abilities that stop Pokemon fleeing don't work on Ghost types! Tee hee hee!"),
         9: _say("Hex Maniac", "In Dendemille Town, you can make Pokemon remember moves they once knew..."),
         10: _say("Ace Trainer", "Powerful moves have fewer PP. Accomplished Trainers use PP Up on them."),
         11: _say("Ace Trainer", "I really like the story of the Magikarp that climbed the waterfall."),
         2: _ball("Poke Ball below the falls", "TM086", "xy_ball_couriway_1", name="TM086 (Rock Slide)"),
         3: _ball("Poke Ball by the bridge", "MAX_POTION", "xy_ball_couriway_2", name="a Max Potion"),
         4: _ball("Poke Ball by the station", "RARE_CANDY", "xy_ball_couriway_3", name="a Rare Candy")},
    {9: ["COURIWAY TOWN", "A town connecting differences."], 2: ["COURIWAY STATION"],
     10: ["TRAINER TIPS", "Pokemon drawn to you by Honey or Sweet Scent appear in hordes!"]},
    {39: ("gate", "gate"), 40: ("center", "center"), 41: ("house", "hotel"), 43: ("house", "house_nuzzle"), 44: ("house", "house_quiz")},
    rooms={
        "gate": COURIWAY_GATE,
        "center": room(40, {2: {"text": "Nurse", "action": "HEAL"}, 8: {"text": "Shop", "action": "SHOP"},
                            0: _say("Scientist", "A device that lets you become a Pokemon... would anyone want that?"),
                            1: _say("Stylist", "Changing your hairstyle is like a Forme change for people!")}, {}),
        "hotel": room(41, {2: _say("Receptionist", "Hello, and welcome to the Couriway Hotel."),
                           1: _gift("Schoolgirl", ["You have a Pokedex! Pokemon quiz: what does little Clauncher shoot when its gas explodes?",
                                                   "Water! Correct answer! Here's your prize!"], "TM188", "xy_tm_scald",
                                    ["Imagining the Pokemon in the Pokedex makes your world bigger and bigger!"]),
                           0: _say("Tourist", "I've heard that a thousand years ago, Kalos was mostly forest."),
                           3: _say("Waitress", "I hear there's a waterfall somewhere that flows backward!"),
                           4: _say("Tourist", "When I say \"waterfall\", what comes to mind first? Everyone says something different!")},
                     {}, links={42: ("^", "ROOM:hotel_2f")}),
        "hotel_2f": room(42, {1: _say("Mr. Bonding", "Mr. Bonding: Hello once more! Quiet steps, fewer meetings."),
                              0: _say("Gentleman", "The falls sound so soothing from up here."),
                              2: _say("Tourist", "Couriway's falls are so relaxing. I could sit up here all week.")},
                         {}, links={41: ("v", "ROOM:hotel")}),
        "house_nuzzle": room(43, {2: _say("Waitress", "I want to be loved! Do you have a Pokemon that uses Nuzzle? Show me one sometime!"),
                                  0: _say("Schoolgirl", "I love the Ability Warrior on TV! I wish I had a Pokemon's Ability. Protean!"),
                                  1: _say("Woman", "I wish I were a Pokemon. Then I could live every day with him...")}, {}),
        "house_quiz": room(44, {3: _say("Beauty", "Which Pokemon was your first partner? I have a quiz about it... another time!"),
                                0: _say("Artist", "Mimic lets you use the last move your opponent used. Mimics learn by copying, right?"),
                                1: _say("Artist", "Have you visited the art museum in Lumiose City?"),
                                2: _say("Espurr", "Hee-hee-hee!")}, {}),
    },
    edges={279: "KALOS_ROUTE_18"},
    scenes=[SYC_COURIWAY],
)
# (X's 0 is a hiker passing through and 1 Sycamore's stand-in (the scene's); 6 a post-game Mega Stone. The Fresh Water
#  sales, the Nuzzle girl's Revive and the starter quiz's item need checks we don't have: lines only)

# ----------------------------------------------------------------------------------------------------------- Route 19
# Zone 281 (Grande Vallee Way): from Couriway's gate down the valley and over the long bridge to Snowbelle's gate. On
# the bridge, Shauna, Tierno and Trevor battle you one after another (X's trainers 321-325), and Shauna gives HM05 Waterfall.
_R19 = {"zone": [36, 47, 36, 49]}
R19_SCENES = [{"trigger": _R19, "condition": [B10_DONE, "not:xy_r19_shauna_battled"], "flag": "xy_r19_shauna",
               "cast": [{"sheet": "kx_shauna.png", "from": [21, 54], "to": "player", "stay": True,
                         "lines": ["Shauna: {player_name}! Hey, do you know what's about to happen?",
                                   "Shauna: That's right! We're going to battle! We ARE Pokemon Trainers, after all!"],
                         "then": "event:xy_r19_shauna"}]},
              {"trigger": _R19, "condition": ["xy_r19_shauna_battled", "not:xy_r19_tierno_battled"], "flag": "xy_r19_tierno",
               "cast": [{"sheet": "kx_tierno.png", "from": [21, 51], "to": "player", "stay": True,
                         "lines": ["Shauna: That reminded me of our first battle, in Aquacorde Town!",
                                   "Tierno: {player_name}! Can we have a battle too? If you hadn't been at Geosenge, I wouldn't be dancing now.",
                                   "Tierno: So I want to get to know you better - through a battle!"],
                         "then": "event:xy_r19_tierno"}]},
              {"trigger": _R19, "condition": ["xy_r19_tierno_battled", "not:xy_r19_trevor_battled"], "flag": "xy_r19_trevor",
               "cast": [{"sheet": "kx_trevor.png", "from": [18, 51], "to": "player", "stay": True,
                         "lines": ["Trevor: I think I'll follow the crowd and be your opponent too. Not the Pokedex this time - a battle!"],
                         "then": "event:xy_r19_trevor"}]}] + [
              {"trigger": _R19, "condition": ["xy_r19_trevor_battled", "not:xy_waterfall", cond], "flag": "xy_waterfall",
               "cast": [{"sheet": "kx_shauna.png", "from": [21, 54], "to": "player",
                         "lines": ["Trevor: There's still so much I don't know... Do I just not have what it takes?",
                                   "Shauna: Wow, Trevor, you're so much bolder than before! ...Speaking of which, where's %s?" % who,
                                   "Tierno: Off training with the Mega Evolution guru. Friends are friends, even apart.",
                                   "Shauna: I'm so glad I went on a journey. I made great friends. {player_name}... this is from all of us.",
                                   "Shauna: Even without the Snowbelle Gym's Badge, you can use Waterfall! I've gotta go - see you!"],
                         "then": "event:xy_waterfall", "leave": [49, 12]}]}
              for cond, who in _FRIENDS]
ROUTE_19 = _open(route(
    281, {3: _ball("Poke Ball among the stepping stones", "PP_UP", "xy_ball_r19_1", name="a PP Up"),
          4: _ball("Poke Ball up the valley", "TM148", "xy_ball_r19_2", name="TM148 (Sludge Bomb)"),
          5: _ball("Poke Ball at the valley's top", "TOXIC_PLATE", "xy_ball_r19_3", name="the Toxic Plate"),
          6: _ball("Poke Ball in the basin's south", "RARE_BONE", "xy_ball_r19_4", name="a Rare Bone"),
          8: _ball("Poke Ball near the Couriway gate", "HP_UP", "xy_ball_r19_6", name="an HP Up")},
    {2: ["ROUTE 19", "Grande Vallee Way"], 3: ["TRAINER TIPS", "Misty Terrain halves Dragon-type damage - for Pokemon touching the ground!"]},
    exits={"<": ("SNOWBELLE_CITY", [(0, y) for y in range(55, 58)]), "^": ("COURIWAY_TOWN", [(x, 11) for x in range(49, 52)])},
    trainers={12: ("Fairy Tale Girl Lovelyn", 3), 13: ("Hex Maniac Josette", 3), 14: ("Pokemon Ranger Shinobu", 3),
              15: ("Pokemon Ranger Clementine", 3), 16: ("Pokemon Ranger Ambre", 3), 17: ("Swimmer Coral", 3),
              18: ("Rangers Ivy & Orrick", 3)},
    scenes=R19_SCENES), [(23, y) for y in range(47, 50)])
_open(ROUTE_19, [(x, y) for x in range(33, 37) for y in range(47, 50)], ";")   # (the long bridge's deck over the gorge,
#  where the friends wait: the walk grid leaves it a gap)
# (the one-tile gap at the bridge's west end, opened. X's 9 a Berry tree, 10 a Strength boulder, 11 a Sky Trainer)

# ---------------------------------------------------------------------------------------------------- Snowbelle City
# Zone 222: the city of everlasting winter; 223 the gate to Route 21 (batch 12), 224 the gate from Route 19 (its far door
# Route 19), 225 the Pokemon Center, 226 Wulfric's Gym, 227 the boutique, 228 the ultimate-move tutor, 229 the trade house,
# 230 the Mat Block house, 231 the pianist, 232 Lysandre's old friend; south (zone 282), the Winding Woods.
SNOWBELLE_GYM = room(
    226, {1: [{"text": "Gym", "action": "GYM", "_look": "sheet:kx_wulfric.png", "condition": ["not:has_iceberg_badge"]},
              _say("Wulfric", "Wulfric: Being rigid makes you tough - and fragile too. Better to be flexible, you know?",
                   condition=["has_iceberg_badge"], _look="sheet:kx_wulfric.png")],
          0: _say("Gym guide", "What's the dice, chunk of ice? This Gym's all Ice types! Step on a trainer's button and the floor turns."),
          4: _gym_trainer11(1, "Ace Trainer Imelda", [215, 91], [54, 55], "Ace Trainer Imelda: Feeling the chill yet?",
                            "Ace Trainer Imelda: Frozen solid...", girl=True),
          2: _gym_trainer11(2, "Ace Trainer Viktor", [225, 473], [54, 55], "Ace Trainer Viktor: The ice turns - and so do battles!",
                            "Ace Trainer Viktor: You melted me."),
          5: _gym_trainer11(3, "Ace Trainer Shannon", [615, 221, 124], [52, 53, 54], "Ace Trainer Shannon: Wulfric's waiting. You'll have to get past me!",
                            "Ace Trainer Shannon: Thawed out...", girl=True),
          3: _gym_trainer11(4, "Ace Trainer Theo", [614, 584], [54, 55], "Ace Trainer Theo: Last stop before the Leader!",
                            "Ace Trainer Theo: Go on, he's all yours.")},
    {6: ["SNOWBELLE CITY POKEMON GYM", "Leader: Wulfric", "Certified Trainers:"]})
# (X's Gym turns its floor in three rings, each with a trainer's button; walked here on X's grid as it lies)
SNOWBELLE = town(
    222, {1: [_say("Gym guide", "What's new, little blue? Hate to disappoint, but the Gym Leader's out right now...",
                   "He said he was off to the Winding Woods, if you feel like searching.", condition=["not:xy_wulfric_met"])],
          4: _say("Abomasnow", "Abomasnow: Bhroaroo!"), 5: _say("Abomasnow", "Abomasnow: Whooo whooon!"),
          6: _say("Veteran", "Wulfric often wanders off toward the Winding Woods... I wonder what he's up to."),
          7: _say("Veteran", "The best part of battles is all the tactics - brute force, or a careful build-up. So many options!"),
          8: _say("Veteran", "Hail, traveller. What sights have you seen with your Pokemon?"),
          9: _say("Veteran", "I've a kid about your age who just set out from Vaniville Town. I hope they're having fun."),
          10: _say("Veteran", "Thanks to the cold air from the Gym, no one in town needs air conditioning!"),
          11: _say("Veteran", "Lysandre... if he'd said he wanted to save everyone in Kalos, surely people would have helped."),
          12: _say("Veteran", "However many of us there are, people and Pokemon will be fine in this world!"),
          },
    {15: ["SNOWBELLE CITY", "The city of everlasting winter."],
     13: ["ADVANCED TIPS", "Eevee has great potential. Try places, times of day and Evolution stones!"]},
    {223: ("gate", "gate_west"), 224: ("gate", "gate_east"), 226: ("gym", "gym"), 225: ("center", "center"),
     227: ("house", "boutique"), 228: ("house", "house_tutor"), 229: ("house", "house_trade"), 230: ("house", "house_matblock"),
     231: ("house", "house_piano"), 232: ("house", "house_bulkup"), 282: ("gate", None, "KALOS_ROUTE_20")},
    rooms={
        "gym": SNOWBELLE_GYM,
        "gate_west": room(223, {1: _say("Clerk", "Head down Route 21 to reach Victory Road."),
                                0: _say("Rising Star", "All you have to worry about is what your Pokemon can do."),
                                2: _say("Veteran", "My Pokemon's nickname is Sepultura!")}, {}),
        "gate_east": _door_tiles(room(224, {3: _say("Clerk", "Welcome to Snowbelle City."),
                                            0: _say("Rising Star", "Kids need to play outdoors more! It's not good to stay inside all the time!"),
                                            1: _say("Veteran", "My Bergmite was a present from my grandma when I was born!"),
                                            2: _say("Veteran", "I only ever remember the battles I lose... Every defeat makes you stronger!")}, {}),
                                 224, 281, ">", "KALOS_ROUTE_19"),
        "center": room(225, {2: {"text": "Nurse", "action": "HEAL"}, 8: {"text": "Shop", "action": "SHOP"},
                             9: {"text": "Shop ", "action": "SHOP"},
                             1: _say("Mr. Bonding", "Mr. Bonding: Hello once more!"),
                             13: _say("Beauty", "Don't get lost down the Pokemon path! The big tree marks the way!"),
                             0: _say("Punk", "I'm all about Ice types. Super chill. Then again, I get why some folks like Fire types. Pretty hot."),
                             11: _say("Woman", "Have you heard of the Gracidea flower? In Sinnoh, people give bouquets of them to say thank you.")}, {}),
        "boutique": room(227, {8: _say("Clerk", "Welcome! Put together an outfit you love!"),
                               0: _say("Lady", "I'm buying clothes I can wear to work and on my days off!"),
                               1: _say("Gentleman", "Just shoes - that's my style! Who needs socks anyway?")}, {}),
        "house_tutor": room(228, {0: {"text": "Move tutor", "action": "EVENT", "event": {
                                      "lines": ["I teach the ultimate moves of Fire, Grass and Water to the Pokemon that trust their Trainers most."],
                                      "tutor": {"choices": ["FRENZY-PLANT", "BLAST-BURN", "HYDRO-CANNON"], "min_friend": 255}}},
                                  1: _say("Tutor's wife", "My husband can teach ultimate moves - the blazing Fire types, the restless Water types, the Grass types...")}, {}),
        "house_trade": room(229, {3: _say("Woman", "I'd love a Jigglypuff! I'd trade my Bisharp for one... another time, maybe."),
                                  0: _say("Gentleman", "When Pokemon get frozen, they can't do anything. But it's hard to freeze one!"),
                                  1: _say("Twins", "We're well known for using Synchronize!"),
                                  2: _say("Twins", "We have the same personality!")}, {}),
        "house_matblock": room(230, {2: _say("Beauty", "Can your Pokemon use Mat Block? Show me one sometime!"),
                                     0: _say("Waitress", "As long as I'm with Pokemon, I have fun wherever I am."),
                                     1: _say("Marill", "Hmmmmn.")}, {}),
        "house_piano": room(231, {2: _say("Ace Trainer", "Standing here reminds me of a cold region far away... Will you listen to my song? ...Thank you."),
                                  0: _say("Preschooler", "Pokemon don't freeze in harsh sunlight!"),
                                  1: _say("Litleo", "Gragraaaow!")}, {}),
        "house_bulkup": room(232, {2: _gift("Veteran", ["You! Try! This!"], "TM064", "xy_tm_bulk_up",
                                            ["Bulk Up! Bulks up! The body! To raise! Attack! And Defense!"]),
                                   0: _say("Battle Girl", "Lysandre was my old friend. He wanted to help people in need... until he decided people were the problem."),
                                   3: _say("Veteran", "I don't have Thick Fat, but it weakens Fire and Ice moves. I told you I don't have it!")}, {}),
    },
    scenes=[],
)
# (X's 0 is a hiker passing through; its Gracidea needs a Shaymin with you, the Bisharp trade and Mat Block need checks we
#  don't have: lines only)

# ----------------------------------------------------------------------------------------------------------- Route 20
# Zone 282 (Winding Woods): south from Snowbelle; X's paths loop back on themselves through 29 warps into the zone itself
# (_self_pads, each to its own partner), to the Pokemon Village's gate at the far west.
ROUTE_20 = _self_pads(route(
    282, {2: _ball("Poke Ball in the red flowers", "PROTEIN", "xy_ball_r20_1", name="a Protein"),
          3: _ball("Poke Ball in the dead end", "TM119", "xy_ball_r20_2", name="TM119 (Energy Ball)"),
          4: _ball("Poke Ball up the stairway", "X_ACCURACY", "xy_ball_r20_3", name="an X Accuracy"),
          5: _ball("Poke Ball in the southern dead end", "MEADOW_PLATE", "xy_ball_r20_4", name="the Meadow Plate"),
          6: _ball("Poke Ball by the Berry tree", "PARALYZE_HEAL", "xy_ball_r20_5", name="a Paralyze Heal")},
    {1: ["ROUTE 20", "Winding Woods"], 2: ["ADVANCED TIPS", "You can check your Pokemon's moves right from the PC Box!"],
     3: ["The surface is covered with moss. Touching it feels good somehow."]},
    exits={">": ("SNOWBELLE_CITY", [(113, y) for y in range(6, 11)]), "<": ("POKEMON_VILLAGE", [(3, y) for y in range(92, 97)])},
    trainers={8: ("Poke Fan Corey", 3), 9: ("Poke Fan Roisin", 3), 10: ("Fairy Tale Girl Wynne", 3), 11: ("Twins Nana & Nina", 3),
              13: ("Hex Maniac Desdemona", 3)}), 282)
# (X's 0 / 1 Cut trees and 7 a Berry tree: not on Kalos's maps yet)

# ---------------------------------------------------------------------------------------------------- Pokemon Village
# Zone 318: the hidden village of runaway Pokemon. Wulfric is checking on them when you arrive; the Unknown Dungeon
# (319, Mewtwo) is for Champions only - post-game.
WULFRIC_MEET = {"trigger": {"zone": [58, 21, 58, 23]}, "condition": ["not:xy_wulfric_met"], "flag": "xy_wulfric_met",
                "cast": [{"sheet": "kx_wulfric.png", "from": [56, 22], "to": "player", "stay": True,
                          "lines": ["Wulfric: You know what this place is? Welcome to the Pokemon Village. It's a secret, y'know?",
                                    "Wulfric: Most Pokemon here ran away from bad Trainers. It's a shame how many don't care for their Pokemon.",
                                    "Wulfric: Hmm... your Pokemon sure think highly of you. Hey! You can all come out now - this one's all right!",
                                    "Wulfric: The name's Wulfric. I'm usually over at the Gym in Snowbelle. You came all this way to find me?",
                                    "Wulfric: You have seven Badges already. I'll be waiting for you back at the Gym, then.",
                                    "Wulfric: But spend some time with the Pokemon here before you come by."],
                          "leave": [62, 22]}]}
POKEMON_VILLAGE = route(
    318, {5: [_gift("Espurr", ["Oh! The Pokemon has something in its mouth... Espurr gave you a Chople Berry!"], "CHOPLE_BERRY",
                    "xy_village_chople", ["Espurr: Mya myaow!"], condition=["xy_wulfric_met"]),
              _say("Espurr", "Espurr: Mya... (It hides from you.)", condition=["not:xy_wulfric_met"])],
          2: [_gift("Fletchling", ["Oh! The Pokemon has something in its mouth... Fletchling gave you a Pretty Wing!"], "PRETTY_WING",
                    "xy_village_wing", ["Fletchling: Chi-chiirp!"], condition=["xy_wulfric_met"]),
              _say("Fletchling", "Fletchling: Chiirp... (It hides from you.)", condition=["not:xy_wulfric_met"])],
          0: _say("Furfrou", "Furfrou: Bouaf!"), 1: _say("Furfrou", "Furfrou: Fouaf!"), 4: _say("Espurr", "Espurr: Mya myaow!"),
          3: _say("Snorlax", "A Snorlax lies deep in slumber. Looks like it's having some good dreams!"),
          16: _say("Guard", "This is the Unknown Dungeon! Terrifyingly strong Pokemon live in here. Only Champions may enter!"),
          14: _ball("Poke Ball by the western waterfall", "TM120", "xy_ball_village_1", name="TM120 (Psychic)"),
          11: _ball("Poke Ball east of the river", "MAX_ETHER", "xy_ball_village_2", name="a Max Ether"),
          12: _ball("Poke Ball in the yellow flowers", "FULL_RESTORE", "xy_ball_village_3", name="a Full Restore"),
          13: _ball("Poke Ball atop the waterfall", "PIXIE_PLATE", "xy_ball_village_4", name="the Pixie Plate")},
    {},
    exits={">": ("KALOS_ROUTE_20", [(62, y) for y in range(21, 24)])},
    scenes=[WULFRIC_MEET])
# (X's 6-10 are Cut trees and 15 Wulfric's stand-in (the scene's); its five signs are shared scripts not read)

MAPS.update({"KALOS_ROUTE_18": ROUTE_18, "TERMINUS_CAVE": TERMINUS_CAVE, "COURIWAY_TOWN": COURIWAY, "KALOS_ROUTE_19": ROUTE_19,
             "SNOWBELLE_CITY": SNOWBELLE, "KALOS_ROUTE_20": ROUTE_20, "POKEMON_VILLAGE": POKEMON_VILLAGE})


# ====================================================================================== batch 12: to the League (11-30)
# Zones (X): Route 21 283 (+ 284 the Draco Meteor tutor's house), the League gate 321 (Ace Trainer Robbie's badge check;
# its west door is Route 22's), Victory Road 320 (the way in) and its caves 322-328 (route rooms), Route 22's south side
# (open now: Surf) and the Chamber of Emptiness 350; the Pokemon League 243 (the forecourt) with 244 the Center, 245 the
# castle's walk up, 246 the great hall, 247-250 the four chambers' halls and 251-254 the chambers (Malva, Siebold,
# Wikstrom, Drasna: any order), 255 / 256 the Radiant Chamber (Diantha), 257 the Hall of Fame; then X's parade in
# Lumiose: the Honor of Kalos and AZ's battle (his Floette comes back). X's trainers: xpools.py POOLS["12"].
CHAMP = "beat_kalos_champion"
# (Victory Road cave 5's Dragon Fang, once left out: reached from the ledge above it - 12-14 gap G6, the block at the top)
E4 = [("Malva", 251, 247, "kx_malva.png", [668, 324, 609, 663], [63, 63, 63, 65],
       {"668": ["HYPER-VOICE", "FLAMETHROWER", "WILD-CHARGE", "NOBLE-ROAR"], "324": ["CURSE", "EARTHQUAKE", "STONE-EDGE", "FLAME-WHEEL"],
        "609": ["FLAMETHROWER", "SHADOW-BALL", "CONFUSE-RAY", "CONFIDE"], "663": ["BRAVE-BIRD", "QUICK-ATTACK", "FLARE-BLITZ", "FLAIL"]},
       ["Malva: The hero who brought down big, bad Team Flare. This should be a walk in the park for you, then.",
        "Malva: My flames will reduce your hopes to ash. Come."], "Malva: ...I lost. Even I won't deny it."),
      ("Siebold", 252, 248, "kx_siebold.png", [693, 130, 121, 689], [63, 63, 63, 65],
       {"693": ["WATER-PULSE", "AURA-SPHERE", "DARK-PULSE", "DRAGON-PULSE"], "130": ["WATERFALL", "EARTHQUAKE", "ICE-FANG", "DRAGON-DANCE"],
        "121": ["SURF", "PSYCHIC", "LIGHT-SCREEN", "THUNDERBOLT"], "689": ["RAZOR-SHELL", "CROSS-CHOP", "STONE-EDGE", "X-SCISSOR"]},
       ["Siebold: A chef and a Trainer both craft something from what they're given.",
        "Siebold: Let me serve you a battle you'll never forget."], "Siebold: A feast for the eyes. Thank you."),
      ("Wikstrom", 253, 249, "kx_wikstrom.png", [707, 476, 212, 681], [63, 63, 63, 65],
       {"707": ["DAZZLING-GLEAM", "FLASH-CANNON", "SPIKES", "SWAGGER"], "476": ["EARTH-POWER", "POWER-GEM", "FLASH-CANNON", "SANDSTORM"],
        "212": ["BULLET-PUNCH", "X-SCISSOR", "NIGHT-SLASH", "IRON-HEAD"], "681": ["KINGS-SHIELD", "SACRED-SWORD", "IRON-HEAD", "SHADOW-CLAW"]},
       ["Wikstrom: Well met, challenger! I am Wikstrom of the Elite Four, the knight in steel!",
        "Wikstrom: Let us cross swords - my Pokemon and yours!"], "Wikstrom: Glorious! Your bond is the truest steel."),
      ("Drasna", 254, 250, "kx_drasna.png", [691, 621, 334, 715], [63, 63, 63, 65],
       {"691": ["SURF", "THUNDERBOLT", "DRAGON-PULSE", "SLUDGE-BOMB"], "621": ["REVENGE", "RETALIATE", "DRAGON-CLAW", "CHIP-AWAY"],
        "334": ["COTTON-GUARD", "SING", "MOONBLAST", "DRAGON-PULSE"], "715": ["AIR-SLASH", "SUPER-FANG", "FLAMETHROWER", "DRAGON-PULSE"]},
       ["Drasna: Oh, dear me! A challenger! I'm Drasna of the Elite Four, and my Dragon Pokemon are so excited!"],
       "Drasna: Oh, my! You're simply marvellous!")]
E4_FLAGS = ["xy_e4_" + n.lower() for n, *_r in E4]


def _e4(name, z, hall_z, sheet, team, levels, moves, intro, won):
    flag = "xy_e4_" + name.lower()
    again = "xy_e4r_" + name.lower()   # (this round of rematches: cleared when the Hall of Fame records your team again)
    ch = room(z, {0: [{"text": name, "action": "EVENT", "_look": "sheet:" + sheet, "condition": ["not:" + CHAMP, "not:" + flag],
                       "event": {"lines": intro, "flag": flag,
                                 "battle": {"name": "Elite Four " + name, "class": "ELITE_FOUR", "sprite": name.lower() + ".png",
                                            "team": team, "levels": levels, "movesets": moves, "is_boss_battle": True,
                                            "rewards": {"balls": 6}, "dialogue": {"player_won": [won]}}}},
                      _say(name + " ", "%s: Go on - the others, and the Champion, await." % name, condition=[flag, "not:" + CHAMP],
                           _look="sheet:" + sheet),
                      # (12-01, the encyclopedia's final pass: after the title the Four only talked - the walked League rematch.
                      #  X has no rematch teams: X's own, raised as gym_lobby's League rematch, +17 and at least Lv 70)
                      {"text": name + "  ", "action": "EVENT", "_look": "sheet:" + sheet, "condition": [CHAMP, "not:" + again],
                       "event": {"lines": ["%s: Back again, Champion? Then this time, nothing held back!" % name], "flag": again,
                                 "battle": {"name": "Elite Four " + name, "class": "ELITE_FOUR", "sprite": name.lower() + ".png",
                                            "team": team, "levels": [max(70, lv + 17) for lv in levels], "movesets": moves,
                                            "is_boss_battle": True, "rewards": {"balls": 6}, "dialogue": {"player_won": [won]}}}},
                      _say(name + "   ", "%s: Go on, Champion - the others, and Diantha, are waiting." % name, condition=[CHAMP, again],
                           _look="sheet:" + sheet)]},
              {}, links={hall_z: ("v", "ROOM:" + name.lower() + "_hall")})
    hall = room(hall_z, {}, {}, links={246: ("v", "ROOM:hall"), z: ("^", "ROOM:" + name.lower())})
    return ch, hall


OUTSIDE.update({244: 243, 245: 243})
LEAGUE_ROOMS7 = {}
for _e in E4:
    LEAGUE_ROOMS7[_e[0].lower()], LEAGUE_ROOMS7[_e[0].lower() + "_hall"] = _e4(*_e)
# Malva, if you met her in the Decolore Islands first (their D8, 12-21: what those islands never say is said here)
_ML = LEAGUE_ROOMS7["malva"]["people"]
_ml = next(o for o in _ML if isinstance(o, list) and o[0].get("text") == "Malva") if isinstance(_ML[0], list) else _ML
_met = json.loads(json.dumps(_ml[0]))
_met["condition"].append("decolore_malva_finale")
_met["event"]["lines"] = ["Malva: Well, well. If it isn't my little star from the islands. I did say that I'd be the one smiling.",
                          "Malva: Holo Caster News, the comet, that pretty stone... You've worked it out by now, haven't you? All of it was for Team Flare."] + _met["event"]["lines"][1:]
_ml.insert(0, _met)
# The four chambers' entrances (12-14 gap G2, as X): the lift carries you up from the hall and the chamber comes alive in
# its keeper's type before they speak - a fade as you rise, a tremor, the view moving in on them. Each time you come in,
# till they're beaten (X plays it on every challenge; after the title, the rematch round's flag).
E4_ENTRANCE = {
    "Malva": ["(The lift rises into a chamber of fire. Flames roar up along the walls, one pillar after another...)",
              "(Through the heat haze, Malva watches you arrive.)"],
    "Siebold": ["(The lift rises into a chamber of water. Falls pour down every wall, and the floor ripples like a still pond...)",
                "(Siebold waits at the far side, calm as the water.)"],
    "Wikstrom": ["(The lift rises into a chamber of steel. Rows of blades and shields flash as the lights come up...)",
                 "(At its heart, Wikstrom stands in his armour like a knight of old.)"],
    "Drasna": ["(The lift rises into a chamber of dragons. Great stone dragons loom from the walls, their eyes flaring...)",
               "(Beneath them, Drasna gives you a cheerful wave.)"]}
for _e in E4:
    _n = _e[0]
    for _cond in (["not:" + CHAMP, "not:xy_e4_" + _n.lower()], [CHAMP, "not:xy_e4r_" + _n.lower()]):
        LEAGUE_ROOMS7[_n.lower()].setdefault("scenes", []).append(
            {"trigger": "enter", "every": True, "condition": _cond, "shake": 500,
             "cast": [{"person": _n if _cond[0] != CHAMP else _n + "  ", "fade": 18, "look": [19, 7], "zoom": 1.4, "face": "d",
                       "wait": 20, "lines": list(E4_ENTRANCE[_n])}]})
DIANTHA_FIRST = {"name": "Champion Diantha", "class": "CHAMPION", "sprite": "diantha.png", "team": [701, 697, 699, 711, 706, 282],
                 "levels": [64, 65, 65, 65, 66, 68], "mega": 282, "is_boss_battle": True, "rewards": {"balls": 10},
                 "movesets": {"701": ["FLYING-PRESS", "X-SCISSOR", "POISON-JAB", "SWORDS-DANCE"],
                              "697": ["HEAD-SMASH", "EARTHQUAKE", "CRUNCH", "DRAGON-CLAW"],
                              "699": ["BLIZZARD", "THUNDER", "REFLECT", "LIGHT-SCREEN"],
                              "711": ["TRICK-OR-TREAT", "SHADOW-SNEAK", "PHANTOM-FORCE", "SEED-BOMB"],
                              "706": ["MUDDY-WATER", "FIRE-BLAST", "DRAGON-PULSE", "FOCUS-BLAST"],
                              "282": ["MOONBLAST", "PSYCHIC", "SHADOW-BALL", "THUNDERBOLT"]},
                 "dialogue": {"player_won": ["Diantha: Witnessing the noble spirits of you and your Pokemon in battle has really touched my heart...",
                                             "Diantha: Now I see why the professor wanted Lumiose ready for a new Champion. Come - the Hall of Fame awaits."]}}
LEAGUE_ROOMS7["radiant_hall"] = room(255, {}, {}, links={246: ("v", "ROOM:hall"), 256: ("^", "ROOM:radiant")})
_rh = LEAGUE_ROOMS7["radiant_hall"]   # (X's Radiant Chamber: the square platform at the top of the hall - its ring of step
_rh["art"] = [("".join("c" if c == "^" else c for c in r)) if y == 15 else r for y, r in enumerate(_rh["art"])]   # triggers,
_rh["art"] = [r[:9] + "^" + r[10:] if y == 18 else r for y, r in enumerate(_rh["art"])]   # (6-12, 15-21) - lifts you up to
#  the Champion's chamber: its middle (9, 18) is the way up. X's door warp to 256 at (28, 15) lies in the walled-off part
#  of the zone, so no one could reach it: playthrough STUCK kalos_m20, 11-30.)
LEAGUE_ROOMS7["radiant"] = room(256, {0: [{"text": "Diantha", "action": "EVENT", "_look": "sheet:kx_diantha.png", "condition": ["not:" + CHAMP],
                                           "event": {"lines": ["Diantha: Ah, you've made it! Welcome. I so enjoyed our talk at Cafe Soleil.",
                                                               "Diantha: Now let me see what you and your Pokemon can do - as the Champion of Kalos!"],
                                                     "battle": DIANTHA_FIRST, "flag": CHAMP}},
                                          _say("Diantha ", "Diantha: The Hall of Fame is up the lift behind me. After you, Champion!",
                                               condition=[CHAMP, "not:xy_hall_of_fame"], _look="sheet:kx_diantha.png"),
                                          {"text": "Diantha  ", "action": "EVENT", "_look": "sheet:kx_diantha.png",
                                           "condition": [CHAMP, "xy_home_champion", "world:kalos_story:e4_again", "not:xy_diantha_again"],
                                           "event": {"lines": ["Diantha: You beat all four of them again? Then let's see if you're still the Champion!"],
                                                     "flag": "xy_diantha_again",
                                                     "battle": dict(DIANTHA_FIRST, levels=[max(70, lv + 17) for lv in DIANTHA_FIRST["levels"]],
                                                                    dialogue={"player_won": ["Diantha: Still the Champion - and still wonderful.",
                                                                                             "Diantha: Up the lift with you: the Hall of Fame will record this team too."]})}},
                                          _say("Diantha   ", "Diantha: The Hall of Fame is waiting to record your team, Champion. Up the lift!",
                                               condition=[CHAMP, "xy_diantha_again"], _look="sheet:kx_diantha.png"),
                                          _say("Diantha    ", "Diantha: Beat the Elite Four again, and I'll be glad to battle you once more.",
                                               condition=[CHAMP, "xy_hall_of_fame", "not:world:kalos_story:e4_again", "not:xy_diantha_again"],
                                               _look="sheet:kx_diantha.png")]},
                                  {}, links={255: ("v", "ROOM:radiant_hall")})
_rr = LEAGUE_ROOMS7["radiant"]
HOF_DUE = "hall_of_fame_due_KALOS_POKEMON_LEAGUE"   # (the move-region call waits on it: X's ending - the Hall of Fame, the
_rr["scenes"] = [{"trigger": "enter", "condition": ["not:" + CHAMP, "not:" + HOF_DUE], "flag": HOF_DUE, "cast": [],   # parade, AZ,
                  "call": ["(A great chamber full of light. Long curtains drift in the breeze.)"]}]   # home - plays out first)
_rows = [list(r) for r in _rr["art"]]
_hx, _hy = 19, 12   # (the lift behind Diantha, up to the Hall of Fame: open once she's beaten)
_rows[_hy][_hx] = "g"
_rr["art"] = ["".join(r) for r in _rows]
_rr["exits"]["g"] = "ROOM:hof"
_rr["barred"] = [{"tiles": [[_hx, _hy]], "flag": CHAMP, "look": "unseen", "lines": ["Diantha stands before the lift."]}]
LEAGUE_ROOMS7["hof"] = room(257, {0: _say("Diantha", "Diantha: Your team will be recorded here forever.", _look="sheet:kx_diantha.png")}, {})
_hr = LEAGUE_ROOMS7["hof"]
_rows = [list(r) for r in _hr["art"]]
_by = max(y for y, r in enumerate(_rows) if "." in r)
_bx = sorted(x for x, c in enumerate(_rows[_by]) if c == ".")[len([c for c in _rows[_by] if c == "."]) // 2]
_rows[_by][_bx] = "v"   # (the way back down to Diantha's chamber)
_hr["art"] = ["".join(r) for r in _rows]
_hr["exits"]["v"] = "ROOM:radiant"
_hr["scenes"] = [{"trigger": "enter", "condition": [CHAMP, "not:xy_hall_of_fame"], "flag": "xy_hall_of_fame", "cast": [],
                  "call": ["Diantha: Here we are. This grand chamber is the Kalos region's Hall of Fame.",
                           "Diantha: Your love for your Pokemon, and how they gave everything for you - we'll record it all, right here."],
                  "event": {"scene": "hall_of_fame", "travel": "LUMIOSE_CENTRICO", "lines": ["A few days later... Lumiose City holds a parade."],
                            "flag": "xy_hall_of_fame"}},   # (12-01: set as it runs, as Unova's - the travel ends the scene before
                 #  its own flag, so the parade (it waits on xy_hall_of_fame) never came: no AZ, no way home, no Z-A)
                 {"trigger": "enter", "every": True, "condition": ["xy_diantha_again"], "cast": [],   # (each League rematch won: your
                  "call": ["Diantha: Once more, the Hall of Fame records a Champion's team."],          #  team recorded again - SIDE kalos_s15's
                  "event": {"scene": "hall_of_fame", "clear": ["xy_diantha_again"] + ["xy_e4r_" + n.lower() for n, *_r in E4]}}]   # Charizard)
LEAGUE_ROOMS7["hall"] = room(246, {0: _say("Malva", "Malva: Welcome to the Pokemon League. Beat the four of us, and the Champion will see you.",
                                           condition=["not:xy_e4_malva"], _look="sheet:kx_lady.png")},
                             {}, links={247: ("1", "ROOM:malva_hall"), 248: ("j", "ROOM:siebold_hall"),
                                        249: ("k", "ROOM:wikstrom_hall"), 250: ("l", "ROOM:drasna_hall"), 255: ("q", "ROOM:radiant_hall")})
LEAGUE_ROOMS7["hall"]["barred"] = [{"tiles": [[d["x"] + k, d["y"]] for d in GEO["246"]["doors"] if d["to"] == 255   # (the great
                                              for k in range(max(1, d["w"]))],   # door is 7 tiles wide: only its first was shut)
                                    "until": {"condition": E4_FLAGS}, "look": "unseen",
                                    "lines": ["The great door is shut. Beat all four of the Elite Four first."]}]
LEAGUE_ROOMS7["walk_up"] = room(245, {0: _say("Guard", "The Elite Four specialise in Fire, Water, Steel and Dragon. Take them in any order."),
                                      1: _say("Guard ", "One more step and there's no turning back till you've beaten them all. Ready?")}, {})
_wr = LEAGUE_ROOMS7["walk_up"]
_top = min(y for y, r in enumerate(_wr["art"]) if "." in r[25:40])   # (the walkway's top - not the stray bit of floor top right)
_rows = [list(r) for r in _wr["art"]]
for _x, _c in enumerate(_rows[_top]):
    if _c == "." and 25 <= _x < 40:
        _rows[_top][_x] = "^"   # (the walk's top: into the great hall)
_wr["art"] = ["".join(r) for r in _rows]
_wr["exits"]["^"] = "ROOM:hall"
_hl = LEAGUE_ROOMS7["hall"]
_bot = max(y for y, r in enumerate(_hl["art"]) if "." in r)
_rows = [list(r) for r in _hl["art"]]
for _x, _c in enumerate(_rows[_bot]):
    if _c == ".":
        _rows[_bot][_x] = "v"
_hl["art"] = ["".join(r) for r in _rows]
_hl["exits"]["v"] = "ROOM:walk_up"
LEAGUE_ROOMS7["center"] = room(244, {1: {"text": "Nurse", "action": "HEAL"}, 7: {"text": "Shop", "action": "SHOP"},
                                     0: _say("Ace Trainer", "From here there's no turning back. Stock up!"),
                                     8: _say("Rising Star", "Diantha's a movie star AND the Champion. Can you believe it?"),
                                     9: _say("Veteran", "The Elite Four don't hold back. Neither should you.")}, {})
LEAGUE7 = town(243, {0: _say("Backpacker", "So this is the Pokemon League... the castle at the end of Victory Road.")}, {},
               {244: ("center", "center"), 245: ("house", "walk_up"), 328: ("gate", None, "VICTORY_ROAD_KALOS")}, LEAGUE_ROOMS7)

# ------------------------------------------------------------------------------------------------ the parade, AZ
PARADE = [{"trigger": "enter", "condition": ["xy_hall_of_fame", "not:xy_parade"], "flag": "xy_parade",
           "cast": [{"sheet": "kx_sycamore.png", "from": [55, 79], "to": "player", "stay": True,
                     "lines": ["(Crowds fill Centrico Plaza to cheer the five defenders of Kalos - and its new Champion.)",
                               "Sycamore: For saving Kalos from Team Flare, please accept the Honor of Kalos!"]},
                    {"sheet": "kx_az.png", "from": [40, 70], "to": "player",
                     "lines": ["AZ: ...Wait. You, who stopped the weapon. Battle me. I want to know what a Trainer is."],
                     "then": "event:xy_az_battle"}]}]
PARADE.append({"trigger": {"zone": [0, 0, 255, 255]}, "condition": ["xy_az_battled", "not:xy_floette"], "flag": "xy_floette", "cast": [],
               "call": ["AZ: ...So this is what a Trainer is. I feel free - of the sorrow, and of the man who built the weapon.",
                        "(Something drifts down from the sky... a Floette. AZ's Floette!)",
                        "Sycamore: It was waiting all this time for AZ to become the man it once knew.",
                        "(AZ falls to his knees as his Floette comes home. A Fletchling chirps overhead.)",
                        "{player_name} received the Honor of Kalos!"],
               "event": {"gift_item": {"HONOR_OF_KALOS": 1}, "travel": "VANIVILLE_TOWN"}})
CENTRICO.setdefault("scenes", []).extend(PARADE)
VANIVILLE.setdefault("scenes", []).append(
    {"trigger": "enter", "condition": ["xy_az_battled", HOF_DUE], "flag": "xy_home_champion", "cast": [],
     "call": ["(Home in Vaniville Town at last. Mom has been watching the news all week.)"],
     "event": {"clear": [HOF_DUE]}})

# --------------------------------------------------------------------------------- Route 21, the League gate, Route 22
OUTSIDE.update({284: 283, 322: 320, 350: 285})
ROUTE_21 = route(
    283, {21: _say("Veteran", "Dernière Way. The last road before Victory Road.")},
    {}, exits={">": ("SNOWBELLE_CITY", [(74, 47)]), "^": ("KALOS_LEAGUE_GATE", [(26, 29)])},
    trainers={16: ("Ace Trainer Evan", 3), 17: ("Ace Trainer Mireille", 3), 18: ("Veteran Louis", 3), 19: ("Veteran Trisha", 3),
              20: ("Ace Duo Elina & Sean", 3)},
    rooms={"tutor": room(284, {0: _say("Woman", "My husband teaches only the strongest Dragon moves."),
                               1: {"text": "Black Belt", "action": "EVENT",
                                   "event": {"lines": ["Your Dragon-type Pokemon... let me teach it the ultimate Dragon move: Draco Meteor!"],
                                             "tutor": {"move": "DRACO-METEOR"}}}}, {})},
    inside={})
_door(ROUTE_21, 62, 7, "tutor")
SNOWBELLE["rooms"]["gate_west"] = _door_tiles(SNOWBELLE["rooms"]["gate_west"], 223, 283, "<", "KALOS_ROUTE_21")

ROBBIE = {"text": "Ace Trainer Robbie", "action": "EVENT", "_look": "sheet:kx_ace_m.png", "condition": ["not:xy_robbie"],
          "event": {"requires": ["has_iceberg_badge"], "fail": ["Robbie: Only Trainers with all eight Gym Badges may enter Victory Road."],
                    "lines": ["Robbie: Your total number of Badges is... one, two, three... eight! Then let me test your abilities."],
                    "flag": "xy_robbie", "battle": {"name": "Ace Trainer Robbie", "class": "ACE_TRAINER", "sprite": "acetrainer_m.png",
                                                    "team": [703, 26, 230], "levels": [56, 56, 57], "rewards": {"balls": 4},
                                                    "dialogue": {"player_won": ["Robbie: Fantastic! May your road be filled with joy and success."]}}}}
LEAGUE_GATE = gate(321, {0: [ROBBIE, _say("Ace Trainer Robbie", "Robbie: Victory Road is yours to take. Fantastic!", condition=["xy_robbie"],
                                          _look="sheet:kx_ace_m.png")],
                         1: [_say("Veteran", "Where do you think you're going? Listen up. Taking on challenges may be important.",
                                  "But as for what lies beyond here? You're not ready to tackle that yet.", condition=["not:has_iceberg_badge"]),
                             _say("Veteran", "Victory Road tests everything you've learned on your journey.", condition=["has_iceberg_badge"])]},
                   {"^": ("VICTORY_ROAD_KALOS", [(10, 10)]), ">": ("KALOS_ROUTE_21", [(26, 62)]), "<": ("KALOS_ROUTE_22", [(0, 62)])})
LEAGUE_GATE["barred"] = [{"tiles": [[10, 10]], "flag": "xy_robbie", "look": "unseen",
                          "lines": ["Robbie: Show me your Badges first!"]},
                         # (12-01, as X's step line across the hall at x 25 and its guard, 823: Route 22 reaches the gate early,
                         # but the Veteran keeps you from crossing to Route 21 till you hold all eight Badges)
                         {"tiles": [[20, y] for y in range(61, 67)], "until": {"condition": ["has_iceberg_badge"]}, "look": "unseen",
                          "lines": ["Veteran: Where do you think you're going? You're not ready to tackle what lies beyond here yet."]}]

# Victory Road's caves (route rooms; each of X's warps to another cave is a way there)
VR_ROOMS = {322: "c1", 323: "c2", 324: "c3", 325: "c4", 326: "c5", 327: "c6", 328: "c7"}
VR_CH = {320: "v", 322: "g", 323: "h", 324: "i", 325: "j", 326: "k", 327: "l", 328: "q"}
RIVAL_VR = [{"trigger": {"zone": [37, 11, 39, 11]}, "condition": ["not:xy_vr_rival", cond], "flag": "xy_vr_rival_seen",
             "cast": [{"sheet": sheet, "from": [29, 8], "to": "player", "stay": True,
                       "lines": ["%s: {player_name}. Since Geosenge I've been thinking about what kind of Trainer I want to be." % who,
                                 "%s: I don't want to just win. I want to see how you and your Pokemon think and feel. Battle me!" % who],
                       "then": "event:xy_vr_rival"}]}
            for cond, sheet, who in ((BOY, "kx_serena.png", "Serena"), (GIRL, "kx_calem.png", "Calem"))]


def _vr_room(z, trainers, people=None, scenes=None):
    links = {}
    for d in GEO[str(z)]["doors"]:
        if d["to"] in VR_ROOMS and d["to"] != z:
            links[d["to"]] = (VR_CH[d["to"]], "ROOM:" + VR_ROOMS[d["to"]])
        elif d["to"] == 243:
            links[243] = ("n", "KALOS_POKEMON_LEAGUE")
    rm = room(z, people or {}, {}, links=links, scenes=scenes)
    return _room_trainers(rm, z, trainers) if trainers else rm


VICTORY_ROAD = route(
    320, {}, {}, exits={"v": ("KALOS_LEAGUE_GATE", [(4, 38)])},
    rooms={"c1": _vr_room(322, {6: ("Ace Trainer Alanza", 3), 5: ("Ace Trainer Bence", 3), 7: ("Black Belt Markus", 3),
                                4: ("Battle Girl Veronique", 3)}),
           "c2": _vr_room(323, {4: ("Backpacker Farid", 3)}),
           "c3": _vr_room(324, {9: ("Battle Girl Sigrid", 3), 10: ("Psychic William", 3), 11: ("Black Belt Ander", 3),
                                12: ("Brains & Brawn Arman & Hugo", 3)}),
           "c4": _vr_room(325, {13: ("Fairy Tale Girl Corinne", 3), 14: ("Hex Maniac Raziah", 3)},
                          {0: {"text": "Pokemon Ranger", "action": "EVENT", "_look": "sheet:kx_ranger_f.png",
                               "event": {"lines": ["You look tired. Let me heal your Pokemon!"], "heal": True}}}, RIVAL_VR),
           "c5": _vr_room(326, {7: ("Pokemon Ranger Ralf", 3), 8: ("Pokemon Ranger Petra", 3), 9: ("Veteran Gerard", 3),
                                10: ("Veteran Inga", 3)}),
           "c6": _vr_room(327, {6: ("Artist Vincent", 3), 7: ("Hiker Corwin", 3), 8: ("Ace Trainer Michele", 3)}),
           "c7": _vr_room(328, {0: ("Veteran Timeo", 3), 1: ("Veteran Gilles", 3), 2: ("Veteran Catrina", 3)})})
_door(VICTORY_ROAD, 4, 0, "c1")
_cave_floors(VICTORY_ROAD, "VICTORY_ROAD_KALOS", list(VR_ROOMS.values()))
for _rn in VR_ROOMS.values():   # (X's caves come in parts, each reached by its own warp from another cave)
    VICTORY_ROAD["rooms"][_rn]["parts"] = True
# (X's warps between two caves pair one mouth with one mouth - c3 has two ways to c4, each to its own part of c4. As
#  letters they all led to the middle mouth of the other cave, so the far parts - and c6, c7 and the League - could
#  never be reached: playthrough STUCK kalos_m20, 11-30. Each mouth is now a panel to the tile inside its own partner.)
_VR_NAME = {z: n for z, n in VR_ROOMS.items()}
for _z, _rn in VR_ROOMS.items():
    _rm = VICTORY_ROAD["rooms"][_rn]
    _rows = [list(r) for r in _rm["art"]]
    for _d in GEO[str(_z)]["doors"]:
        if _d["to"] not in VR_ROOMS or _d["to"] == _z:
            continue
        _far = next(e for e in GEO[str(_d["to"])]["doors"] if e["to"] == _z and e["warp"] == _d["to_warp"])
        _fr = VICTORY_ROAD["rooms"][VR_ROOMS[_d["to"]]]["art"]
        _ft = [(_far["x"] + k, _far["y"] + j) for k in range(max(1, _far["w"])) for j in range(max(1, _far["h"]))]
        _mid = _ft[len(_ft) // 2]
        _land = next(((_mid[0] + dx, _mid[1] + dy) for dx, dy in ((0, -1), (0, 1), (-1, 0), (1, 0))
                      if 0 <= _mid[1] + dy < len(_fr) and 0 <= _mid[0] + dx < len(_fr[0]) and (_mid[0] + dx, _mid[1] + dy) not in _ft
                      and _fr[_mid[1] + dy][_mid[0] + dx] in ".X"), _mid)
        for k in range(max(1, _d["w"])):
            for j in range(max(1, _d["h"])):
                _rows[_d["y"] + j][_d["x"] + k] = "1"
                _rm.setdefault("links", {})["%d,%d" % (_d["x"] + k, _d["y"] + j)] = [VR_ROOMS[_d["to"]], _land[0], _land[1]]
    _rm["art"] = ["".join(r) for r in _rows]
    for _ch in [c for c, t in _rm["exits"].items() if str(t).startswith("ROOM:c")]:
        del _rm["exits"][_ch]
LEAGUE_ROOMS7["radiant_hall"]["parts"] = True

# Route 22's south side (open now: Surf), the Chamber of Emptiness, the two Ace Trainers past the river; its east door is
# the League gate's (batch 1 built the north side only, walled from row 35)
NO_BALL.discard((285, 7))   # (Route 22's 7th: the Draco Plate, up the second waterfall)
NO_BALL.discard((285, 8))   # (and its 8th, TM26: past the Strength hollows - gap G6, 12-14)
ROUTE_22 = route(
    285, {2: _say("Rising Star by the trees", "Want to raise a weak Pokemon fast? Put it at the top of your team, then switch it out for a strong one as soon as the battle starts!"),
          3: _say("Rising Star by the bank", "I was Grace's biggest fan, the famous Rhyhorn racer! I followed her races all over the world!"),
          4: _say("Rising Star by the ledge", "See this little ledge? Jump it for a shortcut!",
                  "But it's one way! Hop over by accident and you'll have to go the long way back."),
          5: _ball("Poke Ball between the ledges", "SUPER_POTION", "xy_ball_route22_1", name="a Super Potion"),
          6: _ball("Poke Ball by the west exit", "ELIXIR", "xy_ball_route22_2", name="an Elixir")},
    {1: ["ROUTE 22", "Detourner Way"], 4: ["TRAINER TIPS", "In battle, check your moves' power and accuracy before you choose!"]},
    edges={53: "SANTALUNE_CITY"}, exits={">": ("KALOS_LEAGUE_GATE", [(66, y) for y in range(25, 30)])},
    trainers={13: ("Lass Elin", 3), 14: ("Lass Elsa", 3), 16: ("Rising Star Loic", 3), 17: ("Rising Star Louise", 3),
              18: ("Schoolboy Rabbie", 3), 19: ("Schoolgirl Mackenzie", 3), 15: ("Ace Trainer Hilde", 3),
              20: ("Ace Trainer Adelbert", 3)},   # (past the waterfall, where X has him: gap G6, 12-14)
    rooms={"chamber": room(350, {}, {})})
_door(ROUTE_22, 64, 44, "chamber")
# (12-14 gap G6) Down the waterfall, X's three Strength boulders and the three hollows they fill (its grid's 0x30 squares):
# walk into a boulder with Strength and it rolls into its hollow, filling it - the way over to TM26 (Earthquake), and the
# hidden Max Elixir in the bush beside the south-east one. Each boulder with the hollow nearest it.
_R22_HOLLOWS = {(62, 67): [(59, 67), (60, 67), (59, 68), (60, 68)], (62, 69): [(67, 70), (68, 70), (67, 71), (68, 71)],
                (72, 68): [(67, 64), (68, 64), (67, 65), (68, 65)]}
for _i, (_b, _hole) in enumerate(sorted(_R22_HOLLOWS.items())):
    _f = "xy_r22_boulder_%d" % _i
    for _x, _y in _hole + [_b]:
        ROUTE_22["art"][_y] = ROUTE_22["art"][_y][:_x] + "." + ROUTE_22["art"][_y][_x + 1:]
    ROUTE_22.setdefault("barred", []).extend([
        {"tiles": [list(_b)], "look": "ow:pt:rock", "until": {"flag_condition": _f},
         "lines": ["A big boulder. A Pokemon with STRENGTH could move it."],
         "open_with": {"condition": ["has_item:HM_STRENGTH"], "flag": _f,   # (the route walker's way: dungeon.py)
                       "lines": ["Your Pokemon used STRENGTH!", "The boulder rolled into the hollow and filled it!"]}},
        {"tiles": [list(t) for t in _hole], "look": "unseen", "until": {"flag_condition": _f},
         "lines": ["A deep hollow in the ground. Something heavy could fill it..."]}])

MAPS.update({"KALOS_ROUTE_22": ROUTE_22, "KALOS_ROUTE_21": ROUTE_21, "KALOS_LEAGUE_GATE": LEAGUE_GATE, "VICTORY_ROAD_KALOS": VICTORY_ROAD,
             "KALOS_POKEMON_LEAGUE": LEAGUE7})



# ===================================================================================================== batch 13 (11-30)
# The post-game, part 1: the TMV to Kiloude City (your rival's battle and the Absolite), the legends' lairs - Mewtwo in
# the Unknown Dungeon, Zygarde in Terminus Cave's depths (X's own 3D field models, prop_xy_150 / 718), the Kanto bird of
# your starter's line in the Sea Spirit's Den - and the other version's legend in Team Flare's old chamber. From
# Bulbapedia's X and Y walkthrough Parts 16 and 17; X's own people, lines and trainers.
# Built a batch ahead of the League (batch 12): Champion is batch 7's own CHAMPION flag (beat_kalos_champion), which the
# League sets at the Hall of Fame.
LOOK.update({4119: "mon:150", 4098: "mon:718"})
OUTSIDE.update({234: 233, 235: 233, 236: 233, 237: 233, 238: 233, 239: 233, 240: 233})

# ------------------------------------------------------------------------------------------- the TMV (Lumiose Station)
_STATION = LUMIOSE_NORTH_E["rooms"]["station"]
_STATION["people"] = [dict(_gift("Professor Sycamore", [
    "Sycamore: So, {player_name}, how was your parade?",
    "Sycamore: I called you here to hand you a pass to Kiloude City, down in southern Kalos - a perfect place to hone your skills.",
    "Sycamore: Scan it at the orange machine to ride the TMV high-speed rail. Have a wonderful trip!"], "TMV_PASS", "xy_tmv_pass",
    ["Sycamore: Kiloude City awaits! Have a wonderful trip!"], condition=[CHAMPION]), _look="sheet:kx_sycamore.png")
    if isinstance(o, dict) and o.get("text") == "Professor Sycamore" else o for o in _STATION["people"]]
_K_LAND = [5, 42]   # (Kiloude's street below its station's door)
# (12-14 gap G3, as X: the Kanto bird of your starter's line meets you on your way out with the TMV Pass - and flees, to
#  roam Kalos: roamers "flee")
for _st, _pid, _name in ((650, 144, "Articuno"), (653, 145, "Zapdos"), (656, 146, "Moltres")):
    _STATION.setdefault("scenes", []).append({
        "trigger": {"zone": [0, 0, 255, 255]}, "condition": [CHAMPION, "xy_tmv_pass", "world:kalos_story:starter:%d" % _st,
                                                            "not:xy_bird_met"],
        "flag": "xy_bird_met", "shake": 400, "cast": [],
        "call": ["(A great cry rings out over the station - and a shadow sweeps past the glass roof!)",
                 "(It's %s! The legendary bird circles once... then it wheels away over Lumiose.)" % _name],
        "event": {"world": "roamers", "flee": _pid}})
_add_person(_STATION, 9, 16, {"text": "TMV pass scanner", "action": "EVENT", "condition": ["world:kalos_story:item:TMV_PASS"],
                              "_look": "sheet:kx_clerk.png",
                              "event": {"world": "kalos_story", "cab": [["Kiloude City (TMV)", "KILOUDE_CITY"] + _K_LAND], "free": True}})

# ----------------------------------------------------------------------------------------------------- Kiloude City
# Zone 233: the city in the south; 234 the Pokemon Center (the Judge), 235 the Petal Blizzard fan, 236 Kiloude Station
# (the TMV back to Lumiose), 237 Ace Trainer Anton (X's trainer 574), 238 the Sky Drop house, 239 the ex-Flare punks
# (DNA Splicers), 240 the Flash Cannon house. The Battle Maison (241) and the Friend Safari (355) stay shut: the Maison
# was dropped for good (SWEEP 1a.5), the Safari needs other players' Friend Codes (parked).
KILOUDE_RIVAL = {"flag": "xy_kiloude_rival_battled", "battle": {   # (X's trainers 519-521 / 593-595's level-up)
    "name": "{rival_name}", "class": "RIVAL", "sprite": "{rival_character}", "team": [678, 135, 334, 36, 359, 655],
    "levels": [66, 66, 67, 68, 68, 70], "is_boss_battle": True, "rewards": {"balls": 6},
    "team_choice": {"650": [678, 135, 334, 36, 359, 655], "653": [678, 136, 334, 36, 359, 658], "656": [678, 134, 334, 36, 359, 652]},
    "movesets": {"678": ["PSYCHIC", "FAKE-OUT", "DISARMING-VOICE", "SHADOW-BALL"], "135": ["THUNDER", "DOUBLE-KICK", "QUICK-ATTACK"],
                 "136": ["FIRE-BLAST", "BITE", "QUICK-ATTACK"], "134": ["HYDRO-PUMP", "AURORA-BEAM", "QUICK-ATTACK"],
                 "334": ["DRAGON-PULSE", "DAZZLING-GLEAM", "CONFIDE"], "36": ["MOONBLAST", "METEOR-MASH", "FOCUS-BLAST", "SING"],
                 "359": ["SLASH", "SWORDS-DANCE", "QUICK-ATTACK", "NIGHT-SLASH"], "655": ["PSYCHIC", "FIRE-BLAST", "SHADOW-BALL"],
                 "658": ["HYDRO-PUMP", "DARK-PULSE", "ICE-BEAM"], "652": ["WOOD-HAMMER", "BRICK-BREAK", "BODY-SLAM"]},
    "dialogue": {"player_won": ["{rival_name}: When we set out, I thought being different from everyone mattered. It doesn't, does it?"],
                 "player_lost": ["{rival_name}: My new partner surprised you, didn't it?"]}},
    "lines": ["{rival_name}: {player_name}! Battle with me! My new partner can do something that'll really surprise you!"],
    "done": ["{rival_name}: Let's battle again sometime!"]}
KILOUDE_RIVAL_OPTS = [{"text": "Rival", "action": "EVENT", "_look": "sheet:" + sheet, "event": KILOUDE_RIVAL,
                       "condition": [cond, CHAMPION, "not:xy_kiloude_rival_battled"]} for cond, sheet, _w in _RIVALS] + [
    dict(_gift("Rival", ["{rival_name}: This is for you! I found two Absolite - I wanted to share one with you.",
                         ], "ABSOLITE", "xy_absolite",
               ["{rival_name}: Let's battle again someday - champion to champion!"], condition=[cond, "xy_kiloude_rival_battled"]),
         _look="sheet:" + sheet) for cond, sheet, _w in _RIVALS]
KILOUDE_FAN = {"trigger": "enter", "condition": [CHAMPION, "not:xy_vs_recorder"], "flag": "xy_vs_recorder",
               "cast": [{"person": "Monsieur",
                         "lines": ["Monsieur: You wouldn't happen to be {player_name}, would you? I saw you in the parade!",
                                   "Monsieur: I'm so grateful to you for stopping Team Flare! Please take this small token of my thanks.",
                                   "{player_name} received the Vs. Recorder!"],
                         "then": "event:xy_vs_recorder"}]}
KILOUDE = town(
    233, {2: KILOUDE_RIVAL_OPTS,
          1: _say("Monsieur", "Use the Vs. Recorder to record your battles - with friends, or in the special facilities!"),
          0: _say("Artist", "I need inspiration - a girl in pastel lace, or a boy in a vividly coloured hat! ...Right now I'm having the best slump."),
          4: _say("Rising Star", "The more battles I have, the more I want to try... I need more hours in the day!"),
          5: _say("Ace Trainer", "The Friend Safari is odd. Different Pokemon show up in mine and my friend's."),
          6: _say("Ace Trainer", "In the Battle Maison, you can team up with friends for a Multi Battle!"),
          7: _say("Ace Trainer", "I came to the Battle Maison to pile up Battle Points and trade them for items!"),
          3: _ball("Poke Ball east of the Battle Maison", "NUGGET", "xy_ball_kiloude_1", name="a Nugget")},
    {8: ["KILOUDE CITY", "A kind, sweet, and exquisite city."], 9: ["FRIEND SAFARI", "Friend codes bring new surprises!"],
     10: ["KILOUDE STATION"], 11: ["BATTLE MAISON", "Run by four fabulous sisters."]},
    {234: ("center", "center"), 235: ("house", "house_petal"), 236: ("house", "station"), 237: ("house", "house_anton"),
     238: ("house", "house_skydrop"), 239: ("house", "house_punks"), 240: ("house", "house_cannon")},
    rooms={
        "center": room(234, {1: {"text": "Nurse", "action": "HEAL"}, 7: {"text": "Shop", "action": "SHOP"},
                             8: {"text": "Shop ", "action": "SHOP"},
                             10: _say("The Judge", "I'm the Judge. I've seen countless Pokemon pass through this Center. Every one of them had potential."),
                             0: _say("Pokemon Breeder", "Pokemon in the Friend Safari are known for uncommon Abilities."),
                             11: _say("Veteran", "Isn't it nice how you can take on the Battle Maison at your own pace?")}, {}),
        "house_petal": room(235, {0: _say("Hex Maniac", "I'm really a superstar, but my look needs pizzazz! Maybe Petal Blizzard... Wouldn't that be dazzling?")}, {}),
        "station": room(236, {0: _gift("Schoolgirl", ["You have a Pokedex! Quiz: royal ladies once carried a Spritzee instead of what?",
                                                      "Perfume! You're correct! This is the prize!"], "MAX_REVIVE", "xy_kiloude_quiz",
                                       ["I'm expanding my world by imagining all sorts of things from my Pokedex!"]),
                              1: _say("Gentleman", "The TMV runs on electricity. We owe it to the Kalos Power Plant!")},
                        {4: ["It's a TMV pass scanner."], 3: ["It's a TMV timetable."], 2: ["It's a TMV ticket dispenser."]},
                        extra_people=[(11, 51, {"text": "TMV pass scanner", "action": "EVENT", "_look": "sheet:kx_clerk.png",
                                                "event": {"world": "kalos_story", "free": True,
                                                          "cab": [["Lumiose City (TMV)", "LUMIOSE_NORTH_EAST"] + _door_spot(LUMIOSE_NORTH_E, 66, 109)]}})]),
        "house_anton": room(237, {0: {"text": "Ace Trainer Anton", "action": "EVENT", "_look": "sheet:kx_ace_m.png", "event": {
            "lines": ["Anton: You look like you know a lot! Ground moves can't hit Levitate... unless you pass it an Iron Ball,",
                      "Anton: or use Smack Down, or Gravity, or Gastro Acid, or a Mold Breaker. Now I'm ready for any of it!",
                      "Anton: Well? Do you dare battle my invincible Pokemon with Levitate?"],
            "flag": "xy_anton_battled", "done": ["Anton: In real battles, things never go quite as smoothly as you expect..."],
            "battle": {"name": "Ace Trainer Anton", "class": "ACE_TRAINER", "sprite": "acetrainer_m.png", "team": [110, 437, 604],
                       "levels": [65, 65, 66], "rewards": {"balls": 4},
                       "movesets": {"110": ["SLUDGE-BOMB", "DARK-PULSE", "SHADOW-BALL", "PROTECT"],
                                    "437": ["GRAVITY", "IMPRISON", "PSYCHIC", "GRASS-KNOT"],
                                    "604": ["GASTRO-ACID", "THUNDERBOLT", "FLAMETHROWER", "FLASH-CANNON"]},
                       "dialogue": {"player_won": ["Anton: Or maybe you're just that strong."]}}}}}, {}),
        "house_skydrop": room(238, {2: _gift("Pokemon Ranger", ["Take an opponent's good moves and make them your own. Here - Sky Drop!"],
                                             "TM278", "xy_tm_sky_drop", ["Sky Drop carries the target up one turn and drops it the next."]),
                                    0: _say("Rising Star", "Did you eat at a restaurant in Lumiose? Eating means taking energy to live from another living thing."),
                                    3: _say("Beauty", "I've got tons of friends for the Friend Safari! Me, myself, I..."),
                                    1: _say("Espurr", "Nowah!")}, {}),
        "house_punks": room(239, {0: [_gift("Punk Girl", ["That's Kyurem! Then, take these... DNA Splicers!"], "DNA_SPLICERS",
                                            "xy_dna_splicers", ["Kyurem can fuse with Reshiram or Zekrom using those!"],
                                            condition=["party_has:646"]),
                                      _say("Punk Girl", "The Pokemon Kyurem... doesn't anyone have it?", condition=["not:party_has:646", "not:xy_dna_splicers"])],
                                  1: _say("Team Flare Grunt", "You're--?! Our secret HQ went up in flares because of you!",
                                          "In the end, I think the world'd be pretty dull if everyone was all the same.")}, {}),
        "house_cannon": room(240, {1: _gift("Preschooler", ["Take this! Flash Cannon! I can't use this TM, so I'll give it to you."], "TM093",
                                            "xy_tm_flash_cannon", ["Flash Cannon! Pew pew!"]),
                                   0: _say("Scientist", "How's your Pokedex? Kiloude's grass hides Pokemon you won't see anywhere else in Kalos."),
                                   3: _say("Beauty", "Tonight I'll put all my skill into a Cinnabar-style hamburger steak."),
                                   2: _say("Litleo", "Goooff.")}, {}),
    },
    scenes=[KILOUDE_FAN],
)
KILOUDE["landings"] = [_K_LAND]   # (no road out: the TMV and Fly - where you step off the train)

# --------------------------------------------------------------------------------------------- the legends' lairs
# Each lair is a place of its own with its legend asleep on its tile (area_boss + boss_spot, as Route 7's Snorlax), drawn
# by X's own field model in the live view. Champions only (the guards / the Ace Trainer stand aside after the League).
UNKNOWN_DUNGEON = route(
    319, {0: [_gift("Something sparkling", ["You found %s!" % name], key, "xy_mewtwonite", ["Nothing else here."],
                    condition=["world:kalos_story:version_%s" % v, "xy_mewtwo"])
              for v, key, name in (("x", "MEWTWONITE_X", "Mewtwonite X"), ("y", "MEWTWONITE_Y", "Mewtwonite Y"))]},
    {}, exits={"v": ("POKEMON_VILLAGE", [(8, 24)])}, boss_spot=[8, 8])
TERMINUS_DEPTHS = route(
    346, {1: _ball("Poke Ball in the northwest tunnel", "GRISEOUS_ORB", "xy_ball_tc_11", name="the Griseous Orb"),
          2: _ball("Poke Ball in the southwest tunnel", "ADAMANT_ORB", "xy_ball_tc_12", name="the Adamant Orb"),
          3: _ball("Poke Ball in the southeast tunnel", "LUSTROUS_ORB", "xy_ball_tc_13", name="the Lustrous Orb")},
    {}, exits={"v": ("TERMINUS_CAVE", [(39, 59)])}, boss_spot=[36, 22])
for _m in (UNKNOWN_DUNGEON, TERMINUS_DEPTHS):   # (X's filler round the lairs: the tall-grass code, no floor - shut)
    _m["art"] = [r.replace('"', "c") for r in _m["art"]]
# (X's 0 in the depths is Zygarde itself, on its hill - the boss_spot)

# the Pokemon Village's guard steps aside for Champions; the Unknown Dungeon's way in (X's warp at 32, 7)
_PV = POKEMON_VILLAGE
_PV["people"] = [o for o in _PV["people"] if not (isinstance(o, dict) and o.get("text") == "Guard")]
_open(_PV, [(32, 8)])
_open(_PV, [(32, 7)], "^")
_PV["exits"]["^"] = "UNKNOWN_DUNGEON"
_PV.setdefault("barred", []).append({"tiles": [[32, 8]], "until": {"flag_condition": CHAMPION}, "look": "sheet:kx_waitress.png",
                                     "lines": ["This is the Unknown Dungeon! Terrifyingly strong Pokemon live in here.",
                                               "Only recognised Champions of the Pokemon League may enter!"]})
# Terminus Cave 1F: X's Ace Trainer stands aside for Champions; the door down to the depths (X's warp at 56, 5)
_TC1 = TERMINUS_CAVE["rooms"]["1f"]
_open(_TC1, [(56, 5)], "n")
_TC1["exits"]["n"] = "TERMINUS_DEPTHS"
_TC1.setdefault("barred", []).append({"tiles": [[56, 5]], "until": {"flag_condition": CHAMPION}, "look": "unseen",
                                      "lines": ["Ace Trainer: It must be dangerous to go further ahead, unless you're as strong as the Champion."]})

# ------------------------------------------------------------------------------------------- the Sea Spirit's Den
# Zone 351, in the middle of Azure Bay (X's warp at 60, 59). X: the bird of your starter's line roams Kalos after you
# meet Sycamore at Lumiose Station, then settles here. 12-14 gap G3, as X: as you leave the station with the TMV Pass it
# swoops in and flees, then roams Kalos's routes (src/world/roamers.py); after 11 meetings it settles here
# (xy_kanto_bird_den) and waits to battle. Chespin's line -> Articuno, Fennekin's -> Zapdos, Froakie's -> Moltres. X
# keeps no field model for them (it loads the battle model): drawn as their sprites.
BIRDS = [(650, 144, "Articuno"), (653, 145, "Zapdos"), (656, 146, "Moltres")]
SEA_SPIRITS_DEN = route(
    351, {0: [{"text": name, "action": "BOSS", "color": "RED", "_look": "mon:%d" % pid,
               "condition": [CHAMPION, "xy_kanto_bird_den", "world:kalos_story:starter:%d" % st,
                             {"any": ["not:xy_kanto_bird", "legend_back:xy_kanto_bird"]}],
               "boss": {"id": pid, "name": name, "level": 70, "victory_flag": "xy_kanto_bird"}} for st, pid, name in BIRDS]},
    {}, exits={"v": ("AZURE_BAY", [(10, 13)])})
_open(AZURE_BAY, [(60, 59)], "n")
AZURE_BAY["exits"]["n"] = "SEA_SPIRITS_DEN"

# ------------------------------------------------------------------------- the other version's legend (Jordan 11-30)
# (questions/KALOS.md 19: your version's legend in the story; the other in the post-game - here, in Team Flare's old
#  chamber under Geosenge, once you're Champion: Yveltal in X, Xerneas in Y, Lv. 50 as your own)
_CH = HQ["rooms"]["chamber"]
for _o in _CH["people"]:
    if isinstance(_o, list) and _o and _o[0].get("action") == "BOSS":
        for v, (pid, name, _what) in LEGEND.items():
            _o.append({"text": name + " ", "action": "BOSS", "color": "RED", "_look": "mon:%d" % pid,
                       "condition": ["world:kalos_story:version_%s" % ("y" if v == "X" else "x"), CHAMPION, "xy_legend_caught",
                                     {"any": ["not:xy_other_legend", "legend_back:xy_other_legend"]}],
                       "boss": {"id": pid, "name": name, "level": 50, "victory_flag": "xy_other_legend"}})

MAPS.update({"KILOUDE_CITY": KILOUDE, "UNKNOWN_DUNGEON": UNKNOWN_DUNGEON, "TERMINUS_DEPTHS": TERMINUS_DEPTHS,
             "SEA_SPIRITS_DEN": SEA_SPIRITS_DEN})

# ------------------------------------------------------------------------------------- the Looker Bureau (batch 13)
# Bulbapedia's X and Y walkthrough Part 16, "Looker Bureau", chapter by chapter, X's own people and trainers (X's
# trainers 496-518): the Bureau is batch 7's vacant storefront by Rouge Plaza (127); the back alley off South Boulevard
# (152) and North Boulevard's three alleys (153-155) are rooms of their boulevards; the hidden floor under Lysandre Cafe
# (102, Lysandre Labs' twin, and its back room 103) is a place of its own, reached by the Labs' lift with Malva.
# X's models: 38 Looker, 157 Essentia, 158 Emma, 4109 Mimi (Espurr), 28 Xerosic. Looker's sheet: Platinum's (pt_icpo).
LOOK.update({38: "pt_icpo.png", 157: "kx_essentia.png", 158: "kx_emma.png", 28: "kx_xerosic.png"})
OUTSIDE.update({152: 63, 153: 65, 154: 65, 155: 66, 103: 102})
LK = ["xy_looker_%d" % n for n in range(9)]   # (the chapters' steps, in order)
TICKETS = ["xy_looker_ticket_%d" % n for n in range(1, 6)]


def _lk_battle(name, cls, sprite, team, levels, won, moves=None, **kw):
    b = {"name": name, "class": cls, "sprite": sprite, "team": team, "levels": levels, "rewards": {"balls": 4},
         "dialogue": {"player_won": [won]}}
    if moves:
        b["movesets"] = moves
    b.update(kw)
    return b


def _lk_fight(text, look, lines, flag, battle, cond, done=None):
    o = {"text": text, "action": "EVENT", "condition": list(cond) + ["not:" + flag],
         "event": {"lines": lines, "flag": flag, "battle": battle, "done": done or ["..."]}}
    if look:
        o["_look"] = look
    return o


def _add_room(town_map, z, door_xy, name, rm):
    """A room more on a built town (a boulevard's alley): its door tile, the way in, the room. On the rail boulevards X's
    warp can sit a tile or two off the walked strip: the door goes on the nearest wall tile beside the street."""
    x, y = door_xy
    rows = [list(r) for r in town_map["art"]]
    h, w = len(rows), len(rows[0])
    side = lambda a, b: any(0 <= b + j < h and 0 <= a + i < w and rows[b + j][a + i] == "." for i, j in ((0, 1), (0, -1), (1, 0), (-1, 0)))   # noqa: E731
    if not side(x, y):
        x, y = min(((a, b) for b in range(max(0, y - 6), min(h, y + 7)) for a in range(max(0, x - 6), min(w, x + 7))
                    if rows[b][a] == "c" and side(a, b)), key=lambda t: abs(t[0] - x) + abs(t[1] - y))
    rows[y][x] = "D"
    town_map["art"] = ["".join(r) for r in rows]
    town_map.setdefault("inside", {})["%d,%d" % (x, y)] = name
    town_map.setdefault("rooms", {})[name] = rm


def _ticket(n, where):
    return {"text": "Something sparkling", "action": "EVENT", "no_tag": True, "_look": "sheet:b2_item_ball.png",
            "condition": [LK[1], "not:" + TICKETS[n - 1]],
            "event": {"lines": ["You found a Looker Ticket! (%s)" % where], "gift_item": {"LOOKER_TICKET": 1}, "flag": TICKETS[n - 1]}}


# The Bureau (127): Looker's office. Each chapter starts here.
LOOKER = [
    {"text": "Looker", "action": "EVENT", "condition": [CHAMPION, "xy_home_champion", "not:" + LK[1]],   # (X's case opens once you're home)
     "event": {"lines": ["Looker: Ah, the new Champion - the hero who stopped Team Flare! I am a detective. My name is... Looker.",
                         "Looker: Become my assistant! But a rookie must prove themself: five Looker Tickets are hidden around Lumiose.",
                         "Looker: My notebook on the desk has hints. A sparkle marks each one: Prism Tower, a cafe, the museum, the station, the hotel."],
               "flag": LK[1]}},
    _say("Looker", "Looker: Five Looker Tickets, assistant: Prism Tower, a cafe, the museum, the station, the hotel. A sparkle marks each.",
         condition=[LK[1], {"any": ["not:" + t for t in TICKETS]}]),
    {"text": "Looker", "action": "EVENT", "condition": TICKETS + ["not:" + LK[2]],
     "event": {"lines": ["Looker: All five Looker Tickets! Splendid work, assistant!",
                         "Looker: Your next case: children playing in the back alley off South Boulevard, by Restaurant Le Nah, instead of studying.",
                         "Looker: Their parents are worried. Investigate!"], "flag": LK[2]}},
    _say("Looker", "Looker: The back alley off South Boulevard, by Restaurant Le Nah. Investigate!", condition=[LK[2], "not:" + LK[3]]),
    {"text": "Looker", "action": "EVENT", "condition": [LK[4], "not:" + LK[5]],
     "event": {"lines": ["(A woman comes in, speaking a language Looker can't follow. He dashes off to make her some tea.)",
                         "(Mimi's psychic power lets you hear Emma's and the woman's thoughts: her Pokemon were stolen in Lumiose Station.)",
                         "Emma: It must be the Lumiose Gang... Looker's run off after them - and he has no Pokemon of his own! Please help him!"],
               "flag": LK[5]}},
    {"text": "Looker", "action": "EVENT", "condition": ["xy_looker_gang_3", "not:" + LK[6]],
     "event": {"lines": ["Looker: Emma keeps running off on her own... I am worried.",
                         "(Your Holo Caster chimes: someone broke into the Lumiose Museum and defaced a painting. And Poke Balls are being stolen in the alleys - after a battle.)",
                         "Looker: A sting! You battle the thief in an alley; I hide, and seize them when they try to steal. North Boulevard's alleys, both, then South Boulevard's."],
               "flag": LK[6]}},
    {"text": "Looker", "action": "EVENT", "condition": ["xy_looker_sting_3", "not:" + LK[7]],
     "event": {"lines": ["Looker: The thief, Essentia... it IS Emma, in a suit. Mimi knew her. And she hurt me protecting Mimi.",
                         "Looker: Take the day off, assistant. I am going to the hospital... (He isn't. He means to seek help from an unpleasant source.)",
                         "(Later, Emma calls you back. Looker's gone, and a butler has come to the Bureau.)"],
               "flag": LK[7]}},
]
CHALMERS = _lk_fight("Butler Chalmers", "sheet:kx_butler.png",   # (12-11: named, as his battle - the hub's notes)
                     ["Chalmers: I have a request for you - but first, allow me to verify your strength."], "xy_looker_chalmers",
                     _lk_battle("Butler Chalmers", "BUTLER", "gentleman.png", [628], [62],   # (X's trainer 506)
                                "Chalmers: Formerly of Team Flare. My mistress awaits you in Hotel Richissime's Royal Suite. Go at once."),
                     [LK[7]], done=["Chalmers: Hotel Richissime, 5F - the Royal Suite. She is impatient."])
ESSENTIA_WEEKLY = _lk_fight("Essentia", "sheet:kx_essentia.png",
                            ["Emma: Oh, {player_name}! I just finished a job. With the suit and Xerosic's Pokemon, I can handle any request!",
                             "Emma: How about a battle? Here I come!"], "xy_essentia_rematch",
                            _lk_battle("Essentia", "PKMN_TRAINER", "scientist.png", [169, 687], [73, 75],   # (X's trainer 515)
                                       "Emma: Hehehe... That was great! You really are a Champion!"),
                            [LK[8]], done=["Emma: Hehehe... I'll beat you next time!"])
BUREAU = room(127, {4: ESSENTIA_WEEKLY,
                    5: [_say("Emma", "Emma: Looker... the International Police? He bought the whole building for us. Mimi and I live here now.",
                             condition=[LK[8]]),
                        _say("Emma", "Emma: Mimi and I live here now, thanks to Looker.", condition=["xy_looker_mimi", "not:" + LK[8]])],
                    6: [{"text": "Mimi", "action": "EVENT", "condition": ["xy_looker_xerosic", "not:" + LK[8]],
                         "event": {"lines": ["(Mimi brings a letter from Looker.)",
                                             "Looker: \"I am a member of the International Police. The case is closed - I must leave Kalos.",
                                             "I leave you my codename, 'Looker'. Emma, Mimi: I bought this building. Live here, rent-free.\"",
                                             "(Emma runs out to find him, Mimi behind her. At Lysandre Cafe, Xerosic and Looker wait.)",
                                             "Xerosic: I concede. Emma - the Expansion Suit, without its remote control. And my Pokemon. Keep the peace.",
                                             "Looker: Emma is the head of the Looker Bureau now. Farewell, assistant!"],
                                   "flag": LK[8]}},
                        _say("Mimi", "Mimi: Myaow!", condition=["xy_looker_mimi", {"any": ["not:xy_looker_xerosic", LK[8]]}])],
                    7: LOOKER,
                    10: CHALMERS},
              {6: ["Looker's notebook: \"Five tickets - Prism Tower, a cafe, the museum, the station, the hotel. Look for the sparkle.\""],
               7: ["Looker and a bluish-purple Pokemon are in the photo."]})
LUMIOSE_PLAZAS["rooms"]["vacant"] = BUREAU
LUMIOSE_PLAZAS.setdefault("scenes", []).append(
    {"trigger": "enter", "condition": [CHAMPION, "xy_home_champion", "not:" + LK[0]], "flag": LK[0], "cast": [],   # (after going home, as X)
     "call": ["(Your Holo Caster chimes: a Holo Clip from someone who won't give a name.)",
              "???: New Champion... come to the Looker Bureau, by Rouge Plaza. I have a proposal."]})

# the five Looker Tickets (X's sparkles: Prism Tower's plaza, a North Boulevard cafe, the museum, the station, the hotel)
_add_person(CENTRICO, *_near_open(CENTRICO, 50, 60), _ticket(1, "by Prism Tower"))
for _n, (_rn, _where) in enumerate((("cafe_action", "in the cafe where people rest"), ("museum", "among the art"),
                                    ("station", "in the station"), ("hotel", "in the hotel lobby")), 2):
    _r = LUMIOSE_NORTH_E["rooms"][_rn]
    _add_person(_r, *_near_open(_r, _r["art"][0].__len__() // 2, len(_r["art"]) // 2), _ticket(_n, _where))

# the back alley off South Boulevard (152): the kids' secret base, Emma and Mimi
_KIDS = {0: ("Preschooler Natalie", "PRESCHOOLER", "preschooler_f.png", [220, 438], [53, 53]),
         1: ("Preschooler Lily", "PRESCHOOLER", "preschooler_f.png", [174], [55]),
         4: ("Schoolgirl Callie", "SCHOOL_KID", "school_kid_f.png", [78, 99, 542], [53, 53, 53]),
         3: ("Schoolboy Macon", "SCHOOL_KID", "school_kid_m.png", [442], [56])}
_KID_FLAGS = ["xy_looker_kid_%d" % n for n in _KIDS]
ALLEY_S = room(152, {**{n: _lk_fight(name, None, ["%s: This is our secret base! No grown-ups' helpers allowed!" % name], "xy_looker_kid_%d" % n,
                                       _lk_battle(name, cls, spr, team, lv, "%s: Aww... go on, then." % name), [LK[2]])
                          for n, (name, cls, spr, team, lv) in _KIDS.items()},
                         5: _say("Emma", "Emma: ...This is our home. Mine and Mimi's.", condition=[LK[2]]),
                            8: _say("Looker", "Looker: Mimi is hiding in one of North Boulevard's alleys, assistant!", condition=[LK[3], "not:xy_looker_mimi"]),
                            6: _lk_fight("Suspicious Lady", "sheet:kx_beauty_t.png", ["???: My, my. A battle, darling?"], "xy_looker_sting_3",
                                         _lk_battle("Suspicious Lady", "PKMN_TRAINER", "exdy_beauty.png", [53], [60],   # (X's trainer 505)
                                                    "???: ...Essentia! (The suit's wearer leaps up - Mimi runs to her. Looker steps in, and she strikes him down and flees.)"),
                                         ["xy_looker_sting_2"])},
               {}, scenes=[{"trigger": {"zone": [10, 1, 18, 8]}, "condition": _KID_FLAGS + ["not:" + LK[3]], "flag": LK[3],
                            "cast": [{"person": "Emma", "lines": [
                                "Looker: Well done, assistant! ...And who is this? A girl living here, with an Espurr?",
                                "Emma: I'm Emma. This is Mimi. We live here.",
                                "Looker: Then live at the Bureau, as my assistant! ...Ah, Mimi is afraid of grown-ups. She has run off!",
                                "Emma: If it makes Mimi upset, I can't. Sorry.",
                                "Looker: Assistant - befriend Mimi! She is hiding in one of North Boulevard's alleys."]}]}])
_add_room(LUMIOSE_SOUTH, 63, (134, 10), "back_alley", ALLEY_S)
_ALLEY_EMMA = _say("Emma", "Emma: Mimi...", condition=[LK[3], "not:xy_looker_mimi"])
# North Boulevard's alleys (153, 154, 155): Mimi hides in one; later, the thief's stings in each
_MIMI = {"text": "Mimi", "action": "EVENT", "condition": [LK[3], "not:xy_looker_mimi"],
         "event": {"lines": ["(Mimi looks at you warily. You... dance!)", "Mimi: Myaow! (Mimi's eyes sparkle. It dances along!)",
                             "Emma: Mimi! ...You made friends with her. Then I'll be Looker's assistant - and Mimi and I will live at the Bureau!"],
                   "flag": "xy_looker_mimi", "also_flags": [LK[4]]}}
ALLEY_N1 = room(153, {0: _MIMI, 1: _ALLEY_EMMA,
                      2: _lk_fight("Suspicious Child", "sheet:kx_fairy_tale_girl.png", ["???: Wanna battle with me?"], "xy_looker_sting_2",
                                   _lk_battle("Suspicious Child", "PKMN_TRAINER", "exdy_fairytalegirl.png", [547, 303, 210], [57, 57, 57],   # (X's trainer 504)
                                              "???: (The disguise falls away - a suit! It runs for South Boulevard.)"),
                                   ["xy_looker_sting_1"])}, {})
ALLEY_N2 = room(154, {3: _lk_fight("Suspicious Woman", "sheet:kx_veteran_f.png", ["???: You look strong. Battle me."], "xy_looker_sting_1",
                                   _lk_battle("Suspicious Woman", "PKMN_TRAINER", "exdy_veteran_f.png", [593, 637], [58, 60],   # (X's trainer 503)
                                              "???: (She sheds a disguise - a robotic suit - and lunges for your Poke Balls! Looker leaps out; she flees.)"),
                                   [LK[6]])}, {})
ALLEY_N3 = room(155, {1: _say("Black Belt", "Black Belt: My Poke Balls - stolen, just now! The thief ran off toward South Boulevard!",
                              condition=["xy_looker_sting_2", "not:xy_looker_sting_3"])}, {})
_add_room(LUMIOSE_NORTH, 65, (38, 95), "alley_1", ALLEY_N1)
_add_room(LUMIOSE_NORTH, 65, (85, 49), "alley_2", ALLEY_N2)
_add_room(LUMIOSE_NORTH_E, 66, (58, 131), "alley_3", ALLEY_N3)

# Lumiose Station: the Lumiose Gang has the tourist's Pokemon (X's trainers 500-502)
_GANG = [("Gang Member Eris", [675, 626], [56, 56]), ("Gang Member Sedna", [630], [58]), ("Gang Member Nix", [621, 553], [56, 56])]
for _n, (_name, _team, _lv) in enumerate(_GANG, 1):
    _prev = [LK[5]] + (["xy_looker_gang_%d" % (_n - 1)] if _n > 1 else [])
    _add_person(_STATION, *_near_open(_STATION, 22 + 4 * _n, 21),
                _lk_fight(_name, "sheet:" + ("kx_punk_m.png" if _name.endswith("Nix") else "kx_punk_f.png"),
                          ["%s: Emma ditched us for that detective! Beat us, and you get the tourist's Pokemon back." % _name],
                          "xy_looker_gang_%d" % _n,
                          _lk_battle("Lumiose " + _name, "LUMIOSE_GANG", "biker.png", _team, _lv,
                                     "%s: ...Fine. Emma's right - we'll give 'em back, and go straight." % _name), _prev))

# Hotel Richissime, 5F: Malva (X's trainer 507)
_add_person(LUMIOSE_NORTH_E["rooms"]["hotel_5f"], *_near_open(LUMIOSE_NORTH_E["rooms"]["hotel_5f"], 10, 6),
            _lk_fight("Malva", "sheet:kx_malva.png", ["Malva: So you're the Champion. Before I tell you why you're here - battle me."],
                      "xy_looker_malva",
                      _lk_battle("Malva", "POKEMON_TRAINER", "malva.png", [668], [63], "Malva: Essentia really is Emma. Xerosic made the suit.",   # (X's class here: Pokemon Trainer - no League prizes, 12-11)
                                 moves={"668": ["HYPER-VOICE", "FLAMETHROWER", "WILD-CHARGE", "NOBLE-ROAR"]}),
                      ["xy_looker_chalmers"],
                      done=["Malva: Make Xerosic disappear - for Team Flare's name, and for Emma. He's under Lysandre Cafe. Prepare well, or face death."]))

# the hidden floor under Lysandre Cafe (102 + the back room 103): Malva takes you down from the Labs' lift
HIDE_ROOM = room(103, {0: {"text": "Gang Member Nix", "action": "EVENT", "_look": "sheet:kx_punk_m.png",
                           "condition": ["xy_looker_notes", "not:xy_looker_xerosic"],
                           "event": {"lines": ["(A bell rings: Nix's shift is over. As you head for the door - Xerosic.)",
                                               "Xerosic: You're the one who interfered with my trials. Then be my next test subject! Essentia!"],
                                     "flag": "xy_looker_xerosic_met"}},
                       10: _say("Xerosic", "Xerosic: The suit's glitches are curious... Essentia, attack!", condition=["xy_looker_xerosic_met", "not:xy_looker_xerosic"]),
                       7: [_lk_fight("Essentia", "sheet:kx_essentia.png", ["Essentia: ..."], "xy_essentia_%d" % k,
                                      _lk_battle("Essentia", "PKMN_TRAINER", "scientist.png", team, lv, won),
                                      ["xy_looker_xerosic_met"] + (["xy_essentia_%d" % (k - 1)] if k > 1 else []))
                            for k, (team, lv, won) in enumerate([([593, 637], [64, 66], "Xerosic: She can't tire in the suit. Again!"),
                                                                 ([547, 303, 210], [63, 63, 63], "Xerosic: Again!"),
                                                                 ([53], [66], "(Looker and Mimi burst in. Mimi breaks Xerosic's hold - the suit sputters.)"),
                                                                 ([169, 687], [68, 70], "(Xerosic turns the remote control off. Emma wakes, remembering nothing.)")], 1)],
                       8: _say("Mimi", "Mimi: Myaow!", condition=["xy_essentia_3"]),
                       9: [{"text": "Looker", "action": "EVENT", "condition": ["xy_essentia_4", "not:xy_looker_xerosic"],
                            "event": {"lines": ["Xerosic: The testing is over, Emma. Your part-time job has come to an end.",
                                                "Looker: Emma, get ready - the three of us are going to dinner. ...You too, Doctor. Then I arrest you.",
                                                "Xerosic: I alone am responsible for Essentia's crimes. I will not resist."],
                                      "flag": "xy_looker_xerosic"}}]},
                dict(zip((9833, 9834, 9835, 9836, 9837, 9838), (   # (six bookcases, six different notes: 12-01)
                    ["Xerosic's notes: \"Expansion Suit, mark I. The wearer's strength is multiplied many times over.\""],
                    ["Xerosic's notes: \"The suit can override any Poke Ball's lock. Catching another's Pokemon is child's play.\""],
                    ["Xerosic's notes: \"Disguise function: the visor hides the face. No one will know who wears it.\""],
                    ["Xerosic's notes: \"Remote control: the suit obeys my console, whatever its wearer wants.\""],
                    ["Xerosic's notes: \"Test subject: a girl named Emma. Suitable. Codename - Essentia.\""],
                    ["Xerosic's notes: \"For a beautiful world... Lysandre's dream, or mine? It hardly matters now.\""]))),
                scenes=[{"trigger": "enter", "condition": ["not:xy_looker_notes"], "flag": "xy_looker_notes", "cast": [],
                         "call": ["(Stolen Poke Balls lie everywhere. Bookcases full of Xerosic's notes line the walls.)",
                                  "(Emma answered his ad for part-time work. He tested the suit by having Essentia break into the museum...)"]}])
HIDEOUT = town(   # (X's Sonia, 0, stands on the back room's warp: here a step in front of it)
    102, {}, {}, {103: ("house", "back_room")}, rooms={"back_room": HIDE_ROOM},
    extra_people=[(26, 6, _lk_fight("Scientist Sonia", "sheet:kx_scientist_f.png", ["Sonia: Visitors? Through Xerosic's private lift?"],
                                    "xy_looker_sonia", _lk_battle("Scientist Sonia", "SCIENTIST", "scientist.png", [605, 601], [60, 60],
                                                                  "Sonia: Statistically unlikely..."), []))])
_warp_pads(HIDEOUT, 102)
_town_trainers(HIDEOUT, 102, {8: "Scientist Justus", 9: "Scientist Ernst", 11: "Lumiose Gang Member Eris",
                              12: "Lumiose Gang Member Sedna"})   # (X's 10 is Sonia again - she meets you at the lift, 0)
_HIDE_LAND = [25, 6]
HIDEOUT["landings"] = [_HIDE_LAND]
_add_person(HIDEOUT, *_near_open(HIDEOUT, 23, 6), {"text": "Lift", "action": "EVENT", "_look": "sheet:kx_clerk.png",
                                                    "event": {"world": "kalos_story", "free": True,
                                                              "cab": [["Lysandre Labs", "LYSANDRE_LABS"] + _door_spot(LABS, 96, 93)]}})
_add_person(LABS, *_near_open(LABS, *_door_spot(LABS, 96, 93)), {
    "text": "Malva", "action": "EVENT", "_look": "sheet:kx_malva.png", "condition": ["xy_looker_malva", "not:xy_looker_xerosic"],
    "event": {"world": "kalos_story", "free": True, "cab": [["The hidden floor (Malva's password)", "XEROSIC_HIDEOUT"] + _HIDE_LAND]}})

MAPS.update({"XEROSIC_HIDEOUT": HIDEOUT})


# ======================================================================== batch 14a: Legends Z-A, five years later (11-30)
# Lumiose five years on (Bulbapedia's Legends: Z-A walkthrough Parts 1-5; kanto_handoff/kalos_check/ZA_OUTLINE.md), our
# own words. Jordan 11-30 (questions/KALOS.md 20-23): a train at Lumiose Station after the Champion starts it and Lumiose
# stays five years later; Z-A's new buildings borrow X's own rooms of the same kind (Hotel Z = X's hotel, Academie Etoile
# = Santalune's Trainer School) behind new doors; your own team plus Z-A's starter, with Z-A's levels lifted to the
# post-League range (ZL below) so it isn't a cakewalk; each rank-up is its promotion battle, no points. The Rogue Mega
# battles wait for the Z-A Mega forms (main's card clean-main-kalos-za-mega-forms): their flags (ZA_ROGUE) are the hooks.
# 14a: Main Missions 1-10 - the bag thief, Hotel Z and AZ, Team MZ, Ranks Z to V, Zygarde's chase, the Mega meeting.
ZA_GO = "world:kalos_story:za_mode"   # (12-01, Jordan via the hub: Lumiose City is its own region on the start screen -
#  Z-A is played there, not after Kalos: its content shows while that region is played - flag lumiose_active, kalos_story)
ZA_ROGUE = {"absol": "za_rogue_absol", "slowbro": "za_rogue_slowbro", "camerupt": "za_rogue_camerupt",
            "victreebel": "za_rogue_victreebel"}   # (set by the Rogue Mega battles, built with the Z-A Megas)
ZA_STARTERS = {152: "Chikorita", 498: "Tepig", 158: "Totodile"}
ZA_OTHERS = {152: (158, 498), 498: (152, 158), 158: (498, 152)}   # (your partner's two: the one you beat first, then the one that beats you)
ZA_MID = {152: 153, 498: 499, 158: 159}   # (mid stages: Bayleef, Pignite, Croconaw)


def ZL(lv):
    """Z-A's own level (12-01: Lumiose City starts Z-A from Lv. 5 - the post-League lift of 11-30 is dropped, as no Kalos
    player reaches Z-A any more)."""
    return int(lv)


def _za_battle(name, cls, sprite, team, levels, won, **kw):
    b = {"name": name, "class": cls, "sprite": sprite, "team": list(team), "levels": [ZL(v) for v in levels],
         "rewards": {"balls": 4}, "dialogue": {"player_won": [won]}}
    b.update(kw)
    return b


def _za_fight(text, sheet, lines, flag, battle, cond, done=None):
    """Someone to battle once cond holds. With done lines they stay after and say them (12-01: the encyclopedia card - their
    next-step hints never showed); without, they go. (_za_stay_fix, at the end, sends them away where another option at
    their spot takes over once they're beaten.)"""
    global _ZA_SEQ
    _ZA_SEQ += 1
    return {"text": text, "action": "EVENT", "_look": "sheet:" + sheet, "condition": list(cond) + ([] if done else ["not:" + flag]),
            "_zaseq": _ZA_SEQ, "event": {"lines": list(lines), "flag": flag, "battle": battle, "done": list(done or ["..."])}}


_ZA_SEQ = 0   # (the order the Z-A battlers were written in: story order - _za_stay_fix reads it)


def _mz(fn):
    """Your Team MZ partner: the one you picked at the Lumiose start (12-01; Taunie for a boy, Urbain for a girl until then,
    Z-A's other-look partner). fn(name, sheet) -> option(s)."""
    out = []
    for cond, name, sheet in (("world:kalos_story:za_partner:taunie", "Taunie", "kxz_taunie.png"),
                              ("world:kalos_story:za_partner:urbain", "Urbain", "kxz_urbain.png")):
        got = fn(name, sheet)
        for o in (got if isinstance(got, list) else [got]):
            o["condition"] = [cond] + list(o.get("condition") or [])
            out.append(o)
    return out


def _mz_battle(flag, cond, lines, won, team_of, zlevels, sprite_m="acetrainer_m.png", sprite_f="acetrainer_f.png", **kw):
    """A battle with your partner: team_of(starter) -> species by your Z-A starter."""
    def one(name, sheet):
        return [dict(_za_fight(name, sheet, [ln.replace("{mz}", name) for ln in lines], flag,
                               _za_battle(name, "PKMN_TRAINER", sprite_f if name == "Taunie" else sprite_m, team_of(s), zlevels,
                                          won.replace("{mz}", name), **kw), cond),
                     condition=["world:kalos_story:za_starter:%d" % s] + list(cond) + ["not:" + flag])
                for s in ZA_STARTERS]
    return _mz(one)


def _borrow_room(town_map, from_xy, name, rm, skip=0):
    """One of X's rooms behind a new door on a Lumiose street (Jordan 11-30): the door goes on the nearest building wall
    beside street reached from from_xy (a tile known to be on the walked street: below an X door), skipping the first
    `skip` such walls; its way out comes back to that street tile."""
    rows = [list(r) for r in town_map["art"]]
    h, w = len(rows), len(rows[0])
    seen, todo = {tuple(from_xy)}, [tuple(from_xy)]
    while todo:
        x, y = todo.pop(0)
        for a, b in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if 0 <= a < w and 0 <= b < h and (a, b) not in seen and rows[b][a] == "." and abs(a - from_xy[0]) + abs(b - from_xy[1]) < 30:
                seen.add((a, b))
                todo.append((a, b))
    walls = sorted(((abs(x - from_xy[0]) + abs(y - 1 - from_xy[1]), (x, y - 1), (x, y)) for x, y in seen
                    if y > 0 and rows[y - 1][x] == "c" and abs(x - from_xy[0]) + abs(y - from_xy[1]) > 2
                    and all(rows[y - 1][q] == "c" for q in (x - 1, x + 1))))
    if not walls:   # (a rail boulevard with no building wall above its street here: a wall beside or below it)
        walls = sorted(((abs(x - from_xy[0]) + abs(y - from_xy[1]), (a, b), (x, y)) for x, y in seen
                        for a, b, q in ((x - 1, y, ((x - 1, y - 1), (x - 1, y + 1))), (x + 1, y, ((x + 1, y - 1), (x + 1, y + 1))),
                                        (x, y + 1, ((x - 1, y + 1), (x + 1, y + 1))))
                        if 0 <= a < w and 0 <= b < h and rows[b][a] == "c" and abs(x - from_xy[0]) + abs(y - from_xy[1]) > 2
                        and all(0 <= qx < w and 0 <= qy < h and rows[qy][qx] == "c" for qx, qy in q)))
    _d, (dx, dy), out = walls[skip]
    rows[dy][dx] = "D"
    town_map["art"] = ["".join(r) for r in rows]
    town_map.setdefault("inside", {})["%d,%d" % (dx, dy)] = name
    town_map.setdefault("rooms", {})[name] = rm
    rm["exits"]["v"] = "OUT:%d,%d" % out


# (12-01: the train from Kalos to Z-A is gone - Lumiose City is its own region on the start screen, and each story is
#  played once; its arrival is the region's opening, REGION_START LUMIOSE's lumiose_newgame_intro)

# --------------------------------------------------------------------- Main Mission 1: Get Your Travel Bag Back! (MM01)
_ST_OUT = _door_spot(LUMIOSE_NORTH_E, 66, 109)
_add_person(LUMIOSE_NORTH_E, *_near_open(LUMIOSE_NORTH_E, _ST_OUT[0] - 2, _ST_OUT[1] + 1), _mz(lambda n, s: {"text": n, "action": "EVENT", "_look": "sheet:" + s, "condition": [ZA_GO, "not:za_starter"],
                            "event": {"world": "kalos_story", "za_starter": True, "level": ZL(5) + 0,
                                      "lines": ["%s: Hi! You there, fresh off the train! Would you be in an advert for Hotel Z?" % n,
                                                "Jett: Pardon me. Jett, of Quasartico Inc. Lumiose's redevelopment plan needs people like you...",
                                                "(A Pancham snatches your bag and bolts! Three Pokemon dash after it.)",
                                                "%s: Hey, come back! ...Here, take one of them and get your bag back!" % n]}}))
_add_person(LUMIOSE_NORTH_E, *_near_open(LUMIOSE_NORTH_E, _ST_OUT[0] + 3, _ST_OUT[1] + 4), _za_fight(
    "Andi", "kx_youngster.png", ["Andi: Your bag? Pancham found it fair and square. Beat us and it's yours!"], "za_mm01",
    _za_battle("Andi", "YOUNGSTER", "b2_youngster.png", [674], [4], "Andi: Ugh, fine - take your bag. Pancham, give it back."),
    ["za_starter"], done=["Andi: Me and Andre will get you next time!"]))

# ------------------------------------------------------------------ Main Mission 2: Escape from the Battle Zone! (MM02)
# Hotel Z: X's hotel lobby (17) and upstairs (18), behind a new door by Lysandre Cafe (Jordan 11-30: borrow X's rooms).
HOTEL_Z = room(17, {0: _say("AZ", "AZ: Welcome to Hotel Z. Rest here as long as you need.", _look="sheet:kxz_az_za.png"),
                    1: _say("Lida", "Lida: Keep it down, I was napping. ...Oh, a new teammate? Hi.", condition=["za_mm02"], _look="sheet:kxz_lida.png"),
                    2: {"text": "Floette", "action": "EVENT", "_look": "mon:670", "event": {"lines": ["Floette: Flo-ette!"]}}},
               {}, links={18: ("^", "ROOM:hotel_z_2f")},
               scenes=[{"trigger": "enter", "condition": ["za_brigitte", "not:za_mm02"], "flag": "za_mm02", "cast": [],
                        "call": ["(Three hard-eyed Trainers close in - then Floette blazes down with a beam of light and they scatter.)",
                                 "AZ: I sent Floette to find you. I am AZ, the owner of this hotel.",
                                 "(Something wriggles out of your bag: a small green creature - a Zygarde Cell!)",
                                 "AZ: A Cell of Zygarde... Why would it choose you? Stay. Room 202 is yours.",
                                 "(You sleep in room 202. At dawn you promise AZ, on the roof, to help him repay the city.)"]}])
HOTEL_Z_2F = room(18, {0: _say("Guest", "Room 202's the new Trainer's? Hotel Z's full of Trainers these days.", _look="sheet:kx_tourist_m.png")},
                  {}, links={17: ("v", "ROOM:hotel_z")})
_borrow_room(LUMIOSE_PLAZAS, _door_spot(LUMIOSE_PLAZAS, 67, 93), "hotel_z", HOTEL_Z)
LUMIOSE_PLAZAS["rooms"]["hotel_z_2f"] = HOTEL_Z_2F
_HZ = [int(v) for v in next(k for k, v in LUMIOSE_PLAZAS["inside"].items() if v == "hotel_z").split(",")]
_add_person(LUMIOSE_NORTH_E, *_near_open(LUMIOSE_NORTH_E, _ST_OUT[0] - 4, _ST_OUT[1] + 2), _mz(
    lambda n, s: _say(n, "%s: Night's falling - the streets turn into a Battle Zone! Run for Hotel Z, by Lysandre Cafe!" % n,
                      _look="sheet:" + s, condition=["za_mm01", "not:za_mm02"])))
_add_person(LUMIOSE_PLAZAS, *_near_open(LUMIOSE_PLAZAS, _HZ[0] + 3, _HZ[1] + 3), _za_fight(
    "Waitress Brigitte", "kx_waitress.png", ["Brigitte: It's the Battle Zone after dark, new kid. Nobody gets by without a battle!"],
    "za_brigitte", _za_battle("Waitress Brigitte", "WAITRESS", "b2_waitress.png", [173, 659], [4, 4], "Brigitte: Ooh, you're tough!"),
    ["za_mm01"], done=["Brigitte: Run along to your hotel. The night's not over!"]))

# ------------------------------------------------------------------ Main Mission 3: A New Life in Lumiose City (MM03)
HOTEL_Z["scenes"].append({"trigger": "enter", "condition": ["za_mm02", "not:za_mm03a"], "flag": "za_mm03a", "cast": [],
                          "call": ["AZ: Team MZ - this hotel's own team in the Z-A Royale. Climb from Rank Z to Rank A, and a wish is yours.",
                                   "(You join Team MZ: a jacket, a satchel and the Royale app.)",
                                   "AZ: Your partner will show you the city. And Mable, at the Research Lab, wants a word."]})
_add_person(HOTEL_Z, *_near_open(HOTEL_Z, 10, 8), _mz_battle(
    "za_mm03b", ["za_mm03a"], ["{mz}: First things first, teammate - show me what you've got!"],
    "{mz}: Not bad at all! Now, Mable at the Research Lab - South Boulevard, third floor.", lambda s: list(ZA_OTHERS[s]), [5, 5])
    + _mz_battle("za_mm10a", [ZA_ROGUE["absol"]], ["{mz}: A Mega Ring AND an Absol? Show me what Mega Evolution can do!"],
                 "{mz}: Wow. Okay - Vinnie at Quasartico wants us. Let's go!",
                 lambda s: [ZA_MID[ZA_OTHERS[s][0]], ZA_MID[ZA_OTHERS[s][1]], 310], [25, 25, 26], mega=310))
_add_person(LUMIOSE_SOUTH["rooms"]["lab_3f"], *_near_open(LUMIOSE_SOUTH["rooms"]["lab_3f"], 6, 6), {
    "text": "Mable", "action": "EVENT", "_look": "sheet:kxz_mable_za.png", "condition": ["za_mm03b", "not:za_mm03"],
    "event": {"lines": ["Mable: So you're AZ's new Trainer. I direct this Lab now - Pokedex research, the Wild Zones, all of it.",
                        "Mable: Help me with the research, and I'll help you. Fill your Pokedex; come and show me."],
              "flag": "za_mm03"}})

# ------------------------------------------------------------------ Main Mission 4: Battling in the Z-A Royale (MM04)
# The promotion to Rank Y: Zach the Driver at South Boulevard's taxi lot (by the Center's Lumi Cab).
_TAXI = _door_spot(LUMIOSE_SOUTH, 63, 75)
_add_person(LUMIOSE_SOUTH, *_near_open(LUMIOSE_SOUTH, _TAXI[0] + 5, _TAXI[1] + 2), _za_fight(
    "Driver Zach", "b2_c68.png", ["Zach: You're the new one on Team MZ? I drive this city day and night. My promotion match - you're on!"],
    "za_mm04", _za_battle("Driver Zach", "DRIVER", "b2_clerk_m.png", [79, 16, 25], [8, 9, 9], "Zach: Rank Y's yours. Mind the traffic!"),
    ["za_mm03"], done=["Zach: Need a lift? Ha - you'd rather walk and battle."]))

# ---------------------------------------------- Main Mission 5: The City in the Shadow of the Prism Tower (MM05)
_BUR = _door_spot(LUMIOSE_PLAZAS, 67, 127)
_add_person(LUMIOSE_PLAZAS, *_near_open(LUMIOSE_PLAZAS, _BUR[0] + 4, _BUR[1] + 2), _za_fight(
    "Josee", "kxz_josee.png", ["Josee: The Fist of Justice says: free the Pokemon from the Wild Zones! Are you with Quasartico?!"],
    "za_josee", _za_battle("Josee", "BATTLE_GIRL", "sd_josee.png", [66, 307], [10, 11], "Josee: Ivor will hear of this!"),
    ["za_mm04"], done=["Josee: Our leader Ivor will set this city straight."]))
_add_person(BUREAU, *_near_open(BUREAU, 6, 6), _za_fight(
    "Emma", "kxz_emma_za.png", ["Emma: Looker's gone, but the Bureau's still open - I'm its head now. New in town? Let's see your battling."],
    "za_mm05", _za_battle("Emma", "PKMN_TRAINER", "sd_emma.png", [179], [15],
                          "Emma: Good. Mega Evolution's strong but brief - and wild Pokemon are doing it on their own now. Watch for a black, four-legged Pokemon."),
    ["za_josee"], done=["Emma: A black, four-legged Pokemon - tell me if you see it."]))

# ---------------------------------------------------------------------- Main Missions 6-8: Ranks X, W and V
_add_person(LUMIOSE_PLAZAS_S, *_near_open(LUMIOSE_PLAZAS_S, 120, 60), _za_fight(
    "Office Worker Yvon", "b2_c52.png", ["Yvon: Overtime all day, battles all night. Rank X is my match - let's go!"], "za_mm06",
    _za_battle("Office Worker Yvon", "OFFICE_WORKER", "b2_clerk_m.png", [682, 684, 666], [15, 15, 16], "Yvon: Back to the office for me..."),
    ["za_mm05"], done=["Yvon: Rank X suits you."]))
_add_person(HOTEL_Z, *_near_open(HOTEL_Z, 16, 9), _za_fight("Naveen", "kxz_naveen.png", ["Naveen: Lida says if you beat me she'll tell you why I joined. Ha! As if."], "za_naveen",
                     _za_battle("Naveen", "PKMN_TRAINER", "sd_naveen.png", [167, 302, 559], [16, 16, 17],
                                "Naveen: ...Fine. I'd rather be a fashion designer. Happy?"), ["za_mm06"],
                     done=["Naveen: Don't tell Lida I said the designer thing. ...She already knows, doesn't she."]))
ACADEMIE = room(62, {0: _za_fight("Xavi", "kx_schoolboy.png", ["Xavi: Academie Etoile's top student! My Rank W promotion - prepare to learn!"],
                                  "za_mm07", _za_battle("Grade-Schooler Xavi", "SCHOOL_KID", "b2_school_kid_m.png", [543, 315, 64, 676],
                                                        [20, 20, 21, 21], "Xavi: I'll study harder..."), ["za_naveen"],
                                  done=["Xavi: Rank W! You'd ace every class here."]),
                     1: _say("Student", "Academie Etoile has the best Trainers' classes in Lumiose.", _look="sheet:kx_schoolgirl.png"),
                     3: _say("Teacher", "Be quiet in class, please. ...Oh, a visitor from Hotel Z?", _look="sheet:kx_woman.png")}, {})
_borrow_room(LUMIOSE_NORTH, _door_spot(LUMIOSE_NORTH, 65, 149), "academie", ACADEMIE)
_add_person(HOTEL_Z_2F, *_near_open(HOTEL_Z_2F, 14, 10), _za_fight(
    "Lida", "kxz_lida.png", ["Lida: You brought my bag? AZ sent you to spar too, didn't he. Fine."], "za_lida",
    _za_battle("Lida", "PKMN_TRAINER", "sd_lida.png", [692, 582, 120], [22, 22, 23], "Lida: Hm. You're the real thing."),
    ["za_mm07"], done=["Lida: Rintaro at Restaurant Le Nah is next. His monkeys all know Protect."]))
_add_person(LUMIOSE_SOUTH["rooms"]["le_nah"], *_near_open(LUMIOSE_SOUTH["rooms"]["le_nah"], 8, 8), _za_fight(
    "Waiter Rintaro", "g5_rintaro.png", ["Rintaro: Your table is ready - and so is my trio. Rank V, served!"], "za_mm08",
    _za_battle("Waiter Rintaro", "WAITER", "b2_waiter.png", [512, 516, 514], [24, 24, 24], "Rintaro: Compliments to the Trainer.",
               movesets={"512": ["PROTECT", "SEED-BOMB", "BITE", "FURY-SWIPES"], "516": ["PROTECT", "SCALD", "BITE", "FURY-SWIPES"],
                         "514": ["PROTECT", "FLAME-BURST", "BITE", "FURY-SWIPES"]}),   # (Lida: "his monkeys all know Protect")
    ["za_lida"], done=["Rintaro: Come back hungry."]))

# ----------------------------------------------------------- Main Mission 9: Chase That Mysterious Pokemon! (MM09)
_NAH = _door_spot(LUMIOSE_SOUTH, 63, 141)
# The Rogue Megas (the Z-A Megas are in main, 77fd4304a): a wild Pokemon Mega Evolved on its own, fought as one of our
# boss battles - Z-A's level lifted (ZL) and 5 more, as the walkthrough's "only Mega power hurts it" stand-in (ZA_OUTLINE
# section 6); its Mega Stone is yours after (a whole-map scene: a battle sets only its flag).
ROGUE_UP = 5


def _rogue(m, at, key, pid, name, zlv, stone, cond, lines, won, gift=None):
    flag = ZA_ROGUE.setdefault(key, "za_rogue_" + key)
    b = _za_battle("Rogue Mega " + name, "POKEMON", "ow:%d" % pid, [pid], [zlv + ROGUE_UP], won,   # (12-01: + ROGUE_UP; the
    #  / 0.3 was the old post-League lift's scale, dropped with ZL - it put Rogue Mega Absol at Lv. 44, the encyclopedia)
                   mega=pid, is_boss_battle=True)
    _add_person(m, *_near_open(m, *at), {"text": "Rogue Mega " + name, "action": "EVENT", "_look": "mon:%d" % pid, "color": "RED",
                                         "condition": list(cond) + ["not:" + flag],
                                         "event": {"lines": list(lines), "flag": flag, "battle": b}})
    ev = {"gift_item": {stone: 1}}
    if gift:
        ev.update(gift)
    m.setdefault("scenes", []).append({"trigger": {"zone": [0, 0, 255, 255]}, "condition": [flag, "not:za_got_" + key],
                                       "flag": "za_got_" + key, "cast": [],
                                       "call": ["(The pink glow fades. Something glitters where it stood: the %s!)" % forms_label(stone)],
                                       "event": ev})


def forms_label(stone):
    return stone.replace("_", " ").title()


_rogue(LUMIOSE_SOUTH, (_NAH[0] + 2, _NAH[1] + 2), "absol", 359, "Absol", 28, "ABSOLITE", ["za_mm08"],
       ["(A black, four-legged Pokemon waits by Le Nah. It runs - you follow - and it whisks you onto a rooftop.)",
        "(There an Absol glows pink and wild: a Rogue Mega Evolution! AZ's Lucario leaps down beside you...)",
        "(Your own Pokemon will have to do. Here it comes!)"],
       "(The Absol calms. Emma: wild Pokemon are Mega Evolving on their own - and it hurts them.)",
       gift={"gift_pokemon": 359, "gift_level": ZL(28)})
for _sc in LUMIOSE_SOUTH["scenes"]:   # (12-01, the encyclopedia: a Lumiose City game starts with no Mega Ring - Kalos's came from
    if _sc.get("flag") == "za_got_absol":   #  Korrina. Here, as Z-A: after the Rogue Mega Absol, AZ gives you yours)
        _sc["call"] = list(_sc["call"]) + ["AZ: You calmed it without Mega Evolution. Take this Mega Ring - you will need it.",
                                           "AZ: And the Absol, it seems, wants to go with you."]
        _sc["event"]["gift_item"] = dict(_sc["event"]["gift_item"], MEGA_RING=1)
for _o in LUMIOSE_SOUTH["people"]:
    if isinstance(_o, dict) and _o.get("text") == "Rogue Mega Absol":
        _o["text"], _o["_look"] = "Black Pokemon", "mon:718"   # (Zygarde, not yet named, leads you to it by Le Nah)

# ------------------------------------------------------- Main Mission 10: The Secrets of Mega Evolution (MM10)
_QUA = _door_spot(LUMIOSE_NORTH, 65, 114)
_add_person(LUMIOSE_NORTH, *_near_open(LUMIOSE_NORTH, _QUA[0] + 2, _QUA[1] + 1), _mz(lambda n, s: dict(_za_fight("Dedenne", "kx_clerk.png", ["(Two wild Dedenne guard Quasartico Inc.'s gate - %s jumps in beside you!)" % n],
                                          "za_dedenne", dict(_za_battle("Dedenne", "POKEMON", "ow:702", [702], [30], "(The Dedenne scamper off.)"),
                                                             battle_options={"double": True, "second_trainer": _za_battle("Dedenne", "POKEMON", "ow:702", [702], [30], "...")}),
                                          ["za_mm10a"]), _look="mon:702")))
QUASARTICO = room(114, {0: _za_fight("Vinnie", "kxz_vinnie.png", ["Vinnie: Jett's secretary. Rogue Megas are my department - so let's see if you can handle a Mega."],
                                     "za_vinnie", _za_battle("Vinnie", "PKMN_TRAINER", "px_vinnie.png", [229, 319, 427, 780], [30, 30, 30, 32],
                                                             mega=780, won="Vinnie: Impressive. AZ warned us about Mega Power two years ago. The Rogues began six months back."),
                                     ["za_dedenne"], done=["Vinnie: Rogue Megas come through this office first. When one turns up, Team MZ will hear about it."])}, {})
LUMIOSE_NORTH["rooms"]["office2"]["people"] = [dict(o, condition=list(o.get("condition") or []) + ["not:" + ZA_GO])
                                               if isinstance(o, dict) else o for o in LUMIOSE_NORTH["rooms"]["office2"]["people"]]
_add_person(LUMIOSE_NORTH["rooms"]["office2"], *_near_open(LUMIOSE_NORTH["rooms"]["office2"], 9, 7), dict(QUASARTICO["people"][0]))
HOTEL_Z["scenes"].append({"trigger": "enter", "condition": ["za_vinnie", "not:za_mm10_meet"], "flag": "za_mm10_meet", "cast": [],
                          "call": ["(Strategy meeting over croissant curry. Naveen unfurls a Team MZ flag he sewed himself.)",
                                   "AZ: Three Rogue Megas have been seen: a Slowbro, a Camerupt and a Victreebel.",
                                   "(Your partner, Lida and Naveen split the three between you.)",
                                   "AZ: And this - a Mega Stone for the partner you chose on your first day. Use it well."]})
for _s, _stone in ((152, "MEGANIUMITE"), (498, "EMBOARITE"), (158, "FERALIGITE")):
    HOTEL_Z["scenes"].append({"trigger": {"zone": [0, 0, 255, 255]}, "flag": "za_got_starter_stone", "cast": [],
                              "call": ["(AZ presses a Mega Stone into your hand.)"],
                              "condition": ["za_mm10_meet", "world:kalos_story:za_starter:%d" % _s, "not:za_got_starter_stone"],
                              "event": {"gift_item": {_stone: 1}}})
_rogue(LUMIOSE_PLAZAS_S, (100, 60), "slowbro", 80, "Slowbro", 34, "SLOWBRONITE", ["za_mm10_meet"],
       ["(A Slowbro glows pink in the street - a Rogue Mega, its shell like a fortress. Special attacks, then!)"],
       "(The Slowbro yawns, calm again.)")
_rogue(LUMIOSE_SOUTH_W, (40, 70), "camerupt", 323, "Camerupt", 34, "CAMERUPTITE", ["za_mm10_meet"],
       ["(Up the scaffolding, a Camerupt erupts in pink fire - a Rogue Mega! Lida's right behind you.)"],
       "(The Camerupt settles, smoke curling from its humps.)")
_rogue(LUMIOSE_NORTH, (90, 60), "victreebel", 71, "Victreebel", 34, "VICTREEBELITE", ["za_mm10_meet"],
       ["(A Victreebel sprays poison over the square - a Rogue Mega! Naveen covers your back.)"],
       "(The Victreebel droops, drained of the pink glow.)")
_add_person(LUMIOSE_PLAZAS, *_near_open(LUMIOSE_PLAZAS, _HZ[0] - 3, _HZ[1] + 3), dict(_za_fight(
    "Zygarde", "kx_clerk.png", ["(Zygarde waits outside Hotel Z. It wants to test you.)"], "za_mm10",
    _za_battle("Zygarde", "POKEMON", "ow:718", [718], [33],
               "(Zygarde leaves a tiny glowing speck on your sleeve - one of its Cells. A man in a long coat - L - watches from the shadows.)",
               forms=["ten_percent"]),   # (Z-A: the black, four-legged 10% Forme)
    ["za_mm10_meet"] + [ZA_ROGUE[k] for k in ("slowbro", "camerupt", "victreebel")],
    done=["L: Zygarde has noticed you. Will you protect Lumiose? ...And AZ must face his sins."]), _look="mon:718"))


# ========================================================== batch 14b: Legends Z-A, Main Missions 14-26 (11-30)
# Bulbapedia's Z-A walkthrough Parts 9-19 (kalos_check/ZA_OUTLINE.md), our own words; the same rules as 14a (ZL levels,
# borrowed rooms, a rank-up = its promotion battle, a Rogue Mega = _rogue). New places: Racine Construction (X's office 91,
# by the salon on South Blvd. west), the Justice Dojo (X's office 144, North Blvd. east), the Rust Syndicate Office (X's
# office 111, South Blvd.), the Lumiose Sewers (the Power Plant's lobby 336, a door by Bleu Plaza's fountain). Ends at
# za_mm26 (the Jacinthe Zone beaten): batch 14c's start (kalos-ahead).
_HZ_OUT = [int(v) for v in HOTEL_Z["exits"]["v"][4:].split(",")]
RACINE = room(91, {}, {})
DOJO = room(144, {}, {})
RUST = room(111, {}, {})
SEWERS = room(336, {}, {})
SEWERS["art"] = [r.replace('"', "c") for r in SEWERS["art"]]   # (the lobby zone's empty quarter: no 3D under it, so live 3D would fall back to the flat picture)
_borrow_room(LUMIOSE_SOUTH_W, _door_spot(LUMIOSE_SOUTH_W, 64, 124), "racine", RACINE)
_borrow_room(LUMIOSE_NORTH_E, _door_spot(LUMIOSE_NORTH_E, 66, 120), "dojo", DOJO)
_borrow_room(LUMIOSE_SOUTH, _door_spot(LUMIOSE_SOUTH, 63, 107), "rust", RUST)
_borrow_room(LUMIOSE_PLAZAS_S, _door_spot(LUMIOSE_PLAZAS_S, 68, 133), "sewers", SEWERS)
_SEW_DOOR = next(k for k, v in LUMIOSE_PLAZAS_S["inside"].items() if v == "sewers")   # (12-01: shut till Canari's riddle sends you down)
LUMIOSE_PLAZAS_S.setdefault("barred", []).append({"tiles": [[int(v) for v in _SEW_DOOR.split(",")]], "until": {"condition": ["za_mm19_canari"]},
                                                  "look": "unseen", "lines": ["(A maintenance door to the sewers. It's locked.)"]})


def _at(m, base, dx, dy):
    """The open tile nearest base + (dx, dy) among those reached on foot from base (a street tile below an X door)."""
    rows = m["art"]
    seen, todo = {tuple(base)}, [tuple(base)]
    while todo:
        x, y = todo.pop(0)
        for a, b in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if 0 <= b < len(rows) and 0 <= a < len(rows[0]) and (a, b) not in seen and rows[b][a] == "." and abs(a - base[0]) + abs(b - base[1]) < 25:
                seen.add((a, b))
                todo.append((a, b))
    return list(min(seen - {tuple(base)}, key=lambda t: abs(t[0] - base[0] - dx) + abs(t[1] - base[1] - dy)))


_add_person(RACINE, 3, 6, _say("Racine worker", "Racine Construction - we're building half of the new Lumiose.", _look="sheet:kx_worker_1.png"))

# ---------------------------------------------------------------------------- MM14: Reaching Rank E (Canari)
_add_person(HOTEL_Z, *_near_open(HOTEL_Z, 18, 11), _za_fight(
    "Naveen ", "kxz_naveen.png", ["Naveen: Canari's your next match - and nobody knows where she is. I do. Beat me and I'll tell you."],
    "za_mm14_naveen", _za_battle("Naveen", "PKMN_TRAINER", "sd_naveen.png", [168, 302, 559], [33, 33, 33],
                                 "Naveen: Fine! Her fan quiz is at Racine Construction. The password: \"Let's Go DYN4MO\"."),
    ["za_mm10"], done=["Naveen: \"Let's Go DYN4MO\". And get me an autograph!"]))
_add_person(RACINE, 6, 6, _za_fight(
    "Canari fan", "kx_youngster.png", ["Fan: Password? ...Correct! True or false: Canari's Eelektross loves Lumiose Galettes. True! Final round - battle!"],
    "za_mm14_fan", _za_battle("Canari fan", "YOUNGSTER", "b2_youngster.png", [694, 587, 26], [34, 34, 34], "Fan: You really know your Canari."),
    ["za_mm14_naveen"], done=["Fan: Canari's upstairs - but the foreman guards her."]))
_add_person(RACINE, 10, 6, _za_fight(
    "Tarragon", "kxz_tarragon.png", ["Tarragon: Racine's foreman, and DYN4MO's muscle. Nobody bothers Canari without getting past me."],
    "za_mm14_tarragon", _za_battle("Tarragon", "WORKER", "sd_tarragon.png", [450, 660, 530], [36, 36, 37], "Tarragon: Ha! Go on up.", mega=530),
    ["za_mm14_fan"], done=["Tarragon: Racine builds Lumiose. Mind the scaffolding on your way out."]))
_add_person(RACINE, 14, 6, _za_fight(
    "Canari", "kxz_canari.png", ["Canari: You beat my fan AND Tarragon? Okay, chat - stream's on. Rank E match, let's GO!"],
    "za_mm14", _za_battle("Canari", "PKMN_TRAINER", "sd_canari.png", [695, 181, 618, 604], [37, 38, 38, 39],
                          "Canari: I forgot how fun battling is! Here - a signed plush for your Naveen.", mega=604),
    ["za_mm14_tarragon"], done=["Canari: Tell Naveen I said hi!"]))

# ---------------------------------------------------------------- MM15-18: a job for Team MZ (three Rogue Megas)
HOTEL_Z["scenes"].append({"trigger": "enter", "condition": ["za_mm14", "not:za_mm15_meet"], "flag": "za_mm15_meet", "cast": [],
                          "call": ["(Naveen hugs the signed plush.) Naveen: Best. Teammate. Ever.",
                                   "AZ: More Rogue Megas: a Beedrill above this very hotel, a Hawlucha on the rooftops, a Banette in the streets."]})
_rogue(LUMIOSE_PLAZAS, (_HZ[0] + 6, _HZ[1] + 2), "beedrill", 15, "Beedrill", 41, "BEEDRILLITE", ["za_mm15_meet"],
       ["(Up the courtyard ladder and across the roof: a Beedrill glows pink in a cloud of Kakuna - a Rogue Mega!)"],
       "(The Beedrill buzzes off, calm.)")
_HAW = _door_spot(LUMIOSE_NORTH_E, 66, 120)
_rogue(LUMIOSE_NORTH_E, (_HAW[0] + 4, _HAW[1] + 2), "hawlucha", 701, "Hawlucha", 41, "HAWLUCHANITE", ["za_mm15_meet"],
       ["(A woman who feeds the wild Hawlucha points up: hers has gone Rogue! Lida jumps in. Hit it while it charges!)"],
       "(The Hawlucha lands softly by the woman.)")
_BAN = _door_spot(LUMIOSE_SOUTH, 63, 107)
_rogue(LUMIOSE_SOUTH, (_BAN[0] + 4, _BAN[1] + 2), "banette", 354, "Banette", 41, "BANETTITE", ["za_mm15_meet"],
       ["(A Banette splits into pink decoys - a Rogue Mega! Naveen's Ariados points out the real one.)"],
       "(The decoys fade; one Banette slumps, calm.)")
_ROGUES_15 = [ZA_ROGUE[k] for k in ("beedrill", "hawlucha", "banette")]

# ---------------------------------------------------------- MM19: Reaching Rank D (Ivor, Gwynn, the sewers)
_add_person(DOJO, 6, 6, _za_fight(
    "Josee ", "kxz_josee.png", ["Josee: Welcome to the Justice Dojo! Our leader Ivor's out... looking for his sister again."], "za_mm19_josee",
    _za_battle("Josee", "BATTLE_GIRL", "sd_josee.png", [67, 308], [43, 43], "Josee: Gwynn handles Ivor's schedule - and she's vanished."),
    _ROGUES_15, done=["Josee: Emma at the Looker Bureau finds people. Ask her."]))
_add_person(BUREAU, *_near_open(BUREAU, 8, 6), _say("Emma ", "Emma: Gwynn? She was seen by a fountain - and with Canari. Ask Canari.",
                                                    condition=["za_mm19_josee", "not:za_mm19"], _look="sheet:kxz_emma_za.png"))
_add_person(RACINE, 11, 10, _za_fight(
    "Canari ", "kxz_canari.png", ["Canari: Gwynn? Beat me and I'll give you her riddle!"], "za_mm19_canari",
    _za_battle("Canari", "PKMN_TRAINER", "sd_canari.png", [695, 181, 618, 604], [42, 43, 43, 44],
               "Canari: \"A fountain of a Pokemon that beats Chandelure.\" Water... a Clawitzer! Bleu Plaza's fountain.", mega=604),
    ["za_mm19_josee"], done=["Canari: The Clawitzer Fountain - Gwynn's hiding under it. The way down's in Vernal Avenue."]))
_add_person(SEWERS, 12, 20, _za_fight(
    "Gwynn", "kxz_gwynn.png", ["(Past a locked gate - Ivor punches it open - Chandelure leads you through a fake wall.)",
                              "Gwynn: You found me. I'm hiding from my brother's schedule. ...Fine, battle me."],
    "za_mm19_gwynn", _za_battle("Gwynn", "HEX_MANIAC", "sd_gwynn.png", [354, 711, 609], [43, 44, 45], "Gwynn: All right. I'll go back.", mega=609),
    ["za_mm19_canari"], done=["Gwynn: Ivor's waiting at the dojo. Go on."]))
_add_person(DOJO, 10, 6, _za_fight(
    "Ivor", "kxz_ivor.png", ["Ivor: You found Gwynn! The Fist of Justice owes you - and now, our Rank D match!"], "za_mm19",
    _za_battle("Ivor", "BLACK_BELT", "sd_ivor.png", [214, 308, 68, 870], [45, 46, 46, 47], "Ivor: Justice... is yours.", mega=870),
    ["za_mm19_gwynn"], done=["Ivor: The Wild Zones should set Pokemon free!"]))

# -------------------------------------------------------- MM20-23: the Rust Syndicate's debt, three Rogue Megas
_add_person(RUST, 6, 6, _za_fight(
    "Rust Syndicate Grunt", "g5_rust_grunt_m.png", ["Grunt: Team MZ? Your partner owes the Rust Syndicate. Come in - after this."], "za_mm20_grunt",
    _za_battle("Rust Syndicate Grunt", "PUNK", "exdy_punktrainer_m.png", [569, 305], [44, 44], "Grunt: Philippe'll see you."),
    ["za_mm19"], done=["Grunt: Philippe does the talking here."]))
_add_person(RUST, 10, 6, _za_fight(
    "Philippe", "kxz_philippe.png", ["Philippe: Your partner borrowed $100,000 for hotel adverts. With interest it's a million now. You'll work it off."],
    "za_mm20_philippe", _za_battle("Philippe", "PKMN_TRAINER", "sd_philippe.png", [208, 212, 227], [46, 46, 47],
                                   "Philippe: Strong. Good - you'll need it for the jobs.", mega=227),
    ["za_mm20_grunt"], done=["Philippe: Jobs after your Rogue Megas. Corbeau's patient. Mostly."]))
_MAW = _door_spot(LUMIOSE_SOUTH_W, 64, 124)
_rogue(LUMIOSE_SOUTH_W, (_MAW[0] + 4, _MAW[1] + 2), "mawile", 303, "Mawile", 48, "MAWILITE", ["za_mm20_philippe"],
       ["(Up the scaffolding: a Mawile glows pink, lobbing exploding light - a Rogue Mega!)"], "(The Mawile's jaws snap shut, calm.)")
_BAR = _door_spot(LUMIOSE_PLAZAS_S, 68, 133)
_rogue(LUMIOSE_PLAZAS_S, (_BAR[0] + 4, _BAR[1] + 2), "barbaracle", 689, "Barbaracle", 48, "BARBARACITE", ["za_mm20_philippe"],
       ["(Down by the Magikarp pond and into the waterways: a Barbaracle, pink and furious - a Rogue Mega!)"], "(The Barbaracle sinks back into the water.)")
_add_person(LUMIOSE_PLAZAS, *_at(LUMIOSE_PLAZAS, _BUR, 8, 2), _za_fight(
    "Gwynn ", "kxz_gwynn.png", ["Gwynn: A Rogue Ampharos on a Rouge rooftop? The Holovator's broken. Beat me and I'll fix it."], "za_mm23_gwynn",
    _za_battle("Gwynn", "HEX_MANIAC", "sd_gwynn.png", [354, 711, 94, 609], [45, 46, 46, 47], "Gwynn: A Phantump in the lift. Shoo! ...There, it works.", mega=609),
    ["za_mm20_philippe"], done=["Gwynn: The Holovator's yours."]))
_rogue(LUMIOSE_PLAZAS, (_BUR[0] + 10, _BUR[1] + 4), "ampharos", 181, "Ampharos", 48, "AMPHAROSITE", ["za_mm23_gwynn"],
       ["(The Holovator rises to a high Rouge rooftop: an Ampharos crackles pink - a Rogue Mega!)"], "(The Ampharos's tail light dims to a glow.)")
_ROGUES_21 = [ZA_ROGUE[k] for k in ("mawile", "barbaracle", "ampharos")]
_CRT = _door_spot(CENTRICO, 69, 77)
_add_person(CENTRICO, *_at(CENTRICO, _CRT, 3, 2), _za_fight(
    "Connoisseur Francois", "kx_gentleman.png", ["(Rust job: chase the Battle Connoisseurs off Centrico's court.) Francois: Children, observe a proper battle."],
    "za_mm20_francois", _za_battle("Connoisseur Francois", "GENTLEMAN", "gentleman.png", [444, 705], [47, 47], "Francois: How... unrefined."),
    _ROGUES_21, done=["Francois: We shall lecture elsewhere."]))
_add_person(CENTRICO, *_at(CENTRICO, _CRT, 5, 2), _za_fight(
    "Connoisseur Vivica", "kx_lady.png", ["Vivica: Taste, darling. You have none."], "za_mm20_vivica",
    _za_battle("Connoisseur Vivica", "LADY", "b2_lady.png", [683, 685], [48, 48], "Vivica: Hmph!"),
    ["za_mm20_francois"], done=["Vivica: Jacinthe will hear of this."]))
_add_person(CENTRICO, *_at(CENTRICO, _CRT, 7, 3), _za_fight(
    "Safety Group Rep", "b2_c52.png", ["(A mob blames Quasartico for the wild Pokemon. Your partner gets Jett out; Corbeau keeps the rest of the mob back.)",
                                         "Rep: The Lumiose Safety Group won't let this stand!"], "za_mm20",
    _za_battle("Safety Group Rep", "OFFICE_WORKER", "b2_clerk_m.png", [127, 95, 362], [47, 48, 48],
               "(The mob breaks up.) Corbeau: L is Lysandre, you know. He helped me when I was small. ...The interest is cleared."),
    ["za_mm20_vivica"], done=["Corbeau: Come see me at the office. I want a match."]))
_add_person(RUST, 14, 6, _za_fight(
    "Corbeau", "kxz_corbeau.png", ["Corbeau: The Rust Syndicate's boss. Your Rank C match - and I don't hold back."], "za_mm24",
    _za_battle("Corbeau", "PKMN_TRAINER", "sd_corbeau.png", [24, 130, 407, 545], [50, 51, 51, 52], "Corbeau: Ha! Rank C. You earned it.", mega=545),
    ["za_mm20"], done=["Corbeau: Debts are debts. But you're all right."]))

# ------------------------------------------------------- MM25: a showdown on the court (Lida, Naveen)
HOTEL_Z["scenes"].append({"trigger": "enter", "condition": ["za_mm24", "not:za_mm25_tip"], "flag": "za_mm25_tip", "cast": [],
                          "call": ["(Corbeau checks into Hotel Z - and leaves a tip of exactly $100,000. Philippe collects it on the spot.)",
                                   "AZ: Lida, Naveen - Mega Stones and Mega Rings, for you both. Now show this one on the court."]})
_add_person(LUMIOSE_PLAZAS, *_at(LUMIOSE_PLAZAS, _HZ_OUT, 6, 5), _za_fight(
    "Lida ", "kxz_lida.png", ["Lida: My Staryu can't Mega Evolve yet. Doesn't matter."], "za_mm25_lida",
    _za_battle("Lida", "PKMN_TRAINER", "sd_lida.png", [693, 583, 587, 120], [46, 46, 47, 48], "Lida: Next time, Starmie."),
    ["za_mm25_tip"], done=["Lida: Naveen's next."]))
_add_person(LUMIOSE_PLAZAS, *_at(LUMIOSE_PLAZAS, _HZ_OUT, 8, 5), _za_fight(
    "Naveen  ", "kxz_naveen.png", ["Naveen: Mega Scrafty and me - in style!"], "za_mm25",
    _za_battle("Naveen", "PKMN_TRAINER", "sd_naveen.png", [168, 302, 553, 560], [48, 48, 49, 50], "Naveen: Still stylish in defeat.", mega=560),
    ["za_mm25_lida"], done=["Naveen: Team MZ's the best."]))

# --------------------------------------- MM26-29: the SBC's invitation, three Rogue Megas, the Jacinthe Zone
_COU = LUMIOSE_PLAZAS_S["rooms"]["couture"]
_add_person(_COU, *_near_open(_COU, 6, 6), _za_fight(
    "Asami", "kxz_asami.png", ["(Lebanne, the SBC's maid, invites you to dinner at Hotel Richissime. The suit here costs too much...)",
                                   "Asami: A dinner with the SBC? Then show me you battle like you belong there."], "za_mm26_asami",
    _za_battle("Asami", "FURISODE_GIRL", "sd_asami.png", [671], [50], "Asami: Lovely. You'll fit right in."),
    ["za_mm25"], done=["Asami: Enjoy the dinner. Hotel Richissime, fifth floor."]))
_RICH = LUMIOSE_NORTH_E["rooms"]["hotel_5f"]
_RICH.setdefault("scenes", []).append({"trigger": "enter", "condition": ["za_mm26_asami", "not:za_mm26_dinner"], "flag": "za_mm26_dinner", "cast": [],
                                        "call": ["Jacinthe: Welcome. Two aces from each crew - DYN4MO, the Fist of Justice, the Rust Syndicate, Team MZ - for my tournament.",
                                                 "(Vinnie calls: Rogue Megas - a Froslass, an Altaria, a Venusaur. Your partner refuses Jacinthe.)",
                                                 "Jacinthe: Refuse ME? We shall see."]})
_rogue(LUMIOSE_NORTH, (_QUA[0] + 6, _QUA[1] + 2), "froslass", 478, "Froslass", 53, "FROSLASSITE", ["za_mm26_dinner"],
       ["(Icicles rain on the street - a Froslass glows pink, a Rogue Mega!)"], "(The Froslass drifts away. Jacinthe's hologram watches.)")
_rogue(CENTRICO, (_CRT[0] - 3, _CRT[1] + 2), "altaria", 334, "Altaria", 53, "ALTARIANITE", ["za_mm26_dinner"],
       ["(An Altaria wheels above Centrico, pink and wild - a Rogue Mega that never lands!)"], "(The Altaria glides down, calm.)")
_VEN = _door_spot(LUMIOSE_SOUTH_W, 64, 125)
_rogue(LUMIOSE_SOUTH_W, (_VEN[0] + 3, _VEN[1] + 2), "venusaur", 3, "Venusaur", 53, "VENUSAURITE", ["za_mm26_dinner"],
       ["(Thorns cover the square: a Venusaur glows pink - a Rogue Mega!)"], "(The thorns wither. The Venusaur rests.)")
_ROGUES_27 = [ZA_ROGUE[k] for k in ("froslass", "altaria", "venusaur")]
_add_person(LUMIOSE_PLAZAS, *_at(LUMIOSE_PLAZAS, _HZ_OUT, -5, 2), _za_fight(
    "SBC member", "kx_gentleman.png", ["(Outside Hotel Z, Jacinthe's Society blocks the street. Her hologram: Come to my tournament.)",
                                       "SBC member: Lady Jacinthe insists."], "za_mm26_sbc1",
    _za_battle("SBC member", "GENTLEMAN", "gentleman.png", [303, 707], [52, 52], "SBC member: Pardon me."),
    _ROGUES_27, done=["SBC member: The street stays ours."]))
_add_person(LUMIOSE_PLAZAS, *_at(LUMIOSE_PLAZAS, _HZ_OUT, -7, 3), _za_fight(
    "SBC member ", "kx_lady.png", ["SBC member: Dragons, darling."], "za_mm26_sbc2",
    _za_battle("SBC member", "LADY", "b2_lady.png", [148, 372], [52, 52], "SBC member: Hmph."),
    ["za_mm26_sbc1"], done=["SBC member: Lebanne is the last of us."]))
_add_person(LUMIOSE_PLAZAS, *_at(LUMIOSE_PLAZAS, _HZ_OUT, -9, 2), _za_fight(
    "Lebanne", "kxz_lebanne.png", ["Lebanne: I see to my lady's guests. And then I battle them."], "za_mm26",
    _za_battle("Lebanne", "MAID", "sd_lebanne.png", [715, 697, 445, 691], [53, 53, 53, 54],
               "Lebanne: The street is yours. My lady awaits you at Hotel Richissime.", mega=691),
    ["za_mm26_sbc2"], done=["Lebanne: Hotel Richissime. The tournament."]))


# ======================================================================== batch 14c: Legends Z-A, Main Missions 30-37 (11-30)
# Rank B (Jacinthe's tournament at Hotel Richissime, Zygarde 50%), Vinnie's summons, the Rogue Mega Dragonite /
# Tyranitar / Starmie (Philippe), Rank A (Emma, Mable, Nouveau Cafe, Griselle at Lysandre Cafe, Lysandre Labs as Z-A
# has them, AZ's confession, Grisham), Prism Tower's dark turn (your partner) and Operation Protect Lumiose (the crews'
# street waves, Ange Floette, Zygarde's Complete Forme, the Zygardite). ZA_OUTLINE.md MM30-37 (Bulbapedia's Z-A
# walkthrough Parts 23-26), our own words. Starts at za_mm26 (14b's Jacinthe Zone). Levels: ZL (Jordan, questions 22).
ZA_FINAL = {152: 154, 498: 500, 158: 160}   # (Meganium, Emboar, Feraligatr)
ZA_14C = "za_mm26"


_SEEDS = {id(m): _door_spot(m, z, rz) for m, z, rz in ((LUMIOSE_PLAZAS, 67, 93), (LUMIOSE_PLAZAS_S, 68, 128), (LUMIOSE_SOUTH_W, 64, 125),
                                                         (LUMIOSE_NORTH, 65, 72), (LUMIOSE_NORTH_E, 66, 135), (LUMIOSE_SOUTH, 63, 75),
                                                         (CENTRICO, 69, 77))}


def _street(m, x, y):
    """The open street tile nearest (x, y) that you can walk to from one of the map's doors (a Lumi Cab stop's)."""
    rows = m["art"]
    seed = tuple(_SEEDS[id(m)])
    seen, todo = {seed}, [seed]
    while todo:
        a, b = todo.pop()
        for n in ((a + 1, b), (a - 1, b), (a, b + 1), (a, b - 1)):
            if 0 <= n[1] < len(rows) and 0 <= n[0] < len(rows[0]) and n not in seen and rows[n[1]][n[0]] == ".":
                seen.add(n)
                todo.append(n)
    return list(min(seen, key=lambda t: abs(t[0] - x) + abs(t[1] - y)))


def _za_pair(text, sheet, lines, flag, cond, foes, partner, won, done=None):
    """A street wave of MM37: you and a crew's ace (partner: name, sprite, team, Z-A levels, its Mega) against Rogue Megas
    side by side (foes: two lists of (species, Z-A level)), every foe Mega Evolved as in Z-A (mega_all: both of a pair)."""
    def foe(group):
        return _za_battle("Rogue Mega " + " and ".join(_ZA_NAMES.get(s, str(s)) for s, _l in group), "POKEMON", "ow:%d" % group[0][0],
                          [s for s, _l in group], [lv for _s, lv in group], won, mega=[s for s, _l in group], mega_all=True,
                          is_boss_battle=True)
    first = foe(foes[0])
    pname, psprite, pteam, plv, pmega = partner
    first["battle_options"] = {"double": True,
                               "partner": {"name": pname, "class": "PKMN_TRAINER", "sprite": psprite, "team": list(pteam),
                                           "levels": [ZL(v) for v in plv], "mega": pmega},
                               "second_trainer": foe(foes[1])}
    return _za_fight(text, sheet, lines, flag, first, cond, done=done)


_ZA_NAMES = {214: "Heracross", 94: "Gengar", 445: "Garchomp", 18: "Pidgeot", 115: "Kangaskhan", 9: "Blastoise", 208: "Steelix",
             306: "Aggron", 373: "Salamence", 282: "Gardevoir", 475: "Gallade", 142: "Aerodactyl", 376: "Metagross", 65: "Alakazam"}


def _gift_scene(m, flag, key, lines, ev):
    """Something handed over once a battle's flag is set (a battle sets only its flag): a whole-map scene."""
    m.setdefault("scenes", []).append({"trigger": {"zone": [0, 0, 255, 255]}, "condition": [flag, "not:" + key], "flag": key,
                                       "cast": [], "call": list(lines), "event": dict(ev)})


# ------------------------------------------------ Z-A's leftover mission pieces (12-14 canon gap G3, Jordan's pick)
# Klefki's catch in the sewers (MM19), the Rust Syndicate's first two jobs (MM20: the Gengar flat, the sewer crystals with
# TM Taunt at the far end), and the missions' TMs: Rock Smash (Mable, MM03), Volt Switch (Canari, MM14), Bulk Up (Ivor,
# MM19), Gunk Shot (Corbeau, MM24). The Wild Zones' TMs come with the Wild Zones (gap G10). Our TM numbers, by move.
_gift_scene(LUMIOSE_SOUTH["rooms"]["lab_3f"], "za_mm03", "za_got_tm_rock_smash",
            ["Mable: And take this TM - Rock Smash. Boulders are everywhere in this city these days."], {"gift_item": {"TM294": 1}})
_gift_scene(RACINE, "za_mm14", "za_got_tm_volt_switch", ["(Canari tosses you a TM: Volt Switch. \"For the stream's MVP!\")"],
            {"gift_item": {"TM048": 1}})
_gift_scene(DOJO, "za_mm19", "za_got_tm_bulk_up", ["Ivor: A Fist of Justice owes its debts. Take this - TM Bulk Up."],
            {"gift_item": {"TM064": 1}})
_gift_scene(RUST, "za_mm24", "za_got_tm_gunk_shot", ["Corbeau: And something for the road. TM Gunk Shot - use it in good health."],
            {"gift_item": {"TM102": 1}})
# MM19: past the sewers' locked gate a wild Klefki jingles its keys - Emma throws you 10 Ultra Balls to catch it (in Z-A
# it's the only Klefki of the story, there just this mission). Battle or catch: once.
_gift_scene(SEWERS, "za_mm19_canari", "za_mm19_ultra",
            ["(Emma catches you up at the sewer door.) Emma: A Klefki's been jangling down here all week. Take these - it's slippery!"],
            {"gift_item": {"ULTRA_BALL": 10}})
_add_person(SEWERS, 12, 15, {"text": "Klefki", "action": "EVENT", "color": "RED", "_look": "mon:707",
                             "condition": ["za_mm19_canari", "not:za_mm19", "not:za_klefki"],
                             "event": {"world": "kalos_story", "lines": ["(Jingle-jangle! A wild Klefki is fiddling with the gate's lock.)"],
                                       "legend": {"id": 707, "name": "Klefki", "level": ZL(43), "victory_flag": "za_klefki"}}})
# MM20, job 1: squatters in a flat by Cafe Soleil - a Gengar and two Gastly. Battle them out or catch them.
_FLAT = LUMIOSE_SOUTH_W["rooms"]["office_south_2f"]
_FLAT.setdefault("scenes", []).append({"trigger": "enter", "condition": ["za_mm20_philippe", "not:za_flat_seen"], "flag": "za_flat_seen", "cast": [],
                                       "call": ["(The flat Philippe sent you to. Something giggles in the dark... squatters: a Gengar and two Gastly!)",
                                                "(Battle them out of here - or catch them.)"]})
for _i, (_pid, _nm, _lv, _xy) in enumerate([(94, "Gengar", 46, (4, 6)), (92, "Gastly", 44, (8, 5)), (92, "Gastly", 44, (6, 11))]):
    _add_person(_FLAT, *_near_open(_FLAT, *_xy), {
        "text": _nm + " " * _i, "action": "EVENT", "color": "RED", "_look": "mon:%d" % _pid,
        "condition": ["za_mm20_philippe", "not:za_flat_%d" % _i],
        "event": {"world": "kalos_story", "lines": ["(The %s cackles and lunges!)" % _nm],
                  "legend": {"id": _pid, "name": _nm, "level": ZL(_lv), "victory_flag": "za_flat_%d" % _i}}})
_FLAT["scenes"].append({"trigger": {"zone": [0, 0, 255, 255]}, "condition": ["za_flat_0", "za_flat_1", "za_flat_2", "not:za_flat_job"],
                        "flag": "za_flat_job", "cast": [], "call": ["(The flat's quiet at last. One job done for the Rust Syndicate.)"]})
# MM20, job 2: smash every Mega Crystal in the sewers (the shards sell, at the stone shop), TM Taunt at the far end.
for _i, _xy in enumerate([(12, 22), (20, 19), (12, 10), (6, 5)]):
    _add_person(SEWERS, *_near_open(SEWERS, *_xy), {
        "text": "Mega Crystal" + " " * _i, "action": "EVENT", "no_tag": True, "_look": "sheet:obj_mega_crystal.png",
        "condition": ["za_mm20_philippe", "not:za_sewer_crystal_%d" % _i],
        "event": {"lines": ["(You smash the Mega Crystal! It bursts into glittering Mega Shards - the stone shop pays for those.)"],
                  "gift_item": {"money": 500}, "flag": "za_sewer_crystal_%d" % _i}})
_add_person(SEWERS, *_near_open(SEWERS, 5, 4), dict(_ball("TM at the far end", "TM087", "za_sewer_tm", name="TM Taunt"),
                                                   condition=["za_mm20_philippe"]))
SEWERS.setdefault("scenes", []).append({"trigger": {"zone": [0, 0, 255, 255]},
                                        "condition": ["za_sewer_crystal_%d" % i for i in range(4)] + ["not:za_sewer_job"],
                                        "flag": "za_sewer_job", "cast": [],
                                        "call": ["(Not a crystal left down here. Another job done for the Rust Syndicate.)"]})


# ------------------------------------------------------------------------- Main Mission 30: Reaching Rank B (MM30)
# Jacinthe's crew tournament in Hotel Richissime's second floor (the ballroom floor): a fixed bracket, then Zygarde.
_RICH = LUMIOSE_NORTH_E["rooms"]["hotel_2f"]
_add_person(_RICH, *_near_open(_RICH, 20, 8), _say(
    "Lebanne", "Lebanne: The tournament hall, Team MZ. Lady Jacinthe's bracket is fixed: three crews' aces, then the lady herself.",
    _look="sheet:kxz_lebanne.png", condition=[ZA_14C, "not:za_mm30"]))
_add_person(_RICH, *_near_open(_RICH, 12, 14), _za_fight(
    "Canari", "kxz_canari.png", ["Canari: Live from Hotel Richissime! DYN4MO's ace versus Team MZ - chat, are you ready?"], "za_mm30_canari",
    _za_battle("Canari", "PKMN_TRAINER", "sd_canari.png", [695, 181, 618, 604], [53, 54, 54, 55], mega=604,
               won="Canari: Aww, the stream's gonna love this anyway. Go get 'em!"),
    [ZA_14C], done=["Canari: Next round's the Fist of Justice. Ivor hits hard."]))
_add_person(_RICH, *_near_open(_RICH, 20, 14), _za_fight(
    "Ivor", "kxz_ivor.png", ["Ivor: The Fist of Justice fights for every Pokemon in this city. Show me your fist!"], "za_mm30_ivor",
    _za_battle("Ivor", "PKMN_TRAINER", "sd_ivor.png", [214, 308, 68, 870], [53, 54, 54, 55], mega=870,
               won="Ivor: A strong fist - and a kind one. I accept it."),
    ["za_mm30_canari"], done=["Ivor: Corbeau's next. Watch his Scolipede."]))
_add_person(_RICH, *_near_open(_RICH, 28, 14), _za_fight(
    "Corbeau", "kxz_corbeau.png", ["Corbeau: The Rust Syndicate pays its debts and collects its dues. Today you pay."], "za_mm30_corbeau",
    _za_battle("Corbeau", "PKMN_TRAINER", "sd_corbeau.png", [24, 130, 407, 545], [54, 55, 55, 56], mega=545,
               won="Corbeau: Hm. Consider your account settled."),
    ["za_mm30_ivor"], done=["Corbeau: The final's yours. ...What's that noise?"]))
_add_person(_RICH, *_near_open(_RICH, 20, 20), dict(_za_fight(
    "Zygarde", "kx_clerk.png", ["(Before the final, the doors burst open: Zygarde - and L behind it.)",
                                "(Cells stream in from every corner of the hall and gather. Zygarde grows into its 50% Forme.)",
                                "L: It wants to measure you again. Show it everything."], "za_mm30_zygarde",
    _za_battle("Zygarde", "POKEMON", "ow:718", [718], [57], is_boss_battle=True,
               won="(Zygarde steadies, satisfied, and slips away with L.)"),
    ["za_mm30_corbeau"]), _look="mon:718"))   # (no done lines: it goes with L, as the line says)
_add_person(_RICH, *_near_open(_RICH, 20, 26), _za_fight(
    "Jacinthe", "kxz_jacinthe.png", ["Jacinthe: What a commotion. Still - a tournament needs its final. The Society of Battle Connoisseurs awaits you."],
    "za_mm30", _za_battle("Lady Jacinthe", "PKMN_TRAINER", "sd_jacinthe.png", [703, 303, 699, 282, 36], [57, 58, 58, 58, 59], mega=36,
                          won="Jacinthe: Exquisite. Rank B is yours, and a little something from my collection."),
    ["za_mm30_zygarde"], done=["Jacinthe: Do call on the Society again. We adore a good battle."]))
_gift_scene(_RICH, "za_mm30", "za_got_tm_play_rough", ["(Jacinthe hands you a TM: Play Rough.)"], {"gift_item": {"TM127": 1}})

# ------------------------------------------------------------------------- Main Mission 31: A Summons from Vinnie (MM31)
HOTEL_Z["scenes"].append({"trigger": "enter", "condition": ["za_mm30", "not:za_mm31a"], "flag": "za_mm31a", "cast": [],
                          "call": ["AZ: Rank B. Then hear me: Floette's Mega Evolution answers only the strongest Mega user.",
                                   "AZ: Vinnie has called for you. Quasartico Inc., on North Boulevard."]})
_Q2 = LUMIOSE_NORTH["rooms"]["office2"]
_add_person(_Q2, *_near_open(_Q2, 12, 6), {
    "text": "Jett", "action": "EVENT", "_look": "sheet:kxz_jett.png", "condition": ["za_mm31a", "not:za_mm31"],
    "event": {"lines": ["Jett: Thank you for the other night - that mob could have turned ugly. Quasartico wants harmony in Lumiose. Truly.",
                        "Jett: The Mega Energy behind the Rogue Megas pours from Prism Tower. Not from us.",
                        "Vinnie: Three new cases came in: a Dragonite, a Tyranitar and a Starmie. Team MZ, they're yours."],
              "flag": "za_mm31"}})

# ------------------------------------------------------------- Main Missions 32-34: three Rogue Megas (any order, Z-A Lv. 58)
_rogue(LUMIOSE_PLAZAS_S, tuple(_street(LUMIOSE_PLAZAS_S, 150, 60)), "dragonite", 149, "Dragonite", 58, "DRAGONINITE", ["za_mm31"],
       ["(A Dragonite circles over the plazas, glowing pink - a Rogue Mega gathering a Hyper Beam. Stop its charge!)"],
       "(The Dragonite lands, worn out and calm.)")
_rogue(LUMIOSE_SOUTH_W, tuple(_street(LUMIOSE_SOUTH_W, 40, 100)), "tyranitar", 248, "Tyranitar", 58, "TYRANITARITE", ["za_mm31"],
       ["(The street sinks into quicksand around a pink-glowing Tyranitar. A sandstorm howls off its back.)"],
       "(The sand settles. The Tyranitar lies down, quiet.)")
# Bleu District: the Rust Syndicate has it cordoned off; Philippe tests you first (Z-A gives no stone for this one).
_BLEU = (170, 100)
_add_person(LUMIOSE_PLAZAS, *_street(LUMIOSE_PLAZAS, _BLEU[0] - 4, _BLEU[1]), _za_fight(
    "Philippe", "kxz_philippe.png", ["Rust Grunt: Bleu District's closed, kid.",
                                    "Philippe: Let them through - if they can get past me. The Syndicate doesn't hand its business to weaklings."],
    "za_philippe", _za_battle("Philippe", "PKMN_TRAINER", "sd_philippe.png", [208, 212, 306, 227], [56, 56, 56, 57], mega=227,
                              won="Philippe: Fine. The Starmie's yours - go on through."),
    ["za_mm31"], done=["Philippe: Corbeau will hear you did the Syndicate a favour."]))
ZA_ROGUE.setdefault("starmie", "za_rogue_starmie")
_add_person(LUMIOSE_PLAZAS, *_street(LUMIOSE_PLAZAS, *_BLEU), {
    "text": "Rogue Mega Starmie", "action": "EVENT", "_look": "mon:121", "color": "RED",
    "condition": ["za_philippe", "not:" + ZA_ROGUE["starmie"]],
    "event": {"lines": ["Lida: There it is - a Starmie gone Rogue. I'll keep the crowd back. Go!"], "flag": ZA_ROGUE["starmie"],
              "battle": _za_battle("Rogue Mega Starmie", "POKEMON", "ow:121", [121], [58 + ROGUE_UP],
                                   "(The Starmie's core dims to a calm red. Lida: Starmie... you're all right now.)",
                                   mega=121, is_boss_battle=True)}})
# (12-01: Z-A hands its Starminite to Lida (MM25); the menu-era Bleu District's button was the player's only one, and
#  that district is gone - so the stone glints where the Starmie stood, as every other Rogue Mega's does)
LUMIOSE_PLAZAS.setdefault("scenes", []).append({"trigger": {"zone": [0, 0, 255, 255]}, "condition": [ZA_ROGUE["starmie"], "not:za_got_starmie"],
                                                "flag": "za_got_starmie", "cast": [],
                                                "call": ["(The pink glow fades. Something glitters where it stood: the Starminite!)",
                                                         "Lida: Keep it. Starmie and I will earn our own."],
                                                "event": {"gift_item": {"STARMINITE": 1}}})

# --------------------------------------------------------------------------- Main Mission 35: Reaching Rank A (MM35)
HOTEL_Z["scenes"].append({"trigger": "enter", "condition": [ZA_ROGUE["dragonite"], ZA_ROGUE["tyranitar"], ZA_ROGUE["starmie"],
                                                              "not:za_mm35a"], "flag": "za_mm35a", "cast": [],
                          "call": ["AZ: Your last promotion match is against someone who calls himself Grisham. A false name.",
                                   "AZ: Emma at the Looker Bureau may know more."]})
_add_person(BUREAU, *_near_open(BUREAU, 8, 6), _za_fight(
    "Emma", "kxz_emma_za.png", ["Emma: Grisham? I know the name. But a detective doesn't hand out answers for free - battle me first."],
    "za_mm35_emma", _za_battle("Emma", "PKMN_TRAINER", "sd_emma.png", [181, 303, 428, 448, 687], [57, 57, 57, 57, 58], mega=687,
                               won="Emma: Grisham founded Team Flare Nouveau, from Team Flare's old trainees. And L... L is Lysandre. He's trying to save Lumiose."),
    ["za_mm35a"], done=["Emma: Ask Mable. She was Team Flare too, once."]))
_LAB3 = LUMIOSE_SOUTH["rooms"]["lab_3f"]
_add_person(_LAB3, *_near_open(_LAB3, 10, 8), {
    "text": "Mable", "action": "EVENT", "_look": "sheet:kxz_mable_za.png", "condition": ["za_mm35_emma", "not:za_mm35_mable"],
    "event": {"lines": ["Mable: ...Yes, I was Team Flare. A plea deal kept me out of prison, and now the mayor keeps me on a short leash.",
                        "Mable: Grisham? Try the Nouveau Cafe food truck on Vert Street, near Hotel Z. The owner. The waitress is Griselle."],
              "flag": "za_mm35_mable"}})
_NOUV = (_HZ[0] + 7, _HZ[1] + 4)
_add_person(LUMIOSE_PLAZAS, *_street(LUMIOSE_PLAZAS, *_NOUV), _say(
    "Nouveau Cafe", "Grisham: One coffee, on the house. You want the truth about this city before you battle me? Then see it.",
    "Grisham: Meet me at the old Lysandre Cafe. Griselle will let you in - if you get past her.",
    _look="sheet:kxz_grisham.png", condition=["za_mm35_mable", "not:za_mm35"]))
_LCAFE = LUMIOSE_PLAZAS["rooms"]["lysandre_cafe"]
_add_person(_LCAFE, *_near_open(_LCAFE, 6, 6), _za_fight(
    "Griselle", "kxz_griselle.png", ["Griselle: Team Flare Nouveau's base. Grisham says you may come in. I say prove it."],
    "za_mm35_griselle", _za_battle("Griselle", "PKMN_TRAINER", "px_griselle.png", [663, 323, 142, 376, 668], [59, 59, 60, 60, 61], mega=668,
                                   won="Griselle: ...Go on, then. The Labs are below. The power's out - switch it on, zone by zone."),
    ["za_mm35_mable"], done=["Griselle: Three key cards, three zones. Then the lift to B3F."]))
# Lysandre Labs as Z-A has them: three power zones (a key card in each), the Alpha Aegislash's gate, then B3F's story.
for _rm, _card, _flag, _need in (("lab_ne", "A", "za_card_a", ["za_mm35_griselle"]), ("reports", "B", "za_card_b", ["za_card_a"]),
                                 ("rest", "C", "za_card_c", ["za_card_b"])):
    _r = LABS["rooms"][_rm]
    _add_person(_r, *_near_open(_r, 5, 5), {"text": "Power panel", "action": "EVENT", "_look": "sheet:obj_power_panel.png", "no_tag": True,
                                             "condition": list(_need) + ["not:" + _flag],
                                             "event": {"lines": ["(You switch on the zone's power panel. The lights hum back to life.)",
                                                                 "(On the console: Lab Key Card %s.)" % _card], "flag": _flag}})
_add_person(LABS["rooms"]["reports"], *_near_open(LABS["rooms"]["reports"], 5, 12), {
    "text": "Something sparkling", "action": "EVENT", "condition": ["za_card_b", "not:za_got_dawn_stone"],
    "event": {"lines": ["(A Dawn Stone, left among the old reports.)"], "gift_item": {"DAWN_STONE": 1}, "flag": "za_got_dawn_stone"}})
_DEF = LABS["rooms"]["defenders"]
for _o in _DEF["people"]:   # (12-01: X's masked pair are five years gone by Z-A's visit)
    if isinstance(_o, dict) and _o.get("text") in ("Masked man", "Masked woman"):
        _o["condition"] = list(_o.get("condition") or []) + ["not:" + ZA_GO]
_add_person(_DEF, *_near_open(_DEF, 5, 9), dict(_za_fight(
    "Aegislash", "kx_clerk.png", ["(Key Card C opens the last door. An Alpha Aegislash and two Honedge stand guard.)"], "za_aegislash",
    dict(_za_battle("Alpha Aegislash", "POKEMON", "ow:681", [681], [60], "(The blades fall still. The way to the lift is clear.)",
                    is_boss_battle=True),
         battle_options={"double": True, "second_trainer": _za_battle("Honedge", "POKEMON", "ow:679", [679, 679], [58, 58], "...")}),
    ["za_card_c"]), _look="mon:681"))
LABS["rooms"]["b3"].setdefault("scenes", []).append({
    "trigger": "enter", "condition": ["za_aegislash", "not:za_mm35_labs"], "flag": "za_mm35_labs", "cast": [],
    "call": ["Grisham: AZ's machine stood here. The one that ended a war three thousand years ago, and nearly ended Kalos five years ago.",
             "(Footsteps. L comes in - Lysandre - and Zygarde with him.)",
             "Lysandre: Five years ago Zygarde shielded everyone from the ultimate weapon. Me too. It was left weak.",
             "Lysandre: It needs all of its Cells to destroy a device hidden inside Prism Tower.",
             "Grisham: And for that, someone must carry AZ's Floette to it. Ask your hotel's owner what he built."]})
HOTEL_Z_2F.setdefault("scenes", []).append({
    "trigger": "enter", "condition": ["za_mm35_labs", "not:za_mm35_az"], "flag": "za_mm35_az", "cast": [],
    "call": ["(On Hotel Z's roof, AZ waits under the night sky.)",
             "AZ: I built it. Ange - the device inside Prism Tower. It was meant to give life.",
             "AZ: Now it leaks Mega Energy over the city. That is what drives the Pokemon Rogue.",
             "AZ: A Trainer must take Mega Floette to Ange to stop it.",
             "(Your partner, Lida and Naveen stand together: Team MZ won't hand Floette to anyone. You'll beat Grisham instead.)"]})
_add_person(LUMIOSE_PLAZAS, *_street(LUMIOSE_PLAZAS, _NOUV[0] + 2, _NOUV[1] + 1), _za_fight(
    "Grisham", "kxz_grisham.png", ["Grisham: Team MZ keeps Floette, then. So be it - but you'll earn Rank A from me. Six Pokemon. No mercy."],
    "za_mm35", _za_battle("Grisham", "PKMN_TRAINER", "sd_grisham.png", [675, 687, 668, 248, 373, 6], [61, 61, 61, 62, 62, 63],
                          mega=6,   # (his Mega Charizard X: a trainer's Mega is the species' first form, X)
                          won="Grisham: Rank A. ...Then protect this city, Team MZ. Team Flare Nouveau will be watching."),
    ["za_mm35_az"], done=["Grisham: Coffee's still on the house."]))

# --------------------------------------------------------------------- Main Mission 36: Prism Tower's Dark Turn (MM36)
HOTEL_Z["scenes"].append({"trigger": "enter", "condition": ["za_mm35", "not:za_mm36a"], "flag": "za_mm36a", "cast": [],
                          "call": ["(The floor shakes. Out of the window, Prism Tower glows pink.)",
                                   "AZ: If the tower goes fully Rogue, the whole city follows. Mega Floette must reach its heart.",
                                   "AZ: There it can merge with Ange and calm it. Go to Centrico Plaza - both of you."]})


def _mz_final(name, sheet):
    out = []
    for s in ZA_STARTERS:
        beat, beats = ZA_OTHERS[s]
        b = _za_battle(name, "PKMN_TRAINER", "b2_ace_trainer_f.png" if name == "Taunie" else "b2_ace_trainer_m.png",
                       [678, 706, 713, 310, ZA_FINAL[beat], ZA_FINAL[beats]], [62, 62, 62, 63, 63, 64], mega=ZA_FINAL[beats],
                       won="%s: ...You win. But you're needed for Zygarde - so I'll be the one to climb. Watch the tower for me." % name)
        # (12-14 gap G3, as Z-A: this one may be lost - the story goes on either way)
        b["battle_options"] = {"loss_ok": True}
        b["dialogue"]["player_lost"] = ["%s: I win! ...And you're needed down here for Zygarde anyway. I'll climb. Watch the tower for me." % name]
        out.append(dict(_za_fight(name, sheet, ["%s: Only one of us can take Floette up the tower. Let's settle it the Team MZ way." % name],
                                  "za_mm36_partner", b, ["za_mm36a"]),
                        condition=["world:kalos_story:za_starter:%d" % s, "za_mm36a", "not:za_mm36_partner"]))
    return out


_add_person(CENTRICO, *_street(CENTRICO, 60, 70), _mz(_mz_final))
CENTRICO["rooms"]["tower"].setdefault("scenes", []).append({
    "trigger": "enter", "condition": ["za_mm36_partner", "not:za_mm36"], "flag": "za_mm36", "cast": [],
    "call": ["(Up in the tower's control room your partner Mega Evolves Floette, and streams the climb to you.)",
             "(Floette rises into the light at the tower's heart - and merges with Ange.)",
             "(The pink glow fades. Prism Tower is calm... for now.)"]})

# ------------------------------------------------------------------ Main Mission 37: Operation Protect Lumiose (MM37)
CENTRICO["scenes"] = CENTRICO.get("scenes") or []
CENTRICO["scenes"].append({"trigger": "enter", "condition": ["za_mm36", "not:za_mm37a"], "flag": "za_mm37a", "cast": [],
                           "call": ["(Ange fights back: Floette's vines burst from the tower, and it readies Light of Ruin over the city.)",
                                    "L: Zygarde is on the Magenta rooftops. Every crew in Lumiose will clear you a way. Go!"]})
_WAVES = [
    (LUMIOSE_PLAZAS, (_HZ[0] + 2, _HZ[1] + 6), "Lida", "kxz_lida.png", "za_mm37_1", "za_mm37a",
     [[(214, 62)], [(94, 62)]], ("Lida", "sd_lida.png", [121], [62], 121),
     "Lida: I've got your back - Heracross and Gengar, both Rogue!"),
    (LUMIOSE_NORTH, (100, 70), "Ivor", "kxz_ivor.png", "za_mm37_2", "za_mm37_1",
     [[(445, 62)], [(18, 62), (115, 62)]], ("Ivor", "sd_ivor.png", [870], [62], 870),
     "Ivor: The Fist of Justice clears the road! Three of them, all at once!"),
    (LUMIOSE_SOUTH_W, (50, 80), "Canari", "kxz_canari.png", "za_mm37_3", "za_mm37_2",
     [[(9, 62)], [(208, 62)]], ("Canari", "sd_canari.png", [604], [62], 604),
     "Canari: Up the Racine scaffolding - DYN4MO's live! Blastoise and Steelix in the way!"),
    (LUMIOSE_NORTH_E, (40, 90), "Lebanne", "kxz_lebanne.png", "za_mm37_4", "za_mm37_3",
     [[(306, 62)], [(373, 62)]], ("Lebanne", "sd_lebanne.png", [691], [62], 691),
     "Lebanne: My lady's Zone holds the rest back. Aggron and Salamence are ours."),
    (LUMIOSE_PLAZAS_S, (80, 50), "Corbeau", "kxz_corbeau.png", "za_mm37_5", "za_mm37_4",
     [[(282, 62)], [(475, 62)]], ("Corbeau", "sd_corbeau.png", [545], [62], 545),
     "Corbeau: The Syndicate's ladder goes up to the roofs. Gardevoir and Gallade first."),
    (LUMIOSE_SOUTH, (90, 40), "Grisham", "kxz_grisham.png", "za_mm37_6", "za_mm37_5",
     [[(142, 62)], [(376, 62), (65, 62)]], ("Griselle", "px_griselle.png", [668], [62], 668),
     "Grisham: Team Flare Nouveau holds the last street. Griselle - with them!"),
]
for _m, _at, _who, _sheet, _flag, _after, _foes, _partner, _line in _WAVES:
    _add_person(_m, *_street(_m, *_at), _za_pair(_who, _sheet, [_line], _flag, [_after], _foes, _partner,
                                                    "(The Rogue Megas' glow gutters out. On to the next street!)",
                                                    done=["%s: Go - Zygarde's waiting!" % _who]))
# The finale on the rooftops facing Prism Tower: L has 99 of 100 Cells; yours is the last.
CENTRICO["scenes"].append({"trigger": "enter", "condition": ["za_mm37_6", "not:za_mm37_cell"], "flag": "za_mm37_cell", "cast": [],
                           "call": ["L: Ninety-nine Cells. The hundredth has travelled with you since the day you arrived.",
                                    "(The speck on your sleeve glows: the last Cell drifts off and joins the others. Zygarde rises in its Complete Forme.)",
                                    "L: It will fight beside you. Command it well."]})
ZYGARDE_ALLY = {"name": "L", "class": "PKMN_TRAINER", "sprite": "g5_l_za.png", "team": [718], "levels": [ZL(70)],
                "forms": ["complete"]}   # (L commands Zygarde in its Complete Forme beside you)
_add_person(CENTRICO, *_street(CENTRICO, 60, 60), {
    "text": "Ange Floette", "action": "EVENT", "_look": "mon:670", "color": "RED", "condition": ["za_mm37_cell", "not:za_mm37"],
    "event": {"lines": ["(Ange Floette hangs over Prism Tower, red and blue flowers blazing. Light of Ruin gathers.)",
                        "(Zygarde's shield rises over you. Together, then!)"],
              "flag": "za_mm37",
              "battle": dict(_za_battle("Ange Floette", "POKEMON", "ow:670", [670], [65],
                                        "(One last super-charged Light of Ruin - Zygarde's light gathers in your hand and hardens into a Mega Stone.)",
                                        mega=670, is_boss_battle=True),
                             battle_options={"double": True, "partner": ZYGARDE_ALLY})}})   # (Z-A gives no level: the street waves' 62 + 3)
_gift_scene(CENTRICO, "za_mm37", "za_got_zygardite",
            ["(Zygarde Mega Evolves. Nihil Light meets Light of Ruin - and the blast bursts into fireworks over Lumiose.)",
             "(Your partner slides out of the tower with Floette, safe. Lumiose is saved.)",
             "(You keep the Zygardite, and find a Max Revive among the rubble.)"],
            {"gift_item": {"ZYGARDITE": 1, "MAX_REVIVE": 1}})


# ========================================================== batch 14e: Legends Z-A, Main Missions 38-39 (11-30)
# After the credits (Serebii's Z-A main mission pages: Bulbapedia's Part 27+ refuse fetching): Team MZ keep Hotel Z
# open; Jett and Vinnie at Prism Tower settle your Rank A wish - the Royale goes on, the Infinite Royale; your partner's
# battle (Z-A: after the 15th Reward Match - the Reward Matches themselves are the Royale grind, out of scope), Emma's
# news (Jett is your partner's grandmother), and your partner gives you Floette. Ends at za_mm39: batch 14d's start
# (MM40-42, kalos-ahead).
ZA_FINAL = {152: 154, 498: 500, 158: 160}   # (the starters' last stages: Meganium, Emboar, Feraligatr)
HOTEL_Z["scenes"].append({"trigger": "enter", "condition": ["za_got_zygardite", "not:za_mm38a"], "flag": "za_mm38a", "cast": [],
                          "call": ["(A Poke Ball waits on the table in room 202: AZ's Lucario. It's yours to look after now.)",
                                   "Lida: Rank A, and you still haven't claimed your wish.",
                                   "(Your partner found AZ's will: Hotel Z and Floette are left to Team MZ.)",
                                   "Naveen: Hotel Z stays open, then. And I'm redoing the uniforms. Obviously.",
                                   "(Vinnie calls: meet him at Centrico, by Prism Tower - and bring your wish.)"],
                          "event": {"gift_pokemon": 448, "gift_level": ZL(70)}})
_add_person(CENTRICO, *_street(CENTRICO, _CRT[0] - 2, _CRT[1] + 3), {
    "text": "Jett", "action": "EVENT", "_look": "sheet:kxz_jett.png", "condition": ["za_mm38a", "not:za_mm38"],
    "event": {"lines": ["(Outside Hotel Z, Ivor and Jacinthe agree for once: strong Trainers all over the city is what they both want.)",
                        "Vinnie: Your partner may make a wish too. ...To find the one they're looking for? No? Very well.",
                        "Jett: You reached Rank A. So, what will it be?",
                        "(You answer: We all battle Pokemon together.)",
                        "Jett: Then Quasartico keeps the Royale open - forever. The Infinite Z-A Royale."],
              "flag": "za_mm38"}})
_add_person(LUMIOSE_PLAZAS, *_street(LUMIOSE_PLAZAS, _HZ_OUT[0] + 3, _HZ_OUT[1] + 1), _mz_battle(
    "za_mm39_battle", ["za_royale_14"], ["{mz}: Reward match fifteen is me. Floette and me, at full power!"],
    "{mz}: ...You really are the best. Hey - there's Emma.",
    lambda s: [678, 706, ZA_FINAL[ZA_OTHERS[s][0]], 310, ZA_FINAL[ZA_OTHERS[s][1]], 670], [70, 70, 71, 71, 71, 72], mega=670))
LUMIOSE_PLAZAS.setdefault("scenes", []).append({
    "trigger": {"zone": [0, 0, 255, 255]}, "condition": ["za_mm39_battle", "not:za_mm39"], "flag": "za_mm39", "cast": [],
    "call": ["Emma: I found who you were both looking for. Your partner was searching for Jett - and Jett for your partner.",
             "(Jett is your partner's grandmother. She split from their mother long ago, over where the company was going.)",
             "Jett: I take responsibility for what happened to Lumiose. Will you take over Quasartico?",
             "(Your partner says yes - and there'll be less time for battles now.)",
             "(Your partner: \"Take Floette with you. It wants to see the world.\")"],
    "event": {"gift_pokemon": 670, "gift_level": ZL(72), "gift_item": {"FLOETTITE": 1}}})


# ======================================================================== batch 14d: Legends Z-A after the credits (11-30)
# Main Missions 40-42 (Serebii's Z-A main mission pages, read 11-30; Bulbapedia's Parts 27+ refuse fetches), our own words:
# "The One That Gives" (Mable, three Anomalous Alphas, Xerneas), "The One That Takes" (Grisham, Vinnie's simulator of the
# Rogue Mega Victreebel / Hawlucha / Tyranitar, Yveltal in the street by the Galerie de la Lune in Rouge) and "To Keep the World in
# Balance" (L's six, then Zygarde at Prism Tower). Starts at za_mm39 (MM38-39: the Infinite Royale, Taunie / Urbain and
# Floette's gift). The legends are bosses you can catch, each with its own victory flag, back until caught (legend_back),
# apart from batch 13's (Lumiose's Wild Zones aren't built: the Alphas and Xerneas stand in the streets by Mable's markers).
ZA_14D = "za_mm39"
ZA_LEGEND = {"xerneas": "za_xerneas", "yveltal": "za_yveltal", "zygarde": "za_zygarde"}


def _za_legend(pid, name, zlv, key, cond, lines=(), form=None):
    """A legend on a walked Lumiose map: a wild boss battle you can catch it in (kalos_story's "legend" event - towns have
    no BOSS button), its own victory flag, back the next day until caught."""
    flag = ZA_LEGEND[key]
    return {"text": name, "action": "EVENT", "color": "RED", "_look": "mon:%d" % pid,
            "condition": list(cond) + [{"any": ["not:" + flag, "legend_back:" + flag]}],
            "event": {"world": "kalos_story", "lines": list(lines),
                      "legend": dict({"id": pid, "name": name, "level": ZL(zlv), "victory_flag": flag},
                                     **({"form": form} if form else {}))}}


def _za_after(m, flag, key, lines):
    """A few words once a battle's (or a catch's) flag is set: a whole-map scene."""
    m.setdefault("scenes", []).append({"trigger": {"zone": [0, 0, 255, 255]}, "condition": [flag, "not:" + key], "flag": key,
                                       "cast": [], "call": list(lines)})


# ------------------------------------------------------- Legends: Z-A's Wild Zones (12-14 canon gap G10, Jordan's pick)
# Five gates on Lumiose's streets, one a district; each opens one of its four zones a day (src/world/kalos_wild_zones.py:
# Bulbapedia's walkthrough tables, the fixed Alphas, the TMs). Each zone is a small fenced park (the Friend Safari's meadow
# cut, X has no Wild Zones of its own); its Alphas come back each day.
from src.world import kalos_wild_zones as _WZ   # noqa: E402
_NAMES = json.load(open(os.path.join("assets", "data", "pokemon_names.json"), encoding="utf-8"))
_wzname = lambda pid: _NAMES[str(pid)].replace("-", " ").title()   # noqa: E731
_WZ_MAPS = {"LUMIOSE_CITY": LUMIOSE_SOUTH, "LUMIOSE_SOUTH_WEST": LUMIOSE_SOUTH_W, "LUMIOSE_NORTH": LUMIOSE_NORTH,
            "LUMIOSE_NORTH_EAST": LUMIOSE_NORTH_E, "LUMIOSE_PLAZAS_SOUTH": LUMIOSE_PLAZAS_S}
_WZ_AT = {"LUMIOSE_CITY": (120, 40), "LUMIOSE_SOUTH_WEST": (30, 40), "LUMIOSE_NORTH": (150, 90),
          "LUMIOSE_NORTH_EAST": (70, 40), "LUMIOSE_PLAZAS_SOUTH": (40, 20)}   # (where MM40's Alphas stood: by Mable's markers)
_WZ_LAND = {}
for _g, (_key, _side) in enumerate(_WZ.GATES):
    _m = _WZ_MAPS[_key]
    _gx, _gy = _street(_m, *_WZ_AT[_key])
    _WZ_LAND[_key] = _near_open(_m, _gx, _gy + 1)
    _add_person(_m, _gx, _gy, {"text": "Wild Zone gate", "action": "EVENT", "_look": "sheet:kx_scientist_m.png",
                               "condition": [ZA_GO], "event": {"world": "kalos_story", "wild_zone": _g}})
# (Jordan 12-14: "at least 3x as big and not just a square ... kinda like a safari zone", then "make 20 areas like you did"
#  - every zone a stretch cut out of one of X's own maps, its picture and its paths, picked for the zone's Pokemon: the
#  starter meadow on Route 3, the coast on Route 12, the swamps of Route 14, Santalune Forest, Route 7's riverside, Route 4's
#  gardens, Route 18's rocky valley, Route 10's standing stones, Route 21 by Snowbelle, Route 16's autumn, Route 15's dark
#  woods, Route 19's dragon valley, Pokemon Village, Route 6's great meadow. Only the stretch's largest walkable piece
#  stays open.)
_WZ_CUT = {1: ("KALOS_ROUTE_3", (0, 0, 46, 46)), 2: ("KALOS_ROUTE_12", (24, 24, 46, 46)), 3: ("KALOS_ROUTE_5", (4, 12, 46, 46)),
           4: ("KALOS_ROUTE_14", (0, 56, 46, 46)), 5: ("SANTALUNE_FOREST", (12, 16, 46, 46)),
           6: ("KALOS_ROUTE_7", (72, 16, 50, 28)), 7: ("KALOS_ROUTE_4", (0, 8, 46, 46)), 8: ("KALOS_ROUTE_18", (20, 20, 46, 46)),
           9: ("KALOS_ROUTE_10", (0, 12, 28, 50)), 10: ("KALOS_ROUTE_14", (0, 20, 46, 46)), 11: ("KALOS_ROUTE_7", (8, 12, 46, 46)),
           12: ("KALOS_ROUTE_21", (20, 4, 46, 46)), 13: ("KALOS_ROUTE_16", (24, 24, 46, 46)),
           14: ("KALOS_ROUTE_10", (0, 48, 46, 46)), 15: ("KALOS_ROUTE_15", (20, 4, 46, 46)),
           16: ("KALOS_ROUTE_5", (60, 0, 46, 46)), 17: ("KALOS_ROUTE_22", (8, 0, 46, 46)), 18: ("KALOS_ROUTE_19", (24, 20, 46, 46)),
           19: ("POKEMON_VILLAGE", (12, 4, 46, 46)), 20: ("KALOS_ROUTE_6", (4, 16, 28, 50))}


_WZ_WATER = "o[]{}:~q"   # (the art's water tiles)
_WZ_SEA_ONLY = {72, 73, 90, 91, 116, 117, 118, 119, 120, 121, 129, 130, 131, 170, 171, 211, 222, 223, 224, 226, 230, 318, 319,
                320, 321, 349, 350, 366, 367, 368, 369, 370, 382, 456, 457, 458, 489, 490, 550, 902, 904}   # (no walking on land)


def _wz_park(n):
    """A zone's park: the cut's art (all else wall), its way out at the bottom, where you arrive, spots spread out."""
    key, (x0, y0, w, h) = _WZ_CUT[n]
    src = MAPS[key]
    art = src["art"]
    walk = {(x, y) for y in range(y0, min(y0 + h, len(art))) for x in range(x0, min(x0 + w, len(art[0]))) if art[y][x] in '."'}
    best, seen = set(), set()
    for st in sorted(walk):
        if st in seen:
            continue
        c, todo = {st}, [st]
        while todo:
            x, y = todo.pop()
            for nb in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if nb in walk and nb not in c:
                    c.add(nb)
                    todo.append(nb)
        seen |= c
        best = max(best, c, key=len)
    cx = x0 + w // 2
    ex = max((t for t in best if (t[0], t[1] - 1) in best), key=lambda t: (t[1], -abs(t[0] - cx)))
    arrive = (ex[0], ex[1] - 1)
    rows = [list("c" * len(art[0])) for _ in art]
    for x, y in best:
        rows[y][x] = art[y][x]
    # (the water beside it stays too - its own sea, pond or stream, to Surf and for the water Alphas)
    inwin = lambda x, y: x0 <= x < min(x0 + w, len(art[0])) and y0 <= y < min(y0 + h, len(art))   # noqa: E731
    sea, todo = set(), [t for t in best]
    while todo:
        x, y = todo.pop()
        for nb in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if nb not in sea and nb not in best and inwin(*nb) and art[nb[1]][nb[0]] in _WZ_WATER:
                sea.add(nb)
                todo.append(nb)
    for x, y in sea:
        rows[y][x] = art[y][x]
    rows[ex[1]][ex[0]] = "v"
    wet = lambda x, y: sum(1 for nb in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)) if nb in sea)   # noqa: E731
    shore = sorted(t for t in sea if wet(*t) >= 3 and any(nb in best for nb in ((t[0] + 1, t[1]), (t[0] - 1, t[1]), (t[0], t[1] + 1), (t[0], t[1] - 1))))
    spots, dots = [arrive], [t for t in sorted(best) if art[t[1]][t[0]] == "." and t != ex and t != arrive]
    for _ in range(7):   # (spread out: each next spot the farthest from those taken - the deep one first)
        spots.append(max(dots, key=lambda t: min(abs(t[0] - a) + abs(t[1] - b) for a, b in spots)))
    wspots = []
    for _ in range(min(3, len(shore))):   # (water spots by the shore, spread out)
        wspots.append(max(shore, key=lambda t: min([abs(t[0] - a) + abs(t[1] - b) for a, b in wspots + [arrive]])))
    return {"art": ["".join(r) for r in rows], "roofs": dict(src["roofs"]), "exit": ex, "arrive": arrive, "spots": spots[1:],
            "size": len(best), "water": wspots}


_WZ_PARK = {n: _wz_park(n) for n in _WZ_CUT}
for _n, _pk in _WZ_PARK.items():
    assert tuple(_WZ.ENTRY[_n]) == _pk["arrive"], ("kalos_wild_zones.ENTRY", _n, _pk["arrive"])
    assert _pk["size"] >= 3 * 182, (_n, _pk["size"])   # (at least 3x the old 13 x 14 square)
WILD_ZONE, WZ_DEEP = {}, {}
for _n in sorted(_WZ.ZONES):
    _key, _pk = _WZ.GATES[_WZ.gate_of(_n)][0], _WZ_PARK[_n]
    _m = {"art": list(_pk["art"]), "exits": {"v": _key}, "roofs": dict(_pk["roofs"]), "signs": [], "people": [],
          "edge_to": {"%d,%d" % _pk["exit"]: list(_WZ_LAND[_key])}}
    WZ_DEEP[_n] = _pk["spots"][0]   # (deepest in: MM40's Alphas, Xerneas)
    _wet = list(_pk["water"])
    for _k, (_pid, _lo, _hi) in enumerate(_WZ.ZONES[_n]["alphas"]):
        _x, _y = _wet.pop(0) if _pid in _WZ_SEA_ONLY else _pk["spots"][1 + _k % 5]   # (a fish's Alpha out in the water)
        _add_person(_m, _x, _y, {
            "text": "Alpha " + _wzname(_pid), "action": "EVENT", "_look": "mon:%d" % _pid, "color": "RED",
            "condition": [ZA_GO, "world:kalos_story:wz_alpha:%d:%d" % (_n, _k)],
            "event": {"world": "kalos_story", "wild": [[_pid, 1, _lo, _hi]], "alpha": True, "wz_alpha": [_n, _k],
                      "lines": ["(An Alpha %s - far bigger than the rest, eyes glowing red. It charges!)" % _wzname(_pid)]}})
    if _n in _WZ.TMS:
        _tm, _mv = _WZ.TMS[_n]
        _add_person(_m, *_pk["spots"][6], _ball("Poke Ball in the Wild Zone", _tm, "za_wz%d_tm" % _n, name="%s (%s)" % (_tm, _mv)))
    MAPS[_WZ.area(_n)] = WILD_ZONE[_n] = _m
_gift_scene(WILD_ZONE[1], "za_mm02", "za_wz1_balls",
            ["(Your Team MZ partner hands you 10 Poke Balls.)",
             "Partner: The Wild Zones are the only places in Lumiose where Pokemon roam free. Weaken one, then throw!"],
            {"gift_item": {"balls": 10}})


# ------------------------------------------------------------------------------ L at Hotel Z (after the Infinite Royale's first round)
HOTEL_Z["scenes"].append({"trigger": "enter", "condition": [ZA_14D, "not:za_mm40a"], "flag": "za_mm40a", "cast": [],
                          "call": ["(A call brings you back to Hotel Z. L is waiting in the lobby.)",
                                   "L: More of my memory has come back. Team Flare once experimented on two legendary Pokemon.",
                                   "L: The Wild Zones are giving strange readings. I believe those two are behind them.",
                                   "L: The one that gives, and the one that takes. Mable knows the first. Grisham, the second."]})

# --------------------------------------------------------------------------- Main Mission 40: The One That Gives (MM40)
_add_person(_LAB3, *_near_open(_LAB3, 14, 6), {
    "text": "Mable", "action": "EVENT", "_look": "sheet:kxz_mable_za.png", "condition": ["za_mm40a", "not:za_mm40_mable"],
    "event": {"lines": ["Mable: The one that gives... Xerneas. Team Flare kept it for years, and I helped. I'd like to set that right.",
                        "Mable: Three Alpha Pokemon are acting oddly in the Wild Zones: a Steelix in Wild Zone 3 (North Boulevard's gate), a Gallade in Zone 5 (the plazas'), a Pangoro in Zone 9 (North Boulevard's east side). Calm them for me."],
              "flag": "za_mm40_mable"}})
ZA_ALPHA = [(WILD_ZONE[3], WZ_DEEP[3], 208, "Steelix"), (WILD_ZONE[5], WZ_DEEP[5], 475, "Gallade"),
            (WILD_ZONE[9], WZ_DEEP[9], 675, "Pangoro")]   # (in their Wild Zones, gap G10: the gates hold them open till calmed)
for _m, _at, _pid, _nm in ZA_ALPHA:
    _add_person(_m, *_at, dict(_za_fight(
        "Alpha " + _nm, "kx_clerk.png", ["(An Alpha %s, huge and restless, glowing with a strange light. Calm it down.)" % _nm],
        "za_alpha_" + _nm.lower(),
        _za_battle("Alpha " + _nm, "POKEMON", "ow:%d" % _pid, [_pid], [70], "(The %s settles, and the strange light fades.)" % _nm,
                   is_boss_battle=True), ["za_mm40_mable"]), _look="mon:%d" % _pid, color="RED"))
_add_person(_LAB3, *_near_open(_LAB3, 16, 8), {
    "text": "Mable ", "action": "EVENT", "_look": "sheet:kxz_mable_za.png",
    "condition": ["za_alpha_steelix", "za_alpha_gallade", "za_alpha_pangoro", "not:za_mm40_report"],
    "event": {"lines": ["Mable: Calm, all three. And the readings point to one place now: Xerneas, in Wild Zone 11 - South Boulevard's gate.",
                        "Mable: Catch it. Keep it safe this time."], "flag": "za_mm40_report"}})
_add_person(WILD_ZONE[11], *WZ_DEEP[11], _za_legend(716, "Xerneas", 75, "xerneas", ["za_mm40_report"], ["(Xerneas stands in the grass, glowing in every colour. It lowers its horns.)"]))
_za_after(WILD_ZONE[11], ZA_LEGEND["xerneas"], "za_mm40",
            ["(Mable runs up, out of breath.) Mable: You did it. Thank you - truly."])

# --------------------------------------------------------------------------- Main Mission 41: The One That Takes (MM41)
_add_person(LUMIOSE_PLAZAS, *_street(LUMIOSE_PLAZAS, _NOUV[0] - 2, _NOUV[1] + 2), _say(
    "Grisham ", "Grisham: The one that takes - Yveltal. Team Flare studied it too. Vinnie's been tracking something big in the sky. Ask him.",
    _look="sheet:kxz_grisham.png", condition=["za_mm40a", "not:za_mm41"]))
_add_person(_Q2, *_near_open(_Q2, 6, 10), {
    "text": "Vinnie ", "action": "EVENT", "_look": "sheet:kxz_vinnie.png", "condition": ["za_mm40a", "not:za_mm41_vinnie"],
    "event": {"lines": ["Vinnie: Something's flying toward Lumiose. I'd bet it's Yveltal.",
                        "Vinnie: Prepare first. We rebuilt an old Team Flare battle simulator - three Rogue Megas, stronger than before."],
              "flag": "za_mm41_vinnie"}})
for _n, (_pid, _nm) in enumerate(((71, "Victreebel"), (701, "Hawlucha"), (248, "Tyranitar")), 1):
    _add_person(_Q2, *_near_open(_Q2, 4 + 4 * _n, 4), dict(_za_fight(
        "Simulator %d" % _n, "kx_clerk.png", ["(The simulator hums. A Rogue Mega %s takes shape in the light.)" % _nm], "za_sim_%d" % _n,
        _za_battle("Rogue Mega " + _nm, "POKEMON", "ow:%d" % _pid, [_pid], [70], "(The simulation ends.)", mega=_pid, is_boss_battle=True),
        ["za_mm41_vinnie"] + (["za_sim_%d" % (_n - 1)] if _n > 1 else [])), _look="mon:%d" % _pid))
_Q2.setdefault("scenes", []).append({"trigger": {"zone": [0, 0, 255, 255]}, "condition": ["za_sim_3", "not:za_mm41_call"], "flag": "za_mm41_call",
                                     "cast": [], "call": ["Vinnie: It's crossed into the city - heading for the Galerie de la Lune, in Rouge. Go!"]})
_GAL = (_BUR[0] + 10, _BUR[1] - 6)
_add_person(LUMIOSE_PLAZAS, *_street(LUMIOSE_PLAZAS, *_GAL), _za_legend(717, "Yveltal", 75, "yveltal", ["za_mm41_call"], ["(Yveltal sweeps down in front of the Galerie de la Lune and spreads its wings.)"]))
_za_after(LUMIOSE_PLAZAS, ZA_LEGEND["yveltal"], "za_mm41",
            ["(Grisham and Griselle catch up.)", "Grisham: Well done. I think we've earned a coffee break."])

# -------------------------------------------------------------- Main Mission 42: To Keep the World in Balance (MM42)
_add_person(HOTEL_Z, *_near_open(HOTEL_Z, 20, 6), _za_fight(
    "L", "kxz_l_za.png", ["L: Xerneas and Yveltal. Both are needed, and both are dangerous in excess.",
                             "L: I tried to give too much, and then to take too much. Zygarde helped me find the balance.",
                             "L: Show me the balance you have found."], "za_mm42_l",
    _za_battle("L", "PKMN_TRAINER", "g5_l_za.png", [668, 671, 302, 715, 569, 130], [78, 78, 78, 79, 79, 80], mega=130,
               won="L: Five years ago I would never have fired the weapon, had I understood the five children who stood against me."),
    [ZA_LEGEND["xerneas"], ZA_LEGEND["yveltal"]], done=["L: Zygarde is waiting at Prism Tower."]))
_ROOF = CENTRICO["rooms"]["roof"]
_ROOF.setdefault("scenes", []).append({"trigger": "enter", "condition": ["za_mm42_l", "not:za_mm42_rise"], "flag": "za_mm42_rise", "cast": [],
                                       "call": ["(Zygarde waits at the top of Prism Tower as a small 10% Forme.)",
                                                "(Cells glow all over the roof, waiting for its call. The harder you push it, the more it will draw in.)"]})
# (12-14 gap G3, Jordan: as Z-A, one battle that starts at the 10% Forme and grows as it's worn down - 50% Forme at
#  two thirds of its HP, Complete at a third (battle option "hp_forms", src/states/battle_hp_forms.py; canon stats).)
ZYGARDE_10 = {"HP": 54, "ATTACK": 100, "DEFENSE": 71, "SPECIAL-ATTACK": 61, "SPECIAL-DEFENSE": 85, "SPEED": 115}
ZYGARDE_50 = {"HP": 108, "ATTACK": 100, "DEFENSE": 121, "SPECIAL-ATTACK": 81, "SPECIAL-DEFENSE": 95, "SPEED": 95}
ZYGARDE_C = {"HP": 216, "ATTACK": 100, "DEFENSE": 121, "SPECIAL-ATTACK": 91, "SPECIAL-DEFENSE": 95, "SPEED": 85}
_ZYG = _za_legend(718, "Zygarde", 84, "zygarde", ["za_mm42_rise"],
                  ["(Zygarde, small again - its 10% Forme - turns to face you. Cells glitter all over the roof.)"], form="ten_percent")
_ZYG["event"]["legend"].update(
    base_stats=ZYGARDE_10,
    hp_forms=[{"below": 0.67, "id": 718, "stats": ZYGARDE_50, "name": "Zygarde",
               "lines": ["(Cells stream in from across the roof!)", "Zygarde transformed into its 50% Forme!"]},
              {"below": 0.34, "id": 6002, "stats": ZYGARDE_C, "name": "Zygarde",
               "lines": ["(Every Cell in Lumiose answers its call!)", "Zygarde transformed into its Complete Forme!"]}])
_add_person(_ROOF, *_near_open(_ROOF, 40, 30), _ZYG)
_za_after(_ROOF, ZA_LEGEND["zygarde"], "za_mm42",
            ["L: Together you're stronger than anything I ever built. That gives me hope for this city.",
             "L: I'll travel, and look for ways to make the world better. It may take me three thousand years.",
             "L: Goodbye."])


# ============================================ batch 14g: the Infinite Royale's reward matches, EX1-EX3 (11-30)
# Bulbapedia's Part 27 (MM39's reward matches 1-20, the page's order; 15 is your partner) and Side Mission EX1, Game8 /
# Serebii's Project M (EX2) and Raging Lightning (EX3). Jordan 11-30: EX3 included. Stand-ins: no points or tickets (the
# Royale grind) - the Royale desk by Prism Tower's site gives the next match in order; EX1 and EX2 need no Mystery Gift
# (the mission hands you the Diancite / the Mewtwonites) and open after MM42; EX3's Hyperspace (the Mega Dimension DLC)
# is a portal outside the station leading to one battle, and Zeraora has no Mega form in our data yet (a plain boss).
ROYALE = [("Driver Zach", "DRIVER", "b2_clerk_m.png", [79, 16, 25], [9, 10, 10], None),
          ("Griselle", "PKMN_TRAINER", "px_griselle.png", [663, 323, 142, 376, 668], [69, 69, 70, 70, 71], 668),
          ("Lida", "PKMN_TRAINER", "sd_lida.png", [693, 584, 587, 134, 121], [69, 69, 69, 69, 70], 121),
          ("Tarragon", "WORKER", "sd_tarragon.png", [450, 618, 660, 553, 530], [69, 69, 69, 69, 71], 530),
          ("Grade-Schooler Xavi", "SCHOOL_KID", "b2_school_kid_m.png", [545, 199, 407, 65, 676], [68, 68, 68, 68, 69], None),
          ("Gwynn", "HEX_MANIAC", "sd_gwynn.png", [354, 711, 94, 478, 609], [69, 69, 69, 69, 70], 609),
          ("Lebanne", "MAID", "sd_lebanne.png", [715, 697, 334, 445, 691], [69, 69, 69, 69, 70], 691),
          ("Naveen", "PKMN_TRAINER", "sd_naveen.png", [168, 302, 553, 681, 560], [69, 69, 69, 69, 70], 560),
          ("Office Worker Yvon", "OFFICE_WORKER", "b2_clerk_m.png", [683, 80, 685, 709, 666], [68, 68, 68, 68, 69], None),
          ("Waiter Rintaro", "WAITER", "b2_waiter.png", [512, 197, 516, 196, 514], [69, 69, 69, 69, 69], None),
          ("Canari", "PKMN_TRAINER", "sd_canari.png", [695, 181, 618, 310, 702, 604], [69, 70, 70, 70, 70, 71], 604),
          ("Mani", "PKMN_TRAINER", "sd_mani.png", [695, 587, 26, 135, 26], [68, 68, 68, 68, 69], None),   # (his ace: Alolan Raichu, below)
          ("Detective Emma", "PKMN_TRAINER", "sd_emma.png", [181, 303, 428, 460, 448, 687], [70, 70, 70, 70, 70, 71], 687),
          ("Corbeau", "PKMN_TRAINER", "sd_corbeau.png", [24, 689, 407, 130, 569, 545], [69, 70, 70, 70, 70, 71], 545),
          None,   # (15: your partner, outside Hotel Z - MM39's end)
          ("Ivor", "BLACK_BELT", "sd_ivor.png", [214, 308, 68, 701, 475, 870], [69, 70, 70, 70, 70, 71], 870),
          ("Philippe", "PKMN_TRAINER", "sd_philippe.png", [208, 212, 306, 707, 227], [69, 69, 69, 69, 70], 227),
          ("Lady Jacinthe", "LADY", "sd_jacinthe.png", [703, 303, 699, 282, 700, 36], [69, 70, 70, 70, 70, 71], 36),
          ("Grisham", "PKMN_TRAINER", "sd_grisham.png", [675, 687, 668, 248, 373, 6], [70, 70, 70, 71, 71, 72], 6),
          ("Vinnie", "PKMN_TRAINER", "px_vinnie.png", [229, 319, 362, 428, 780], [69, 69, 69, 69, 71], 780)]
_desk = []
for _n, _r in enumerate(ROYALE, 1):
    if _r is None:
        continue
    _who, _cls, _spr, _team, _lv, _mega = _r
    _prev = "za_mm38" if _n == 1 else ("za_mm39" if _n == 16 else "za_royale_%d" % (_n - 1))
    _kw = {"mega": _mega} if _mega else {}
    if _who == "Mani":
        _kw["forms"] = [None, None, None, None, "alolan"]   # (Mani's ace, Alolan Raichu)
    _desk.append({"text": "Royale desk", "action": "EVENT", "_look": "sheet:kx_clerk.png",
                  "condition": [_prev, "not:za_royale_%d" % _n],
                  "event": {"lines": ["Desk: Infinite Z-A Royale, reward match %d. Your opponent: %s." % (_n, _who)],
                            "flag": "za_royale_%d" % _n,
                            "battle": _za_battle(_who, _cls, _spr, _team, _lv, "Desk: Reward match %d - yours! Your reward: 4 Poke Balls." % _n,
                                                 is_boss_battle=True, **_kw)}})
_desk.append(_say("Royale desk", "Desk: Reward match fifteen is your partner's, outside Hotel Z.", _look="sheet:kx_clerk.png",
                  condition=["za_royale_14", "not:za_mm39"]))
_desk.append(_say("Royale desk", "Desk: Twenty reward matches won! The Royale goes on - forever.", _look="sheet:kx_clerk.png",
                  condition=["za_royale_20"]))
_add_person(CENTRICO, *_street(CENTRICO, _CRT[0] + 2, _CRT[1] + 3), _desk)

# ------------------------------------------------------------- EX1: Shine Bright like a Gemstone (Diancie)
ZA_EX_OPEN = ZA_LEGEND["zygarde"]   # (after MM42 - Z-A needs the main story done + a Mystery Gift; here the mission gives the stone)
_add_person(BUREAU, *_near_open(BUREAU, 4, 8), {
    "text": "Mimi", "action": "EVENT", "_look": "mon:677", "condition": [ZA_EX_OPEN, "not:za_ex1_go"],
    "event": {"lines": ["(Emma's Espurr, Mimi, twitches: an unusual psychic energy, somewhere in the city.)",
                        "(You follow Emma and Mimi to a bakery stall - Emma was only hungry. You eat. Mimi isn't done.)",
                        "(Across town, Mega Crystals glitter on the street - far more than usual.)",
                        "(A sparkling stone lies among them: the Diancite.)"],
              "gift_item": {"DIANCITE": 1}, "flag": "za_ex1_go"}})
_DIA = (_BUR[0] + 14, _BUR[1] + 4)
_add_person(LUMIOSE_PLAZAS, *_street(LUMIOSE_PLAZAS, *_DIA), dict(_za_fight(
    "Carbink", "kx_clerk.png", ["(Two Carbink tumble out among the crystals, shining. Something brighter follows them...)"], "za_ex1_carbink",
    dict(_za_battle("Carbink", "POKEMON", "ow:703", [703], [66], "(The Carbink step aside.)"),
         battle_options={"double": True, "second_trainer": _za_battle("Carbink", "POKEMON", "ow:703", [703], [66], "...")}),
    ["za_ex1_go"]), _look="mon:703"))
ZA_LEGEND.setdefault("diancie", "za_diancie")
_add_person(LUMIOSE_PLAZAS, *_street(LUMIOSE_PLAZAS, _DIA[0] + 2, _DIA[1]), _za_legend(
    719, "Diancie", 70, "diancie", ["za_ex1_carbink"], ["(Diancie floats down among the crystals. Emma: catch it - carefully!)"]))
_za_after(LUMIOSE_PLAZAS, ZA_LEGEND["diancie"], "za_ex1",
          ["Emma: Anistar's Sundial... AZ's weapon made the first Mega Stones, three thousand years ago. Lysandre's made more.",
           "Emma: And AZ once saw something in Hoenn that may have started Mega Evolution itself."])

# ------------------------------------------------------------------------------- EX2: Project M (Mewtwo)
_B3 = LABS["rooms"]["b3"]
ZA_LEGEND.setdefault("mewtwo", "za_mewtwo")
_add_person(_B3, *_near_open(_B3, 10, 10), [
    {"text": "Big screen", "action": "EVENT", "_look": "sheet:b2_item_ball.png", "no_tag": True, "condition": [ZA_EX_OPEN, "not:za_ex2_go"],
     "event": {"lines": ["(The old lab's big screen flickers on. Two Mega Stones sit in a tray beneath it: the Mewtwonite X and Y.)",
                         "(Systems wake all over B3F. A containment door hisses open...)",
                         "Mable (on the phone): That's Team Flare's Project M. Catch it before it gets loose in the city!"],
               "gift_item": {"MEWTWONITE_X": 1, "MEWTWONITE_Y": 1}, "flag": "za_ex2_go"}},
    _za_legend(150, "Mewtwo", 70, "mewtwo", ["za_ex2_go"], ["(Mewtwo floats out of the dark.)"])])
_za_after(_B3, ZA_LEGEND["mewtwo"], "za_ex2",
          ["Mable (hologram): Team Flare wanted it for the Ultimate Weapon. It wouldn't answer to the Mega Stones, so they shelved it."])

# ----------------------------------------------------------------------- EX3: Raging Lightning (Zeraora)
ZA_LEGEND.setdefault("zeraora", "za_zeraora")
_add_person(LUMIOSE_NORTH_E, *_street(LUMIOSE_NORTH_E, _ST_OUT[0] + 6, _ST_OUT[1] - 2), {
    "text": "Boy", "action": "EVENT", "_look": "sheet:kx_youngster.png", "condition": ["za_ex1", "za_ex2", "zmd_rayquaza", "not:za_ex3_candy"],   # (G12: after Hyperspace Mission 12, as Z-A)
    "event": {"lines": ["Boy: Want some Popping Candy? Go on - it crackles like lightning!",
                        "(It does. Somewhere nearby, the air crackles back.)",
                        "(Ansha might like this. Hotel Z's not far.)"],
              "flag": "za_ex3_candy"}})
_add_person(LUMIOSE_NORTH_E, *_street(LUMIOSE_NORTH_E, _ST_OUT[0] - 6, _ST_OUT[1] + 3), [
    dict(_za_fight("Portal", "kx_korrina.png", ["(Emma's waiting, and Korrina skates up - Corbeau sent her. Hoopa gobbles the Plasma-Glazed Donut...)",
                                                "(Through the distortion: Zeraora, pink lightning crackling - Rogue Mega Zeraora!)"],
                   "za_ex3_rogue", _za_battle("Rogue Mega Zeraora", "POKEMON", "ow:807", [807], [100], "(The lightning dies down. Zeraora stands, panting.)",
                                              mega=807, is_boss_battle=True),
                   ["za_mm42", "zmd_candy", "world:kalos_mega_dimension:donut:plasma"]), _look="mon:807"),   # (G12: the Plasma-Glazed Donut,
    _say("Portal", "(A distortion crackles in front of the station. Hoopa needs Ansha's Plasma-Glazed Donut to open it.)",   # Mega Zeraora at Z-A's
         condition=["za_mm42", "zmd_candy", "not:world:kalos_mega_dimension:donut:plasma", "not:za_ex3_rogue"], _look="sheet:hs_ring_gold.png"),   # Lv. 200, ours 100)
    _za_legend(807, "Zeraora", 85, "zeraora", ["za_ex3_rogue"], ["(Zeraora crouches, ready - catch it!)"])])
_gift_scene(LUMIOSE_NORTH_E, ZA_LEGEND["zeraora"], "zmd_zeraorite", ["(Something crackles where Zeraora stood: the Zeraorite!)"],
            {"gift_item": {"ZERAORITE": 1}})
_za_after(LUMIOSE_NORTH_E, ZA_LEGEND["zeraora"], "za_ex3", ["Korrina: Now THAT was a battle! Lumiose is never boring."])

# (11-30, found by batch 14d: a walked town has no BOSS button, so a BOSS person there never starts a battle - batch 10's
#  legend and batch 13's other-version legend in Team Flare's chamber are kalos_story's "legend" event instead: the same
#  catchable wild boss battle, victory flag and back-until-caught.)
for _p in HQ["rooms"]["chamber"]["people"]:
    for _o in (_p if isinstance(_p, list) else [_p]):
        if isinstance(_o, dict) and _o.get("action") == "BOSS":
            _b = _o.pop("boss")
            _o["action"] = "EVENT"
            _o["event"] = {"world": "kalos_story", "lines": ["(%s stirs, and its eyes open.)" % _b["name"]],
                           "legend": {"id": _b["id"], "name": _b["name"], "level": _b["level"], "victory_flag": _b["victory_flag"]}}

# ======================================================================== batch 14f: Legends Z-A's side missions (11-30)
# Only those with a content reason (Jordan, questions/KALOS.md: a Mega Stone, a legend or Mythical, a key item or a TM-style
# unlock): ten that give a TM and one that gives the Galarica Cuff and Wreath - kanto_handoff/kalos_check/ZA_SIDE_LIST.md
# (Bulbapedia's side mission pages, 11-30; our own words). Bulbapedia names no spots or unlock points: each opens with the
# main mission at its level band and stands on a street by the kind of place it names. Z-A's TMs given as ours, by move.
_SM_GO = {"lv30": "za_mm10", "lv36": "za_mm14", "lv45": "za_mm19", "lv50": "za_mm24", "lv55": "za_mm26"}


def _sm(no, text, sheet, lines, team, lvls, won, tm, cond, name=None, cls="PKMN_TRAINER", sprite="b2_ace_trainer_f.png", done=None, **kw):
    """One side mission's battle: its flag za_sm<no>, and its TM (or items) handed over by its own whole-map scene."""
    flag = "za_sm%03d" % no
    return _za_fight(text, sheet, lines, flag, _za_battle(name or text, cls, sprite, team, lvls, won, **kw), cond,
                     done=done or ["(Side Mission %03d complete.)" % no])


def _sm_reward(m, no, gift, lines):
    _gift_scene(m, "za_sm%03d" % no, "za_sm%03d_got" % no, lines, {"gift_item": dict(gift)})


_GOURMET_F = {"Audrey", "Talia", "Michelle", "Adeline"}


def _course(no, stages, tm, cond):
    """Rintaro's Full Course of Battles at Le Nah: the Gourmets one after another with no healing between (12-14 gap G1,
    as Z-A: kalos_story "course" - each win goes straight on to the next; a loss starts the meal over). Sets za_sm<no>."""
    flag = "za_sm%03d" % no
    battles, intros = [], []
    for i, (who, team, lv) in enumerate(stages):
        battles.append(_za_battle(who, "GOURMET", "b2_socialite.png" if who.split()[-1] in _GOURMET_F else "b2_gentleman.png",   # (Jordan
                                  team, [lv] * len(team), "%s: My compliments to the Trainer." % who,   #  12-08: a class Kalos has no sheet or
                                  **({"mega": 248} if 248 in team else {})))   #  picture for wears Black 2's - kanto_handoff/standin_sprites)
        intros.append(["Rintaro: Full Course of Battles, course %d of %d - %s, at your table." % (i + 1, len(stages), who)])
    o = _za_fight("Full Course %s" % ("*" * {29: 1, 60: 2, 94: 3}[no]), "b2_c44.png",
                  ["Rintaro: The Full Course of Battles - %d courses, served one after another. No breaks, no healing between." % len(stages)],
                  flag, battles[0], cond, done=["Rintaro: The full course, finished. Bravo."])
    o["event"] = {"world": "kalos_story", "lines": o["event"]["lines"], "flag": flag, "done": o["event"]["done"],
                  "course": {"flag": flag, "stages": battles, "lines": intros, "done": ["Rintaro: The full course, finished. Bravo."]}}
    return o


# ---------------------------------------------------------------------- Lv. 30-34 (after Zygarde's test, MM10)
_sm26 = _street(LUMIOSE_SOUTH, _TAXI[0] + 12, _TAXI[1] + 4)
_add_person(LUMIOSE_SOUTH, *_sm26, _sm(
    26, "Armie", "kx_man_2.png", ["Armie: Burn, Litleo, burn! My Fire team never cools down. Want to feel the heat?"],
    [667, 229, 322], [30, 30, 30], "Armie: Burned out... Here, keep the fire going with this.", "TM107", [_SM_GO["lv30"]],
    sprite="exdy_punktrainer_m.png"))
_sm_reward(LUMIOSE_SOUTH, 26, {"TM107": 1, "FIRE_STONE": 1}, ["(Armie hands you TM Will-O-Wisp and a Fire Stone.)"])
_LENAH = LUMIOSE_SOUTH["rooms"]["le_nah"]
_add_person(_LENAH, *_near_open(_LENAH, 6, 20), _course(29, [("Gourmet Audrey", [511, 672], 30), ("Gourmet Thomas", [515, 318], 30),
                                                            ("Gourmet Thierry", [513, 667], 30)], "TM103", [_SM_GO["lv30"]]))
_sm_reward(_LENAH, 29, {"TM103": 1}, ["Rintaro: One Star, cleared. Your reward: TM Substitute."])
_add_person(LUMIOSE_PLAZAS, *_street(LUMIOSE_PLAZAS, _HZ[0] - 8, _HZ[1] + 5), _sm(
    34, "Psychic", "kx_psychic.png", ["Psychic: Light Screen and Reflect - my walls stand firm. Can you break them?"],
    [666, 64], [34, 34], "Psychic: My walls... crumbled. Take this - build your own.", "TM074", [_SM_GO["lv30"]],
    name="Psychic Mireille", cls="PSYCHIC", sprite="exdy_psychic_f.png",   # (12-01, the encyclopedia card: the walls it promises)
    movesets={"666": ["LIGHT-SCREEN", "BUG-BUZZ", "PSYBEAM", "SLEEP-POWDER"], "64": ["REFLECT", "PSYBEAM", "RECOVER", "DAZZLING-GLEAM"]}))
_sm_reward(LUMIOSE_PLAZAS, 34, {"TM074": 1}, ["(You receive TM Reflect.)"])

# ---------------------------------------------------------------------- Lv. 36-45 (Rank E, MM14 / Rank D, MM19)
_add_person(LUMIOSE_SOUTH_W, *_street(LUMIOSE_SOUTH_W, 50, 120), _sm(
    41, "Hiker", "kx_hiker.png", ["Hiker: Watch your step - this court's full of traps, and I set them."],
    [95, 323, 569], [36, 36, 37], "Hiker: Sprung my own trap. Here - spikes of your own.", "TM090", [_SM_GO["lv36"]],
    name="Hiker Gaston", cls="HIKER", sprite="exdy_hiker.png",   # (12-01: the traps he set - pointed stones, poison spikes)
    movesets={"95": ["STEALTH-ROCK", "ROCK-SLIDE", "DIG", "IRON-TAIL"], "323": ["EARTH-POWER", "FLAMETHROWER", "YAWN", "ROCK-SLIDE"],
              "569": ["TOXIC-SPIKES", "SLUDGE-BOMB", "BODY-SLAM", "STOCKPILE"]}))
_sm_reward(LUMIOSE_SOUTH_W, 41, {"TM090": 1}, ["(You receive TM Spikes.)"])
_add_person(LUMIOSE_NORTH, *_street(LUMIOSE_NORTH, 120, 60), _sm(
    46, "Bird Keeper", "b2_c71.png", ["Bird Keeper: Pidgey, Pidgeotto, Pidgeot - watch my flock soar."],
    [16, 17, 18], [42, 42, 43], "Bird Keeper: Grounded. You've earned your wings - here.", "TM097", [_SM_GO["lv45"]],
    name="Bird Keeper Roland", cls="BIRD_KEEPER", sprite="exdy_birdkeeper.png"))
_sm_reward(LUMIOSE_NORTH, 46, {"TM097": 1}, ["(You receive TM Fly.)"])
_add_person(_LENAH, *_near_open(_LENAH, 12, 20), _course(60, [("Gourmet Talia", [18, 334, 663], 45), ("Gourmet Georges", [95, 689, 306], 45),
                                                             ("Gourmet Michelle", [315, 71, 460], 45), ("Gourmet Adeline", [225, 713, 362], 45),
                                                             ("Gourmet Yannick", [65, 80, 475], 45)], "TM314", [_SM_GO["lv45"], "za_sm029"]))
_sm_reward(_LENAH, 60, {"TM314": 1}, ["Rintaro: Two Stars, cleared. Your reward: TM Whirlwind."])

# ---------------------------------------------------------------------- Lv. 50-54 (Rank C, MM24)
_add_person(LUMIOSE_PLAZAS_S, *_street(LUMIOSE_PLAZAS_S, 60, 40), _sm(
    75, "Girl", "kx_schoolgirl.png", ["Girl: Have you seen Pokemon from Galar? Mine are a little unusual."],
    [2023, 2030], [50, 50], "Girl: You know your stuff. These are for a Galarian Slowpoke - the Cuff and the Wreath.", None,
    [_SM_GO["lv50"]], name="School Kid Elodie", cls="SCHOOL_KID", sprite="exdy_schoolgirl.png"))
_sm_reward(LUMIOSE_PLAZAS_S, 75, {"GALARICA_CUFF": 1, "GALARICA_WREATH": 1}, ["(You receive the Galarica Cuff and the Galarica Wreath.)"])
_add_person(LUMIOSE_PLAZAS, *_street(LUMIOSE_PLAZAS, _HZ[0] + 12, _HZ[1] - 4), _sm(
    79, "Fairy Fan", "kx_woman.png", ["Fairy Fan: My Clefairy only know Metronome. Anything can happen - shall we?"],
    [35, 35, 36], [51, 51, 52], "Fairy Fan: Fate swung your way. Take the move itself.", "TM080", [_SM_GO["lv50"]],
    movesets={"35": ["METRONOME"], "36": ["METRONOME"]}, name="Pokefan Clemence", cls="POKEFAN", sprite="exdy_pokefan_f.png"))
_sm_reward(LUMIOSE_PLAZAS, 79, {"TM080": 1}, ["(You receive TM Metronome.)"])
_cab_opt = _sm(
    88, "Novice Cabbie", "kx_woman_1.png",
    ["Cabbie: Taxi? I'm new... I only know one way - to the Pokemon Center at Magenta Plaza. And my hands won't stop shaking.",
     "Cabbie: A battle would settle my nerves. Then I'll drive you, promise."],
    [587, 530, 428], [53, 53, 54], "Cabbie: Nerves settled. Take this - for speed.", "TM004", [_SM_GO["lv50"]],
    name="Novice Cabbie", cls="DRIVER", sprite="sd_cabbie.png")
# (12-01, the encyclopedia card: the ride she promised was only words - you never moved. Now her battle comes first, at
#  the lot, and after it she drives you to Magenta Plaza's Pokemon Center whenever you ask.)
_cab_opt["event"] = {"flag": _cab_opt["event"]["flag"], "stages": [_cab_opt["event"]],
                     "then": {"lines": ["Cabbie: Magenta Plaza, the only way I know. Hop in!",
                                        "(A wobbly ride later, you're at Magenta Plaza's Pokemon Center.)"],
                              "travel": "LUMIOSE_PLAZAS", "land": [None, *_door_spot(LUMIOSE_PLAZAS, 67, 359)]}}
_add_person(LUMIOSE_SOUTH, *_street(LUMIOSE_SOUTH, _TAXI[0] + 3, _TAXI[1] + 3), _cab_opt)
_sm_reward(LUMIOSE_SOUTH, 88, {"TM004": 1}, ["(You receive TM Agility.)"])

# ---------------------------------------------------------------------- Lv. 55-57 (Rank B, after the SBC's invitation, MM26)
_add_person(_LENAH, *_near_open(_LENAH, 18, 20), _course(94, [
    ("Gourmet", [71, 545, 569], 55), ("Gourmet", [323, 663, 668], 55), ("Gourmet", [703, 36, 282], 55),
    ("Gourmet", [713, 302, 715], 55), ("Gourmet", [115, 94, 208], 55), ("Gourmet", [212, 448, 681], 55),
    ("Gourmet", [142, 121, 478], 55), ("Gourmet", [24, 673, 407], 55), ("Gourmet", [130, 691, 149], 55),
    ("Gourmet", [780, 227, 248], 55)], "TM181", [_SM_GO["lv55"], "za_sm060"]))
_sm_reward(_LENAH, 94, {"TM181": 1}, ["Rintaro: Three Stars. Magnifique. Your reward: TM Knock Off."])
_add_person(CENTRICO, *_street(CENTRICO, 50, 80), _sm(
    96, "Artist", "kx_artist_f.png", ["Artist: Battle is art - and art is an explosion. Let us create."],
    [703, 93, 95, 584, 569, 711], [57] * 6, "Artist: A masterpiece. Take this, and make your own.", "TM237", [_SM_GO["lv55"]],
    name="Artist Margaux", cls="ARTIST", sprite="exdy_artistf.png"))
_sm_reward(CENTRICO, 96, {"TM237": 1}, ["(You receive TM Self-Destruct.)"])


# ======================================================================== 12-14 canon gap G9: more of Z-A's side missions
# The gift-Pokemon missions (the Kalos and Kanto first partners, the fossils, the trades, Spewpa, the Shiny Mareep, Galarian
# Stunfisk, Alolan Raichu) and the battles with named Trainers (Sommi, Distan, Vivace, Roco, Seizi, Andi, Glace, Josee,
# Gwynn) - Bulbapedia's side mission pages (sources/kalos, 11-30), our own words. Z-A's Wild Zones aren't built yet (G10):
# what Z-A hides in one stands on a street. Not built: the Froakie climbs' timers, the one-type / one-Pokemon party rules
# (Glace's Ice team, Raichu one-on-one), Gwynn's Mega Chandelure (no Chandelurite yet - G12), Vivace's salon colours (G8).
_ZA_EARLY = "za_mm03"


def _zask(flag, lines, **ev):
    """A side mission's first word: it starts (flag) and says what to do."""
    return dict({"lines": list(lines), "flag": flag}, **ev)


def _za_trade(no, text, sheet, lines, want, give, cond, done):
    return {"text": text, "action": "EVENT", "_look": "sheet:" + sheet, "condition": list(cond),
            "event": {"lines": list(lines), "trade": {"want": want, "give": give}, "flag": "za_sm%03d" % no,
                      "fail": [lines[0]], "done": list(done)}}


# ---- 002 A Use for an Evolution Stone: a Pikachu for a Heracross
_add_person(LUMIOSE_SOUTH, *_street(LUMIOSE_SOUTH, _TAXI[0] - 10, _TAXI[1] + 6), _za_trade(
    2, "Trader Remy", "kx_man.png", ["Remy: I've got a Thunder Stone and no Pikachu to use it on. My Heracross for your Pikachu?",
                                     "Remy: A fair swap! Off they go."], 25, 214, [_ZA_EARLY],
    ["Remy: Pikachu, Thunder Stone... the evolution I've waited for!"]))
# ---- 007 A Feisty Chespin: it fights you three times running, then joins you
_CHESPIN = _za_battle("Feisty Chespin", "POKEMON", "ow:650", [650], [14], "(The Chespin shakes itself off - and squares up again!)",
                      is_boss_battle=True)
_add_person(LUMIOSE_SOUTH, *_street(LUMIOSE_SOUTH, _TAXI[0] + 6, _TAXI[1] - 2), {
    "text": "Feisty Chespin", "action": "EVENT", "color": "RED", "_look": "mon:650", "condition": [_ZA_EARLY, "not:za_sm007"],
    "event": {"world": "kalos_story", "flag": "za_sm007", "lines": ["(A Chespin is butting the cab's tyres - and turns on you!)"],
              "course": {"flag": "za_sm007", "stages": [dict(_CHESPIN, name="Feisty Chespin")] * 3,
                         "lines": [["(Chespin charges!)"], ["(Chespin won't give up - round two!)"], ["(Chespin, panting, comes again - round three!)"]],
                         "done": ["(Chespin sits down at last... and looks up at you. It wants to come along!)"],
                         "lost": ["(Chespin scampers off, very pleased with itself. Try again!)"]}}})
_gift_scene(LUMIOSE_SOUTH, "za_sm007", "za_sm007_got", ["(Chespin hops onto your shoulder.)"], {"gift_pokemon": 650, "gift_level": 14})
# ---- 008 Get Well, Fennekin: the herbalist's Revitalizing Twig
_HERB = LUMIOSE_PLAZAS_S["rooms"]["herboriste"]
_add_person(LUMIOSE_PLAZAS_S, *_street(LUMIOSE_PLAZAS_S, 40, 30), {
    "text": "Woman with Fennekin", "action": "EVENT", "_look": "sheet:kx_woman_1.png", "condition": [_ZA_EARLY],
    "event": {"stages": [_zask("za_sm008_ask", ["Woman: My Fennekin's caught a chill and won't eat. They say a Revitalizing Twig works wonders...",
                                                 "Woman: The herbalist on Vernal Avenue might have one. Would you ask?"]),
                         {"ready": ["za_sm008_twig"], "flag": "za_sm008", "gift_pokemon": 653, "gift_level": 15,
                          "lines": ["(You hand over the Revitalizing Twig. Fennekin nibbles it - and its ears perk right up!)",
                                    "Woman: Look at it! It's taken to you... Would you take it with you? It wants to see the city."]}],
              "then": {"lines": ["Woman: Take good care of Fennekin for me!"]}}})
_add_person(_HERB, *_near_open(_HERB, 6, 5), {
    "text": "Old herbalist", "action": "EVENT", "_look": "sheet:kx_gardener.png", "condition": ["za_sm008_ask", "not:za_sm008_twig"],
    "event": {"lines": ["Old herbalist: A sick Fennekin? Then it's a Revitalizing Twig you want - a fresh one. Here.",
                        "(You receive a Revitalizing Twig.)"], "flag": "za_sm008_twig"}})
# ---- 009 A Challenge from Froakie: catch up with it three times, and it joins you
_FROAKIE = [(LUMIOSE_SOUTH_W, 60, 110, "(Froakie croaks from the scaffold - then springs away over the rooftops!)"),
            (LUMIOSE_PLAZAS, 150, 60, "(Froakie looks you over... not impressed yet. Off it bounds, toward Rouge Plaza's Pokemon Center!)"),
            (LUMIOSE_PLAZAS_S, 70, 120, None)]
_add_person(LUMIOSE_SOUTH_W, *_street(LUMIOSE_SOUTH_W, 56, 112), {
    "text": "Climber", "action": "EVENT", "_look": "sheet:kx_backpacker.png", "condition": [_ZA_EARLY],
    "event": {"stages": [_zask("za_sm009_ask", ["Climber: See the Froakie up on the scaffolding? It only respects someone who can keep up.",
                                                 "Climber: Catch up to it and see what it thinks of you!"])],
              "then": {"lines": ["Climber: That Froakie won't sit still for anyone slow!"]}}})
for _i, (_m, _x, _y, _say_it) in enumerate(_FROAKIE):
    _need = ["za_sm009_ask"] if not _i else ["za_sm009_%d" % _i]
    _add_person(_m, *_street(_m, _x, _y), {
        "text": "Froakie", "action": "EVENT", "color": "RED", "_look": "mon:656",
        "condition": _need + ["not:" + ("za_sm009_%d" % (_i + 1) if _i < 2 else "za_sm009")],
        "event": ({"lines": [_say_it], "flag": "za_sm009_%d" % (_i + 1)} if _say_it else
                  {"lines": ["(You caught up with Froakie again! It croaks, impressed at last - and hops to your side.)"],
                   "flag": "za_sm009", "gift_pokemon": 656, "gift_level": 15})})
# ---- 017 A Shiny Mareep?: up on the heights, a Mareep in a colour all its own
_add_person(LUMIOSE_NORTH, *_street(LUMIOSE_NORTH, 30, 20), {
    "text": "Woman", "action": "EVENT", "_look": "sheet:kx_woman.png", "condition": [_ZA_EARLY],
    "event": {"stages": [_zask("za_sm017_ask", ["Woman: I saw a Mareep up high to the north - and its wool was the wrong colour! Would you look?"]),
                         {"ready": ["za_sm017_met"], "flag": "za_sm017", "gift_item": {"money": 500},
                          "lines": ["Woman: You found it! A Shiny Mareep... I knew I wasn't seeing things. Here, for your trouble."]}],
              "then": {"lines": ["Woman: A Shiny Mareep, in Lumiose. Who'd believe it?"]}}})
_add_person(LUMIOSE_NORTH, *_street(LUMIOSE_NORTH, 20, 6), {
    "text": "Mareep", "action": "EVENT", "color": "RED", "_look": "mon:179", "condition": ["za_sm017_ask", "not:za_sm017_met"],
    "event": {"world": "kalos_story", "wild": [[179, 1, 12, 12]], "shiny": True, "flag": "za_sm017_met",
              "lines": ["(The Mareep's wool shines a colour you've never seen!)"]}})
# ---- 021 Spewpa in the Museum: twelve to find, and one to keep
_MUS, _MUS2 = LUMIOSE_NORTH_E["rooms"]["museum"], LUMIOSE_NORTH_E["rooms"]["museum_2f"]
_SPEWPA = [(_MUS, 30, 12), (_MUS, 20, 2), (_MUS, 48, 4), (_MUS, 58, 8), (_MUS2, 6, 4), (_MUS2, 14, 9), (_MUS2, 22, 5),
           (_MUS2, 34, 2), (_MUS2, 42, 9), (_MUS2, 50, 4), (_MUS2, 58, 9), (_MUS2, 60, 3)]
_add_person(_MUS, *_near_open(_MUS, 6, 5), {
    "text": "Couple", "action": "EVENT", "_look": "sheet:kx_pokefan_m.png", "condition": [_ZA_EARLY],
    "event": {"stages": [_zask("za_sm021_ask", ["Couple: Our Spewpa are playing hide-and-seek all over the museum - twelve of them!",
                                                 "Couple: Could you find them all? Downstairs and up."]),
                         {"ready": ["za_sm021_%d" % (_k + 1) for _k in range(len(_SPEWPA))], "flag": "za_sm021", "gift_pokemon": 665,
                          "gift_level": 20, "lines": ["Couple: All twelve! You're a natural. One of them won't leave your side - take it with you!"]}],
              "then": {"lines": ["Couple: Spewpa love the museum. So many places to hide!"]}}})
for _k, (_r, _x, _y) in enumerate(_SPEWPA):
    _add_person(_r, *_near_open(_r, _x, _y), {"text": "Spewpa", "action": "EVENT", "_look": "mon:665",
                                              "condition": ["za_sm021_ask", "not:za_sm021_%d" % (_k + 1)],
                                              "event": {"lines": ["(A Spewpa! %d of 12... it wriggles off to the couple.)" % (_k + 1)],
                                                        "flag": "za_sm021_%d" % (_k + 1)}})
# ---- 022 A Call from Mable: Bulbasaur, Charmander or Squirtle
_LAB3 = LUMIOSE_SOUTH["rooms"]["lab_3f"]
_add_person(_LAB3, *_near_open(_LAB3, 16, 10), {
    "text": "Kanto Pokemon", "action": "EVENT", "_look": "mon:1", "condition": [_ZA_EARLY, "not:za_sm022"],
    "event": {"lines": ["Mable: These three came all the way from Kanto, and they're hoping to go with a Trainer. Choose one!"],
              "choose": {"flag": "za_sm022", "ask": "WHICH POKEMON?", "pokemon": True, "level": 10,
                         "choices": [{"text": "BULBASAUR", "value": 1}, {"text": "CHARMANDER", "value": 4}, {"text": "SQUIRTLE", "value": 7}],
                         "done": ["Mable: A fine choice. Look after each other!"]}}})
# ---- 024 An Abra Playmate: an Abra for a Riolu
_add_person(LUMIOSE_PLAZAS, *_street(LUMIOSE_PLAZAS, 120, 30), _za_trade(
    24, "Girl", "kx_schoolgirl.png", ["Girl: My Riolu wants a playmate who can Teleport! Would you trade an Abra for it?",
                                      "Girl: Yay! Be good, Riolu!"], 63, 447, ["za_mm10"], ["Girl: Abra keeps teleporting into my lap. Ha!"]))
# ---- 027 Restored from a Fossil: Reg's $20,000, the Stone Emporium's fossils, and Reg brings them back
_LAB = LUMIOSE_SOUTH["rooms"]["lab"]
_add_person(_LAB, *_near_open(_LAB, 12, 4), {
    "text": "Reg", "action": "EVENT", "_look": "sheet:kx_scientist_m.png", "condition": ["za_mm10"],
    "event": {"stages": [_zask("za_sm027_money", ["Reg: I want to see a fossil brought back! Here's $20,000 - buy one at the Stone Emporium and bring it to me."],
                               gift_item={"money": 20000})] +
                        [{"ready": ["world:kalos_story:item:" + _it], "flag": "za_fossil_%d" % _pid, "take_item": {_it: 1},
                          "gift_pokemon": _pid, "gift_level": 20, "also_flags": ["za_sm027"],
                          "lines": ["Reg: The %s! Into the machine it goes... and out comes %s!" % (_nm, _mon)]}
                         for _it, _nm, _pid, _mon in (("JAW_FOSSIL", "Jaw Fossil", 696, "Tyrunt"), ("SAIL_FOSSIL", "Sail Fossil", 698, "Amaura"),
                                                      ("OLD_AMBER", "Old Amber", 142, "Aerodactyl"))],
              "then": {"lines": ["Reg: Got a Jaw Fossil, a Sail Fossil or Old Amber? Bring it here!"]}}})
_sm_reward(_LAB, 27, {"HARD_STONE": 1}, ["Reg: My first restoration in Lumiose! Take this Hard Stone - a little thanks."])
_STN = LUMIOSE_PLAZAS_S["rooms"]["stones"]
_add_person(_STN, *_near_open(_STN, 10, 11), {
    "text": "Fossil dealer", "action": "EVENT", "_look": "sheet:kx_clerk.png", "condition": ["za_mm10"],
    "event": {"lines": ["Dealer: Fossils, $20,000 apiece - the Jaw, the Sail, or Old Amber."],
              "choose": {"flag": "za_fossil_bought", "ask": "WHICH FOSSIL?", "gift": True, "price": 20000,
                         "choices": [{"text": "JAW FOSSIL", "value": "JAW_FOSSIL"}, {"text": "SAIL FOSSIL", "value": "SAIL_FOSSIL"},
                                     {"text": "OLD AMBER", "value": "OLD_AMBER"}],
                         "poor": ["Dealer: $20,000, I'm afraid. Come back when you have it."], "done": ["Dealer: A fine specimen."]}}})
# ---- 039 Slowpoke for Slowpoke: a Slowpoke for a Galarian Slowpoke
_add_person(LUMIOSE_SOUTH_W, *_street(LUMIOSE_SOUTH_W, 80, 60), _za_trade(
    39, "Traveller", "kx_tourist_m.png", ["Traveller: I brought a Slowpoke from Galar - but I miss the Kalos kind. Trade me yours?",
                                          "Traveller: Slowpoke for Slowpoke!"], 79, 2022, ["za_mm14"],
    ["Traveller: It yawned. It's settling in already."]))
# ---- 072 Find my Galarian Stunfisk!: it looks just like a dropped Poke Ball
_add_person(LUMIOSE_PLAZAS_S, *_street(LUMIOSE_PLAZAS_S, 100, 70), {
    "text": "Terri", "action": "EVENT", "_look": "sheet:kx_veteran_f.png", "condition": ["za_mm24"],
    "event": {"stages": [_zask("za_sm072_ask", ["Terri: My Galarian Stunfisk got away down by the water. It hides by looking like a dropped Poke Ball!"])],
              "then": {"lines": ["Terri: Stunfisk always did love a good disguise."]}}})
_add_person(LUMIOSE_PLAZAS_S, *_street(LUMIOSE_PLAZAS_S, 112, 80), {
    "text": "Poke Ball?", "action": "EVENT", "_look": "sheet:b2_item_ball.png", "condition": ["za_sm072_ask", "not:za_sm072"],
    "event": {"lines": ["(You reach for the Poke Ball - and it wriggles! It's the Galarian Stunfisk.)",
                        "Terri: You found it! It likes you better than me already. Take it - it's yours."],
              "flag": "za_sm072", "gift_pokemon": 2038, "gift_level": 50}})
# ---- 108 Alola, Raichu!: her Alolan Raichu, then a trade for any Raichu
_RAICHU = _sm(108, "Raichu Fan", "kx_lady.png", ["Lady: My Raichu is from Alola, and it surfs on its own tail. Battle it, Raichu to Raichu?"],
              [2003], [66], "Lady: What a match! Now - would you trade me your Raichu for mine?", None, ["za_mm38"],
              name="Lady Ondine", cls="LADY", sprite="exdy_lady.png", movesets={"2003": ["THUNDER", "PLAY-ROUGH", "PSYCHIC"]})
_RAICHU["condition"] = ["za_mm38"]
_RAICHU.pop("_zaseq")   # (one person through both stages: not a stay-or-go battler)
_RAICHU["event"] = {"stages": [_RAICHU["event"],
                               {"ready": ["za_sm108"], "flag": "za_sm108_trade", "trade": {"want": 26, "give": 2003},
                                "lines": ["Lady: Your Raichu for my Alolan Raichu?", "Lady: Aloha, little one!"],
                                "fail": ["Lady: Bring me a Raichu - any Raichu - and my Alolan one is yours."]}],
                    "then": {"lines": ["Lady: Two kinds of Raichu, one Lumiose. Isn't it grand?"]}}
_add_person(LUMIOSE_NORTH_E, *_street(LUMIOSE_NORTH_E, 110, 100), _RAICHU)

# ---- the named Trainers
_add_person(LUMIOSE_SOUTH, *_street(LUMIOSE_SOUTH, _TAXI[0] - 4, _TAXI[1] - 8), _sm(
    4, "Worker", "kx_worker_1.png", ["Sommi: Break time! Fancy a quick battle while the Holovator cools down?"],
    [16, 587, 406], [8, 10, 8], "Sommi: Back to work, then. Here - for the road.", None, [_ZA_EARLY],
    name="Worker Sommi", cls="WORKER", sprite="exdy_worker.png"))
_sm_reward(LUMIOSE_SOUTH, 4, {"EXP_CANDY_S": 3, "FRESH_WATER": 1}, ["(Sommi hands you 3 Exp. Candy S and a Fresh Water.)"])
_add_person(LUMIOSE_SOUTH_W, *_street(LUMIOSE_SOUTH_W, 90, 100), _sm(
    6, "Backpacker", "kx_backpacker.png", ["Distan: Long-range moves have style. I hit from across the court - try and keep up."],
    [688, 661, 672], [16, 16, 16], "Distan: Close range wins, huh? Take this.", None, ["za_mm05"],
    name="Backpacker Distan", cls="BACKPACKER", sprite="exdy_backpacker.png",
    movesets={"688": ["WATER-GUN", "ROCK-THROW", "SHELL-SMASH"], "661": ["EMBER", "GUST", "QUICK-ATTACK"], "672": ["RAZOR-LEAF", "TACKLE", "GROWTH"]}))
_sm_reward(LUMIOSE_SOUTH_W, 6, {"NUGGET": 1}, ["(Distan hands you a Nugget.)"])
_add_person(LUMIOSE_PLAZAS, *_street(LUMIOSE_PLAZAS, 60, 120), _sm(
    51, "Fairy Tale Girl", "kx_fairy_tale_girl.png", ["Vivace: My Floette frolic among the flowers - all five of them! Shall we dance?"],
    [670] * 5, [44] * 5, "Vivace: The flowers bow to you. Take these.", None, ["za_mm19"],
    name="Fairy Tale Girl Vivace", cls="FAIRY_TALE_GIRL", sprite="exdy_fairytalegirl.png"))
_sm_reward(LUMIOSE_PLAZAS, 51, {"RARE_CANDY": 2}, ["(Vivace hands you 2 Rare Candies.)"])
_add_person(LUMIOSE_NORTH, *_street(LUMIOSE_NORTH, 90, 100), _sm(
    54, "Punk", "kx_punk_m.png", ["Roco: Get ENERGIZED! Focus up - every hit's a critical one!"],
    [15, 319, 123], [44, 44, 44], "Roco: Energy... spent. Here, sharpen up.", None, ["za_mm19"],
    name="Punk Roco", cls="PUNK", sprite="exdy_punktrainer_m.png",
    movesets={"15": ["FOCUS-ENERGY", "POISON-JAB", "X-SCISSOR", "DRILL-RUN"], "319": ["FOCUS-ENERGY", "CRUNCH", "SLASH", "AQUA-JET"],
              "123": ["FOCUS-ENERGY", "NIGHT-SLASH", "X-SCISSOR", "AERIAL-ACE"]}))
_sm_reward(LUMIOSE_NORTH, 54, {"SCOPE_LENS": 1, "ULTRA_BALL": 3}, ["(Roco hands you a Scope Lens and 3 Ultra Balls.)"])
_add_person(LUMIOSE_NORTH_E, *_street(LUMIOSE_NORTH_E, 60, 60), _sm(
    68, "Veteran", "kx_veteran_f.png", ["Seizi: Leftovers are the best use for leftovers. My team never runs dry."],
    [660, 95, 450], [48, 48, 49], "Seizi: Ran dry after all. Here - leftovers, of course.", None, ["za_mm20"],
    name="Veteran Seizi", cls="VETERAN", sprite="exdy_veteran_f.png", held_items={"660": "LEFTOVERS", "95": "LEFTOVERS", "450": "LEFTOVERS"}))
_sm_reward(LUMIOSE_NORTH_E, 68, {"LEFTOVERS": 1}, ["(Seizi hands you Leftovers.)"])
_ANDI = _za_battle("Wild Aggron and Abomasnow", "POKEMON", "ow:306", [306, 460], [52, 52], "(The wild Pokemon fall back!)", is_boss_battle=True)
_ANDI["battle_options"] = {"double": True,
                           "partner": {"name": "Andi", "class": "PKMN_TRAINER", "sprite": "exdy_schoolgirl.png", "team": [674, 673], "levels": [52, 52]},
                           "second_trainer": _za_battle("Wild Hippowdon", "POKEMON", "ow:450", [450], [52], "(Hippowdon sinks into the sand.)")}
_add_person(LUMIOSE_SOUTH_W, *_street(LUMIOSE_SOUTH_W, 30, 70), _za_fight(
    "Courier Andi", "kx_school_girl_t.png", ["Andi: My Pancham's parcel route is blocked by wild Pokemon! Battle beside me?"],
    "za_sm081", _ANDI, ["za_mm24"], done=["Andi: Delivered! Pancham says thanks too."]))
_sm_reward(LUMIOSE_SOUTH_W, 81, {"LUMIOSE_GALETTE": 2, "LEMONADE": 1}, ["(Andi hands you 2 Lumiose Galettes and a Lemonade.)"])
_add_person(LUMIOSE_PLAZAS_S, *_street(LUMIOSE_PLAZAS_S, 30, 100), _sm(
    102, "Ace Trainer", "kx_rising_star_f.png", ["Glace: A chilling challenge - my Ice team against yours."],
    [362, 460, 478], [58, 58, 59], "Glace: You melted my team... Take these.", None, ["za_mm30"], name="Ace Trainer Glace"))
_sm_reward(LUMIOSE_PLAZAS_S, 102, {"NEVER_MELT_ICE": 1, "ICE_STONE": 1}, ["(Glace hands you a Never-Melt Ice and an Ice Stone.)"])
_JOSEE = _za_battle("Josee", "PKMN_TRAINER", "sd_josee.png", [68, 308, 560, 701], [63] * 4, "Josee: Not bad! But training's not over...")
_PANGORO = _za_battle("Alpha Pangoro", "POKEMON", "ow:675", [675, 675], [65, 65], "(The two Alpha Pangoro fall back.)",
                      double=True, is_boss_battle=True)
_add_person(DOJO, *_near_open(DOJO, 14, 6), {
    "text": "Josee", "action": "EVENT", "_look": "sheet:kxz_josee.png", "condition": ["za_mm37", "not:za_sm117"],
    "event": {"world": "kalos_story", "flag": "za_sm117", "lines": ["Josee: Training time! Me first - then my two Alpha Pangoro, together."],
              "course": {"flag": "za_sm117", "stages": [_JOSEE, _PANGORO],
                         "lines": [["Josee: Fist of Justice, on guard!"], ["Josee: Now - the Pangoro! Both at once!"]],
                         "done": ["Josee: Training complete! Gwynn wanted a word with you, too."],
                         "lost": ["Josee: Training's tough! Rest up and come back."]}}})
_sm_reward(DOJO, 117, {"EXPERT_BELT": 1}, ["(Josee hands you an Expert Belt.)"])
_add_person(DOJO, *_near_open(DOJO, 4, 10), _sm(
    118, "Gwynn", "kxz_gwynn.png", ["Gwynn: Goodbye, Gengar... no. Before that - one last battle, with everything I have."],
    [354, 711, 94, 478, 609], [69, 69, 69, 69, 70], "Gwynn: ...Thank you. Gengar would have liked you.", None, ["za_sm117"],
    name="Gwynn", sprite="sd_gwynn.png",
    movesets={"354": ["PHANTOM-FORCE", "SHADOW-CLAW", "KNOCK-OFF", "HEAL-BLOCK"], "711": ["TRICK-OR-TREAT", "SHADOW-CLAW", "POWER-WHIP", "BRUTAL-SWING"],
              "94": ["SHADOW-BALL", "DAZZLING-GLEAM", "SLUDGE-BOMB", "HYPNOSIS"], "478": ["SHADOW-BALL", "ICE-BEAM", "WATER-PULSE", "HEAL-BLOCK"],
              "609": ["FLAMETHROWER", "CALM-MIND", "PSYCHIC", "SHADOW-BALL"]}))
_sm_reward(DOJO, 118, {"EXP_CANDY_L": 2, "EXP_CANDY_XL": 1}, ["(Gwynn hands you 2 Exp. Candy L and an Exp. Candy XL.)"])


# ======================================================================== the Battle Maison (Kiloude City; 11-30)
# Jordan 11-30 (questions/KALOS.md "Battle Maison"; it was "dropped" before): X's own Maison building - zone 241, its
# entrance (the Battle Shop's two counters) and zone 242, the hall (the receptionists) - behind Kiloude's door at (36, 32).
# The streaks are the Battle Frontier's (src/world/frontier.py, facilities "kmaison" singles with Chatelaine Nita and
# "kmaison2" doubles with Chatelaine Evelyn; X's Standard teams first, their Super teams after), started from the walked
# town by kalos_story's "maison" event; Battle Points for each win (battle_points.py), spent at X's shop ("xy_items" /
# "xy_tms"). The Multi Battles (12-11: the third receptionist, kalos_story's "maison_multi" - you and Shauna, Tierno or Trevor
# against two Trainers; at the streak's end Evelyn with Dana or Morgan, then Nita with one of them). Dana's Triple Battles
# ("kmaison3") and Morgan's Rotation Battles ("kmaison4") (12-11, Jordan: "Triple and rotation"): the counter's two ends.
MAISON_LOBBY = room(241, {0: {"text": "Battle Shop: items", "action": "BP_SHOP", "shop": "xy_items", "color": "GOLD"},
                          1: {"text": "Battle Shop: TMs", "action": "BP_SHOP", "shop": "xy_tms", "color": "GOLD"},
                          2: {"text": "Little girl", "action": "EVENT", "event": {"world": "kalos_story", "maison_girl": True}},   # (X's: a Lansat
                          #  Berry for 100 wins in a row, a Starf Berry for 200 - 12-11)
                          3: _say("Lady", "Every win here earns Battle Points. The shop by the door takes them.")},
                    {}, links={242: ("^", "ROOM:maison_hall")})
MAISON_HALL = room(242, {1: {"text": "Receptionist: singles", "action": "EVENT",
                             "event": {"world": "kalos_story", "maison": "kmaison"}},
                         2: {"text": "Receptionist: doubles", "action": "EVENT",
                             "event": {"world": "kalos_story", "maison": "kmaison2"}},
                         0: _say("Stylist", "The Chatelaines dress for every battle. Win and you'll see why they're the stars here."),
                         3: _say("Waitress", "Tea between battles? Your Pokemon are healed before every one anyway."),
                         5: {"text": "Espurr", "action": "EVENT", "_look": "mon:677", "event": {"lines": ["Espurr: Mew?"]}},
                         9: _say("Gentleman", "Win your streak and a Chatelaine will greet you - Nita for singles, Evelyn for doubles, Dana for triples, Morgan for rotations.")},
                   {}, links={241: ("v", "ROOM:maison")},
                   extra_people=[(12, 6, _say("Chatelaine Nita", "Nita: Welcome to the Battle Maison. Single battles are my stage.", _look="sheet:kx_chatelaine_nita.png")),
                                 (14, 6, _say("Chatelaine Evelyn", "Evelyn: Double battles, darling. Two at once - do keep up.", _look="sheet:kx_chatelaine_evelyn.png")),
                                 (18, 6, _say("Chatelaine Dana", "Dana: Triple Battles - three at once! Mind who your Pokemon can reach from where they stand.", _look="sheet:kx_chatelaine_dana.png")),
                                 (20, 6, _say("Chatelaine Morgan", "Morgan: Rotation Battles, sweetie. Three on the wheel, one in front - turn it at the right moment.", _look="sheet:kx_chatelaine_morgan.png")),
                                 (16, 21, {"text": "Receptionist: Multi", "action": "EVENT", "_look": "sheet:kx_clerk.png",
                                           "event": {"world": "kalos_story", "maison_multi": True}}),
                                 (10, 21, {"text": "Receptionist: Triple", "action": "EVENT", "_look": "sheet:kx_clerk.png",
                                           "event": {"world": "kalos_story", "maison": "kmaison3"}}),
                                 (22, 21, {"text": "Receptionist: Rotation", "action": "EVENT", "_look": "sheet:kx_clerk.png",
                                           "event": {"world": "kalos_story", "maison": "kmaison4"}})])
# The lobby's monuments (12-11, Jordan: "keep looking in X"): X's own five, c09_bm_monument01-05 (a/0/2/4 246-250), stood in
# a row at the back of the pocket in the middle block, each there once that Super format's Chatelaine is beaten on the 50th
# battle (X's zone 241 furniture, scripts 3-7, and its lines 6-10). Cut from the scene by kalos_map_tools/xmaison.py
# monuments (assets/3d/unova/prop_xy_monument<n>.npz); in X they are the same grey statue (no colour in the files).
MAISON_MONUMENTS = [(11, 1, "kmaison", "Single"), (12, 3, "kmaison2", "Double"), (10, 2, "kmaison3", "Triple"),
                    (9, 4, "kmaison4", "Rotation"), (13, 5, "kmaison_multi", "Multi")]
for _x, _n, _fac, _word in MAISON_MONUMENTS:
    MAISON_LOBBY.setdefault("barred", []).append({
        "tiles": [[_x, 8]], "look": "prop:xy_monument%d" % _n, "when": {"flag_condition": "frontier_%s_super_gold" % _fac},
        "on_bump": {"lines": ["(It's a monument to your 50 wins in a row in the Super %s Battles.)" % _word]}})
_add_room(KILOUDE, 241, (36, 32), "maison", MAISON_LOBBY)
KILOUDE["rooms"]["maison_hall"] = MAISON_HALL

# Hyper Training (12-14 canon gap G13, Jordan's every-region rule: Bottle Caps only traded to a Hyper Training master -
# src/world/hyper_training.py). X had none: a Hyper Trainer in the Maison lobby, after the League, Lv. 100. Legends: Z-A's
# own is the Justice Dojo's Fist of Justice attendee (Bulbapedia, "Hyper Training"), once the story's done.
_add_person(MAISON_LOBBY, *_near_open(MAISON_LOBBY, 4, 10), [
    {"text": "Hyper Trainer", "action": "EVENT", "_look": "sheet:kx_veteran_m.png", "condition": ["beat_kalos_champion"],
     "event": {"world": "hyper_training", "region": "KALOS", "who": "Hyper Trainer"}},
    {"text": "Hyper Trainer", "action": "EVENT", "_look": "sheet:kx_veteran_m.png", "condition": ["not:beat_kalos_champion"],
     "event": {"lines": ["Hyper Trainer: Hyper Training is for Champions! Take the title, then bring me a Lv. 100 Pokemon and a Bottle Cap."]}}])
_add_person(DOJO, *_near_open(DOJO, 16, 11), [
    {"text": "Dojo Attendee", "action": "EVENT", "_look": "sheet:kx_blackbelt.png", "condition": ["za_mm37"],
     "event": {"world": "hyper_training", "region": "KALOS", "who": "Dojo Attendee"}},
    {"text": "Dojo Attendee", "action": "EVENT", "_look": "sheet:kx_blackbelt.png", "condition": ["za_mm19", "not:za_mm37"],
     "event": {"lines": ["Dojo Attendee: Hyper Training is for those who've seen Lumiose through! Come back with a Lv. 100 Pokemon and a Bottle Cap."]}}])


# (11-30, the playthrough: Ambrette's Aquarium's back door comes out on Route 8's Cyllage half, by its own steps (45, 118), as
#  in X - without a pairing you landed by the town's east steps, in the half to Connecting Cave)
_AQ = AMBRETTE["rooms"]["aquarium"]
_AQ["edge_to"] = {"%d,%d" % (x, y): [45, 118] for y, row in enumerate(_AQ["art"]) for x, c in enumerate(row) if _AQ["exits"].get(c) == "KALOS_ROUTE_8"}


# ======================================================================== every species in one playthrough (11-30)
# Region Checklist "Every species obtainable in one playthrough": the Kalos dex's 457, each met the way X / Y give them
# (Bulbapedia's species and place pages, 11-30) where our maps had no way yet - the Lost Hotel's shaking trash cans
# (Trubbish Lv. 35; Rotom Lv. 38 on Tuesdays), the caves' ceilings (Woobat / Ferroseed: Glittering Cave Lv. 15-17,
# Reflection Cave Lv. 21-23), Route 6's rustling bush (Audino Lv. 10-12), Glittering Cave's Old Amber and Ambrette's lab
# (Aerodactyl Lv. 20) - and Jordan's two picks (questions/KALOS.md): Shuppet in the Lost Hotel (X: the Friend Safari only),
# and Sycamore's gift of the two Kanto Pokemon you didn't choose once you're Champion. kalos_story's "wild" / "kanto_others".


def _exit_spot(m, x, y):
    """The open tile nearest (x, y) that you can walk to from the map's ways in (its exit tiles), and that doesn't stand
    across the only way on (11-30: Glittering Cave's ceiling spot sat in its one-tile corridor, and nobody got past it)."""
    rows = m["art"]
    starts = [(a, b) for b, r in enumerate(rows) for a, ch in enumerate(r) if ch in (m.get("exits") or {})]
    doors = set(starts) | {(a, b) for b, r in enumerate(rows) for a, ch in enumerate(r) if ch in "D^v<>"}

    def walk(shut=None):
        seen, todo = set(starts), list(starts)
        while todo:
            a, b = todo.pop()
            for n in ((a + 1, b), (a - 1, b), (a, b + 1), (a, b - 1)):
                if 0 <= n[1] < len(rows) and 0 <= n[0] < len(rows[0]) and n not in seen and n != shut                         and (rows[n[1]][n[0]] in '."X' or n in doors):
                    seen.add(n)
                    todo.append(n)
        return seen
    seen = walk()
    near = sorted((t for t in seen if rows[t[1]][t[0]] == "."), key=lambda t: abs(t[0] - x) + abs(t[1] - y))
    return list(next((t for t in near if len(walk(t)) == len(seen) - 1), near[0]))


def _wild_spot(text, rows, look, lines, **more):
    return {"text": text, "action": "EVENT", "_look": look, "event": dict({"world": "kalos_story", "wild": rows, "lines": lines}, **more)}


TRASH = "sheet:obj_trash_can.png"   # (12-01, the encyclopedia card: drawn as a trash can, not an item ball)
_add_person(LOST_HOTEL, *_exit_spot(LOST_HOTEL, 12, 20), _wild_spot(
    "Shaking trash can", [[568, 1, 35, 35]], TRASH, ["(The trash can is shaking... A Pokemon pops out!)"]))
_add_person(LOST_HOTEL, *_exit_spot(LOST_HOTEL, 26, 20), _wild_spot(
    "Rattling trash can", [[479, 1, 38, 38]], TRASH, ["(The trash can rattles and sparks... A Pokemon jumps out!)"],
    weekday=1, quiet=["(The trash can is still. Something rattled in it once - on a Tuesday, someone said.)"]))
_add_person(LOST_HOTEL, *_exit_spot(LOST_HOTEL, 20, 30), _wild_spot(
    "Eerie shadow", [[353, 1, 36, 38]], "mon:353", ["(A shadow flickers between the broken walls...)"]))
for _m, _lo, _hi, _w, _f, _at in ((GLITTERING, 15, 17, 85, 15, (20, 50)), (REFLECTION, 21, 23, 80, 20, (26, 30))):
    _add_person(_m, *_exit_spot(_m, *_at), _wild_spot("Something on the ceiling", [[527, _w, _lo, _hi], [597, _f, _lo, _hi]],
                                                      "mon:527", ["(Something drops from the ceiling!)"]))
_add_person(ROUTE_6, *_exit_spot(ROUTE_6, 36, 40), _wild_spot(
    "Rustling bush", [[531, 1, 10, 12]], "sheet:obj_bush.png", ["(The bush is rustling... A Pokemon leaps out!)"]))
_GB1 = GLITTERING["rooms"]["b1f"]
_add_person(_GB1, *_exit_spot(_GB1, 20, 10), {"text": "Cracked rock", "action": "EVENT", "_look": "sheet:obj_cracked_rock.png", "condition": ["not:xy_old_amber"],
                                               "event": {"lines": ["(You smash the cracked rock. Inside, a piece of amber glows!)"],
                                                         "gift_item": {"OLD_AMBER": 1}, "flag": "xy_old_amber"}})
_FL = AMBRETTE["rooms"]["fossil_lab"]
for _o in _FL["people"]:
    if isinstance(_o, list) and any(isinstance(c, dict) and c.get("text") == "Fossil restorer" for c in _o):
        _o.insert(len(_o) - 1, {"text": "Fossil restorer", "action": "EVENT", "condition": ["world:kalos_story:item:OLD_AMBER"], "event": {
            "lines": ["The lab's restorer: Old Amber! Leave it with us... There! Your Pokemon is alive again!"],
            "take_item": {"OLD_AMBER": 1}, "gift_pokemon": 142, "gift_level": 20, "flag": "xy_fossil_142"}})
        _o[-1]["condition"] = list(_o[-1].get("condition") or []) + ["not:world:kalos_story:item:OLD_AMBER"]
_add_person(LAB_3F, *_near_open(LAB_3F, 12, 6), [{"text": "Professor Sycamore ", "action": "EVENT", "_look": "sheet:kx_sycamore.png",
                                                   "condition": [CHAMPION, "xy_kanto_starter", "not:xy_kanto_others"],
                                                   "event": {"world": "kalos_story", "kanto_others": True}},
    # (12-01, Jordan: the version exclusives in both versions - your version's Charizardite came with the Kanto starter;
    #  a Charizard in your Kalos Hall of Fame team earns the other: SIDE kalos_s15. One Sycamore, one option at a time)

    _gift("Professor Sycamore ", ["Sycamore: A Charizard in your Hall of Fame team! Then you've earned this - the other Charizardite.",
                                 "Sycamore: One stone, two Mega Evolutions. Which will you choose, I wonder?"],
          "CHARIZARDITE_Y", "xy_charizardite_other", ["Sycamore: Charizard X or Charizard Y... It's your choice, and Charizard's."],
          _look="sheet:kx_sycamore.png", condition=[CHAMPION, "xy_kanto_others", "world:kalos_story:hof_with:6", "world:kalos_story:version_x"]),
    _gift("Professor Sycamore ", ["Sycamore: A Charizard in your Hall of Fame team! Then you've earned this - the other Charizardite.",
                                 "Sycamore: One stone, two Mega Evolutions. Which will you choose, I wonder?"],
          "CHARIZARDITE_X", "xy_charizardite_other", ["Sycamore: Charizard X or Charizard Y... It's your choice, and Charizard's."],
          _look="sheet:kx_sycamore.png", condition=[CHAMPION, "xy_kanto_others", "world:kalos_story:hof_with:6", "world:kalos_story:version_y"]),
    _say("Professor Sycamore ", "Sycamore: Charizard can Mega Evolve two ways, you know. Enter the Hall of Fame with one on your team, and I'll show you the other.",
         _look="sheet:kx_sycamore.png", condition=[CHAMPION, "xy_kanto_others", "not:world:kalos_story:hof_with:6"])])


# ============================================================== the Battle Chateau's titles, walked (12-01)
# (The encyclopedia's final pass: SIDE kalos_s5 waited on battle_chateau_cleared, which only the menu's "ENTER THE CHATEAU"
#  set - a walked town never shows it. X raises your title by wins against the nobles; here, as Z-A's ranks (Jordan
#  11-30: one promotion battle each), Hennessy matches you with the menu era's ten nobles in order, a new title every two
#  wins, and the higher titles wait on your Badges: Baron from the start, Viscount at 3 Badges, Earl at 5, Marquis at 7,
#  Duke after the League. Duchess Malva at the top: battle_chateau_cleared, and the title of Grand Duke.)
# 12-14, canon gap G4 (Jordan): the Chateau as X plays it - src/world/kalos_chateau.py keeps your title and noble points,
# who is in (X's own 83 nobles, assets/data/kalos_chateau.json), the writs and the prizes. Here: Hennessy in the hall (your
# points), the lady by the door (writs), and 10 spots in the rooms that show whoever holds them (by look); a new title as
# you come through the hall; a new arrival told as you come into a room.
from src.world import kalos_chateau as _kc   # noqa: E402

_add_person(CHATEAU, *_near_open(CHATEAU, 19, 22), {"text": "Hennessy", "action": "EVENT", "_look": "sheet:kx_gentleman.png",
                                                    "condition": ["xy_chateau_baron"], "event": {"world": "kalos_chateau", "host": True}})
_add_person(CHATEAU, *_near_open(CHATEAU, 16, 14), {"text": "Maid", "action": "EVENT", "_look": "sheet:kx_woman.png",
                                                    "condition": ["xy_chateau_baron"], "event": {"world": "kalos_chateau", "writ": True}})
CHATEAU["scenes"].append({"trigger": "enter", "every": True, "condition": ["xy_chateau_baron", "world:kalos_chateau:rank_up"],
                          "cast": [], "event": {"world": "kalos_chateau", "rank_up": True}})
_SPOTS = [("salon_w", (4, 4)), ("salon_w", (8, 9)), ("salon_e", (6, 4)), ("salon_e", (3, 9)), ("gallery", (28, 14)),
          ("gallery", (3, 3)), ("gallery", (27, 3)), ("gallery", (4, 16)), ("tower", (6, 7)), ("tower", (3, 9))]
for _r in ("salon_w", "salon_e", "gallery", "tower"):   # (the rooms' old fixed nobles make way for the spots)
    _m = CHATEAU["rooms"][_r]
    _m["art"] = [r.replace("N", ".") for r in _m["art"]]
    _m["people"] = []
    _m.setdefault("scenes", []).append({"trigger": "enter", "every": True, "condition": ["xy_chateau_baron", "world:kalos_chateau:news"],
                                        "cast": [], "event": {"world": "kalos_chateau", "news": True}})
for _i, (_r, _xy) in enumerate(_SPOTS):
    _m = CHATEAU["rooms"][_r]
    _opts = []
    for _lk in _kc.all_looks():
        _sheet = _kc.LOOKS[_lk][0] if _lk in _kc.LOOKS else "kx_%s.png" % _lk
        _opts.append({"text": "Noble" + " " * _i, "action": "EVENT", "no_tag": True, "_look": "sheet:" + _sheet,
                      "condition": ["xy_chateau_baron", "world:kalos_chateau:slot:%d:%s" % (_i, _lk)],
                      "event": {"world": "kalos_chateau", "slot": _i}})
    _add_person(_m, *_near_open(_m, *_xy), _opts)


# (11-30, the playthrough: Korrina's Gym's skate ramps are X's ledge tags, and a walked town has no ledges - they were walls,
#  so nobody got past the entrance. On skates the ramps go both ways: plain floor.)
_SG = SHALOUR["rooms"]["gym"]
_SG["art"] = [r.replace("_", ".").replace("(", ".").replace(")", ".") for r in _SG["art"]]


# ===== batch 15: Gym puzzles (12-01)
# ROADMAP_KALOS batch 15 "Gym puzzles": Korrina's rails, Ramos's vines and Wulfric's turning platforms, as X plays them
# (Bulbapedia's Gym pages), on X's own walk grid. X raises its rails, swings its vines and turns its platforms as moving
# models the static 3D scene doesn't hold, so each moving part is a tile rule here: a bar that lifts, a scene that carries
# you, a switch whose flag says which way a platform points. The Journal's marker and the playthrough read all three
# (bars "until" flags, rides as "every" scenes with a "you" path, switches as scenes whose event toggles a flag).
def _b15_set(m, tiles, ch):
    rows = [list(r) for r in m["art"]]
    for x, y in tiles:
        rows[y][x] = ch
    m["art"] = ["".join(r) for r in rows]


def _b15_move(m, frm, to):
    """Someone moved to another spot of the same room (their option kept, slotted in the walker's reading order again)."""
    ns = sorted((b, a) for b, r in enumerate(m["art"]) for a, c in enumerate(r) if c == "N")
    opt = m["people"].pop(ns.index((frm[1], frm[0])))
    _b15_set(m, [frm], ".")
    _add_person(m, to[0], to[1], opt)


def _b15_ride(a, a_off, b, b_off, via=(), lines=None, condition=None, glide=None):
    """Two "every" scenes, one at each end: step on a or b and you are carried (straight over the gap, through the stops
    in via) to the far end, stepping off onto its off tile - Nimbasa's coaster cars' way (unova.py _coaster_scenes)."""
    out = []
    for frm, to, off, path in ((a, b, b_off, list(via)), (b, a, a_off, list(via)[::-1])):
        sc = {"trigger": {"zone": [frm[0], frm[1], frm[0], frm[1]]}, "every": True,
              "cast": [{"you": [list(p) for p in path] + [list(to), list(off)]}]}
        if glide:   # (G7b: carried smoothly in 3D - src/world/scene_glide.py)
            sc["cast"][0]["glide"] = dict(glide)
        if lines:
            sc["call"] = list(lines)
        if condition:
            sc["condition"] = list(condition)
        out.append(sc)
    return out


# ---------------------------------------------------------------------------------------- Shalour Gym (Korrina)
# X: "Defeating the Trainers skating around the Gym floor will raise sections of the rail leading to the Gym Leader. Once
# all Trainers have been defeated, the rail will be complete ... A rail leading to the entrance will also open." Korrina
# skates on the middle island (X's grid: walled all round but for the two rail rows, 26, west and east; X's rail ends,
# model 138, stand at the ring's ends of both). Here the west rail (batch 6's open row) rises in four sections, the k-th
# from the ring once any k skaters are beaten; the east rail, down to the entrance's corridor, once all four are.
import itertools as _it   # noqa: E402
_SKATERS = ["gym_trainer_SHALOUR_CITY_%d" % n for n in range(1, 5)]
_SG["barred"] = [{"tiles": [[x, 26] for x in range(9 + 4 * k, 13 + 4 * k)], "look": "unseen",
                  "until": {"any": [{"condition": list(c)} for c in _it.combinations(_SKATERS, k + 1)]},
                  "lines": ["This part of the rail isn't up yet. Beat more of the roller skaters!"]} for k in range(4)]
_b15_set(_SG, [(x, 26) for x in range(38, 54)], ".")
_SG["barred"].append({"tiles": [[x, 26] for x in range(38, 54)], "look": "unseen", "until": {"condition": _SKATERS},
                      "lines": ["The rail to the entrance rises once every roller skater is beaten."]})

# ---------------------------------------------------------------------------------------- Coumarine Gym (Ramos)
# X: "a giant central tree, on which a vine-based obstacle course has been built ... climbing up and down the vines, as
# well as swinging on them to get from one platform to another. Once the player has ascended to the top ... Ramos may be
# challenged. After he is defeated, a gate will open next to him, having a slide back to the bottom." X's grid lays the
# tree's floors one over another (its 3D: Ramos's top floor, ~40 up, over the entrance hall; a spiral of platforms ~30 up
# round the trunk to the east). Split here by the scene's own heights into platforms the vines join, in X's order up:
# the entrance hall -> the low platform (Chaise, Twiggy) -> the trunk's ledge (Brooke) -> the high platform (Maurice, who
# says Ramos is just above) -> Ramos's top floor. Each vine swings both ways; the slide opens with the Plant Badge.
_CG = COUMARINE["rooms"]["gym"]
_b15_set(_CG, [(x, 77) for x in range(55, 65)], "c")          # (the top floor's edge over the entrance hall)
_b15_set(_CG, [(65, y) for y in range(68, 78)], "c")          # (the top floor's east edge, over the low platform)
_b15_set(_CG, [(x, 67) for x in range(73, 77)], "c")          # (between the low platform and the trunk's ledge)
_b15_move(_CG, (74, 66), (74, 53))                            # (Maurice up to the high platform, "Ramos is just above")
_VINE = ["{player_name} grabbed a vine and swung across!"]
# (G7b: in 3D you swing on X's own rope - kalos_gym_parts.VINES hangs one over each, tipping after you as you go)
_SWING = lambda k: {"span": True, "arc": -1.5, "pace": 5, "vine": k}
_CG["scenes"] = (list(_CG.get("scenes") or [])
                 + _b15_ride((63, 81), (62, 81), (71, 74), (70, 74), via=[(65, 79), (68, 76)], lines=_VINE, glide=_SWING(0))
                 + _b15_ride((76, 68), (75, 68), (77, 66), (76, 66), lines=_VINE, glide=_SWING(1))
                 + _b15_ride((78, 62), (78, 63), (77, 52), (76, 52), via=[(78, 57)], lines=_VINE, glide=_SWING(2))
                 + _b15_ride((70, 46), (71, 46), (57, 71), (58, 71), via=[(66, 52), (61, 60), (58, 66)], lines=_VINE, glide=_SWING(3)))
_CG["scenes"].append({"trigger": {"zone": [64, 73, 64, 73]}, "every": True, "condition": ["has_plant_badge"],
                      "call": ["The gate by Ramos is open. {player_name} rode the slide down!"],
                      "cast": [{"you": [[64, 78], [60, 81]]}]})
_CG["landings"] = [[62, 81], [70, 74], [75, 68], [76, 66], [78, 63], [76, 52], [71, 46], [58, 71], [60, 81]]

# ---------------------------------------------------------------------------------------- Snowbelle Gym (Wulfric)
# X: "rotate huge platforms in order to progress to the next platform. There are four movable platforms, with Wulfric
# waiting at the end of the path. After he is defeated, an icy slide will form across the Gym, giving the player a
# shortcut back to the entrance." X's 3D keeps the four turntables' hubs (3x3, centres 3,37 / 19,37 / 3,49 / 19,49) and
# the fixed middle spine; its turning platforms are models of their own. X's four switches are its triggers 1-4 (1,49 /
# 21,49 / 5,37 / 17,37), each on a platform's side arm across from its trainer. Here each platform points one way, north
# or south: its arm toward the walkway it points at is open, the other barred, and its switch turns it half round. The
# fixed spine (the middle hubs and corridor) joins only the two bands' inner walkways; the platforms join the rest.
_SB = SNOWBELLE["rooms"]["gym"]
_b15_set(_SB, [(x, 51) for x in range(10, 13)] + [(x, 35) for x in range(10, 13)], "c")
_SB["people"] = [dict(o, event=dict(o["event"], lines=["What's the dice, chunk of ice? This Gym's all Ice types!", "Each platform has a switch on it. Step on it and the platform turns!"]))
                 if isinstance(o, dict) and o.get("text") == "Gym guide" else o for o in _SB["people"]]
_SB["barred"] = []
_SB["scenes"] = list(_SB.get("scenes") or [])
for _k, ((_cx, _cy), _home, _sw) in enumerate((((3, 49), "S", (1, 49)), ((19, 49), "N", (21, 49)),
                                                 ((3, 37), "N", (5, 37)), ((19, 37), "S", (17, 37)))):
    _f = "xy_snowbelle_turn_%d" % _k
    for _side, _dy in (("N", -2), ("S", 2)):   # (the arm toward that side: barred while the platform points the other way)
        _SB["barred"].append({"tiles": [[_cx + d, _cy + _dy] for d in (-1, 0, 1)], "look": "unseen",
                              "until": {"condition": ["not:" + _f if _side == _home else _f]},
                              "lines": ["The platform doesn't point this way. Its switch turns it."]})
    _SB["scenes"].append({"trigger": {"zone": [_sw[0], _sw[1], _sw[0], _sw[1]]}, "every": True, "cast": [],
                          "call": ["{player_name} stepped on the switch. The platform turned!"],
                          "then": "event:xy_snowbelle_switch_%d" % _k})
_SB["scenes"].append({"trigger": {"zone": [15, 15, 15, 15]}, "every": True, "condition": ["has_iceberg_badge"],
                      "call": ["An icy slide has formed! {player_name} slid back to the entrance!"],
                      "cast": [{"you": [[14, 17], [14, 70], [13, 74]], "glide": {"span": True, "pace": 2}}]})   # (G7b: down X's slide in 3D)
_SB["landings"] = [[13, 74]]


# ===================================================================================== trainer portraits (11-30)
# Region Checklist "trainer portraits" (Jordan 11-30: "All 2d fan made sprites. Find a comparable 5th Gen sprite for basic
# trainer classes missing"): every battle on the maps wears a 2D sprite - a named person their own, a trainer X stands on
# its maps the Everlasting X Devastating Y sprite of the class X stands them as (by team and levels, or name), else by the
# name's first words or the class with its old Gen 5 sprite, else that Gen 5 sprite (kalos_portraits.json, from
# kalos_map_tools/xportraits2d.py; the pictures are assets/graphics/sprites/trainers/exdy_<class>.png).
import re  # noqa: E402
_PORTRAITS = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "kalos_portraits.json"), encoding="utf-8"))


def _plain_name(n):
    return " ".join(str(n or "").replace("é", "e").replace("É", "E").split()).lower()


# (a class trainer who only shares a named person's first name: Frost Cavern's Hiker Alain is a Hiker, not Alain - he
#  fights as X's Hiker and walks on kx_hiker, 12-08)
_NOT_THE_PERSON = {"hiker alain"}


def _portrait(d):
    if not isinstance(d.get("team"), list) or not isinstance(d.get("sprite"), str) or d.get("class") == "POKEMON":
        return None
    for word, spr in _PORTRAITS.get("by_person", {}).items():   # (the story's named people: their own sprites first)
        if _plain_name(d.get("name")) in _NOT_THE_PERSON:
            break
        if re.search(r"(^|[^a-z])%s([^a-z]|$)" % re.escape(word), _plain_name(d.get("name"))):
            return spr
    k = None
    if isinstance(d.get("levels"), list):
        k = "%s|%s" % (",".join(str(int(x)) for x in d["team"] if str(x).isdigit()), ",".join(str(int(x)) for x in d["levels"]))
    for pre, spr in _PORTRAITS.get("by_prefix", {}).items():   # (a class filed under another: Rising Stars, Chefs...)
        p, _, old = pre.partition("|")
        if (_plain_name(d.get("name")) == p or _plain_name(d.get("name")).startswith(p + " ")) and d["sprite"] == old:
            return spr
    return (_PORTRAITS["by_key"].get(k) or _PORTRAITS["by_name"].get(_plain_name(d.get("name")))
            or _PORTRAITS["by_class"].get("%s|%s" % (d.get("class"), d["sprite"])))


def _dress(o, seen):
    if id(o) in seen:
        return
    seen.add(id(o))
    if isinstance(o, dict):
        w = _portrait(o)
        if w:
            o["sprite"] = w
        for v in o.values():
            _dress(v, seen)
    elif isinstance(o, list):
        for v in o:
            _dress(v, seen)


_dress(MAPS, set())


# ======================================================================== batch 15: Sky / Inverse Battles (helper's line)
# (Kalos Batch 15, 12-01 - the parked X features, split with the Kalos session: this block is the helper's Sky / Inverse
#  line; Inver's own option is in Route 18's house above. Added last, once every map edit is done, before the holes step.)
# Sky Trainers: X's Sky Battles - each stands where X has them (its people models 108 / 109), with X's
# team and levels (Bulbapedia's Sky Battle page); src/world/sky_battle.py has the rules, kalos_story's "sky" event starts
# one (none of yours can fly: they say so). Route 8's two men (X's table names Howe "mountain level", Colm "coastal"):
# Colm on X's western shore spot (24, 64), Howe under the eastern cliffs (77, 94) - the encyclopedia's look, 12-01.
SKY_TRAINERS = {
    (266, 12): ("Howe", "m", [425, 17], [15, 18]), (266, 14): ("Aveza", "f", [188, 528], [19, 22]),
    (266, 13): ("Colm", "m", [458, 189], [28, 29]), (267, 17): ("Orion", "m", [166], [21]),
    (269, 6): ("Yvette", "f", [587, 278, 397], [23, 23, 24]), (357, 13): ("Indra", "m", [561], [31]),
    (357, 14): ("Elata", "f", [662, 279], [28, 29]), (276, 13): ("Clara", "f", [587, 277], [38, 40]),
    (276, 12): ("Gavin", "m", [358, 329, 663], [37, 37, 39]), (313, 5): ("Celso", "m", [455, 581], [41, 44]),
    (313, 6): ("Era", "f", [615], [45]), (278, 14): ("Anila", "f", [479, 12], [42, 44]),
    (279, 9): ("Jeremy", "m", [291, 426, 330], [46, 47, 50]), (281, 11): ("Sera", "f", [164, 142], [50, 52]),
}


def _sky_trainer(zone, n):
    t = SKY_TRAINERS.get((zone, n))
    if not t:
        return None
    name, sex, team, levels = t
    flag, label = "xy_sky_%s" % name.lower(), "Sky Trainer %s" % name
    look = "sheet:kx_sky_trainer_%s.png" % sex
    return [{"text": label, "action": "EVENT", "_look": look, "condition": ["not:" + flag],
             "event": {"world": "kalos_story", "flag": flag, "sky": {
                 "name": label, "class": "SKY_TRAINER", "sprite": "sky_trainer_%s.png" % sex,   # (Jordan 12-01: wingsuit pictures)
                 "team": team, "levels": levels, "rewards": {"balls": 3},
                 "dialogue": {"player_won": ["%s: We were beaten fair and square, up there in the sky." % name]}}}},
            {"text": label, "action": "EVENT", "_look": look, "condition": [flag],
             "event": {"lines": ["%s: Pokemon that can fly, Pokemon that float... Up in the sky, it's a whole other battle." % name]}}]


def _sky_spot(rows, x, y, seeds=(), taken=()):
    """X stands its Sky Trainers on cliff edges our walk grids don't join up: the nearest open tile of the stretch you walk
    in by (grown from X's doors and the edges; else the biggest), so they can be talked to (memory: moving a trainer to
    match the game is fine)."""
    h, w = len(rows), len(rows[0])
    walk = set('.=s"f<>^v+-Xobuapedx%$/n,[]{}:|;1345689')   # (build_town_maps' OPEN less people: ice, ledges and Surf water join)
    edge = [(a, b) for b in range(h) for a in range(w) if (a in (0, w - 1) or b in (0, h - 1)) and rows[b][a] in walk]
    starts = [t for t in list(seeds) + edge if 0 <= t[0] < w and 0 <= t[1] < h]
    parts, seen = [], set()
    for st in starts + [(a, b) for b in range(h) for a in range(w)]:
        cand = [st] + [(st[0] + c, st[1] + d) for c, d in ((1, 0), (-1, 0), (0, 1), (0, -1))]
        st = next((t for t in cand if 0 <= t[0] < w and 0 <= t[1] < h and t not in seen and rows[t[1]][t[0]] in walk), None)
        if st is None:
            continue
        part, todo = [], [st]
        seen.add(st)
        while todo:
            a, b = todo.pop()
            part.append((a, b))
            for c, d in ((a + 1, b), (a - 1, b), (a, b + 1), (a, b - 1)):
                if 0 <= c < w and 0 <= d < h and (c, d) not in seen and rows[d][c] in walk:
                    seen.add((c, d))
                    todo.append((c, d))
        parts.append(part)
        if len(parts) == 1 and starts:
            break
    best = parts[0] if parts and starts else max(parts, key=len, default=[])
    free = [t for t in best if rows[t[1]][t[0]] == "." and t not in taken]
    return min(free or best, key=lambda t: (t[0] - x) ** 2 + (t[1] - y) ** 2) if best else (x, y)


SKY_MAPS = {266: "KALOS_ROUTE_8", 267: "KALOS_ROUTE_9", 269: "KALOS_ROUTE_11", 357: "AZURE_BAY", 276: "KALOS_ROUTE_16",
            313: "FROST_CAVERN", 278: "KALOS_ROUTE_17", 279: "KALOS_ROUTE_18", 281: "KALOS_ROUTE_19"}
for (_z, _n), _t in SKY_TRAINERS.items():
    _m = MAPS[SKY_MAPS[_z]]
    _p = next(q for q in _geo(_z)["people"] if q["n"] == _n)
    _rows = [list(r) for r in _m["art"]]
    _seeds = [(x, y) for y, r in enumerate(_rows) for x, c in enumerate(r) if c in (_m.get("exits") or {}) or c == "D"]
    _add_person(_m, *_sky_spot(_rows, _p["x"], _p["y"], _seeds), _sky_trainer(_z, _n))


# ===== batch 15: rides and map mechanics (12-01)
# ROADMAP_KALOS batch 15 "Ride Pokemon and field rides" and "Map mechanics", as X plays them (Bulbapedia's route pages and
# the walkthrough), on X's own walk grid: X's ride ground and grind rails are read off its tile grids
# (kanto_handoff/kalos_map_tools/xrides.py -> kalos_rides.json). A ride is a story flag: set when you get on (a scene as
# you come onto the route, or talking to the Pokemon), cleared where you get off; the ground only it crosses is barred
# "until" that flag, so the Journal's marker and the playthrough read it as they read any bar.
_RIDES = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "kalos_rides.json"), encoding="utf-8"))


def _b15r_rocks(m, z, model):
    """X's rocks a ride smashes (its people of this model) as cracked rocks: walked into while riding, they break
    (hms.RIDE_FLAGS: the ride does Rock Smash's job; "smash_words" says who did it, and no Pokemon hides inside)."""
    _b15_set(m, [(p["x"], p["y"]) for p in GEO[str(z)]["people"] if p["model"] == model and m["art"][p["y"]][p["x"]] == "."], "0")
    m["smash_wild"] = True


def _b15r_mount(m, spots, name, look, flag, lines):
    """(12-14 gap G1, as X) The ride waits at each end of its route: talk to it to climb on. Gone while you ride it."""
    for x, y in spots:
        _add_person(m, x, y, {"text": name, "action": "EVENT", "_look": look, "condition": ["not:" + flag],
                              "event": {"lines": list(lines), "flag_values": {flag: True}}})


def _b15r_dismount(m, flag, lines):
    """Off the ride as you go into the next place (its gate, its cave): the ride stays behind on its route."""
    m["scenes"] = list(m.get("scenes") or []) + [{"trigger": "enter", "every": True, "condition": [flag], "cast": [],
                                                  "call": list(lines), "then": "event:xy_ride_off"}]


def _b15r_person(m, text, fn):
    m["people"] = [fn(o) if isinstance(o, dict) and o.get("text") == text else o for o in m["people"]]


def _b15r_unperson(m, text):
    """(12-01, the encyclopedia: the enter scene mounts you every time, so the old standing ride Pokemon could never show)
    Its person and its N tile out of the map (people go with the art's N tiles in reading order)."""
    ns = [(x, y) for y, r in enumerate(m["art"]) for x, c in enumerate(r) if c == "N"]
    i = next(i for i, o in enumerate(m["people"]) if isinstance(o, dict) and o.get("text") == text)
    x, y = ns[i]
    m["art"][y] = m["art"][y][:x] + "." + m["art"][y][x + 1:]
    del m["people"][i]


# ---------------------------------------------------------------------------------------- 1. Route 9's Rhyhorn
# X: "much of the terrain is very rough and can only be traversed on Rhyhorn-back. Big boulders block various parts of the
# route, but they can be easily smashed apart by Rhyhorn" - you climb on at the route's start and ride to Glittering Cave.
# Here: X's rough ground (kind 0x25, and its rocky rims 0x20 / 0x31) is barred till you ride; the Rhyhorn kneels for you
# as you come onto the route (from the gate or the cave), and you get off going into the gate or the cave. X's ten rocks
# (model 8205) are cracked rocks Rhyhorn smashes. 12-14 gap G1: you talk to the Rhyhorn to climb on, as X - one waits
# by the gate's strip, one by the cave mouth. Not X-exact: X lets you get off on plain ground anywhere. (You're drawn
# seated on it: src/world/rides.py, region/systems 12-02.)
_R9 = ROUTE_9
_R9["barred"] = list(_R9.get("barred") or []) + [{
    "tiles": [[x, y] for x, y in _RIDES["route9_rough"] if _R9["art"][y][x] == "."], "look": "unseen",
    "until": {"flag_condition": "xy_ride_rhyhorn"},
    "lines": ["The ground here is far too rough to cross on foot. Only a Rhyhorn could carry you over it."]}]
_R9["slopes"] = ["%d,%d" % (x, y) for x, y in _RIDES["route9_rims"] if _R9["art"][y][x] == "."]   # (X's rims: the slopes
#  down off the gate's strip and up to the cave mouth - the live walk's level edges let you ride over them)
_b15r_rocks(_R9, 267, 8205)
_R9["smash_words"] = ["Rhyhorn charged the rock and smashed it to pieces!"]
_b15r_unperson(_R9, "Rhyhorn")
_b15r_mount(_R9, [(13, 16), (84, 6)], "Rhyhorn", "mon:111", "xy_ride_rhyhorn", [
    "Rhyhorn: Groooh! (A Rhyhorn kneels down for you.)", "{player_name} climbed onto Rhyhorn's back!"])
for _m in (GATE_AMBRETTE, GLITTERING):
    _b15r_dismount(_m, "xy_ride_rhyhorn", ["{player_name} hopped down from Rhyhorn's back."])

# ---------------------------------------------------------------------------------------- 4. Route 17's Mamoswine
# X: "Due to constant snowstorms and heavy snowfall, humans have no hope of traversing this road on foot"; once Frost Cavern
# is calm, Mamoswine "is happy to help you navigate through the deep snow. Like the Rhyhorn on Route 9, this Pokemon can
# easily clear out any wayward boulders". Here: X's deep snow (its rough patch, kind 0x25 / 0x05) is barred till you
# ride; Mamoswine kneels as you come on (Dendemille's east gate opens only after Frost Cavern), you get off at either
# gate, and X's ten snow-covered rocks (model 8245) are cracked rocks it smashes.
_R17 = ROUTE_17
_R17["barred"] = list(_R17.get("barred") or []) + [{
    "tiles": [[x, y] for x, y in _R17["wild_patches"]["rough"] if _R17["art"][y][x] == "."], "look": "unseen",
    "until": {"flag_condition": "xy_ride_mamoswine"},
    "lines": ["The snow is far too deep to wade through on foot. Only a Mamoswine could plow through it."]}]
_b15r_rocks(_R17, 278, 8245)
_R17["smash_words"] = ["Mamoswine plowed into the snow-covered rock and smashed it!"]
_b15r_unperson(_R17, "Mamoswine")
_b15r_mount(_R17, [(66, 54), tuple(_near_open(_R17, 143, 94))], "Mamoswine", "mon:473", "xy_ride_mamoswine", [
    "Mamoswine: Swiii! (Mamoswine lowers its head for you.)", "{player_name} climbed onto Mamoswine's back!"])   # (G1: talk to
#  it, as X - by the Dendemille side where its Trainer waits, and by the Anistar gate)
for _m in (DENDEMILLE_GATE_EAST, ANISTAR_GATE_WEST):
    _b15r_dismount(_m, "xy_ride_mamoswine", ["{player_name} hopped down from Mamoswine's back."])

# ---------------------------------------------------------------------------------------- 2. Route 12's Skiddo
# X: "There are several Skiddo roaming the pen outside. Approach one and hop on its back to ride around. Skiddo can leap up
# small ledges, which lets you reach the Shiny Stone to the northeast and Whipped Dream to the south" - and the ranch hand:
# you can't pick things up while riding. Here: talk to an awake Skiddo to ride it (talk to one again to get off); while you
# ride, the route's ledges are level ground both ways (the map's "ride_ledges"); a Poke Ball while riding: you get off
# first. Coming back onto the route you're on foot (the Skiddo stay at the ranch).
_R12 = ROUTE_12
_R12["ride_ledges"] = [{"flag": "xy_ride_skiddo",
                        "tiles": [[x, y] for y, r in enumerate(_R12["art"]) for x, c in enumerate(r) if c in "()_"]}]


def _b15r_skiddo(o):
    if "Baa" not in str(o["event"].get("lines")) and "Meeeh" not in str(o["event"].get("lines")):
        return o   # (the sleeping ones stay asleep)
    return [dict(o, condition=["not:xy_ride_skiddo"], event={
                "lines": ["Skiddo: Baaah! (It lets you climb onto its back.)",
                          "{player_name} is riding Skiddo! It can leap up the little ledges."],
                "flag_values": {"xy_ride_skiddo": True}}),
            dict(o, condition=["xy_ride_skiddo"], event={"lines": ["{player_name} hopped down off Skiddo."],
                                                       "unset_flags": ["xy_ride_skiddo"]})]


_b15r_person(_R12, "Skiddo", _b15r_skiddo)
_R12["people"] = [[dict(o, condition=["xy_ride_skiddo"], event={
                       "lines": ["You can't pick things up while riding Skiddo.", "{player_name} hopped down off Skiddo first."],
                       "unset_flags": ["xy_ride_skiddo"]}), o]
                  if isinstance(o, dict) and str(o.get("text", "")).startswith("Poke Ball") and (o.get("event") or {}).get("gift_item")
                  else o for o in _R12["people"]]
_R12["scenes"] = list(_R12.get("scenes") or []) + [{"trigger": "enter", "every": True, "condition": ["xy_ride_skiddo"],
                                                    "cast": [], "call": ["(Your Skiddo trotted back to the ranch.)"],
                                                    "then": "event:xy_ride_off"}]

# ---------------------------------------------------------------------------------------- 3. The Gogoat Shuttle
# X: "Gogoat Shuttle is a service where the player can travel between many stops around Lumiose City for a flat fee of $200
# ... around North Boulevard or South Boulevard ... cannot cross between boulevards" (Bulbapedia, Lumiose City). X runs it
# in Lumiose, not Coumarine (Coumarine's way between the bay and Hillcrest is the monorail, built in batch 6), so it is
# built where X has it: a Gogoat waits at each stop (X's stops, east to west, where a door names them; the two avenue
# stops have no door and are left out), and takes you to any other stop on its boulevard for $200 (X goes stop by stop,
# east or west - 12-14 gap G1: here too, the next stop east or the next stop west). After the blackout, as the cabs.
_SHUTTLE = {"south": [("South Blvd. East Stop", LUMIOSE_SOUTH, 63, 83), ("Route 4 Gate Stop", LUMIOSE_SOUTH, 63, 70),
                      ("Video Studio Stop", LUMIOSE_SOUTH, 63, 107), ("Cafe Soleil Stop", LUMIOSE_SOUTH_W, 64, 125),
                      ("South Blvd. West Stop", LUMIOSE_SOUTH_W, 64, 71)],
            "north": [("North Blvd. East Stop", LUMIOSE_NORTH_E, 66, 76), ("Route 16 Gate Stop", LUMIOSE_NORTH_E, 66, 74),
                      ("Richissime Stop", LUMIOSE_NORTH_E, 66, 135), ("Route 14 Gate Stop", LUMIOSE_NORTH, 65, 73),
                      ("North Blvd. West Stop", LUMIOSE_NORTH, 65, 72)]}
for _blvd, _stops in _SHUTTLE.items():
    _at = [[label, LUMI[z]] + _door_spot(m, z, rz) for label, m, z, rz in _stops]
    for _k, (_label, _m, _z, _rz) in enumerate(_stops):
        _x, _y = _door_spot(_m, _z, _rz)
        _x, _y = _near_open(_m, _x - 2, _y + 1)
        _next = ([["East to " + _at[_k - 1][0]] + _at[_k - 1][1:]] if _k > 0 else []) + \
                ([["West to " + _at[_k + 1][0]] + _at[_k + 1][1:]] if _k + 1 < len(_at) else [])
        _add_person(_m, _x, _y, {"text": "Gogoat Shuttle", "action": "EVENT", "_look": "mon:673", "condition": [POWER],
                                 "event": {"world": "kalos_story", "flat": 200, "cab": _next,
                                           "lines": ["Gogoat Shuttle: %s. The Gogoat runs stop by stop along the boulevard - "
                                                     "$200 to the next stop east or west!" % _label]}})


# ---------------------------------------------------------------------------------------- 5. Route 5's grind rails
# X: "a skate park with grind rails leading out either side to areas exited using a ledge ... A long grind rail on the top
# of the hill allows the player to get a shortcut back down" - with Roller Skates on, skating onto a rail's end grinds you
# along it. X's five rails (tag 0x8c rail tiles, 0x8b ends: xrides.py) are rides here: step on a rail's end with Roller
# Skates and you're carried along it, over the gap, and off past its far end (both ways where X has an end at each side;
# the hill's long rail and the northwest one only from their end, as their far tips drop onto open ground).
def _b15r_steps(pts):
    """A path a tile at a time (X's rails bend diagonally: each diagonal step goes round its corner)."""
    out = [tuple(pts[0])]
    for p in pts[1:]:
        p = tuple(p)
        if abs(p[0] - out[-1][0]) + abs(p[1] - out[-1][1]) == 2:
            out.append((p[0], out[-1][1]))
        out.append(p)
    return out


def _b15r_beyond(t, frm):
    """The tile past t, coming to it from frm."""
    return (2 * t[0] - frm[0], 2 * t[1] - frm[1])


_SKATES = "world:kalos_story:item:ROLLER_SKATES"
_GRIND = {"rail": True, "lift": 0.05, "pace": 3}   # (G7b: in 3D, along the rail's own top - src/world/scene_glide.py)
_R5 = ROUTE_5
for _rail in _RIDES["route5_rails"]:
    _path, _ends = [tuple(t) for t in _rail["path"]], [tuple(t) for t in _rail["ends"]]
    _a = next(e for e in _ends if abs(e[0] - _path[0][0]) + abs(e[1] - _path[0][1]) == 1)
    _b = next((e for e in _ends if e != _a), None)
    _rides = [(_a, _path + ([_b] if _b else []), _b15r_beyond(_b, _path[-1]) if _b else _b15r_beyond(_path[-1], _path[-2]))]
    if _b:
        _rides.append((_b, _path[::-1] + [_a], _b15r_beyond(_a, _path[0])))
    for _on, _via, _off in _rides:
        assert _R5["art"][_off[1]][_off[0]] in '."', ("Route 5 rail lands on", _off)
        _R5["scenes"].append({"trigger": {"zone": [_on[0], _on[1], _on[0], _on[1]]}, "every": True, "condition": [_SKATES],
                              "cast": [{"you": [list(t) for t in _b15r_steps([_on] + _via + [_off])[1:]], "glide": _GRIND}]})

# ---------------------------------------------------------------------------------------- 6. The Lost Hotel's flip
# X (walkthrough part 9): "Head to the northwest corner, and a Punk Guy stops you. Impress him with your Roller Skate
# tricks; if you've learned the Backflip and the 360, he will let you continue north to meet 'the boss'", the Twirling
# Whirlwind, who teaches the cosmic flip. Here the Punk Guy (X's 1, at 4,11) holds the only way north (5-6,11) till you
# know both tricks (Lumiose's skaters teach them: xy_trick_backflip, xy_trick_360).
_LH = LOST_HOTEL
_LH["barred"] = list(_LH.get("barred") or []) + [{
    "tiles": [[5, 11], [6, 11]], "look": "unseen", "until": {"condition": ["xy_trick_backflip", "xy_trick_360"]},
    "lines": ["Punk Guy: Whoa, hold up! Nobody sees the boss without some style. Show me a backflip and a 360 first!"]}]
_b15r_person(_LH, "Punk Guy", lambda o: [
    _say("Punk Guy", "Punk Guy: Nobody gets past me to the boss unless they can skate. Backflip, 360 - got 'em? Didn't think so.",
         condition=[{"any": ["not:xy_trick_backflip", "not:xy_trick_360"]}]),
    dict(o, condition=["xy_trick_backflip", "xy_trick_360"])])

# ---------------------------------------------------------------------------------------- 7. The Poke Ball Factory's belts
# X: "two conveyor belts run through the building, allowing the player to move around. The direction of the conveyor
# belts can be temporarily reversed from a computer at the southwest corner" (Bulbapedia); X's belt triggers (script 6)
# run up the hall's lane at 15,20-16, west along row 16, and over the stairwell on row 3 (9,3 to 17,3). Here two belts
# (the map's "belts", src/states/overworld/dungeon.py): the first carries you from the entry hall north and west to 10,16,
# the second east over the stairwell from the northwest walkway to 14,3 (X's belt model spans the gap at 13,3: opened).
# The computer at 4,22 turns both round; coming back onto the floor they run their own way again ("temporarily").
# 12-14 gap G1: X's belt at 9,15 / 9,11 too - a third belt carrying you north up the west passage from 10,16's landing
# (checked: the switch, the stairs, the president's door and every ball stay reachable). Still not X-exact: X's 27,18
# trigger stands in the east hall's only way in - a belt there would leave it one-way into a dead end on our one floor
# (X's two floors are one here).
_FF = POKEBALL_FACTORY["rooms"]["floor"]
_b15_set(_FF, [(13, 3)], ".")
_FF["belts"] = [{"flag": "xy_factory_belts", "path": [[15, y] for y in range(20, 15, -1)] + [[x, 16] for x in range(14, 9, -1)]},
                {"flag": "xy_factory_belts", "path": [[x, 3] for x in range(9, 15)]},
                {"flag": "xy_factory_belts", "path": [[9, y] for y in range(15, 10, -1)]}]
_FF["sign_events"] = {"4,22": {"text": "Conveyor switch", "action": "EVENT", "event": {
    "world": "kalos_story", "toggle": "xy_factory_belts",
    "lines": ["{player_name} pressed the conveyor switch.", "Ka-chunk! The conveyor belts are running the other way!"]}}}
_FF["scenes"] = list(_FF.get("scenes") or []) + [{"trigger": "enter", "every": True, "condition": ["xy_factory_belts"], "cast": [],
                                                  "call": ["(The conveyor belts are back to running their usual way.)"],
                                                  "then": "event:xy_factory_belts_reset"}]

# ======================================================================== batch 15: Systems (helper's line)
# Friseur Furfrou (Jordan 12-01: "Import + salon as X"): the Stylist trims your Furfrou - kalos_story "groom" (X's $500,
# its trims opening with style, five days); the nine trims' sprites from Everlasting X Devastating Y (FORM_MAP 6006-6014).
for _o in MAPS["LUMIOSE_PLAZAS_SOUTH"]["rooms"]["friseur"]["people"]:
    for _c in (_o if isinstance(_o, list) else [_o]):
        if isinstance(_c, dict) and str(_c.get("text", "")).strip() == "Stylist":
            _c["event"] = {"world": "kalos_story", "groom": True}


# The Friend Safari (Jordan 12-01: "A few zones a day"): X's lobby (zone 355) behind Kiloude's door, its receptionist
# opening one of today's three friends' Safaris (kalos_story "safari", src/world/friend_safari.py), and X's field (zone 354)
# cut to its meadow - the rest of X's zone is filler - with its way out back to Kiloude.
OUTSIDE[355] = 233   # (the lobby's door out to Kiloude, as its other rooms)
_add_room(KILOUDE, 355, (55, 18), "safari", room(355, {0: {"text": "Receptionist", "action": "EVENT",
                                                         "event": {"world": "kalos_story", "safari": True}}}, {}))
FRIEND_SAFARI = route(354, {}, {}, exits={"v": ("KILOUDE_CITY", [(19, 26), (20, 26), (21, 26)])})
FRIEND_SAFARI["art"] = ["".join(c if 14 <= x <= 26 and 13 <= y <= 26 else "c" for x, c in enumerate(r))
                        for y, r in enumerate(FRIEND_SAFARI["art"])]
_land = _near_open(KILOUDE, 55, 19)
FRIEND_SAFARI["edge_to"] = {"%d,26" % x: list(_land) for x in (19, 20, 21)}
MAPS["FRIEND_SAFARI"] = FRIEND_SAFARI


# Ribbons (X): the hotels' Tourist on her day (the second guest room upstairs), the Fan Club's Effort Ribbon, Shalour's
# Footprint Ribbon - kalos_story "ribbon".
_DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
for _town, _days in ((AMBRETTE, [0]), (CAMPHRIER, [1]), (GEOSENGE, [2]), (COUMARINE, [3, 6]), (COURIWAY, [4]), (CYLLAGE, [5])):
    _rm = _town["rooms"]["hotel_2f"]
    for _i, _d in enumerate(_days):
        _add_person(_rm, *_near_open(_rm, 13 + _i, 10), {"text": "Tourist", "action": "EVENT", "_look": "sheet:kx_woman.png",
                                                         "condition": ["world:kalos_story:weekday:%d" % _d],
                                                         "event": {"world": "kalos_story", "ribbon": _d,
                                                                   "lines": ["Tourist: Every %s I stay in this very room." % _DAYS[_d]]}})
_FC = LAVERRE["rooms"]["fan_club"]
_add_person(_FC, *_near_open(_FC, 6, 5), {"text": "Fan Club member", "action": "EVENT", "_look": "sheet:kx_pokefan_f.png",
                                          "event": {"world": "kalos_story", "ribbon": "effort",
                                                    "lines": ["A Pokemon that's trained as hard as it possibly can is something special."]}})
_SH = SHALOUR["rooms"]["house_far"]
_add_person(_SH, *_near_open(_SH, 5, 5), {"text": "Old man", "action": "EVENT", "_look": "sheet:kx_gentleman.png",
                                          "event": {"world": "kalos_story", "ribbon": "footprint", "lines": []}})


# The IV Judge (X: Kiloude's Pokemon Center): your first Pokemon's potential, from its IVs - the game's own "judge" event
# (ORAS's words, as X's).
for _o in KILOUDE["rooms"]["center"]["people"]:
    for _c in (_o if isinstance(_o, list) else [_o]):
        if isinstance(_c, dict) and _c.get("text") == "The Judge":
            _c["event"] = dict(_c["event"], judge=True)


# The Mountain Dex reward (X: Dendemille's Monsieur, a Shell Bell once you've seen 70 of the Mountain Kalos Pokedex).
_DX = DENDEMILLE["rooms"]["house_dex"]
for _i, _o in enumerate(_DX["people"]):
    if isinstance(_o, dict) and _o.get("text") == "Monsieur":
        _DX["people"][_i] = [_gift("Monsieur", ["Hoo ha! %d Pokemon of the Mountain Kalos Pokedex seen! A true mountaineer." % 70,
                                                "Take this Shell Bell - may it ring on every peak."],
                                   "SHELL_BELL", "xy_shell_bell", ["A Shell Bell heals its holder a little with every hit it lands."],
                                   condition=["world:kalos_story:mountain_seen:70"], _look=_o.get("_look")), _o]


# The Mega Ring's power-up (X; Jordan 12-01: "Power-up, any time"): after the League Sycamore waits by Anistar's sundial
# and powers up your Mega Ring - only then do the eight post-game Mega Stones glint (at any hour; X: 8-9 PM).
_SD = ANISTAR["rooms"]["sundial"]
_add_person(_SD, *_near_open(_SD, 8, 6), {"text": "Professor Sycamore", "action": "EVENT", "_look": "sheet:kx_sycamore.png",
                                          "condition": [CHAMPION],
                                          "event": {"lines": ["Sycamore: The sundial... It's said it was made from the same light that made the first Mega Stones.",
                                                              "Hold up your Mega Ring - there! Feel that? It's resonating with the sundial.",
                                                              "Your Mega Ring is powered up! Now it can sense Mega Stones that were hidden from it.",
                                                              "Look for something sparkling around Kalos - Mega Stones, waiting for you."],
                                                    "flag": "xy_mega_ring_power",
                                                    "done": ["Sycamore: Your Mega Ring will lead you to Mega Stones all over Kalos. Bon voyage!"]}})


def _ring_glints(o):
    if isinstance(o, list):
        for v in o:
            _ring_glints(v)
    elif isinstance(o, dict):
        if o.get("text") == "Something sparkling" and "beat_kalos_champion" in (o.get("condition") or []):
            o["condition"] = ["xy_mega_ring_power" if c == "beat_kalos_champion" else c for c in o["condition"]]
        for v in o.values():
            if isinstance(v, (dict, list)):
                _ring_glints(v)


_ring_glints(MAPS)
# Coumarine's unattended Berry stall (X): one Berry a day - Cheri, Chesto, Pecha, Rawst or Aspear.
_si = next(i for i, l in enumerate(COUMARINE["signs"]) if "one Berry here a day" in str(l))   # (signs in their tiles' reading order)
_sg = [(y, x) for y, r in enumerate(COUMARINE["art"]) for x, c in enumerate(r) if c == "!"][_si]
_add_person(COUMARINE, *_near_open(COUMARINE, _sg[1] + 1, _sg[0]), {"text": "Berry on the table", "action": "EVENT", "no_tag": True,
                                                                     "_look": "sheet:b2_item_ball.png",
                                                                     "event": {"lines": ["There's a Berry on the stall's table."],
                                                                               "daily_gift": {"key": "xy_berry_stall",
                                                                                              "items": ["CHERI_BERRY", "CHESTO_BERRY", "PECHA_BERRY", "RAWST_BERRY", "ASPEAR_BERRY"],
                                                                                              "wait": ["The table is empty. The sign says one Berry a day."]}}})


# The Battle Test (X): after the League the Battle Institute's receptionist runs it - kalos_story "battle_test",
# src/world/battle_test.py (five Maison battles at Lv. 50, X's scoring, rank, BP and an item).
_BI = LUMIOSE_NORTH_E["rooms"]["institute"]
for _i, _o in enumerate(_BI["people"]):
    if isinstance(_o, dict) and _o.get("text") == "Receptionist":
        _BI["people"][_i] = [dict(_o, condition=[CHAMPION], event={"world": "kalos_story", "battle_test": True}),
                             dict(_o, condition=["not:" + CHAMPION])]   # (12-01, the encyclopedia: she talks before the League)


# Berry planting and blending (Jordan 12-01: "Planting + blending"; src/world/berry_farm.py): Route 7's Berry fields are
# six rows of six plots on X's own beds (the six bed runs of the walked half, six plots each), each looking as far
# as it has grown (conditions plot:<n>:<stage>), the composter by the gate, and the Juice Shoppe's Berry blender.
_BF = ROUTE_7["rooms"]["berry_fields"]
_BEDS = [(9, 5), (9, 21), (13, 5), (13, 21), (17, 5), (17, 21)]
_LOOKS = [("ripe", "sheet:obj_berry_ripe.png"), ("growing", "sheet:obj_berry_plant.png"), ("sprout", "sheet:obj_berry_sprout.png")]
for _r in range(6):
    for _c in range(6):
        _y, _x0 = _BEDS[_r]
        _n = _r * 6 + _c
        _ev = {"world": "kalos_story", "plot": _n}
        _add_person(_BF, _x0 + 1 + 2 * _c, _y,
                    [{"text": "Berry plot", "action": "EVENT", "no_tag": True, "_look": _lk,
                      "condition": ["world:kalos_story:plot:%d:%s" % (_n, _st)], "event": _ev} for _st, _lk in _LOOKS]
                    + [{"text": "Berry plot", "action": "EVENT", "no_tag": True, "_look": "unseen", "event": _ev}])
_add_person(_BF, *_near_open(_BF, 30, 21), {"text": "Composter", "action": "EVENT", "_look": "sheet:obj_trash_can.png",
                                            "event": {"world": "kalos_story", "composter": True}})
for _o in _PLAZA_ROOMS["juice"]["people"]:
    for _c in (_o if isinstance(_o, list) else [_o]):
        if isinstance(_c, dict) and _c.get("text") == "Berry blender":
            _c["event"] = {"world": "kalos_story", "blend": True}


# Shalour's Mega Evolution Guru is Gurkinn, Korrina's grandfather (12-01, Jordan's sheet: sources/kalos "use for gurkinn",
# his brows made blonde - dev/builders/kalos_people.py): his own look, not X's shared gentleman model.
def _gurkinn(o):
    if isinstance(o, list):
        for v in o:
            _gurkinn(v)
    elif isinstance(o, dict):
        if str(o.get("text", "")).strip() == "Guru" and ("action" in o):
            o["_look"] = "sheet:kx_gurkinn.png"
        for v in list(o.values()):
            if isinstance(v, (dict, list)):
                _gurkinn(v)


_gurkinn(MAPS["SHALOUR_CITY"])


# Pokemon in their own forms on the map and in their fights' intros (Jordan 12-01): each Rogue Mega as its Mega (the
# follower packs' <species>_mega sheets; looks and "ow:" sprites by the form's id in FORM_MAP - Hoenn's Megas, Kalos's
# Mega Hawlucha), Zygarde's test at Hotel Z as the 10% Forme and on the roof as the Complete Forme (Jordan's sheet), AZ's
# Floette and Ange's fight as the Eternal Flower (Gen 9 pack: no Mega Floette walking art). No Mega sheet - Froslass,
# Barbaracle - stays its plain look.
def _form_ids():
    here = os.path.dirname(os.path.abspath(__file__))
    assets = os.path.normpath(os.path.join(here, "..", "..", "..", "assets"))
    fm = {}
    data = os.path.join(assets, "data") if os.path.isdir(os.path.join(assets, "data")) else assets   # (12-09 layout: assets/data)
    for f in sorted(os.listdir(data)):
        if f.endswith("area_data.json"):
            fm.update(json.load(open(os.path.join(data, f), encoding="utf-8")).get("FORM_MAP") or {})
    sheets = set(os.listdir(os.path.join(assets, "graphics", "dungeon", "followers")))
    out = {}
    for k, v in fm.items():
        if isinstance(v, dict) and "%s_%s.png" % (v.get("id"), v.get("form")) in sheets:
            out.setdefault((int(v["id"]), str(v["form"])), int(k))
    return out


_FORM_ID = _form_ids()


def _rogue_megas(o):
    if isinstance(o, list):
        for v in o:
            _rogue_megas(v)
    elif isinstance(o, dict):
        b = o.get("battle") if isinstance(o.get("battle"), dict) else None
        if b and str(b.get("sprite", "")).startswith("ow:") and b.get("mega") and str(b.get("name", "")).startswith("Rogue Mega"):
            pid = int(str(b["sprite"])[3:])
            if (pid, "mega") in _FORM_ID:
                b["sprite"] = "ow:%d" % _FORM_ID[(pid, "mega")]
        if str(o.get("text", "")).startswith("Rogue Mega") and str(o.get("_look", "")).startswith("mon:"):
            pid = int(str(o["_look"])[4:])
            if (pid, "mega") in _FORM_ID:
                o["_look"] = "mon:%d" % _FORM_ID[(pid, "mega")]
        for v in list(o.values()):
            if isinstance(v, (dict, list)):
                _rogue_megas(v)


def _set_form_look(o, text, needs, look, sprite=None):
    """Everyone named `text` (whose condition or event mentions `needs`, if given): this look, and their fight this sprite."""
    if isinstance(o, list):
        for v in o:
            _set_form_look(v, text, needs, look, sprite)
    elif isinstance(o, dict):
        if str(o.get("text", "")).strip() == text and (needs is None or needs in json.dumps([o.get("condition"), o.get("event")])):
            if str(o.get("_look", "")).startswith("mon:"):
                o["_look"] = look
            b = o["event"].get("battle") if isinstance(o.get("event"), dict) else None
            if sprite and isinstance(b, dict):
                b["sprite"] = sprite
        for v in list(o.values()):
            if isinstance(v, (dict, list)):
                _set_form_look(v, text, needs, look, sprite)


for _k in ("LUMIOSE_CITY", "LUMIOSE_SOUTH_WEST", "LUMIOSE_NORTH", "LUMIOSE_NORTH_EAST", "LUMIOSE_PLAZAS",
           "LUMIOSE_PLAZAS_SOUTH", "LUMIOSE_CENTRICO", "LYSANDRE_LABS"):
    _rogue_megas(MAPS[_k])
_set_form_look(MAPS["LUMIOSE_PLAZAS"], "Zygarde", '"za_mm10"', "mon:6001", "ow:6001")    # (the test: the 10% Forme)
_set_form_look(MAPS["LUMIOSE_CITY"], "Black Pokemon", None, "mon:6001")                 # (by Le Nah: the 10% Forme, not yet named)
_set_form_look(MAPS["LUMIOSE_CENTRICO"], "Zygarde", "za_mm42_rise", "mon:6001")          # (the roof: the 10% Forme, growing in battle - G3)
_set_form_look(MAPS["LUMIOSE_PLAZAS"], "Floette", None, "mon:6003")                      # (AZ's: the Eternal Flower)
_set_form_look(MAPS["LUMIOSE_CENTRICO"], "Ange Floette", None, "mon:6003", "ow:6003")


# ======================================================================== Lumiose City, its own region (12-01)
# Jordan via the hub: Lumiose City on the start screen begins Legends Z-A; Kalos no longer leads into it. The Z-A region
# (REGION_START LUMIOSE, "shares_areas") plays on these same walked Lumiose maps while flag lumiose_active is set: every
# Z-A option and scene (any za_ flag it waits for) also needs ZA_GO, so a Kalos game never shows Z-A's cast whatever was
# played before, and the city's ways out (its gates, the routes) are shut while Z-A is being played.
ZA_AREAS = ["LUMIOSE_CITY", "LUMIOSE_SOUTH_WEST", "LUMIOSE_NORTH", "LUMIOSE_NORTH_EAST", "LUMIOSE_PLAZAS",
            "LUMIOSE_PLAZAS_SOUTH", "LUMIOSE_CENTRICO", "LYSANDRE_LABS"]


def _za_gated(conds):
    return any(isinstance(c, str) and c.startswith("za_") for c in conds or [])


def _x_story(o):
    """Kalos's own story on these maps (a scene, or someone whose talk sets a flag, gives, or battles): not in Z-A mode -
    the save's flags are shared, and a Lumiose City player mustn't use up X's."""
    ev = o.get("event") if isinstance(o.get("event"), dict) else {}
    return ("trigger" in o) or bool(ev.get("flag") or ev.get("battle") or ev.get("gift_item") or ev.get("gift_pokemon")
                                    or ev.get("world") or ev.get("scene"))


def _za_tie(o):
    if isinstance(o, list):
        for v in o:
            _za_tie(v)
    elif isinstance(o, dict):
        c = o.get("condition")
        is_opt = "action" in o or "trigger" in o
        if isinstance(c, list) and _za_gated(c) and ZA_GO not in c:
            o["condition"] = [ZA_GO] + c
        elif is_opt and _x_story(o) and not _za_gated(c or []) and ZA_GO not in (c or []) and "not:" + ZA_GO not in (c or []):
            o["condition"] = list(c or []) + ["not:" + ZA_GO]
        for v in list(o.values()):
            if isinstance(v, (dict, list)):
                _za_tie(v)


for _k in ZA_AREAS:
    _za_tie(MAPS[_k])
    _m = MAPS[_k]
    _out = {ch for ch, t in (_m.get("exits") or {}).items() if t not in ZA_AREAS and not str(t).startswith(("ROOM:", "OUT:", "WARP:"))
            and t not in ("BOSS",)}
    _tiles = [[x, y] for y, r in enumerate(_m["art"]) for x, c in enumerate(r) if c in _out]
    if _tiles:
        _m.setdefault("barred", []).append({"tiles": _tiles, "look": "unseen", "until": {"flag_condition": "not lumiose_active"},
                                            "lines": ["The city's gates are closed while Lumiose's redevelopment goes on."]})


# (Last, once every map is in MAPS - open tiles over gaps in X's scene - the plaza grid's few strays, Prism Tower's square crops round its round floors:
#  live3d's covers() would drop you through them. Listed by the game's own Scene.holes(), kalos_holes.json.)
for _k, _tiles in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "kalos_holes.json"),
                                 encoding="utf-8"))["holes"].items():
    _area, _, _room = _k.partition(":")
    _m = MAPS[_area] if not _room else MAPS[_area]["rooms"][_room]
    _rows = [list(r) for r in _m["art"]]
    for _x, _y in _tiles:
        if _rows[_y][_x] in '."':
            _rows[_y][_x] = "c"
    _m["art"] = ["".join(r) for r in _rows]


# ----------------------------------------------------------------------- Hyperspace Lumiose, walked (Jordan 12-01)
# (questions/KALOS.md: a walkable hub room) Hyperspace Lumiose (dev/builders/build_hyperspace.py; Z-A's Mega Dimension as
# our dungeons) is a room of its own now: X's Battle Institute floor (zone 110, borrowed as Z-A's buildings borrow X's),
# entered by a portal on South Boulevard West once you hold the Voltage Badge. Inside: Ansha's Donut Shop, the guide, five
# rift portals (each opens for the donut of its taste and stars: kalos_story "rift") and the portal home. The rifts are
# hyperspace.py's dungeons as before; each sends you back here.
RIFTS = ["HYPERSPACE_VERDANT", "HYPERSPACE_EMBER", "HYPERSPACE_TIDAL", "HYPERSPACE_FROST", "HYPERSPACE_VOLT"]
_HS_STREET = LUMIOSE_SOUTH_W
_hx, _hy = _door_spot(_HS_STREET, 64, 125)   # (by Cafe Soleil - not the station, where EX3's portal opens)
_hx, _hy = _near_open(_HS_STREET, _hx + 5, _hy + 1)
# (12-15: a Lumiose City game has no Voltage Badge - Hoopa's ring hangs there once you've been in, Hyperspace Mission 0:
#  without it the Mega Dimension's survey could earn no points)
_add_person(_HS_STREET, _hx, _hy, [{"text": "Hyperspace portal", "action": "EVENT", "_look": "sheet:hs_ring_gold.png",
                                    "condition": _cond,
                                    "event": {"lines": ["(A ring of light hangs in the air. Through it: Lumiose, twisted and glowing...)",
                                                        "(You step through!)"], "travel": "HYPERSPACE_LUMIOSE"}}
                                   for _cond in (["has_voltage_badge"], [ZA_GO, "zmd_hm0"])])
_hs_back = _near_open(_HS_STREET, _hx, _hy + 1)
HYPERSPACE = room(110, {}, {})
HYPERSPACE["exits"] = {}
HYPERSPACE["art"] = [r.replace("v", "c") for r in HYPERSPACE["art"]]
for _i, (_k, _x) in enumerate(zip(RIFTS, (2, 4, 6, 8, 10))):
    _add_person(HYPERSPACE, _x, 2, {"text": "Rift %d" % (_i + 1), "action": "EVENT", "no_tag": True,   # (a ring in its donut's colour)
                                    "_look": "sheet:hs_ring_%s.png" % ("sweet", "spicy", "sour", "dry", "bitter")[_i],
                                    "event": {"world": "kalos_story", "rift": _k}})
_add_person(HYPERSPACE, 2, 6, {"text": "Ansha", "action": "DONUT", "color": "GOLD", "_look": "sheet:kx_rising_star_f.png"})
_add_person(HYPERSPACE, 10, 6, {"text": "Hyperspace guide", "action": "NPC", "target": "hyperspace_guide", "_look": "sheet:kx_scientist_f.png"})
_add_person(HYPERSPACE, 6, 12, {"text": "Portal to Lumiose", "action": "EVENT", "_look": "sheet:hs_ring_gold.png",
                                "event": {"lines": ["(You step back through the ring of light...)"], "travel": "LUMIOSE_SOUTH_WEST",
                                          "land": [None] + list(_hs_back)}})
HYPERSPACE["rooms"] = {}   # (a place of one room, as X's gates are: walked as a town)
# (Jordan 12-01: the iridescence belongs inside the rifts - hyperspace.py - not on the hub; a map can still ask for it: "sheen")
HYPERSPACE["landings"] = [[6, 7]]   # (no road out: you arrive by a portal, from Lumiose or back from a rift)
MAPS["HYPERSPACE_LUMIOSE"] = HYPERSPACE

# ------------------------------------------------------- Hyperspace Lumiose: the whole city, twisted (Jordan 12-01)
# ("For hyperspace, use real lumiose assets, its alleys and streets. Dont draw it" ... "I want the player to have plenty of
#  space to explore since ZA hyperspace is so large ... keep 1 map but throw different things in it") One Hyperspace
# Lumiose for every rift: a copy of each of the seven walked Lumiose districts - X's own scenes, streets and alleys - joined
# as the real city is (each copy's ways into the others kept, its ways out of town walled), emptied of people, doors, rooms
# and signs, with a portal home in the middle of its biggest stretch of street. The rift you enter by is only a theme
# (kalos_area_data's HYPERSPACE_THEMES: the sheen's tint, Pokemon, trainers, holes, props); hyperspace.py lays it over the
# city as you walk, and the goal is the rift core it hides somewhere far off (kanto_handoff/kalos_check/khyperspace_city.py).
CITY = {"LUMIOSE_CITY": "HYPERSPACE_LUMIOSE_CITY", "LUMIOSE_SOUTH_WEST": "HYPERSPACE_LUMIOSE_SOUTH_WEST",
        "LUMIOSE_NORTH": "HYPERSPACE_LUMIOSE_NORTH", "LUMIOSE_NORTH_EAST": "HYPERSPACE_LUMIOSE_NORTH_EAST",
        "LUMIOSE_PLAZAS": "HYPERSPACE_LUMIOSE_PLAZAS", "LUMIOSE_PLAZAS_SOUTH": "HYPERSPACE_LUMIOSE_PLAZAS_SOUTH",
        "LUMIOSE_CENTRICO": "HYPERSPACE_LUMIOSE_CENTRICO"}


def _city_copy(src):
    import copy as _copy
    out = {k: _copy.deepcopy(v) for k, v in src.items() if k in ("art", "roofs", "theme", "overheads", "edge_to")}
    keep = {c: CITY[t] for c, t in src.get("exits", {}).items() if t in CITY and not c.isupper()}   # (its streets into the others)
    rows = [["." if c in "NX" else c if (c in keep or c in '.c"~wuo') else "c" for c in r] for r in out["art"]]
    h, w = len(rows), len(rows[0])
    best, seen = [], set()
    for y0 in range(h):   # (the biggest stretch of street you can walk: the portal home in its middle)
        for x0 in range(w):
            if rows[y0][x0] != "." or (x0, y0) in seen:
                continue
            part, todo = [], [(x0, y0)]
            seen.add((x0, y0))
            while todo:
                x, y = todo.pop()
                part.append((x, y))
                for a, b in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                    if 0 <= a < w and 0 <= b < h and (a, b) not in seen and rows[b][a] == ".":
                        seen.add((a, b))
                        todo.append((a, b))
            if len(part) > len(best):
                best = part
    cx, cy = sum(x for x, _y in best) / len(best), sum(y for _x, y in best) / len(best)
    open_ = set(best)
    px, py = min((t for t in best if all(n in open_ for n in ((t[0] + 1, t[1]), (t[0] - 1, t[1]), (t[0], t[1] + 1), (t[0], t[1] - 1)))),
                 key=lambda t: (t[0] - cx) ** 2 + (t[1] - cy) ** 2)
    home = next(c for c in "v^<>efjkn" if c not in keep)
    rows[py][px] = home
    out["art"] = ["".join(r) for r in rows]
    out["exits"] = dict(keep, **{home: "HYPERSPACE_LUMIOSE"})
    out["edge_to"] = {k: v for k, v in (out.get("edge_to") or {}).items()
                      if out["art"][int(k.split(",")[1])][int(k.split(",")[0])] in keep}
    out["buildings"] = {}
    out["people"] = []
    return out


for _src_key, _k in CITY.items():
    MAPS[_k] = _city_copy(MAPS[_src_key])


# ------------------------------------------------------------ Diancie, Hoopa, Volcanion: post-game events (Jordan 12-01)
# (questions/KALOS.md: walk them as post-game events. None is in X / Y: their old menu area_boss and buttons went.) Each
# waits once you're Champion - a sparkle among Reflection Cave's mirrors, a ring in the Parfum Palace's gardens, steam on
# Route 18's badlands - and starts a battle you can catch it in (kalos_story "legend"; back the next day if it got away).
# The Journal's kalos_s10 / s11 / s12 end on their flags.
for _m, _xy, (_pid, _name, _lv, _flag, _what) in (
        (REFLECTION, (len(REFLECTION["art"][0]) // 2, len(REFLECTION["art"]) // 2),
         (719, "Diancie", 50, "xy_diancie", "(Something sparkles among the mirrors... a Pokemon made of jewels!)")),
        (PALACE, (len(PALACE["art"][0]) // 2, len(PALACE["art"]) * 3 // 4),
         (720, "Hoopa", 50, "xy_hoopa", "(A golden ring floats over the gardens. A mischievous Pokemon pops out of it!)")),
        (ROUTE_18, (len(ROUTE_18["art"][0]) // 2, len(ROUTE_18["art"]) // 2),
         (721, "Volcanion", 70, "xy_volcanion", "(Hot steam billows across the badlands... a Pokemon of fire and water!)"))):
    _x, _y = _near_open(_m, *_xy)
    _add_person(_m, _x, _y, {"text": _name, "action": "EVENT", "color": "RED", "_look": "mon:%d" % _pid,
                             "condition": [CHAMPION, {"any": ["not:" + _flag, "legend_back:" + _flag]}],
                             "event": {"world": "kalos_story", "lines": [_what],
                                       "legend": {"id": _pid, "name": _name, "level": _lv, "victory_flag": _flag}}})


# (12-01, the Z-A card: a battler who stays to say their done lines must still step aside where their spot has another
#  option for after their battle - _za_after's, a list's next one - else that one would never show)
def _za_stay_fix():
    for _m in MAPS.values():
        for _part in [_m] + list((_m.get("rooms") or {}).values()):
            for _w in _part.get("people") or []:
                opts = _w.get("any") if isinstance(_w, dict) and "any" in _w else _w if isinstance(_w, list) else None
                if not opts:
                    continue
                for o in opts:
                    ev = o.get("event") if isinstance(o, dict) else None
                    f = ev.get("flag") if isinstance(ev, dict) and ev.get("battle") else None
                    if f and "not:" + f not in (o.get("condition") or []) and any(
                            q is not o and isinstance(q, dict) and f in (q.get("condition") or []) for q in opts):
                        o["condition"] = list(o.get("condition") or []) + ["not:" + f]


_za_stay_fix()


def _za_step_aside():
    """(12-01) A battler who stays to say their done lines steps aside once the same person's next appearance in the story
    is due (its first conditions met): Canari in Racine, then Canari at the Royale - never two of them about at once."""
    fights = []
    for _m in MAPS.values():
        for _part in [_m] + list((_m.get("rooms") or {}).values()):
            for _w in _part.get("people") or []:
                for o in (_w.get("any") if isinstance(_w, dict) and "any" in _w else _w if isinstance(_w, list) else [_w]):
                    if isinstance(o, dict) and "_zaseq" in o:
                        fights.append(o)
    fights.sort(key=lambda o: o["_zaseq"])
    for i, o in enumerate(fights):
        f = o["event"]["flag"]
        if "not:" + f in o["condition"]:
            continue
        who = str(o["text"]).strip()
        nxt = next((q for q in fights[i + 1:] if str(q["text"]).strip() == who), None)
        if nxt is not None:
            o["condition"] += ["not:" + c for c in nxt["condition"]
                               if isinstance(c, str) and not c.startswith(("not:", "world:", "has_")) and c != f]
    for o in fights:
        o.pop("_zaseq", None)


_za_step_aside()


# (12-01, the encyclopedia card's looks: a few of X's people models stand for both men and women (model 55: Monsieur,
#  Chairman, Lady, Woman...), so the model table gives some the wrong walking sheet - set here by who they are. Also
#  everyone the tables left with no sheet at all, and the Labs' two masked defenders (Dexio is the man, Sina the woman).)
LOOK_FIX = [("LOST_HOTEL", None, "Boss", "kx_punk_m"), ("DENDEMILLE_TOWN", "house_dex", "Monsieur", "kx_gentleman"),
            ("ANISTAR_CITY", "house_legend", "Monsieur", "kx_gentleman"), ("KILOUDE_CITY", None, "Monsieur", "kx_gentleman"),
            ("GEOSENGE_TOWN", "center", "Monsieur", "kx_gentleman"), ("LAVERRE_CITY", "fan_club", "Chairman", "kx_gentleman"),
            ("LUMIOSE_PLAZAS", "sushi", "Chairman", "kx_gentleman"), ("DENDEMILLE_TOWN", "house_moves", "Move Deleter", "kx_man_1"),
            ("ANISTAR_CITY", "gym", "Psychic Harry", "kx_psychic"), ("ANISTAR_CITY", "gym", "Psychic Arthur", "kx_psychic"),
            ("KALOS_ROUTE_9", None, "Hiker", "kx_hiker"), ("GEOSENGE_TOWN", "hotel", "Backpacker", "kx_backpacker"),
            ("GEOSENGE_TOWN", "center", "Backpacker", "kx_backpacker"), ("SHALOUR_CITY", "center", "Backpacker", "kx_backpacker"),
            ("SHALOUR_CITY", "tower_5f", "Backpacker", "kx_backpacker"), ("SHALOUR_CITY", "tower_5f", "Woman", "kx_woman"),
            ("SHALOUR_CITY", "gate", "Gate guard", "kx_clerk"), ("SHALOUR_CITY", "tower_2f", "Man", "kx_man"),
            ("CYLLAGE_CITY", "hotel_2f", "Gentleman", "kx_gentleman"), ("KALOS_ROUTE_12", None, "Pokemon Breeder", "kx_breeder_m"),
            ("KALOS_ROUTE_12", None, "Woman by the gate", "kx_woman"), ("COUMARINE_CITY", "hill_station", "Man", "kx_man"),
            ("COUMARINE_CITY", "hill_station", "Girl", "kx_lass"), ("COUMARINE_CITY", "house_scarf", "Gentleman", "kx_gentleman"),
            ("COUMARINE_CITY", "seaside", "Boy", "kx_youngster"), ("COUMARINE_CITY", "center", "Rising Star", "kx_rising_star_m"),
            ("COUMARINE_CITY", "center", "Ace Trainer", "kx_ace_m"), ("COUMARINE_CITY", "center", "Woman", "kx_woman"),
            ("COUMARINE_CITY", "house_sync", "Lass", "kx_lass"), ("KALOS_POWER_PLANT", "workers", "Man in a suit", "kx_man_1"),
            ("LUMIOSE_NORTH_EAST", None, "Man by the cafe", "kx_man"), ("LUMIOSE_NORTH_EAST", "hotel_2f", "Husband", "kx_man"),
            ("LUMIOSE_NORTH_EAST", None, "Gentleman", "kx_gentleman"), ("LUMIOSE_NORTH", None, "Gentleman", "kx_gentleman"),
            ("LUMIOSE_SOUTH_WEST", "shutterbug", "Girl by the window", "kx_lass"), ("LUMIOSE_CITY", "le_nah", "Waiter", "kx_butler"),
            ("KALOS_POKEMON_LEAGUE", "hall", "Malva", "kx_malva"), ("KALOS_POKEMON_LEAGUE", "center", "Ace Trainer", "kx_ace_m"),
            ("KALOS_POKEMON_LEAGUE", "center", "Rising Star", "kx_rising_star_f"), ("KALOS_ROUTE_21", "tutor", "Woman", "kx_woman"),
            ("COURIWAY_TOWN", "gate", "Woman", "kx_woman"), ("SNOWBELLE_CITY", "center", "Woman", "kx_woman"),
            ("SNOWBELLE_CITY", "house_trade", "Twins", "kx_twins"), ("SNOWBELLE_CITY", "house_tutor", "Tutor's wife", "kx_woman"),
            ("KILOUDE_CITY", "station", "Gentleman", "kx_gentleman"),
            ("LYSANDRE_LABS", "defenders", "Masked woman", "kx_sina"), ("LYSANDRE_LABS", "defenders", "Masked man", "kx_dexio")]
for _area, _room, _who, _sheet in LOOK_FIX:
    _m = MAPS[_area] if not _room else MAPS[_area]["rooms"][_room]
    _hit = 0
    for _w in _m["people"]:
        for _o in (_w if isinstance(_w, list) else [_w]):
            if isinstance(_o, dict) and _o.get("text") == _who:
                _o["_look"] = "sheet:%s.png" % _sheet
                _hit += 1
    assert _hit, (_area, _room, _who)
for _m in MAPS.values():   # (an item ball X's model table left bare: the ball's own look)
    for _part in [_m] + list((_m.get("rooms") or {}).values()):
        for _w in _part.get("people") or []:
            for _o in (_w if isinstance(_w, list) else [_w]):
                if isinstance(_o, dict) and not _o.get("_look") and str((_o.get("event") or {}).get("flag", "")).startswith("xy_ball"):
                    _o["_look"] = "sheet:b2_item_ball.png"


# ------------------------------------------------------------------------- O-Powers (12-14 canon gap G5, Jordan's pick)
# Mr. Bonding gives X's O-Powers place by place (src/world/kalos_opowers.py BONDING): the Route 5 gate's first meeting gives
# Attack + Defense; each hotel / Center he stands in gives its own; Cyllage's hotel and Cafe Introversion get him (X's,
# missing here till now) - Hatching last, once you have all the others and a style of 190. The menu: the O-Powers key item.
from src.world import kalos_opowers as _op   # noqa: E402

_add_person(CYLLAGE["rooms"]["hotel_2f"], *_near_open(CYLLAGE["rooms"]["hotel_2f"], 4, 2),
            _say("Mr. Bonding", "Mr. Bonding: Hello again, friend!", _look="sheet:kx_mr_bonding.png"))
_CI = LUMIOSE_SOUTH["rooms"]["cafe_introversion"]
_add_person(_CI, *_near_open(_CI, 6, 6), _say("Mr. Bonding", "Mr. Bonding: Hello again, friend!", _look="sheet:kx_mr_bonding.png"))
_BOND_LINES = {"attack": "Mr. Bonding: Here - a little power to share. Use it when your Pokemon need a push!"}


def _bonding(o, keys):
    """Mr. Bonding's option (or the gate's scene) gives these O-Powers the first time; his own line after."""
    if (o.get("event") or {}).get("world") == "kalos_opowers":   # (a room two maps share: done already)
        return
    again = list((o.get("event") or {}).get("lines") or ["Mr. Bonding: Hello again, friend!"])
    say = ["Mr. Bonding: Hello again, friend! Here - another O-Power, for the bonds you've made."]
    o["event"] = {"world": "kalos_opowers", "bonding": list(keys), "lines": say, "again": again}


_hits = {}
for (_area, _room), _keys in _op.BONDING.items():
    _parts = [MAPS[_area]] + [sm["map"] for sm in MAPS[_area].get("story_maps") or []]
    for _m in _parts:
        _p = _m if not _room else _m["rooms"][_room]
        if _room is None:   # (the Route 5 gate: his first meeting, a scene)
            for _sc in _p.get("scenes") or []:
                if _sc.get("flag") == "xy_mr_bonding":
                    _sc["event"] = {"world": "kalos_opowers", "bonding": list(_keys),
                                    "lines": ["Mr. Bonding: Oh, and these - O-Powers! Use them from your Bag whenever the gauge allows."]}
                    _hits[(_area, _room)] = 1
            continue
        for _w in _p.get("people") or []:
            for _o in (_w if isinstance(_w, list) else [_w]):
                if isinstance(_o, dict) and _o.get("text") == "Mr. Bonding":
                    _bonding(_o, _keys)
                    if _area in ZA_AREAS:   # (X's, not Z-A's: the Lumiose maps share the save's flags)
                        _o["condition"] = list(_o.get("condition") or []) + ["not:" + ZA_GO]
                    _hits[(_area, _room)] = 1
assert len(_hits) == len(_op.BONDING), sorted(set(_op.BONDING) - set(_hits))


# ===================================================================================== 12-14 gap G6: rides and pillars
# (the tiles are opened in the G6 block at the top). X's grind rails on Route 13 (ten: the Smooth Rock across the one by the
# Coumarine gate, the Sun Stone's ravine) and Route 18 (the PP Up, "down the grind rail by the Wacan Berry tree") ride as
# Route 5's do: on with Roller Skates from a rail's end, carried along it - over any notch where two rails meet - and off
# past its far end. kalos_rides.json "rails" (xrides.py).
def _g6_rails(m, zone):
    rails = _RIDES["rails"][zone]
    cells = {tuple(t) for r in rails for t in r["path"]}
    ends = {tuple(e) for r in rails for e in r["ends"]}
    art = m["art"]

    def walk(start, first):
        path, at, prev = [first], first, start
        while True:
            d = (at[0] - prev[0], at[1] - prev[1])
            ahead = (at[0] + d[0], at[1] + d[1])
            near = [(at[0] + dx, at[1] + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1))]
            nxt = [q for q in near if q in cells and q not in path]
            if not nxt:   # (a notch: two rails meet over a tile X's grid shuts - on over it to the next rail, straightest first)
                hop = sorted((abs(n[0] - ahead[0]) + abs(n[1] - ahead[1]), n, q) for n in near
                             if n not in ends and n not in cells and art[n[1]][n[0]] == "c"
                             for q in ((n[0] + ex, n[1] + ey) for ex, ey in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)))
                             if q in cells and q not in path and q not in near)
                if hop:
                    path += [hop[0][1], hop[0][2]]
                    prev, at = hop[0][1], hop[0][2]
                    continue
            if not nxt:
                return path, at, prev
            q = min(nxt, key=lambda q: (abs(q[0] - ahead[0]) + abs(q[1] - ahead[1]), q))
            path.append(q)
            prev, at = at, q

    rides = 0
    for e in sorted(ends):
        first = next(((e[0] + dx, e[1] + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)) if (e[0] + dx, e[1] + dy) in cells), None)
        if first is None:
            continue
        path, last, prev = walk(e, first)
        far = next((q for q in ((last[0] + dx, last[1] + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))) if q in ends and q != e), None)
        off = _b15r_beyond(far, last) if far else _b15r_beyond(last, prev)
        via = path + ([far] if far else [])
        if art[off[1]][off[0]] not in '."':
            continue   # (nowhere open past its end: not a ride)
        m.setdefault("scenes", []).append({"trigger": {"zone": [e[0], e[1], e[0], e[1]]}, "every": True, "condition": [_SKATES],
                            "cast": [{"you": [list(t) for t in _b15r_steps([e] + via + [off])[1:]], "glide": _GRIND}]})
        rides += 1
    return rides


assert _g6_rails(ROUTE_13, "272") >= 6 and _g6_rails(ROUTE_18, "279") == 1

# Cyllage's bike path (X: "On the strip of dirt halfway down the hill of the bike path" - the X Sp. Atk): the hill road with
# X's arrows runs downhill west in two drops, a flat landing between them; X's grid shuts the drops (you're carried down).
# Here with the Bicycle: onto a drop's top from the east and you roll down it, west, to the flat below.
_b15_set(CYLLAGE, [(80, y) for y in range(12, 16)] + [(72, y) for y in range(12, 16)], ".")
for _top, _foot in ((80, 76), (72, 65)):
    for _y in range(12, 16):
        CYLLAGE.setdefault("scenes", []).append({"trigger": {"zone": [_top, _y, _top, _y]}, "every": True,
                                  "condition": ["world:kalos_story:item:BICYCLE"],
                                  "cast": [{"you": [[_x, _y] for _x in range(_top - 1, _foot - 1, -1)], "glide": {"pace": 3}}]})   # (G7b: rolled down in 3D)

# X's stepping pillars (tag 0x92, the tiles you hop from and land on 0x93): two tiles apart over a gap - "hops", hopped
# both ways (src/states/overworld/walk_town.py). Route 8's field by the beach, Route 19's pit (the Max Revive), Route 13's
# by the Flame Plate, the stepping stones on Routes 15 and 22, Victory Road's cave 3.
for _z, (_m, _room) in {"266": (ROUTE_8, None), "272": (ROUTE_13, None), "275": (ROUTE_15, None), "281": (ROUTE_19, None),
                        "285": (ROUTE_22, None), "324": (VICTORY_ROAD, "c3")}.items():
    _p = _m["rooms"][_room] if _room else _m
    _p["hops"] = sorted("%d,%d" % tuple(t) for t in _RIDES["hops"][_z] if _p["art"][t[1]][t[0]] != "c")
    _b15_set(_p, [tuple(t) for t in _RIDES["hops"][_z] if _p["art"][t[1]][t[0]] == "c"], ".")
    _p["hops"] = sorted("%d,%d" % tuple(t) for t in _RIDES["hops"][_z])

# (the rocks placed from X at the top: broken one by one, as X - some hide a wild Pokemon from the area's Rock Smash pool)
for _k, _v in MAPS.items():
    for _p in [_v] + list((_v.get("rooms") or {}).values()):
        if isinstance(_p, dict) and "0" in "".join(_p.get("art") or []):
            _p["smash_wild"] = True

# ------------------------------------------------------- Legends: Z-A's Royale nights (12-14 canon gap G11, Jordan's picks)
# src/world/kalos_royale.py: a night's Battle Zone on one boulevard (the Wild Zone gates' five, by turns), five Trainers
# for points; the Royale's staff there; the Royale app at Hotel Z; and every promotion match - and each reward match -
# needs its Challenger's Ticket.
from src.world import kalos_royale as _KR   # noqa: E402
_BZ_AT = [(-6, -4), (6, -4), (-8, 3), (8, 3), (0, -8)]
for _g, (_key, _side) in enumerate(_WZ.GATES):
    _m = _WZ_MAPS[_key]
    _gx, _gy = _WZ_AT[_key]
    for _k in range(_KR.SPOTS):
        _title, _sheet, _cls, _spr, _name = _KR.trainer(_g, _k)
        _x, _y = _street(_m, _gx + _BZ_AT[_k][0] * 2, _gy + _BZ_AT[_k][1] * 2)
        _add_person(_m, _x, _y, {"text": _name, "action": "EVENT", "_look": "sheet:" + _sheet,
                                 "condition": [ZA_GO, "world:kalos_royale:bz:%d:%d" % (_g, _k)],
                                 "event": {"world": "kalos_story", "royale_zone": {"gate": _g, "k": _k}}})
    _x, _y = _street(_m, _gx, _gy - 3)
    _add_person(_m, _x, _y, {"text": "Royale staff", "action": "EVENT", "_look": "sheet:kx_clerk.png",
                             "condition": [ZA_GO, "world:kalos_royale:zone:%d" % _g],
                             "event": {"world": "kalos_story", "royale_app": True,
                                       "lines": ["Staff: Tonight's Battle Zone is right here. Win, and the points are yours!"]}})
def _add_sign_event(m, x, y, lines, opt):
    """A readable spot on a map's own drawn furniture (a "!" on its tile): its lines, and reading it runs opt's event."""
    rows = [list(r) for r in m["art"]]
    ss = sorted((b2, a2) for b2, r in enumerate(m["art"]) for a2, c in enumerate(r) if c == "!")
    i = sum(1 for t in ss if t < (y, x))
    rows[y][x] = "!"
    m["art"] = ["".join(r) for r in rows]
    m.setdefault("signs", []).insert(i, list(lines))
    m.setdefault("sign_events", {})["%d,%d" % (x, y)] = opt


# (a rest, as Z-A's benches give one: Hotel Z's lobby seats - X's Lumiose has its benches only in the 3D scenery, not in
#  the map's data; Lumiose's own clock moves on to nightfall or morning, src/world/game_clock.rest_until)
_add_sign_event(HOTEL_Z, 2, 10, ["(A comfy lobby seat. Rest a while?)"],
                {"text": "Lobby seat", "action": "EVENT", "condition": [ZA_GO], "event": {"world": "kalos_story", "bench": True}})
_add_person(HOTEL_Z, *_near_open(HOTEL_Z, 4, 8), {"text": "Royale app", "action": "EVENT", "_look": "sheet:kx_clerk.png",
                                                  "condition": [ZA_GO, _KR.STARTS],
                                                  "event": {"world": "kalos_story", "royale_app": True}})


def _ticket_pass():
    """Every promotion match - and each reward match - needs its Challenger's Ticket: the fight once the ticket's held,
    before that a word about the Battle Zone."""
    want = set(_KR.FLAGS)
    rows = {r[0]: r for r in _KR.TICKETS}
    seen = set()

    def fix(m):
        for i, o in enumerate(m.get("people") or []):
            opts = o if isinstance(o, list) else [o]
            out = []
            for c in opts:
                ev = c.get("event") if isinstance(c, dict) else None
                f = (ev or {}).get("flag")
                if f in want and (ev.get("battle") or ev.get("course")):
                    seen.add(f)
                    cond = list(c.get("condition") or [])
                    out.append(dict(c, condition=cond + ["world:kalos_royale:ticket:" + f]))
                    out.append({"text": c["text"], "action": "EVENT", "_look": c.get("_look"),
                                "condition": cond + ["not:world:kalos_royale:ticket:" + f],
                                "event": {"lines": ["%s: Got a Challenger's Ticket for %s? No ticket, no match." % (
                                    str(c["text"]).strip(), rows[f][1]),
                                    "(Win points in the night's Battle Zone - the Royale app at Hotel Z keeps count.)"]}})
                else:
                    out.append(c)
            if len(out) != len(opts):
                m["people"][i] = out
        for r in (m.get("rooms") or {}).values():
            fix(r)
    for _k2, _m2 in MAPS.items():
        if _k2.startswith("LUMIOSE"):
            fix(_m2)
    missing = want - seen
    assert not missing, ("no ticket gate for", sorted(missing))


_ticket_pass()


# ================================================== 12-14 gap G12: Legends: Z-A's Mega Dimension (the hub's go, Jordan away)
# The add-on's story on the Lumiose City region, after Main Mission 42 (Z-A's own start for it), from Serebii's Hyperspace
# Missions list and GameTrek's walkthroughs of each (kanto_handoff/kalos_check/MEGA_DIMENSION.md), our own words: Ansha and
# Hoopa at Hotel Z; the Rust Syndicate's Hyperspace survey (Survey Points from the rift cores, src/world/
# kalos_mega_dimension.py); each Rogue Mega arena a distortion on the street where Z-A has it, into the same spot of
# Hyperspace Lumiose (our city copy, X's own streets), the calmed Pokemon caught after; the four duo battles, the short
# scenes at Hotel Z, the Museum and Cafe Soleil; Darkrai, Groudon, Kyogre and Rayquaza through Ansha's special donuts, in two
# phases (src/states/battle_hp_forms.py: Mega / Primal at half HP); EX3's Zeraora now through the Plasma-Glazed Donut as Mega
# Zeraora. Best calls (Jordan away, logged): levels over 100 on our scale (kalos_mega_dimension.za_level: 85 + 0.15 x over
# 100), our donuts stay three berries (no butter upgrades: the Bonus Balls give star berries), the rift cores' Mega Stones
# stay as they were (the story gives its own), Ansha bakes in Hotel Z's lobby and her GO IN! is Hoopa's way into the rifts.
import json as _json12
_MEGA12 = _json12.load(open(os.path.join("assets", "data", "mega_forms.json"), encoding="utf-8"))
ZMD = "za_mm42"
_ZL = lambda lv: min(100, int(round(85 + (lv - 100) * 0.15))) if lv > 100 else lv   # noqa: E731  (kalos_mega_dimension.za_level)
_KEY12 = {id(MAPS[k]): k for k in CITY}
_STAR_BALL = {"PINAP_BERRY": 1, "WATMEL_BERRY": 1, "BELUE_BERRY": 1, "NANAB_BERRY": 1, "DURIN_BERRY": 1}   # (a Bonus Ball's Hyperspace Berries)
_RUST_IN = [6, 8]   # (the Rust Syndicate Office's floor, by the door)


def _form12(pid, form):
    return dict(next(f for f in _MEGA12[str(pid)] if f["form"] == form))


def _distort(m, at, cond, lines, donut=None, text="Distortion"):
    """A distortion on a Lumiose street, into the same spot of Hyperspace Lumiose. -> (copy map, its landing tile)."""
    x, y = _street(m, *at)
    copy = MAPS[CITY[_KEY12[id(m)]]]
    cx, cy = _near_open(copy, x, y)
    _add_person(m, x, y, {"text": text, "action": "EVENT", "_look": "sheet:hs_ring_gold.png", "condition": list(cond),
                          "event": {"world": "kalos_mega_dimension", "distortion": {"to": CITY[_KEY12[id(m)]], "at": [cx, cy],
                                                                                   "donut": donut, "lines": list(lines)}}})
    return copy, (cx, cy), (_KEY12[id(m)], (x, y + 1))


def _arena(m, at, cond, name, pid, lv, flag, lines, won, catch, gift_items, done_flag, after_lines, donut=None, mega_form=None,
           phase=None, team=None, gift_lv=None, also=()):
    """A Rogue Mega arena: the distortion, the Rogue in Hyperspace beside where you land, and once it's calm: caught (catch),
    its stone, and back to the street."""
    copy, (cx, cy), (real, back) = _distort(m, at, list(cond) + ["not:" + done_flag],
                                            ["(A distortion crackles here: something's raging on the other side.)"], donut)
    ex = {"mega_form": {str(pid): mega_form}} if mega_form else {}
    b = _za_battle(name, "POKEMON", "ow:%d" % pid, team or [pid], [lv] * len(team or [pid]), won, is_boss_battle=True, **ex)
    if phase:   # (two phases: plain, then Mega / Primal at half HP - Z-A's legends)
        b["battle_options"] = {"hp_forms": [dict(phase[0], below=0.5, hp="full", lines=list(phase[1]))]}
    else:
        b["mega"] = (team or [pid]) if team else pid
        if team:
            b["mega_all"] = True
    rx, ry = _beside(copy, cx, cy)
    assert 1 <= abs(rx - cx) + abs(ry - cy) <= 4, (name, (cx, cy), (rx, ry))   # (beside where you land: Hyperspace's holes and
    #                                                                           pieces keep clear of the first few tiles)
    _add_person(copy, rx, ry, {"text": name, "action": "EVENT", "color": "RED", "_look": "mon:%d" % pid,
                               "condition": list(cond) + ["not:" + flag], "event": {"lines": list(lines), "flag": flag, "battle": b}})
    ev = {"world": "kalos_mega_dimension", "arena_out": {"to": real, "at": list(back)}, "gift_item": dict(gift_items)}
    if catch:
        ev.update(gift_pokemon=pid, gift_level=gift_lv or lv)
    if also:
        ev["also_flags"] = list(also)
    copy.setdefault("scenes", []).append({"trigger": {"zone": [0, 0, 255, 255]}, "condition": [flag, "not:" + done_flag],
                                          "flag": done_flag, "cast": [], "call": list(after_lines), "event": ev})


def _beside(copy, cx, cy):
    """An open tile two steps from where you land in Hyperspace (ahead first): someone waiting there."""
    rows = copy["art"]
    return min(((x, y) for y in range(cy - 3, cy + 4) for x in range(cx - 3, cx + 4)
                if 0 <= y < len(rows) and 0 <= x < len(rows[0]) and rows[y][x] == "." and 1 <= abs(x - cx) + abs(y - cy) <= 3),
               key=lambda t: (abs(abs(t[0] - cx) + abs(t[1] - cy) - 2), abs(t[0] - cx), t[1] - cy))


def _tag12(name, cls, sprite, team, lv, mega, partner, second, won):
    """Z-A's tag battles: you and a teammate (partner: name, battle sprite, team, levels, Mega) against two Trainers."""
    b = _za_battle(name, cls, sprite, team, lv, won, mega=mega, is_boss_battle=True)
    pn, ps, pt, pl, pm = partner
    sn, sc, ss, st, sl, sm = second
    b["battle_options"] = {"double": True,
                           "partner": {"name": pn, "class": "PKMN_TRAINER", "sprite": ps, "team": list(pt), "levels": list(pl), "mega": pm},
                           "second_trainer": _za_battle(sn, sc, ss, st, sl, won, mega=sm, is_boss_battle=True)}
    return b


def _mz_tag(text, sheet, lines, flag, cond, foe, second, won, done):
    """A tag battle beside your Team MZ partner (their team by your Z-A starter, as at MM39)."""
    out = []
    for cond_p, pname, psprite in (("world:kalos_story:za_partner:taunie", "Taunie", "sd_taunie.png"),
                                   ("world:kalos_story:za_partner:urbain", "Urbain", "sd_urbain.png")):
        for s in ZA_STARTERS:
            b = _tag12(*foe, (pname, psprite, [678, ZA_FINAL[ZA_OTHERS[s][0]], 670], [73, 73, 74], 670), second, won)
            o = _za_fight(text, sheet, [ln.replace("{mz}", pname) for ln in lines], flag, b, cond, done=done)
            o["condition"] = [cond_p, "world:kalos_story:za_starter:%d" % s] + list(o["condition"])
            out.append(o)
    return out


def _scene12(m, cond, flag, call, ev=None, trigger="enter"):
    sc = {"trigger": trigger, "condition": list(cond) + ["not:" + flag], "flag": flag, "cast": [], "call": list(call)}
    if ev:
        sc["event"] = dict(ev)
    m.setdefault("scenes", []).append(sc)


_WHOLE = {"zone": [0, 0, 255, 255]}

# ----------------------------------------------------- Side Mission 122: Donuts of Unworldly Deliciousness (the start)
_scene12(HOTEL_Z, [ZMD], "zmd_ansha",
         ["(A girl in an apron waves you up to the roof. Floating beside her: a little Pokemon with golden rings - Hoopa!)",
          "Ansha: I'm Ansha, a donut chef! Hoopa's power wakes up when it eats my donuts - real power.",
          "Ansha: I'm looking for a Legendary Pokemon. To find it I need Hoopa at full strength... and I'm out of butter!",
          "(Your partner knows the bakery stall by Hotel Z. Lumiosian Butter - they'll have some!)"])
_BAKER = _street(LUMIOSE_PLAZAS, _HZ_OUT[0] - 6, _HZ_OUT[1] + 2)
_add_person(LUMIOSE_PLAZAS, *_BAKER, _mz_tag(
    "Baker's stall", "kxz_grisham.png",
    ["Baker: The last pack of Lumiosian Butter? Ah - these two want it as well.",
     "Grisham: The Patissier Pair claims this butter, petit. Tarragon, en garde!",
     "{mz}: Not so fast! We'll battle you for it - together!"], "zmd_butter", [ZMD, "zmd_ansha"],
    ("Grisham", "PKMN_TRAINER", "sd_grisham.png", [668, 248, 6], [73, 73, 74], 6),
    ("Tarragon", "WORKER", "sd_tarragon.png", [450, 660, 530], [73, 73, 74], 530),
    "Grisham: Bien joue. The butter is yours.",
    ["Baker: Lumiosian Butter's sold out. Come back tomorrow!"]))
_scene12(HOTEL_Z, [ZMD, "zmd_butter"], "zmd_shop",
         ["(Ansha takes the butter and sets up shop in the lobby, Lida and Naveen helping with the sign.)",
          "Ansha: Three berries, a little math, and a donut comes out! Lida's lending you the basket's berries.",
          "Ansha: Bake one, then meet me by the Justice Dojo's canal - Hoopa's sensing something there!"])
_add_person(HOTEL_Z, *_near_open(HOTEL_Z, 3, 9), {"text": "Ansha", "action": "DONUT", "color": "GOLD", "_look": "sheet:kx_rising_star_f.png",
                                                  "condition": [ZMD, "zmd_shop"]})
_add_person(HOTEL_Z, *_near_open(HOTEL_Z, 4, 9), {"text": "Hoopa", "action": "EVENT", "_look": "mon:720", "condition": [ZMD, "zmd_ansha"],
                                                  "event": {"lines": ["Hoopa: Hoopa! (It peers at your Bag, hoping for donuts.)"]}})
_DOJO_AT = next([int(v) for v in k.split(",")] for k, v in LUMIOSE_NORTH_E["inside"].items() if v == "dojo")
_c12, _l12, _b12 = _distort(LUMIOSE_NORTH_E, (_DOJO_AT[0] + 3, _DOJO_AT[1] + 2), [ZMD, "zmd_shop", "not:zmd_hm0"],
                            ["(By the canal, Hoopa twirls one of its rings - a hole opens in the air!)", "Ansha: In we go!"],
                            text="Hoopa's ring")
_m12 = _beside(_c12, *_l12)
_add_person(_c12, *_m12, {"text": "Mankey", "action": "EVENT", "color": "RED", "_look": "mon:56", "condition": [ZMD, "zmd_shop", "not:zmd_mankey"],
                          "event": {"lines": ["(Lumiose, twisted and glowing. Lida's beside you - and a troop of Mankey, furious, blocks the way!)"],
                                    "flag": "zmd_mankey",
                                    "battle": _za_battle("Angry Mankey", "POKEMON", "ow:56", [56, 56, 57], [_ZL(110)] * 3,
                                                         "(The Mankey scatter, still grumbling.)", is_boss_battle=True)}})
_c12.setdefault("scenes", []).append({"trigger": _WHOLE, "condition": ["zmd_mankey", "not:zmd_hm0"], "flag": "zmd_hm0", "cast": [],
                                      "call": ["Ansha: (Up ahead, Ansha turns, her face falling.) It's not here... the one I'm looking for.",
                                               "Ansha: This place is called Hyperspace. Hoopa can only open the way after a donut.",
                                               "(Lida picks up a glowing berry from the ground: a star berry. Hyperspace grows them!)"],
                                      "event": {"world": "kalos_mega_dimension", "arena_out": {"to": _b12[0], "at": list(_b12[1])},
                                                "gift_item": {"PINAP_BERRY": 1, "WATMEL_BERRY": 1}}})

# ----------------------------------------------------- Hyperspace Mission 1: Survey No. 1 (Korrina, Rogue Mega Absol Z)
_scene12(RUST, [ZMD, "zmd_hm0"], "zmd_hm1",
         ["Corbeau: Team MZ. Quasartico's busy rebuilding - so the Rust Syndicate's surveying this Hyperspace of yours.",
          "Corbeau: Every rift core you reach, we measure. Bring me 7,000 Survey Points.",
          "Corbeau: Hoopa's left a portal on South Boulevard West, by Cafe Soleil. One of Ansha's donuts opens a rift inside.",
          "Vinnie: Ultra Balls, for the survey. Hyperspace Pokemon are strong - Lv. 86 and up."], {"gift_item": {"ULTRA_BALL": 20}})
_C12 = "sheet:kxz_corbeau.png"
_add_person(RUST, 8, 4, [
    _say("Corbeau", "Corbeau: 7,000 Survey Points, Team MZ. Philippe keeps count.", _look=_C12,
         condition=[ZMD, "zmd_hm1", "not:zmd_hm1_call", "not:world:kalos_mega_dimension:survey:7000"]),
    {"text": "Corbeau", "action": "EVENT", "_look": _C12, "condition": [ZMD, "zmd_hm1", "world:kalos_mega_dimension:survey:7000", "not:zmd_hm1_call"],
     "event": {"lines": ["Corbeau: 7,000 points. Good. Now - Hyperspace needs a guard who knows Mega Evolution.",
                         "Corbeau: Korrina, the Mega Evolution successor, is in town. She's waiting on Centrico's court. Show her your Mega."],
               "flag": "zmd_hm1_call"}},
    _say("Corbeau", "Corbeau: Keep surveying. The rift cores tell us a lot.", _look=_C12, condition=[ZMD, "zmd_hm1_call", "not:zmd_hm11"]),
    _say("Corbeau", "Corbeau: 50,000 Survey Points in all, and the recipe's yours.", _look=_C12,
         condition=[ZMD, "zmd_hm11", "not:world:kalos_mega_dimension:survey:50000", "not:zmd_epice"]),
    {"text": "Corbeau", "action": "EVENT", "_look": _C12, "condition": [ZMD, "zmd_hm11", "world:kalos_mega_dimension:survey:50000", "not:zmd_epice"],
     "event": {"lines": ["Corbeau: 50,000. That's the data. The Pokemon behind it all dreams in the dark - it's Darkrai.",
                         "Corbeau: A bottle of Epice Noire. Ansha's to bake a Bad Dreams Cruller with it - sweet, sour, a little spice.",
                         "Corbeau: Then feed it to Hoopa at the great distortion over Prism Tower."],
               "flag": "zmd_epice"}},
    _say("Corbeau", "Corbeau: Darkrai, over Prism Tower. Go.", _look=_C12, condition=[ZMD, "zmd_epice", "not:zmd_darkrai"])])
_add_person(RUST, 10, 4, {"text": "Philippe", "action": "EVENT", "_look": "sheet:kxz_philippe.png", "condition": [ZMD, "zmd_hm1"],
                          "event": {"world": "kalos_mega_dimension", "survey": True, "lines": ["Philippe: The survey count."]}})
_add_person(CENTRICO, *_street(CENTRICO, _CRT[0] - 3, _CRT[1] + 2), _za_fight(
    "Korrina", "kx_korrina.png", ["Korrina: You're the one Corbeau told me about! Mega Evolution against Mega Evolution - let's go!"],
    "zmd_korrina", _za_battle("Successor Korrina", "GYM_LEADER", "korrina.png", [68, 701, 865, 448], [85, 85, 85, 85],
                              "Korrina: What a bond! I'm coming with you into Hyperspace - Lucario and me!", mega=448,
                              mega_form={"448": "mega_z"}, is_boss_battle=True),
    [ZMD, "zmd_hm1_call"], done=["Korrina: A Rogue Mega Absol near the Centrico Pokemon Center - Corbeau's on it. Bake a donut and go!"]))
_arena(CENTRICO, (_CRT[0] + 8, _CRT[1] - 4), [ZMD, "zmd_korrina"], "Rogue Mega Absol Z", 359, _ZL(105), "zmd_absol",
       ["(Korrina skates in beside you. Ahead: an Absol, wreathed in pink light - Rogue Mega Absol Z!)"],
       "(The pink light flickers out. The Absol sways, calm.)", True, dict(_STAR_BALL, ABSOLITE_Z=1), "zmd_hm1_done",
       ["(You throw a Poke Ball - it's caught! An Absolite Z lies where it stood.)",
        "Korrina: Nice! And look - a Bonus Ball. (It bursts: Hyperspace berries!)"], mega_form="mega_z")

# ----------------------------------------------------- Side Mission 129: Lebanne Arrives with a Bang! (Naveen beside you)
_NAVEEN12 = ("Naveen", "sd_naveen.png", [302, 681, 560], [73, 73, 74], 302)
_add_person(LUMIOSE_PLAZAS, *_street(LUMIOSE_PLAZAS, _HZ_OUT[0] + 5, _HZ_OUT[1] + 3), _za_fight(
    "Lebanne", "kxz_lebanne.png", ["(Hotel Z's door bangs open.) Lebanne: Team MZ! You went into some other dimension without us?!",
                                   "Gwynn: She's been fuming all morning. Battle her - battle us - and she'll calm down.",
                                   "Naveen: Two against two? I'm in."],
    "zmd_lebanne", _tag12("Lebanne", "MAID", "sd_lebanne.png", [697, 715, 691], [73, 73, 74], 691, _NAVEEN12,
                          ("Gwynn", "HEX_MANIAC", "sd_gwynn.png", [354, 711, 609], [73, 73, 74], 609),
                          "Lebanne: ...Fine. Next time, you bring us along."),
    [ZMD, "zmd_hm1_done"], done=["Lebanne: Sisters in Suffering, us. Don't forget it."]))

# ----------------------------------------------------- Hyperspace Mission 3: Survey No. 2 (Rogue Mega Staraptor)
_scene12(RUST, [ZMD, "zmd_lebanne"], "zmd_hm3",
         ["Corbeau: The data's coming in. Hyperspace is growing - from somewhere over Prism Tower.",
          "Corbeau: 10,000 Survey Points in all, then a Rogue on the Racine scaffolding. And two odd distortions besides.",
          "Vinnie: Twenty more Ultra Balls."], {"gift_item": {"ULTRA_BALL": 20}})
_RAC12 = next([int(v) for v in k.split(",")] for k, v in LUMIOSE_SOUTH_W["inside"].items() if v == "racine")
_arena(LUMIOSE_SOUTH_W, (_RAC12[0] - 4, _RAC12[1] + 2), [ZMD, "zmd_hm3", "world:kalos_mega_dimension:survey:10000"],
       "Rogue Mega Staraptor", 398, _ZL(120), "zmd_staraptor",
       ["(High on the scaffolding of Hyperspace: a Staraptor, pink and screeching - Rogue Mega Staraptor! Korrina's with you.)"],
       "(Staraptor drops to the girders, calm.)", True, dict(_STAR_BALL, STARAPTITE=1), "zmd_hm3_done",
       ["(Caught! A Staraptite glints on the girder. Korrina cracks the Bonus Ball: more Hyperspace berries.)"])
# Side Missions 148 / 149 (Corbeau's two odd distortions): a letter from across dimensions; two Rogue Mega Crabominable.
_c12, _l12, _b12 = _distort(LUMIOSE_SOUTH, (_door_spot(LUMIOSE_SOUTH, 63, 83)[0] + 6, _door_spot(LUMIOSE_SOUTH, 63, 83)[1] + 3),
                            [ZMD, "zmd_hm3", "not:zmd_letter_out"], ["(A small, quiet distortion. Someone's waiting on the other side.)"])
_add_person(_c12, *_beside(_c12, *_l12), {
    "text": "Cherir", "action": "EVENT", "_look": "sheet:kx_gentleman.png", "condition": [ZMD, "zmd_hm3", "not:zmd_letter"],
    "event": {"lines": ["Cherir: You can see me? Then please... take this letter to Moire, at Academie Etoile.",
                        "Cherir: I never managed to give her the ring. Tarragon has it now. Tell her... it was always hers.",
                        "(You take the Important Letter. When you look up, he's gone.)"],
              "flag": "zmd_letter"}})
_c12.setdefault("scenes", []).append({"trigger": _WHOLE, "condition": ["zmd_letter", "not:zmd_letter_out"], "flag": "zmd_letter_out", "cast": [],
                                      "call": ["(The distortion begins to fold up around you.)"],
                                      "event": {"world": "kalos_mega_dimension", "arena_out": {"to": _b12[0], "at": list(_b12[1])}}})
_add_person(ACADEMIE, *_near_open(ACADEMIE, 8, 4), {
    "text": "Director Moire", "action": "EVENT", "_look": "sheet:kx_lady.png", "condition": [ZMD, "zmd_letter", "not:zmd_moire"],
    "event": {"lines": ["Moire: A letter... in Cherir's hand? But he's been gone for years.",
                        "Moire: \"Tarragon keeps the ring.\" Then I'll go to Racine Construction with you."],
              "flag": "zmd_moire"}})
_add_person(RACINE, *_near_open(RACINE, 8, 4), _za_fight(
    "Tarragon", "kxz_tarragon.png", ["Tarragon: Cherir's ring? Aye, he gave it me to keep. I'll hand it to Moire - after a battle. That's my price."],
    "zmd_ring", _za_battle("Tarragon", "WORKER", "sd_tarragon.png", [450, 618, 660, 553, 530], [74, 74, 74, 74, 75],
                           "Tarragon: Ha! Here, Moire - it was always yours.", mega=530, is_boss_battle=True),
    [ZMD, "zmd_moire"], done=["Tarragon: Cherir was a good man. Built half this street."]))
_gift_scene(RACINE, "zmd_ring", "zmd_ring_gift", ["Moire: Thank you. Please - take these, for your trouble."],
            {"gift_item": {"money": 5200, "DREAM_BALL": 5}})
_WZ17 = _WZ_LAND["LUMIOSE_SOUTH_WEST"]
_arena(LUMIOSE_SOUTH_W, (_WZ17[0] + 6, _WZ17[1] + 2), [ZMD, "zmd_hm3"], "Rogue Mega Crabominable", 740, _ZL(114), "zmd_crabs",
       ["(Someone runs up, shouting: two Rogue Mega Pokemon are fighting each other! A pair of Crabominable, pink and enormous...)"],
       "(Both Crabominable slump, calm at last.)", False, {"CRABOMINITE": 1, "money": 5300}, "zmd_crabs_done",
       ["(They lumber off together, friends again. One leaves a Crabominite behind.)"], team=[740, 740])

# ----------------------------------------------------- Side Missions 136 / 145: the Museum and Cafe Soleil; a boom upstairs
_MUSEUM = LUMIOSE_NORTH_E["rooms"]["museum"]
_scene12(_MUSEUM, [ZMD, "zmd_hm3_done"], "zmd_musee_a",
         ["(Ansha and Korrina are waiting. A day off!)",
          "(A painting of the old city; the holographic Lumiose upstairs, where Ansha points out Hotel Z; handmade Poke Balls from long ago.)",
          "(The Temple of Sinnoh, the Tower of Mastery... Korrina tells Ansha all about Shalour.)",
          "Korrina: Cafe Soleil next - my treat!"])
_scene12(CAFE_SOLEIL, [ZMD, "zmd_musee_a"], "zmd_musee",
         ["(The three of you squeeze round a table at Cafe Soleil.)",
          "Ansha: The Legendary Pokemon I'm after... I saw it once, in a dream of the sky. Green, and so long.",
          "Korrina: Then we'll find it. Back to Hotel Z - the others will be waiting."])
_scene12(HOTEL_Z, [ZMD, "zmd_musee"], "zmd_boom",
         ["(BOOM - from the strategy room! You rush in: Naveen, flat on the floor, under a squishy green Pokemon.)",
          "Lida: A Gulpin. It smelled Ansha's donuts.", "Naveen: Get. It. Off. ...Oh, it's sort of cute.",
          "(Your phone buzzes: Corbeau. More data's in.)"])

# ----------------------------------------------------- Hyperspace Mission 6: Survey No. 3 (Rogue Mega Tatsugiri)
_scene12(RUST, [ZMD, "zmd_boom"], "zmd_hm6",
         ["Corbeau: Our tools pick up distortions better now - and the zones beyond get rougher.",
          "Corbeau: 15,000 points in all. A Rogue's turned up at Sushi High Roller, of all places.",
          "Vinnie: Twenty Ultra Balls."], {"gift_item": {"ULTRA_BALL": 20}})
_SUSHI = next([int(v) for v in k.split(",")] for k, v in LUMIOSE_PLAZAS["inside"].items() if v == "sushi")
_arena(LUMIOSE_PLAZAS, (_SUSHI[0] + 3, _SUSHI[1] + 1), [ZMD, "zmd_hm6", "world:kalos_mega_dimension:survey:15000"],
       "Rogue Mega Tatsugiri", 978, _ZL(140), "zmd_tatsugiri",
       ["(In the middle of a twisted Sushi High Roller: a Tatsugiri, glowing pink - Rogue Mega Tatsugiri!)"],
       "(Tatsugiri flops onto the counter, calm.)", True, dict(_STAR_BALL, TATSUGIRINITE=1), "zmd_hm6_done",
       ["(Caught! A Tatsugirinite, and the Bonus Ball's berries.)"])
_scene12(HOTEL_Z_2F, [ZMD, "zmd_hm6_done"], "zmd_naveen",
         ["(Breakfast's over and no Naveen. His Scrafty tugs you up to room 203.)",
          "Naveen: It's gone. My Canari plush. I can't battle without it.",
          "(The Gulpin wriggles under the bed - and comes out with the plush.)", "Naveen: ...Not a word. To anyone.",
          "(Corbeau calls again.)"])

# ----------------------------------------------------- Hyperspace Mission 8: Survey No. 4 (Jacinthe and Griselle, Meowstic)
_scene12(RUST, [ZMD, "zmd_naveen"], "zmd_hm8",
         ["Corbeau: The big distortion over Prism Tower is growing. 23,000 points, and we'll know where the next Rogue is.",
          "Vinnie: More Ultra Balls."], {"gift_item": {"ULTRA_BALL": 20}})
_RICH = _door_spot(LUMIOSE_NORTH_E, 66, 135)
_LIDA12 = ("Lida", "sd_lida.png", [693, 587, 121], [73, 74, 75], 121)
_add_person(LUMIOSE_NORTH_E, *_street(LUMIOSE_NORTH_E, _RICH[0] - 3, _RICH[1] + 2), _za_fight(
    "Jacinthe", "kxz_jacinthe.png", ["(Hotel Richissime: Jacinthe and Griselle, nose to nose.)",
                                     "Jacinthe: Tell her - elegance wins battles!", "Griselle: Grit wins battles! ...You know what? Let's settle it.",
                                     "Lida: Two of them, two of us. Fine by me."],
    "zmd_unstoppable", _tag12("Jacinthe", "LADY", "sd_jacinthe.png", [703, 700, 36], [73, 74, 75], 36, _LIDA12,
                              ("Griselle", "PKMN_TRAINER", "px_griselle.png", [323, 376, 668], [73, 74, 75], 668),
                              "Jacinthe: ...Both, then. Elegance AND grit."),
    [ZMD, "zmd_hm8", "world:kalos_mega_dimension:survey:23000"], done=["Griselle: The Unstoppable Forces, that's us."]))
_arena(LUMIOSE_NORTH_E, (_RICH[0] + 4, _RICH[1] + 2), [ZMD, "zmd_unstoppable"], "Rogue Mega Meowstic", 678, _ZL(150), "zmd_meowstic",
       ["(Behind Hotel Richissime, the distortion: a Meowstic in a shimmering barrier - Rogue Mega Meowstic!)"],
       "(Meowstic's barrier shatters. It sits, calm.)", True, dict(_STAR_BALL, MEOWSTICITE=1), "zmd_hm8_done",
       ["(Caught! A Meowsticite, and the Bonus Ball's berries.)"])

# ----------------------------------------------------- Hyperspace Mission 9: Survey No. 5 (Canari and Ivor, Rogue Mega Heatran)
_CORBEAU12 = ("Corbeau", "sd_corbeau.png", [130, 569, 545], [74, 74, 75], 130)
_add_person(RUST, 6, 4, _za_fight(
    "Canari", "kxz_canari.png", ["(Canari and Ivor are in Corbeau's office!)",
                                 "Canari: We heard you lot are hogging the fun in Hyperspace. Bolts and Brawn want in!",
                                 "Corbeau: Then you'll battle us first."],
    "zmd_hm9", _tag12("Canari", "PKMN_TRAINER", "sd_canari.png", [181, 618, 604], [74, 74, 75], 604, _CORBEAU12,
                      ("Ivor", "BLACK_BELT", "sd_ivor.png", [214, 68, 870], [74, 74, 75], 870), "Ivor: Justice... bows to you. Again."),
    [ZMD, "zmd_hm8_done"], done=["Canari: Survey on, then! Ivor's going to fight Hyperspace with his fists."]))
_gift_scene(RUST, "zmd_hm9", "zmd_hm9_balls",
            ["Corbeau: There's a worry: Hyperspace could swallow the real Lumiose. 28,000 points, then the Rogue in Wild Zone 9's corner.",
             "Vinnie: Thirty Ultra Balls."], {"gift_item": {"ULTRA_BALL": 30}})
_WZ9 = _WZ_LAND["LUMIOSE_NORTH_EAST"]
_arena(LUMIOSE_NORTH_E, (_WZ9[0] + 6, _WZ9[1] + 2), [ZMD, "zmd_hm9", "world:kalos_mega_dimension:survey:28000"],
       "Rogue Mega Heatran", 485, _ZL(170), "zmd_heatran",
       ["(Magma bubbles through Hyperspace: Heatran, glowing pink - Rogue Mega Heatran!)"],
       "(Heatran's glow cools to a dull red. It's calm.)", True, dict(_STAR_BALL, HEATRANITE=1), "zmd_hm9_done",
       ["(Caught! A Heatranite, and the Bonus Ball's berries. That night, Team MZ eats dinner together.)"])
_scene12(HOTEL_Z_2F, [ZMD, "zmd_hm9_done"], "zmd_midnight",
         ["(Midnight. A shout from room 204 - Lida!)",
          "(You burst in: Lida and her Mega Starmie, sound asleep... dancing.)",
          "Lida: ...Mm? Why's everyone in my room? Go to bed."])

# ----------------------------------------------------- Hyperspace Mission 11: Survey No. 6 (Darkrai, the Bad Dreams Cruller)
_scene12(RUST, [ZMD, "zmd_midnight"], "zmd_hm11",
         ["(The moment you step into Corbeau's office, the walls ripple - and the whole room falls into Hyperspace!)",
          "(You find your way across the twisted rooftops to Corbeau, Philippe and Vinnie, and Hoopa pulls everyone home.)",
          "Corbeau: Now we know. Hyperspace isn't growing on its own - one Pokemon is keeping it alive. Over Prism Tower.",
          "Corbeau: 50,000 Survey Points, and I'll have the recipe that gets you to it. Operation Mega Donut."])
_PRISM12 = (_CRT[0] - 6, _CRT[1] - 4)
_arena(CENTRICO, _PRISM12, [ZMD, "zmd_epice"], "Darkrai", 491, 100, "zmd_darkrai_b",
       ["(Hoopa eats the Bad Dreams Cruller - and the huge distortion over Prism Tower opens. Hyperspace Newmoon Nightmare.)",
        "(In the dark at its heart: Darkrai. It has been dreaming all of Hyperspace.)"],
       "(Darkrai's nightmare lifts. It floats, quiet, for the first time.)", True, {"DARKRANITE": 1}, "zmd_darkrai",
       ["(You throw a Poke Ball - Darkrai is caught! A Darkranite lies where it hung. Hyperspace stops growing.)"],
       donut="cruller", phase=({"form": _form12(491, "mega")}, ["Darkrai's power overflows - it Mega Evolved on its own!"]))

# ----------------------------------------------------- Hyperspace Mission 12: The Greatest Gift (Groudon, Kyogre, Rayquaza)
_scene12(RUST, [ZMD, "zmd_darkrai"], "zmd_hm12",
         ["Corbeau: Hyperspace is safe. But your friend Ansha still hasn't found her Legendary Pokemon.",
          "Corbeau: Survey on - 70,000 points in all - and Grisham at the Nouveau Cafe truck may know a recipe."])
_add_person(LUMIOSE_PLAZAS, *_street(LUMIOSE_PLAZAS, _HZ_OUT[0] - 4, _HZ_OUT[1] + 6), [
    _say("Grisham", "Grisham: The survey's not done, petit. 70,000 points - then we talk recipes.", _look="sheet:kxz_grisham.png",
         condition=[ZMD, "zmd_hm12", "not:world:kalos_mega_dimension:survey:70000", "not:zmd_salt"]),
    {"text": "Grisham", "action": "EVENT", "_look": "sheet:kxz_grisham.png",
     "condition": [ZMD, "zmd_hm12", "world:kalos_mega_dimension:survey:70000", "not:zmd_salt"],
     "event": {"lines": ["Grisham: A ruby distortion in Jaune, a sapphire one in Bleu. Behind them, they say: Groudon and Kyogre.",
                         "Grisham: Hoennian Salt, from my own pantry. Ansha will know the rest - Omega and Alpha Old-Fashioneds."],
               "flag": "zmd_salt"}},
    _say("Grisham", "Grisham: Bon courage, petit.", _look="sheet:kxz_grisham.png", condition=[ZMD, "zmd_salt"])])
_GRD = _WZ_LAND["LUMIOSE_NORTH"]
_arena(LUMIOSE_NORTH, (_GRD[0] - 8, _GRD[1] + 2), [ZMD, "zmd_salt"], "Groudon", 383, 100, "zmd_groudon_b",
       ["(Through the Ruby Distortion: Hyperspace's land of fire, and below the cliff - Groudon. Korrina and your partner are with you.)"],
       "(Groudon sinks to the cooling ground, calm.)", True, {"RED_ORB": 1}, "zmd_groudon",
       ["(Groudon is caught! It leaves the Red Orb glowing in the rock.)"],
       donut="omega", phase=({"form": _form12(383, "primal")}, ["Groudon's power runs wild - Primal Reversion!"]))
_KYG = _door_spot(LUMIOSE_PLAZAS_S, 68, 133)
_arena(LUMIOSE_PLAZAS_S, (_KYG[0] - 5, _KYG[1] + 2), [ZMD, "zmd_salt"], "Kyogre", 382, 100, "zmd_kyogre_b",
       ["(Through the Sapphire Distortion: Hyperspace's Primordial Sea, and below the cliff - Kyogre.)"],
       "(Kyogre floats on the calm water.)", True, {"BLUE_ORB": 1}, "zmd_kyogre",
       ["(Kyogre is caught! The Blue Orb bobs up out of the water.)"],
       donut="alpha", phase=({"form": _form12(382, "primal")}, ["Kyogre's power runs wild - Primal Reversion!"]))
_add_person(HOTEL_Z, *_near_open(HOTEL_Z, 7, 9), [
    _say("Corbeau", "Corbeau: Groudon AND Kyogre. Now the last recipe - 100,000 Survey Points in all and it's done.",
         _look="sheet:kxz_corbeau.png", condition=[ZMD, "zmd_groudon", "zmd_kyogre", "not:world:kalos_mega_dimension:survey:100000", "not:zmd_oil"]),
    {"text": "Corbeau", "action": "EVENT", "_look": "sheet:kxz_corbeau.png",
     "condition": [ZMD, "zmd_groudon", "zmd_kyogre", "world:kalos_mega_dimension:survey:100000", "not:zmd_oil"],
     "event": {"lines": ["Corbeau: 100,000. The data's complete. The green Pokemon of Ansha's dream: Rayquaza, behind an emerald distortion.",
                         "Corbeau: Arboliva Oil and the recipe. The Delta Old-Fashioned. The distortion's right above this hotel.",
                         "Ansha: Rayquaza... at last!"],
               "flag": "zmd_oil"}}])
_arena(LUMIOSE_PLAZAS, (_HZ_OUT[0] - 2, _HZ_OUT[1] + 5), [ZMD, "zmd_oil"], "Rayquaza", 384, 100, "zmd_rayquaza_b",
       ["(The Emerald Distortion above Hotel Z: Hyperspace's Sky Pillar. Korrina and your partner climb beside you - and Rayquaza descends.)"],
       "(Rayquaza coils in the sky, calm, and looks at Ansha.)", True, {}, "zmd_rayquaza",
       ["(Rayquaza is caught! Ansha can't stop crying. Hoopa spins in circles.)",
        "Ansha: The greatest gift. Thank you - all of you."],
       donut="delta", phase=({"form": _form12(384, "mega")}, ["Rayquaza's power overflows - it Mega Evolved on its own!"]))
# (Raging Lightning: the Popping Candy to Ansha once Rayquaza's caught, as Z-A - the Plasma-Glazed Donut, below.)
_scene12(HOTEL_Z, [ZMD, "za_ex3_candy", "zmd_rayquaza"], "zmd_candy",
         ["(Ansha nibbles the Popping Candy. Her eyes go wide.)",
          "Ansha: It crackles! A new recipe - the Plasma-Glazed Donut! Sour, bitter, a spark of spice...",
          "(Your phone buzzes: Emma. A distortion in front of the station is giving off strange energy.)"])
LUMIOSE_NORTH_E.setdefault("scenes", []).append({"trigger": _WHOLE, "condition": ["za_ex3_rogue", "not:zmd_plasma_eaten"],
                                                 "flag": "zmd_plasma_eaten", "cast": [],
                                                 "call": ["(Hoopa licks the last of the Plasma glaze off its rings.)"],
                                                 "event": {"world": "kalos_mega_dimension", "eat": "plasma"}})


# ================================================== 12-15 gap G8: Kalos's boutiques and Coiffure Clips (src/world/kalos_outfits.py)
# X's boutiques stock by town (the dearer ones further along; Lumiose's Boutique Couture behind its doorman's style test):
# whole-outfit recolours of the hero sheets (the Sprites lane's), changed into at any boutique; hair colours at Coiffure
# Clips. Nothing layered (the ROADMAP's "no layered wardrobe"); no Team MZ outfit (Z-A has none: the heroes' own clothes).
for _town, _m, _who, _words in (
        ("SANTALUNE_CITY", SANTALUNE, "Shop assistant", "Welcome! Santalune's boutique - our newest outfits are just in."),
        ("CYLLAGE_CITY", CYLLAGE, "Shop assistant", "Welcome! Cyllage's seaside style - have a look round."),
        ("LAVERRE_CITY", LAVERRE, "Clerk", "If you put together an outfit you really love, wear it proudly!"),
        ("ANISTAR_CITY", ANISTAR, "Clerk", "Welcome! Put together an outfit you love!"),
        ("SNOWBELLE_CITY", SNOWBELLE, "Clerk", "Welcome! Something warm for the snow?")):
    _staff(_m["rooms"]["boutique"], _who, {"world": "kalos_outfits", "boutique": _town}, ["%s: %s" % (_who, _words)])
_staff(LUMIOSE_PLAZAS_S["rooms"]["couture"], "Sales clerk", {"world": "kalos_outfits", "boutique": "COUTURE"},
       ["Sales clerk: Welcome to Boutique Couture. Only the finest - and only for the finest."])
_staff(LUMIOSE_SOUTH_W["rooms"]["salon"], "Stylist", {"world": "kalos_outfits", "salon": True},
       ["Stylist: Welcome to Coiffure Clips! A new colour today?"])


# 12-15 (the Sprites lane, 4324ffc88): Kalos's Maids walk as X's own Maid (Taiga's trMaid, kx_maid) and its Butlers as X's
# Butler (kx_butler) - they stood on a woman's, a waitress's or a man's sheet till now.
def _kalos_staff_looks(o):
    if isinstance(o, list):
        for v in o:
            _kalos_staff_looks(v)
    elif isinstance(o, dict):
        t = str(o.get("text", "")).strip()
        if "action" in o and t in ("Maid", "Butler"):
            o["_look"] = "sheet:kx_maid.png" if t == "Maid" else "sheet:kx_butler.png"
        for v in list(o.values()):
            if isinstance(v, (dict, list)):
                _kalos_staff_looks(v)


for _k in MAPS:
    _kalos_staff_looks(MAPS[_k])


# 12-17: Z-A's Pokemon met outside its Wild Zones, where Bulbapedia's "Game locations" put them - Trubbish by the alleys'
# bins, Ralts in the courtyards, Swirlix by the stalls, the elemental monkeys in the avenues' trees, Dedenne and Dratini up
# on the roofs (here: the street below), the sewers' own from MM19, Beldum and Metang in Lysandre Labs (MM35). Each stands
# in plain sight and, battled or caught, is back the next day, as the Wild Zones' Alphas are (their flag, as "zone 0").
# No page gives these levels: they're those of the Wild Zones open by then. The number is the spot's own: add at the end.
_ZA_STREET = [
    (LUMIOSE_NORTH["rooms"]["alley_1"], 8, 6, 568, 9, 11, "za_mm04"), (LUMIOSE_NORTH_E["rooms"]["alley_3"], 8, 6, 568, 11, 13, "za_mm05"),
    (LUMIOSE_PLAZAS_S, 112, 40, 280, 12, 14, "za_mm05"), (LUMIOSE_NORTH, 60, 60, 280, 18, 20, "za_mm06"),
    (LUMIOSE_PLAZAS, 80, 66, 684, 18, 20, "za_mm06"),
    (LUMIOSE_SOUTH_W, 40, 88, 511, 20, 22, "za_mm07"), (LUMIOSE_NORTH_E, 60, 100, 513, 20, 22, "za_mm07"),
    (LUMIOSE_SOUTH, 70, 60, 515, 20, 22, "za_mm07"),
    (LUMIOSE_PLAZAS, 150, 70, 702, 30, 32, "za_mm14"), (LUMIOSE_SOUTH, 120, 27, 147, 41, 43, "za_mm24"),
    (SEWERS, 18, 19, 607, 40, 42, "za_mm19"), (SEWERS, 12, 24, 704, 40, 42, "za_mm19"), (SEWERS, 5, 12, 690, 40, 42, "za_mm19"),
    (SEWERS, 21, 23, 714, 40, 42, "za_mm19"), (SEWERS, 8, 9, 559, 40, 42, "za_mm19"), (SEWERS, 14, 19, 686, 40, 42, "za_mm19"),
    (LABS["rooms"]["lab_ne"], 7, 12, 374, 57, 58, "za_mm35_griselle"), (LABS["rooms"]["rest"], 10, 10, 375, 58, 59, "za_mm35_griselle"),
]
for _k, (_m, _x, _y, _pid, _lo, _hi, _flag) in enumerate(_ZA_STREET):
    _add_person(_m, *(_street if id(_m) in _SEEDS else _near_open)(_m, _x, _y), {
        "text": "Wild " + _wzname(_pid), "action": "EVENT", "_look": "mon:%d" % _pid, "color": "RED",
        "condition": [ZA_GO, _flag, "world:kalos_story:wz_alpha:0:%d" % _k],
        "event": {"world": "kalos_story", "wild": [[_pid, 1, _lo, _hi]], "wz_alpha": [0, _k],
                  "lines": ["(A wild %s! It's seen you, too...)" % _wzname(_pid)]}})
