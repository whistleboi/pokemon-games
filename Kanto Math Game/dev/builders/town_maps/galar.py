"""Galar's walkable maps (12-06, the pilot): Pokemon Shield's own ground and models at 2 m a tile (rooms 1 m), live 3D.

The layout comes from galar_geo.json, which kanto_handoff/galar_rom_tools/galar_import.py writes from Jordan's own Shield
file (the walk grid from the game's own floor / wall collision; doors from its warps, paired both ways; people with their
spot at every story stage; signs, triggers, items) and each map's live 3D scene (assets/3d/galar, "sw_ground/<scene>.png").
This file adds what the file can't say in our words: who each person is and what they say, what each door opens, the
story. People are fan-made 2D sheets (dev/builders/galar_people.py, gl_*.png); stand-ins (kx_ townsfolk) are listed in
STAND_INS until Jordan's sheets come (questions/GALAR.md 11). Plan: kanto_handoff/ROADMAP_GALAR.md.

Map keys: Galar's menu-era area keys (POSTWICK, GALAR_ROUTE_1, WEDGEHURST, GALAR_ROUTE_2, SLUMBERING_WEALD), so the walked
maps take their place; Route 2's lakeside strip is a map of its own (GALAR_ROUTE_2_LAKESIDE).

The pilot (Sword / Shield's opening, in our words): you wake in Postwick; Mum sends you out - Hop is waiting, his brother
Leon (the Champion) comes home today; along Route 1 to Wedgehurst station, where Leon steps off the train to a crowd;
back to Postwick, where in Hop's garden Leon lets you pick your first partner (Grookey, Scorbunny or Sobble); Hop picks
the one weak to yours and battles you.
Batch 1 (12-06; Bulbapedia's walkthrough parts 1-2): a crash - the Wooloo has broken the Slumbering Weald's gate and run
in; you and Hop follow it through the mist (three wild Pokemon on the way), a Pokemon you can't touch fights you in the
fog (src/world/galar_story.py), you black out and Leon brings you home. Next day Leon and Sonia at Wedgehurst's lab (the
Pokedex), Route 2 (Leon's 20 Poke Balls, three trainers), Professor Magnolia's house: Hop's second battle, Leon's
endorsement, the Wishing Stars - the Dynamax Band next morning; Hop's TM at the station, Mum's goodbye, the train (on to
the Wild Area, its menu till batch 2). Flags gl_*; events src/world/story_events.py (galar_*).
Batch 2: the Wild Area south, Motostoke (sign-up, Team Yell, the opening ceremony, Hop). Batch 3: Route 3, the Galar Mine
(Bede), Route 4 (Milo), Turffield and its Gym (the mission field, Milo on the pitch: rooms named gym* take the walked-Gym
flow, gym_lobby.leader_in_room).
"""
import json
import os
import sys

sys.path.insert(0, os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")))
from src.world import story_events as _se   # noqa: E402 (a person's event written out from its key: story_events.EVENTS)

GEO = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "galar_geo.json"), encoding="utf-8"))
# Shield's own camera angles per map (12-06, Jordan: "I want to use their angles ... 13m for towns, routes, rooms, caves,
# woods", rooms as now): kanto_handoff/galar_rom_tools/swcams.py export -> galar_cams.json; live3d.zone_cam reads "cam".
_CAMS_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "galar_cams.json")
CAMS = json.load(open(_CAMS_PATH, encoding="utf-8")) if os.path.exists(_CAMS_PATH) else {}
LETTERS = "ABCEFGHIJKLMOPQRSTUVWYZ"          # (building letters: not D, N or X)
OPEN = '.",s'
STARTED = "received_starter_galar"
KEYS = {"ROUTE_1": "GALAR_ROUTE_1", "ROUTE_2": "GALAR_ROUTE_2", "ROUTE_2_LAKESIDE": "GALAR_ROUTE_2_LAKESIDE",
        "WILD_AREA_SOUTH": "WILD_AREA", "ROUTE_3": "GALAR_ROUTE_3", "ROUTE_4": "GALAR_ROUTE_4",
        "ROUTE_5": "GALAR_ROUTE_5", "GALAR_MINE_2": "GALAR_MINE_NO_2", "ROUTE_6": "GALAR_ROUTE_6",
        "ROUTE_7": "GALAR_ROUTE_7", "ROUTE_8": "GALAR_ROUTE_8", "ROUTE_9_TUNNEL": "GALAR_ROUTE_9_TUNNEL",
        "CIRCHESTER_BAY": "GALAR_ROUTE_9", "ROUTE_10": "GALAR_ROUTE_10"}   # (geo key -> map key where the plain name is taken)

# The cast's sheets (gl_*.png: dev/builders/galar_people.py).
HOP, LEON, SONIA = "sheet:gl_hop.png", "sheet:gl_leon.png", "sheet:gl_sonia.png"
MAGNOLIA = "sheet:gl_magnolia.png"   # (Jordan's Gemini sheet 12-08)
ROSE = "sheet:gl_rose.png"
# League staff: Jordan's Gemini sheet (12-08); stand-ins till their sheets (PEOPLE_LOOKS.md): the railway, Ball Guy.
BEDE, YELL, STAFF = "sheet:gl_bede.png", "sheet:gl_yell_m.png", "sheet:gl_league_staff.png"   # (Bede, Team Yell: Jordan's sheets 12-06)
RAILMAN, BALL_GUY = "sheet:kx_worker_2.png", "sheet:g5_ball_guy.png"   # (Ball Guy: Jordan's Gemini sheet, Gen 5 cut, 12-08)
BALL = "sheet:b2_item_ball.png"
# Stand-ins till Jordan's sheets (the file's model -> our look); kx_ = Kalos's fan townsfolk.
STAND_INS = {
    "tr0000_00_mother": "sheet:b2_mom.png",   # (12-08 Jordan: the player's Mum walks on Black 2's Mom in every region)
    "tr0006_00_rivalMother": "sheet:g5_hops_mum.png",   # (Hop's mum: Jordan's Gemini sheet, 12-08)
    "tr0145_00_infantM": "sheet:kx_preschooler_m.png", "tr0146_00_infantF": "sheet:kx_preschooler_f.png",
    "tr0147_00_childrenM": "sheet:kx_schoolboy.png", "tr0148_00_childrenF": "sheet:kx_schoolgirl.png",
    "tr0149_00_youngM": "sheet:kx_man_1.png", "tr0150_00_youngF": "sheet:kx_woman_1.png",
    "tr0151_00_middleM": "sheet:kx_man.png", "tr0152_00_middleF": "sheet:kx_woman.png",
    "tr0153_00_oldM": "sheet:kx_gentleman.png", "tr0154_00_oldF": "sheet:kx_lady.png",
    "tr0155_00_muscle": "sheet:kx_blackbelt.png", "tr0042_00_breederM": "sheet:gl_breeder_m.png",
    "tr0138_00_pc": "sheet:kx_nurse.png", "tr0142_00_clerkM": "sheet:kx_clerk.png",
    "tr0035_00_waiter": "sheet:kx_butler.png", "tr0051_00_women": "sheet:kx_stylist.png",
    "tr0048_00_angler": "sheet:kx_fisher.png", "tr0049_00_wondervogel": "sheet:kx_hiker.png",
    "tr0043_00_breederF": "sheet:gl_breeder_f.png", "tr0024_00_leagueStaffM": "sheet:gl_league_staff.png",
    "tr0050_00_backpacker": "sheet:kx_backpacker.png",
    # (12-07, the Centers' last eight: Jordan's Sword / Shield sheets where he has one, else an older game's class - Jordan:
    #  "suitable stand-in overworld trainer classes from older gens")
    "tr0045_00_backpacker": "sheet:kx_backpacker.png", "tr0029_00_miniskirt": "sheet:kx_lass.png",
    "tr0056_00_dancerF": "sheet:gl_dancer_f.png", "tr0060_00_railroadman": "sheet:kx_worker_2.png",
    "tr0040_00_workerM": "sheet:pt_workman.png", "tr0022_00_yellM": "sheet:gl_yell_m.png",
    "tr0046_00_gentleman": "sheet:gl_gentleman.png", "tr0039_00_police": "sheet:pt_policeman.png",
}
_WA_LOOK_NAME = {"tr0048_00_angler": "Fisher", "tr0049_00_wondervogel": "Hiker", "tr0043_00_breederF": "Pokemon Breeder",
                 "tr0024_00_leagueStaffM": "League staff"}
# Hop's first battle (Wooloo Lv 3, then the starter weak to yours, Lv 5: Bulbapedia's walkthrough, part 1; the same as
# story_events galar_hop_battle).
HOP_BATTLE = {"flag": "gl_hop_battled", "heal": True, "battle": {
    "name": "{rival_name}", "class": "PKMN_TRAINER", "sprite": "{rival_character}", "team": [831, 810], "levels": [3, 5],
    "team_choice": {"810": [831, 816], "813": [831, 810], "816": [831, 813]}, "rewards": {"balls": 5},
    "dialogue": {"player_won": ["Hop: Aw, no way! You're a natural - Lee was right about you!"],
                 "player_lost": ["Hop: Yes! My first win! Don't worry, mate - you'll get me next time."]}}}
MUM, HOPS_MUM = STAND_INS["tr0000_00_mother"], STAND_INS["tr0006_00_rivalMother"]

# What townsfolk say (our words), by the file's look; a second line for a second person of the same look.
CHAT = {
    "tr0145_00_infantM": ["I'm gonna be Champion like Leon when I grow up!", "Wooloo are soooo fluffy!"],
    "tr0146_00_infantF": ["Leon's Charizard is the coolest Pokemon in the whole world!", "Do you have a Pokemon? Can I see?"],
    "tr0147_00_childrenM": ["Every kid in Galar wants an endorsement for the Gym Challenge.", "I watched Leon's match on telly three times!"],
    "tr0148_00_childrenF": ["The Wild Area's past the station. Grown-ups say it's full of strong Pokemon!",
                            "The Pokemon Center here sells stuff too - the counter's on the right."],
    "tr0149_00_youngM": ["Galar loves its Pokemon battles. Stadiums in every big city!", "The train from Wedgehurst goes all the way to Motostoke."],
    "tr0150_00_youngF": ["Professor Magnolia lives up on Route 2. She studies Dynamax!", "The Champion grew up just down the road in Postwick, you know."],
    "tr0151_00_middleM": ["Postwick's sheep farms go back generations. Wooloo wool's the best in Galar.", "Fine weather for a walk on Route 1."],
    "tr0152_00_middleF": ["My Yamper always barks at the trains. Silly thing.", "Have you tried the boutique? Very fashionable."],
    "tr0153_00_oldM": ["When I was young, there were no stadiums. Just Trainers and the open fields.", "The Slumbering Weald? Best stay well clear of it."],
    "tr0154_00_oldF": ["Wedgehurst's a quiet town, but we love a good battle on the telly.", "There's an old tale about a hero and two great Pokemon..."],
    "tr0155_00_muscle": ["Training's all about the basics. Run, battle, eat, sleep!"],
    "tr0042_00_breederM": ["Raising Pokemon is all about patience. And a good brush."],
}
# CHAT's place talk is Wedgehurst's; the other towns have their own for those looks (12-15).
TOWN_CHAT = {
    "MOTOSTOKE": {
        "tr0148_00_childrenF": ["The Wild Area's right outside town. Grown-ups say it's full of strong Pokemon!",
                                "I want to ride the big lift again!"],
        "tr0149_00_youngM": ["Galar loves its Pokemon battles. Stadiums in every big city!", "The whole city runs on steam. Brilliant, isn't it?"],
        "tr0150_00_youngF": ["The Gym Challenge opens right here, in Motostoke Stadium!", "Kabu's Fire Pokemon have sent plenty of Challengers home."],
        "tr0151_00_middleM": ["These gears have turned since my grandad's day.", "The trains bring in new faces every day."],
        "tr0153_00_oldM": ["When I was young, there were no stadiums. Just Trainers and the open fields.", "All this steam does wonders for my old joints."],
        "tr0154_00_oldF": ["Such a busy city! I do love a good battle on the telly, though.", "There's an old tale about a hero and two great Pokemon..."]},
    "TURFFIELD": {
        "tr0149_00_youngM": ["Galar loves its Pokemon battles. Stadiums in every big city!", "Milo's the strongest farmer I know. The kindest, too."],
        "tr0150_00_youngF": ["Have you seen the giant picture on the hillside? Nobody's sure who made it."],
        "tr0151_00_middleM": ["Good soil, good rain, good crops. That's Turffield.", "The standing stones were here long before the farms."]},
    "STOW_ON_SIDE": {
        "tr0148_00_childrenF": ["There's something new at the market every day!", "The old mural's up at the top of the steps."]},
    "CIRCHESTER": {
        "tr0149_00_youngM": ["Galar loves its Pokemon battles. Stadiums in every big city!", "Snow again! It's always snow here."],
        "tr0150_00_youngF": ["The Hero's Bath is an old hot spring. Pokemon love it!", "Wrap up warm! It's colder still out on Route 9."],
        "tr0153_00_oldM": ["When I was young, there were no stadiums. Just Trainers and the open fields.", "These old stone houses have seen many a winter."]},
}


def _say(text, *lines, **kw):
    out = {"text": text, "action": "EVENT", "event": {"lines": list(lines)}}
    out.update(kw)
    return out


def _ev(text, look, event, cond=(), **kw):
    key = None
    if isinstance(event, str):   # (a story_events key: its data, as a person's event must be a dict; the key kept as
        key, event = event, json.loads(json.dumps(_se.EVENTS[event]))   #  _from_event, for the events check)
    out = {"text": text, "action": "EVENT", "_look": look, "event": event, "condition": list(cond)}
    if key:
        out["_from_event"] = key
    out.update(kw)
    return out


def _picture(g):
    return {"_picture": {"f": "sw_ground/%s.png" % g["scene"], "at": list(g["scene_at"]), "px": 32},
            "_buildings_in_picture": True, "_signs_in_picture": True, "_shadows": True}


def _base(key, room=False):
    g = GEO[key]
    m = {"art": [list(r) for r in g["rows"]], "exits": {}, "buildings": {}, "roofs": _picture(g), "signs": [],
         "people": [], "edge_to": {}}
    if CAMS.get(key):
        m["cam"] = {k: v for k, v in CAMS[key].items()}
        for z in m["cam"].get("zones", []):
            z.pop("name", None)
    if room:
        m["theme"] = "room"
    return m


def _open(m):
    return [(x, y) for y, r in enumerate(m["art"]) for x, c in enumerate(r) if c in OPEN]


def _add(m, x, y, opt):
    """Someone on the map at (x, y) (or the nearest open tile), slotted in the reading order the walker pairs them by."""
    if not (0 <= y < len(m["art"]) and 0 <= x < len(m["art"][0]) and m["art"][y][x] in OPEN):
        x, y = min(_open(m), key=lambda t: abs(t[0] - x) + abs(t[1] - y))
    ns = sorted((b, a) for b, r in enumerate(m["art"]) for a, c in enumerate(r) if c == "N")
    i = sum(1 for t in ns if t < (y, x))
    m["art"][y][x] = "N"
    m["people"].insert(i, opt)


SWORD, SHIELD = "world:galar_story:version_sword", "world:galar_story:version_shield"   # (the version pick, Jordan 12-06)


def _ver(opt, side):
    """opt (or each one of a list) only on that version's saves: SWORD or SHIELD."""
    if isinstance(opt, list):
        return [_ver(o, side) for o in opt]
    o = dict(opt)
    c = o.get("condition") or []
    o["condition"] = (list(c) if isinstance(c, list) else [c]) + [side]
    return o


def _both(sword, shield):
    """A spot that differs by version: Sword's option(s), then Shield's."""
    return _ver(sword if isinstance(sword, list) else [sword], SWORD) + _ver(shield if isinstance(shield, list) else [shield], SHIELD)


def _door(m, x, y, kind, room, letters):
    """A one-row building round a door tile: its inside is room."""
    m["art"][y][x] = "D"
    L = next(letters)
    for xx in (x - 1, x + 1):
        if 0 <= xx < len(m["art"][0]) and m["art"][y][xx] == "c":
            m["art"][y][xx] = L
    m["buildings"][L] = kind
    m.setdefault("inside", {})["%d,%d" % (x, y)] = room


def _link(a_key, a, b_key, b, chars=None):
    """Join two maps that meet in the file's world on one line (above / below or side by side): every tile open on both
    sides. chars: the two exit letters (a's, b's) where the usual ones are taken on a map."""
    ga, gb = GEO[a_key], GEO[b_key]
    (ax, az), (bx, bz) = ga["origin"], gb["origin"]
    if az + ga["h"] == bz:
        pairs = [((x, ga["h"] - 1), (x + ax - bx, 0), "v", "^") for x in range(ga["w"])]
    elif bz + gb["h"] == az:
        pairs = [((x, 0), (x + ax - bx, gb["h"] - 1), "^", "v") for x in range(ga["w"])]
    elif ax + ga["w"] == bx:
        pairs = [((ga["w"] - 1, y), (0, y + az - bz), ">", "<") for y in range(ga["h"])]
    elif bx + gb["w"] == ax:
        pairs = [((0, y), (gb["w"] - 1, y + az - bz), "<", ">") for y in range(ga["h"])]
    else:
        raise ValueError("%s and %s don't meet" % (a_key, b_key))
    if chars:
        pairs = [(t1, t2) + tuple(chars) for t1, t2, _ca, _cb in pairs]
    n = 0
    for (x1, y1), (x2, y2), ca, cb in pairs:
        if 0 <= x2 < gb["w"] and 0 <= y2 < gb["h"] and a["art"][y1][x1] in OPEN and b["art"][y2][x2] in OPEN:
            a["art"][y1][x1], b["art"][y2][x2] = ca, cb
            a["edge_to"]["%d,%d" % (x1, y1)] = [x2, y2]
            b["edge_to"]["%d,%d" % (x2, y2)] = [x1, y1]
            n += 1
    assert n, "%s / %s: no open tile on the shared line" % (a_key, b_key)
    a["exits"][ca], b["exits"][cb] = KEYS.get(b_key, b_key), KEYS.get(a_key, a_key)


OUTSIDE = ("POSTWICK", "WEDGEHURST", "ROUTE_2", "WILD_AREA_SOUTH", "MOTOSTOKE", "TURFFIELD", "ROUTE_5", "HULBURY",
           "HAMMERLOCKE", "STOW_ON_SIDE", "BALLONLEA", "CIRCHESTER", "SPIKEMUTH", "ROUTE_10", "WYNDON",
           "SLUMBERING_WEALD")


def _room(key, out_xy, links=()):
    """A room: its door back outside ("v" -> OUT at the town's door) and its stairs to other rooms (ROOM:name)."""
    m = _base(key, room=True)
    chars = iter("^<>ghijkqr")
    seen = set()
    for d in GEO[key]["doors"]:
        if (d["x"], d["y"]) in seen:
            continue
        seen.add((d["x"], d["y"]))
        if d.get("to") in OUTSIDE:
            m["art"][d["y"]][d["x"]] = "v"
            m["exits"]["v"] = "OUT:%d,%d" % out_xy
        elif d.get("to") in dict(links):
            ch = next(chars)
            m["art"][d["y"]][d["x"]] = ch
            m["exits"][ch] = "ROOM:" + dict(links)[d["to"]]
    return m


def _cuts(m, x, y, r=14):
    """True when someone standing at (x, y) would split the walkable tiles around it (within r tiles): its open
    neighbours no longer reach each other. Exits and doors count as ground to walk around, not through."""
    rows = m["art"]
    h, w = len(rows), len(rows[0])

    def ok(a, b):
        return 0 <= b < h and 0 <= a < w and rows[b][a] in OPEN and (a, b) != (x, y) and abs(a - x) <= r and abs(b - y) <= r
    nb = [(x + dx, y + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)) if ok(x + dx, y + dy)]
    if len(nb) < 2:
        return False
    seen, todo = {nb[0]}, [nb[0]]
    while todo:
        a, b = todo.pop()
        for t in ((a + 1, b), (a - 1, b), (a, b + 1), (a, b - 1)):
            if t not in seen and ok(*t):
                seen.add(t)
                todo.append(t)
    return any(t not in seen for t in nb[1:])


def _walk_round(m, x, y):
    """A door the file puts mid-trail, where the trail only touches corners: open the corner tiles beside it so the
    ground on either side joins without stepping on the door (you walk in beside it - the Weald's gate; 12-07)."""
    rows = m["art"]
    for dx, dy in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
        if not _cuts(m, x, y):
            return
        a, b = x + dx, y + dy
        if 0 <= b < len(rows) and 0 <= a < len(rows[0]) and rows[b][a] not in OPEN and                 rows[y][a] in OPEN + "N" and rows[b][x] in OPEN + "N":
            rows[b][a] = "."


def _folk(m, key, skip=()):
    """The file's townsfolk at their everyday spot (the last story stand before the pilot's end), each with a line."""
    used = {}
    for p in GEO[key]["people"]:
        if p["name"] in skip or p.get("who") or p["look"] not in STAND_INS or p["look"] not in CHAT:
            continue
        st = [s for s in p["stages"] if s["arg"] <= 200 and s["x"] >= 0]
        x, y = (st[-1]["x"], st[-1]["y"]) if st else (p["x"], p["y"])
        if x < 0 or y < 0:
            continue
        if _cuts(m, x, y):   # (never in the one-tile gap a path runs through: Wedgehurst's lane to Route 2; 12-07)
            x, y = next(t for t in sorted(_open(m), key=lambda t: abs(t[0] - x) + abs(t[1] - y)) if not _cuts(m, *t))
        lines = TOWN_CHAT.get(key, {}).get(p["look"]) or CHAT[p["look"]]
        n = used.get(p["look"], 0)
        used[p["look"]] = n + 1
        _add(m, x, y, _say("Townsperson", lines[n % len(lines)], _look=STAND_INS[p["look"]], no_tag=True))


def _door_of(key, to):
    return next((d["x"], d["y"]) for d in GEO[key]["doors"] if d.get("to") == to)


def _ball(m, x, y, flag, gift, name):
    """An item ball where the file has one (its contents: Bulbapedia's walkthrough, matched to the spot it describes)."""
    _add(m, x, y, {"text": "Item ball", "action": "EVENT", "no_tag": True, "_look": BALL, "flag_condition": "not " + flag,
                   "event": {"lines": ["You found %s!" % name], "gift_item": gift, "flag": flag}})


def _trainers(m, spots, sight=3, water=()):
    """Trainers standing where the route has them: [(x, y, name in the area's trainer_pool, facing)]. Names in water:
    Swimmers out on the water ("o") where Shield has them, not moved to the shore (G2 12-14)."""
    rows = m["art"]
    moves = dict(m.get("moves") or {})
    placed = []
    for x, y, name, face in spots:
        if rows[y][x] not in OPEN and not (name in water and rows[y][x] == "o"):
            x, y = min(_open(m), key=lambda t: abs(t[0] - x) + abs(t[1] - y))
        rows[y][x] = "X"
        placed.append((y, x, name))
        moves["%d,%d" % (x, y)] = {"m": "face", "d": face, "s": sight}
    m["trainer_spots"] = [n for _y, _x, n in sorted(placed)]
    m["moves"] = moves


def _cast(sheet, at, lines, **kw):
    out = {"sheet": sheet, "from": list(at), "to": "player", "lines": list(lines)}
    out.update(kw)
    return out


# ============================================================================================================== Postwick
PW = _base("POSTWICK")
_letters = iter(LETTERS)
HOME_DOOR, HOP_DOOR = _door_of("POSTWICK", "PLAYER_HOUSE"), _door_of("POSTWICK", "HOP_HOUSE")
_door(PW, *HOME_DOOR, "home", "home", _letters)
_door(PW, *HOP_DOOR, "house", "hop_house", _letters)
PW["rooms"] = {
    "home": _room("PLAYER_HOUSE", HOME_DOOR),
    "hop_house": _room("HOP_HOUSE", HOP_DOOR, {"HOP_HOUSE_2F": "hop_2f"}),
    "hop_2f": _room("HOP_HOUSE_2F", HOP_DOOR, {"HOP_HOUSE": "hop_house"}),
}
# (the 2F's stairs back down: the file's warp names HOP_HOUSE)
_r = PW["rooms"]
_add(_r["home"], 17, 8, [
    _say("Mum", "Mum: Morning, love! Hop's been by already - he's waiting for you outside.",
         "Mum: His brother Leon's coming home today. The Champion himself! Off you go and meet him with Hop.",
         _look=MUM, condition=["not:gl_hop_met"]),
    _say("Mum", "Mum: Leon's train gets into Wedgehurst soon. Route 1 is just north of the village!", _look=MUM,
         condition=["gl_hop_met", "not:" + STARTED]),
    _say("Mum", "Mum: You gave me such a fright! Leon carried the pair of you home from the Weald last night.",
         "Mum: He's waiting for you at the research lab in Wedgehurst. Go on - and stay out of that forest!", _look=MUM,
         condition=["gl_weald_done", "not:gl_pokedex"]),
    {"text": "Mum", "action": "HEAL", "_look": MUM, "condition": [STARTED]},
])
_add(_r["hop_house"], 3, 4, [
    _say("Hop's mum", "Hop's mum: Leon's home at last! Hop's been bouncing off the walls all week.", _look=HOPS_MUM,
         condition=["not:" + STARTED]),
    _say("Hop's mum", "Hop's mum: Both of you with your own Pokemon now! Look after each other out there.", _look=HOPS_MUM,
         condition=[STARTED]),
])
_add(_r["hop_house"], 20, 4, _say("Hop's grandad", "Grandad: Leon's trophies take up half the house. Mind you don't knock any over!",
                                 _look="sheet:g5_hops_grandad.png"))   # (Jordan's Gemini sheet, 12-08)
_add(_r["hop_2f"], 12, 4, _say("Hop's gran", "Gran: Hop dreams of beating his brother one day. He's got a long way to go!",
                              _look="sheet:g5_hops_gran.png"))   # (Jordan's Gemini sheet, 12-09)
_r["home"]["scenes"] = [
    {"trigger": "enter", "condition": ["not:gl_woke"], "flag": "gl_woke", "cast": [],
     "call": ["(Morning in Postwick. On the telly downstairs, Champion Leon lifts another trophy to a roaring crowd.)"]},
]

# Hop: waiting outside your house, then gone ahead to Wedgehurst; back in his garden for the starters, then by his gate.
PW["scenes"] = [
    {"trigger": {"zone": [HOME_DOOR[0] - 2, HOME_DOOR[1], HOME_DOOR[0] + 5, HOME_DOOR[1] + 5]},
     "condition": ["not:gl_hop_met"], "flag": "gl_hop_met",
     "cast": [{"sheet": "gl_hop.png", "from": [8, 21], "to": "player", "stay": True,
               "lines": ["Hop: There you are! Took your time, mate!",
                         "Hop: Lee's train gets into Wedgehurst any minute. The Champion, coming home - let's go and meet him!",
                         "Hop: Route 1's up the top of the village. Race you there!"],
               "leave": [24, 0]}]},
    {"trigger": "enter", "condition": ["gl_leon_arrived", "not:gl_garden"], "flag": "gl_garden", "cast": [],
     "call": ["(Back in Postwick. Leon heads for Hop's garden, a big grin on his face.)"]},
    {"trigger": {"zone": [26, 8, 33, 13]}, "condition": ["gl_leon_arrived", "not:" + STARTED], "flag": "gl_gift_shown",
     "cast": [{"sheet": "gl_leon.png", "from": [29, 10], "to": "player", "stay": True,
               "lines": ["Leon: Right then! I've brought something back for the two of you.",
                         "Leon: Three Pokemon, all from Galar: Grookey, Scorbunny and Sobble. One each - and you choose first!"],
               "then": "event:galar_starter"}]},
    {"trigger": "enter", "condition": [STARTED, "not:gl_hop_battled", "not:gl_hop_battle_on"], "flag": "gl_hop_battle_on",
     "cast": [{"sheet": "gl_hop.png", "from": [24, 12], "to": "player", "stay": True,
               "lines": ["Hop: Then I'll take this one! It's weak to yours - but I'll still beat you, just watch!",
                         "Hop: Come on, our first ever battle! Lee, watch this!"],
               "then": "event:galar_hop_battle"}]},
    # (batch 1: the crash - the Wooloo that kept butting the Weald's gate has broken through; Bulbapedia, part 1)
    {"trigger": "enter", "condition": ["gl_hop_battled", "not:gl_weald_open"], "flag": "gl_weald_open",
     "cast": [_cast("gl_hop.png", (24, 12), ["(CRASH! Something smashes at the far end of the village.)",
                                              "Hop: That came from by your house - the gate to the Slumbering Weald!",
                                              "Hop: It's wide open, and the Wooloo that kept butting it is gone. It's run in!",
                                              "Hop: We can't leave it in there. Come on!"], leave=[3, 25])]},
]
_add(PW, 29, 10, [
    _ev("Leon", LEON, {"starter": "GALAR"}, ["gl_leon_arrived", "not:" + STARTED]),
    _say("Leon", "Leon: Let's see what you two can do with your new partners!", _look=LEON,
         condition=[STARTED, "not:gl_weald_open"]),
])
_add(PW, 31, 10, [
    _say("Mum", "Mum: Leon's home! Go on, love - he's got a surprise for you both.", _look=MUM,
         condition=["gl_leon_arrived", "not:" + STARTED]),
    _say("Mum", "Mum: Your very own Pokemon! I'm so proud. Come home whenever you need a rest.", _look=MUM,
         condition=[STARTED]),
])
_add(PW, 31, 11, _say("Hop's mum", "Hop's mum: Two Trainers from Postwick! Galar had better watch out.", _look=HOPS_MUM,
                      condition=["gl_leon_arrived"]))
_add(PW, 24, 12, [
    _say("Hop", "Hop: Took your time! Lee's train's due - Wedgehurst, up Route 1!", _look=HOP,
         condition=["gl_hop_met", "not:gl_leon_arrived"]),
    _say("Hop", "Hop: Lee's got something for us in the garden - go on, you first!", _look=HOP,
         condition=["gl_leon_arrived", "not:" + STARTED]),
    _ev("Hop", HOP, HOP_BATTLE, [STARTED, "not:gl_hop_battled"]),

])
_add(PW, 25, 9, _say("Boy", "My dad says Leon used to train his Charmander right here in the fields!",
                     _look=STAND_INS["tr0145_00_infantM"], no_tag=True))
_add(PW, 19, 17, _say("Farmer", "Mind the Wooloo! They wander all over the village roads.",
                      _look=STAND_INS["tr0151_00_middleM"], no_tag=True))
# The Slumbering Weald's gate (the file's z_t0101_GATE): shut till the crash after Hop's first battle. Its warp (2, 26).
for _x, _y in ((7, 23), (5, 24), (4, 25)):   # (the trail to the gate runs corner to corner in the file's grid: a step
    PW["art"][_y][_x] = "."                   #  between each, so it can be walked four ways)
_wx, _wy = _door_of("POSTWICK", "SLUMBERING_WEALD")
PW["art"][_wy][_wx] = "g"
PW["exits"]["g"] = "SLUMBERING_WEALD"
_walk_round(PW, _wx, _wy)
_wg = [(x, y) for x, y in _open(PW) if x <= 4 and y >= 24] + [(_wx, _wy)]
PW["barred"] = [{"tiles": [list(t) for t in _wg], "look": "unseen", "until": {"condition": ["gl_weald_open"]},
                 "lines": ["(A sign on the gate: SLUMBERING WEALD - KEEP OUT. The mist beyond is thick and still.)"]}]

# ============================================================================================================= Route 1
R1 = _base("ROUTE_1")

# =========================================================================================================== Wedgehurst
WH = _base("WEDGEHURST")
_letters = iter(LETTERS)
_wdoors = {}
for d in GEO["WEDGEHURST"]["doors"]:
    _wdoors.setdefault(d["to"], (d["x"], d["y"]))
_KIND = {"WEDGEHURST_CENTER": ("center", "center"), "WEDGEHURST_LAB": ("lab", "lab"),
         "WEDGEHURST_STATION": ("gate", "station"), "WEDGEHURST_BOUTIQUE": ("mart", "boutique"),
         "WEDGEHURST_HOUSE_1": ("house", "house_1"), "WEDGEHURST_HOUSE_2": ("house", "house_2")}
WH["rooms"] = {}
for _to, (_kind, _room_name) in _KIND.items():
    _door(WH, *_wdoors[_to], _kind, _room_name, _letters)
    WH["rooms"][_room_name] = _room(_to, _wdoors[_to])
_w = WH["rooms"]
_add(_w["center"], 9, 5, {"text": "Nurse", "action": "HEAL", "_look": STAND_INS["tr0138_00_pc"]})
_add(_w["center"], 13, 6, {"text": "Shop", "action": "SHOP", "_look": STAND_INS["tr0142_00_clerkM"]})
_add(_w["center"], 4, 7, _say("Cafe waiter", "Waiter: Every Pokemon Center in Galar has a little cafe. Do stop for a cuppa!",
                              _look=STAND_INS["tr0035_00_waiter"]))
_add(_w["center"], 6, 8, _say("Young man", "That big screen shows the Champion Cup matches. The whole town crowds in!",
                              _look=STAND_INS["tr0149_00_youngM"]))
_add(_w["center"], 13, 8, _say("Girl", "The shop counter sells Poke Balls and Potions. And you can heal for free!",
                               _look=STAND_INS["tr0148_00_childrenF"]))
_add(_w["station"], 10, 2, [
    _say("Station staff", "Staff: Trains to Motostoke run from here - Gym Challengers with an endorsement only, mind!",
         _look=STAND_INS["tr0142_00_clerkM"], condition=["not:gl_dynamax_band"]),
    _ev("Station staff", STAND_INS["tr0142_00_clerkM"], "galar_train", ["gl_dynamax_band", "not:gl_moto_in"]),
    _ev("Station staff", STAND_INS["tr0142_00_clerkM"],
        {"lines": ["Staff: The line's clear again - all aboard for Motostoke!"], "travel": "MOTOSTOKE",
         "land": ["station", 11, 12]}, ["gl_moto_in"]),
])
_add(_w["station"], 4, 5, _say("Traveller", "I came all the way from Hammerlocke to see the Champion step off the train!",
                               _look=STAND_INS["tr0149_00_youngM"]))
_add(_w["boutique"], 7, 5, _say("Boutique clerk", "Clerk: Welcome! New clothes come in once you've been on a journey or"
                                " two. Do come back!", _look=STAND_INS["tr0051_00_women"]))
_add(_w["boutique"], 5, 8, _say("Girl", "I'm getting a cap just like Leon's. Except not as big.",
                                _look=STAND_INS["tr0148_00_childrenF"]))
_add(_w["lab"], 22, 5, [
    _say("Lab notice", "(Pokemon Research Lab, Wedgehurst. Closed today - the assistant is out.)", _look="unseen",
         condition=["not:gl_weald_done"]),
    _say("Sonia", "Sonia: Gran's house is up Route 2, by the lake. Tell her I said hi - and that I AM working!",
         "Sonia: The Weald's mist... and a Pokemon your moves went straight through. I'll be reading up on that one.",
         _look=SONIA, condition=["gl_pokedex"]),
])
_add(_w["house_1"], 2, 5, _say("Woman", "My Yamper sleeps under the table all day. Then barks all night!",
                               _look=STAND_INS["tr0152_00_middleF"]))
_add(_w["house_2"], 10, 5, _say("Old woman", "Leon used to come past here every day as a boy, Charmander at his heels.",
                                _look=STAND_INS["tr0154_00_oldF"]))
_add(_w["house_2"], 6, 5, _say("Old man", "The Wild Area's beyond the station, past Route 2's lake. Wild weather, wild"
                               " Pokemon!", _look=STAND_INS["tr0153_00_oldM"]))
_folk(WH, "WEDGEHURST")
# Leon's arrival at the station (the file's MAIN_EV0060, where Route 1 comes in).
WH["scenes"] = [
    {"trigger": "enter", "condition": ["gl_hop_met", "not:gl_leon_arrived"], "flag": "gl_leon_arrived",
     "cast": [{"sheet": "gl_hop.png", "from": [9, 29], "to": "player", "stay": True,
               "lines": ["Hop: You made it! Look at the crowd - the whole town's turned out for Lee!",
                         "(The train pulls in. The station doors open, and out steps a man in a bright cape.)"]},
              {"sheet": "gl_leon.png", "from": [8, 25], "to": "player",
               "lines": ["Leon: Hop! Look at you, you've grown! And you must be the friend he never stops talking about.",
                         "Leon: Everyone, thanks for the welcome! But I've a little surprise waiting back in Postwick.",
                         "Leon: Come on, you two - to Hop's garden! I'll see you there."],
               "leave": [8, 37]},
              {"sheet": "gl_hop.png", "from": [9, 29], "to": "player",
               "lines": ["Hop: A surprise! Back to Postwick - come on!"], "leave": [8, 37]}]},
]

# Wedgehurst's items (Bulbapedia, part 2: a Rare Candy right of the lab, a Poke Doll by the boutique; Shield's hidden
# Revives - one by the rock as you leave, one at the top of Route 2's steps, inside Wedgehurst's box).
_ball(WH, 28, 24, "gl_wh_candy", {"RARE_CANDY": 1}, "a Rare Candy")
_ball(WH, 0, 13, "gl_wh_doll", {"POKE_DOLL": 1}, "a Poke Doll")
WH["hidden"] = {"24,2": "REVIVE", "31,1": "REVIVE"}
# Batch 1 in Wedgehurst: Leon at the lab with Sonia (the Pokedex); Hop's TM by the station; Mum's goodbye, the train.
_lab_in = min(_open(_w["lab"]), key=lambda t: abs(t[0] - 20) + abs(t[1] - 6))
_w["lab"]["scenes"] = [
    {"trigger": "enter", "condition": ["gl_weald_done", "not:gl_pokedex"], "flag": "gl_lab_met",
     "cast": [_cast("gl_leon.png", _lab_in, ["Leon: There you are! Feeling better? Let me introduce an old friend of mine.",
                                            "Leon: This is Sonia - Professor Magnolia's granddaughter, and her assistant."],
                    stay=True),
              _cast("gl_sonia.png", (_lab_in[0] + 2, _lab_in[1]),
                    ["Sonia: Hiya! So you're the two who wandered into the Weald. Leon's told me everything.",
                     "Sonia: Pass me your phones a sec... There! Your Rotom Phones have the Pokedex now.",
                     "Sonia: Fill it in as you meet Pokemon. And go and see my gran on Route 2 - she'll want to meet you."],
                    then="event:galar_pokedex")]},
]
WH["scenes"] += [
    {"trigger": "enter", "condition": ["gl_weald_done", "not:gl_wh_lab"], "flag": "gl_wh_lab",
     "cast": [_cast("gl_hop.png", (9, 29), ["Hop: Morning, mate! Lee's waiting at the research lab - the big building on the"
                                           " east side. Let's go!"], leave=[24, 25])]},
    {"trigger": {"zone": [3, 26, 12, 31]}, "condition": ["gl_dynamax_band", "not:gl_swift"], "flag": "gl_swift_scene",
     "cast": [_cast("gl_hop.png", (10, 27), ["Hop: There you are! Here - a present to start the Gym Challenge with.",
                                            "Hop: It's a TM. Swift never misses! See you on the train, mate!"],
                    then="event:galar_swift", leave=[7, 26])]},
]
_add(_w["station"], 6, 4, _say("Mum", "Mum: There's my Gym Challenger! I couldn't let you go without saying goodbye.",
                              "Mum: Eat properly, look after your Pokemon, and ring me from Motostoke!", _look=MUM,
                              condition=["gl_dynamax_band"]))

# ============================================================================================================= Route 2
# From Wedgehurst's east steps up to Professor Magnolia's house by the lake (Shield's z_r0201 + z_r0202): Leon's Poke Balls
# where the route starts (MAIN_EV0250), three trainers, the house (MAIN_EV0270): Hop's second battle in front of it.
R2 = _base("ROUTE_2")
_letters = iter(LETTERS)
MAG_DOOR = _door_of("ROUTE_2", "MAGNOLIA_HOUSE")
_door(R2, *MAG_DOOR, "house", "magnolia", _letters)
R2["rooms"] = {"magnolia": _room("MAGNOLIA_HOUSE", MAG_DOOR, {"MAGNOLIA_HOUSE_2": "magnolia_2"}),
               "magnolia_2": _room("MAGNOLIA_HOUSE_2", MAG_DOOR, {"MAGNOLIA_HOUSE": "magnolia"})}
_m = R2["rooms"]
_add(_m["magnolia"], 17, 3, [
    _say("Professor Magnolia", "Professor Magnolia: So you're the young Trainers who met something in the Slumbering Weald.",
         "Professor Magnolia: I study Dynamax - how Pokemon grow giant where Galar particles gather. Do stay a while.",
         _look=MAGNOLIA, condition=["not:gl_dynamax_band"]),
    _say("Professor Magnolia", "Professor Magnolia: Wishing Stars falling from the sky, right on cue. Galar is full of"
         " surprises. Good luck in the Gym Challenge!", _look=MAGNOLIA, condition=["gl_dynamax_band"]),
])
_add(_m["magnolia"], 7, 8, _say("Butler", "Butler: The Professor works late every night. Mind the books on the stairs.",
                               _look=STAND_INS["tr0153_00_oldM"]))
_add(_m["magnolia"], 18, 5, _say("Leon", "Leon: You've both earned it. Make the Gym Challenge one to remember!", _look=LEON,
                                condition=["gl_hop_battle_2", "not:gl_dynamax_band"]))
_ball(R2, 39, 62, "gl_r2_balls_3", {"balls": 3}, "3 Poke Balls")
_ball(R2, 33, 64, "gl_r2_potions", {"POTION": 2}, "2 Potions")
_ball(R2, 45, 33, "gl_r2_great", {"GREAT_BALL": 1}, "a Great Ball")
_ball(R2, 43, 30, "gl_r2_tm57", {"TM247": 1}, "TM247 (Payback)")
R2["hidden"] = {"48,39": "FRESH_WATER", "54,42": "REPEL"}
_trainers(R2, [(20, 75, "Youngster Jake", "d"), (34, 58, "Lass Lauren", "r"), (44, 46, "Youngster Benjamin", "l")])
_add(R2, 51, 41, _say("Hop", "Hop: Endorsed by Lee himself! Meet you at Wedgehurst station, mate!", _look=HOP,
                      condition=["gl_dynamax_band", "not:gl_swift"]))
R2["scenes"] = [
    {"trigger": {"zone": [1, 84, 13, 93]}, "condition": ["gl_pokedex", "not:gl_r2_balls"], "flag": "gl_r2_meet",
     "cast": [_cast("gl_hop.png", (10, 88), ["Hop: Route 2! Gran's - I mean, the Professor's - house is up by the lake."],
                    stay=True),
              _cast("gl_leon.png", (7, 89), ["Leon: Before you go - you'll want a few of these for the wild Pokemon.",
                                            "Leon: Weaken one, then throw a ball. That's all there is to it!"],
                    then="event:galar_r2_balls", leave=[50, 36]),
              _cast("gl_hop.png", (10, 88), ["Hop: Race you to the Professor's!"], leave=[50, 38])]},
    {"trigger": {"zone": [44, 35, 56, 43]}, "condition": ["gl_r2_balls", "not:gl_hop_battle_2"], "flag": "gl_r2_magnolia",
     "cast": [_cast("gl_leon.png", (50, 35), ["Leon: Professor, these two want endorsements for the Gym Challenge. I'm not"
                                             " sure they're ready.", "Leon: The Weald shook them up, after all."], stay=True),
              _cast(MAGNOLIA[6:], (51, 35), ["Professor Magnolia: Oh, Leon. Every great Trainer starts somewhere. Why not"
                                             " let them show you?"], stay=True),
              _cast("gl_hop.png", (50, 40), ["Hop: Right! A battle, here and now. Lee, watch us both!"],
                    then="event:galar_hop_battle_2")]},
    # (a zone, not "enter": back from a battle a walked route carries on as it was - its arrival scenes don't play again)
    {"trigger": {"zone": [44, 35, 56, 43]}, "condition": ["gl_hop_battle_2", "not:gl_dynamax_band"], "flag": "gl_endorsed",
     "cast": [_cast("gl_leon.png", (46, 41), ["Leon: That settles it. You both have my endorsement for the Gym Challenge!",
                                             "(Two Wishing Stars fall out of the evening sky and land at your feet.)",
                                             "Leon: Wishing Stars! The Professor can make Dynamax Bands from those.",
                                             "Leon: It's late - stay the night here. The bands will be ready by morning."],
                    then="event:galar_band")]},
]

# Route 2's lakeside: the strip along the lake's west shore, joined at its north end.
LK = _base("ROUTE_2_LAKESIDE")

# =================================================================================================== Slumbering Weald
# Through the gate at Postwick's south-west corner (Shield's a_d0101): Hop runs ahead into the thickening mist; three wild
# Pokemon on the way (MAIN_EV0140's ENCOUNT_1ST..3RD); the deepest clearing (MAIN_EV0160): the Pokemon in the fog
# (galar_weald_mist). The Weald's own mist (fog3d, Systems 12-06): it also hides the east trail end, which runs into
# nothing in the file - Shield fogs it too. The way on to a_d0102 (the deeper Weald, later in the story) is left shut.
WD = _base("SLUMBERING_WEALD")
WD["fog3d"] = {"color": [190, 202, 210], "near": 5, "far": 20}
_ex, _ey = _door_of("SLUMBERING_WEALD", "POSTWICK")
WD["art"][_ey][_ex] = "g"
WD["exits"]["g"] = "POSTWICK"
_walk_round(WD, _ex, _ey)
WD["scenes"] = [
    {"trigger": "enter", "condition": ["gl_weald_open", "not:gl_weald_in"], "flag": "gl_weald_in",
     "cast": [_cast("gl_hop.png", (63, 108), ["Hop: Wooloo! Wooloo, where are you?",
                                             "Hop: This fog's getting thicker... We'd better find it fast. Stick close!"],
                    leave=[56, 113])]},
    {"trigger": {"zone": [52, 110, 60, 116]}, "condition": ["gl_weald_in", "not:gl_weald_w1"], "flag": "gl_weald_s1",
     "cast": [_cast("gl_hop.png", (54, 113), ["Hop: Look out - something in the grass!"],
                    then="event:galar_weald_wild_1", leave=[41, 124])]},
    {"trigger": {"zone": [37, 120, 45, 128]}, "condition": ["gl_weald_w1", "not:gl_weald_w2"], "flag": "gl_weald_s2",
     "cast": [_cast("gl_hop.png", (40, 124), ["(A cry echoes through the trees...)", "Hop: Did you hear that? Another one!"],
                    then="event:galar_weald_wild_2", leave=[31, 127])]},
    {"trigger": {"zone": [27, 123, 35, 130]}, "condition": ["gl_weald_w2", "not:gl_weald_w3"], "flag": "gl_weald_s3",
     "cast": [_cast("gl_hop.png", (30, 127), ["(The cry again - louder now.)", "Hop: The Wooloo must be further in. Quick!"],
                    then="event:galar_weald_wild_3", leave=[24, 96])]},
    {"trigger": {"zone": [20, 90, 28, 99]}, "condition": ["gl_weald_w3", "not:gl_weald_mist"], "flag": "gl_weald_s4",
     "cast": [_cast("gl_hop.png", (24, 96), ["Hop: I can't see a thing in this fog...",
                                            "(A shape steps out of the mist. Its eyes shine - and it howls.)",
                                            "Hop: Wh-what is that?!"], then="event:galar_weald_mist", leave=[24, 94])]},
    {"trigger": {"zone": [20, 90, 28, 99]}, "condition": ["gl_weald_mist", "not:gl_weald_done"], "flag": "gl_weald_leon",
     "cast": [_cast("gl_leon.png", (24, 90), ["Leon: There you are! When you didn't come back, I came looking.",
                                             "Leon: The Wooloo's safe - Charizard found it. You're both all right?",
                                             "Leon: A Pokemon your moves couldn't touch, in the fog... Maybe the old stories"
                                             " are true.", "Leon: Come on. Let's get you two home."],
                    then="event:galar_weald_home")]},
]

# ======================================================================================================== Wild Area south
# Batch 2 (Bulbapedia's walkthrough, part 3): the train from Wedgehurst stops at the Wild Area Station - Wooloo on the
# tracks - so you walk to Motostoke across the southern Wild Area (one map, Shield's a_wr0101: Meetup Spot, Rolling
# Fields, Dappled Grove, Watchtower Ruins, East / West Lake Axewell, Axew's Eye, South / North Lake Miloch, Giant's Seat,
# Motostoke Riverbank). Sonia and Hop wait where the fields begin (MAIN_EV370: the Box Link); Hop waits again at the
# steps up to Motostoke. Each part has its own wild Pokemon, by the day's weather (galar_wild.py, dungeon._part_tables).
# The lakes need the Rotom Bike (later): Axew's Eye's TM stays out on its island till then.
WA = _base("WILD_AREA_SOUTH")
_letters = iter(LETTERS)
WA_STATION_DOOR = _door_of("WILD_AREA_SOUTH", "WILD_AREA_STATION")
_door(WA, *WA_STATION_DOOR, "gate", "station", _letters)
WA["rooms"] = {"station": _room("WILD_AREA_STATION", WA_STATION_DOOR)}
_ws = WA["rooms"]["station"]
_add(_ws, 10, 2, {"text": "Shop", "action": "SHOP", "_look": STAND_INS["tr0142_00_clerkM"]})
_add(_ws, 7, 2, _say("Railway staff", "Staff: The line to Motostoke's blocked by Wooloo, I'm afraid. It's a lovely walk"
                     " across the Wild Area, mind - head north and you can't miss it!", _look=RAILMAN))
_add(_ws, 9, 5, [   # (the backpacker by the door: 5 Poke Dolls, Bulbapedia part 3)
    {"text": "Backpacker", "action": "EVENT", "_look": STAND_INS["tr0050_00_backpacker"], "condition": ["not:gl_wa_dolls"],
     "event": {"lines": ["Backpacker: Some Wild Area Pokemon are far too strong to catch yet. Throw one of these and"
                         " you'll always get away!"], "gift_item": {"POKE_DOLL": 5}, "flag": "gl_wa_dolls"}},
    _say("Backpacker", "Backpacker: Dolls first, questions later. That's my motto!",
         _look=STAND_INS["tr0050_00_backpacker"], condition=["gl_wa_dolls"]),
])
_add(_ws, 3, 5, _say("Man", "The Wild Area's weather changes the Pokemon you meet. Rain brings out the water types!",
                     _look=STAND_INS["tr0155_00_muscle"]))
_add(_ws, 1, 2, _say("Girl", "Grown-ups say some Pokemon here are level 50! I'm staying by the station.",
                     _look=STAND_INS["tr0148_00_childrenF"]))
_ws["scenes"] = [
    {"trigger": {"zone": [1, 1, 12, 6]}, "condition": ["gl_train", "not:gl_wa_station"], "flag": "gl_wa_station",
     "cast": [_cast("gl_hop.png", (4, 2), ["Hop: Hang on - this isn't Motostoke! Why's the train stopped out here?"],
                    stay=True),
              _cast(RAILMAN[6:], (7, 2), ["Staff: Sorry, Challengers! A flock of Wooloo's wandered onto the tracks.",
                                         "Staff: No trains to Motostoke till they've moved on. You could always walk -"
                                         " it's just across the Wild Area!"], stay=True),
              _cast("gl_hop.png", (4, 2), ["Hop: The Wild Area! Lee's told me loads about it. Come on, mate - I'll meet"
                                          " you outside!"], leave=[10, 6])]},
]
_add(WA, 156, 246, {"text": "Pokemon Breeder", "action": "HEAL", "_look": STAND_INS["tr0043_00_breederF"],
                    "lines": ["Breeder: Your Pokemon look worn out! Let me help."]})
WA["scenes"] = [
    {"trigger": {"zone": [148, 234, 162, 248]}, "condition": ["gl_wa_station", "not:gl_wa_met"], "flag": "gl_wa_met",
     "cast": [_cast("gl_sonia.png", (156, 241), ["Sonia: There you are! I heard the trains had stopped, so I came out to"
                                                " meet you both.", "Sonia: Here - a little upgrade for your Rotom Phone."],
                    then="event:galar_box_link", stay=True),
              _cast("gl_hop.png", (155, 240), ["Hop: Motostoke's north, past the lakes. Wild Pokemon everywhere, mate -"
                                              " the strong ones roam right out in the open!", "Hop: Race you there!"],
                    leave=[154, 200]),
              _cast("gl_sonia.png", (156, 241), ["Sonia: See you in Motostoke! I'll be at the Pokemon Center."],
                    leave=[156, 249])]},
]
_add(WA, 154, 91, _say("Hop", "Hop: Motostoke's right up these steps! The stadium, the Gym Challenge - let's go!",
                       _look=HOP, condition=["gl_wa_met", "not:gl_moto_in"]))
_WA_CHAT = {"tr0048_00_angler": ["The lakes here hold all sorts. Wishiwashi, Magikarp... once I hooked a Gyarados!",
                                 "Fishing's best when it rains. The Pokemon come up for a look."],
            "tr0049_00_wondervogel": ["I've hiked every bit of the Wild Area. The Giant's Seat is the best view in Galar!",
                                      "Mind the big ones roaming outside the grass. They're far stronger than they look."],
            "tr0043_00_breederF": ["The Pokemon Dens glow when there's a Dynamax Pokemon inside. Exciting, isn't it?",
                                   "Watchtower Ruins! Nobody knows who built that old tower."],
            "tr0024_00_leagueStaffM": ["League staff, here to keep Challengers safe. Don't wander too far from the paths!",
                                       "The north half of the Wild Area opens to Challengers with a Fire Badge."]}
_used = {}
for _p in GEO["WILD_AREA_SOUTH"]["people"]:
    if _p.get("who") or _p["look"] not in _WA_CHAT or _p["name"].endswith(("REVIVE_NPC", "CAMP_KING", "BADRIVAL")):
        continue
    _n = _used.get(_p["look"], 0)
    _used[_p["look"]] = _n + 1
    _add(WA, _p["x"], _p["y"], _say(_WA_LOOK_NAME[_p["look"]], _WA_CHAT[_p["look"]][_n % 2],
                                    _look=STAND_INS[_p["look"]], no_tag=True))
# The item balls (contents from Serebii's Pokearth pages, matched to the spot each describes; the Dappled Grove's file
# ball at 19,145 has none listed there - left out).
for _x, _y, _f, _g, _nm in ((98, 255, "gl_wa_tm84", {"TM259": 1}, "TM259 (Tail Slap)"),
                            (52, 106, "gl_wa_maxrevive", {"MAX_REVIVE": 1}, "a Max Revive"),
                            (133, 151, "gl_wa_tm95", {"TM065": 1}, "TM065 (Air Slash)"),
                            (297, 192, "gl_wa_tm81", {"TM028": 1}, "TM028 (Bulldoze)"),
                            (296, 130, "gl_wa_leftovers", {"LEFTOVERS": 1}, "Leftovers"),
                            (282, 126, "gl_wa_thunder", {"THUNDER_STONE": 1}, "a Thunder Stone"),
                            (183, 43, "gl_wa_tm39", {"TM025": 1}, "TM025 (Facade)"),
                            (188, 51, "gl_wa_fire", {"FIRE_STONE": 1}, "a Fire Stone")):
    _ball(WA, _x, _y, _f, _g, _nm)
_trainers(WA, [(209, 212, "Pokemon Breeder Chloe", "l")])
WA_HIDDEN = {
    "145,186": "TINY_MUSHROOM", "145,187": "TINY_MUSHROOM", "140,235": "HONEY", "106,203": "TINY_MUSHROOM", "181,199":
    "POKE_BALLS", "226,223": "HONEY", "207,191": "POKE_BALLS", "188,167": "TINY_MUSHROOM", "193,218": "TINY_MUSHROOM",
    "107,190": "TINY_MUSHROOM", "85,222": "TINY_MUSHROOM", "152,234": "HONEY", "150,233": "POKE_BALLS", "149,234":
    "HONEY", "54,205": "TINY_MUSHROOM", "45,212": "FANCY_APPLE", "46,211": "FANCY_APPLE", "46,214": "TINY_MUSHROOM",
    "8,200": "TINY_MUSHROOM", "24,184": "FANCY_APPLE", "23,184": "FANCY_APPLE", "23,185": "FANCY_APPLE", "42,163":
    "HONEY", "22,151": "FANCY_APPLE", "23,152": "FANCY_APPLE", "23,144": "TINY_MUSHROOM", "9,185": "TINY_MUSHROOM",
    "8,185": "TINY_MUSHROOM", "40,211": "TINY_MUSHROOM", "36,215": "TINY_MUSHROOM", "37,215": "FANCY_APPLE", "27,219":
    "FANCY_APPLE", "25,202": "TINY_MUSHROOM", "40,151": "HONEY", "9,162": "PRETTY_FEATHER", "16,212": "FANCY_APPLE",
    "16,213": "FANCY_APPLE", "17,211": "FANCY_APPLE", "27,162": "FANCY_APPLE", "26,161": "FANCY_APPLE", "54,105":
    "REVIVE", "54,106": "POKE_BALLS", "22,128": "TINY_MUSHROOM", "96,98": "STARDUST", "183,135": "POKE_BALLS",
    "154,113": "REVIVE", "143,105": "PUNGENT_ROOT", "142,105": "PUNGENT_ROOT", "158,81": "REVIVE", "137,81":
    "PRETTY_FEATHER", "122,88": "TINY_MUSHROOM", "176,172": "PEARL", "169,176": "PEARL", "134,163": "PEARL", "114,137":
    "PEARL", "107,150": "PEARL", "82,151": "PUNGENT_ROOT", "81,152": "PUNGENT_ROOT", "98,132": "PUNGENT_ROOT", "99,131":
    "PUNGENT_ROOT", "69,120": "PEARL", "53,144": "PEARL", "40,190": "PEARL", "37,188": "PEARL", "38,183": "PEARL",
    "52,184": "PEARL", "71,180": "PEARL", "82,166": "TINY_MUSHROOM", "134,144": "FANCY_APPLE", "134,145": "FANCY_APPLE",
    "159,143": "PEARL", "160,145": "PEARL", "159,151": "RARE_CANDY", "135,145": "SWEET_APPLE", "244,125": "POKE_BALLS",
    "247,138": "HONEY", "196,151": "POKE_BALLS", "209,151": "PEARL", "221,172": "PEARL", "218,203": "PRISM_SCALE",
    "242,210": "PEARL", "235,193": "PEARL", "233,175": "TINY_MUSHROOM", "246,167": "PEARL", "261,144": "PEARL",
    "282,194": "REVIVE", "269,182": "PRETTY_FEATHER", "277,176": "PRETTY_FEATHER", "265,209": "PEARL", "251,187":
    "PEARL", "285,212": "PRETTY_FEATHER", "281,214": "PRETTY_FEATHER", "292,166": "POKE_BALLS", "265,154":
    "TINY_MUSHROOM", "298,155": "PRETTY_FEATHER", "285,81": "TINY_MUSHROOM", "285,82": "TINY_MUSHROOM", "271,108":
    "HONEY", "225,91": "TINY_MUSHROOM", "224,88": "REVIVE", "291,100": "POKE_BALLS", "213,79": "TINY_MUSHROOM",
    "184,106": "PEARL", "201,114": "PEARL", "241,111": "PEARL", "218,107": "PEARL", "192,56": "TINY_MUSHROOM", "205,21":
    "POKE_BALLS", "198,25": "PUNGENT_ROOT", "198,27": "PUNGENT_ROOT", "240,25": "PRETTY_FEATHER", "183,37": "REVIVE",
    "239,43": "POKE_BALLS", "216,29": "PRETTY_FEATHER"}
WA["hidden"] = WA_HIDDEN

# ============================================================================================================ Motostoke
# Batch 2 (Bulbapedia, part 4): up the steps from the Wild Area. Sonia meets you and takes you to the Pokemon Center
# (MAIN_EV0400 / 0411); Leon by the lift gives your partner's held item (0412); sign up at the stadium, where a boy in a
# hurry bumps into you (Bede); Team Yell blocks the Budew Drop Inn - two grunts, then a tag battle with Hop - till Marnie
# sends them off; a night at the inn; the opening ceremony on the pitch (Rose, Leon, the Gym Leaders); Hop's battle by
# the way to Route 3 (0525). Kabu's Gym (the file's g0101) and Route 3 are later batches.
MO = _base("MOTOSTOKE")
_letters = iter(LETTERS)
_mdoors = {}
for d in GEO["MOTOSTOKE"]["doors"]:
    if d.get("to"):
        _mdoors.setdefault(d["to"], (d["x"], d["y"]))
_MKIND = {"MOTOSTOKE_CENTER": ("center", "center"), "MOTOSTOKE_CENTER_2": ("center", "center_2"),
          "MOTOSTOKE_STADIUM": ("stadium", "stadium"), "MOTOSTOKE_INN": ("inn", "inn"),
          "MOTOSTOKE_STATION": ("gate", "station"), "MOTOSTOKE_BOUTIQUE": ("mart", "boutique"),
          "MOTOSTOKE_SALON": ("house", "salon"), "MOTOSTOKE_RESTAURANT": ("house", "restaurant")}
MO["rooms"] = {}
for _to, (_kind, _rn) in _MKIND.items():
    _door(MO, *_mdoors[_to], _kind, _rn, _letters)
    MO["rooms"][_rn] = _room(_to, _mdoors[_to], {"MOTOSTOKE_INN_HALL": "inn_hall"} if _to == "MOTOSTOKE_INN" else ())
_STADIUM = _mdoors["MOTOSTOKE_STADIUM"]
MO["rooms"]["inn_hall"] = _room("MOTOSTOKE_INN_HALL", _mdoors["MOTOSTOKE_INN"],
                                {"MOTOSTOKE_INN_ROOM_%d" % i: "inn_%d" % i for i in range(1, 5)})
for _i in range(1, 5):
    MO["rooms"]["inn_%d" % _i] = _room("MOTOSTOKE_INN_ROOM_%d" % _i, _mdoors["MOTOSTOKE_INN"],
                                       {"MOTOSTOKE_INN_HALL": "inn_hall"})
MO["rooms"]["pitch"] = _room("MOTOSTOKE_PITCH", _STADIUM)   # (no door in the file: the ceremony takes you there;
_px = next(y for y in range(len(MO["rooms"]["pitch"]["art"]) - 1, 0, -1) if MO["rooms"]["pitch"]["art"][y][103] in OPEN)
MO["rooms"]["pitch"]["art"][_px][103] = "v"   # the players' tunnel at its south end - the file's MAIN_EV0790_RETIRE - out)
MO["rooms"]["pitch"]["exits"]["v"] = "OUT:%d,%d" % _STADIUM
_mr = MO["rooms"]
# The inn's lobby and its hall: the file has no warp between them - stairs at the lobby's north-east corner and the hall's nook.
_mr["inn"]["art"][15][17] = "q"
_mr["inn"]["exits"]["q"] = "ROOM:inn_hall"
_mr["inn_hall"]["art"][1][22] = "q"
_mr["inn_hall"]["exits"]["q"] = "ROOM:inn"
for _rn in ("center", "center_2"):
    _add(_mr[_rn], 9, 5, {"text": "Nurse", "action": "HEAL", "_look": STAND_INS["tr0138_00_pc"]})
    _add(_mr[_rn], 13, 6, {"text": "Shop", "action": "SHOP", "_look": STAND_INS["tr0142_00_clerkM"]})
    _add(_mr[_rn], 4, 7, _say("Cafe waiter", "Waiter: Challengers from all over Galar stop here for a cuppa before the"
                              " ceremony!", _look=STAND_INS["tr0035_00_waiter"]))
_add(_mr["center"], 14, 9, _say("Girl", "Motostoke's built on steam! The gears turn the lifts and the whole city hums.",
                               _look=STAND_INS["tr0150_00_youngF"]))
_add(_mr["center"], 11, 9, _say("Sonia", "Sonia: Sign up at the stadium on the upper level - the lift's north of here."
                               " Good luck, you two!", _look=SONIA, condition=["gl_moto_center", "not:gl_registered"]))
_mr["center"]["scenes"] = [
    {"trigger": {"zone": [3, 7, 15, 12]}, "condition": ["gl_moto_in", "not:gl_moto_center"], "flag": "gl_moto_center_s",
     "cast": [_cast("gl_sonia.png", (11, 9), ["Sonia: Welcome to Motostoke's Pokemon Center! Every Challenger's first"
                                             " stop.", "Sonia: That Rotomi in the corner keeps your boxes, League Cards,"
                                             " Poke Jobs - all sorts."], then="event:galar_moto_center")]},
]
_add(_mr["station"], 10, 5, [
    _say("Station staff", "Staff: Trains to Wedgehurst run every hour, now the Wooloo are off the tracks!",
         _look=STAND_INS["tr0142_00_clerkM"], condition=["not:gl_ceremony"]),
    _ev("Station staff", STAND_INS["tr0142_00_clerkM"], {"lines": ["Staff: All aboard for Wedgehurst!"],
                                                        "travel": "WEDGEHURST", "land": ["station", 10, 5]},
        ["gl_ceremony"]),
])
_add(_mr["boutique"], 7, 5, _say("Boutique clerk", "Clerk: Welcome! Motostoke's latest styles, straight from the"
                                 " catwalk.", _look=STAND_INS["tr0051_00_women"]))
_add(_mr["salon"], 8, 6, _say("Stylist", "Stylist: A new look for the Gym Challenge? Come back when you've a badge or two"
                              " and we'll talk!", _look=STAND_INS["tr0051_00_women"]))
# The Battle Cafe (Yoshida's Coffee; Shield's cafe door): its Cafe Master battles once a day for a sweet prize (Galar G8,
# 12-15 - src/world/galar_sweets.py; Motostoke, Hammerlocke and Wyndon, Bulbapedia's Battle Cafe).
_add(_mr["restaurant"], 8, 2, {"text": "Cafe Master", "action": "EVENT", "_look": "sheet:gl_cafemaster.png", "event": {"world": "galar_sweets", "cafe": "motostoke"}})
_add(_mr["restaurant"], 5, 6, _say("Gentleman", "Chairman Rose built half of Galar's power plants. Motostoke owes him a lot.",
                                   _look=STAND_INS["tr0153_00_oldM"]))
# The stadium's front hall: sign-up (the receptionist), Bede on his way out; the morning after, the way to the pitch.
_add(_mr["stadium"], 23, 6, [
    _say("Receptionist", "Receptionist: Gym Challengers sign up here! Bring your endorsement.", _look=STAFF,
         condition=["not:gl_leon_item"]),
    _ev("Receptionist", STAFF, "galar_registered", ["gl_leon_item", "not:gl_registered"]),
    _say("Receptionist", "Receptionist: The opening ceremony's tomorrow morning! Rest up at the Budew Drop Inn.",
         _look=STAFF, condition=["gl_registered", "not:gl_inn_night"]),
    _say("Receptionist", "Receptionist: Good luck in the Gym Challenge! Turffield's Gym is the first.", _look=STAFF,
         condition=["gl_ceremony"]),
])
_mr["stadium"]["scenes"] = [
    {"trigger": {"zone": [19, 20, 27, 26]}, "condition": ["gl_leon_item", "not:gl_bede_met"], "flag": "gl_bede_met",
     "cast": [_cast(BEDE[6:], (23, 8), ["(A boy with curly hair strides past and almost walks into you.)",
                                       "???: Watch where you're going. Some of us have a Gym Challenge to win.",
                                       "???: Chairman Rose endorsed ME personally. Remember that."], leave=[23, 26])]},
    {"trigger": {"zone": [12, 2, 34, 22]}, "condition": ["gl_inn_night", "not:gl_ceremony"], "flag": "gl_pitch_go",
     "cast": [_cast(STAFF[6:], (25, 10), ["League staff: Challenger! The ceremony's about to start - this way, quick!"],
                    then="event:galar_to_pitch")]},
]
# The opening ceremony (the file's pitch, g0210; Bulbapedia, part 4): Chairman Rose, the Champion, the Gym Leaders - at the
# centre circle, where Shield's file stands them (CHAMPION 102,69; RIVAL 100,73; LEADER_HONO 104,73).
_mr["pitch"]["scenes"] = [
    {"trigger": "enter", "condition": ["gl_inn_night", "not:gl_ceremony"], "flag": "gl_ceremony_seen",
     "cast": [_cast(ROSE[6:], (104, 73), ["(The stands roar as the Challengers walk out onto the pitch.)",
                                          "Chairman Rose: Welcome, everyone, to the opening ceremony of the Gym"
                                          " Challenge!", "Chairman Rose: Let me introduce our Gym Leaders - and the"
                                          " unbeatable Champion, Leon!"], stay=True),
              _cast("gl_leon.png", (102, 69), ["Leon: Challengers! Beat the Gym Leaders, win the Champion Cup, and"
                                               " face me in the final. I'll be waiting!",
                                               "Leon: Now - let's all have a champion time!"], stay=True),
              _cast("gl_hop.png", (100, 73), ["Hop: Did you hear that crowd?! This is it, mate - the Gym Challenge"
                                              " starts now!"], then="event:galar_ceremony_done")]},
]
_add(_mr["inn"], 2, 8, [
    _say("Receptionist", "Receptionist: Please - these, er, fans won't let anyone near the desk!", _look=STAND_INS[
        "tr0153_00_oldM"], condition=["not:gl_yell_done"]),
    _ev("Receptionist", STAND_INS["tr0153_00_oldM"], "galar_inn_night", ["gl_yell_done", "not:gl_inn_night"]),
    _say("Receptionist", "Receptionist: Off to the stadium, Challenger! The ceremony won't wait.",
         _look=STAND_INS["tr0153_00_oldM"], condition=["gl_inn_night", "not:gl_ceremony"]),
    {"text": "Receptionist", "action": "HEAL", "_look": STAND_INS["tr0153_00_oldM"], "condition": ["gl_ceremony"]},
])
for _x, _y, _c in ((5, 18, ["gl_registered", "not:gl_yell_1"]), (6, 18, ["gl_registered", "not:gl_yell_2"]),
                   (7, 18, ["gl_registered", "not:gl_yell_3"])):
    _add(_mr["inn"], _x, _y, _say("Team Yell Grunt", "Grunt: Oi! No Challengers past this point!", _look=YELL,
                                  condition=_c))
_mr["inn"]["scenes"] = [
    {"trigger": {"zone": [2, 19, 17, 24]}, "condition": ["gl_registered", "not:gl_yell_1"], "flag": "gl_yell_s1",
     "cast": [_cast(YELL[6:], (5, 18), ["Grunt: Hold it! Team Yell's got the desk. No Challengers checking in tonight!",
                                       "Grunt: Fewer Challengers means more chance for our Marnie. Get lost!"],
                    then="event:galar_yell_1")]},
    {"trigger": {"zone": [2, 15, 17, 24]}, "condition": ["gl_yell_1", "not:gl_yell_2"], "flag": "gl_yell_s2",
     "cast": [_cast(YELL[6:], (6, 18), ["Grunt: You beat him? Lucky! Let's see you try me!"],
                    then="event:galar_yell_2")]},
    {"trigger": {"zone": [2, 15, 17, 24]}, "condition": ["gl_yell_2", "not:gl_yell_3"], "flag": "gl_yell_s3",
     "cast": [_cast("gl_hop.png", (9, 23), ["Hop: Two against one? Not on my watch! I'm with you, mate!"], stay=True),
              _cast(YELL[6:], (7, 18), ["Grunts: Two of us, two of you. Bring it!"], then="event:galar_yell_3")]},
    {"trigger": {"zone": [2, 15, 17, 24]}, "condition": ["gl_yell_3", "not:gl_yell_done"], "flag": "gl_yell_done",
     "cast": [_cast("gl_marnie.png", (13, 19), ["???: That's enough. You lot are embarrassin' me.",
                                               "???: Sorry about them. They're my fans - they get carried away.",
                                               "Marnie: I'm Marnie. Another Challenger. See you at the ceremony."],
                    leave=[9, 24]),
              _cast("gl_hop.png", (9, 23), ["Hop: Marnie... she seems all right. Shame about her fans!",
                                           "Hop: Let's check in - big day tomorrow!"], leave=[9, 24])]},
]
_add(_mr["inn_4"], 5, 4, [   # (the man in the inn's leftmost room: a Star Piece, Bulbapedia part 4)
    {"text": "Man", "action": "EVENT", "_look": STAND_INS["tr0151_00_middleM"], "condition": ["not:gl_inn_star"],
     "event": {"lines": ["Man: Gym Challengers! I love the energy. Here - take this, for luck."],
               "gift_item": {"STAR_PIECE": 1}, "flag": "gl_inn_star"}},
    _say("Man", "Man: Go get 'em, Challenger!", _look=STAND_INS["tr0151_00_middleM"], condition=["gl_inn_star"]),
])
_add(_mr["inn_1"], 5, 2, _say("Madam", "My son's a Gym Challenger! I've come to cheer him on at every stadium.",
                              _look=STAND_INS["tr0154_00_oldF"]))
_add(_mr["inn_hall"], 18, 6, _say("Young man", "The ceremony's broadcast on every telly in Galar. My nan's watching!",
                                  _look=STAND_INS["tr0149_00_youngM"]))
_folk(MO, "MOTOSTOKE")
MO["scenes"] = [
    {"trigger": {"zone": [52, 96, 60, 106]}, "condition": ["gl_wa_met", "not:gl_moto_in"], "flag": "gl_moto_in",
     "cast": [_cast("gl_sonia.png", (51, 88), ["Sonia: You made it! Welcome to Motostoke - the city of steam!",
                                              "Sonia: Come on, the Pokemon Center's just here. There's something I want"
                                              " to show you."], leave=list(_mdoors["MOTOSTOKE_CENTER"]))]},
    {"trigger": {"zone": [52, 48, 62, 53]}, "condition": ["gl_moto_center", "not:gl_leon_item"], "flag": "gl_leon_lift",
     "cast": [_cast("gl_leon.png", (57, 50), ["Leon: There you are! Off to sign up for the Gym Challenge?",
                                             "Leon: The stadium's at the top of the lift. Before you go -"],
                    then="event:galar_leon_item", leave=[56, 45])]},
    {"trigger": {"zone": [2, 39, 12, 44]}, "condition": ["gl_ceremony", "not:gl_hop_battle_3"], "flag": "gl_hop_r3",
     "cast": [_cast("gl_hop.png", (7, 42), ["Hop: There you are! Route 3's just ahead, then Turffield - the first Gym!",
                                           "Hop: But first, a battle. Let's see who's the better Challenger!"],
                    then="event:galar_hop_battle_3")]},
]
_add(MO, 56, 36, {"text": "Ball Guy", "action": "EVENT", "_look": BALL_GUY, "condition": ["not:gl_ball_guy"],
                  "event": {"lines": ["Ball Guy: Welcome, Challenger! Ball Guy's here to cheer you on! Have a ball!",
                                      "You received a Poke Ball!"], "gift_item": {"balls": 1}, "flag": "gl_ball_guy"}})
_add(MO, 8, 42, _say("Hop", "Hop: Route 3 leads to the Galar Mine, then Turffield. See you at the first Gym, mate!",
                     _look=HOP, condition=["gl_hop_battle_3"]))
for _x, _y, _f, _g, _nm in ((42, 30, "gl_mo_burnheal", {"BURN_HEAL": 3}, "3 Burn Heals"),
                            (20, 45, "gl_mo_silk", {"SILK_SCARF": 1}, "a Silk Scarf"),
                            (22, 53, "gl_mo_tm02", {"TM233": 1}, "TM233 (Pay Day)"),
                            (27, 70, "gl_mo_glasses", {"BLACK_GLASSES": 1}, "Black Glasses"),
                            (12, 73, "gl_mo_great", {"GREAT_BALL": 3}, "3 Great Balls")):
    _ball(MO, _x, _y, _f, _g, _nm)
MO["hidden"] = {"72,87": "POKE_BALLS", "52,65": "SUPER_POTION", "42,80": "NUGGET", "62,49": "PARALYZE_HEAL",
                "36,73": "REVIVAL_HERB", "69,36": "REPEL", "33,53": "X_ACCURACY", "17,50": "POKE_DOLL"}
# The Wild Area's steps and Motostoke's south gate (a warp both ways in the file).
_wx, _wy = _door_of("WILD_AREA_SOUTH", "MOTOSTOKE")
WA["art"][_wy][_wx] = "m"
WA["exits"]["m"] = "MOTOSTOKE"
_mx, _my = _mdoors["WILD_AREA_SOUTH"]
MO["art"][_my][_mx] = "q"   # (a town's ways out take the exit letters only: "m" there is a counter - the run found no way
MO["exits"]["q"] = "WILD_AREA"   #  out to the Wild Area, 12-07; the Wild Area's own side, a route map, keeps "m")

# ============================================================================================================== Route 3
# Batch 3 (Bulbapedia's walkthrough, parts 5-6): west out of Motostoke, past the factories and down into the dip, six
# trainers where Shield's file stands them; Sonia by the path (a heal and an Escape Rope); a girl at her camp (a Cheri
# Berry). The Galar Mine's two doors at the route's west end (each comes back out by its own: edge_to).
MILO = "sheet:gl_milo.png"   # (Jordan's sheet 12-06: dev/builders/galar_people.py)
R3 = _base("ROUTE_3")
R3["split"] = True   # (its west end - the TM54 ball - is reached only through the mine's second door, as in Shield)
_trainers(R3, [(75, 29, "Lass Rei", "r"), (66, 27, "Schoolgirl Hannah", "d"), (55, 17, "Schoolboy Marvin", "d"),
               (45, 26, "Schoolgirl Kayleigh", "r"), (35, 17, "Postman Tad", "d"), (19, 17, "Schoolboy Peter", "d")])
_add(R3, 50, 13, [
    {"text": "Sonia", "action": "EVENT", "_look": SONIA, "condition": ["not:gl_r3_sonia"],
     "event": {"lines": ["Sonia: Fancy meeting you here! I'm off to look at the old ruins and stones round Galar.",
                         "Sonia: Your team looks tired - let me patch them up. And take this, for the mine!"],
               "heal": True, "gift_item": {"ESCAPE_ROPE": 1}, "flag": "gl_r3_sonia"}},
    {"text": "Sonia", "action": "HEAL", "_look": SONIA, "condition": ["gl_r3_sonia"],
     "lines": ["Sonia: The Galar Mine's dark and twisty. Rest a bit before you go in!"]},
])
_add(R3, 29, 16, [
    {"text": "Camper", "action": "EVENT", "_look": STAND_INS["tr0148_00_childrenF"], "condition": ["not:gl_r3_berry"],
     "event": {"lines": ["Girl: I'm camping out with my Pokemon! Curry tastes better outdoors.",
                         "Girl: Here, I picked too many of these."], "gift_item": {"CHERI_BERRY": 1}, "flag": "gl_r3_berry"}},
    _say("Camper", "Girl: Set up camp with your Pokemon sometime - they love it!",
         _look=STAND_INS["tr0148_00_childrenF"], condition=["gl_r3_berry"]),
])
_add(R3, 85, 21, _say("Man", "Those factories run day and night. Galar's power comes from the mines, see.",
                      _look=STAND_INS["tr0155_00_muscle"], no_tag=True))
_add(R3, 89, 24, _say("League staff", "League staff: Challengers! Turffield's that way - through the Galar Mine and up"
                      " Route 4.", _look=STAFF))
_add(R3, 7, 3, _say("Woman", "The mine's just there. Mind your step - the workers battle anyone they meet!",
                    _look=STAND_INS["tr0150_00_youngF"], no_tag=True))
for _x, _y, _f, _g, _nm in ((71, 27, "gl_r3_heal", {"HEAL_BALL": 3}, "3 Heal Balls"),
                            (54, 30, "gl_r3_tm37", {"TM242": 1}, "TM242 (Beat Up)"),
                            (5, 14, "gl_r3_tm54", {"TM076": 1}, "TM076 (Rock Blast)"),
                            (11, 18, "gl_r3_super", {"SUPER_POTION": 1}, "a Super Potion")):
    _ball(R3, _x, _y, _f, _g, _nm)
R3["hidden"] = {"81,20": "BIG_MUSHROOM", "45,17": "REVIVE", "11,3": "X_DEFENSE", "55,29": "BURN_HEAL"}

# ========================================================================================================== Galar Mine
# Shield's a_d0201, drawn as a cave. Four workers; Chairman Rose's secretary watching the work; Bede at the far end -
# off to find Wishing Pieces for the Chairman - battles you before the way out to Route 4.
GM = _base("GALAR_MINE")
_trainers(GM, [(16, 47, "Worker Keith", "d"), (15, 36, "Worker Georgia", "r"), (23, 30, "Worker Sandra", "l"),
               (19, 20, "Worker Russel", "d")])
_add(GM, 9, 39, _say("Secretary", "Secretary: Chairman Rose's company owns this mine. The ore here keeps Galar's lights"
                     " on.", "Secretary: Do be careful, Challenger. The workers take their battles seriously.",
                     _look="sheet:gl_oleana.png"))
for _x, _y, _f, _g, _nm in ((17, 53, "gl_gm_great", {"GREAT_BALL": 3}, "3 Great Balls"),
                            (7, 37, "gl_gm_tm26", {"TM006": 1}, "TM006 (Scary Face)"),
                            (6, 17, "gl_gm_super", {"SUPER_POTION": 2}, "2 Super Potions"),
                            (20, 19, "gl_gm_boots", {"HEAVY_DUTY_BOOTS": 1}, "Heavy-Duty Boots")):   # (G1 12-14)
    _ball(GM, _x, _y, _f, _g, _nm)
GM["hidden"] = {"17,46": "REVIVE", "10,35": "STARDUST", "25,32": "HARD_STONE", "15,21": "ETHER", "16,18": "REVIVE",
                "28,49": "STAR_PIECE", "3,8": "STARDUST"}
_add(GM, 4, 8, _say("Bede", "Bede: The Chairman needs Wishing Pieces, and I'll be the one to find them.", _look=BEDE,
                    condition=["gl_bede_mine"]))
GM["scenes"] = [
    {"trigger": {"zone": [2, 9, 8, 13]}, "condition": ["not:gl_bede_mine"], "flag": "gl_bede_mine_s",
     "cast": [_cast(BEDE[6:], (5, 9), ["Bede: You again. Still playing at the Gym Challenge?",
                                       "Bede: I was endorsed by Chairman Rose himself. Let me show you the difference"
                                       " between us."], then="event:galar_bede_mine")]},
]
# The mine's doors: Route 3's two (each back out by its own) and Route 4's.
for _key, _m, _to, _tm in (("ROUTE_3", R3, "GALAR_MINE", GM), ("GALAR_MINE", GM, "ROUTE_3", R3),
                           ("GALAR_MINE", GM, "ROUTE_4", None)):
    for _d in GEO[_key]["doors"]:
        if _d.get("to") != _to:
            continue
        _ch = {"GALAR_MINE": "g", "ROUTE_3": "k", "ROUTE_4": "q"}[_to]
        _m["art"][_d["y"]][_d["x"]] = _ch
        _m["exits"][_ch] = KEYS.get(_to, _to)
        _back = next((b for b in GEO[_to]["doors"] if b.get("to") == _key and abs(b["x"] - _d["arrive"][0]) +
                      abs(b["y"] - _d["arrive"][1]) <= 2), None)
        if _back:
            _m["edge_to"]["%d,%d" % (_d["x"], _d["y"])] = [_back["x"], _back["y"]]

# ============================================================================================================== Route 4
# From the mine's north door up to Turffield: six trainers; Milo, Turffield's Gym Leader, out after a runaway Wooloo.
R4 = _base("ROUTE_4")
_trainers(R4, [(13, 17, "Pokemon Breeder Jaime", "d"), (18, 13, "Poke Kid Shane", "d"), (10, 4, "Poke Kid Mia", "u"),
               (27, 9, "Pokemon Breeder Bradley", "d"), (20, 3, "Poke Kid Sunny", "d"), (29, 5, "Poke Kid Rhys", "u")])
_rx, _ry = _door_of("ROUTE_4", "GALAR_MINE")
R4["art"][_ry][_rx] = "g"
R4["exits"]["g"] = "GALAR_MINE"
_add(R4, 6, 21, _say("Man", "Turffield's just up the hill. Farms as far as you can see - and Milo's Gym!",
                     _look=STAND_INS["tr0151_00_middleM"], no_tag=True))
_add(R4, 5, 31, _say("Woman", "Did you come through the mine? You look like you could use some fresh air!",
                     _look=STAND_INS["tr0150_00_youngF"], no_tag=True))
for _x, _y, _f, _g, _nm in ((2, 0, "gl_r4_silver", {"SILVER_POWDER": 1}, "Silver Powder"),
                            (34, 10, "gl_r4_beak", {"SHARP_BEAK": 1}, "a Sharp Beak"),
                            (30, 5, "gl_r4_tm07", {"TM234": 1}, "TM234 (Pin Missile)"),
                            (23, 15, "gl_r4_nest", {"NEST_BALL": 3}, "3 Nest Balls"),
                            (16, 10, "gl_r4_cleanse", {"CLEANSE_TAG": 1}, "a Cleanse Tag")):
    _ball(R4, _x, _y, _f, _g, _nm)
R4["hidden"] = {"12,11": "ETHER", "8,9": "REPEL", "1,4": "ENERGY_ROOT", "11,1": "X_ACCURACY", "32,12": "ENERGY_POWDER",
                "30,17": "RARE_CANDY", "14,6": "REVIVAL_HERB", "19,15": "PARALYZE_HEAL", "13,21": "ENERGY_POWDER",
                "21,3": "PARALYZE_HEAL"}
R4["scenes"] = [
    {"trigger": {"zone": [7, 6, 18, 12]}, "condition": ["not:gl_r4_milo"], "flag": "gl_r4_milo",
     "cast": [_cast(MILO[6:], (12, 8), ["???: Oh! Hello there. You haven't seen a Wooloo come this way, have you?",
                                       "???: It's always wandering off... There it is! Thank you kindly.",
                                       "Milo: I'm Milo, the Gym Leader in Turffield. You're a Challenger? Then I'll"
                                       " see you at the stadium!"], leave=[12, 0])]},
]

# ============================================================================================================ Turffield
# The farming town on the hill (Shield's a_0301): the stadium (sign up for Milo's Gym mission), the Pokemon Center, the
# old geoglyph on the hill west of town (Sonia, after the badge). A girl's riddle about the old stones (an Expert Belt).
# The Gym (Bulbapedia, part 6): the mission field - herd the Wooloo past Gym Trainers Samuel, Mark and Leah - then Milo
# on the pitch. The herding is built (12-10, src/world/galar_wooloo.py, below).
TF = _base("TURFFIELD")
_letters = iter(LETTERS)
_tdoors = {}
for d in GEO["TURFFIELD"]["doors"]:
    if d.get("to"):
        _tdoors.setdefault(d["to"], (d["x"], d["y"]))
TF["rooms"] = {}
for _to, (_kind, _rn) in {"TURFFIELD_STADIUM": ("stadium", "stadium"), "TURFFIELD_CENTER": ("center", "center")}.items():
    _door(TF, *_tdoors[_to], _kind, _rn, _letters)
    TF["rooms"][_rn] = _room(_to, _tdoors[_to])
_TSTAD = _tdoors["TURFFIELD_STADIUM"]
_tr = TF["rooms"]
_add(_tr["center"], 9, 5, {"text": "Nurse", "action": "HEAL", "_look": STAND_INS["tr0138_00_pc"]})
_add(_tr["center"], 13, 6, {"text": "Shop", "action": "SHOP", "_look": STAND_INS["tr0142_00_clerkM"]})
_add(_tr["center"], 4, 7, _say("Cafe waiter", "Waiter: Fresh milk from Turffield's own Moomoo... er, Wooloo farms!",
                               _look=STAND_INS["tr0035_00_waiter"]))
_add(_tr["center"], 7, 11, _say("Breeder", "Milo's Gym mission is all about Wooloo. Herd 'em gently - no rushing!",
                                _look=STAND_INS["tr0043_00_breederF"]))
# The stadium's front hall: the Gym mission's sign-up.
_add(_tr["stadium"], 18, 9, [
    _ev("Receptionist", STAFF, "galar_tf_mission", ["not:has_grass_badge"]),
    _say("Receptionist", "Receptionist: Congratulations on the Grass Badge! Hulbury's Gym is next - by way of Route 5.",
         _look=STAFF, condition=["has_grass_badge"]),
])
_add(_tr["stadium"], 7, 10, {"text": "Shop", "action": "SHOP", "_look": STAND_INS["tr0142_00_clerkM"]})
_add(_tr["stadium"], 16, 16, _say("Fan", "Milo's so strong - and he's a farmer too! He carries the hay bales himself.",
                                  _look=STAND_INS["tr0150_00_youngF"]))
# The Gym's mission field (Shield's g0102): in from the south end, by the referee; the way on to the pitch at the north end.
_tr["gym"] = _room("TURFFIELD_GYM", _TSTAD)
_gm = _tr["gym"]
_gy = next(y for y in range(len(_gm["art"]) - 1, 0, -1) if _gm["art"][y][53] in OPEN)
_gm["art"][_gy][53] = "v"
_gm["exits"]["v"] = "OUT:%d,%d" % _TSTAD
_add(_gm, 53, 286, _say("Referee", "Referee: Herd every Wooloo onto the blue mat and the straw bales will drop! Four mats"
                        " to the goal - and the Gym Trainers' Yamper will try to stop you.", _look=STAFF))
_gm["moves"], _gm["scenes"] = {}, []
for _i, (_x, _y, _nm, _f, _cls, _spr, _team, _lv, _intro, _won, _done) in enumerate((
        (57, 200, "Gym Trainer Samuel", "l", "GYM_TRAINER", "youngster.png", [829], [16],
         "Gym Trainer Samuel: These Wooloo aren't going anywhere while I'm here!", "Gym Trainer Samuel: Baa-d luck...",
         "Gym Trainer Samuel: Keep the Wooloo moving! Milo's waiting at the end."),
        (58, 161, "Gym Trainer Mark", "r", "GYM_TRAINER", "youngster.png", [406, 43], [16, 17],
         "Gym Trainer Mark: Grass types grow strong in Turffield's soil. Let me show you!", "Gym Trainer Mark: Uprooted!",
         "Gym Trainer Mark: The field gets narrower ahead. Watch the Yamper!"),
        (53, 83, "Gym Trainer Leah", "d", "GYM_TRAINER", "lass.png", [761, 43], [17, 17],
         "Gym Trainer Leah: Last one before the Leader! I won't let you through!", "Gym Trainer Leah: Milo will win for"
         " us, I just know it.", "Gym Trainer Leah: Go on - the pitch is just ahead."))):
    _fl = "gym_trainer_TURFFIELD_%d" % _i
    _add(_gm, _x, _y, {"text": _nm, "action": "EVENT", "_look": STAND_INS["tr0149_00_youngM"] if _spr == "youngster.png"
                       else STAND_INS["tr0150_00_youngF"],
                       "event": {"lines": [_intro], "flag": _fl, "battle": {
                           "name": _nm, "class": _cls, "sprite": _spr, "team": _team, "levels": _lv, "rewards": {"balls": 2},
                           "dialogue": {"player_won": [_won]}}, "done": [_done]}})
    _gm["moves"]["%d,%d" % (_x, _y)] = {"m": "face", "d": _f, "s": 4}
    _gm["scenes"].append({"who": _nm, "trigger": "sight", "approach": True, "then": "talk", "after": "home",
                          "flag": _fl + "_spotted", "flag_condition": "not " + _fl})
# The Wooloo herding (12-10, Galar's Gym puzzles; the rules in src/world/galar_wooloo.py, Bulbapedia's Turffield Stadium
# page): four stretches, each ending in Shield's blue Wooloo mat before a wall of straw bales (the file's Fence_00..03 -
# brokenfence01 8.4 m across and 1.6 deep, the last one brokenfence02, 6 deep); all the flock on the mat drops the wall.
# The Wooloo roll away as you come at them. A flock of 20, as Shield's (Jordan 12-10: "Make it 20 Wooloo like Shield"). The
# Gym Trainers' Yamper (none in the first stretch, two in the last) run about barging the Wooloo; a beaten trainer's
# Yamper sits by them. The walls' models are props (dev/builders/galar_fx/turffield_bales.py: the room's scene is exported
# without them). The flock starts spread over the first stretch (the file keeps no Wooloo spots: its compiled script
# lets them out).
TF_FLOCK = 20
_tf_open = lambda x, y: 0 <= y < len(_gm["art"]) and 0 <= x < len(_gm["art"][0]) and _gm["art"][y][x] in OPEN


def _tf_put(x, y, opt):
    """_add, and the tile it went on."""
    if not _tf_open(x, y):
        x, y = min(_open(_gm), key=lambda t: abs(t[0] - x) + abs(t[1] - y))
    _add(_gm, x, y, opt)
    return [x, y]


_tf_fences = []
for _g in sorted((g for g in GEO["TURFFIELD_GYM"]["file_gates"] if "_Fence_" in g["id"]), key=lambda g: -g["y"]):
    _tall = "brokenfence02" in _g["model"]
    _rows = range(_g["y"] - 4, _g["y"] + 2) if _tall else range(_g["y"] - 1, _g["y"] + 1)
    _bar = [[x, y] for y in _rows for x in range(43, 64) if _tf_open(x, y)]   # (the channel's width: the raised flower beds
                                                                          #  either side are open in the grid)
    _mat = [[x, y] for y in range(max(_rows) + 1, max(_rows) + 5) for x in range(_g["x"] - 3, _g["x"] + 4) if _tf_open(x, y)]   # (the funnel's
                                                                          #  4 rows in front of the wall: 28 tiles for the 20)
    _tf_fences.append({"at": [_g["x"], _g["y"]], "model": "fence02" if _tall else "fence01", "tall": 6.0 if _tall else 2.7,
                       "tiles": _bar, "mat": _mat})
_gm.setdefault("barred", [])
for _k, _f in enumerate(_tf_fences):
    _gm["barred"].append({"tiles": _f["tiles"], "look": "unseen", "until": {"condition": ["world:galar_wooloo:open:%d" % _k]},
                          "lines": ["(A wall of straw bales. Herd all the Wooloo onto the blue mat in front of it!)"]})
# (Shield's grid leaves the grass outside the field's stone walls open from the entrance plaza north - a way round every
#  wall: an unseen fence on the channel's two sides, x 42 and 64, from the top end down past the entrance)
_gm["barred"].append({"tiles": [[x, y] for y in range(41, len(_gm["art"])) for x in (42, 64) if _tf_open(x, y)], "look": "unseen",
                      "lines": ["(The Wooloo field is fenced in. The way on is up the field.)"]})
_TF_GONE = ["not:gl_tf_field", "not:has_grass_badge"]
_tf_rng = __import__("random").Random(831)
_tf_field = [(x, y) for y in range(254, 275) for x in range(44, 63) if _tf_open(x, y)]   # (below the first funnel's V)
_tf_flock = []
while len(_tf_flock) < TF_FLOCK:
    _t = _tf_rng.choice(_tf_field)
    if all(abs(_t[0] - a) + abs(_t[1] - b) >= 3 for a, b in _tf_flock):
        _tf_flock.append(tuple(_tf_put(*_t, {"text": "Wooloo", "action": "EVENT", "no_tag": True, "_look": "mon:831",
                                             "condition": list(_TF_GONE),
                                             "event": {"lines": [], "world": "galar_wooloo", "wooloo": True}})))
_tf_yamper = []
for _i, _home, _rest, _box in ((0, (50, 214), (56, 201), (43, 196, 63, _tf_fences[0]["tiles"][0][1] - 1)),
                               (1, (52, 176), (57, 162), (43, 131, 63, 193)),
                               (2, (48, 104), (52, 84), (43, 59, 63, 128)),
                               (2, (58, 104), (54, 84), (43, 59, 63, 128))):
    _fl = "gym_trainer_TURFFIELD_%d" % _i
    _tf_yamper.append({"home": _tf_put(*_home, {"text": "Yamper", "action": "EVENT", "no_tag": True, "_look": "mon:835",
                                                "condition": list(_TF_GONE),
                                                "event": {"lines": [], "world": "galar_wooloo", "yamper": True, "trainer": _fl}}),
                       "rest": list(_rest), "box": list(_box), "trainer": _fl})
# Where a Wooloo may not trot (it would be lost there): outside each funnel's V of stone walls (in the grid only a post every
# other row: the flower beds behind them are open), the dead-end lane beside the last mat, the entrance plaza.
_tf_no = set()
for _f in _tf_fences:
    _fx, _fy = _f["at"]
    if _f["model"] == "fence02":
        _tf_no |= {(x, y) for y in range(41, _fy + 6) for x in range(58, 64)}
        continue
    _ye = _fy
    while not _tf_open(_fx - 4, _ye + 1) and not _tf_open(_fx + 4, _ye + 1):
        _ye += 1
    for y in range(_fy + 1, _ye + 16):
        _l, _r = _fx - 4 - max(0, y - _ye) // 2, _fx + 4 + max(0, y - _ye) // 2
        _tf_no |= {(x, y) for x in range(43, 64) if (x <= _l or x >= _r)}   # (the posts' own line too: no wedging
                                                                       #  into the corners by the mat's mouth)
_tf_no |= {(x, y) for y in range(277, len(_gm["art"])) for x in range(len(_gm["art"][0]))}
_tf_no = sorted(t for t in _tf_no if _tf_open(*t))
_gm["wooloo"] = {"fences": _tf_fences, "flock": [list(t) for t in _tf_flock], "yamper": _tf_yamper, "fresh_y": 277,
                 "no": [list(t) for t in _tf_no]}
_add(_gm, 52, 284, {"text": "League staff", "action": "EVENT", "_look": STAFF, "condition": list(_TF_GONE), "event": {
    "lines": ["League staff: Wooloo stuck in a corner? I've rounded the flock up to the start of your stretch."],
    "world": "galar_wooloo", "restart": True}})
_gm["scenes"].append({"trigger": {"zone": [21, 4, 46, 26]}, "condition": ["not:has_grass_badge"], "flag": "gl_tf_field",
                      "cast": [_cast(STAFF[6:], (33, 20), ["Referee: Mission cleared! Well herded, Challenger.",
                                                         "Referee: Milo's waiting for you on the pitch."],
                                     then="event:galar_tf_pitch")]})
# The pitch (Shield's g0110): Milo at the centre circle. The players' tunnel at its south end back out.
_tr["gym_pitch"] = _room("TURFFIELD_PITCH", _TSTAD)   # ("gym...": the Leader's walked-Gym flow, gym_lobby.leader_in_room)
_tp = _tr["gym_pitch"]
_py = next(y for y in range(len(_tp["art"]) - 1, 0, -1) if _tp["art"][y][103] in OPEN)
_tp["art"][_py][103] = "v"
_tp["exits"]["v"] = "OUT:%d,%d" % _TSTAD
_add(_tp, 105, 73, [
    {"text": "Gym", "action": "GYM", "_look": MILO, "condition": ["not:has_grass_badge"]},
    _say("Milo", "Milo: That was a lovely battle. You and your Pokemon grow together, just like my crops!", _look=MILO,
         condition=["has_grass_badge"]),
])
# Turffield itself.
_add(TF, 32, 27, _say("Hop", "Hop: Turffield! Milo's Gym mission's all about herding Wooloo - I grew up with Wooloo,"
                      " mate. Easy!", _look=HOP, condition=["not:has_grass_badge"]))
_add(TF, 5, 33, [
    {"text": "Sonia", "action": "EVENT", "_look": SONIA, "condition": ["has_grass_badge", "not:gl_tf_sonia"],
     "event": {"lines": ["Sonia: The Turffield geoglyph! A giant Pokemon drawn into the hillside, ages and ages ago.",
                         "Sonia: Nobody knows which Pokemon it is... but I mean to find out. Oh - these are for you."],
               "gift_item": {"REVIVE": 2}, "flag": "gl_tf_sonia"}},
    _say("Sonia", "Sonia: I'll be off to Hulbury next - it's by the sea. See you there!", _look=SONIA,
         condition=["gl_tf_sonia"]),
])
_add(TF, 8, 35, [
    {"text": "Girl", "action": "EVENT", "_look": STAND_INS["tr0146_00_infantF"], "condition": ["not:gl_tf_stones"],
     "event": {"lines": ["Girl: The old stones by the geoglyph have pictures on them. Do you know the order?"],
               "quiz": [{"q": "The stones' order?", "options": ["Fire, Water, Grass", "Grass, Water, Fire",
                                                                "Water, Grass, Fire"], "right": 1}],
               "quiz_flag": "gl_tf_stones", "must_be_right": True,
               "wrong": ["Girl: Hmm, no... look at the stones again!"], "after": ["Girl: That's it! You're clever."]}},
    {"text": "Girl", "action": "EVENT", "_look": STAND_INS["tr0146_00_infantF"],
     "condition": ["gl_tf_stones", "not:gl_tf_belt"],
     "event": {"lines": ["Girl: My big brother said to give this to whoever solved it!"],
               "gift_item": {"EXPERT_BELT": 1}, "flag": "gl_tf_belt"}},
    _say("Girl", "Girl: Grass, Water, Fire - like the starter Pokemon!", _look=STAND_INS["tr0146_00_infantF"],
         condition=["gl_tf_belt"]),
])
_add(TF, 54, 33, [
    {"text": "Ball Guy", "action": "EVENT", "_look": BALL_GUY, "condition": ["not:gl_tf_ball_guy"],
     "event": {"lines": ["Ball Guy: Challenger! Ball Guy's here in Turffield too! A Friend Ball, for a friendly town!"],
               "gift_item": {"FRIEND_BALL": 1}, "flag": "gl_tf_ball_guy"}},
    _say("Ball Guy", "Ball Guy: Good luck with Milo! Ball Guy believes in you!", _look=BALL_GUY,
         condition=["gl_tf_ball_guy"]),
])
_folk(TF, "TURFFIELD", skip=("z_t0301_SUB_003",))
for _x, _y, _f, _g, _nm in ((40, 25, "gl_tf_tm97", {"TM261": 1}, "TM261 (Brutal Swing)"),
                            (25, 24, "gl_tf_maxrevive", {"MAX_REVIVE": 1}, "a Max Revive"),
                            (12, 33, "gl_tf_xattack", {"X_ATTACK": 3}, "3 X Attacks")):
    _ball(TF, _x, _y, _f, _g, _nm)   # (TM11 Solar Beam at 59,11: a nook the walk grid can't reach - left out)
TF["hidden"] = {"12,42": "LEAF_STONE", "45,37": "ENERGY_ROOT", "40,33": "EVERSTONE", "5,30": "FRESH_WATER"}

# ============================================================================================================== Route 5
# Batch 4 (Bulbapedia's walkthrough, parts 6-7): east out of Turffield once Milo's beaten. The Nursery (Toxel, Exp. Candy);
# two Team Yell grunts blocking a doctor - he gives you a bike (the Rotom Bike in Shield); the long viaduct, with Hop's
# battle on it; down to Hulbury at the far end. Shield's file stands the trainers where they are here.
DOCTOR, NESSA, KABU = "sheet:gl_doctor_m.png", "sheet:gl_nessa.png", "sheet:gl_kabu.png"   # (Kabu: Jordan's sheet 12-06)
R5 = _base("ROUTE_5")
_letters = iter(LETTERS)
_NURSERY = _door_of("ROUTE_5", "ROUTE_5_NURSERY")
_door(R5, *_NURSERY, "house", "nursery", _letters)
R5["rooms"] = {"nursery": _room("ROUTE_5_NURSERY", _NURSERY)}
_ns = R5["rooms"]["nursery"]
_add(_ns, 6, 2, {"text": "Pokemon Nursery", "action": "DAYCARE",   # (she runs it: the menu era's NURSERY button retired 12-07)
                 "_look": STAND_INS["tr0154_00_oldF"]})
_add(_ns, 9, 4, [
    {"text": "Breeder", "action": "EVENT", "_look": STAND_INS["tr0043_00_breederF"], "condition": ["not:gl_r5_toxel"],
     "event": {"lines": ["Breeder: An Egg hatched here, but we've no room for another little one.",
                         "Breeder: Would you raise this Toxel? It's full of spark! Oh, and some Exp. Candy for it."],
               "gift_pokemon": 848, "gift_level": 1, "gift_item": {"EXP_CANDY_XS": 5}, "requires": ["party_room"],
               "fail": ["Breeder: Your party's full! Make some room and come back."], "flag": "gl_r5_toxel"}},
    _say("Breeder", "Breeder: How's Toxel? It'll evolve into Toxtricity one day - amped or low key, depending on its nature!",
         _look=STAND_INS["tr0043_00_breederF"], condition=["gl_r5_toxel"]),
])
_trainers(R5, [(8, 33, "Interviewers Gillian and Cam", "d"), (31, 44, "Pokemon Breeder Debra", "l"),
               (30, 38, "Pokemon Breeder Adrian", "r"), (13, 47, "Cook Stuart", "d"),
               (131, 26, "Office Worker Gabrielle", "d"), (124, 32, "Pokemon Breeder Denise", "d")])
_add(R5, 42, 33, [
    _say("Doctor", "Doctor: Please, I need to get past! These two won't budge.", _look=DOCTOR,
         condition=["not:gl_r5_yell_2"]),
    _say("Doctor", "Doctor: That bike's yours now. Ride it over the viaduct to Hulbury!", _look=DOCTOR,
         condition=["gl_r5_bike"]),
])
_add(R5, 43, 34, _say("Team Yell Grunt", "Grunt: Oi! This road's closed. Team Yell's orders!", _look=YELL,
                      condition=["not:gl_r5_yell_1"]))
_add(R5, 43, 35, _say("Team Yell Grunt", "Grunt: Turn round, Challenger!", _look=YELL, condition=["not:gl_r5_yell_2"]))
_add(R5, 24, 45, _say("Breeder", "Raising Pokemon is all about patience. The Nursery up the hill knows that best.",
                      _look=STAND_INS["tr0042_00_breederM"], no_tag=True))
_add(R5, 30, 31, _say("Girl", "The Nursery looks after Pokemon. Sometimes an Egg turns up - nobody knows how!",
                      _look=STAND_INS["tr0148_00_childrenF"], no_tag=True))
_add(R5, 51, 36, _say("Girl", "The viaduct's ever so long. You can see the sea from the middle!",
                      _look=STAND_INS["tr0148_00_childrenF"], no_tag=True))
_add(R5, 66, 33, _say("Man", "Hulbury's at the far end - fish and chips by the harbour. Lovely!",
                      _look=STAND_INS["tr0151_00_middleM"], no_tag=True))
R5["scenes"] = [
    {"trigger": {"zone": [35, 33, 44, 36]}, "condition": ["not:gl_r5_yell_1"], "flag": "gl_r5_yell_s1",
     "cast": [_cast(YELL[6:], (43, 34), ["Grunt: Oi, you! Another Challenger? Team Yell's stopping you right here!",
                                        "Grunt: Fewer Challengers, better chances for Marnie!"],
                    then="event:galar_r5_yell_1")]},
    {"trigger": {"zone": [35, 33, 44, 36]}, "condition": ["gl_r5_yell_1", "not:gl_r5_yell_2"], "flag": "gl_r5_yell_s2",
     "cast": [_cast(YELL[6:], (43, 35), ["Grunt: My mate lost? Then it's down to me!"], then="event:galar_r5_yell_2")]},
    {"trigger": {"zone": [35, 33, 44, 36]}, "condition": ["gl_r5_yell_2", "not:gl_r5_bike"], "flag": "gl_r5_bike_s",
     "cast": [_cast(DOCTOR[6:], (42, 33), ["Doctor: Thank you! Those two had me stuck here for ages."],
                    then="event:galar_r5_bike")]},
    {"trigger": {"zone": [74, 33, 79, 36]}, "condition": ["not:gl_hop_battle_4"], "flag": "gl_hop_r5",
     "cast": [_cast("gl_hop.png", (81, 35), ["Hop: There you are! Nice view from up here, eh? Hulbury's just ahead.",
                                            "Hop: I've been training since Turffield. Let's see if it shows!"],
                    then="event:galar_hop_battle_4")]},
]
for _x, _y, _f, _g, _nm in ((25, 29, "gl_r5_shed", {"SHED_SHELL": 1}, "a Shed Shell"),
                            (14, 42, "gl_r5_heal", {"HEAL_BALL": 3}, "3 Heal Balls"),
                            (31, 55, "gl_r5_tm31", {"TM240": 1}, "TM240 (Attract)"),
                            (125, 33, "gl_r5_xspatk", {"X_SP_ATK": 3}, "3 X Sp. Atks")):
    _ball(R5, _x, _y, _f, _g, _nm)
R5["hidden"] = {"%d,%d" % t: "PRETTY_WING" for t in ((113, 36), (109, 34), (100, 36), (92, 32), (84, 36), (71, 34),
                                                     (68, 36), (54, 32), (46, 35), (62, 34))}   # (Shield's wings on the viaduct)
R5["hidden"]["22,42"] = "BIG_MUSHROOM"

# ============================================================================================================== Hulbury
# The harbour town (Shield's a_0401). Chairman Rose in disguise with his secretary and fans, Bede and Hop when you
# arrive; Nessa at the lighthouse - meet her before the stadium lets you in; her Gym mission (the water pipes) and the
# pitch; after the badge, dinner at the Captain's Table (Rose, Sonia: TM79). Team Yell guard Galar Mine No. 2 till then.
HU = _base("HULBURY")
HU["art"][20][44] = "."   # (the east pier joins the harbour front here: the walk grid shuts it in)
_letters = iter(LETTERS)
_hdoors = {}
for d in GEO["HULBURY"]["doors"]:
    if d.get("to"):
        _hdoors.setdefault(d["to"], (d["x"], d["y"]))
_HKIND = {"HULBURY_CENTER": ("center", "center"), "HULBURY_STADIUM": ("stadium", "stadium"),
          "HULBURY_RESTAURANT": ("house", "restaurant"), "HULBURY_STATION": ("gate", "station")}
_HKIND.update({"HULBURY_HOUSE_%d" % i: ("house", "house_%d" % i) for i in range(1, 8)})
HU["rooms"] = {}
for _to, (_kind, _rn) in _HKIND.items():
    _door(HU, *_hdoors[_to], _kind, _rn, _letters)
    HU["rooms"][_rn] = _room(_to, _hdoors[_to])
_HSTAD = _hdoors["HULBURY_STADIUM"]
_hr = HU["rooms"]
_add(_hr["center"], 9, 5, {"text": "Nurse", "action": "HEAL", "_look": STAND_INS["tr0138_00_pc"]})
_add(_hr["center"], 13, 6, {"text": "Shop", "action": "SHOP", "_look": STAND_INS["tr0142_00_clerkM"]})
_add(_hr["center"], 4, 7, _say("Cafe waiter", "Waiter: A sea breeze and a hot cuppa - nothing better!",
                               _look=STAND_INS["tr0035_00_waiter"]))
_add(_hr["center"], 13, 11, [
    {"text": "Lady", "action": "EVENT", "_look": STAND_INS["tr0154_00_oldF"], "condition": ["not:gl_hu_trade"],
     "event": {"lines": ["Lady: My Cottonee's sweet, but I've always wanted a Minccino. Would you trade one with me?"],
               "trade": {"want": 572, "give": 546}, "flag": "gl_hu_trade",
               "fail": ["Lady: No Minccino? They live on Route 5, I hear."],
               "done": ["Lady: Oh, it's so tidy! Look after my Cottonee, won't you?"]}},
    _say("Lady", "Lady: Minccino has tidied my whole bag already!", _look=STAND_INS["tr0154_00_oldF"],
         condition=["gl_hu_trade"]),
])
_add(_hr["station"], 10, 2, _say("Station staff", "Staff: Trains run to Motostoke, once the line's clear. Flying Taxi's"
                                 " quicker!", _look=STAND_INS["tr0142_00_clerkM"]))
_add(_hr["station"], 1, 3, _say("Student", "We came on a school trip to see Nessa's Gym!", _look=STAND_INS["tr0148_00_childrenF"]))
# The Captain's Table: after the Water Badge, dinner with the Chairman; Sonia gives TM79 (Retaliate).
_add(_hr["restaurant"], 9, 4, _say("Rose", "Rose: The Water Badge! Splendid. Sit, sit - the seafood here is the finest in"
                                   " Galar.", _look=ROSE, condition=["has_water_badge", "not:gl_hu_dinner"]))
_add(_hr["restaurant"], 8, 4, _say("Oleana", "Oleana: The Chairman's schedule is very full. Do be brief.",
                                   _look="sheet:gl_oleana.png", condition=["has_water_badge", "not:gl_hu_dinner"]))
_add(_hr["restaurant"], 10, 4, _ev("Sonia", SONIA, "galar_hu_dinner", ["has_water_badge", "not:gl_hu_dinner"]))
_add(_hr["restaurant"], 14, 12, _say("Chef", "Chef: Fresh off the boats this morning! Nothing beats Hulbury seafood.",
                                     _look=STAND_INS["tr0035_00_waiter"]))
_add(_hr["restaurant"], 6, 2, _say("Boy", "The Chairman eats here! I saw him once!", _look=STAND_INS["tr0147_00_childrenM"]))
for _i, (_x, _y, _look, _who, _line) in enumerate((
        (5, 5, "tr0152_00_middleF", "Woman", "My husband fishes off the jetty every morning. He never catches much!"),
        (3, 2, "tr0154_00_oldF", "Old lady", "Hulbury's lighthouse has guided ships home for a hundred years."),
        (4, 7, "tr0048_00_angler", "Fisher", "Nessa's Gym is all water and pipes. Mind you don't get wet!"),
        (5, 4, "tr0146_00_infantF", "Girl", "Nessa's a model too! She's on posters all over Galar!"),
        (4, 2, "tr0151_00_middleM", "Man", "The sea air does wonders for your Pokemon. And your appetite!"),
        (5, 6, "tr0150_00_youngF", "Woman", "Team Yell were hanging round the old mine. Marnie's fans, they say."),
        (5, 5, "tr0150_00_youngF", "Woman", "The market sells all sorts. Have a look round!"))):
    _add(_hr["house_%d" % (_i + 1)], _x, _y, _say(_who, _line, _look=STAND_INS[_look]))
# The stadium's front hall: the Gym mission's sign-up (once you've met Nessa); Ball Guy.
_add(_hr["stadium"], 18, 9, [
    _ev("Receptionist", STAFF, "galar_hu_mission", ["not:has_water_badge"]),
    _say("Receptionist", "Receptionist: The Water Badge! Kabu's Fire Gym in Motostoke is next - out through the mine.",
         _look=STAFF, condition=["has_water_badge"]),
])
_add(_hr["stadium"], 7, 10, {"text": "Shop", "action": "SHOP", "_look": STAND_INS["tr0142_00_clerkM"]})
_add(_hr["stadium"], 20, 16, [
    {"text": "Ball Guy", "action": "EVENT", "_look": BALL_GUY, "condition": ["not:gl_hu_ball_guy"],
     "event": {"lines": ["Ball Guy: Ball Guy by the sea! A Lure Ball - for fishing out Pokemon!"],
               "gift_item": {"LURE_BALL": 1}, "flag": "gl_hu_ball_guy"}},
    _say("Ball Guy", "Ball Guy: Nessa's tough! Ball Guy believes in you!", _look=BALL_GUY, condition=["gl_hu_ball_guy"]),
])
# The Gym's mission (Shield's g0102): in from the south, by the referee; the pipes and their coloured switches (12-09,
# "Gym puzzles next"; the rules in src/world/galar_gyms.py): every water wall and switch where the file has them, a switch
# turning every pipe of its colour the other way. Which run at the start: galar_gyms.HU_START, picked by a search over
# the file's 20 walls (all three colours needed - seven presses at best - the Gym Trainers on the way, and no way to trap
# yourself: every one of its 45 reachable states still reaches the goal). Then the north end and the pitch.
_hr["gym"] = _room("HULBURY_GYM", _HSTAD)
_hg = _hr["gym"]
_hg["art"][85][24] = "v"
_hg["exits"]["v"] = "OUT:%d,%d" % _HSTAD
_add(_hg, 26, 77, _say("Referee", "Referee: Water from the pipes blocks the way. Press the coloured switches to change"
                       " the flow, and find your way to the far end!", _look=STAFF))
_HU_WALLS = {   # (wall: its tiles - the 3-wide way it crosses; in the halls, the crossing it stands on)
    "water_red_0": [[34,59],[35,59],[36,59]], "water_red_1": [[42,62],[42,63],[42,64]],
    "water_yellow_0": [[45,56],[46,56],[47,56]], "water_red_2": [[42,37],[42,38],[42,39]],
    "water_red_3": [[38,29],[38,30],[38,31],[38,32]], "water_red_4": [[13,38],[13,39],[13,40],[13,41]],
    "water_red_5": [[5,56],[6,56],[7,56]], "water_yellow_1": [[35,44],[35,45],[35,46]],
    "water_yellow_2": [[45,37],[45,38],[45,39],[46,37],[46,38],[46,39],[47,37],[47,38],[47,39]], "water_yellow_3": [[31,29],[31,30],[31,31],[31,32]],
    "water_yellow_4": [[17,29],[17,30],[17,31],[17,32]], "water_yellow_5": [[23,34],[24,34],[25,34]],
    "water_yellow_6": [[12,56],[13,56],[14,56]], "water_green_0": [[23,60],[24,60],[25,60]],
    "water_green_1": [[1,41],[2,41],[3,41]], "water_green_2": [[10,29],[10,30],[10,31],[10,32]],
    "water_green_3": [[19,23],[20,23],[21,23]], "water_green_4": [[22,23],[23,23],[24,23],[25,23]],
    "water_green_5": [[26,23],[27,23],[28,23],[29,23]], "water_green_6": [[31,65],[31,66],[31,67],[31,68]],
}
_HU_SWITCHES = [("red", 38, 62), ("red", 43, 44), ("red", 3, 37), ("yellow", 36, 55), ("yellow", 30, 33), ("yellow", 18, 58), ("green", 18, 38)]
_hg["barred"] = []
for _w, _t in _HU_WALLS.items():   # (one column of Shield's own falling water per grill, on its middle tile, six tiles tall:
    _xs, _ys = [q[0] for q in _t], [q[1] for q in _t]   #  galar_fx/hulbury_water.py; the grill's other tiles barred unseen)
    _mx, _my = (min(_xs) + max(_xs)) / 2.0, (min(_ys) + max(_ys)) / 2.0
    _mid = [int(_mx), int(_my)]
    _across = max(_xs) - min(_xs) + 1
    _when = {"condition": ["world:galar_gyms:hu_off:" + _w]}
    _say_w = ["(Water pours down from the pipe above. A switch somewhere must change its flow.)"]
    _hg["barred"].append({"tiles": [q for q in _t if list(q) != _mid], "look": "unseen", "until": _when, "lines": _say_w})
    _hg["barred"].append({"tiles": [_mid], "look": "sheet:gl_hu_water%d.png" % (min(4, _across) if _across > 1 else 2),
                          "flow": True, "see_through": True, "tall": 6, "nudge": [_mx - _mid[0], _my - _mid[1]],
                          "until": _when, "lines": _say_w})
for _c, _x, _y in _HU_SWITCHES:
    _add(_hg, _x, _y, {"text": "Switch", "action": "EVENT", "no_tag": True, "_look": "sheet:gl_switch_%s.png" % _c,
                       "event": {"lines": [], "world": "galar_gyms", "hu_press": _c}})
_hg["moves"], _hg["scenes"] = {}, []
for _i, (_x, _y, _nm, _f, _team, _lv, _intro, _won, _done) in enumerate((
        (33, 64, "Gym Trainer Julia", "d", [535], [21], "Gym Trainer Julia: Ready to get soaked? Nessa's Gym makes a splash!",
         "Gym Trainer Julia: Washed out...", "Gym Trainer Julia: Each switch turns all the pipes of its colour. Think before you press!"),
        (8, 46, "Gym Trainer Heather", "d", [98, 341], [20, 20], "Gym Trainer Heather: Pinch, pinch! My crabs won't let go!",
         "Gym Trainer Heather: Shell-shocked!", "Gym Trainer Heather: Nessa's waiting at the end. Good luck!"),
        (32, 35, "Gym Trainer Lynn", "r", [223, 833], [20, 21], "Gym Trainer Lynn: Last stop before Nessa! Dive in!",
         "Gym Trainer Lynn: Sunk...", "Gym Trainer Lynn: The pitch is straight up from here."))):
    _fl = "gym_trainer_HULBURY_%d" % _i
    _add(_hg, _x, _y, {"text": _nm, "action": "EVENT", "_look": "sheet:kx_swimmer_f.png",
                       "event": {"lines": [_intro], "flag": _fl, "battle": {
                           "name": _nm, "class": "GYM_TRAINER", "sprite": "swimmer_f.png", "team": _team, "levels": _lv,
                           "rewards": {"balls": 2}, "dialogue": {"player_won": [_won]}}, "done": [_done]}})
    _hg["moves"]["%d,%d" % (_x, _y)] = {"m": "face", "d": _f, "s": 4}
    _hg["scenes"].append({"who": _nm, "trigger": "sight", "approach": True, "then": "talk", "after": "home",
                          "flag": _fl + "_spotted", "flag_condition": "not " + _fl})
_hg["scenes"].append({"trigger": {"zone": [19, 15, 29, 24]}, "condition": ["not:has_water_badge"], "flag": "gl_hu_field",
                      "cast": [_cast(STAFF[6:], (24, 13), ["Referee: Mission cleared! You found your way through.",
                                                         "Referee: Nessa's waiting for you on the pitch."],
                                     then="event:galar_hu_pitch")]})
# The pitch (Shield's g0110, the same ground as Turffield's): Nessa at the centre circle.
_hr["gym_pitch"] = _room("HULBURY_PITCH", _HSTAD)   # ("gym...": the Leader's walked-Gym flow, gym_lobby.leader_in_room)
_hp = _hr["gym_pitch"]
_py = next(y for y in range(len(_hp["art"]) - 1, 0, -1) if _hp["art"][y][103] in OPEN)
_hp["art"][_py][103] = "v"
_hp["exits"]["v"] = "OUT:%d,%d" % _HSTAD
_add(_hp, 105, 73, [
    {"text": "Gym", "action": "GYM", "_look": NESSA, "condition": ["not:has_water_badge"]},
    _say("Nessa", "Nessa: You swept me away! Keep that current going all the way to the Champion Cup.", _look=NESSA,
         condition=["has_water_badge"]),
])
# Hulbury itself: the arrival (Rose, Bede, Hop by the Pokemon Center), Nessa at the lighthouse.
HU["scenes"] = [
    {"trigger": {"zone": [2, 33, 13, 38]}, "condition": ["not:gl_hu_rose"], "flag": "gl_hu_rose",
     "cast": [_cast(ROSE[6:], (18, 34), ["(A crowd's gathered round a man in a cap and dark glasses...)",
                                         "Chairman Rose: Ah - a Challenger! Shh, I'm here in disguise. Just a quiet day by"
                                         " the sea.", "Chairman Rose: Beat Nessa, and let's have dinner at the Captain's"
                                         " Table. My treat!"], leave=list(_hdoors["HULBURY_RESTAURANT"])),
              _cast(BEDE[6:], (20, 34), ["Bede: Chairman, I'll have that badge before dinner. Watch me."],
                    leave=[28, 36]),
              _cast("gl_hop.png", (24, 36), ["Hop: Was that really the Chairman? Brilliant! Right - I'm off to find"
                                             " Nessa!"], leave=[29, 37])]},
]
HU["scenes"].append(   # (the end credits, G4 12-14: the Maximizers on the harbour - the band's cries as their song)
    {"trigger": "enter", "condition": ["gl_credits_go", "not:gl_credits"], "then": "event:galar_credits_home",
     "cast": [{"sheet": "mon:849", "from": [20, 44], "to": [24, 43], "face": "d", "stay": True, "cry": 849,
               "lines": ["(Down on Hulbury's harbour, the Maximizers strike up!)", "POKEMON SHIELD - the Gym Challenge"]},
              {"sheet": "mon:849", "from": [20, 45], "to": [26, 43], "face": "d", "stay": True, "cry": 849,
               "lines": ["Milo, Nessa, Kabu, Allister, Opal, Gordie, Melony, Piers, Raihan - Galar's Gym Leaders"]},
              {"sheet": "mon:862", "from": [21, 46], "to": [28, 43], "face": "d", "stay": True, "cry": 862,
               "lines": ["Hop, Marnie, Bede - your rivals", "Sonia and Professor Magnolia, Chairman Rose and Oleana"]},
              {"sheet": "mon:812", "from": [22, 46], "to": [30, 43], "face": "d", "stay": True, "cry": 812, "shake": True,
               "lines": ["...and Leon, the unbeatable Champion - until now.",
                         "Galar's Champion: {player_name}!", "(The band plays on as the lights of the harbour come up...)"]}]})
_add(HU, 63, 23, [
    _ev("Nessa", NESSA, "galar_hu_nessa", ["not:gl_hu_nessa"]),
    _say("Nessa", "Nessa: See you in the stadium, Challenger. Don't keep me waiting!", _look=NESSA,
         condition=["gl_hu_nessa", "not:has_water_badge"]),
])
_add(HU, 37, 7, _say("Gym Trainer", "Gym Trainer: Nessa's not in. She's usually down by the lighthouse, east of town.",
                     _look="sheet:kx_swimmer_f.png", condition=["not:gl_hu_nessa"]))
for _x, _y in ((44, 51), (44, 52)):
    _add(HU, _x, _y, _say("Team Yell Grunt", "Grunt: No one's going in the mine. Not till you've got the Water Badge -"
                          " Marnie's orders! ...Well, our orders.", _look=YELL, condition=["not:has_water_badge"]))
_add(HU, 11, 13, _say("Team Yell Grunt", "Grunt: Marnie'll win the Champion Cup! You'll see!", _look=YELL))
_add(HU, 24, 42, {"text": "Market", "action": "EVENT", "_look": STAND_INS["tr0150_00_youngF"],   # (Hulbury's market: the incense stall)
                  "event": {"lines": ["Seller: Incense from over the sea! Hold one while your Pokemon find Eggs."],
                            "stock": ["SEA_INCENSE", "LAX_INCENSE", "ROSE_INCENSE", "PURE_INCENSE", "ROCK_INCENSE", "ODD_INCENSE",
                                      "LUCK_INCENSE", "FULL_INCENSE", "WAVE_INCENSE"]}})
for _x, _y, _look, _who, _line in (
        (37, 40, "tr0048_00_angler", "Fisher", "Hook a Water type here, and Nessa's Gym won't seem so scary!"),
        (30, 18, "tr0147_00_childrenM", "Boy", "The lighthouse is at the end of the north jetty. Nessa trains there!"),
        (23, 14, "tr0155_00_muscle", "Sailor", "Ships from all over the world come into Hulbury harbour."),
        (27, 42, "tr0042_00_breederM", "Breeder", "Water types love the sea air. Mine's never been happier!"),
        (60, 20, "tr0155_00_muscle", "Man", "The lighthouse keeps the ships off the rocks. Grand old thing."),
        (49, 21, "tr0147_00_childrenM", "Boy", "My big sister says Galar Mine No. 2 goes all the way to Motostoke!")):
    _add(HU, _x, _y, _say(_who, _line, _look=STAND_INS[_look], no_tag=True))
for _x, _y, _f, _g, _nm in ((32, 36, "gl_hu_shellbell", {"SHELL_BELL": 1}, "a Shell Bell"),
                            (20, 47, "gl_hu_magnet", {"MAGNET": 1}, "a Magnet"),
                            (40, 24, "gl_hu_net", {"NET_BALL": 5}, "5 Net Balls"),
                            (62, 19, "gl_hu_tm82", {"TM211": 1}, "TM211 (Electroweb)")):
    _ball(HU, _x, _y, _f, _g, _nm)
HU["hidden"] = {"27,46": "X_SP_DEF", "13,10": "X_SPEED", "21,19": "FULL_HEAL", "51,23": "SUPER_POTION"}

# ===================================================================================================== Galar Mine No. 2
# Shield's a_d0302, drawn as a cave: in from Hulbury's harbour, with Hop. Bede on the way; three trainers; Team Yell
# block the way - a battle side by side with Hop; at the far end more grunts, and Kabu sends them off. The way out to the
# Motostoke Outskirts (4,50): batch 5. The TM53 ball (46,12), beyond two ponds, by the bike's water mode (12-09).
M2 = _base("GALAR_MINE_2")
_trainers(M2, [(39, 11, "Worker Francis", "d"), (36, 22, "Worker Yvonne", "d"), (31, 39, "Rail Staff Vincent", "d")])
for _x, _y, _f, _g, _nm in ((42, 11, "gl_m2_dusk", {"DUSK_BALL": 3}, "3 Dusk Balls"),
                            (35, 23, "gl_m2_grip", {"GRIP_CLAW": 1}, "a Grip Claw"),
                            (36, 40, "gl_m2_tm49", {"TM176": 1}, "TM176 (Sand Tomb)"),
                            (46, 12, "gl_m2_tm53", {"TM035": 1}, "TM035 (Mud Shot)")):
    _ball(M2, _x, _y, _f, _g, _nm)
M2["hidden"] = {"22,39": "SOFT_SAND", "26,32": "STAR_PIECE"}
_add(M2, 33, 30, _say("Hop", "Hop: Kabu's Gym is next - Motostoke! Let's get out of this mine, mate.", _look=HOP,
                      condition=["gl_m2_yell", "not:gl_m2_kabu"]))
_add(M2, 16, 49, _say("Kabu", "Kabu: The Outskirts are just ahead. I will see you at my Gym, Challenger.", _look=KABU,
                      condition=["gl_m2_kabu"]))
M2["scenes"] = [
    {"trigger": {"zone": [30, 4, 35, 9]}, "condition": ["not:gl_bede_mine2"], "flag": "gl_bede_mine2_s",
     "cast": [_cast(BEDE[6:], (36, 11), ["Bede: You again. The Chairman asked me to find Wishing Pieces in this mine.",
                                         "Bede: I've no time for you - but I'll make time to beat you."],
                    then="event:galar_bede_mine2")]},
    {"trigger": {"zone": [26, 28, 36, 33]}, "condition": ["not:gl_m2_yell"], "flag": "gl_m2_yell_s",
     "cast": [_cast("gl_hop.png", (34, 30), ["Hop: Team Yell again? Not this lot! Come on, mate - together!"], stay=True),
              _cast(YELL[6:], (32, 30), ["Grunts: Oi! The mine's closed to Challengers. Team Yell says so!"],
                    then="event:galar_m2_yell")]},
    {"trigger": {"zone": [10, 45, 21, 51]}, "condition": ["gl_m2_yell", "not:gl_m2_kabu"], "flag": "gl_m2_kabu",
     "cast": [_cast(YELL[6:], (14, 48), ["Grunt: Not you again! Block the way out, quick!", "Grunt: Wait - that's Kabu! The Gym"
                                                " Leader! Scarper!"], leave=[4, 50]),
              _cast(KABU[6:], (16, 49), ["Kabu: Hmph. Blocking the Challengers' way is not the Gym Challenge"
                                         " spirit.", "Kabu: I am Kabu, Motostoke's Gym Leader. They will not trouble"
                                         " you again.", "Kabu: Challenger - I look forward to our battle."], leave=[16, 49])]},
]
# The mine's doors: Hulbury's harbour (a warp both ways in the file).
_hx, _hy = _hdoors["GALAR_MINE_2"]
HU["art"][_hy][_hx] = "g"
HU["exits"]["g"] = "GALAR_MINE_NO_2"
HU["edge_to"]["%d,%d" % (_hx, _hy)] = list(_door_of("GALAR_MINE_2", "HULBURY"))
_mx, _my = _door_of("GALAR_MINE_2", "HULBURY")
M2["art"][_my][_mx] = "h"
M2["exits"]["h"] = "HULBURY"
M2["edge_to"]["%d,%d" % (_mx, _my)] = [_hx, _hy]
HU["barred"] = [{"tiles": [[_hx, _hy]], "look": "unseen", "until": {"condition": ["has_water_badge"]},
                 "lines": ["(Team Yell grunts are blocking the mine's entrance.)"]},
                {"tiles": [list(_HSTAD)], "look": "unseen", "until": {"condition": ["gl_hu_nessa"]},
                 "lines": ["(The stadium's doors are shut. Nessa must be somewhere in town.)"]}]
# Route 5's far end and Hulbury's west gate (a warp both ways).
_rx, _ry = _door_of("ROUTE_5", "HULBURY")
_wx, _wy = _hdoors["ROUTE_5"]
R5["art"][_ry][_rx] = "k"
R5["exits"]["k"] = "HULBURY"
R5["edge_to"]["%d,%d" % (_rx, _ry)] = [_wx, _wy]
HU["art"][_wy][_wx] = "k"
HU["exits"]["k"] = "GALAR_ROUTE_5"
HU["edge_to"]["%d,%d" % (_wx, _wy)] = [_rx, _ry]

# ===================================================================================================== Motostoke Outskirts
# Batch 5 (Bulbapedia's walkthrough, parts 8-10): out of Galar Mine No. 2 at night onto Motostoke's east road (Shield's
# a_0201 east end: galar-2's map). Two trainers, Hop waiting by the mine; west into Motostoke.
MOO = _base("MOTOSTOKE_OUTSKIRTS")
_trainers(MOO, [(41, 10, "Madame Caroline", "r"), (35, 16, "Police Officer Raymond", "d")])
_add(MOO, 50, 11, _say("Hop", "Hop: Motostoke's just west of here. Let's get rooms at the Budew Drop Inn - Kabu's Gym"
                       " tomorrow!", _look=HOP, condition=["not:has_fire_badge"]))
for _x, _y, _f, _g, _nm in ((49, 7, "gl_moo_amulet", {"AMULET_COIN": 1}, "an Amulet Coin"),
                            (49, 18, "gl_moo_great", {"GREAT_BALL": 3}, "3 Great Balls")):
    _ball(MOO, _x, _y, _f, _g, _nm)
MOO["hidden"] = {"43,5": "PP_UP", "24,20": "PRETTY_FEATHER", "10,17": "PRETTY_FEATHER", "6,18": "PRETTY_FEATHER"}
# The mine's far door and the Outskirts (a warp both ways in the file).
_ox, _oy = _door_of("MOTOSTOKE_OUTSKIRTS", "GALAR_MINE_2")
_mx, _my = _door_of("GALAR_MINE_2", "MOTOSTOKE_OUTSKIRTS")
MOO["art"][_oy][_ox] = "g"
MOO["exits"]["g"] = "GALAR_MINE_NO_2"
MOO["edge_to"]["%d,%d" % (_ox, _oy)] = [_mx, _my]
M2["art"][_my][_mx] = "i"
M2["exits"]["i"] = "MOTOSTOKE_OUTSKIRTS"
M2["edge_to"]["%d,%d" % (_mx, _my)] = [_ox, _oy]

# ========================================================================================== Motostoke again: Marnie, Kabu
# Back in Motostoke after the mine: Marnie battles you at the Budew Drop Inn (2 Burn Heals), a night's rest; next morning
# Kabu's Gym - its front room (Shield's g0101, the door at 31,78), the mission (g0102: three patches of grass, each with a
# Gym Trainer; the catch-or-beat scoring is built, 7b8e681ca, src/world/galar_gyms.py) and the pitch
# (g0110 again, as for the ceremony): Kabu at the centre circle.
_mr["inn"]["scenes"].append(
    {"trigger": {"zone": [2, 15, 17, 24]}, "condition": ["has_water_badge", "not:defeated_marnie_motostoke"],
     "flag": "gl_marnie_inn_s",
     "cast": [_cast("gl_marnie.png", (9, 19), ["Marnie: You came through the mine? Heard Team Yell gave you grief again.",
                                              "Marnie: Sorry 'bout them. ...You're the one Leon's always on about, yeah?",
                                              "Marnie: Let's see what you've got."], then="event:galar_marnie_inn")]})
_add(_mr["inn"], 10, 19, _say("Marnie", "Marnie: Kabu's tough. Don't get burned. ...See you on the road.",
                              _look="sheet:gl_marnie.png", condition=["defeated_marnie_motostoke", "not:has_fire_badge"]))
_MGYM = _mdoors["MOTOSTOKE_GYM"]
_door(MO, *_MGYM, "gym", "gym_front", _letters)
_mr["gym_front"] = _room("MOTOSTOKE_GYM", _MGYM)
_mg = _mr["gym_front"]
_add(_mg, 7, 2, [
    _say("Gym Trainer", "Gym Trainer: Kabu's Gym Challenge opens to Challengers with two badges. Come back with Nessa's"
         " Water Badge!", _look="sheet:kx_ace_f.png", condition=["not:has_water_badge"]),
    _say("Gym Trainer", "Gym Trainer: Rest up at the Budew Drop Inn first, Challenger - Kabu's mission starts in the"
         " morning.", _look="sheet:kx_ace_f.png", condition=["has_water_badge", "not:defeated_marnie_motostoke"]),
    _ev("Gym Trainer", "sheet:kx_ace_f.png", "galar_mo_mission", ["defeated_marnie_motostoke", "not:has_fire_badge"]),
    _say("Gym Trainer", "Gym Trainer: The Fire Badge! The Wild Area's north half is yours to explore now.",
         _look="sheet:kx_ace_f.png", condition=["has_fire_badge"]),
])
_add(_mg, 11, 8, _say("Girl", "Kabu trains every morning before dawn. Fire burns brightest in the dark, he says!",
                      _look=STAND_INS["tr0148_00_childrenF"], no_tag=True))
_add(_mg, 5, 5, _say("Boy", "Fire types melt Grass and Steel and Bug and Ice! Bring Water or Rock!",
                     _look=STAND_INS["tr0147_00_childrenM"], no_tag=True))
# The mission field (12-09, "Gym puzzles next"): Shield's stadium, in from its south tunnel. Five points from the wild
# Pokemon in the three patches of tall grass - caught 2, beaten 1 (src/world/galar_gyms.py; Bulbapedia, Motostoke Stadium):
# one visible in each patch, back after every battle; the patch's Gym Trainer beside it (Shield's spots). In Shield each
# Gym Trainer joins the wild battle as your rival and is never battled directly (G14: the 2-on-1 battle, below).
_mr["gym"] = _room("MOTOSTOKE_GYM_MISSION", _MGYM)
_mm = _mr["gym"]
_mm["art"][45][21] = "v"   # (the south tunnel the Challengers come in by)
_mm["exits"]["v"] = "OUT:%d,%d" % _MGYM
_mm["moves"], _mm["scenes"] = {}, []
for _x, _y, _nm, _f, _says in (
        (18, 26, "Gym Trainer Darren", "r", ["Gym Trainer Darren: The left patch is mine! Feel the heat!",
                                            "Gym Trainer Darren: Beat a wild Pokemon for a point - catch it for two!"]),
        (21, 17, "Gym Trainer Chaka", "d", ["Gym Trainer Chaka: Up here it's my grass - and my fire!",
                                           "Gym Trainer Chaka: Five points and Kabu will see you on the pitch."]),
        (29, 28, "Gym Trainer Elle", "l", ["Gym Trainer Elle: Salandit and I will smoke you out!",
                                          "Gym Trainer Elle: Run from a battle and you get nothing - keep that fire burning!"])):
    _add(_mm, _x, _y, _say(_nm, *_says, _look="sheet:kx_ace_%s.png" % ("m" if "Darren" in _nm else "f")))
    _mm["moves"]["%d,%d" % (_x, _y)] = {"m": "face", "d": _f}
for _x, _y, _pid, _lv, _rv in (   # (Vulpix, Litwick, Sizzlipede: Shield's patches; G14 12-15 - each patch's Gym Trainer
        (17, 27, 37, 24, ["Gym Trainer Darren", [[837, 24], [58, 24]]]),   # competes in its battles, 2-on-1, Bulbapedia's teams)
        (23, 18, 607, 25, ["Gym Trainer Chaka", [[850, 24], [757, 24]]]),
        (30, 26, 850, 25, ["Gym Trainer Elle", [[757, 24]]])):
    _add(_mm, _x, _y, {"text": "Wild Pokemon", "action": "EVENT", "no_tag": True, "_look": "mon:%d" % _pid,
                       "event": {"lines": [], "world": "galar_gyms", "mo_wild": [_pid, _lv], "mo_rival": _rv}})
_add(_mm, 24, 21, {"text": "Scoreboard", "action": "EVENT", "no_tag": True, "draw": "none",
                   "event": {"lines": [], "world": "galar_gyms", "mo_board": True}})
_add(_mm, 22, 22, _say("Referee", "Referee: Five points to clear the mission! Beat a wild Pokemon in the grass for one point,"
                      " catch it for two. Running away earns nothing!", _look=STAFF))
_mm["scenes"].append({"trigger": {"zone": [11, 11, 36, 45]}, "condition": ["world:galar_gyms:mo_done", "not:has_fire_badge"],
                      "flag": "gl_mo_field", "cast": [_cast(STAFF[6:], (22, 22), [
                          "Referee: Five points! Mission cleared.", "Referee: Kabu's waiting for you on the pitch."],
                          then="event:galar_mo_pitch")]})
# The pitch (Shield's g0110, as for the ceremony): Kabu at the centre circle.
_mr["gym_pitch"] = _room("MOTOSTOKE_PITCH", _MGYM)   # ("gym...": the Leader's walked-Gym flow, gym_lobby.leader_in_room)
_gp = _mr["gym_pitch"]
_py = next(y for y in range(len(_gp["art"]) - 1, 0, -1) if _gp["art"][y][103] in OPEN)
_gp["art"][_py][103] = "v"
_gp["exits"]["v"] = "OUT:%d,%d" % _MGYM
_add(_gp, 105, 73, [
    {"text": "Gym", "action": "GYM", "_look": KABU, "condition": ["not:has_fire_badge"]},
    _say("Kabu", "Kabu: Your fire burns brighter than mine today. Hammerlocke lies north, past the Wild Area's bridge.",
         _look=KABU, condition=["has_fire_badge"]),
])
# The send-off (G2 12-14; Bulbapedia's walkthrough, part 8): with three badges, Milo, Nessa and Kabu see you and Hop off
# outside Kabu's stadium, back to the Wild Area and north - played on the street, the three coming out of its door.
MO["scenes"].append(
    {"trigger": {"zone": [26, 79, 37, 85]}, "condition": ["has_fire_badge", "not:gl_mo_sendoff", "not:gl_wn_bede"],
     "flag": "gl_mo_sendoff",
     "cast": [_cast(MILO[6:], _MGYM, ["Milo: There you are! We couldn't let you go without a proper send-off."], stay=True),
              _cast(NESSA[6:], _MGYM, ["Nessa: Three badges already. Don't get comfy - the Gyms ahead bite back."],
                    stay=True),
              _cast(KABU[6:], _MGYM, ["Kabu: The Wild Area's north side is open to you now. Hammerlocke waits past the"
                                      " bridge.", "Kabu: Keep your flame burning, Challenger."], stay=True),
              _cast("gl_hop.png", (24, 84), ["Hop: Cheers, everyone! Right, mate - back to the Wild Area. Race you to"
                                             " the bridge!"], leave=[24, 90])]})
# Back down in the Wild Area (part 8): Bede stops Hop by the Motostoke steps and battles him; Hop loses badly.
WA["scenes"] = WA.get("scenes") or []
WA["scenes"].append(
    {"trigger": {"zone": [146, 82, 162, 93]}, "condition": ["has_fire_badge", "not:gl_wa_bede_hop", "not:gl_wn_bede"],
     "flag": "gl_wa_bede_hop",
     "cast": [_cast("gl_hop.png", (150, 86), ["Hop: The north side of the Wild Area, finally! Hammerlocke's just past the"
                                              " bridge."], stay=True),
              _cast(BEDE[6:], (160, 84), ["Bede: The Champion's little brother. Battle me - I want to see what that"
                                         " name is worth."], to=[155, 86], stay=True),
              {"as": 0, "lines": ["Hop: You're on! Wooloo, let's go!"], "face": "r", "cry": 831},
              {"as": 1, "lines": ["(Bede's Pokemon cut through Hop's team one after another...)"], "shake": True,
               "cry": 856, "face": "l"},
              {"as": 1, "lines": ["Bede: Pathetic. You're an embarrassment to your brother.",
                                  "Bede: Give up the Gym Challenge. It's wasted on you."], "leave": [166, 82]},
              {"as": 0, "lines": ["Hop: ...I lost. Properly lost.", "Hop: Go on ahead, mate. I need a bit of time to"
                                  " think."], "leave": [146, 82]}]})

# Into the town from the Outskirts' road: closed till you've come through the mine with Hop (Kabu sent Team Yell off).
_link("MOTOSTOKE", MO, "MOTOSTOKE_OUTSKIRTS", MOO)

# ======================================================================================================= Wild Area north
# Over the bridge across North Lake Miloch with three badges (Bulbapedia, part 9): Bridge Field (the Nursery, the Digging
# Duo), Stony Wilderness, Dusty Bowl, Giant's Mirror, Giant's Cap, Hammerlocke Hills, the Lake of Outrage (galar-2's map:
# Shield's a_wr0101 north half; each zone its own wild Pokemon). Breeder Chloe again; Bede at the dragon-head stairs up to
# Hammerlocke. Out over the water (the bike's water mode): the Lake of Outrage's balls and the TMs on Bridge Field's and
# Dusty Bowl's islands - placed below.
WN = _base("WILD_AREA_NORTH")
_WN_CUT = ("z_wr0136_WR_LEAGUESTAFFF_NPC", "z_wr0136_WR_ANGLER_NPC")
_used = {}
for _p in GEO["WILD_AREA_NORTH"]["people"]:
    if _p["name"] in _WN_CUT or _p["look"] not in _WA_CHAT or _p["name"].endswith(("BADRIVAL", "HORIDASHI_LOW",
                                                                                     "HORIDASHI_HIGH", "LEAGUESTAFF_M")):
        continue
    if _p["name"] == "z_wr0122_BREEDER_F":   # (the Bridge Field Nursery)
        _add(WN, _p["x"], _p["y"], {"text": "Pokemon Nursery", "action": "DAYCARE", "_look": STAND_INS[_p["look"]]})
        continue
    _n = _used.get(_p["look"], 0)
    _used[_p["look"]] = _n + 1
    _add(WN, _p["x"], _p["y"], _say(_WA_LOOK_NAME[_p["look"]], _WA_CHAT[_p["look"]][_n % 2],
                                    _look=STAND_INS[_p["look"]], no_tag=True))
# (the Digging Duo: 500 W a dig since G11 12-15 - src/world/galar_dig.py; Jordan 12-07: Sword's second Fossilized
#  Drake is found here, as in the games)
_add(WN, 215, 235, {"text": "Digger", "action": "EVENT", "event": {"world": "galar_dig", "brother": "skill", "lines": [
    "Skill brother: My brother digs steady. Me? Some days one find, some days a mountain of 'em!"]},
    "_look": STAND_INS["tr0049_00_wondervogel"]})
_add(WN, 213, 235, {"text": "Digger", "action": "EVENT", "event": {"world": "galar_dig", "brother": "stamina", "lines": [
    "Stamina brother: Fossils, stones, all sorts under this ground. I dig steady - two or three finds a go!"]},
    "_look": STAND_INS["tr0049_00_wondervogel"]})
_add(WN, 178, 37, _say("League staff", "League staff: Hammerlocke's up the stairs. Mind the dragon - it's only stone!",
                       _look=STAFF))
for _x, _y, _f, _g, _nm in ((74, 247, "gl_wn_water", {"WATER_STONE": 1}, "a Water Stone"),
                            (206, 69, "gl_wn_moon", {"MOON_STONE": 1}, "a Moon Stone"),
                            (171, 100, "gl_wn_sun", {"SUN_STONE": 1}, "a Sun Stone"),
                            (76, 130, "gl_wn_dawn", {"DAWN_STONE": 1}, "a Dawn Stone")):
    _ball(WN, _x, _y, _f, _g, _nm)
# 12-09 (Jordan: "Lake of Outrage next"): the balls out over the water, reached by the bike's water mode (gl_bike_water),
# from Bulbapedia's area pages: the Lake of Outrage's three (TM65 on the north shelf; the Focus Sash and Assault Vest on
# the northwest island), Bridge Field's island between the bridges and Dusty Bowl's northwest island (its evolution
# stones are hidden items: _canon_hidden). Shield's TMs as the TM of their move here.
for _x, _y, _f, _g, _nm in ((99, 29, "gl_wn_tm65", {"TM061": 1}, "TM061 (Shadow Claw)"),
                            (28, 87, "gl_wn_sash", {"FOCUS_SASH": 1}, "a Focus Sash"),
                            (58, 44, "gl_wn_vest", {"ASSAULT_VEST": 1}, "an Assault Vest"),
                            (177, 267, "gl_wn_tm75", {"TM039": 1}, "TM039 (Low Sweep)"),
                            (137, 66, "gl_wn_tm73", {"TM255": 1}, "TM255 (Cross Poison)")):
    _ball(WN, _x, _y, _f, _g, _nm)
_trainers(WN, [(230, 215, "Pokemon Breeder Chloe", "l")])
WN["scenes"] = [
    {"trigger": {"zone": [170, 38, 186, 46]}, "condition": ["not:gl_wn_bede"], "flag": "gl_wn_bede",
     "cast": [_cast(BEDE[6:], (177, 39), ["Bede: Oh, it's you. I just beat that friend of yours - Hop. It wasn't even"
                                         " close.", "Bede: He should give up on the Gym Challenge. Some people just"
                                         " aren't cut out for it.", "Bede: The Chairman's waiting for me in Hammerlocke."
                                         " Don't follow me."], leave=[176, 36])]},
]
# The hidden items (the file's own, each the likeliest of its table; a Large Leek given as a Leek). 12-07: the 21 on the
# Lake of Outrage's shore and Bridge Field's island are added too, with every map's, by _canon_hidden below.
WN["hidden"] = {
    "221,224": "POKE_BALLS", "188,246": "PUNGENT_ROOT", "162,273": "PUNGENT_ROOT", "161,272": "PUNGENT_ROOT",
    "221,209": "POKE_BALLS", "247,233": "POKE_BALLS", "205,207": "POKE_BALLS", "175,206": "REVIVE", "176,208":
    "POKE_BALLS", "177,207": "POKE_BALLS", "118,207": "POKE_BALLS", "116,206": "REVIVE", "106,219": "TINY_MUSHROOM",
    "79,243": "REVIVE", "124,265": "POKE_BALLS", "152,224": "HONEY", "205,232": "HONEY", "245,220": "TINY_MUSHROOM",
    "246,221": "TINY_MUSHROOM", "234,212": "PRETTY_FEATHER", "148,236": "TINY_MUSHROOM", "221,189": "STARDUST",
    "222,143": "STARDUST", "222,141": "STARDUST", "209,188": "STARDUST", "215,199": "POKE_BALLS", "194,180": "REVIVE",
    "152,189": "POKE_BALLS", "146,189": "REVIVE", "106,204": "STARDUST", "126,178": "STARDUST", "125,179": "POKE_BALLS",
    "124,178": "STARDUST", "229,186": "TINY_MUSHROOM", "205,193": "STARDUST", "179,165": "STARDUST", "176,168":
    "POKE_BALLS", "152,90": "POKE_BALLS", "148,74": "PUNGENT_ROOT", "147,75": "PUNGENT_ROOT", "152,83": "PUNGENT_ROOT",
    "144,94": "RARE_BONE", "162,75": "STARDUST", "184,80": "RARE_BONE", "200,91": "STARDUST", "211,111": "HONEY",
    "256,134": "HONEY", "133,99": "RARE_BONE", "171,140": "POKE_BALLS", "187,99": "STARDUST", "144,110": "RARE_BONE",
    "176,94": "RARE_BONE", "227,93": "STARDUST", "158,127": "REVIVE", "171,98": "STARDUST", "197,73": "RARE_BONE",
    "150,98": "FOSSILIZED_BIRD", "151,98": "FOSSILIZED_FISH", "191,111": "FOSSILIZED_DINO", "192,111": "FOSSILIZED_DRAKE",
    "206,129": "POKE_BALLS", "207,114": "POKE_BALLS", "210,88": "POKE_BALLS", "243,106": "PUNGENT_ROOT", "240,116":
    "PUNGENT_ROOT", "255,120": "PUNGENT_ROOT", "257,117": "PUNGENT_ROOT", "269,113": "POKE_BALLS", "258,61": "RARE_BONE",
    "258,104": "STARDUST", "276,60": "TINY_MUSHROOM", "264,95": "STARDUST", "217,37": "TINY_MUSHROOM", "200,31": "REVIVE",
    "170,68": "STARDUST", "148,53": "PRETTY_FEATHER", "106,22": "TINY_MUSHROOM", "233,38": "TINY_MUSHROOM", "231,14":
    "PRETTY_FEATHER", "181,34": "POKE_BALLS", "124,36": "POKE_BALLS", "115,84": "STICK", "115,76": "STICK", "112,75":
    "STICK", "104,75": "STICK", "103,83": "STICK", "115,107": "STARDUST", "94,106": "STICK", "73,102": "PUNGENT_ROOT",
    "72,103": "PUNGENT_ROOT", "70,118": "POKE_BALLS", "66,110": "PUNGENT_ROOT", "90,69": "PRETTY_FEATHER"}

# =========================================================================================================== Hammerlocke
# The castle city (Shield's a_0501: galar-2's map), first visit (Bulbapedia, part 10): Bede reports to Chairman Rose and
# Oleana; Rose shows you the stadium (a power plant) and sends you to the Vault; Leon hurries past, worried about Hop;
# Raihan at the Vault's hall, Sonia upstairs in the Vault (Galar's history, 2 Revives). Raihan's Gym is for later (seven
# badges); west to Route 6 and east to Route 7 are the next batches.
HL = _base("HAMMERLOCKE")
HL["art"][28][15] = HL["art"][30][16] = "."   # (the diagonal steps south of the Vault: the walk grid meets only at corners)
_letters = iter(LETTERS)
_ldoors = {}
for d in GEO["HAMMERLOCKE"]["doors"]:
    if d.get("to"):
        _ldoors.setdefault((d["x"], d["y"]), d["to"])
_LKIND = {"HAMMERLOCKE_CENTER": ("center", "center"), "HAMMERLOCKE_CENTER_2": ("center", "center_2"),
          "HAMMERLOCKE_CENTER_3": ("center", "center_3"), "HAMMERLOCKE_STADIUM": ("stadium", "stadium"),
          "HAMMERLOCKE_STATION": ("gate", "station"), "HAMMERLOCKE_BOUTIQUE": ("mart", "boutique"),
          "HAMMERLOCKE_SALON": ("house", "salon"), "HAMMERLOCKE_STORE": ("mart", "store"),
          "HAMMERLOCKE_VAULT": ("house", "vault")}
_LKIND.update({"HAMMERLOCKE_HOUSE_%d" % i: ("house", "house_%d" % i) for i in range(1, 6)})
HL["rooms"] = {}
_LDOOR = {}
for (_x, _y), _to in _ldoors.items():
    _LDOOR.setdefault(_to, (_x, _y))
    if _to in _LKIND:
        _door(HL, _x, _y, _LKIND[_to][0], _LKIND[_to][1], _letters)
        HL["rooms"][_LKIND[_to][1]] = _room(_to, (_x, _y))
    elif _to == "HAMMERLOCKE_VAULT_HALL":   # (two doors: the street's, and the courtyard's behind - up to the Vault)
        _door(HL, _x, _y, "house", "vault_hall", _letters)
_HALL_ST, _HALL_CY = (23, 20), (18, 15)
_vh = HL["rooms"]["vault_hall"] = _room("HAMMERLOCKE_VAULT_HALL", _HALL_ST)
_vh["art"][7][2] = "g"
_vh["exits"]["g"] = "OUT:%d,%d" % _HALL_CY
_lr = HL["rooms"]
for _rn in ("center", "center_2", "center_3"):
    _add(_lr[_rn], 9, 5, {"text": "Nurse", "action": "HEAL", "_look": STAND_INS["tr0138_00_pc"]})
    _add(_lr[_rn], 13, 6, {"text": "Shop", "action": "SHOP", "_look": STAND_INS["tr0142_00_clerkM"]})
    _add(_lr[_rn], 4, 7, _say("Cafe waiter", "Waiter: A cuppa with a view of the castle - Hammerlocke's finest!",
                              _look=STAND_INS["tr0035_00_waiter"]))
_add(_lr["center"], 14, 9, _say("Hiker", "The Wild Area's stairs come up right by the stadium. Best view in Galar!",
                                _look=STAND_INS["tr0049_00_wondervogel"], no_tag=True))
_add(_lr["center_2"], 11, 11, _say("Young man", "Raihan's the strongest Gym Leader there is. Only Leon beats him!",
                                   _look=STAND_INS["tr0149_00_youngM"], no_tag=True))
_add(_lr["center_3"], 11, 11, _say("Businessman", "The trains from here run all over Galar. Wyndon's at the end of the"
                                   " line.", _look=STAND_INS["tr0151_00_middleM"], no_tag=True))
_add(_lr["station"], 11, 5, _say("Station staff", "Staff: The line north to Wyndon's for Challengers with all eight"
                                 " badges. Trains to Motostoke and Wedgehurst any time!", _look=RAILMAN))
_add(_lr["station"], 16, 11, _say("Girl", "We're off to see the Champion Cup in Wyndon one day!",
                                  _look=STAND_INS["tr0148_00_childrenF"], no_tag=True))
_add(_lr["boutique"], 7, 5, _say("Boutique clerk", "Clerk: Hammerlocke's own styles. Very regal, very dragon!",
                                 _look=STAND_INS["tr0051_00_women"]))
_add(_lr["salon"], 8, 10, _say("Stylist", "Stylist: A new look for a new city? Sit down, sit down!",
                               _look=STAND_INS["tr0051_00_women"]))
_add(_lr["store"], 8, 2, {"text": "Cafe Master", "action": "EVENT", "_look": "sheet:gl_cafemaster.png", "event": {"world": "galar_sweets", "cafe": "hammerlocke"}})   # (the Battle Cafe: Shield's cafe door - G8)
_add(_lr["store"], 15, 5, _say("Student", "I beat the Cafe Master and got a Love Sweet! My Milcery's going to love it!",
                               _look=STAND_INS["tr0147_00_childrenM"], no_tag=True))
# The houses: Black Belt Brian (his Cottonee's Focus Sash), the Soothe Bell girl, the Heat Rock gentleman.
_add(_lr["house_1"], 2, 8, [
    {"text": "Black Belt Brian", "action": "EVENT", "_look": STAND_INS["tr0155_00_muscle"],
     "condition": ["not:gl_hl_brian"],
     "event": {"lines": ["Brian: My Cottonee holds a Focus Sash. One hit can't knock it out! Try me!"],
               "flag": "gl_hl_brian", "battle": {
                   "name": "Black Belt Brian", "class": "BLACK_BELT", "sprite": "blackbelt.png", "team": [546],
                   "levels": [2], "rewards": {"balls": 1, "FOCUS_SASH": 1},
                   "dialogue": {"player_won": ["Brian: Hah! You found a way. Keep the sash - you earned it!"]}}}},
    _say("Black Belt Brian", "Brian: A Focus Sash holds on at the last moment. Like a true Black Belt!",
         _look=STAND_INS["tr0155_00_muscle"], condition=["gl_hl_brian"]),
])
_add(_lr["house_2"], 5, 4, [
    {"text": "Girl", "action": "EVENT", "_look": STAND_INS["tr0150_00_youngF"], "condition": ["not:gl_hl_soothe"],
     "event": {"lines": ["Girl: Your Pokemon look so happy with you! Here - a Soothe Bell makes them happier still."],
               "gift_item": {"SOOTHE_BELL": 1}, "flag": "gl_hl_soothe"}},
    _say("Girl", "Girl: Some Pokemon evolve when they're really, really happy!", _look=STAND_INS["tr0150_00_youngF"],
         condition=["gl_hl_soothe"]),
])
_add(_lr["house_2"], 3, 6, _say("Woman", "My daughter gives everyone presents. She's far too kind!",
                                _look=STAND_INS["tr0152_00_middleF"]))
_add(_lr["house_3"], 3, 6, _say("Madam", "The Vault holds Galar's oldest treasures. The Chairman funds the research.",
                                _look=STAND_INS["tr0154_00_oldF"]))
_add(_lr["house_4"], 7, 9, [
    {"text": "Gentleman", "action": "EVENT", "_look": STAND_INS["tr0153_00_oldM"], "condition": ["not:gl_hl_heatrock"],
     "event": {"lines": ["Gentleman: The weather in Galar's never the same twice. Here - a Heat Rock makes sunshine"
                         " last longer."], "gift_item": {"HEAT_ROCK": 1}, "flag": "gl_hl_heatrock"}},
    _say("Gentleman", "Gentleman: A sunny day in Galar! Make the most of it.", _look=STAND_INS["tr0153_00_oldM"],
         condition=["gl_hl_heatrock"]),
])
_add(_lr["house_5"], 5, 6, _say("Man", "Hammerlocke's castle walls are hundreds of years old. The stadium's built right"
                                " inside them!", _look=STAND_INS["tr0155_00_muscle"]))
# The stadium's front hall: Rose's tour (the stadium's a power plant; the Vault), Ball Guy.
_ls = _lr["stadium"]
_add(_ls, 4, 12, [
    {"text": "Ball Guy", "action": "EVENT", "_look": BALL_GUY, "condition": ["not:gl_hl_ball_guy"],
     "event": {"lines": ["Ball Guy: Ball Guy in the castle city! A Level Ball - the stronger you are, the better it works!"],
               "gift_item": {"LEVEL_BALL": 1}, "flag": "gl_hl_ball_guy"}},
    _say("Ball Guy", "Ball Guy: Raihan's Gym is the last before the finals! Ball Guy will be cheering!", _look=BALL_GUY,
         condition=["gl_hl_ball_guy"]),
])
_add(_ls, 2, 16, _say("Receptionist", "Receptionist: Raihan's Gym Challenge is for Challengers with seven badges. See you"
                      " then!", _look=STAFF))
_add(_ls, 2, 19, {"text": "Shop", "action": "SHOP", "_look": STAND_INS["tr0142_00_clerkM"]})
_add(_ls, 10, 14, _say("Fan", "Raihan takes a selfie after every battle. Win or lose!", _look=STAND_INS["tr0155_00_muscle"],
                       no_tag=True))
_ls["scenes"] = [
    {"trigger": "enter", "condition": ["gl_hl_rose", "not:gl_hl_stadium"], "flag": "gl_hl_stadium",
     "cast": [_cast(ROSE[6:], (7, 23), ["Chairman Rose: Welcome to Hammerlocke Stadium! Did you know it's a power plant"
                                        " too? The energy from beneath it lights all of Galar.",
                                        "Chairman Rose: Galar's history is fascinating. Visit the Vault at the west end"
                                        " of town - Sonia's researching there.", "Chairman Rose: Now - work calls!"],
                    leave=[6, 29]),
              _cast("gl_oleana.png", (5, 23), ["Oleana: This way, Chairman."], leave=[6, 29])]},
]
# The Vault's hall (Raihan) and the Vault upstairs (Sonia: 2 Revives).
_add(_vh, 17, 8, _say("Raihan", "Raihan: You're the Challenger Leon's always on about! Sonia's up in the Vault - out the"
                      " back door, across the courtyard.", _look="sheet:kx_ace_m.png",
                      condition=["not:gl_hl_sonia"]))
_add(_vh, 13, 11, _say("Gym Trainer", "Gym Trainer: Raihan guards the Vault for the city. Dragons and treasure - very"
                       " Hammerlocke!", _look="sheet:kx_ace_f.png"))
_lv = _lr["vault"]
_add(_lv, 9, 8, [
    _ev("Sonia", SONIA, "galar_hl_sonia", ["not:gl_hl_sonia"]),
    _say("Sonia", "Sonia: Two heroes and two Pokemon... I'll work it out. Off you go, Challenger!", _look=SONIA,
         condition=["gl_hl_sonia"]),
])
_add(_lv, 9, 6, _say("Raihan", "Raihan: The tapestry shows Galar's two heroes. Leon reckons he'll be a hero too, one"
                     " day. Here - my League Card. Beat me when you've seven badges!", _look="sheet:kx_ace_m.png",
                     condition=["gl_hl_sonia"]))
# Hammerlocke itself.
HL["scenes"] = [
    {"trigger": {"zone": [80, 37, 90, 44]}, "condition": ["not:gl_hl_rose"], "flag": "gl_hl_rose",
     "cast": [_cast(BEDE[6:], (84, 36), ["Bede: Chairman! I beat Hop in the Wild Area. Only a few badges more."],
                    leave=[85, 24]),
              _cast("gl_oleana.png", (84, 35), ["Oleana: Bede. Come with me - the Chairman has other business."],
                    leave=[85, 24]),
              _cast(ROSE[6:], (85, 35), ["Chairman Rose: Ah, our other Challenger! Splendid timing.",
                                         "Chairman Rose: Come and see the stadium - it's quite something."],
                    leave=[85, 24])]},
    {"trigger": {"zone": [40, 17, 70, 26]}, "condition": ["gl_hl_stadium", "not:gl_hl_leon"], "flag": "gl_hl_leon",
     "cast": [_cast("gl_leon.png", (66, 21), ["Leon: Oh - it's you! Have you seen Hop? I heard he lost to Bede.",
                                             "Leon: I'm meant to meet the Chairman, but... which way's the stadium?",
                                             "Leon: Right! This way. Probably. See you!"], leave=[100, 21])]},
]
_add(HL, 126, 21, _say("League staff", "League staff: Route 7 is for Challengers with five badges. Ballonlea first!",
                      _look=STAFF, condition=["not:gl_hl_opal"]))   # (the Route 7 gate: open once Opal's brought you back)
_add(HL, 21, 20, [
    {"text": "Woman", "action": "EVENT", "_look": STAND_INS["tr0150_00_youngF"], "condition": ["not:gl_hl_trade"],
     "event": {"lines": ["Woman: My Togepi, Snips, is lovely, but I've always wanted a Toxel. Would you trade?"],
               "trade": {"want": 848, "give": 175}, "flag": "gl_hl_trade",
               "fail": ["Woman: No Toxel? The Nursery on Route 5 hands them out, I hear."],
               "done": ["Woman: Ooh, it's buzzing! Look after Snips for me."]}},
    _say("Woman", "Woman: Toxel's sparking all over my flat. I love it!", _look=STAND_INS["tr0150_00_youngF"],
         condition=["gl_hl_trade"]),
])
_HL_CHAT = {"tr0150_00_youngF": ["Raihan's Gym is the last stop before the Champion Cup. The toughest of the lot!",
                                 "The castle walls are hundreds of years old. Hammerlocke's history is everywhere."],
            "tr0148_00_childrenF": ["The dragon on the stairs is my favourite! It looks so fierce!",
                                    "Have you seen the Vault? There's a tapestry with two heroes!"],
            "tr0147_00_childrenM": ["Raihan's got a Duraludon! It's like a building made of metal!",
                                    "The trains go everywhere from here. Even Wyndon!"],
            "tr0153_00_oldM": ["In my day, Hammerlocke's lords lived in that castle. Now it's a stadium!",
                               "The Chairman's power plant keeps the lights on all over Galar."],
            "tr0155_00_muscle": ["Lift with your legs! Hammerlocke's hills make strong Trainers.",
                                 "The Wild Area's stairs come out right here. I run them every morning!"],
            "tr0146_00_infantF": ["Dragons! Dragons everywhere!", "I want to be a Gym Leader like Raihan!"]}
_used = {}
for _p in GEO["HAMMERLOCKE"]["people"]:
    if _p.get("who") or _p["look"] not in _HL_CHAT or "SUB_" in _p["name"] or _p["name"].endswith("YOUNG_F_3"):
        continue
    if 82 <= _p["x"] <= 87 and 30 <= _p["y"] <= 42:   # (Rose's crowd outside the stadium: out of the way of the scene)
        continue
    _n = _used.get(_p["look"], 0)
    _used[_p["look"]] = _n + 1
    _add(HL, _p["x"], _p["y"], _say("Townsperson", _HL_CHAT[_p["look"]][_n % 2], _look=STAND_INS[_p["look"]],
                                    no_tag=True))
# The item balls (Bulbapedia, part 10, matched to the spots it describes); the Strawberry Sweet southwest of the Poke Ball
# statue by the station (G8 12-15: Alcremie's sweets). G3 12-14: Paula's Old Letter by the vault (for Frank in Ballonlea; her Reaper Cloth is left where she stood
# once it's delivered) and the boy who borrows an Applin (Shield's Sweet Apple, Sword's Tart Apple) - Shield's own spots.
_add(HL, 16, 22, [
    {"text": "Paula", "action": "EVENT", "_look": STAND_INS["tr0148_00_childrenF"], "condition": ["not:gl_hl_letter"],
     "event": {"lines": ["Paula: Oh! Are you going on to Ballonlea? Could you take this letter to my great-grandad, Frank?",
                         "Paula: He lives in the house at the south of the village. It's ever so old!"],
               "gift_item": {"OLD_LETTER": 1}, "flag": "gl_hl_letter"}},
    _say("Paula", "Paula: Did you find Grandad Frank yet? The south house in Ballonlea!",
         _look=STAND_INS["tr0148_00_childrenF"], condition=["gl_hl_letter", "not:gl_bl_scarf"]),
])
_add(HL, 17, 22, {"text": "Item ball", "action": "EVENT", "no_tag": True, "_look": BALL, "flag_condition": "not gl_hl_reaper",
                  "condition": ["gl_bl_scarf"],   # (only once the letter's been delivered, as Shield)
                  "event": {"lines": ["You found a Reaper Cloth!"], "gift_item": {"REAPER_CLOTH": 1}, "flag": "gl_hl_reaper"}})
_add(HL, 27, 25, _both(
    [{"text": "Boy", "action": "EVENT", "_look": STAND_INS["tr0147_00_childrenM"], "condition": ["not:gl_hl_applin"],
      "event": {"lines": ["Boy: Is that an Applin? Can I borrow it for a minute? I just want to see it up close!",
                          "Boy: Wow... thanks! Here - I've got a spare apple. It's a sour one."],
                "requires": ["party_has:840"], "gift_item": {"TART_APPLE": 1}, "flag": "gl_hl_applin",
                "fail": ["Boy: I'd love to see an Applin up close. They live inside apples, you know!"]}}],
    [{"text": "Boy", "action": "EVENT", "_look": STAND_INS["tr0147_00_childrenM"], "condition": ["not:gl_hl_applin"],
      "event": {"lines": ["Boy: Is that an Applin? Can I borrow it for a minute? I just want to see it up close!",
                          "Boy: Wow... thanks! Here - I've got a spare apple. It's a sweet one."],
                "requires": ["party_has:840"], "gift_item": {"SWEET_APPLE": 1}, "flag": "gl_hl_applin",
                "fail": ["Boy: I'd love to see an Applin up close. They live inside apples, you know!"]}}]))
for _x, _y, _f, _g, _nm in ((58, 19, "gl_hl_hyper", {"HYPER_POTION": 2}, "2 Hyper Potions"),
                            (27, 18, "gl_hl_muscle", {"MUSCLE_BAND": 1}, "a Muscle Band"),
                            (29, 27, "gl_hl_tm29", {"TM002": 1}, "TM002 (Charm)"),
                            (121, 12, "gl_hl_wise", {"WISE_GLASSES": 1}, "Wise Glasses"),
                            (108, 13, "gl_hl_great", {"GREAT_BALL": 2}, "2 Great Balls"),
                            (113, 23, "gl_hl_sweet", {"STRAWBERRY_SWEET": 1}, "a Strawberry Sweet")):
    _ball(HL, _x, _y, _f, _g, _nm)
HL["hidden"] = {"114,6": "RARE_CANDY", "89,35": "NUGGET", "31,20": "X_ATTACK", "60,23": "SUPER_REPEL", "101,37": "DIRE_HIT"}
# The Hammerlocke Hills stairs and the city's south gate (a warp both ways in the file).
_wx, _wy = _door_of("WILD_AREA_NORTH", "HAMMERLOCKE")
_hx, _hy = _LDOOR["WILD_AREA_NORTH"]
WN["art"][_wy][_wx] = "h"
WN["exits"]["h"] = "HAMMERLOCKE"
WN["edge_to"]["%d,%d" % (_wx, _wy)] = [_hx, _hy]
HL["art"][_hy][_hx] = "h"
HL["exits"]["h"] = "WILD_AREA_NORTH"
HL["edge_to"]["%d,%d" % (_hx, _hy)] = [_wx, _wy]

# ============================================================================================================== Route 6
# Batch 6 (Bulbapedia's walkthrough, parts 10-11): west out of Hammerlocke once Sonia's shown you the Vault. Two Team Yell
# grunts on the bridge, one after the other; Hop goes past, low after losing to Bede; Opal introduces herself. The route's
# west end (its camp, Cara Liss the fossil scientist, most of its trainers) is drawn on Stow-on-Side's map, as in the file.
ALLISTER, OPAL = "sheet:gl_allister.png", "sheet:gl_opal.png"   # (Jordan's sheets 12-06: dev/builders/galar_people.py)
R6 = _base("ROUTE_6")
R6["split"] = True   # (two parts, each met from Stow-on-Side's corner: the ledge by Ruth, and the bridge)
_trainers(R6, [(0, 47, "Backpacker Ruth", "r"), (5, 53, "Beauty Anita", "d")])
_ball(R6, 0, 57, "gl_r6_ultra", {"ULTRA_BALL": 3}, "3 Ultra Balls")
_add(R6, 33, 52, _say("League staff", "League staff: Stow-on-Side's west along the route. Its Gym is the next one!",
                      _look=STAFF))
R6["scenes"] = [
    {"trigger": {"zone": [14, 51, 24, 55]}, "condition": ["not:gl_r6_yell_1"], "flag": "gl_r6_yell_s1",
     "cast": [_cast(YELL[6:], (13, 54), ["Grunt: Oi! How'd you get out of Hammerlocke? This bridge is Team Yell's!",
                                        "Grunt: Fewer Challengers, better chances for Marnie!"],
                    then="event:galar_r6_yell_1")]},
    {"trigger": {"zone": [14, 51, 24, 55]}, "condition": ["gl_r6_yell_1", "not:gl_r6_yell_2"], "flag": "gl_r6_yell_s2",
     "cast": [_cast("gl_yell_f.png", (12, 53), ["Grunt: My turn! You won't get past me!"], then="event:galar_r6_yell_2")]},
    {"trigger": {"zone": [10, 51, 24, 55]}, "condition": ["gl_r6_yell_2", "not:gl_r6_opal"], "flag": "gl_r6_opal_s",
     "cast": [_cast("gl_hop.png", (18, 52), ["Hop: Oh... hey. I lost to Bede. Properly lost.",
                                            "Hop: I'm still going, though. Stow-on-Side's next. See you there."],
                    leave=[1, 54]),
              _cast(OPAL[6:], (18, 53), ["(An old lady with a parasol steps out onto the bridge...)"],
                    then="event:galar_r6_opal")]},
]
# Route 6 and Hammerlocke's west gate (a warp both ways in the file).
_rx, _ry = _door_of("ROUTE_6", "HAMMERLOCKE")
_hx, _hy = _door_of("HAMMERLOCKE", "ROUTE_6")
R6["art"][_ry][_rx] = "h"
R6["exits"]["h"] = "HAMMERLOCKE"
R6["edge_to"]["%d,%d" % (_rx, _ry)] = [_hx, _hy]
HL["art"][_hy][_hx] = "w"
HL["exits"]["w"] = "GALAR_ROUTE_6"
HL["edge_to"]["%d,%d" % (_hx, _hy)] = [_rx, _ry]
HL["barred"] = [{"tiles": [[_hx, _hy]], "look": "unseen", "until": {"condition": ["gl_hl_sonia"]},
                 "lines": ["(Team Yell Grunt: Route 6's closed! ...Go and see the Vault or something, yeah?)"]}]
_add(HL, 9, 21, _say("Team Yell Grunt", "Grunt: Route 6's closed! Team Yell's orders! ...Come back later, yeah?",
                     _look=YELL, condition=["not:gl_hl_sonia"]))

# ========================================================================================================= Stow-on-Side
# The market town on the cliffs (Shield's a_0601 with Route 6's west end in its south-east corner: the camp, Cara Liss,
# five trainers). Hop at the foot of the stadium stairs (his new team); Opal with Allister's League Card; Allister's Gym
# (Shield: the Ghost Gym) - its front room, the mission (the long hall's three teacup courses: src/world/galar_teacup.py)
# and the pitch. After the badge: Bede at the mural, Rose disqualifies him, Sonia and the two statues.
ST = _base("STOW_ON_SIDE")
_letters = iter(LETTERS)
_sdoors = {}
for d in GEO["STOW_ON_SIDE"]["doors"]:
    if d.get("to"):
        _sdoors.setdefault(d["to"], (d["x"], d["y"]))
ST["rooms"] = {}
for _to, (_kind, _rn) in {"STOW_CENTER": ("center", "center"), "STOW_HOUSE_1": ("house", "house_1"),
                          "STOW_HOUSE_2": ("house", "house_2"), "STOW_GYM_ALLISTER": ("gym", "gym_front")}.items():
    _door(ST, *_sdoors[_to], _kind, _rn, _letters)
    ST["rooms"][_rn] = _room(_to, _sdoors[_to])
_SGYM = _sdoors["STOW_GYM_ALLISTER"]
_sr = ST["rooms"]
_add(_sr["center"], 9, 5, {"text": "Nurse", "action": "HEAL", "_look": STAND_INS["tr0138_00_pc"]})
_add(_sr["center"], 13, 6, {"text": "Shop", "action": "SHOP", "_look": STAND_INS["tr0142_00_clerkM"]})
_add(_sr["center"], 4, 7, _say("Cafe waiter", "Waiter: A cuppa after the climb? Stow-on-Side's all stairs!",
                               _look=STAND_INS["tr0035_00_waiter"]))
_add(_sr["center"], 12, 11, _say("Hiker", "Route 6's ledges are murder on the knees. Worth it for the view!",
                                 _look=STAND_INS["tr0049_00_wondervogel"], no_tag=True))
_add(_sr["center"], 5, 11, _say("Man", "The market here sells things you won't find anywhere else in Galar.",
                                _look=STAND_INS["tr0155_00_muscle"], no_tag=True))
_add(_sr["house_1"], 7, 7, _say("Old lady", "The mural up the hill is older than anyone can remember. Lovely, isn't it?",
                                _look=STAND_INS["tr0154_00_oldF"]))
_add(_sr["house_1"], 7, 5, _say("Girl", "Grandma says the mural tells a story. I just think it's pretty!",
                                _look=STAND_INS["tr0148_00_childrenF"]))
_add(_sr["house_2"], 7, 7, [
    {"text": "Cabbie", "action": "EVENT", "_look": STAND_INS["tr0149_00_youngM"], "condition": ["not:gl_st_fly"],
     "event": {"lines": ["Cabbie: I drive a Flying Taxi! My Corviknight knows the skies of Galar like the back of its"
                         " wing.", "Cabbie: Here - teach your own Pokemon to fly.", "{player_name} received TM097 (Fly)!"],
               "gift_item": {"TM097": 1}, "flag": "gl_st_fly"}},
    _say("Cabbie", "Cabbie: Off duty today. Even Corviknight needs a rest!", _look=STAND_INS["tr0149_00_youngM"],
         condition=["gl_st_fly"]),
])
# Stow-on-Side Stadium, built once for each version (Jordan 12-06: the Sword / Shield pick). Shield: Allister (Ghost) in the
# rooms the door opens; Sword: Bea (Fighting) in her own (Shield's file holds both Gyms: STOW_GYM_BEA, _MISSION, STOW_PITCH_BEA
# - the same halls in her colours; the cup ride is the same in both, Bulbapedia's walkthrough part 10). On a Sword save each
# room "becomes" hers (walk_town._room_for), so the events that name "gym_front" / "gym" / "gym_pitch" serve both.
BEA = "sheet:gl_bea.png"   # (Jordan's sheet 12-06, by Zender1752: CREDITS.md)
_STOW_GYMS = (
    ("", "ALLISTER", ALLISTER, "sheet:kx_hex_maniac.png", ("hex_maniac.png", "hex_maniac.png"), "galar_st_mission", {
        "badge": "Gym Trainer: The Ghost Badge! Glimwood Tangle's past the stadium, on the way to Ballonlea.",
        "ball": "Ball Guy: Allister's Gym is spooky! Ball Guy is not scared. ...Much.",
        "boy": "Allister never takes his mask off. Not even to eat!",
        "ref": "Referee: Hop in a teacup and ride the three courses down the hall, Challenger! Steer with care - the ghostly hands will fling you about.",
        "field": ["Referee: Mission cleared! You made it through the dark.", "Referee: Allister's waiting for you on the pitch."],
        "after": "Allister: ...You won. The ghosts like you. Ballonlea's through the Tangle."}, (
        (12, 165, "Gym Trainer Clive", "r", [710, 708, 710], [31, 31, 31], "Gym Trainer Clive: Boo! ...Did I scare you?",
         "Gym Trainer Clive: I'm the one who's scared now...", "Gym Trainer Clive: Keep going. It only gets darker."),
        (19, 109, "Gym Trainer Lynne", "l", [2031], [32], "Gym Trainer Lynne: My Corsola's been waiting a very long time...",
         "Gym Trainer Lynne: Faded away...", "Gym Trainer Lynne: Allister's quiet, but don't underestimate him."),
        (18, 26, "Gym Trainer Roy", "d", [93, 426], [33, 33], "Gym Trainer Roy: Last ghost before the pitch! Hehehe!",
         "Gym Trainer Roy: Spirited away!", "Gym Trainer Roy: The pitch is just ahead. Allister's waiting."))),
    ("_sw", "BEA", BEA, ("sheet:kx_blackbelt.png", "sheet:kx_battle_girl.png"), ("blackbelt.png", "battle_girl.png"),
     "galar_st_mission_sw", {
        "badge": "Gym Trainer: The Fighting Badge! Glimwood Tangle's past the stadium, on the way to Ballonlea.",
        "ball": "Ball Guy: Bea trains from dawn till dusk! Ball Guy gets tired just watching.",
        "boy": "Bea's the youngest Gym Leader ever. She hardly says a word - she just trains!",
        "ref": "Referee: Hop in a teacup and ride the three courses down the hall, Challenger! Steer with care - the gloves will punch you across.",
        "field": ["Referee: Mission cleared! What a ride.", "Referee: Bea's waiting for you on the pitch."],
        "after": "Bea: ...A fine battle. Train hard, and you'll go further still. Ballonlea's through the Tangle."}, (
        (12, 165, "Gym Trainer Ian", "r", [759, 760], [31, 32], "Gym Trainer Ian: Bea's training made us tough! Hi-yah!",
         "Gym Trainer Ian: Ugh... knocked out.", "Gym Trainer Ian: Keep riding. The gloves get trickier."),
        (19, 109, "Gym Trainer Claire", "l", [2024], [32], "Gym Trainer Claire: My Farfetch'd's leek is sharper than you'd think!",
         "Gym Trainer Claire: Well fought!", "Gym Trainer Claire: Bea doesn't talk much. She lets her fists do it."),
        (18, 26, "Gym Trainer Simon", "d", [106, 107], [33, 33], "Gym Trainer Simon: Last fighter before the pitch! Kick and punch!",
         "Gym Trainer Simon: Down for the count!", "Gym Trainer Simon: The pitch is just ahead. Bea's waiting."))),
)
_SB = "world:galar_story:badge_stow"
for _sfx, _who, _look, _tlook, _tspr, _mission, _w, _gtr in _STOW_GYMS:
    _cond = ["world:galar_story:version_sword"] if _sfx else None
    if _sfx:   # (Bea's three rooms: the door's rooms become hers on a Sword save)
        _sr["gym_front" + _sfx] = _room("STOW_GYM_" + _who, _SGYM)
        for _rn in ("gym_front", "gym", "gym_pitch"):
            _sr[_rn]["becomes"] = {"room": _rn + _sfx, "condition": _cond}
    _tl = _tlook if isinstance(_tlook, tuple) else (_tlook, _tlook)
    # The stadium's front hall (Shield's g0201): the sign-up, Ball Guy, the clerks.
    _sg = _sr["gym_front" + _sfx]
    _add(_sg, 13, 10, [
        _ev("Gym Trainer", _tl[1], _mission, ["not:" + _SB]),
        _say("Gym Trainer", _w["badge"], _look=_tl[1], condition=[_SB]),
    ])
    _add(_sg, 18, 9, {"text": "Shop", "action": "SHOP", "_look": STAND_INS["tr0142_00_clerkM"]})
    _add(_sg, 15, 21, [
        {"text": "Ball Guy", "action": "EVENT", "_look": BALL_GUY, "condition": ["not:gl_st_ball_guy"],
         "event": {"lines": ["Ball Guy: Ball Guy on the cliffs! A Heavy Ball - for the big, heavy ones!"],
                   "gift_item": {"HEAVY_BALL": 1}, "flag": "gl_st_ball_guy"}},
        _say("Ball Guy", _w["ball"], _look=BALL_GUY, condition=["gl_st_ball_guy"]),
    ])
    _add(_sg, 7, 15, _say("Boy", _w["boy"], _look=STAND_INS["tr0147_00_childrenM"], no_tag=True))
    # The mission (Shield's g0202): the long hall north from the referee's end; three Gym Trainers on the way.
    _sr["gym" + _sfx] = _room("STOW_GYM_%s_MISSION" % _who, _SGYM)
    _sm = _sr["gym" + _sfx]
    _sm["art"][238][17] = "v"
    _sm["exits"]["v"] = "OUT:%d,%d" % _SGYM
    _add(_sm, 14, 225, _say("Referee", _w["ref"], _look=STAFF))
    # (12-09, "Gym puzzles next": the cup ride - src/world/galar_teacup.py. The three courses between the file's goal
    #  arches, its cups at their tops, its 15 hands on springs (PushBack_NN at the file's spots, each flinging the way its
    #  turn faces: 0 back uphill, 180 on down, +-90 sideways - galar_rom_tools swplace's gate records))
    _STG = {f["id"].rsplit("_", 1)[-1]: (f["x"], f["y"]) for f in GEO["STOW_GYM_%s_MISSION" % _who]["file_gates"]
            if "PushBack_" in f["id"]}
    _RY = {"00": 0, "01": 0, "02": 0, "03": 0, "04": 0, "05": 0, "06": 0, "07": 0, "08": 180, "09": 90, "10": 180,
           "11": 90, "12": 0, "13": -90, "14": 180}
    _FACE = {0: (0, 1), 180: (0, -1), 90: (1, 0), -90: (-1, 0)}
    for _zn in (_sm.get("cam") or {}).get("zones") or []:   # (Jordan 12-09: Shield's camera over the courses - high, nearly
        if _zn.get("pitch") == [63.0]:                       #  straight down, the course's whole width in view, the same between
            _zn["pitch"], _zn["dist"] = [76.0], 19.0         #  the cups; its 63 degree zone (y 38 - 214) with Shield's distance)
            _xs = [p[0] for t in _zn["tris"] for p in t]; _zs = [p[1] for t in _zn["tris"] for p in t]   # (the file gives one
            _a, _b, _c, _d = min(_xs), max(_xs), min(_zs), max(max(_zs), 215.5)                               #  triangle - half the
            _zn["tris"] = [[[_a, _c, 0.0], [_b, _c, 0.0], [_a, _d, 0.0]], [[_b, _c, 0.0], [_b, _d, 0.0], [_a, _d, 0.0]]]   # hall)
    _sm["cam_turn"] = 180   # (Jordan 12-09: Shield's camera looks back down the hall - the cup comes down the screen)
    _sm["teacup"] = {"courses": [[1, 172, 30, 214], [1, 116, 30, 158], [1, 49, 30, 102]],
                     "cups": [[16, 212], [16, 156], [16, 100]],
                     "hands": [[_STG[k][0], _STG[k][1]] + list(_FACE[_RY[k]]) for k in sorted(_STG)],
                     "prop": "gl_teacup_" + ("bea" if _sfx else "allister"),
                     "hit": ("A boxing glove on a spring punched the cup away!" if _sfx else
                             "A ghostly hand on a spring flung the cup away!")}
    _sm["moves"], _sm["scenes"] = {}, []
    for _i, (_x, _y, _nm, _f, _team, _lv, _intro, _won, _done) in enumerate(_gtr):
        _fl = "gym_trainer_STOW_ON_SIDE_%d" % _i
        _add(_sm, _x, _y, {"text": _nm, "action": "EVENT", "_look": _tl[_i % 2],
                           "event": {"lines": [_intro], "flag": _fl, "battle": {
                               "name": _nm, "class": "GYM_TRAINER", "sprite": _tspr[_i % 2], "team": _team, "levels": _lv,
                               "rewards": {"balls": 2}, "dialogue": {"player_won": [_won]}}, "done": [_done]}})
        _sm["moves"]["%d,%d" % (_x, _y)] = {"m": "face", "d": _f, "s": 4}
        _sm["scenes"].append({"who": _nm, "trigger": "sight", "approach": True, "then": "talk", "after": "home",
                              "flag": _fl + "_spotted", "flag_condition": "not " + _fl})
    _sm["scenes"].append({"trigger": {"zone": [14, 9, 17, 14]}, "condition": ["not:" + _SB], "flag": "gl_st_field",
                          "cast": [_cast(STAFF[6:], (16, 16), list(_w["field"]), then="event:galar_st_pitch")]})
    # The pitch (Shield's g0210): the Leader at the centre circle.
    _sr["gym_pitch" + _sfx] = _room("STOW_PITCH_" + _who, _SGYM)   # ("gym...": the Leader's walked-Gym flow)
    _spp = _sr["gym_pitch" + _sfx]
    _py = next(y for y in range(len(_spp["art"]) - 1, 0, -1) if _spp["art"][y][103] in OPEN)
    _spp["art"][_py][103] = "v"
    _spp["exits"]["v"] = "OUT:%d,%d" % _SGYM
    _add(_spp, 105, 73, [
        {"text": "Gym", "action": "GYM", "_look": _look, "condition": ["not:" + _SB]},
        _say(_who.title(), _w["after"], _look=_look, condition=[_SB]),
    ])
# Stow-on-Side itself: Route 6's corner (Cara Liss, the trainers), the town (Hop, Opal, the mural).
_trainers(ST, [(57, 64, "Artist Duncan", "l"), (52, 74, "Model Nicola", "d"), (48, 78, "Backpacker Diane", "r"),
               (50, 82, "Medical Team Iwan and Evelyn", "d")])
_add(ST, 49, 82, _say("Doctor Evelyn", "Evelyn: We're on call for Challengers who push too hard. Rest when you need to!",
                      _look="sheet:gl_doctor_f.png"))
_add(ST, 42, 71, {"text": "Cara Liss", "action": "NPC", "target": "fossil_lab", "_look": "sheet:g5_cara_liss.png"})   # (Jordan's Gemini sheet, 12-09)
_add(ST, 46, 71, _say("Backpacker", "Camping's the best! Cook a curry, and your Pokemon will love you for it.",
                      _look=STAND_INS["tr0050_00_backpacker"], no_tag=True))
_add(ST, 34, 56, _both([   # (Sword: two Fossilized Birds; Shield: two Drakes - Bulbapedia, part 10. The flag is
    #  gl_st_drake in both versions on purpose: one flag for 'he's given his fossils'; kept so saves and galar_s7 hold)
    {"text": "Fossil man", "action": "EVENT", "_look": STAND_INS["tr0151_00_middleM"], "condition": ["not:gl_st_drake"],
     "event": {"lines": ["Man: I dug these up in the Wild Area. No use to me - take them to Cara Liss on Route 6!",
                         "{player_name} received 2 Fossilized Birds!"],
               "gift_item": {"FOSSILIZED_BIRD": 2}, "flag": "gl_st_drake"}}], [
    {"text": "Fossil man", "action": "EVENT", "_look": STAND_INS["tr0151_00_middleM"], "condition": ["not:gl_st_drake"],
     "event": {"lines": ["Man: I dug these up in the Wild Area. No use to me - take them to Cara Liss on Route 6!",
                         "{player_name} received 2 Fossilized Drakes!"],
               "gift_item": {"FOSSILIZED_DRAKE": 2}, "flag": "gl_st_drake"}}]) + [
    _say("Fossil man", "Man: Cara Liss sticks two fossils together. Whatever comes out, comes out!",
         _look=STAND_INS["tr0151_00_middleM"], condition=["gl_st_drake"]),
])
_add(ST, 28, 57, {"text": "Market", "action": "SHOP", "_look": STAND_INS["tr0152_00_middleF"]})
_add(ST, 9, 30, _both([   # (Sword: his Hatenna, Fringe; Shield: his Impidimp, Peepers - Bulbapedia, part 10)
    {"text": "Man", "action": "EVENT", "_look": STAND_INS["tr0149_00_youngM"], "condition": ["not:gl_st_trade"],
     "event": {"lines": ["Man: My Hatenna, Fringe, gets in a state when it's noisy. I'd love a calm Maractus. Trade?"],
               "trade": {"want": 556, "give": 856}, "flag": "gl_st_trade",
               "fail": ["Man: No Maractus? They dance about in the Wild Area, I hear."],
               "done": ["Man: Ahh, peace and quiet. Be gentle with Fringe!"]}}], [
    {"text": "Man", "action": "EVENT", "_look": STAND_INS["tr0149_00_youngM"], "condition": ["not:gl_st_trade"],
     "event": {"lines": ["Man: My Impidimp, Peepers, keeps playing tricks. I'd love a calm Maractus. Trade?"],
               "trade": {"want": 556, "give": 859}, "flag": "gl_st_trade",
               "fail": ["Man: No Maractus? They dance about in the Wild Area, I hear."],
               "done": ["Man: Ahh, peace and quiet. Mind Peepers - he bites!"]}}]) + [
    _say("Man", "Man: Maractus just sways all day. Lovely.", _look=STAND_INS["tr0149_00_youngM"],
         condition=["gl_st_trade"]),
])
_folk(ST, "STOW_ON_SIDE", skip=("z_t0501_HORIDASHI_01", "z_t0501_HORIDASHI_02", "z_t0501_INFANT_M_1"))
for _x, _y, _f, _g, _nm in ((49, 70, "gl_st_tm15", {"TM055": 1}, "TM055 (Dig)"),
                            (45, 78, "gl_st_clay", {"LIGHT_CLAY": 1}, "a Light Clay"),
                            (58, 77, "gl_st_tm30", {"TM239": 1}, "TM239 (Steel Wing)"),
                            (22, 61, "gl_st_helmet", {"ROCKY_HELMET": 1}, "a Rocky Helmet"),
                            (38, 52, "gl_st_dusk", {"DUSK_STONE": 1}, "a Dusk Stone"),
                            (15, 52, "gl_st_tm74", {"TM045": 1}, "TM045 (Venoshock)"),
                            (32, 52, "gl_st_pot", {"CRACKED_POT": 1}, "a Cracked Pot")):   # (the pot: G1 12-14)
    _ball(ST, _x, _y, _f, _g, _nm)
# (The Rocky Helmet and TM30 sit by their spots - the lower tier and the clifftop are cut off in the walk grid.)
ST["hidden"] = {"44,74": "FOSSILIZED_FISH", "57,79": "RARE_CANDY", "51,75": "RARE_BONE", "25,64": "RARE_BONE",
                "20,56": "X_SP_ATK", "3,32": "MAX_REVIVE", "22,52": "METAL_COAT"}
ST["scenes"] = [
    # (G2 12-14, part 10: leaving the stadium with the badge, Sonia and Yamper - then a loud crash from up the stairs)
    {"trigger": {"zone": [21, 39, 31, 44]}, "condition": ["world:galar_story:badge_stow", "not:defeated_bede_stow",
                                                          "not:gl_st_sonia"], "flag": "gl_st_sonia",
     "cast": [_cast(SONIA[6:], (29, 42), ["Sonia: Nice battle! Yamper and I watched the whole thing from the stands.",
                                         "Sonia: I've been reading up on the mural here - the old legend of the hero"
                                         " and the two Pokemon..."], stay=True),
              {"as": 0, "lines": ["(CRASH! A thunderous rumble from the stairs to the west!)"], "shake": True},
              {"as": 0, "lines": ["Sonia: That came from the mural! Quick - up the stairs!"], "leave": [18, 41]}]},
    {"trigger": {"zone": [23, 45, 27, 50]}, "condition": ["not:defeated_hop_stow"], "flag": "gl_st_hop_s",
     "cast": [_cast("gl_hop.png", (25, 44), ["Hop: There you are! I've been training non-stop since Route 6.",
                                            "Hop: I've switched up my whole team. Let me show you!"],
                    then="event:galar_hop_stow")]},
    {"trigger": {"zone": [23, 45, 27, 50]}, "condition": ["defeated_hop_stow", "not:gl_st_opal", SWORD], "flag": "gl_st_opal_s",
     "cast": [_cast(OPAL[6:], (25, 51), ["Opal: Oh, it's you again, dearie."], then="event:galar_st_opal_sw")]},   # (Bea's card)
    {"trigger": {"zone": [23, 45, 27, 50]}, "condition": ["defeated_hop_stow", "not:gl_st_opal", SHIELD], "flag": "gl_st_opal_s",
     "cast": [_cast(OPAL[6:], (25, 51), ["Opal: Oh, it's you again, dearie."], then="event:galar_st_opal")]},
    {"trigger": {"zone": [8, 8, 17, 17]}, "condition": ["world:galar_story:badge_stow", "not:defeated_bede_stow"], "flag": "gl_st_bede_s",
     "cast": [_cast(BEDE[6:], (12, 12), ["Bede: You again. The Chairman wants Wishing Pieces, and there are some under"
                                        " this mural.", "Bede: So I'm going to dig them out. Get in my way and I'll"
                                        " crush you too."], then="event:galar_bede_stow")]},
    {"trigger": {"zone": [8, 8, 17, 17]}, "condition": ["defeated_bede_stow", "not:saw_stow_murals"],
     "flag": "gl_st_mural_s",
     "cast": [_cast(ROSE[6:], (11, 13), ["Chairman Rose: What on earth is going on here?"], leave=[9, 30]),
              _cast("gl_oleana.png", (11, 14), ["Oleana: Bede. Come with us. Now."], leave=[9, 30]),
              _cast(SONIA[6:], (14, 14), ["Sonia: Wait - look at the wall!"], then="event:galar_st_mural")]},
]

# ====================================================================================================== Glimwood Tangle
# The glowing forest east of the stadium, to Ballonlea (Shield's a_d0401). Three trainers; Team Yell's pair at the
# crossroads left out (they're only scenery in the file). Impidimp and Morgrem wander here.
TG = _base("GLIMWOOD_TANGLE")
_trainers(TG, [(6, 33, "Cook Derek", "d"), (11, 22, "Madame Judy", "d"),
               (22, 25, "Daring Couple Robert and Jacqueline", "l")])
_add(TG, 22, 24, _say("Jacqueline", "Jacqueline: Robert said this forest was romantic. It's just spooky!",
                      _look="sheet:kx_beauty.png"))
for _x, _y, _f, _g, _nm in ((9, 28, "gl_tg_powder", {"BRIGHT_POWDER": 1}, "Bright Powder"),
                            (22, 29, "gl_tg_root", {"BIG_ROOT": 1}, "a Big Root"),
                            (12, 26, "gl_tg_tm24", {"TM238": 1}, "TM238 (Snore)"),
                            (10, 19, "gl_tg_hyper", {"HYPER_POTION": 2}, "2 Hyper Potions"),
                            (11, 14, "gl_tg_tm56", {"TM060": 1}, "TM060 (U-turn)")):
    _ball(TG, _x, _y, _f, _g, _nm)
TG["hidden"] = {"21,33": "FULL_HEAL", "6,19": "LUMINOUS_MOSS"}

# ============================================================================================================ Ballonlea
# The village of glowing mushrooms (Shield's a_0701). Breeder Elena (her Dottler's Eviolite), the old lady's TM42; Marnie
# and Ball Guy in the stadium; Opal's Gym: three rooms, a Gym Trainer each (Opal's quiz before each battle), then the pitch. After the
# badge Opal flies you to Hammerlocke to fetch Bede, her new successor.
BL = _base("BALLONLEA")
_letters = iter(LETTERS)
_bdoors = {}
for d in GEO["BALLONLEA"]["doors"]:
    if d.get("to"):
        _bdoors.setdefault(d["to"], (d["x"], d["y"]))
BL["rooms"] = {}
for _to, (_kind, _rn) in {"BALLONLEA_CENTER": ("center", "center"), "BALLONLEA_STADIUM": ("stadium", "stadium"),
                          "BALLONLEA_HOUSE_1": ("house", "house_1"), "BALLONLEA_HOUSE_2": ("house", "house_2")}.items():
    _door(BL, *_bdoors[_to], _kind, _rn, _letters)
    BL["rooms"][_rn] = _room(_to, _bdoors[_to])
_BSTAD = _bdoors["BALLONLEA_STADIUM"]
_br = BL["rooms"]
_add(_br["center"], 9, 5, {"text": "Nurse", "action": "HEAL", "_look": STAND_INS["tr0138_00_pc"]})
_add(_br["center"], 13, 6, {"text": "Shop", "action": "SHOP", "_look": STAND_INS["tr0142_00_clerkM"]})
_add(_br["center"], 4, 7, _say("Cafe waiter", "Waiter: Glowing mushroom tea? It's a Ballonlea speciality!",
                               _look=STAND_INS["tr0035_00_waiter"]))
_add(_br["center"], 5, 11, _say("Old lady", "Opal's been the Gym Leader here longer than I've been alive. Or so it feels!",
                                _look=STAND_INS["tr0154_00_oldF"], no_tag=True))
_add(_br["center"], 7, 11, _say("Girl", "The mushrooms glow at night. And in the day. They always glow!",
                                _look=STAND_INS["tr0146_00_infantF"], no_tag=True))
_add(_br["house_1"], 7, 5, [   # (Frank: Paula's Old Letter from Hammerlocke -> his Choice Scarf; G3 12-14, as Shield)
    {"text": "Frank", "action": "EVENT", "_look": STAND_INS["tr0153_00_oldM"], "condition": ["gl_hl_letter", "not:gl_bl_scarf"],
     "event": {"lines": ["Frank: A letter? From my great-granddaughter Paula! Well, I never.",
                         "Frank: She writes that you're a Challenger. Take this - I was quick as anything in my day."],
               "take_item": {"OLD_LETTER": 1}, "gift_item": {"CHOICE_SCARF": 1}, "flag": "gl_bl_scarf"}},
    _say("Old man", "Opal's looking for someone to take over. She says it needs a certain pink something.",
         _look=STAND_INS["tr0153_00_oldM"], condition=["not:gl_hl_letter"]),
    _say("Frank", "Frank: Paula's letter is going straight on the mantelpiece. Thank you, young one.",
         _look=STAND_INS["tr0153_00_oldM"], condition=["gl_bl_scarf"]),
])
_add(_br["house_1"], 3, 2, _say("Girl", "Fairy types are cute AND strong. Like me!", _look=STAND_INS["tr0146_00_infantF"]))
_add(_br["house_2"], 11, 5, [
    {"text": "Breeder Elena", "action": "EVENT", "_look": STAND_INS["tr0043_00_breederF"], "condition": ["not:gl_bl_elena"],
     "event": {"lines": ["Elena: My Dottler's still little, but it's tough. Battle us?"], "flag": "gl_bl_elena",
               "battle": {"name": "Pokemon Breeder Elena", "class": "BREEDER", "sprite": "exdy_pokemonbreeder_f.png",
                          "team": [825], "levels": [30], "rewards": {"balls": 1, "EVIOLITE": 1},
                          "dialogue": {"player_won": ["Elena: An Eviolite makes a Pokemon that can still evolve much"
                                                      " tougher. Take it!"]}}}},
    _say("Breeder Elena", "Elena: Dottler will evolve one day. Till then, the Eviolite keeps it safe.",
         _look=STAND_INS["tr0043_00_breederF"], condition=["gl_bl_elena"]),
])
_add(_br["house_2"], 4, 3, _both([   # (Sword: TM77 Hex; Shield: TM42 Revenge - the other Stow Leader's TM, Bulbapedia part 11)
    {"text": "Old lady", "action": "EVENT", "_look": STAND_INS["tr0154_00_oldF"], "condition": ["not:gl_bl_tm42"],
     "event": {"lines": ["Old lady: The spirits of the Tangle hit hardest when you're already hurting. Here, dearie.",
                         "{player_name} received TM029 (Hex)!"], "gift_item": {"TM029": 1}, "flag": "gl_bl_tm42"}}], [
    {"text": "Old lady", "action": "EVENT", "_look": STAND_INS["tr0154_00_oldF"], "condition": ["not:gl_bl_tm42"],
     "event": {"lines": ["Old lady: Hit back twice as hard when they hit you first. That's my motto!",
                         "{player_name} received TM243 (Revenge)!"], "gift_item": {"TM243": 1}, "flag": "gl_bl_tm42"}}]) + [
    _say("Old lady", "Old lady: Never let them get the last word, dearie.", _look=STAND_INS["tr0154_00_oldF"],
         condition=["gl_bl_tm42"]),
])
# The stadium's front hall (Shield's g0101 at Ballonlea): the sign-up, Marnie, Ball Guy, the Eevee girl's trade.
_bs = _br["stadium"]
_add(_bs, 13, 10, [
    _ev("Gym Trainer", "sheet:kx_fairy_tale_girl.png", "galar_bl_mission", ["not:has_fairy_badge"]),
    _say("Gym Trainer", "Gym Trainer: The Fairy Badge! Opal was ever so pleased.", _look="sheet:kx_fairy_tale_girl.png",
         condition=["has_fairy_badge"]),
])
_add(_bs, 18, 9, {"text": "Shop", "action": "SHOP", "_look": STAND_INS["tr0142_00_clerkM"]})
_add(_bs, 11, 22, _say("Marnie", "Marnie: Opal's Gym asks you questions mid-battle. Weird, yeah? Here - my League Card.",
                       _look="sheet:gl_marnie.png", condition=["not:has_fairy_badge"]))
_add(_bs, 15, 21, [
    {"text": "Ball Guy", "action": "EVENT", "_look": BALL_GUY, "condition": ["not:gl_bl_ball_guy"],
     "event": {"lines": ["Ball Guy: Ball Guy in the glowing woods! A Love Ball - for Pokemon in love!"],
               "gift_item": {"LOVE_BALL": 1}, "flag": "gl_bl_ball_guy"}},
    _say("Ball Guy", "Ball Guy: Opal quizzes you mid-battle! Ball Guy guessed pink. Ball Guy was wrong!", _look=BALL_GUY,
         condition=["gl_bl_ball_guy"]),
])
_add(_bs, 4, 12, [
    {"text": "Girl", "action": "EVENT", "_look": STAND_INS["tr0148_00_childrenF"], "condition": ["not:gl_bl_trade"],
     "event": {"lines": ["Girl: I've got a Yamask from far away. I'd love a Galar one! Swap with me?"],
               "trade": {"want": 2037, "give": 562}, "flag": "gl_bl_trade",
               "fail": ["Girl: No Galarian Yamask? They hide on Route 6, by the ruins."],
               "done": ["Girl: Look at its tail! Thank you!"]}},
    _say("Girl", "Girl: My new Yamask carries its mask everywhere!", _look=STAND_INS["tr0148_00_childrenF"],
         condition=["gl_bl_trade"]),
])
# Opal's Gym: three rooms the same shape (Shield's g0102-g0104), a Gym Trainer in each; the first room's door leads on.
# Opal's quiz as Shield asks it (Bulbapedia, Ballonlea Stadium; Jordan 12-10, "do Ballonlea gym next"): at the end of
# each Gym Trainer battle's first turn Opal's voice puts a question with two answers (src/states/battle.py, battle option
# "turn_quiz"); right raises your Pokemon's stats, wrong lowers the same ones. Both answers to the first are right.
def _bq(q, options, right, stats, n=1):
    return {"turn": 1, "q": q, "options": options, "right": right,
            "right_stages": [[st, n] for st in stats], "wrong_stages": [[st, -n] for st in stats],
            "right_line": "Opal: Correct, dearie!", "wrong_line": "Opal: Wrong! Tsk."}
_BQUIZ = [
    _bq("Opal: Fairy types are weak to...?", ["Poison", "Steel"], [0, 1], ["ATTACK", "SPATK"]),
    _bq("Opal: The last Trainer's name?", ["Annetta", "Annette"], [1], ["SPEED"]),
    _bq("Opal: My breakfast every morning?", ["Curry", "Omelets"], [1], ["DEFENSE", "SPDEF"])]
_br["gym"] = _room("BALLONLEA_GYM_1", _BSTAD, links=[("BALLONLEA_GYM_2", "gym_2")])
_br["gym_2"] = _room("BALLONLEA_GYM_2", _BSTAD, links=[("BALLONLEA_GYM_1", "gym")])
_br["gym_3"] = _room("BALLONLEA_GYM_3", _BSTAD)
for _i, (_rn, _nm, _team, _lv, _intro, _won, _done) in enumerate((
        ("gym", "Gym Trainer Annette", [682, 685], [34, 34], "Gym Trainer Annette: Opal's watching! Let's be fabulous!",
         "Gym Trainer Annette: Not pink enough, I suppose...", "Gym Trainer Annette: Through the door - the next room!"),
        ("gym_2", "Gym Trainer Teresa", [684, 683], [34, 34], "Gym Trainer Teresa: Sweet and fragrant - and fierce!",
         "Gym Trainer Teresa: Melted like sugar...", "Gym Trainer Teresa: One more room, then Opal herself."),
        ("gym_3", "Gym Trainer Theodora", [860, 282], [35, 35], "Gym Trainer Theodora: Last test before Madam Opal!",
         "Gym Trainer Theodora: Well answered, Challenger.", "Gym Trainer Theodora: Opal's waiting on the pitch."))):
    _g = _br[_rn]
    _g["art"][25][4] = "v"
    _g["exits"]["v"] = "OUT:%d,%d" % _BSTAD
    _fl = "gym_trainer_BALLONLEA_%d" % _i
    _add(_g, 26, 22, {"text": _nm, "action": "EVENT", "_look": "sheet:kx_fairy_tale_girl.png",
                      "event": {"lines": [_intro], "flag": _fl, "battle": {
                          "name": _nm, "class": "GYM_TRAINER", "sprite": "exdy_fairytalegirl.png", "team": _team,
                          "levels": _lv, "rewards": {"balls": 2}, "dialogue": {"player_won": [_won]},
                          "battle_options": {"turn_quiz": [_BQUIZ[_i]]}}, "done": [_done]}})
    _g["moves"] = {"26,22": {"m": "face", "d": "l", "s": 4}}
    _g["scenes"] = [{"who": _nm, "trigger": "sight", "approach": True, "then": "talk", "after": "home",
                     "flag": _fl + "_spotted", "flag_condition": "not " + _fl}]
_add(_br["gym"], 8, 21, _say("Opal", "Opal: Welcome, dearie. Battle my Trainers - I'll be asking questions as you go.",
                             _look=OPAL))
_add(_br["gym"], 6, 21, _say("Referee", "Referee: Beat the Gym Trainer in each room to move on!", _look=STAFF))
_br["gym"]["barred"] = [{"tiles": [[11, 21]], "look": "unseen", "until": {"condition": ["gym_trainer_BALLONLEA_0"]},
                         "lines": ["(The door's shut. Beat this room's Gym Trainer first!)"]}]
_br["gym_2"]["scenes"].append({"trigger": {"zone": [1, 18, 33, 25]}, "condition": ["gym_trainer_BALLONLEA_1",
                               "not:gym_trainer_BALLONLEA_2"], "flag": "gl_bl_room3",
                               "cast": [_cast(OPAL[6:], (18, 22), ["Opal: Hm. Not bad at all."],
                                              then="event:galar_bl_room3")]})
_add(_br["gym_3"], 31, 18, _say("Referee", "Referee: The last room! Then the pitch.", _look=STAFF))
_br["gym_3"]["scenes"].append({"trigger": {"zone": [1, 18, 33, 25]}, "condition": ["gym_trainer_BALLONLEA_2",
                               "not:has_fairy_badge"], "flag": "gl_bl_field",
                               "cast": [_cast(STAFF[6:], (31, 19), ["Referee: Mission cleared!",
                                                                    "Referee: Opal's waiting for you on the pitch."],
                                              then="event:galar_bl_pitch")]})
_br["gym_pitch"] = _room("BALLONLEA_PITCH", _BSTAD)   # ("gym...": the Leader's walked-Gym flow)
_bpp = _br["gym_pitch"]
_py = next(y for y in range(len(_bpp["art"]) - 1, 0, -1) if _bpp["art"][y][103] in OPEN)
_bpp["art"][_py][103] = "v"
_bpp["exits"]["v"] = "OUT:%d,%d" % _BSTAD
_add(_bpp, 104, 74, [   # (Opal's three questions come in the battle itself: galar_area_data.json, "turn_quiz")
    {"text": "Gym", "action": "GYM", "_look": OPAL, "condition": ["not:has_fairy_badge"]},
    _say("Opal", "Opal: Pink! You've a little pink in you after all, dearie.", _look=OPAL, condition=["has_fairy_badge"]),
])
# Ballonlea itself.
_folk(BL, "BALLONLEA")
_add(BL, 5, 27, _say("Artist", "Artist: The mushrooms' glow changes every hour. I'll never finish this painting!",
                     _look="sheet:kx_artist_m.png", no_tag=True))
_ball(BL, 21, 26, "gl_bl_tm21", {"TM085": 1}, "TM085 (Rest)")
BL["hidden"] = {"19,28": "BALM_MUSHROOM", "8,25": "BIG_MUSHROOM"}
BL["scenes"] = [
    {"trigger": {"zone": [14, 5, 18, 12]}, "condition": ["has_fairy_badge", "not:gl_bl_ride"], "flag": "gl_bl_ride_s",
     "cast": [_cast(OPAL[6:], (16, 7), ["Opal: There you are, dearie. A word."], then="event:galar_bl_ride")]},
]
# Back in Hammerlocke with Opal: she takes Bede on as her successor; Sonia, a blast from the stadium, Leon, Hop.
HL["scenes"].append(
    {"trigger": {"zone": [78, 36, 92, 44]}, "condition": ["gl_bl_ride", "not:gl_hl_opal"], "flag": "gl_hl_opal",
     "cast": [_cast(OPAL[6:], (82, 40), ["Opal: Bede. You've been disqualified, I hear. Good. You're coming with me.",
                                         "Opal: I'll make a Fairy-type Gym Leader of you yet."], leave=[85, 24]),
              _cast(BEDE[6:], (83, 41), ["Bede: ...Fine. But only until I'm back in the Chairman's good books."],
                    leave=[85, 24]),
              _cast(SONIA[6:], (86, 41), ["Sonia: Did you hear that? Something went BOOM in the stadium!"]),
              _cast("gl_leon.png", (88, 40), ["Leon: That was the power plant under the stadium. Nobody's hurt - I"
                                             " checked.", "Leon: Keep your Challenge going. Route 7's east of the"
                                             " city."], leave=[100, 21]),
              _cast("gl_hop.png", (87, 42), ["Hop: Five badges! I'm right behind you, mate. Route 7 - race you!"],
                    leave=[100, 21])]})


# ============================================================================================================== Route 7
# Batch 7 (Bulbapedia's walkthrough, parts 12-13): east out of Hammerlocke once Opal's dropped you back. Hop on the bridge
# (his new team; he promises a battle after Circhester); two Team Yell grunts block the east half (the Route 9 Tunnel,
# batch 8) till the Dark Badge - north up Route 8 instead.
MELONY, PIERS = "sheet:gl_melony.png", "sheet:gl_piers.png"   # (Jordan's sheets 12-06: dev/builders/galar_people.py)
MARNIE = "sheet:gl_marnie.png"


def _warp(a, a_key, a_ch, b, b_key, b_ch, at_a=None, at_b=None):
    """Two maps joined by a warp both ways (a door in the file): a's tile a_ch -> b's tile, and back."""
    ax, ay = at_a or _door_of(a_key, b_key)
    bx, by = at_b or _door_of(b_key, a_key)
    a["art"][ay][ax], b["art"][by][bx] = a_ch, b_ch
    a["exits"][a_ch], b["exits"][b_ch] = KEYS.get(b_key, b_key), KEYS.get(a_key, a_key)
    a["edge_to"]["%d,%d" % (ax, ay)] = [bx, by]
    b["edge_to"]["%d,%d" % (bx, by)] = [ax, ay]


R7 = _base("ROUTE_7")
_trainers(R7, [(36, 11, "Cabbie Bruce", "r"), (35, 21, "Model Mila", "u"), (47, 21, "Gentleman Caden", "l")])
for _x, _y, _f, _g, _nm in ((43, 11, "gl_r7_quick", {"QUICK_BALL": 3}, "3 Quick Balls"),
                            (54, 27, "gl_r7_tm58", {"TM248": 1}, "TM248 (Assurance)"),
                            (49, 20, "gl_r7_goggles", {"SAFETY_GOGGLES": 1}, "Safety Goggles")):
    _ball(R7, _x, _y, _f, _g, _nm)
R7["hidden"] = {"33,23": "ETHER", "32,16": "BALM_MUSHROOM", "71,20": "PP_UP"}
for _y, _sheet in ((20, YELL), (21, "sheet:gl_yell_f.png")):   # (the east half - the Route 9 Tunnel - till the Dark Badge)
    _add(R7, 40, _y, _say("Team Yell Grunt", "Grunt: The tunnel's shut! Team Yell's orders. Up Route 8 with you, yeah?",
                          _look=_sheet, condition=["not:has_dark_badge"]))
_add(R7, 45, 18, _say("Madame", "Madame: Circhester's hot springs are just the thing after a long walk. Up Route 8, dear!",
                      _look="sheet:kx_lady.png", no_tag=True))
R7["scenes"] = [
    {"trigger": {"zone": [16, 18, 30, 23]}, "condition": ["not:defeated_hop_route7"], "flag": "gl_r7_hop_s",
     "cast": [_cast("gl_hop.png", (26, 19), ["Hop: Oi! Wait up! I've been thinking about Bede, and Lee, and... all of"
                                            " it.", "Hop: Battle me! I want to see how far I've come."],
                    then="event:galar_hop_r7")]},
]
_warp(R7, "ROUTE_7", "h", HL, "HAMMERLOCKE", "y")   # (Hammerlocke a town: an exit letter, not "r"; 12-07)
HL["barred"].append({"tiles": [list(_door_of("HAMMERLOCKE", "ROUTE_7"))], "look": "unseen",
                     "until": {"condition": ["gl_hl_opal"]},
                     "lines": ["(League staff: Route 7 is for Challengers with five badges. Come back after Ballonlea!)"]})

# ============================================================================================================== Route 8
# The ruins: ladders and stairs up to the snow. Five trainers (the two colleagues battle together); a Falinks troop on patrol.
R8 = _base("ROUTE_8")
# A Falinks troop on patrol in the ruins' east court (G2 12-14: Shield's Route 8 Falinks march in a line): the head
# wanders, the other five trail it a step behind each (row 12 since 12-15: Lisa's tent stands on the court's north side); walk into any of them for a battle (Lv 40, the route's level).
_FAL = ["Falinks"] + ["Falinks %d" % _i for _i in range(2, 7)]
R8.setdefault("moves", {})
for _i, (_x, _nm) in enumerate(zip(range(31, 25, -1), _FAL)):
    _add(R8, _x, 12, {"text": _nm, "action": "EVENT", "no_tag": True, "_look": "mon:870",
                     "event": {"lines": ["(The Falinks troop halts and turns to face you!)"], "world": "galar_story",
                               "wild_fixed": [870, 40]}})
    R8["moves"]["%d,12" % _x] = ({"m": "wander", "d": "lrud", "r": [2, 1]} if not _i else {"m": "trail", "who": _FAL[_i - 1]})
_trainers(R8, [(16, 37, "Doctor Joanna", "l"), (4, 17, "Backpacker Barbara", "d"), (12, 16, "Musician Charles", "r"),
               (24, 10, "Colleagues Jordan and Alison", "l")])
_add(R8, 24, 11, _say("Alison", "Alison: Our team-building trip! Jordan insisted on the ruins.",
                      _look=STAND_INS["tr0150_00_youngF"]))
_add(R8, 26, 9, _say("Girl", "The camp up top's a lovely spot for a curry before Circhester. Brr!",
                     _look=STAND_INS["tr0148_00_childrenF"], no_tag=True))
for _x, _y, _f, _g, _nm in ((13, 39, "gl_r8_shiny", {"SHINY_STONE": 1}, "a Shiny Stone"),
                            (16, 32, "gl_r8_tm96", {"TM053": 1}, "TM053 (Smart Strike)"),
                            (18, 25, "gl_r8_hyper", {"HYPER_POTION": 3}, "3 Hyper Potions"),
                            (9, 32, "gl_r8_luxury", {"LUXURY_BALL": 3}, "3 Luxury Balls"),
                            (4, 25, "gl_r8_revive", {"MAX_REVIVE": 1}, "a Max Revive"),
                            (16, 19, "gl_r8_kings", {"KINGS_ROCK": 1}, "a King's Rock"),
                            (10, 14, "gl_r8_tm43", {"TM058": 1}, "TM058 (Brick Break)"),
                            (31, 11, "gl_r8_terrain", {"TERRAIN_EXTENDER": 1}, "a Terrain Extender")):
    _ball(R8, _x, _y, _f, _g, _nm)
# (The Shiny Stone and the Luxury Balls sit by their ledges - those are cut off in the walk grid.)
R8["hidden"] = {"20,34": "X_DEFENSE", "10,27": "ELIXIR", "18,23": "PIXIE_PLATE", "7,15": "BIG_NUGGET", "19,17": "NUGGET"}
_warp(R7, "ROUTE_7", "k", R8, "ROUTE_8", "j")

# ======================================================================================================= Steamdrift Way
# The snowy road from Route 8's top to Circhester (west part), and Route 9's first stretch south of Circhester (east part:
# Harriet, Zoe, the two Team Yell grunts holding up the bike doctor - one battle, then the Rotom Bike's water mode).
SW = _base("STEAMDRIFT_WAY")
SW["split"] = True   # (two parts: Route 8's road up to Circhester's west gate, and Route 9 from its south bridge)
_trainers(SW, [(15, 3, "Police Officer Bobby", "d"), (43, 36, "Dancer Zoe", "l"), (32, 20, "Fisher Harriet", "l")])
_ball(SW, 44, 27, "gl_sw_maxpot", {"MAX_POTION": 1}, "a Max Potion")
_ball(SW, 23, 26, "gl_sw_tm64", {"TM046": 1}, "TM046 (Avalanche)")
SW["hidden"] = {"5,7": "STAR_PIECE"}
for _x, _y, _sheet in ((47, 49, YELL), (47, 50, "sheet:gl_yell_f.png")):
    _add(SW, _x, _y, _say("Team Yell Grunt", "Grunt: Oi! Nobody's going to Spikemuth!", _look=_sheet,
                          condition=["not:gl_r9_yell"]))
_add(SW, 49, 50, [
    _say("Doctor", "Doctor: Those two won't let me through. My poor Drednaw...", _look="sheet:gl_doctor_f.png",
         condition=["not:gl_r9_yell"]),
    _say("Doctor", "Doctor: Ride straight onto the water - the Rotom Bike does the rest!", _look="sheet:kx_nurse.png",
         condition=["gl_r9_yell"]),
])
SW["scenes"] = [
    {"trigger": {"zone": [40, 41, 49, 48]}, "condition": ["not:gl_r9_yell"], "flag": "gl_r9_yell_s",
     "cast": [_cast(YELL[6:], (46, 48), ["Grunt: Oi! You're that Challenger Marnie's always on about!",
                                        "Grunt: We're keeping everyone away from Spikemuth. Including this doctor!"],
                    then="event:galar_r9_yell")]},
    {"trigger": {"zone": [40, 41, 49, 48]}, "condition": ["gl_r9_yell", "not:gl_bike_water"], "flag": "gl_r9_bike_s",
     "cast": [_cast("gl_doctor_f.png", (47, 49), ["Doctor: Oh, thank goodness!"], then="event:galar_r9_bike")]},
]
_warp(R8, "ROUTE_8", "k", SW, "STEAMDRIFT_WAY", "j")

# ============================================================================================================ Circhester
# The hot-spring city (Shield's a_0901). The Center, the restaurant Bob's Your Uncle (Sonia and Hop after the badge), the
# boutique and salon, six houses (TM48 from the man in the southernmost west house), two hotels (Hotel Ionia: four rooms
# each - the game director's Catching Charm, the Musician's TM47, the Hiker's TM16, Howses's Wide Lens). Melony's Gym
# (Shield: the Ice Gym): its front hall (Hop, who lost; Ball Guy), the mission (the pitfall fields: Shield's own hidden
# holes, 12-07; four Gym Trainers) and the pitch. After: the restaurant, the Hero's Bath, Hop's battle.
CI = _base("CIRCHESTER")
CI["art"][50][10] = CI["art"][50][11] = "."   # (the west gate down to Steamdrift Way: the file's step meets the road here)
_letters = iter(LETTERS)
_cdoors = {}
for d in GEO["CIRCHESTER"]["doors"]:
    if d.get("to"):
        _cdoors.setdefault(d["to"], (d["x"], d["y"]))
CI["rooms"] = {}
_CKIND = {"CIRCHESTER_CENTER": ("center", "center"), "CIRCHESTER_HOUSE_1": ("house", "restaurant"),
          "CIRCHESTER_GYM_MELONY": ("gym", "gym_front"), "CIRCHESTER_BOUTIQUE": ("mart", "boutique"),
          "CIRCHESTER_SALON": ("house", "salon"), "CIRCHESTER_HOTEL": ("house", "hotel"),
          "CIRCHESTER_HOTEL_2": ("house", "hotel_2")}
_CKIND.update({"CIRCHESTER_HOUSE_%d" % i: ("house", "house_%d" % i) for i in range(2, 8)})
for _to, (_kind, _rn) in _CKIND.items():
    _door(CI, *_cdoors[_to], _kind, _rn, _letters)
    CI["rooms"][_rn] = _room(_to, _cdoors[_to])
_CGYM = _cdoors["CIRCHESTER_GYM_MELONY"]
_cr = CI["rooms"]
_add(_cr["center"], 9, 5, {"text": "Nurse", "action": "HEAL", "_look": STAND_INS["tr0138_00_pc"]})
_add(_cr["center"], 13, 6, {"text": "Shop", "action": "SHOP", "_look": STAND_INS["tr0142_00_clerkM"]})
_add(_cr["center"], 4, 7, _say("Cafe waiter", "Waiter: Hot chocolate? You look frozen through!",
                               _look=STAND_INS["tr0035_00_waiter"]))
_add(_cr["center"], 12, 11, _say("Cabbie", "Cabbie: My Corviknight hates the snow. Circhester's a long flight in winter!",
                                 _look=STAND_INS["tr0149_00_youngM"], no_tag=True))
_add(_cr["center"], 5, 9, _say("Woman", "The Gym here is all about where you step. Watch the floor!",
                               _look=STAND_INS["tr0150_00_youngF"], no_tag=True))
# Bob's Your Uncle: the chefs; Sonia and Hop after the Ice Badge.
_rs = _cr["restaurant"]
_add(_rs, 5, 9, _say("Chef", "Chef: Bob's Your Uncle - Circhester's finest! Our Moomoo steaks are famous.",
                     _look=STAND_INS["tr0035_00_waiter"]))
_add(_rs, 9, 5, _say("Diner", "Mmm. A plate of this after a battle and you're right as rain!",
                     _look=STAND_INS["tr0152_00_middleF"], no_tag=True))
_add(_rs, 6, 12, _say("Sonia", "Sonia: The Hero's Bath is in the middle of the square. Let's go and see!", _look=SONIA,
                      condition=["gl_ci_restaurant", "not:saw_circhester_monument"]))
_rs["scenes"] = [
    {"trigger": "enter", "condition": ["world:galar_story:badge_circhester", "not:gl_ci_restaurant"], "flag": "gl_ci_restaurant_s",
     "cast": [_cast("gl_hop.png", (8, 12), ["Hop: Over here! Sonia's paying!"]),
              _cast(SONIA[6:], (6, 11), ["Sonia: I am not! ...Oh, go on then."], then="event:galar_ci_restaurant")]},
]
_add(_cr["boutique"], 7, 5, _say("Boutique clerk", "Clerk: Knitwear for the snow! Very warm, very stylish.",
                                 _look=STAND_INS["tr0051_00_women"]))
_add(_cr["salon"], 6, 6, _say("Stylist", "Stylist: The cold's murder on hair. Let me sort that out for you!",
                              _look=STAND_INS["tr0051_00_women"]))
_add(_cr["house_2"], 6, 9, _both([   # (Sword: TM27 Icy Wind; Shield: TM48 Rock Tomb - Bulbapedia, part 12)
    {"text": "Man", "action": "EVENT", "_look": STAND_INS["tr0149_00_youngM"], "condition": ["not:gl_ci_tm48"],
     "event": {"lines": ["Man: The wind off the hills round here cuts right through you. Might as well put it to use!",
                         "{player_name} received TM034 (Icy Wind)!"], "gift_item": {"TM034": 1}, "flag": "gl_ci_tm48"}},
    _say("Man", "Man: Icy Wind slows them down. Handy against fast ones!", _look=STAND_INS["tr0149_00_youngM"],
         condition=["gl_ci_tm48"])], [
    {"text": "Man", "action": "EVENT", "_look": STAND_INS["tr0149_00_youngM"], "condition": ["not:gl_ci_tm48"],
     "event": {"lines": ["Man: Stones fall from the hills round here all winter. Might as well put them to use!",
                         "{player_name} received TM036 (Rock Tomb)!"], "gift_item": {"TM036": 1}, "flag": "gl_ci_tm48"}},
    _say("Man", "Man: Rock Tomb slows them down. Handy against fast ones!", _look=STAND_INS["tr0149_00_youngM"],
         condition=["gl_ci_tm48"])]))
_add(_cr["house_3"], 3, 6, _say("Woman", "The hot springs have been here since the hero's day, they say.",
                                _look=STAND_INS["tr0152_00_middleF"]))
_add(_cr["house_4"], 5, 6, _say("Man", "Circhester's built on the old hero's town. Dig anywhere and you'll find history!",
                                _look=STAND_INS["tr0151_00_middleM"]))
_add(_cr["house_5"], 5, 6, _say("Boy", "I made a snowman! It looks like a Snom!", _look=STAND_INS["tr0145_00_infantM"]))
_add(_cr["house_6"], 3, 6, _both(
    _say("Boy", "Gordie's mum is a Gym Leader too - Melony! She does Ice types.", _look=STAND_INS["tr0147_00_childrenM"]),
    _say("Boy", "Melony's got a son who's a Gym Leader too - Gordie! He does Rock types.", _look=STAND_INS["tr0147_00_childrenM"])))
_add(_cr["house_7"], 3, 3, _say("Old man", "In my day we walked to Spikemuth through the snow. Uphill both ways!",
                                _look=STAND_INS["tr0153_00_oldM"]))
# Hotel Ionia, both buildings: the lobby's lift up to a hall of four rooms.
for _hk, _hn in (("CIRCHESTER_HOTEL", "hotel"), ("CIRCHESTER_HOTEL_2", "hotel_2")):
    _lob, _hall = _cr[_hn], _hn + "_hall"
    _lob["art"][1][1] = "q"
    _lob["exits"]["q"] = "ROOM:" + _hall
    _cr[_hall] = _room(_hk + "_HALL", _cdoors[_hk], links=[(_hk + "_ROOM_%d" % i, _hn + "_r%d" % i) for i in range(1, 5)])
    _hx, _hy = (20, 25) if _hn == "hotel" else (4, 25)
    _cr[_hall]["art"][_hy][_hx] = "q"
    _cr[_hall]["exits"]["q"] = "ROOM:" + _hn
    for i in range(1, 5):
        _cr[_hn + "_r%d" % i] = _room(_hk + "_ROOM_%d" % i, _cdoors[_hk], links=[(_hk + "_HALL", _hall)])
    _add(_lob, 8, 2, _say("Receptionist", "Receptionist: Welcome to Hotel Ionia! The lift's in the corner - do visit"
                          " our guests upstairs.", _look=STAND_INS["tr0035_00_waiter"]))
_add(_cr["hotel"], 3, 14, _say("Man", "Hotel Ionia's the best in Galar. The hot springs on the roof!",
                               _look=STAND_INS["tr0155_00_muscle"], no_tag=True))
_add(_cr["hotel_2"], 13, 14, _say("Madame", "We come every winter. Circhester's so romantic in the snow.",
                                  _look="sheet:kx_lady.png", no_tag=True))
_add(_cr["hotel_r4"], 6, 8, [
    {"text": "Game director", "action": "EVENT", "_look": "sheet:kx_scientist_m.png", "condition": ["not:gl_ci_charm"],
     "event": {"lines": ["Game director: I make games! And you look like someone who catches a lot of Pokemon.",
                         "Game director: This charm makes the Poke Balls you throw a little luckier. Take it!",
                         "{player_name} received the Catching Charm!"], "gift_item": {"CATCHING_CHARM": 1},
               "flag": "gl_ci_charm"}},
    _say("Game director", "Game director: Fill that Pokedex! That's what I'd do.", _look="sheet:kx_scientist_m.png",
         condition=["gl_ci_charm"]),
])
_add(_cr["hotel_r3"], 3, 8, _say("Police officer", "Officer: Off duty. Even police need a hot bath now and then.",
                                 _look=STAFF))
_add(_cr["hotel_r1"], 8, 11, _say("Young man", "The view of the Hero's Bath from up here is something else.",
                                  _look=STAND_INS["tr0149_00_youngM"]))
_add(_cr["hotel_r2"], 3, 4, _say("Black Belt", "We're training in the snow! Barefoot! ...It's very cold.",
                                 _look=STAND_INS["tr0155_00_muscle"]))
_add(_cr["hotel_2_r1"], 6, 10, [
    {"text": "Musician", "action": "EVENT", "_look": "sheet:kx_rising_star_m.png", "condition": ["not:gl_ci_tm47"],
     "event": {"lines": ["Musician: My songs make audiences cry. Fake tears, mind - but they work!",
                         "{player_name} received TM003 (Fake Tears)!"], "gift_item": {"TM003": 1}, "flag": "gl_ci_tm47"}},
    _say("Musician", "Musician: Sniff... Gets them every time.", _look="sheet:kx_rising_star_m.png",
         condition=["gl_ci_tm47"]),
])
_add(_cr["hotel_2_r2"], 9, 4, [
    {"text": "Hiker", "action": "EVENT", "_look": STAND_INS["tr0049_00_wondervogel"], "condition": ["not:gl_ci_tm16"],
     "event": {"lines": ["Hiker: My Pokemon screech at the snow when it gets in their eyes. Loud, but useful!",
                         "{player_name} received TM235 (Screech)!"], "gift_item": {"TM235": 1}, "flag": "gl_ci_tm16"}},
    _say("Hiker", "Hiker: Screech drops their Defense a lot. Then - wallop!", _look=STAND_INS["tr0049_00_wondervogel"],
         condition=["gl_ci_tm16"]),
])
_add(_cr["hotel_2_r3"], 10, 10, [
    {"text": "Howses", "action": "EVENT", "_look": STAND_INS["tr0153_00_oldM"], "condition": ["not:gl_ci_lens"],
     "event": {"lines": ["Howses: A riddle! What hides berries in its cheeks and never stops eating? ...A Skwovet, of"
                         " course!", "Howses: You'd have got it. Here - a Wide Lens, for your trouble.",
                         "{player_name} received a Wide Lens!"], "gift_item": {"WIDE_LENS": 1}, "flag": "gl_ci_lens"}},
    _say("Howses", "Howses: A Wide Lens helps moves hit. Like a good riddle - it always lands!",
         _look=STAND_INS["tr0153_00_oldM"], condition=["gl_ci_lens"]),
])
_add(_cr["hotel_2_r4"], 7, 8, _say("Doctor", "Doctor: The springs are good for sore muscles. Doctor's orders!",
                                   _look="sheet:gl_doctor_f2.png"))
# Circhester Stadium, built once for each version (Jordan 12-06), as Stow-on-Side's: Shield's Melony (Ice), Sword's Gordie (Rock)
# in his own rooms (CIRCHESTER_GYM_GORDIE...: the same pitfall halls, the third in a sandstorm instead of a snowstorm,
# Bulbapedia's walkthrough part 12); on a Sword save each room "becomes" his.
GORDIE = "sheet:gl_gordie.png"   # (Jordan's sheet 12-06: CREDITS.md)
_CI_GYMS = (
    ("", "MELONY", MELONY, ("sheet:kx_ranger_m.png", "sheet:kx_ranger_f.png"), ("pt_skier_m.png", "pt_skier_f.png"),
     "galar_ci_mission", "galar_ci_hop", {
        "badge": "Gym Trainer: The Ice Badge! Route 9's south, over the bridge.",
        "girl": "Melony's son is Gordie, the Rock Gym Leader. They don't get on!",
        "ref": "Referee: Three fields of ice and pitfalls, Challenger! The Gym Trainers will try to stop you.",
        "field": ["Referee: Mission cleared! Not one pitfall too many.", "Referee: Melony's waiting for you on the pitch."],
        "after": "Melony: Well done, love. The restaurant on the west side does a lovely hot meal - go and warm up!"}, (
        (13, 132, "Gym Trainer Lewis", "l", [872], [38], "Gym Trainer Lewis: Mind your step! And mind my Snom!",
         "Gym Trainer Lewis: Slipped up...", "Gym Trainer Lewis: The next field's trickier. Feel your way across."),
        (3, 94, "Gym Trainer Liana", "r", [91], [38], "Gym Trainer Liana: Cold as ice - that's my Cloyster!",
         "Gym Trainer Liana: Shattered!", "Gym Trainer Liana: Keep going. Melony's watching."),
        (15, 91, "Gym Trainer Alexander", "l", [614], [39], "Gym Trainer Alexander: My Beartic's been waiting all winter!",
         "Gym Trainer Alexander: Brr. Fair enough.", "Gym Trainer Alexander: The last field's in a snowstorm. Good luck!"),
        (8, 49, "Gym Trainer Micah", "r", [713], [39], "Gym Trainer Micah: Last stop before the pitch! Avalugg, go!",
         "Gym Trainer Micah: Melted...", "Gym Trainer Micah: The pitch is straight ahead. Melony's waiting."))),
    ("_sw", "GORDIE", GORDIE, ("sheet:kx_hiker.png", "sheet:kx_backpacker.png"), ("hiker.png", "exdy_backpacker.png"),
     "galar_ci_mission_sw", "galar_ci_hop_sw", {
        "badge": "Gym Trainer: The Rock Badge! Route 9's south, over the bridge.",
        "girl": "Gordie's mum is Melony, the Ice Gym Leader. They don't get on!",
        "ref": "Referee: Three rocky fields full of pitfalls, Challenger! The Gym Trainers will try to stop you.",
        "field": ["Referee: Mission cleared! Not one pitfall too many.", "Referee: Gordie's waiting for you on the pitch."],
        "after": "Gordie: Rocked, fair and square. The restaurant on the west side does a good meal - my treat."}, (
        (13, 132, "Gym Trainer Abigail", "l", [525], [38], "Gym Trainer Abigail: Mind your step! My Boldore won't budge!",
         "Gym Trainer Abigail: Crumbled...", "Gym Trainer Abigail: The next field's trickier. Feel your way across."),
        (3, 94, "Gym Trainer Kiera", "r", [558], [38], "Gym Trainer Kiera: My Crustle carries its house - and it's heavy!",
         "Gym Trainer Kiera: Cracked!", "Gym Trainer Kiera: Keep going. Gordie's watching."),
        (15, 91, "Gym Trainer Oliver", "l", [838], [39], "Gym Trainer Oliver: Carkol's burning to battle!",
         "Gym Trainer Oliver: Burnt out.", "Gym Trainer Oliver: The last field's in a sandstorm. Good luck!"),
        (8, 49, "Gym Trainer Wendy", "r", [185], [39], "Gym Trainer Wendy: Last stop before the pitch! That's no tree!",
         "Gym Trainer Wendy: Timber...", "Gym Trainer Wendy: The pitch is straight ahead. Gordie's waiting."))),
)
_CB = "world:galar_story:badge_circhester"
for _sfx, _who, _look, _tl, _tspr, _mission, _hop, _w, _gtr in _CI_GYMS:
    _cond = ["world:galar_story:version_sword"] if _sfx else None
    if _sfx:
        _cr["gym_front" + _sfx] = _room("CIRCHESTER_GYM_" + _who, _CGYM)
        for _rn in ("gym_front", "gym", "gym_pitch"):
            _cr[_rn]["becomes"] = {"room": _rn + _sfx, "condition": _cond}
    # The stadium's front hall (Shield's g0201): the sign-up, Hop (just lost), Ball Guy, the clerks.
    _cg = _cr["gym_front" + _sfx]
    _add(_cg, 13, 10, [
        _ev("Gym Trainer", _tl[1], _mission, ["not:" + _CB]),
        _say("Gym Trainer", _w["badge"], _look=_tl[1], condition=[_CB]),
    ])
    _add(_cg, 18, 9, {"text": "Shop", "action": "SHOP", "_look": STAND_INS["tr0142_00_clerkM"]})
    _add(_cg, 15, 21, [
        {"text": "Ball Guy", "action": "EVENT", "_look": BALL_GUY, "condition": ["not:gl_ci_ball_guy"],
         "event": {"lines": ["Ball Guy: Ball Guy in the snow! A Moon Ball - for Pokemon that evolve by moonlight!"],
                   "gift_item": {"MOON_BALL": 1}, "flag": "gl_ci_ball_guy"}},
        _say("Ball Guy", "Ball Guy: Six badges! Ball Guy's toes are frozen, but his heart is warm!", _look=BALL_GUY,
             condition=["gl_ci_ball_guy"]),
    ])
    _add(_cg, 4, 19, _say("Girl", _w["girl"], _look=STAND_INS["tr0148_00_childrenF"], no_tag=True))
    _cg["scenes"] = [
        {"trigger": "enter", "condition": ["not:gl_ci_hop"], "flag": "gl_ci_hop_s",
         "cast": [_cast("gl_hop.png", (14, 14), ["Hop: Oh... it's you."], then="event:" + _hop)]},
    ]
    # The mission (Shield's g0202): up the long hall through three fields of pitfalls; four Gym Trainers.
    _cr["gym" + _sfx] = _room("CIRCHESTER_GYM_%s_MISSION" % _who, _CGYM)
    _cm = _cr["gym" + _sfx]
    if _sfx:   # (Gordie's hall in the file shuts the way up with its pitfall gates - row 8 across the hall: walked as
        for _y, _row in enumerate(_cr["gym"]["art"]):   #  Melony's, wherever hers is open; the halls are one grid)
            for _x, _c in enumerate(_row):
                if _c in OPEN and _cm["art"][_y][_x] == "c":
                    _cm["art"][_y][_x] = _c
    _cm["art"][164][12] = "v"
    _cm["exits"]["v"] = "OUT:%d,%d" % _CGYM
    # The pitfalls (Jordan 12-07: build them): Shield's own holes (the file's Hole_NN), hidden under the snow (the sand, for
    # Gordie); step on one and you drop below, then climb back to the start of that field (its POS_INTR spot).
    for _h in GEO["CIRCHESTER_GYM_%s_MISSION" % _who]["file_gates"]:
        if "_Hole_" in _h["id"] and _cm["art"][_h["y"]][_h["x"]] in OPEN:
            _cm["art"][_h["y"]][_h["x"]] = "m"
    _cm["pits"] = {"chars": "m", "to": [12, 141], "by_row": [[110, 140, 12, 141], [74, 109, 12, 109], [0, 73, 12, 73]],
                   "lines": ["The %s gave way - you fell through a pitfall!" % ("sand" if _sfx else "snow"),
                             "You climbed back up to the start of the field."]}
    _add(_cm, 10, 153, _say("Referee", _w["ref"], _look=STAFF))
    _cm["moves"], _cm["scenes"] = {}, []
    for _i, (_x, _y, _nm, _f, _team, _lv, _intro, _won, _done) in enumerate(_gtr):
        _fl = "gym_trainer_CIRCHESTER_%d" % _i
        _add(_cm, _x, _y, {"text": _nm, "action": "EVENT", "_look": _tl[_i % 2],
                           "event": {"lines": [_intro], "flag": _fl, "battle": {
                               "name": _nm, "class": "GYM_TRAINER", "sprite": _tspr[_i % 2],
                               "team": _team, "levels": _lv, "rewards": {"balls": 2}, "dialogue": {"player_won": [_won]}},
                               "done": [_done]}})
        _cm["moves"]["%d,%d" % (_x, _y)] = {"m": "face", "d": _f, "s": 4}
        _cm["scenes"].append({"who": _nm, "trigger": "sight", "approach": True, "then": "talk", "after": "home",
                              "flag": _fl + "_spotted", "flag_condition": "not " + _fl})
    _cm["scenes"].append({"trigger": {"zone": [11, 1, 12, 8]}, "condition": ["not:" + _CB], "flag": "gl_ci_field",
                          "cast": [_cast(STAFF[6:], (12, 10), list(_w["field"]), then="event:galar_ci_pitch")]})
    # The pitch (Shield's g0210): the Leader at the centre circle.
    _cr["gym_pitch" + _sfx] = _room("CIRCHESTER_PITCH_" + _who, _CGYM)   # ("gym...": the Leader's walked-Gym flow)
    _cpp = _cr["gym_pitch" + _sfx]
    _py = next(y for y in range(len(_cpp["art"]) - 1, 0, -1) if _cpp["art"][y][103] in OPEN)
    _cpp["art"][_py][103] = "v"
    _cpp["exits"]["v"] = "OUT:%d,%d" % _CGYM
    _add(_cpp, 103, 73, [
        {"text": "Gym", "action": "GYM", "_look": _look, "condition": ["not:" + _CB]},
        _say(_who.title(), _w["after"], _look=_look, condition=[_CB]),
    ])
# Circhester itself.
_folk(CI, "CIRCHESTER")
_add(CI, 22, 40, _both([   # (Sword: his Throh, Reddos; Shield: his Sawk, Blubop - Bulbapedia, part 12)
    {"text": "Ice cream seller", "action": "EVENT", "_look": STAND_INS["tr0151_00_middleM"], "condition": ["not:gl_ci_trade"],
     "event": {"lines": ["Ice cream seller: My Throh, Reddos, keeps scaring the customers. A Vanillish would suit the"
                         " shop! Trade?"], "trade": {"want": 583, "give": 538}, "flag": "gl_ci_trade",
               "fail": ["Ice cream seller: No Vanillish? They turn up on Route 8 in the snow."],
               "done": ["Ice cream seller: Perfect! Look after Reddos - he's soft really."]}}], [
    {"text": "Ice cream seller", "action": "EVENT", "_look": STAND_INS["tr0151_00_middleM"], "condition": ["not:gl_ci_trade"],
     "event": {"lines": ["Ice cream seller: My Sawk, Blubop, keeps scaring the customers. A Vanillish would suit the"
                         " shop! Trade?"], "trade": {"want": 583, "give": 539}, "flag": "gl_ci_trade",
               "fail": ["Ice cream seller: No Vanillish? They turn up on Route 8 in the snow."],
               "done": ["Ice cream seller: Perfect! Look after Blubop - he's soft really."]}}]) + [
    _say("Ice cream seller", "Ice cream seller: Ice cream in the snow? Best time for it!",
         _look=STAND_INS["tr0151_00_middleM"], condition=["gl_ci_trade"]),
])
_ball(CI, 28, 17, "gl_ci_tm51", {"TM187": 1}, "TM187 (Icicle Spear)")
CI["hidden"] = {"16,27": "SNOWBALL", "27,27": "POKE_DOLL", "17,19": "LEMONADE", "12,7": "X_SP_ATK", "31,49": "FULL_HEAL"}
CI["scenes"] = [
    {"trigger": {"zone": [16, 13, 27, 21]}, "condition": ["gl_ci_restaurant", "not:saw_circhester_monument"],
     "flag": "gl_ci_bath_s",
     "cast": [_cast("gl_hop.png", (22, 19), ["Hop: Hmm..."]),
              _cast(SONIA[6:], (21, 19), ["Sonia: Here's the Hero's Bath. Look at the statue..."],
                    then="event:galar_ci_bath")]},
    {"trigger": {"zone": [16, 13, 27, 21]}, "condition": ["saw_circhester_monument", "not:defeated_hop_circhester"],
     "flag": "gl_ci_hop_s2",
     "cast": [_cast("gl_hop.png", (22, 18), ["Hop: Right then. A promise is a promise - battle me, right here!"],
                    then="event:galar_hop_circhester")]},
]
CI["labels"] = {"gym": "CIRCHESTER STADIUM"}

# ======================================================================================================== Circhester Bay
# Route 9's bay (all of it past the bike doctor needs the Rotom Bike's water mode): seven trainers on the beaches and
# islands, the swimmer's TM45, items on every shore; south to Outer Spikemuth.
BY = _base("CIRCHESTER_BAY")
_trainers(BY, [(39, 26, "Black Belt Carter", "l"), (40, 36, "Black Belt Reece", "r"), (9, 18, "Fisher Marina", "d"),
               (56, 20, "Swimmer Jacob", "l"), (61, 36, "Swimmer Logan", "l"), (64, 46, "Swimmer Scarlett", "l"),
               (38, 53, "Swimmer Layla", "r")], water=("Swimmer Jacob", "Swimmer Layla"))
_add(BY, 7, 29, [
    {"text": "Swimmer", "action": "EVENT", "_look": "sheet:kx_swimmer_f.png", "condition": ["not:gl_by_tm45"],
     "event": {"lines": ["Swimmer: You came all this way on a bike? Over the sea? Respect!",
                         "Swimmer: Here - teach your Pokemon to dive.", "{player_name} received TM244 (Dive)!"],
               "gift_item": {"TM244": 1}, "flag": "gl_by_tm45"}},
    _say("Swimmer", "Swimmer: Brr! Even the swimmers wear wetsuits up here.", _look="sheet:kx_swimmer_f.png",
         condition=["gl_by_tm45"]),
])
_add(BY, 42, 21, _say("Police officer", "Officer: Spikemuth's south across the bay. Watch out for Team Yell!", _look=STAFF))
for _x, _y, _f, _g, _nm in ((4, 30, "gl_by_revive", {"MAX_REVIVE": 1}, "a Max Revive"),
                            (18, 37, "gl_by_zoom", {"ZOOM_LENS": 1}, "a Zoom Lens"),
                            (32, 16, "gl_by_tm22", {"TM086": 1}, "TM086 (Rock Slide)"),
                            (74, 33, "gl_by_dive", {"DIVE_BALL": 3}, "3 Dive Balls"),
                            (66, 44, "gl_by_protector", {"PROTECTOR": 1}, "a Protector")):
    _ball(BY, _x, _y, _f, _g, _nm)
BY["hidden"] = {"36,17": "PEARL", "8,18": "PEARL", "39,52": "BIG_PEARL", "44,52": "BIG_PEARL", "46,55": "BIG_PEARL",
                "45,36": "BLACK_BELT", "51,21": "RARE_CANDY", "66,10": "NEVER_MELT_ICE", "61,10": "ICE_STONE",
                "63,3": "PEARL_STRING", "71,48": "PP_UP", "28,7": "NORMAL_GEM", "32,4": "MAX_ELIXIR"}
# Steamdrift Way's south end meets the bay on the water only: surf (the bike) across.
for _x in range(GEO["STEAMDRIFT_WAY"]["w"]):
    if SW["art"][-1][_x] == "o" and BY["art"][0][_x] == "o":
        SW["art"][-1][_x], BY["art"][0][_x] = "w", "u"
        SW["edge_to"]["%d,%d" % (_x, len(SW["art"]) - 1)] = [_x, 0]
        BY["edge_to"]["%d,0" % _x] = [_x, len(SW["art"]) - 1]
SW["exits"]["w"], BY["exits"]["u"] = "GALAR_ROUTE_9", "STEAMDRIFT_WAY"

# ======================================================================================================= Outer Spikemuth
# The shutters are down: Team Yell's locked Spikemuth. Marnie takes you round the back - after a battle. Leon's here
# after the Dark Badge, off into the Route 9 Tunnel (batch 8).
OS = _base("OUTER_SPIKEMUTH")
_trainers(OS, [(11, 13, "Music Crew Owen and Andrea", "r")])
_add(OS, 9, 14, _say("Andrea", "Andrea: We're the Music Crew! Spikemuth's the home of Galar's punk scene!",
                     _look="sheet:pt_idol.png"))   # (12-08: Music Crew woman, no Galar/Black 2 sheet -> Gen 4 Idol)
_ball(OS, 13, 9, "gl_os_scope", {"SCOPE_LENS": 1}, "a Scope Lens")
OS["hidden"] = {"19,9": "DIRE_HIT", "22,17": "GUARD_SPEC"}
_add(OS, 22, 13, _say("Police officer", "Officer: Team Yell's shut the shutters. Nobody in, nobody out. Daft lot.",
                      _look=STAFF, condition=["not:has_dark_badge"]))
_add(OS, 28, 19, _say("Marnie", "Marnie: Round the back - this way. Piers is inside.", _look=MARNIE,
                      condition=["defeated_marnie_route9", "not:has_dark_badge"]))
OS["scenes"] = [
    {"trigger": {"zone": [14, 11, 25, 18]}, "condition": ["not:defeated_marnie_route9"], "flag": "gl_os_marnie_s",
     "cast": [_cast("gl_marnie.png", (22, 17), ["Marnie: Oh. It's you. Sorry about the shutters - Team Yell locked them.",
                                               "Marnie: I know another way in. But first... let's see if you're ready for"
                                               " my brother."], then="event:galar_marnie_os")]},
    {"trigger": {"zone": [14, 11, 25, 18]}, "condition": ["has_dark_badge", "not:gl_os_leon"], "flag": "gl_os_leon_s",
     "cast": [_cast("gl_leon.png", (18, 13), ["Leon: Hey!"], then="event:galar_os_leon")]},
]

# ============================================================================================================= Spikemuth
# The dark street (Shield's a_1001). No stadium: the street is the Gym - Team Yell's grunts one after another (Mr. Mime
# blocks the way till each is beaten; the last a double with Gym Trainer Joshua), Piers on the stage at the far end.
SP = _base("SPIKEMUTH")
if not any("c" in r[:-1] for r in GEO["SPIKEMUTH"]["rows"][:9]):
    # (The file's walk grid came out all open (galar-2 is redoing it): the street drawn by hand meanwhile - three tiles wide
    #  from the shutters to the stage, the stage's square at the east end, where the file stands its people.)
    SP["art"] = [["c"] * len(SP["art"][0]) for _r in SP["art"]]
    for _y in range(10, 13):
        for _x in range(8, 96):
            SP["art"][_y][_x] = "."
    for _y in range(6, 13):
        for _x in range(96, 110):
            SP["art"][_y][_x] = "."
    SP["art"][13][12] = "."
_letters = iter(LETTERS)
_SPC = _door_of("SPIKEMUTH", "SPIKEMUTH_CENTER")
_door(SP, *_SPC, "center", "center", _letters)
SP["rooms"] = {"center": _room("SPIKEMUTH_CENTER", _SPC)}
_spc = SP["rooms"]["center"]
_add(_spc, 9, 5, {"text": "Nurse", "action": "HEAL", "_look": STAND_INS["tr0138_00_pc"]})
_add(_spc, 13, 6, {"text": "Shop", "action": "SHOP", "_look": STAND_INS["tr0142_00_clerkM"]})
_add(_spc, 4, 7, _say("Cafe waiter", "Waiter: Spikemuth's quiet these days. Not much call for coffee.",
                      _look=STAND_INS["tr0035_00_waiter"]))
_add(_spc, 12, 11, _say("Team Yell Grunt", "Grunt: We're only on a break! Don't tell Marnie!", _look="sheet:gl_yell_f.png",
                        no_tag=True))
_add(SP, 17, 10, _say("Team Yell Grunt", "Grunt: Spikemuth's Gym is the whole street! Get past all of us, then Piers.",
                      _look=YELL))
_add(SP, 17, 11, [
    _ev("Marnie", MARNIE, "galar_sp_marnie", ["not:gl_sp_marnie"]),
    _say("Marnie", "Marnie: Down the street. Piers is on the stage.", _look=MARNIE,
         condition=["gl_sp_marnie", "not:has_dark_badge"]),
])
_add(SP, 10, 10, _say("Police officer", "Officer: Team Yell are mostly harmless. Loud, mind.", _look=STAFF))
# Edmund in the booth by the stage (G3 12-14, Shield's trade): his Kantonian Mr. Mime, Mymo, for an Obstagoon.
_add(SP, 100, 7, [
    {"text": "Team Yell Grunt Edmund", "action": "EVENT", "_look": YELL, "condition": ["not:gl_sp_trade"],
     "event": {"lines": ["Edmund: Mymo here keeps the street shut for us. ...But I've always wanted an Obstagoon. Trade?"],
               "trade": {"want": 862, "give": 122, "nickname": "Mymo", "level": 40}, "flag": "gl_sp_trade",
               "fail": ["Edmund: No Obstagoon? Linoone from round here evolve into one at night, if they're strong enough."],
               "done": ["Edmund: An Obstagoon! Look at it! Piers'll be dead jealous. Look after Mymo, yeah?"]}},
    _say("Team Yell Grunt Edmund", "Edmund: Obstagoon and me, we're gonna start a band.", _look=YELL,
         condition=["gl_sp_trade"]),
])
SP["gym_here"] = True   # (the street is the Gym: Piers battles on his stage as a Leader in a Gym room, walk_town)
SP["moves"], SP["scenes"], SP["barred"] = {}, [], []
for _i, (_x, _y, _nm, _team, _lv, _intro, _won, _done, _bar) in enumerate((
        (27, 11, "Team Yell Grunt", [2033], [42], "Grunt: Welcome to Spikemuth's Gym Challenge! Team Yell style!",
         "Grunt: Aw...", "Grunt: Go on. Mr. Mime'll let you past now.", 33),
        (40, 11, "Team Yell Grunt", [828], [42], "Grunt: You won't get any further!", "Grunt: Gah!",
         "Grunt: Fine, fine. Keep going.", 46),
        (53, 11, "Team Yell Grunt", [560], [42], "Grunt: My Scrafty's well tough!", "Grunt: Not tough enough...",
         "Grunt: Piers is gonna flatten you anyway.", 59),
        (64, 11, "Team Yell Grunt", [461], [43], "Grunt: Weavile! Show 'em how it's done!", "Grunt: Shown up...",
         "Grunt: One more lot, then the stage.", 72),
        (91, 11, "Grunt and Gym Trainer Joshua", [510, 452], [43, 43],
         "Joshua: Last line before Piers! Two of us, two Pokemon!", "Joshua: You've earned your shot at Piers.",
         "Joshua: Up on the stage. Piers is waiting.", 96))):
    _fl = "gym_trainer_SPIKEMUTH_%d" % _i
    _add(SP, _x, _y, {"text": _nm, "action": "EVENT", "_look": YELL if _i % 2 == 0 else "sheet:gl_yell_f.png",
                      "event": {"lines": [_intro], "flag": _fl, "battle": {
                          "name": _nm, "class": "TEAM_YELL" if _i < 4 else "GYM_TRAINER", "sprite": "roughneck.png",
                          "team": _team, "levels": _lv, "rewards": {"balls": 2}, "dialogue": {"player_won": [_won]}},
                          "done": [_done]}})
    SP["moves"]["%d,%d" % (_x, _y)] = {"m": "face", "d": "l", "s": 4}
    SP["scenes"].append({"who": _nm, "trigger": "sight", "approach": True, "then": "talk", "after": "home",
                         "flag": _fl + "_spotted", "flag_condition": "not " + _fl})
    SP["barred"].append({"tiles": [[_bar, _yy] for _yy in range(len(SP["art"])) if SP["art"][_yy][_bar] in OPEN],
                         "look": "unseen", "until": {"condition": [_fl]},
                         "lines": ["(A Mr. Mime mimes a wall. It won't budge till you beat the Trainer back there!)"]})
_add(SP, 106, 8, [
    {"text": "Gym", "action": "GYM", "_look": PIERS, "condition": ["not:has_dark_badge"]},
    _say("Piers", "Piers: That's the gig over. Look after Marnie's dream for her, yeah? She'll be Champion one day.",
         _look=PIERS, condition=["has_dark_badge"]),
])
# Marnie, Spikemuth's Gym Leader after the Champion (G4 12-14, Bulbapedia's rematch): an exhibition match once a day; her
# team at Lv 59-60, at 72-74 once the Galarian Star Tournament's been won (the Crown Tundra's level).
_MARNIE_RE = {"name": "Gym Leader Marnie", "class": "LEADER", "sprite": "marnie.png", "is_boss_battle": True,
              "team": [510, 454, 560, 877, 861], "rewards": {"balls": 5},
              "movesets": {"510": ["FAKE-OUT", "TORMENT", "NASTY-PLOT", "SNARL"],
                           "454": ["DRAIN-PUNCH", "GUNK-SHOT", "EARTHQUAKE", "POISON-JAB"],
                           "560": ["ICE-PUNCH", "THUNDER-PUNCH", "DRAIN-PUNCH", "CRUNCH"],
                           "877": ["AURA-WHEEL", "SEED-BOMB", "TORMENT", "QUICK-ATTACK"],
                           "861": ["SPIRIT-BREAK", "DARKEST-LARIAT", "BULK-UP", "PLAY-ROUGH"]},
              "dialogue": {"intro": ["Marnie: The new Gym Leader of Spikemuth. ...Still sounds weird. Let's battle."],
                           "player_won": ["Marnie: Yeah... you're still the Champion. Come back tomorrow."],
                           "player_lost": ["Marnie: Spikemuth's Gym is still tough. Come back tomorrow."]}}
_add(SP, 101, 9, [
    _say("Marnie", "Marnie: You beat Piers. ...He'll be all right. Raihan's next - back through Route 9's tunnel.",
         _look=MARNIE, condition=["has_dark_badge", "not:beat_galar_champion"]),
    {"text": "Gym Leader Marnie", "action": "EVENT", "_look": MARNIE, "condition": ["beat_galar_champion", "not:gl_gst_won"],
     "event": {"flag": "gl_sp_marnie_daily", "daily": True, "heal": True,
               "done": ["Marnie: One match a day. Come back tomorrow - me and Morpeko'll be here."],
               "battle": dict(_MARNIE_RE, levels=[59, 59, 59, 60, 60])}},
    {"text": "Gym Leader Marnie", "action": "EVENT", "_look": MARNIE, "condition": ["beat_galar_champion", "gl_gst_won"],
     "event": {"flag": "gl_sp_marnie_daily", "daily": True, "heal": True,
               "done": ["Marnie: One match a day. Come back tomorrow - me and Morpeko'll be here."],
               "battle": dict(_MARNIE_RE, levels=[73, 72, 72, 73, 74])}},
])
_ball(SP, 54, 13, "gl_sp_revive", {"MAX_REVIVE": 1}, "a Max Revive")   # (the file's (54, 12), one down into the nook:
#  on the street it shut the way on beside the beaten Scrafty grunt - 12-08, galar_playthrough m32)
_ball(SP, 107, 11, "gl_sp_specs", {"CHOICE_SPECS": 1}, "Choice Specs")
_warp(OS, "OUTER_SPIKEMUTH", "s", SP, "SPIKEMUTH", "i", at_a=(24, 14), at_b=(7, 11))   # (Spikemuth a town: exit letters,
_warp(OS, "OUTER_SPIKEMUTH", "b", SP, "SPIKEMUTH", "j", at_a=(29, 18), at_b=(12, 13))   #  not "s" (ground) / "b"; 12-07)

# ======================================================================================================= Route 9 Tunnel
# Under the hills from Route 7's east half to Outer Spikemuth: shut till the Dark Badge (Leon's scene in it is batch 8).
TU = _base("ROUTE_9_TUNNEL")
_add(TU, 20, 2, _say("Police officer", "Officer: Mind how you go - there's been a power cut in here.", _look=STAFF))
_add(TU, 14, 5, _say("Worker", "Worker: The lights keep going out. Something's draining the power...",
                     _look="sheet:kx_worker_2.png"))
_add(TU, 9, 3, _say("Backpacker", "Short cut to Hammerlocke, this. When it's lit!", _look=STAND_INS["tr0050_00_backpacker"],
                    no_tag=True))
_warp(R7, "ROUTE_7", "t", TU, "ROUTE_9_TUNNEL", "h")
_warp(TU, "ROUTE_9_TUNNEL", "t", OS, "OUTER_SPIKEMUTH", "h")
OS["barred"] = [
    {"tiles": [[24, 14]], "look": "unseen", "until": {"condition": ["has_dark_badge"]},
     "lines": ["(The shutters are down. Team Yell's spray-painted 'NO ENTRY' across them.)"]},
    {"tiles": [[29, 18]], "look": "unseen", "until": {"condition": ["defeated_marnie_route9"]},
     "lines": ["(A narrow back alley behind the bins. Someone's watching from the shadows...)"]},
    {"tiles": [list(_door_of("OUTER_SPIKEMUTH", "ROUTE_9_TUNNEL"))], "look": "unseen",
     "until": {"condition": ["has_dark_badge"]},
     "lines": ["(Police officer: The Route 9 Tunnel's shut for works. Come back later!)"]},
]


# ======================================================================================================== Batch 8 (12-06)
# Bulbapedia's walkthrough parts 14-20: the Route 9 Tunnel back to Route 7 (Hop waits at its mouth); Hammerlocke -
# Magnolia, Raihan's Gym (no mission: three Double Battles in the Vault, Raihan's doubles on the pitch), Sonia's lab coat;
# the train to Route 10 (White Hill Station), Wyndon; the semi-finals (Marnie, Hop); Piers, Oleana and the hunt for the
# monorail key (Macro Cosmos's Eric, three times); Rose Tower (Elijah, three Multi Battles with Hop, Oleana on the top
# floor); the finals (Bede, Nessa, Allister for Shield, Raihan), Rose's Darkest Day; Postwick (Sonia), the Weald's shrine
# (Zacian and Zamazenta, the Rusted Shield); Hammerlocke's Energy Plant (Rose), its roof (Eternatus, twice; the catch);
# three days later, Leon. The stadium, the hotel, Rose Tower and its plaza are Wyndon's rooms; the Energy Plant and its
# roof are Hammerlocke's (the file has no doors to them: the story takes you); the shrine is the Weald's.
# Built since (G2/G3 12-14): Team Yell's cheers in Eric's battles (src/world/galar_story.py cheer_battle), the Champion
# Cup's walk-out (the pitch's scene), Isaac's Rotom Catalog (src/world/galar_rotom.py) and "Linear" the Duraludon. The
# Weald's second table was never missing: GALAR_SLUMBERING_WEALD's early table gives way to Lv 47 after the Champion.
RAIHAN = "sheet:gl_raihan.png"   # (Jordan's sheet 12-06)
OLEANA = "sheet:gl_oleana.png"
HOP_PARTNER = {"name": "{rival_name}", "class": "PKMN_TRAINER", "sprite": "{rival_character}", "team": [832, 823, 818],
               "levels": [48, 48, 49], "team_choice": {"810": [832, 823, 818], "813": [832, 823, 812], "816": [832, 823, 815]}}

# Route 7's east half: Hop at the tunnel's mouth, then off to Hammerlocke.
_tx, _ty = _door_of("ROUTE_7", "ROUTE_9_TUNNEL")
R7["scenes"].append(
    {"trigger": {"zone": [_tx - 5, _ty - 4, _tx + 1, _ty + 4]}, "condition": ["has_dark_badge", "not:gl_r7_hop2"],
     "flag": "gl_r7_hop2",
     "cast": [_cast("gl_hop.png", (_tx - 3, _ty), ["Hop: There you are! Pokemon have been Dynamaxing all over the place"
                                                  " since those red lights.", "Hop: Lee's gone to sort it out. Meet me at"
                                                  " Hammerlocke Stadium!"], leave=[1, 20])]})

# Hammerlocke: Magnolia outside the stadium; Raihan's Gym; after the badge, Sonia's coat and the train north.
HL["scenes"] += [
    {"trigger": {"zone": [80, 37, 90, 44]}, "condition": ["has_dark_badge", "not:gl_hl_magnolia"], "flag": "gl_hl_magnolia_s",
     "cast": [_cast("gl_leon.png", (84, 38), ["Leon: Good, you're here!"], stay=True),
              _cast(SONIA[6:], (86, 38), ["Sonia: Gran's on her way."], stay=True),
              _cast(MAGNOLIA[6:], (85, 36), ["Professor Magnolia: Hello, dears."], then="event:galar_hl_magnolia")]},
    {"trigger": {"zone": [80, 37, 90, 44]}, "condition": ["has_dragon_badge", "not:gl_hl_coat"], "flag": "gl_hl_coat_s",
     "cast": [_cast(SONIA[6:], (84, 38), ["Sonia: You did it!"], stay=True),
              _cast(MAGNOLIA[6:], (86, 38), ["Professor Magnolia: Splendid."], then="event:galar_hl_coat")]},
    {"trigger": {"zone": [80, 37, 90, 44]}, "condition": ["gl_wd_rusted", "not:gl_hl_plant"], "flag": "gl_hl_plant_s",
     "cast": [_cast(RAIHAN[6:], (83, 38), ["Raihan: There you are!"], stay=True),
              _cast(OLEANA[6:], (86, 38), ["Oleana: ..."], then="event:galar_hl_plant")]},
]
for _o in _ls["people"]:   # (the stadium's receptionist: the Gym's sign-up once Magnolia's been)
    if isinstance(_o, dict) and _o.get("text") == "Receptionist":
        _o["condition"] = ["not:gl_hl_magnolia"]
_add(_ls, 2, 17, [
    _ev("Receptionist", STAFF, "galar_hl_mission", ["gl_hl_magnolia", "not:has_dragon_badge"]),
    _say("Receptionist", "Receptionist: Eight badges! The Champion Cup's in Wyndon - the train from the station.", _look=STAFF,
         condition=["has_dragon_badge"]),
])
_HLS = _LDOOR["HAMMERLOCKE_STADIUM"]
# The Vault (Shield's g0102): the three Gym Trainers, a weather-setter and a Dragon each (Double Battles).
_lr["gym"] = _room("HAMMERLOCKE_VAULT", _HLS)
_hv = _lr["gym"]
_hv["moves"], _hv["scenes"] = {}, []
for _i, (_x, _y, _nm, _team, _intro, _won, _sheet) in enumerate((
        (6, 4, "Gym Trainer Sebastian", [279, 705], "Sebastian: Rain and a Dragon! Raihan's way!", "Sebastian: Washed out...",
         "kx_ace_m.png"),
        (9, 4, "Gym Trainer Camilla", [38, 776], "Camilla: Sunshine and fire. Feel the heat!", "Camilla: Burnt out!",
         "kx_ace_f.png"),
        (12, 4, "Gym Trainer Aria", [460, 783], "Aria: Hail and scales! Last one before the pitch!", "Aria: Frozen solid.",
         "kx_ace_f.png"))):
    _fl = "gym_trainer_HAMMERLOCKE_%d" % _i
    _add(_hv, _x, _y, {"text": _nm, "action": "EVENT", "_look": "sheet:" + _sheet,
                       "event": {"lines": [_intro], "flag": _fl, "battle": {
                           "name": _nm, "class": "GYM_TRAINER", "sprite": "acetrainer_m.png" if _i == 0 else "acetrainer_f.png",
                           "team": _team, "levels": [45, 45], "rewards": {"balls": 2}, "battle_options": {"double": True},
                           "dialogue": {"player_won": [_won]}},
                           "done": ["%s: Raihan's on the pitch. Two at a time - don't forget!" % _nm.split()[-1]]}})
    _hv["moves"]["%d,%d" % (_x, _y)] = {"m": "face", "d": "d", "s": 3}
_hv["scenes"].append({"trigger": {"zone": [3, 3, 15, 8]}, "condition": ["gym_trainer_HAMMERLOCKE_0", "gym_trainer_HAMMERLOCKE_1",
                      "gym_trainer_HAMMERLOCKE_2", "not:has_dragon_badge"], "flag": "gl_hl_vault_done",
                      "cast": [_cast(STAFF[6:], (9, 10), ["Referee: All three beaten! Raihan's waiting on the pitch."],
                                     then="event:galar_hl_pitch")]})
_add(_hv, 9, 9, _say("Referee", "Referee: Raihan's Gym: Double Battles only. Weather and Dragons - think about both!",
                     _look=STAFF))
# The pitch (Shield's g0210): Raihan, two at a time.
_lr["gym_pitch"] = _room("HAMMERLOCKE_PITCH", _HLS)
_hpp = _lr["gym_pitch"]
_py = next(y for y in range(len(_hpp["art"]) - 1, 0, -1) if _hpp["art"][y][103] in OPEN)
_hpp["art"][_py][103] = "v"
_hpp["exits"]["v"] = "OUT:%d,%d" % _HLS
_add(_hpp, 103, 73, [
    {"text": "Gym", "action": "GYM", "_look": RAIHAN, "condition": ["not:has_dragon_badge"]},
    _say("Raihan", "Raihan: Eight badges! Go and give Leon a battle he'll never forget. And take a selfie for me!",
         _look=RAIHAN, condition=["has_dragon_badge"]),
])
for _o in _lr["station"]["people"]:   # (the station: the line north to Wyndon, for Challengers with eight badges)
    if isinstance(_o, dict) and _o.get("text") == "Station staff":
        _o["condition"] = ["not:gl_hl_coat"]
_add(_lr["station"], 12, 5, [
    _ev("Station staff", RAILMAN, "galar_hl_train", ["gl_hl_coat", "not:gl_r10_in"]),
    _ev("Station staff", RAILMAN, {"lines": ["Staff: All aboard for Wyndon!"], "travel": "GALAR_ROUTE_10",
                                   "land_floor": [1, 10, 4]}, ["gl_r10_in"]),
])
# The Energy Plant under the stadium (Shield's a_d0601: Rose) and its roof (a_d0602: Eternatus, Leon, Hop).
_lr["energy_plant"] = _room("ENERGY_PLANT", _HLS)
_ep = _lr["energy_plant"]
_add(_ep, 9, 7, [
    _ev("Chairman Rose", ROSE, "galar_ep_rose", ["not:gl_ep_rose"]),
    _ev("Chairman Rose", ROSE, "galar_ep_lift", ["gl_ep_rose", "not:gl_eternatus"]),
    _say("Chairman Rose", "Chairman Rose: I'll answer for what I did. Galar is in good hands with you.", _look=ROSE,
         condition=["gl_eternatus"]),
])
_add(_ep, 8, 17, _say("Hop", "Hop: Lee's on the roof with Eternatus! Beat the Chairman and we can get up there!",
                      _look=HOP, condition=["not:gl_ep_rose"]))
_epy = next(y for y in range(len(_ep["art"]) - 1, 0, -1) if _ep["art"][y][9] in OPEN)   # (the lift up to the stadium)
_ep["art"][_epy][9] = "v"
_ep["exits"]["v"] = "OUT:%d,%d" % _HLS
_lr["summit"] = _room("TOWER_SUMMIT", _HLS)
_su = _lr["summit"]
_suy = next(y for y in range(len(_su["art"]) - 1, 0, -1) if _su["art"][y][15] in OPEN)   # (the lift down)
_su["art"][_suy][15] = "v"
_su["exits"]["v"] = "OUT:%d,%d" % _HLS
_add(_su, 15, 14, [
    _ev("Eternatus", "mon:890", "galar_eternatus_1", ["not:gl_eternatus_1"]),
    _ev("Eternatus", "mon:890", "galar_eternatus_2", ["gl_eternatus_1", "not:gl_eternatus_2"]),
    _ev("Eternatus", "mon:890", "galar_eternatus_catch", ["gl_eternatus_2", "not:gl_eternatus"]),
])
_add(_su, 15, 18, _say("Leon", "Leon: Charizard and I will hold it back - but we need your help!", _look=LEON,
                       condition=["not:gl_eternatus"]))
_add(_su, 15, 25, _say("Hop", "Hop: That's Eternatus... the Darkest Day's Pokemon!", _look=HOP, condition=["not:gl_eternatus"]))

# The Slumbering Weald's shrine (Shield's a_d0102): the two Pokemon in the fog, the altar.
_shx, _shy = _door_of("SLUMBERING_WEALD", "WEALD_SHRINE")
_door(WD, _shx, _shy, "gate", "shrine", iter(LETTERS))
WD["rooms"] = {"shrine": _room("WEALD_SHRINE", (_shx, _shy))}
_sh = WD["rooms"]["shrine"]
_add(_sh, 4, 9, [
    _ev("Altar", BALL, "galar_wd_rusted_sw", ["gl_wd_dogs", "not:gl_wd_rusted", SWORD]),   # (Sword: the Rusted Sword)
    _ev("Altar", BALL, "galar_wd_rusted", ["gl_wd_dogs", "not:gl_wd_rusted", SHIELD]),
])
_sh["scenes"] = [
    {"trigger": {"zone": [1, 14, 7, 22]}, "condition": ["gl_pw_sonia", "not:gl_wd_dogs"], "flag": "gl_wd_dogs_s",
     "cast": [_cast("gl_hop.png", (3, 16), ["Hop: Over here!"], stay=True),
              _cast(SONIA[6:], (4, 18), ["Sonia: Careful, you two."], then="event:galar_wd_dogs")]},
]
WD["barred"] = [{"tiles": [[_shx, _shy]], "look": "unseen", "until": {"condition": ["gl_pw_sonia"]},
                 "lines": ["(The mist is too thick to go any deeper.)"]}]
# Postwick: Sonia's waiting with Mum after the Darkest Day starts.
PW["scenes"].append(
    {"trigger": {"zone": [HOME_DOOR[0] - 4, HOME_DOOR[1], HOME_DOOR[0] + 4, HOME_DOOR[1] + 6]},
     "condition": ["gl_wy_darkest", "not:gl_pw_sonia"], "flag": "gl_pw_sonia_s",
     "cast": [_cast(MUM[6:], (HOME_DOOR[0] - 1, HOME_DOOR[1] + 1), ["Mum: Oh, thank goodness!"], stay=True),
              _cast(SONIA[6:], (HOME_DOOR[0] + 1, HOME_DOOR[1] + 2), ["Sonia: There you are!"],
                    then="event:galar_pw_sonia")]})

# ============================================================================================================= Route 10
# The snowy climb from White Hill Station to Wyndon (Shield's a_1201; hail all the way): Hop runs ahead; nine trainers
# (Cabbie Geoffrey or Postman Harper on the middle path - the game needs one of them; the last three can't be passed).
R10 = _base("ROUTE_10")
_R10S = _door_of("ROUTE_10", "WHITE_HILL_STATION")
_door(R10, *_R10S, "gate", "station", iter(LETTERS))
R10["rooms"] = {"station": _room("WHITE_HILL_STATION", _R10S)}
_ws10 = R10["rooms"]["station"]
_add(_ws10, 10, 2, {"text": "Shop", "action": "SHOP", "_look": STAND_INS["tr0142_00_clerkM"]})
_add(_ws10, 1, 3, _say("Hiker", "Hiker: Route 10's all snow and hail. Wrap your Pokemon up warm!",
                       _look=STAND_INS["tr0049_00_wondervogel"], no_tag=True))
_add(_ws10, 5, 2, _ev("Station staff", RAILMAN, {"lines": ["Staff: Back down to Hammerlocke?"], "travel": "HAMMERLOCKE",
                                                 "land": ["station", 11, 8]}))
_trainers(R10, [(33, 114, "Doctor Graham", "l"), (32, 92, "Hiker Douglas", "d"), (33, 76, "Cabbie Geoffrey", "r"),
                (36, 71, "Postman Harper", "d"), (36, 82, "Office Worker Ronald", "d"), (13, 62, "Hiker Donald", "l"),
                (8, 59, "Gentleman Glenn", "r"), (13, 55, "Interviewers Gillian and Cam", "l")])
for _x, _y, _f, _g, _nm in ((32, 121, "gl_r10_revive", {"MAX_REVIVE": 1}, "a Max Revive"),
                            (22, 81, "gl_r10_herb", {"POWER_HERB": 1}, "a Power Herb"),
                            (21, 37, "gl_r10_tm98", {"TM084": 1}, "TM084 (Stomping Tantrum)")):
    _ball(R10, _x, _y, _f, _g, _nm)
R10["hidden"] = {"22,119": "X_ATTACK", "40,74": "COMET_SHARD", "2,68": "PP_UP"}
_add(R10, 5, 68, _say("Hiker", "Hiker: A camp in the snow! Nothing beats a hot curry up here.",
                      _look=STAND_INS["tr0049_00_wondervogel"], no_tag=True))
R10["scenes"] = [
    {"trigger": {"zone": [22, 112, 34, 121]}, "condition": ["not:gl_r10_hop"], "flag": "gl_r10_hop",
     "cast": [_cast("gl_hop.png", (27, 118), ["Hop: Wyndon's at the top of this hill! The Champion Cup!",
                                             "Hop: Race you there!"], leave=[32, 100])]},
]
R10["weather"] = "SNOW"

# ============================================================================================================== Wyndon
# Galar's capital (Shield's a_1101): the station (the monorail to Rose Tower), two Centers, the Rose of the Rondelands
# hotel, the boutique, salon and cafe, nine row houses on the east street, the stadium (lobby, locker room, pitch).
WY = _base("WYNDON")
_letters = iter(LETTERS)
_wdoors = {}
for d in GEO["WYNDON"]["doors"]:
    if d.get("to"):
        _wdoors.setdefault(d["to"], (d["x"], d["y"]))
WY["rooms"] = {}
_WKIND = {"WYNDON_STATION": ("gate", "station"), "WYNDON_CENTER": ("center", "center"),
          "WYNDON_CENTER_2": ("center", "center_2"), "WYNDON_HOUSE_1": ("house", "hotel"),
          "WYNDON_BOUTIQUE": ("mart", "boutique"), "WYNDON_HOTEL": ("house", "salon"), "WYNDON_HOUSE_11": ("house", "cafe"),
          "WYNDON_STADIUM": ("stadium", "stadium")}
_WKIND.update({"WYNDON_HOUSE_%d" % i: ("house", "house_%d" % i) for i in range(2, 11)})
for _to, (_kind, _rn) in _WKIND.items():
    _door(WY, *_wdoors[_to], _kind, _rn, _letters)
    WY["rooms"][_rn] = _room(_to, _wdoors[_to])
_wr = WY["rooms"]
_WST = _wdoors["WYNDON_STADIUM"]
for _rn in ("center", "center_2"):
    _add(_wr[_rn], 9, 5, {"text": "Nurse", "action": "HEAL", "_look": STAND_INS["tr0138_00_pc"]})
    _add(_wr[_rn], 13, 6, {"text": "Shop", "action": "SHOP", "_look": STAND_INS["tr0142_00_clerkM"]})
    _add(_wr[_rn], 4, 7, _say("Cafe waiter", "Waiter: A cuppa before the big match? On the house for Challengers!",
                              _look=STAND_INS["tr0035_00_waiter"]))
_add(_wr["center"], 12, 11, _say("Fan", "I've had a ticket for the Champion Cup for months! Leon's never lost!",
                                 _look=STAND_INS["tr0149_00_youngM"], no_tag=True))
_add(_wr["center_2"], 12, 11, _say("Woman", "Rose Tower's the tallest building in Galar. Macro Cosmos built half the city.",
                                   _look=STAND_INS["tr0150_00_youngF"], no_tag=True))
_add(_wr["boutique"], 7, 5, _say("Boutique clerk", "Clerk: Wyndon's finest fashions. Something for the final, perhaps?",
                                 _look=STAND_INS["tr0051_00_women"]))
_add(_wr["salon"], 8, 10, _say("Stylist", "Stylist: Look your best for the cameras, Challenger!",
                               _look=STAND_INS["tr0051_00_women"]))
_add(_wr["cafe"], 8, 3, {"text": "Cafe Master", "action": "EVENT", "_look": "sheet:gl_cafemaster.png", "event": {"world": "galar_sweets", "cafe": "wyndon"}})   # (the Battle Cafe - G8)
_add(_wr["cafe"], 3, 4, _say("Old man", "I watched Leon's first final in this very cafe. Ten years ago now!",
                             _look=STAND_INS["tr0153_00_oldM"], no_tag=True))
# The row houses: League Staff Isaac (his three Rotom), the Frosmoth trade.
_add(_wr["house_9"], 5, 5, [
    {"text": "League Staff Isaac", "action": "EVENT", "_look": STAFF, "condition": ["not:gl_wy_isaac"],
     "event": {"lines": ["Isaac: Off duty! Fancy a battle with my Rotom? They live in my appliances."], "flag": "gl_wy_isaac",
               "battle": {"name": "League Staff Isaac", "class": "LEAGUE_STAFF", "sprite": "worker.png",
                          "team": [479, 479, 479], "levels": [34, 34, 34], "rewards": {"balls": 2},
                          "dialogue": {"player_won": ["Isaac: My washing machine's sulking now. Thanks a lot!"]}}}},
    {"text": "League Staff Isaac", "action": "EVENT", "_look": STAFF, "condition": ["gl_wy_isaac", "not:gl_wy_catalog"],
     "event": {"lines": ["Isaac: You've a way with Rotom. Here - this catalog's wasted on me.",   # (G3 12-14, as Shield)
                         "Isaac: Show it to a Rotom and it'll pick an appliance to slip into."],
               "gift_item": {"ROTOM_CATALOG": 1}, "flag": "gl_wy_catalog"}},
    _say("League Staff Isaac", "Isaac: A Rotom in every appliance. My electricity bill's a nightmare!", _look=STAFF,
         condition=["gl_wy_catalog"]),
])
_add(_wr["house_5"], 5, 5, [
    {"text": "Man", "action": "EVENT", "_look": STAND_INS["tr0151_00_middleM"], "condition": ["not:gl_wy_trade"],
     "event": {"lines": ["Man: My Duraludon's too big for the flat. A Frosmoth would suit me better. Trade?"],
               "trade": {"want": 873, "give": 884, "nickname": "Linear", "level": 50},   # (Shield's Linear, Lv 50: G1 12-14)
               "flag": "gl_wy_trade",
               "fail": ["Man: No Frosmoth? Snom evolve into them when they're very fond of you - at night."],
               "done": ["Man: Lovely! It fits on the sofa and everything."]}},
    _say("Man", "Man: Frosmoth's so peaceful. Duraludon kept knocking the lampshades off.",
         _look=STAND_INS["tr0151_00_middleM"], condition=["gl_wy_trade"]),
])
for _i, _line in ((2, "The Champion Cup's on every telly in Galar this week."), (3, "My Yamper barks at every train."),
                  (4, "Rose Tower lights up at night. You can see it from Route 10!"),
                  (6, "The monorail to Rose Tower's only for Macro Cosmos staff."),
                  (7, "Wyndon's the capital. Everything's bigger here - even the prices."),
                  (8, "I've lived on this street fifty years. Never missed a final."),
                  (10, "Leon trains in the Battle Tower some days. Or he's lost again!")):
    _add(_wr["house_%d" % _i], 3, 4, _say("Townsperson", _line, _look=STAND_INS["tr0152_00_middleF" if _i % 2 else
                                                                                "tr0151_00_middleM"], no_tag=True))
# The station: the monorail up to Rose Tower's plaza, once you've the key; Piers's gig gets it.
_wsn = _wr["station"]
_add(_wsn, 11, 4, [
    _say("Monorail staff", "Staff: The monorail to Rose Tower's for Macro Cosmos key holders only.", _look=STAFF,
         condition=["not:gl_wy_key"]),
    _ev("Monorail staff", STAFF, "galar_wy_monorail", ["gl_wy_key"]),
])
_add(_wsn, 19, 20, {"text": "Shop", "action": "SHOP", "_look": STAND_INS["tr0142_00_clerkM"]})
_add(_wsn, 16, 26, _say("Office worker", "The trains run to Hammerlocke and back. The monorail's the Chairman's.",
                        _look=STAND_INS["tr0150_00_youngF"], no_tag=True))
_wsn["scenes"] = [
    {"trigger": "enter", "condition": ["gl_wy_eric_3", "not:gl_wy_key"], "flag": "gl_wy_key_s",
     "cast": [_cast(PIERS[6:], (11, 24), ["Piers: Cornered him. Now watch this."], stay=True),
              _cast(MARNIE[6:], (13, 24), ["Marnie: Get ready."], then="event:galar_wy_key")]},
]
# The hotel (the Rose of the Rondelands): the semi-finals' dinner, the finals' morning, three days on.
_wh = _wr["hotel"]
_add(_wh, 18, 19, [
    _ev("League staff", STAFF, "galar_wy_finals", ["gl_rt_done", "not:gl_wy_finals"]),
    _say("League staff", "League staff: Good luck in the finals!", _look=STAFF, condition=["gl_wy_finals", "not:gl_eternatus"]),
])
_add(_wh, 20, 19, [
    _ev("Hop", HOP, "galar_wy_champ_day", ["gl_eternatus", "not:gl_wy_champ_day"]),
    _say("Hop", "Hop: Go on - Lee's waiting at the stadium!", _look=HOP, condition=["gl_wy_champ_day", "not:beat_galar_champion"]),
])
_add(_wh, 18, 14, _say("Receptionist", "Receptionist: Welcome to the Rose of the Rondelands. Challengers stay free!",
                       _look=STAND_INS["tr0035_00_waiter"]))
_add(_wh, 31, 23, _say("Madame", "The Chairman owns this hotel too, you know. And the tower. And the trains...",
                       _look="sheet:kx_lady.png", no_tag=True))
# The stadium: the lobby (the desk, Ball Guy), the locker room, the pitch.
_wsl = _wr["stadium"]
# The Flame Orb and Toxic Orb the menu-era stadium gave ("left behind in the changing room"), kept on the walked lobby
# so Galar still has both (moves_all; 12-07): Shield's own spots for them not looked up yet.
_ball(_wsl, 4, 4, "wyndon_stadium_orbs", {"FLAME_ORB": 1, "TOXIC_ORB": 1}, "a Flame Orb and a Toxic Orb")
_add(_wsl, 15, 4, [
    _ev("Receptionist", STAFF, "galar_wy_semis", ["has_dragon_badge", "not:defeated_hop_semis"]),
    _ev("Receptionist", STAFF, "galar_wy_to_final", ["gl_wy_champ_day", "not:beat_galar_champion"]),
    _ev("Receptionist", STAFF, {"lines": [], "world": "galar_cup", "desk": True}, ["beat_galar_champion"]),   # (the Champion
    #  tournaments, after the post-game story: src/world/galar_cup.py - the checklist's Gym / League rematches, 12-07.
    #  The desk stands from beat_galar_champion but galar_cup only opens at its OPEN flag, gl_pg_hop_final, and says
    #  "come back soon" until then - so the desk and the galar_pg mission's gl_pg_hop_final agree in play)
    _say("Receptionist", "Receptionist: The Champion Cup! Eight badges to enter.", _look=STAFF,
         condition=["not:has_dragon_badge"]),
    _say("Receptionist", "Receptionist: The finals are tomorrow. Rest up!", _look=STAFF,
         condition=["defeated_hop_semis", "not:gl_wy_champ_day"]),
])
_add(_wsl, 9, 10, [
    {"text": "Ball Guy", "action": "EVENT", "_look": BALL_GUY, "condition": ["not:gl_wy_ball_guy"],
     "event": {"lines": ["Ball Guy: Ball Guy made it to Wyndon! A Dream Ball - for the dreamiest Challenger!"],
               "gift_item": {"DREAM_BALL": 1}, "flag": "gl_wy_ball_guy"}},
    _say("Ball Guy", "Ball Guy: The final! Ball Guy can hardly look!", _look=BALL_GUY, condition=["gl_wy_ball_guy"]),
])
_add(_wsl, 20, 12, _say("Marnie", "Marnie: Semi-finals. Don't go easy on me.", _look=MARNIE,
                        condition=["has_dragon_badge", "not:defeated_marnie_semis"]))
_add(_wsl, 2, 10, _say("Fan", "Leon's never lost a match in this stadium. Not once!", _look=STAND_INS["tr0148_00_childrenF"],
                       no_tag=True))
_wr["locker"] = _room("WYNDON_LOCKER_ROOM", _WST)
_lk = _wr["locker"]
_lk["art"][22][11] = "v"
_lk["exits"]["v"] = "OUT:%d,%d" % _WST
_add(_lk, 13, 12, [
    _ev("League staff", STAFF, "galar_wy_to_pitch", ["not:gl_wy_darkest"]),
    _say("League staff", "League staff: The locker room's yours, Champion.", _look=STAFF, condition=["gl_wy_darkest"]),
])
_add(_lk, 8, 13, _say("Hop", "Hop: Whatever happens out there - I'm proud of us, mate.", _look=HOP,
                      condition=["not:defeated_hop_semis"]))
_add(_lk, 18, 13, _say("Nessa", "Nessa: The finals! I've been waiting for this.", _look=NESSA, condition=["gl_wy_finals"]))
_add(_lk, 14, 18, _say("Raihan", "Raihan: Leon's mine this year. ...After I beat you, obviously.", _look=RAIHAN,
                       condition=["gl_wy_finals"]))
_add(_lk, 14, 14, _both(_say("Bea", "Bea: ...Fight with everything you have. I will.", _look=BEA, condition=["gl_wy_finals"]),
                        _say("Allister", "Allister: ...Good luck. The mask says hello.", _look=ALLISTER,
                             condition=["gl_wy_finals"])))
_wr["pitch"] = _room("WYNDON_PITCH", _WST)
_wp = _wr["pitch"]
_py = next(y for y in range(len(_wp["art"]) - 1, 0, -1) if _wp["art"][y][104] in OPEN)
_wp["art"][_py][104] = "v"
_wp["exits"]["v"] = "OUT:%d,%d" % _WST
# The Champion Cup's opening walk-out (G2 12-14, part 18): out of the locker room with the Gym Leaders onto the pitch,
# the stands roaring, Chairman Rose at the centre circle.
_wp["scenes"] = _wp.get("scenes") or []
_wp["scenes"].append(
    {"trigger": "enter", "condition": ["gl_wy_finals", "not:gl_wy_walkout"], "flag": "gl_wy_walkout",
     "cast": [{"you": [[104, 146], [104, 136], [104, 126]], "face": "u",
               "lines": ["(The stands roar as you walk out onto the pitch with the Gym Leaders.)"]},
              {"sheet": NESSA[6:], "from": [101, 150], "path": [[101, 127]], "concurrent": True, "stay": True,
               "lines": [], "face": "u"},
              {"sheet": RAIHAN[6:], "from": [107, 150], "path": [[107, 127]], "concurrent": True, "stay": True,
               "lines": [], "face": "u"},
              {"sheet": BEDE[6:], "from": [99, 150], "path": [[99, 128]], "concurrent": True, "stay": True,
               "lines": [], "face": "u"},
              _cast(ROSE[6:], (104, 110), ["Chairman Rose: Welcome, one and all, to the Champion Cup!",
                                           "Chairman Rose: Our Challengers and our Gym Leaders battle for one prize - the"
                                           " right to face the unbeatable Champion, Leon!"], to=[104, 121], stay=True),
              {"as": 2, "lines": ["Raihan: Hear that crowd? Don't let it get to you. ...Actually, do. Makes it more"
                                  " fun."]},
              {"as": 3, "lines": ["Bede: Try not to embarrass yourself in front of all these people."]}]})
# The end credits (G4 12-14, as Shield): the pitch after Leon, then the Maximizers - Hulbury's band, two Toxtricity, an
# Obstagoon and a Rillaboom - play the credits on the harbour (Hulbury's scene below), then home to Postwick. A save past
# Magnolia's Master Ball has had its post-game already: no credits then.
_wp["scenes"].append(
    {"trigger": {"zone": [96, 100, 112, 151]}, "condition": ["beat_galar_champion", "not:gl_credits_go", "not:gl_pg_master"],
     "flag": "gl_credits_go", "then": "event:galar_credits",
     "cast": [_cast(LEON[6:], (103, 104), ["Leon: Listen to them! That's all for you, Champion.",
                                           "Leon: Galar's got a new story now. Go on - take it all in."], stay=True)]})
_add(_wp, 103, 104, [
    _ev("Marnie", MARNIE, "galar_wy_marnie", ["has_dragon_badge", "not:defeated_marnie_semis"]),
    _ev("Hop", HOP, "galar_wy_hop", ["defeated_marnie_semis", "not:defeated_hop_semis"]),
    _ev("Leon", LEON, "galar_wy_after_semis", ["defeated_hop_semis", "not:gl_wy_dinner"]),
    _ev("Bede", BEDE, "galar_wy_bede", ["gl_wy_finals", "not:defeated_bede_finals"]),
    _ev("Nessa", NESSA, "galar_wy_nessa", ["defeated_bede_finals", "not:defeated_nessa_finals"]),
    _ev("Bea", BEA, "galar_wy_bea", ["defeated_nessa_finals", "not:defeated_allister_finals", SWORD]),   # (Sword's fourth: Bea)
    _ev("Allister", ALLISTER, "galar_wy_allister", ["defeated_nessa_finals", "not:defeated_allister_finals", SHIELD]),
    _ev("Raihan", RAIHAN, "galar_wy_raihan", ["defeated_allister_finals", "not:defeated_raihan_finals"]),
    _ev("Leon", LEON, "galar_wy_darkest", ["defeated_raihan_finals", "not:gl_wy_darkest"]),
    _ev("Leon", LEON, "galar_wy_leon", ["gl_wy_champ_day", "not:beat_galar_champion"]),
])
# Rose Tower: its plaza (Shield's a_1106, up the monorail), the lobby (Elijah), the lift with Hop (three Multi Battles),
# the top floor (Oleana; Rose and Leon).
_wr["plaza"] = _room("ROSE_TOWER_PLAZA", _WST, links=[("ROSE_TOWER", "rose_lobby")])
_pz = _wr["plaza"]
_add(_pz, 20, 30, _ev("Monorail staff", STAFF, "galar_wy_monorail_back"))
_add(_pz, 28, 13, _say("Marnie", "Marnie: Me and Piers'll keep watch down here. Go!", _look=MARNIE,
                       condition=["not:gl_rt_done"]))
_add(_pz, 32, 13, _say("Piers", "Piers: Nobody gets past us. Go on up.", _look=PIERS, condition=["not:gl_rt_done"]))
for _x, _y, _f, _g, _nm in ((34, 28, "gl_pz_tm93", {"TM096": 1}, "TM096 (Eerie Impulse)"),
                            (13, 3, "gl_pz_eseed", {"ELECTRIC_SEED": 1}, "an Electric Seed"),
                            (46, 3, "gl_pz_battery", {"CELL_BATTERY": 1}, "a Cell Battery")):
    _ball(_pz, _x, _y, _f, _g, _nm)
_pz["hidden"] = {"55,3": "PP_UP", "16,10": "NUGGET", "14,39": "RARE_CANDY"}
_wr["rose_lobby"] = _room("ROSE_TOWER", _WST, links=[("ROSE_TOWER_PLAZA", "plaza")])
_rl = _wr["rose_lobby"]
_add(_rl, 21, 3, [
    _ev("Macro Cosmos's Elijah", STAFF, "galar_rt_elijah", ["not:gl_rt_elijah"]),
    _ev("Lift", STAFF, "galar_rt_up", ["gl_rt_elijah"]),
])
_add(_rl, 28, 7, _say("Receptionist", "Receptionist: Macro Cosmos - building Galar's future! ...Do you have an appointment?",
                      _look=STAND_INS["tr0150_00_youngF"]))
_wr["rose_office"] = _room("ROSE_TOWER_2", _WST)
_ro = _wr["rose_office"]
for _i, (_x, _y, _a, _ta, _b, _tb, _lv) in enumerate(((16, 20, "Macro Cosmos's Jane", 878, "Macro Cosmos's Mateo", 437, 48),
                                                      (16, 14, "Macro Cosmos's Kevin", 600, "Macro Cosmos's Carla", 303, 48),
                                                      (16, 8, "Macro Cosmos's Adalyn", 208, "Macro Cosmos's Justin", 2038, 49))):
    _fl = "gl_rt_multi_%d" % (_i + 1)
    _add(_ro, _x, _y, [
        {"text": _a, "action": "EVENT", "_look": STAFF, "condition": (["gl_rt_multi_%d" % _i] if _i else []) + ["not:" + _fl],
         "event": {"lines": ["%s: Stop right there! You two aren't going any higher!" % _a.split("'s ")[1]], "flag": _fl,
                   "heal": True, "battle": {
                       "name": _a, "class": "MACRO_COSMOSS", "sprite": "gentleman.png", "team": [_ta], "levels": [_lv],
                       "rewards": {"balls": 2},
                       "battle_options": {"double": True, "partner": HOP_PARTNER, "second_trainer": {
                           "name": _b, "class": "MACRO_COSMOSS", "sprite": "gentleman.png", "team": [_tb], "levels": [_lv]}},
                       "dialogue": {"player_won": ["%s: The Chairman won't like this..." % _a.split("'s ")[1]]}}}},
        _say(_a, "%s: Go on, then. Up you go." % _a.split("'s ")[1], _look=STAFF, condition=[_fl]),
    ])
_add(_ro, 16, 3, [
    _ev("Lift", STAFF, "galar_rt_top", ["gl_rt_multi_3"]),
])
_add(_ro, 16, 25, _ev("Lift", STAFF, "galar_rt_down"))
_add(_ro, 18, 24, _say("Hop", "Hop: Up and up! Lee's at the top, I'm sure of it.", _look=HOP, condition=["not:gl_rt_done"]))
_wr["rose_top"] = _room("ROSE_TOWER_TOP", _WST)
_rtt = _wr["rose_top"]
_add(_rtt, 104, 90, [
    _ev("Oleana", OLEANA, "galar_rt_oleana", ["not:gl_rt_oleana"]),
    _say("Oleana", "Oleana: ...The Chairman is through there.", _look=OLEANA, condition=["gl_rt_oleana"]),
])
_add(_rtt, 105, 15, [
    _ev("Chairman Rose", ROSE, "galar_rt_rose", ["gl_rt_oleana", "not:gl_rt_done"]),
])
_add(_rtt, 104, 18, _say("Leon", "Leon: Chairman, just one more day. That's all I ask.", _look=LEON,
                         condition=["gl_rt_oleana", "not:gl_rt_done"]))
_add(_rtt, 104, 110, _ev("Lift", STAFF, "galar_rt_down"))
for _m, _x in ((_ro, 16), (_rtt, 104)):   # (the stairs down beside each lift: back to the lobby whatever the story)
    _y = next(y for y in range(len(_m["art"]) - 1, 0, -1) if _m["art"][y][_x] in OPEN)
    _m["art"][_y][_x] = "^"
    _m["exits"]["^"] = "ROOM:rose_lobby"
# Wyndon itself: Piers outside the hotel; Macro Cosmos's Eric, three times round the city; the townsfolk.
_HOTEL = _wdoors["WYNDON_HOUSE_1"]
_add(WY, _HOTEL[0] + 3, _HOTEL[1] + 3, [
    _ev("Piers", PIERS, "galar_wy_oleana", ["gl_wy_dinner", "not:gl_wy_oleana"]),
    _say("Piers", "Piers: Find the staffer in the odd sunglasses. He's got the key.", _look=PIERS,
         condition=["gl_wy_oleana", "not:gl_wy_key"]),
])
for _i, (_x, _y) in enumerate(((73, 73), (58, 84), (49, 82))):
    _add(WY, _x, _y, _ev("Macro Cosmos's Eric", STAFF, {"world": "galar_story", "cheer_battle": "galar_wy_eric_%d" % (_i + 1)},
                         (["gl_wy_eric_%d" % _i] if _i else ["gl_wy_oleana"]) + ["not:gl_wy_eric_%d" % (_i + 1)],
                         _from_event="galar_wy_eric_%d" % (_i + 1)))   # (Team Yell's cheer after the first turn: G2 12-14)
_add(WY, 74, 74, _say("Team Yell Grunt", "Grunt: That staffer's been acting funny all day. Odd sunglasses an' all!",
                      _look=YELL, condition=["gl_wy_oleana", "not:gl_wy_key"]))
_WY_CHAT = {"tr0148_00_childrenF": ["Wyndon Stadium's the biggest in Galar!", "I want Leon's autograph!"],
            "tr0150_00_youngF": ["Rose Tower's where Macro Cosmos has its offices.", "The Champion Cup sells out every year."],
            "tr0146_00_infantF": ["Big city! Big stadium!", "I saw a Corviknight taxi land!"],
            "tr0147_00_childrenM": ["The final's on telly tonight. I'm staying up!", "Leon's Charizard is the best!"],
            "tr0152_00_middleF": ["Wyndon's lovely this time of year. Busy, mind.", "The shops here sell everything."],
            "tr0145_00_infantM": ["Champion! Champion!", "Which way's the stadium?"],
            "tr0149_00_youngM": ["The monorail goes up to Rose Tower. Staff only, though.", "I came all the way from Motostoke!"],
            "tr0151_00_middleM": ["The Chairman built half this city.", "Wyndon's the end of the line. Literally!"],
            "tr0153_00_oldM": ["In my day the final was in a field!", "Rose Tower's a bit much, if you ask me."],
            "tr0155_00_muscle": ["Running round Wyndon's my morning warm-up!"]}
_used = {}
for _p in GEO["WYNDON"]["people"]:
    if _p.get("who") or _p["look"] not in _WY_CHAT or [s for s in _p.get("stages", []) if s["x"] >= 0]:
        continue
    _n = _used.get(_p["look"], 0)
    _used[_p["look"]] = _n + 1
    if _n >= 3:
        continue
    _add(WY, _p["x"], _p["y"], _say("Townsperson", _WY_CHAT[_p["look"]][_n % len(_WY_CHAT[_p["look"]])],
                                    _look=STAND_INS[_p["look"]], no_tag=True))
for _x, _y, _f, _g, _nm in ((93, 73, "gl_wy_balloon", {"AIR_BALLOON": 1}, "an Air Balloon"),
                            (33, 15, "gl_wy_grassy", {"GRASSY_SEED": 1}, "a Grassy Seed")):
    _ball(WY, _x, _y, _f, _g, _nm)
WY["hidden"] = {"50,40": "MAX_REVIVE", "78,39": "BIG_NUGGET", "5,25": "BLACK_SLUDGE", "104,70": "NUGGET",
                "41,84": "RARE_CANDY", "88,75": "BALM_MUSHROOM", "123,17": "X_SP_ATK", "104,16": "X_SPEED"}
WY["labels"] = {"stadium": "WYNDON STADIUM"}
_warp(R10, "ROUTE_10", "k", WY, "WYNDON", "j")


# ======================================================================================================== Batch 9 (12-06)
# The post-game (Bulbapedia's walkthrough parts 21-25; Shield as told here, Sword's changes below): home - Magnolia's Master Ball, Leon's Charmander in his room;
# the Weald's altar - Hop's battle, Sonia (a Professor now), Shielbert takes on you; Sonia's lab and her Power Spot
# Detector; the Dynamax Pokemon running wild at Turffield, then Hulbury and Motostoke; the lab - a Multi Battle with Hop
# against the brothers, the assistant steals the Wishing Stars; Stow-on-Side (Allister), Ballonlea (Bede battles you),
# Circhester (Melony), Hammerlocke (Raihan); Sonia's Yamper opens the Energy Plant's lift - Shielbert, then the roof:
# Zacian maddened, then Zamazenta crowned (the catch); Piers takes the brothers; Hop's last battle at the altar (he caught
# Zacian), Hop becomes Sonia's assistant. After it: the Battle Tower (Rose Tower's lobby becomes it - walk_town's room
# "becomes"; Leon at the end of each streak, frontier.py "gtower" / "gtower2"; the shop "swsh_tower"; Type: Null),
# Hulbury's three deliveries for the Captain's Table (Exp. Candy L, Nuggets, Big Nuggets, the Lucky Egg), Marnie's
# exhibition match in Spikemuth.
# Sword (galar_sword_research.md): you fight Sordward at the altar and the Energy Plant (Shielbert takes Hop), Bea's Dynamax
# Conkeldurr at Stow-on-Side, Gordie's Gigalith at Circhester, Zamazenta maddened on the roof and Zacian crowned (the catch),
# Hop's Zamazenta. Flags by role, the same on both: gl_pg_brother1 / 2, gl_pg_mad, gl_pg_crowned.
# Built since: League Cards and the Champion Cup rematches (12-07, src/world/galar_cup.py), Ball Guy's prizes.
# Still to do (ROADMAP_GALAR.md "Canon gaps"): the stadium battles' three partners (G14: one-on-one here), the tower's
# rental teams and ranks, Marnie's daily rematch, the Maximizers' credits (G4).
SHIELBERT, SORDWARD = "sheet:gl_shielbert.png", "sheet:gl_sordward.png"   # (Jordan's Gemini sheets 12-08)
ASSISTANT = STAND_INS["tr0150_00_youngF"]
PG = "beat_galar_champion"
_mid = lambda m: (len(m["art"][0]) // 2, len(m["art"]) // 2)

# Home: Magnolia by the door; Leon's room upstairs at Hop's.
_add(PW, HOME_DOOR[0] + 2, HOME_DOOR[1] + 1, _ev("Professor Magnolia", MAGNOLIA, "galar_pg_master", [PG, "not:gl_pg_master"]))
_add(PW["rooms"]["hop_2f"], 10, 4, _ev("Poke Ball", BALL, "galar_pg_charmander", [PG, "not:gl_pg_charmander"], no_tag=True))

# The Weald's altar: Hop, Sonia and the brothers; later Hop and Zacian.
_add(_sh, 4, 11, [
    _ev("Hop", HOP, "galar_pg_hop1", [PG, "not:gl_pg_hop1"]),
    *_both(_ev("Hop", HOP, "galar_pg_hop_final_sw", ["gl_pg_piers", "not:gl_pg_hop_final"]),
           _ev("Hop", HOP, "galar_pg_hop_final", ["gl_pg_piers", "not:gl_pg_hop_final"])),
    _say("Hop", "Hop: Professor Hop... it's got a ring to it, hasn't it?", _look=HOP, condition=["gl_pg_hop_final"]),
])
_add(_sh, 6, 11, _both(_ev("Sonia", SONIA, "galar_pg_brother1_sw", ["gl_pg_hop1", "not:gl_pg_brother1"]),
                       _ev("Sonia", SONIA, "galar_pg_shielbert_1", ["gl_pg_hop1", "not:gl_pg_brother1"])))

# Sonia's lab: the Power Spot Detector; the brothers come for the Wishing Stars.
_lb = WH["rooms"]["lab"]
_add(_lb, 14, 12, [
    _ev("Professor Sonia", SONIA, "galar_pg_lab1", ["gl_pg_brother1", "not:gl_pg_lab1"]),
    _ev("Professor Sonia", SONIA, "galar_pg_lab2", ["gl_pg_hulbury", "gl_pg_motostoke", "not:gl_pg_lab2"]),
    _say("Professor Sonia", "Sonia: The detector's going wild - Turffield first, then Hulbury and Motostoke!", _look=SONIA,
         condition=["gl_pg_lab1", "not:gl_pg_lab2", {"any": ["not:gl_pg_hulbury", "not:gl_pg_motostoke"]}]),
    _say("Professor Sonia", "Sonia: Stow-on-Side, Ballonlea, Circhester, Hammerlocke - every stadium with a Power Spot!",
         _look=SONIA, condition=["gl_pg_lab2", "not:gl_pg_plant"]),
])
_add(_lb, 16, 12, _say("Assistant", "Assistant: Professor Sonia's so busy! I'm glad to help... any way I can.", _look=ASSISTANT,
                       condition=["gl_pg_lab1", "not:gl_pg_lab2"]))

# The stadiums' Dynamax Pokemon (one on one here), each with its Leader in the stadium; Bede wants a battle instead.
for _m, _who, _look, _key, _cond in (
        (TF["rooms"]["stadium"], "Milo", MILO, "galar_pg_turffield", ["gl_pg_lab1"]),
        (HU["rooms"]["stadium"], "Nessa", NESSA, "galar_pg_hulbury", ["gl_pg_turffield"]),
        (MO["rooms"]["stadium"], "Kabu", KABU, "galar_pg_motostoke", ["gl_pg_turffield"]),
        (ST["rooms"]["gym_front"], "Allister", ALLISTER, "galar_pg_stow", ["gl_pg_lab2"]),
        (ST["rooms"]["gym_front_sw"], "Bea", BEA, "galar_pg_stow_sw", ["gl_pg_lab2"]),
        (BL["rooms"]["stadium"], "Bede", BEDE, "galar_pg_bede", ["gl_pg_lab2"]),
        (CI["rooms"]["gym_front"], "Melony", MELONY, "galar_pg_circhester", ["gl_pg_lab2"]),
        (CI["rooms"]["gym_front_sw"], "Gordie", GORDIE, "galar_pg_circhester_sw", ["gl_pg_lab2"]),
        (HL["rooms"]["stadium"], "Raihan", RAIHAN, "galar_pg_hammerlocke", ["gl_pg_lab2"])):
    _fl = _se.EVENTS[_key].get("flag") or _se.EVENTS[_key]["boss"]["flag"]
    _x, _y = _mid(_m)
    _add(_m, _x, _y + 2, [_ev(_who, _look, _key, _cond + ["not:" + _fl]),
                          _say(_who, "%s: Thank you, Champion. The pitch is ours again." % _who, _look=_look,
                               condition=[_fl, "not:gl_pg_hop_final"])])
_PG4 = ["gl_pg_stow", "gl_pg_ballonlea", "gl_pg_circhester", "gl_pg_hammerlocke"]
_add(HL["rooms"]["stadium"], 7, 8, [
    _say("Professor Sonia", "Sonia: The lift to the Energy Plant's sealed tight. Calm the other stadiums first!", _look=SONIA,
         condition=["gl_pg_lab2", {"any": ["not:" + f for f in _PG4]}]),
    _ev("Professor Sonia", SONIA, "galar_pg_plant", _PG4 + ["not:gl_pg_plant"]),
])

# The Energy Plant: Shielbert; the roof: Zacian, then Zamazenta; Piers.
for _o in _ep["people"]:   # (the Chairman's at the police now)
    for _c in ([_o] if isinstance(_o, dict) else _o):
        if isinstance(_c, dict) and _c.get("text") == "Chairman Rose" and "gl_eternatus" in (_c.get("condition") or []):
            _c["condition"] = ["gl_eternatus", "not:" + PG]
_add(_ep, 9, 12, _both(_ev("Sordward", SORDWARD, "galar_pg_brother2_sw", ["gl_pg_plant", "not:gl_pg_brother2"]),
                       _ev("Shielbert", SHIELBERT, "galar_pg_shielbert_2", ["gl_pg_plant", "not:gl_pg_brother2"])))
_add(_ep, 11, 23, _ev("Lift", STAFF, "galar_pg_roof", ["gl_pg_brother2", "not:gl_pg_piers"]))
_add(_su, 15, 12, [
    *_both(_ev("Zamazenta", "mon:889", "galar_pg_mad_sw", ["gl_pg_brother2", "not:gl_pg_mad"]),
           _ev("Zacian", "mon:888", "galar_pg_zacian", ["gl_pg_brother2", "not:gl_pg_mad"])),
    *_both(_ev("Zacian", "mon:888", "galar_pg_crowned_sw", ["gl_pg_mad", {"any": ["not:gl_pg_crowned", "legend_back:gl_pg_crowned"]}]),
           _ev("Zamazenta", "mon:889", "galar_pg_zamazenta", ["gl_pg_mad", {"any": ["not:gl_pg_crowned", "legend_back:gl_pg_crowned"]}])),
])
_add(_su, 18, 16, _both(_say("Shielbert", "Shielbert: The Galar particles will drive it wild! Watch the 'hero' fall!",
                            _look=SHIELBERT, condition=["gl_pg_brother2", "not:gl_pg_mad"]),
                       _say("Sordward", "Sordward: The Galar particles will drive it wild! Watch the 'hero' fall!",
                            _look=SORDWARD, condition=["gl_pg_brother2", "not:gl_pg_mad"])))
_add(_su, 12, 18, _ev("Piers", PIERS, "galar_pg_piers", ["gl_pg_crowned", "not:gl_pg_piers"]))

# Spikemuth: Marnie outside the Center, its Gym Leader now.
_scx, _scy = _door_of("SPIKEMUTH", "SPIKEMUTH_CENTER")
_add(SP, _scx + 2, _scy + 1, [
    _ev("Marnie", MARNIE, "galar_pg_marnie", ["gl_pg_hop_final", "not:gl_pg_marnie"]),
    _say("Marnie", "Marnie: Spikemuth's Gym is mine now. Come back an' spar any time.", _look=MARNIE,
         condition=["gl_pg_marnie"]),
])

# Hulbury: the Captain's Table's deliveries (the driver's off sick).
_chef = [{"text": "Chef", "action": "EVENT", "_look": STAND_INS["tr0035_00_waiter"], "condition": c, "event": e} for c, e in (
    (["gl_pg_hop_final", "not:gl_hb_d1"],
     {"lines": ["Chef: Champion! My delivery driver's off sick - could you take an order out for me?",
                "Chef: I didn't get the address... just a clickety-clack down the phone. Like the trains!"], "flag": "gl_hb_d1"}),
    (["gl_hb_d1_done", "not:gl_hb_d2"],
     {"lines": ["Chef: Delivered! Here - five Nuggets for your trouble.", "Chef: Next one... I heard a cry. Sounded like a"
                " swirl! Someone with a Swirlix?"], "gift_item": {"NUGGET": 5}, "flag": "gl_hb_d2"}),
    (["gl_hb_d2_done", "not:gl_hb_d3"],
     {"lines": ["Chef: Two Big Nuggets, as promised!", "Chef: Last one goes to... a green roof? There's no green roof in"
                " Hulbury! Maybe the market?"], "gift_item": {"BIG_NUGGET": 2}, "flag": "gl_hb_d3"}),
    (["gl_hb_d3_done", "not:gl_hb_lucky"],
     {"lines": ["Chef: You're a natural! Have this - a Lucky Egg. Your Pokemon will learn faster!"],
      "gift_item": {"LUCKY_EGG": 1}, "flag": "gl_hb_lucky"}))]
for _i, _o in enumerate(_hr["restaurant"]["people"]):
    if isinstance(_o, dict) and _o.get("text") == "Chef":
        _hr["restaurant"]["people"][_i] = _chef + [dict(_o, condition=[   # (his usual line only while no order waits:
            {"any": ["not:" + c[0], c[1]]} for c in (("gl_pg_hop_final", "gl_hb_d1"), ("gl_hb_d1_done", "gl_hb_d2"),   # two at
                                                     ("gl_hb_d2_done", "gl_hb_d3"), ("gl_hb_d3_done", "gl_hb_lucky"))])]   # once: a pick menu)
for _room_name, _fl, _who, _look, _line, _gift in (
        ("house_7", "gl_hb_d1", "Woman", STAND_INS["tr0152_00_middleF"],
         "Oh, my seafood order! The trains are so loud here I never hear the door. Take this - an Exp. Candy L!",
         {"EXP_CANDY_L": 1}),
        ("house_4", "gl_hb_d2", "Gentleman", "sheet:kx_gentleman.png",
         "Ah, dinner! Swirlix and I have been waiting. Splendid service.", None)):
    _hm = _hr[_room_name]
    _ev_d = {"lines": ["%s: %s" % (_who, _line)], "flag": _fl + "_done"}
    if _gift:
        _ev_d["gift_item"] = _gift
    _add(_hm, *_mid(_hm), {"text": _who, "action": "EVENT", "_look": _look, "condition": [_fl, "not:" + _fl + "_done"],
                           "event": _ev_d})
_add(HU, 28, 38, {"text": "Stall keeper", "action": "EVENT", "_look": STAND_INS["tr0151_00_middleM"],
                  "condition": ["gl_hb_d3", "not:gl_hb_d3_done"],
                  "event": {"lines": ["Stall keeper: My lunch! Green roof - that's my stall's awning, see? Ha!"],
                            "flag": "gl_hb_d3_done"}})

# The Battle Tower (Rose Tower's lobby, remade by Leon once the post-game's done): the desks, the shop, Type: Null.
_wr["battle_tower"] = _room("BATTLE_TOWER", _WST, links=[("ROSE_TOWER_PLAZA", "plaza")])
_bt = _wr["battle_tower"]
_wr["rose_lobby"]["becomes"] = {"room": "battle_tower", "condition": ["gl_pg_hop_final"]}
_wr["plaza"]["arrive_as"] = {"ROOM:battle_tower": "ROOM:rose_lobby"}
# G4 12-14: Sword / Shield's own tower - ranks and tiers, Leon before each new tier, rank-up prizes, the rental teams
# (src/world/galar_tower.py); the two BP counters (Mints on the left, battle items on the right, Bulbapedia's lists).
_add(_bt, 16, 5, {"text": "Receptionist: singles", "action": "EVENT", "_look": STAFF,
                  "event": {"world": "galar_tower", "desk": "singles"}})
_add(_bt, 12, 8, {"text": "Receptionist: doubles", "action": "EVENT", "_look": STAFF,
                  "event": {"world": "galar_tower", "desk": "doubles"}})
_add(_bt, 30, 8, {"text": "Battle Tower: items", "action": "BP_SHOP", "shop": "swsh_tower", "_look": STAFF})
_add(_bt, 11, 10, {"text": "Battle Tower: Mints", "action": "BP_SHOP", "shop": "swsh_tower_mints", "_look": STAFF})
_add(_bt, 13, 7, [
    _ev("Staff", STAFF, "galar_pg_type_null", ["not:gl_bt_type_null"]),
    _say("Staff", "Staff: Look after that Type: Null. It's been waiting a long time for a trainer.", _look=STAFF,
         condition=["gl_bt_type_null"]),
])
_add(_bt, 29, 7, {"text": "Rental desk", "action": "EVENT", "_look": STAFF, "event": {"world": "galar_tower", "rental": True}})
for _x, _y, _look, _line in ((26, 19, "tr0153_00_oldM", "Leon runs the tower now. Win enough in a row and he battles you himself!"),
                             (28, 19, "tr0152_00_middleF", "Every win earns Battle Points. Mints on the left counter, battle items on the right."),
                             (13, 19, "tr0148_00_childrenF", "This used to be Rose Tower! Now it's all battles, all day.")):
    _add(_bt, _x, _y, _say("Visitor", _line, _look=STAND_INS[_look], no_tag=True))

# ================================================================================================================ joins
_link("POSTWICK", PW, "ROUTE_1", R1)
_link("ROUTE_1", R1, "WEDGEHURST", WH)
_link("WEDGEHURST", WH, "ROUTE_2", R2)
_link("ROUTE_2_LAKESIDE", LK, "ROUTE_2", R2, chars=("h", "j"))
# Route 2 opens once Sonia's given you the Pokedex (Bulbapedia, part 2).
WH["barred"] = [{"tiles": [[x, y] for y, r in enumerate(WH["art"]) for x, c in enumerate(r) if c == ">"],
                 "look": "unseen", "until": {"condition": ["gl_pokedex"]},
                 "lines": ["(Route 2 lies ahead. Leon said to meet him at the research lab first.)"]}]
_link("ROUTE_3", R3, "MOTOSTOKE", MO)
_link("ROUTE_4", R4, "TURFFIELD", TF)
_link("TURFFIELD", TF, "ROUTE_5", R5)
_link("WILD_AREA_SOUTH", WA, "WILD_AREA_NORTH", WN)
# Route 3 opens once the ceremony's over and Hop's had his battle (Bulbapedia, part 4).
MO["barred"] = [{"tiles": [[x, y] for y, r in enumerate(MO["art"]) for x, c in enumerate(r) if c == "<"],
                 "look": "unseen", "until": {"condition": ["gl_hop_battle_3"]},
                 "lines": ["(Route 3 lies ahead. The Gym Challenge hasn't started yet.)"]}]
# Motostoke's east road (the Outskirts) opens once you've come through Galar Mine No. 2 (Bulbapedia, part 8).
MO["barred"].append({"tiles": [[x, y] for y, r in enumerate(MO["art"]) for x, c in enumerate(r) if c == ">"],
                     "look": "unseen", "until": {"condition": ["gl_m2_kabu"]},
                     "lines": ["(The road east is closed for works. Galar Mine No. 2 comes out this way, they say.)"]})
_link("STOW_ON_SIDE", ST, "ROUTE_6", R6)
# Stow-on-Side's east gate to Glimwood Tangle, and the Tangle's north end to Ballonlea (warps both ways in the file); the
# Tangle opens once the mural scene's over (Bulbapedia, part 11).
for _a, _ak, _ach, _b, _bk, _bch in ((ST, "STOW_ON_SIDE", "t", TG, "GLIMWOOD_TANGLE", "s"),
                                     (TG, "GLIMWOOD_TANGLE", "b", BL, "BALLONLEA", "t")):
    _ax, _ay = _door_of(_ak, _bk)
    _bx, _by = _door_of(_bk, _ak)
    _a["art"][_ay][_ax], _b["art"][_by][_bx] = _ach, _bch
    _a["exits"][_ach], _b["exits"][_bch] = _bk, _ak
    _a["edge_to"]["%d,%d" % (_ax, _ay)] = [_bx, _by]
    _b["edge_to"]["%d,%d" % (_bx, _by)] = [_ax, _ay]
ST["barred"] = [{"tiles": [list(_door_of("STOW_ON_SIDE", "GLIMWOOD_TANGLE"))], "look": "unseen",
                 "until": {"condition": ["saw_stow_murals"]},
                 "lines": ["(League staff: Glimwood Tangle is for Challengers with Stow-on-Side's badge. Mind the mushrooms!)"]}]
_link("CIRCHESTER", CI, "STEAMDRIFT_WAY", SW)
# Route 9 (south over the bridge) opens once Hop's had his battle at the Hero's Bath (Bulbapedia, part 13).
CI["barred"] = [{"tiles": [[x, len(CI["art"]) - 1] for x in range(30, 40) if CI["art"][-1][x] == "v"], "look": "unseen",
                 "until": {"condition": ["defeated_hop_circhester"]},
                 "lines": ["(League staff: Route 9's for Challengers with Circhester's badge. The Gym is up the hill!)"]}]
_link("CIRCHESTER_BAY", BY, "OUTER_SPIKEMUTH", OS)
# Route 5 opens with the Grass Badge (Bulbapedia, part 6).
TF["barred"] = [{"tiles": [[x, y] for y, r in enumerate(TF["art"]) for x, c in enumerate(r) if c == ">"],
                 "look": "unseen", "until": {"condition": ["has_grass_badge"]},
                 "lines": ["(Route 5 lies ahead. Milo's Grass Badge first!)"]}]
# The bridge over North Lake Miloch opens to Challengers with three badges (Bulbapedia, part 9).
WA["barred"] = [{"tiles": [[x, y] for y, r in enumerate(WA["art"]) for x, c in enumerate(r) if c == "^"],
                 "look": "unseen", "until": {"condition": ["has_fire_badge"]},
                 "lines": ["(League staff: The north of the Wild Area is open to Challengers with three badges.)"]}]

# The stadiums' own names over their doors (walk_town's LABELS calls every "stadium" Pummelo Stadium, the Orange Islands').
for _m, _nm in ((MO, "MOTOSTOKE STADIUM"), (TF, "TURFFIELD STADIUM"), (HU, "HULBURY STADIUM"), (HL, "HAMMERLOCKE STADIUM"),
                 (BL, "BALLONLEA STADIUM")):
    _m["labels"] = {"stadium": _nm}
MO["labels"]["gym"] = "MOTOSTOKE GYM"
ST["labels"] = {"gym": "STOW-ON-SIDE STADIUM"}
# Batch 10 (12-07): the Isle of Armor - its own file, run here so it shares these helpers.
exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "galar_isle.py"), encoding="utf-8").read(),
             "galar_isle.py", "exec"))
# Batch 11 (12-07): the Crown Tundra - its own file too.
exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "galar_tundra.py"), encoding="utf-8").read(),
             "galar_tundra.py", "exec"))
# 12-08: the people Shield's v1.3.2 update added (Wedgehurst Station, the lab, Wyndon Stadium, the Battle Tower).
exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "galar_update.py"), encoding="utf-8").read(),
             "galar_update.py", "exec"))
# 12-07: the Centers' second clerks, BP exchange and townsfolk from Shield's file - its own file too.
exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "galar_centers.py"), encoding="utf-8").read(),
             "galar_centers.py", "exec"))
exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "galar_watts.py"), encoding="utf-8").read(),
             "galar_watts.py", "exec"))   # (the Watt Traders: G11 12-15)
exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "galar_camp.py"), encoding="utf-8").read(),
             "galar_camp.py", "exec"))   # (the Ingredients Sellers, the Camping King, the Dojo fridge: G15 12-15)
exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "galar_camps.py"), encoding="utf-8").read(),
             "galar_camps.py", "exec"))   # (other Trainers' camps: G16 12-15)
exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "galar_card.py"), encoding="utf-8").read(),
             "galar_card.py", "exec"))   # (the fitting rooms, Ballonlea's TM Acrobatics: G9 12-15)
MAPS = {"POSTWICK": PW, "GALAR_ROUTE_1": R1, "WEDGEHURST": WH, "GALAR_ROUTE_2": R2, "GALAR_ROUTE_2_LAKESIDE": LK,
        "SLUMBERING_WEALD": WD, "WILD_AREA": WA, "MOTOSTOKE": MO, "GALAR_ROUTE_3": R3, "GALAR_MINE": GM,
        "GALAR_ROUTE_4": R4, "TURFFIELD": TF, "GALAR_ROUTE_5": R5, "HULBURY": HU,
        "GALAR_MINE_NO_2": M2, "MOTOSTOKE_OUTSKIRTS": MOO, "WILD_AREA_NORTH": WN, "HAMMERLOCKE": HL,
        "GALAR_ROUTE_6": R6, "STOW_ON_SIDE": ST, "GLIMWOOD_TANGLE": TG, "BALLONLEA": BL,
        "GALAR_ROUTE_7": R7, "GALAR_ROUTE_8": R8, "STEAMDRIFT_WAY": SW, "CIRCHESTER": CI, "GALAR_ROUTE_9": BY,
        "OUTER_SPIKEMUTH": OS, "SPIKEMUTH": SP, "GALAR_ROUTE_9_TUNNEL": TU,
        "GALAR_ROUTE_10": R10, "WYNDON": WY, "ISLE_OF_ARMOR": IS, "ISLE_OF_ARMOR_NORTH": IN,
        "ISLE_SEA_WEST": ISW, "ISLE_SEA_NORTH": ISN, "ISLE_SEA_SOUTHWEST": ISSW, "ISLE_SEA_SOUTH": ISS,
        "ISLE_SEA_SOUTHEAST": ISSE,
        "CROWN_TUNDRA": CTN, "CROWN_TUNDRA_SOUTH": CTS, "CROWN_TUNDRA_EAST": CTE}
# Into each Gym, a flag (12-07, the playthrough): gl_signed_<TOWN> set as you first walk in, however you came (the desk's
# Receptionist, the Gym Trainer at the front) - the Journal's "Sign up" step done, so inside the marker leads on, not out.
for _town in ("TURFFIELD", "HULBURY", "MOTOSTOKE", "STOW_ON_SIDE", "BALLONLEA", "CIRCHESTER", "SPIKEMUTH", "HAMMERLOCKE"):
    for _gn in ("gym", "gym_sw"):   # (Stow-on-Side's and Circhester's Sword halls too)
        _gr = (MAPS[_town].get("rooms") or {}).get(_gn)
        if _gr is not None:
            _gr.setdefault("scenes", []).insert(0, {"trigger": "enter", "flag": "gl_signed_" + _town, "cast": []})
    for _pn in ("gym_pitch", "gym_pitch_sw"):   # (12-08: clearing a Gym mission rides you onto the pitch - a ride sets no flag,
        _pr = (MAPS[_town].get("rooms") or {}).get(_pn)   #  so the arrival marks one for the mission's last step)
        if _pr is not None:
            _pr.setdefault("scenes", []).append({"trigger": "enter", "flag": "gl_pitch_" + _town, "cast": []})
# Wyndon Stadium the same: the desk -> the locker room -> the pitch, a flag for each trip in (the semifinals, the finals,
# Champion day), the Journal's steps by them; and Rose Tower's rides up.
for _rn, _cond, _fl in (("locker", ["not:defeated_marnie_semis"], "gl_wy_locker_semis"),
                        ("pitch", ["not:defeated_marnie_semis"], "gl_wy_pitch_semis"),
                        ("pitch", ["gl_wy_finals", "not:defeated_bede_finals"], "gl_wy_pitch_finals"),
                        ("pitch", ["gl_wy_champ_day"], "gl_wy_pitch_final"),
                        ("plaza", ["not:gl_rt_done"], "gl_rt_plaza_in"),   # (Rose Tower: the monorail, the lobby's lift,
                        ("rose_office", ["not:gl_rt_done"], "gl_rt_office_in"),   #  the office's lift - each a ride the
                        ("rose_top", ["not:gl_rt_done"], "gl_rt_top_in")):   #  Journal's next step waits on)
    WY["rooms"][_rn].setdefault("scenes", []).append({"trigger": "enter", "condition": _cond, "flag": _fl, "cast": []})
# (12-08, the playthrough's last marker gaps: the Energy Plant's roof is a ride on Rose's lift; Steamdrift Way's
#  east entrance (Circhester's east way out) is the half that reaches Team Yell and Route 9 - its west half only joins
#  Route 8. Each arrival marks a flag the Journal's step waits on.)
HL["rooms"]["summit"].setdefault("scenes", []).append({"trigger": "enter", "condition": ["not:gl_eternatus"],
                                                      "flag": "gl_ep_summit_in", "cast": []})
SW.setdefault("scenes", []).append({"trigger": {"zone": [33, 0, 38, 4]}, "condition": ["not:gl_sd_east"],
                                    "flag": "gl_sd_east", "cast": []})
# Hidden items (12-07, galar_canon): Shield's own on every map - galar_hidden.json (kanto_handoff/galar_rom_tools
# swcanon.py hidden: each the likeliest of its table, at the file's tile; two on one tile, the second beside it). A
# hand-placed one is kept only where the file has nothing like it within a tile (Wedgehurst's second Revive).
# Left out: HIDDEN_LEFT_OUT (not in the game yet; the Absorb Bulb is in since G1 12-14).
HIDDEN_LEFT_OUT = set()
_CANON_HIDDEN = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "galar_hidden.json"), encoding="utf-8"))
_PLACE = {v: k for k, v in KEYS.items()}
_PLACE.update({"ISLE_OF_ARMOR": "ISLE_OF_ARMOR_SOUTH", "CROWN_TUNDRA": "CROWN_TUNDRA_NORTH"})


def _canon_hidden(key, m):
    rows = _CANON_HIDDEN.get(_PLACE.get(key, key)) or []
    if not rows:
        return
    h = {}
    for x, y, it in rows:
        if it in HIDDEN_LEFT_OUT:
            continue
        for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
            if f"{x + dx},{y + dy}" not in h:
                h[f"{x + dx},{y + dy}"] = it
                break
    for xy, it in (m.get("hidden") or {}).items():
        x, y = map(int, xy.split(","))
        if xy not in h and not any(abs(x - a) + abs(y - b) <= 1 and i2 == it for a, b, i2 in rows):
            h[xy] = it
    m["hidden"] = h


for _k, _m in MAPS.items():
    _canon_hidden(_k, _m)
# (G6 12-14: Route 6's fossil spot holds one per version - the file lists Dino then Fish on the one tile, placed side by
#  side above; Bulbapedia: Sword's Fossilized Dino, Shield's Fossilized Fish. Each only in its own game.)
assert ST["hidden"].get("44,74") == "FOSSILIZED_DINO" and ST["hidden"].get("45,74") == "FOSSILIZED_FISH"
ST["hidden_when"] = {"44,74": [SWORD], "45,74": [SHIELD]}


# Trainer class portraits (12-07, Jordan: 2D Gen 8 sprites): every trainer of a class gets its class's picture, Showdown's
# (galar_looks.py: which; dev/builders/galar_portraits.py fetches them). A borrowed woman's picture keeps the trainer a woman;
# Avery, Klara, Allister and Melony get their own; Gym Trainers keep their Gyms' older-game picks (no Gen 8 sprite).
import importlib.util as _ilu   # noqa: E402 (galar_looks.py beside this file, however this one's loaded)
_spec = _ilu.spec_from_file_location("galar_looks", os.path.join(os.path.dirname(os.path.abspath(__file__)), "galar_looks.py"))
_looks = _ilu.module_from_spec(_spec)
_spec.loader.exec_module(_looks)


def _class_portraits(o, area, room=""):
    if isinstance(o, dict):
        cls, spr = o.get("class"), o.get("sprite")
        if isinstance(cls, str) and isinstance(spr, str) and ("team" in o or "levels" in o):
            first = str(o.get("name") or "").split(" and ")[-1].split()[-1:] or [""]
            woman = first[0] in _looks.WOMEN_NAMES or (first[0] not in _looks.MEN_NAMES and spr in _looks.WOMEN)
            if first[0] in _looks.NAMED:
                o["sprite"] = _looks.picture(_looks.NAMED[first[0]])
            elif cls == "TEAM_YELL" or (cls in _looks.CLASSES and spr not in ("{rival_character}",)):
                if cls == "HIKER" and str(o.get("name", "")).startswith("Worker"):
                    cls = "WORKER"
                o["sprite"] = _looks.picture(_looks.CLASSES[cls][woman])
        for k, v in o.items():
            if k == "rooms" and isinstance(v, dict):
                for rn, r in v.items():
                    _class_portraits(r, area, rn)
            else:
                _class_portraits(v, area, room)
    elif isinstance(o, list):
        for v in o:
            _class_portraits(v, area, room)


for _k, _m in MAPS.items():
    _class_portraits(_m, _k)
# The townsfolk named by their class, still on a Kalos stand-in: Jordan's Sword / Shield class sheets (12-07,
# dev/builders/galar_people.py), or an older game's class where he has none (the police).
_BY_TEXT = (("Gentleman", "gl_gentleman"), ("Madam", "gl_madame"), ("Police", "pt_policeman"), ("Breeder", None),
            ("Pokemon Breeder", None))


def _town_looks(o):
    if isinstance(o, dict):
        lk, txt = o.get("_look"), str(o.get("text") or "")
        if isinstance(lk, str) and lk.startswith("sheet:kx_"):
            for word, sheet in _BY_TEXT:
                if txt.startswith(word):
                    sheet = sheet or ("gl_breeder_f" if lk.endswith("_f.png") else "gl_breeder_m")
                    o["_look"] = "sheet:%s.png" % sheet
                    break
        for v in o.values():
            _town_looks(v)
    elif isinstance(o, list):
        for v in o:
            _town_looks(v)


for _m in MAPS.values():
    _town_looks(_m)


# 12-08 (Jordan, kanto_handoff/standin_sprites/README.md): a basic class with no Galar art (gl_ walking sheet, sd_ Gen 8
# portrait) takes Black 2's own class sprite, not a Kalos or older stand-in; Gemini only draws the named people. Walking
# sheets: kx_ look -> Black 2 overworld sheet (b2_c<n>), a man's / woman's sheet by the first name where it splits; a few
# by the person's words (Station staff, Chef, Cafe waiter...). Left as they are: the named (they wait for Gemini sheets),
# and the classes Black 2 has no overworld sheet for (roller-skater) or Galar keeps for one person.
_B2_NAMED = ("Ball Guy", "Mum", "Honey", "Hop's", "Cara Liss", "Peonia")   # (12-08: the Mayor, the TM seller and Andrea walk on Gen 4 sheets, pt_gentleman / pt_bfsw1 / pt_idol)
_B2_WALK = {"kx_blackbelt": "c46", "kx_battle_girl": "c47", "kx_woman_1": "c22", "kx_woman": "c26",
            "kx_preschooler_m": "c153", "kx_preschooler_f": "c154", "kx_gentleman": "c25", "kx_lady": "c29",
            "kx_man": "c24", "kx_man_1": "c19", "kx_schoolgirl": "c16", "kx_schoolboy": "c12", "kx_hiker": "c64",
            "kx_clerk": "c75", "kx_butler": "c42", "kx_fisher": "c63", "kx_nurse": "c51", "kx_worker_2": "c71",
            "kx_stylist": "c96", "kx_backpacker": ("c48", "c49"), "kx_ace_f": "c31", "kx_ace_m": ("c30", "c31"),
            "kx_hex_maniac": ("c183", "c184"), "kx_fairy_tale_girl": "c84", "kx_ranger_f": "c37", "kx_ranger_m": "c36",
            "kx_scientist_f": "c74", "kx_scientist_m": "c73", "kx_rising_star_m": "c132", "pt_workman": "c67",
            "kx_lass": "c15", "kx_beauty": "c17", "pt_policeman": "c72",
            "kx_swimmer_f": "c39", "kx_swimmer_m": "c38",
            "kx_artist_m": "c28"}   # (c28: Black 2's Artist - Unova 12-08; old men take c25)   # (Black 2's in-water Swimmers, as Kalos's sea Swimmers)
_B2_BY_TEXT = (("Station staff", "b2_c71"), ("Chef", "b2_c66"), ("Cafe waiter", "gl_cafemaster"), ("Worker", "b2_c67"),
               ("Receptionist", "b2_c42"), ("Butler", "b2_c42"), ("Doctor", "gl_doctor_m"), ("Raihan", "gl_raihan"))
_GYM_WOMEN = {"Leah", "Abigail", "Claire", "Chaka", "Elle", "Camilla", "Aria", "Lynn", "Heather", "Julia", "Lynne",
              "Annette", "Teresa", "Theodora", "Micah", "Liana", "Wendy", "Kiera", "Priscilla"}


def _b2_woman(txt):
    first = txt.replace("Gym Trainer", "").replace("Ace Trainer", "").strip().split(" ")[0] if txt else ""
    return first in _GYM_WOMEN or first in _looks.WOMEN_NAMES


def _b2_walk(sheet, txt):
    for word, to in _B2_BY_TEXT:
        if txt.startswith(word):
            return to
    to = _B2_WALK.get(sheet)
    if isinstance(to, tuple):
        to = to[1] if _b2_woman(txt) else to[0]
    return "b2_" + to if to else None


# Portraits: the same rule - Galar's own Gen 8 picture where one exists, else Black 2's class (gender by first name).
_B2_PIC = {"firebreather.png": ("b2_ace_trainer_m.png", "b2_ace_trainer_f.png"), "swimmer_f.png": "sd_swimmerf-gen8.png",
           "hex_maniac.png": ("b2_psychic_m.png", "b2_psychic_f.png"), "exdy_fairytalegirl.png": "b2_parasol_lady.png",
           "youngster.png": "sd_youngster-gen8.png", "acetrainer_f.png": "b2_ace_trainer_f.png",
           "acetrainer_m.png": ("b2_ace_trainer_m.png", "b2_ace_trainer_f.png"), "blackbelt.png": "sd_blackbelt-gen8.png",
           "battle_girl.png": "b2_battle_girl.png", "sd_battlegirl-gen6.png": "b2_battle_girl.png",
           "pt_skier_f.png": "b2_ace_trainer_f.png", "pt_skier_m.png": "b2_ace_trainer_m.png",
           "exdy_backpacker.png": "sd_backpackerf.png", "hiker.png": "sd_hiker-gen8.png", "lass.png": "sd_lass-gen8.png",
           "roughneck.png": "b2_roughneck.png"}
_B2_PIC_BY_NAME = {"Chairman Rose": "rose.png", "Oleana": "oleana.png"}


def _b2_pass(o):
    if isinstance(o, dict):
        lk, txt = o.get("_look"), str(o.get("text") or "")
        if isinstance(lk, str) and lk.startswith("sheet:") and not txt.startswith(_B2_NAMED):
            to = _b2_walk(lk[6:-4], txt)
            if to:
                o["_look"] = "sheet:%s.png" % to
        sh = o.get("sheet")
        if sh in ("kx_man_1.png", "kx_battle_girl.png", "kx_worker_2.png"):   # (scene casts: a young man, a Student, Staff)
            o["sheet"] = "%s.png" % _b2_walk(sh[:-4], "")
        spr, name = o.get("sprite"), str(o.get("name") or "")
        if isinstance(spr, str) and name and ("team" in o or "levels" in o or "class" in o):
            if name in _B2_PIC_BY_NAME:
                o["sprite"] = _B2_PIC_BY_NAME[name]
            elif spr in _B2_PIC:
                to = _B2_PIC[spr]
                o["sprite"] = (to[1] if _b2_woman(name.split(" ")[-1]) else to[0]) if isinstance(to, tuple) else to
        for v in o.values():
            _b2_pass(v)
    elif isinstance(o, list):
        for v in o:
            _b2_pass(v)


# ---- World Cap Pikachu (Alola's note 12-09, Jordan: its art was in our sources, PIKACHU_15): Sword / Shield gave Ash's
# Pikachu in its caps by Mystery Gift (serial codes, Oct. - Nov. 2020: Lv. 25, Hardy, Static, a Poke Ball, Thunderbolt /
# Quick Attack / Iron Tail / Electroweb - Serebii's Pikachu event page); the World Cap came with the same patch as the
# Isle of Armor (Bulbapedia). Here: the deliveryman in every Galar Center, once (form 8008; no Pikashunium Z - USUM's).
_GL_WCAP = "gl_gift_world_cap"
_wcap = [{"text": "Deliveryman", "action": "EVENT", "_look": "sheet:hg_delivery.png", "condition": ["not:" + _GL_WCAP],
          "event": {"lines": ["Deliveryman: A Mystery Gift for you! It's Pikachu - wearing a World Cap!",
                              "Deliveryman: Its cap is from Ash's journey around the world. Take good care of it!"],
                    "gift_pokemon": 8008, "gift_level": 25,
                    "gift_moves": {"moves": ["THUNDERBOLT", "QUICK-ATTACK", "IRON-TAIL", "ELECTROWEB"],
                                   "else": ["THUNDERBOLT", "QUICK-ATTACK", "IRON-TAIL", "ELECTROWEB"]}, "flag": _GL_WCAP}},
         _say("Deliveryman", "Deliveryman: No more gifts for you today. Check back with us sometime!",
              _look="sheet:hg_delivery.png", condition=[_GL_WCAP])]
_wcap_n = 0
for _m in MAPS.values():
    for _r in [_m] + list((_m.get("rooms") or {}).values()):
        if any(isinstance(c, dict) and c.get("action") == "HEAL" and c.get("text") == "Nurse"
               for o in _r.get("people") or [] for c in (o if isinstance(o, list) else [o])):
            _add(_r, 12, 7, json.loads(json.dumps(_wcap)))
            _wcap_n += 1
assert _wcap_n >= 10, "World Cap Pikachu: Galar's Centers not found (%d)" % _wcap_n

for _m in MAPS.values():
    _b2_pass(_m)
for _m in MAPS.values():
    _m["art"] = ["".join(r) for r in _m["art"]]
    for _rm in (_m.get("rooms") or {}).values():
        _rm["art"] = ["".join(r) for r in _rm["art"]]
