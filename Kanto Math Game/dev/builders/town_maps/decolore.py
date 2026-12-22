"""The Decolore Islands' walkable maps (D1, 12-20: Honey Island), after the Unova title. Each island is one piece of land made
from a height field, with Ultra Moon's and Pokemon X's own ground, buildings and trees on it, and its areas are cut from it,
so they meet with no seam (Jordan 12-20: "build with the stitching rule in mind"): kanto_handoff/decolore_map_tools/shape.py
and honey.py write decolore_geo.json (walk grids, doors, every pair of tiles across a cut) and assets/3d/decolore/<scene>.npz
("dc_ground/<scene>.png" is its key). This file adds who stands there, the rooms, and the story.
Story: kanto_handoff/decolore_check/STORY_DRAFT.md (the anime's BW123-140). The "Holo Caster News" crew's real employer is
never named here. The crew wear sheets already in the game until the Sprites lane's recolours come."""
import copy
import importlib
import json
import os

from src.world import story_events
from town_maps.decolore_pier import CREW, LURED, PASS, STEWARD

GEO = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "decolore_geo.json"), encoding="utf-8"))
SCENE = {"UNOVA_ROUTE_24": "ROUTE_24"}   # (area key -> its scene's name, where they differ)
AREA = {v: k for k, v in SCENE.items()}
LETTERS = "ABCEFGHIJKLMOPQRSTUVWYZ"          # (building letters: not D, N or X)
OPEN = '."s'
LAND = {"n": "^", "s": "v", "w": "<", "e": ">"}


def _say(text, *lines, **kw):
    out = {"text": text, "action": "EVENT", "event": {"lines": list(lines)}}
    out.update(kw)
    return out


def _do(text, look, cond, flag, lines, **ev):
    return {"text": text, "action": "EVENT", "_look": look, "condition": list(cond) + ["not:" + flag],
            "event": dict({"lines": list(lines), "flag": flag}, **ev)}


def _some_left(*flags):
    """Till every one of them is done: a hint that steps aside once there's something to do (nobody says two things at once)."""
    return {"any": ["not:" + f for f in flags]}


def _bush(berry, item, flag, asked, rose):
    """A Berry bush in a rose bed: picked once asked for; before and after, its roses."""
    said = "(Roses, with %s Berries ripening in between. The Combee love it here.)" % berry
    return (_do("%s Berry bush" % berry, "unseen", [asked], flag, ["(You picked a ripe %s Berry!)" % berry], gift_item={item: 1}),
            _say(rose, said, _look="unseen", no_tag=True, condition=["not:" + asked]),
            _say(rose, said, _look="unseen", no_tag=True, condition=[flag]))


class Map:
    """One map being filled: people, balls, signs and trainers by tile, in any order; done() writes the lists in reading order."""

    def __init__(self, key, seams=None, scene=None):
        self.scene = scene or SCENE.get(key, key)
        g = GEO[self.scene]
        self.key, self.g, self.rows = key, g, [list(r) for r in g["rows"]]
        self.at, self.m = {}, {"exits": {}, "edge_to": {}, "buildings": {}, "rooms": {}, "inside": {}, "hidden": {}, "scenes": []}
        for other, letters in (seams or {}).items():   # (a way out over land and one over the sea, each tile with its partner)
            for x, y, x2, y2, _side, kind in g["seams"][SCENE.get(other, other)]:
                c = letters[kind == "sea"]
                self.rows[y][x] = c
                self.m["exits"][c] = other
                self.m["edge_to"]["%d,%d" % (x, y)] = [x2, y2]
        self.letters = iter(LETTERS)

    def near(self, x, y, ok=OPEN):
        """The nearest open tile to x, y with nobody on it."""
        return min(((x - a) ** 2 + (y - b) ** 2, a, b) for b, r in enumerate(self.rows) for a, c in enumerate(r)
                   if c in ok and (a, b) not in self.at)[1:]

    def person(self, x, y, *opts, on=False):
        """on: on that very tile, open or not (a bush, a stall)."""
        x, y = (x, y) if on else self.near(x, y)
        self.at[x, y] = ("N", list(opts) if len(opts) > 1 else opts[0])
        return x, y

    def sign(self, x, y, *lines):
        assert self.rows[y][x] == "c", (self.key, "no board at", x, y, self.rows[y][x])
        self.at[x, y] = ("!", list(lines))

    def board(self, x, y):
        """Where the board stood near x, y is, as the grid has it."""
        return min(((x - a) ** 2 + (y - b) ** 2, a, b) for b in range(y - 1, y + 2) for a in range(x - 1, x + 2) if self.rows[b][a] == "c")[1:]

    def trainer(self, x, y, name, face, sight=4):
        x, y = self.near(x, y)
        self.at[x, y] = ("X", name)
        self.m.setdefault("moves", {})["%d,%d" % (x, y)] = {"m": "face", "d": face, "s": sight}

    def ball(self, x, y, item, name, flag):
        self.person(x, y, {"text": "Poke Ball", "action": "EVENT", "no_tag": True, "_look": "sheet:b2_item_ball.png", "flag_condition": "not " + flag,
                           "event": {"lines": ["You found %s!" % name], "gift_item": {item: 1}, "flag": flag}})

    def hide(self, x, y, item):
        x, y = self.near(x, y)
        self.m["hidden"]["%d,%d" % (x, y)] = item

    def door(self, name, kind, room, make):
        x, y = self.g["doors"][name]
        L = next(self.letters)
        self.rows[y][x] = "D"
        for xx in (x - 1, x + 1):
            if self.rows[y][xx] == "c":
                self.rows[y][xx] = L
        self.m["buildings"][L], self.m["inside"]["%d,%d" % (x, y)] = kind, room
        self.m["rooms"][room] = make("OUT:%d,%d" % (x, y))

    def done(self, route=False, **more):
        for (x, y), (c, _w) in self.at.items():
            self.rows[y][x] = c
        got = lambda ch: [w for (x, y), (c, w) in sorted(self.at.items(), key=lambda q: (q[0][1], q[0][0])) if c == ch]
        m = {"art": ["".join(r) for r in self.rows], "signs": got("!"), "people": got("N"),
             "roofs": {"_picture": {"f": "dc_ground/%s.png" % self.scene, "at": [0, 0], "px": 32},
                       "_buildings_in_picture": True, "_signs_in_picture": True, "_shadows": True}}
        m.update({k: v for k, v in self.m.items() if v or k in ("exits", "edge_to")})
        if route:
            m["trainer_spots"] = got("X")
        m.update(more)
        return m


def _room(region, town, name, people, title=None, outs=None, keep=None, shut=()):
    """A room already in the game, with our own people: people(rows) -> [(x, y, option(s))]. outs: {letter: (its tiles, where to)}: other
    ways out than the one door. keep: its own people stay (a Pokemon Center's do, unless said). shut: tiles walled off."""
    src = importlib.import_module("town_maps." + region).MAPS[town]
    src = src["rooms"][name] if name else dict({k: src[k] for k in ("art", "roofs", "people")}, theme="room", buildings={}, signs=[])   # (no name: a one-room place's own map, D6)

    def make(out):
        m = copy.deepcopy(src)
        rows = [list(r if (name == "center" if keep is None else keep) else r.replace("N", ".")) for r in m["art"]]
        old = iter(m.get("people") or [])
        at = {(x, y): next(old) for y, r in enumerate(rows) for x, c in enumerate(r) if c == "N"}
        for x, y in shut:
            rows[y][x] = "c"
        for x, y, opt in people:
            assert rows[y][x] in ".N", (town, name, x, y, rows[y][x])
            rows[y][x], at[x, y] = "N", opt
        m["art"], m["exits"] = ["".join(r) for r in rows], {"v": out}
        if outs:
            m["exits"] = {}
            for ch, (tiles, to) in outs.items():
                for x, y in tiles:
                    rows[y][x] = ch
                m["exits"][ch] = to
            m["art"] = ["".join(r) for r in rows]
        m["people"] = [o for _k, o in sorted(at.items(), key=lambda q: (q[0][1], q[0][0]))]
        m.pop("scenes", None)
        if title:
            m["title"] = title
        return m
    return make


def _isle(text, to, after, land=None):
    o = {"text": text, "to": to, "requires": ["visited_" + after] if after else []}
    if land and to in ("DECOLORE_PIRATE_ISLES", "WAYFARER_ISLAND", "CAPACIA_ISLAND", "HARVEST_ISLAND", "FROND_ISLAND", "CAVE_ISLAND", "COMET_ISLAND",
                       "OBSERVATORY_ISLAND", "EXPLOUD_ISLAND"):   # (a route: set down on its floor)
        o["land_floor"] = [0] + land[1:]
    elif land:
        o["land"] = land
    return o


PI_DONE, CROC = "dc_pi_done", "mon:159"   # (the Pirate Isles' story done, D4)
COASTS = [("Honey Island", "HONEY_ISLAND", [None, 30, 49]), ("Scalchop Island", "SCALCHOP_ISLAND", [None, 41, 49]),
          ("Grand Spectrala Island", "GRAND_SPECTRALA_ISLAND", [None, 41, 51]), ("Torom Island", "TOROM_ISLAND", [None, 46, 49]),
          ("Pirate Isles", "DECOLORE_PIRATE_ISLES", [None, 23, 89]), ("Wayfarer Island", "WAYFARER_ISLAND", [None, 40, 93]),
          ("Capacia Island", "CAPACIA_ISLAND", [None, 46, 53]), ("Harvest Island", "HARVEST_ISLAND", [None, 43, 94]),
          ("Frond Island", "FROND_ISLAND", [None, 38, 74]), ("Cave Island", "CAVE_ISLAND", [None, 44, 92]),
          ("Comet Island", "COMET_ISLAND", [None, 42, 98]), ("Observatory Island", "OBSERVATORY_ISLAND", [None, 44, 97]),
          ("Exploud Island", "EXPLOUD_ISLAND", [None, 40, 78]), ("Paladin Island", "PALADIN_ISLAND", [None, 46, 91])]


def _guard(m, x, y):
    """Once the pirates are the Coast Guard: a boat ride straight to any island you've seen."""
    m.person(x, y, {"text": "Coast Guard boat", "action": "EVENT", "_look": CROC, "condition": [PI_DONE], "event": {
        "lines": ["Croconaw: Croco! Croconaw!", "(It salutes, and points at its boat. A ride with the Coast Guard is free!)"], "ask": "RIDE WHERE?",
        "cancel": ["(Croconaw salutes, and goes back to polishing its boat.)"],
        "travel_choices": [_isle(n, to, to, land) for n, to, land in COASTS if to != m.key]}})


# ============================================================================================ 1. Honey Island (BW124, D1)
# The "Holo Caster News" crew's rigged dessert lottery sends you over the mountain (Route 24) to a factory that isn't there:
# a pit trap, their battle, the Beedrill swarm; the beekeeper's Miltank, paralysed by a Victreebel, needs a remedy of three
# Berries; Nurse Joy's honey buffet ends it. The coast path up the east beach is the safe way to the meadow, as Joy says.
CAMERA = "sheet:dc_camera.png"   # (the news crew's red and black: kanto_handoff/decolore_map_tools/crew_sheets.py, D8 12-21)
TICKET, TRAP, CREW_BEAT, SWARM, ASKED = "dc_honey_lottery", "dc_honey_trap", "dc_honey_crew", "dc_honey_swarm", "dc_honey_asked"
CHERI, PECHA, ORAN = "dc_honey_cheri", "dc_honey_pecha", "dc_honey_oran"
MILTANK, DONE = "dc_honey_miltank", "dc_honey_done"

_town = Map("HONEY_ISLAND", {"UNOVA_ROUTE_24": "^w", "HONEY_MEADOW": "nu"})
for _x in (29, 30, 31):   # (the end of the dock: aboard the ferry)
    _town.rows[50][_x] = "v"
for _x in (29, 30, 31):
    _town.rows[51][_x] = "c"   # (off the boat you step onto the dock, never past its end into the sea)
_town.m["exits"]["v"] = "DECOLORE_FERRY"
_town.person(28, 39, _say("Porter", "Porter: Welcome to Honey Island, first stop of the Decolore cruise!",
                          "Porter: Walk to the end of the dock whenever you'd like to go back aboard the Decolore Queen.", _look="sheet:b2_c71.png"))
_town.person(36, 40,
             _do("Show assistant", CREW, [], TICKET, [
                 "Assistant: Step right up! We're from Holo Caster News, and every visitor gets one free lottery ticket!",
                 "Assistant: Let's see your number... Oh my! It's the GRAND PRIZE! One hundred and fifty-one honey desserts!",
                 "Assistant: They're waiting at our dessert factory, right over the mountain. Just follow Route 24!"]),
             _say("Show assistant", "Assistant: The dessert factory is over the mountain on Route 24. Leave the path at the sign and go up!",
                  "Assistant: Smile when you get there, okay? ...No reason!", _look=CREW, condition=[TICKET, "not:" + TRAP]),
             {"text": "Dessert baker", "action": "EVENT", "_look": "sheet:b2_c66.png", "condition": [DONE],
              "event": {"lines": ["Baker: A real dessert stall, this time! Everything's made with Combee honey."],
                        "stock": ["HONEY", "MOOMOO_MILK", "LEMONADE", "SODA_POP"]}})
_town.person(39, 40, _say("Camera operator", "Camera operator: Don't mind me. Just filming the island for a show!",
                          _look=CAMERA, condition=["not:" + TRAP]))
_town.person(26, 33, _say("Islander", "All the honey on this island comes from wild Combee. They live up in the meadow.",
                          _look="sheet:b2_c29.png"))
_town.person(24, 15,
             _say("Hiker", "Going over the mountain? Keep to the path. The Kakuna up there are about to evolve, and they're touchy!",
                  _look="sheet:b2_c64.png", condition=["not:" + SWARM]),
             _say("Hiker", "The Beedrill have settled down. Thanks to you, the mountain path is quiet again.",
                  _look="sheet:b2_c64.png", condition=[SWARM]))
_town.person(43, 29, _say("Waitress outside", "Our shop sells honey in jars. Use one on a route, and wild Pokemon come running!",
                          _look="sheet:b2_c43.png"))
_town.person(51, 20, _say("Boy on the beach", "This beach goes all the way up to the meadow! It's the safe way. Mom only lets me go this way.",
                          _look="sheet:b2_c8.png"))
_town.person(39, 22, *_bush("Oran", "ORAN_BERRY", ORAN, ASKED, "Rose bush"), on=True)
_town.sign(34, 38, "HONEY ISLAND", "The Island of Sweet Things")
_town.sign(49, 17, "COAST PATH", "North along the beach: Honey Meadow. The safe way!")
_town.sign(36, 6, "ROUTE 24 - MOUNTAIN PATH", "Honey Meadow. Beware of steep rocks and Beedrill.", "Left: the lookout. Right: over the pass.")
_town.ball(17, 46, "NET_BALL", "a Net Ball", "dc_item_honey_1")
_town.ball(19, 9, "PP_UP", "a PP Up", "dc_item_honey_2")
_town.hide(47, 35, "HEART_SCALE")
_town.hide(52, 5, "BIG_MUSHROOM")

_CENTER = [
    (10, 11, _say("Audino", "Audino: Dino dino!", _look="mon:531")),
    (10, 12, [_say("Dessert baker", "Baker: We're planning a honey buffet for the whole island, right here in the Center!",
                   "Baker: But the Miltank that brings our milk hasn't come home. The beekeeper up in the meadow is worried sick.",
                   _look="sheet:b2_c66.png", condition=["not:" + MILTANK]),
              {"text": "Dessert baker", "action": "EVENT", "_look": "sheet:b2_c66.png", "condition": [MILTANK, "not:" + DONE],
               "event": {"lines": ["Nurse Joy: You're back! Miltank came home, and it brought fresh milk. We heard what you did!",
                                   "Baker: So the buffet is on! Honey cake, honey pudding, honey soda... The first plate is yours!",
                                   "(You eat until you can't move. Your Pokemon eat even more.)",
                                   "Nurse Joy: That news crew left on the morning ferry, by the way. They're filming on every island. Do be careful.",
                                   "Baker: And take some along for the trip!"],
                         "gift_item": {"HONEY": 5, "MOOMOO_MILK": 5, "RARE_CANDY": 2}, "flag": DONE, "heal": True}},
              _say("Dessert baker", "Baker: There's always a slice left for you!", _look="sheet:b2_c66.png", condition=[DONE])]),
    (4, 15, _say("Cruise passenger", "There are two ways to the meadow. Nurse Joy says the coast is safe and the mountain isn't.",
                 _look="sheet:b2_c36.png"))]
_town.door("center", "center", "center", _room("unova", "HUMILAU_CITY", "center", _CENTER))
_town.door("shop", "house", "honey_shop", _room("kalos", "CYLLAGE_CITY", "cafe", [
    (5, 3, {"text": "Honey shop owner", "action": "EVENT", "_look": "sheet:b2_c42.png", "event": {
        "lines": ["Owner: Welcome to the honey shop! Everything on the shelf is sweet."],
        "stock": ["HONEY", "MOOMOO_MILK", "LEMONADE", "SODA_POP", "FRESH_WATER"]}}),
    (20, 3, [_do("Beekeeper's daughter", "sheet:b2_c43.png", [], "tasted_decolore_honey", [
        "Try some! Our Combee make the sweetest honey in all of Unova.", "Here, take a jar for the road. Wild Pokemon love the smell!"],
        gift_item={"HONEY": 1, "balls": 5, "RARE_CANDY": 1}),
        _say("Beekeeper's daughter", "Sweet, isn't it?", _look="sheet:b2_c43.png", condition=["tasted_decolore_honey"])])],
    title="Honey Shop"))
_town.door("cottage_e", "house", "cottage_e", _room("kalos", "SANTALUNE_CITY", "house_cafe", [
    (7, 2, _say("Woman in the kitchen", "I put honey in everything. Soup, too. My husband has stopped asking.", _look="sheet:b2_c29.png")),
    (4, 4, _say("Man by the table", "A TV crew came by to film our kitchen. They kept pointing a beeping box at the honey instead.",
                _look="sheet:b2_c32.png"))]))
_town.door("cottage_w", "house", "cottage_w", _room("kalos", "COURIWAY_TOWN", "house_quiz", [
    (4, 4, _say("Old man", "Long ago a Beedrill swarm chased the first settlers right into the sea. That's how our beach got its name: Run-For-It Beach.",
                _look="sheet:b2_c28.png")),
    (6, 6, _say("Girl", "Kakuna are fine if you're quiet. Don't shout, don't stomp, and don't dig holes under their trees!",
                _look="sheet:b2_c53.png"))]))
_guard(_town, 33, 42)
HONEY_ISLAND = _town.done(split=True)   # (split: its west ledge is reached from Route 24)

# ---- Route 24, the mountain path: the pass to the meadow, and the spur up to the lookout, where there is no factory
_r24 = Map("UNOVA_ROUTE_24", {"HONEY_ISLAND": "vw", "HONEY_MEADOW": ">u"})
_r24.trainer(29, 36, "Hiker Barrett", "r")
_r24.trainer(28, 27, "Backpacker Nina", "r")
_r24.trainer(30, 17, "Hiker Osgood", "d")
_r24.trainer(34, 23, "Backpacker Theo", "l")
_CREW_FIGHT = {"text": "Show assistant", "action": "EVENT", "condition": [TRAP, "not:" + CREW_BEAT], "_look": CREW, "_from_event": "dc_honey_crew",
               "event": {"lines": ["Assistant: Back again? Take two!"]}}
_r24.person(22, 38, _CREW_FIGHT)
_r24.person(25, 37, _say("Camera operator", "Camera operator: Still rolling!", _look=CAMERA, condition=[TRAP, "not:" + CREW_BEAT]))
_r24.person(24, 36, {"text": "Beedrill", "action": "EVENT", "_look": "mon:15", "no_tag": True, "_from_event": "dc_honey_swarm",
                     "condition": ["dc_honey_buzz", "not:" + SWARM], "event": {"lines": ["(The Beedrill swarm turns on you again!)"]}})
_r24.person(22, 35,
            _say("Miltank", "(A Miltank is lying in the grass. It can't move! Something has paralysed it.)",
                 "(There's a tag on its bell: \"Honey Meadow, the beekeeper's cabin\". The meadow is over the pass, or up the coast path.)",
                 _look="mon:241", condition=[SWARM, "not:" + ASKED]),
            {"text": "Miltank", "action": "EVENT", "_look": "mon:241", "condition": [ASKED, CHERI, PECHA, ORAN, "not:" + MILTANK], "event": {
                "lines": ["(You mash the three Berries together with the beekeeper's honey...)",
                          "(A long vine whips out of the bushes! It's the Victreebel that stung Miltank!)"], "flag": MILTANK,
                "battle": {"name": "Wild Victreebel", "class": "POKEMON", "sprite": "mon:71", "team": [71], "levels": [58],
                           "movesets": {"71": ["LEAF-BLADE", "SLUDGE-BOMB", "STUN-SPORE", "SUCKER-PUNCH"]}, "rewards": {"balls": 0},
                           "is_boss_battle": True, "no_catch": True,
                           "dialogue": {"player_won": ["(The Victreebel slinks back into the bushes.)",
                                                       "(Miltank licks up the remedy... It's on its feet! It rubs its head on you and trots off home.)",
                                                       "(It's heading down to the Pokemon Center with its milk. Better go and tell them!)"]}}}},
            _say("Miltank", "(It still can't move. The remedy needs a Cheri, a Pecha and an Oran Berry.)", _look="mon:241",
                 condition=[ASKED, "not:" + MILTANK, _some_left(CHERI, PECHA, ORAN)]))   # (the first that shows: with all three Berries, the one above)
_r24.m["scenes"] = [
    {"trigger": {"zone": [20, 35, 28, 41]}, "condition": [TICKET, "not:" + TRAP], "flag": TRAP, "cast": [
        {"sheet": CREW[6:], "from": [22, 35], "to": "player", "stay": True, "lines": [
            "(There's no factory here. Just a big X painted on the ground, and...)",
            "(CRASH! The ground gives way! You drop into a pit full of leaves!)",
            "Assistant: And... cut! Oh, that was PERFECT. Did you get the face?",
            "Camera operator: Got it! And the meter's jumping, too. There's something about this mountain...",
            "Assistant: Shh! Ahem. It was just a prank for our show! There's no factory. No desserts, either.",
            "(You climb out of the pit. You're not laughing.)",
            "Assistant: Ooh, angry! That's good television. Camera, keep rolling!"]}],
     "then": "event:dc_honey_crew"},
    {"trigger": {"zone": [18, 33, 28, 42]}, "condition": [CREW_BEAT, "not:dc_honey_buzz"], "flag": "dc_honey_buzz", "cast": [], "call": [
        "(All that noise has shaken the trees. Kakuna are dropping to the ground... and they're glowing!)",
        "(They evolved! A swarm of angry Beedrill rises into the air!)", "Camera operator: B-b-bees! Run!",
        "(The crew are gone in a flash. The swarm turns to you!)"], "then": "event:dc_honey_swarm"}]
_r24.ball(24, 13, "RARE_CANDY", "a Rare Candy", "dc_item_r24_1")
_r24.ball(15, 39, "FULL_HEAL", "a Full Heal", "dc_item_r24_2")
_r24.ball(13, 27, "SILVER_POWDER", "a Silver Powder", "dc_item_r24_3")
_r24.hide(32, 24, "STAR_PIECE")
_r24.hide(5, 32, "HEART_SCALE")
UNOVA_ROUTE_24 = _r24.done(route=True, split=True)

# ---- Honey Meadow: the flower fields, the pond and the beekeeper's cabin
_mead = Map("HONEY_MEADOW", {"HONEY_ISLAND": "vw", "UNOVA_ROUTE_24": "<u"})
_mead.trainer(8, 25, "Beekeeper Hal", "u")
_mead.trainer(13, 35, "Bug Catcher Wes", "u")
_mead.trainer(11, 15, "Picnicker Lily", "d")
_mead.person(9, 22,
             _say("Old beekeeper", "Beekeeper: Have you seen a Miltank? Mine went over the mountain yesterday and hasn't come back.",
                  _look="sheet:b2_c28.png", condition=["not:" + SWARM]),
             _do("Old beekeeper", "sheet:b2_c28.png", [SWARM], ASKED, [
                 "Beekeeper: My Miltank! Lying up by the lookout, you say, and it can't move? That's a Victreebel's work.",
                 "Beekeeper: There's an island remedy for that. Mash a Cheri, a Pecha and an Oran Berry in honey, and it'll be up in no time.",
                 "Beekeeper: Cheri and Pecha Berries grow in my rose beds here. Oran grows by the roses in town. Take this honey, and hurry!"],
                 gift_item={"HONEY": 1}),
             _say("Old beekeeper", "Beekeeper: A Cheri and a Pecha from my two rose beds, and an Oran from the roses in town. Then up to the lookout!",
                  _look="sheet:b2_c28.png", condition=[ASKED, "not:" + MILTANK]),
             _say("Old beekeeper", "Beekeeper: Miltank trotted in like nothing happened! Bless you. The whole island will hear about it.",
                  _look="sheet:b2_c28.png", condition=[MILTANK]))
_mead.person(5, 24, *_bush("Cheri", "CHERI_BERRY", CHERI, ASKED, "Rose bed"), on=True)
_mead.person(16, 20, *_bush("Pecha", "PECHA_BERRY", PECHA, ASKED, "Rose bed"), on=True)
_mead.person(12, 18 + 12, _say("Combee", "Combee: Bzz-bzz!", _look="mon:415"))
_mead.sign(17, 38, "HONEY MEADOW", "Please don't disturb the Combee at work!")
_mead.ball(20, 13, "NEST_BALL", "a Nest Ball", "dc_item_meadow_1")
_mead.ball(18, 25, "SITRUS_BERRY", "a Sitrus Berry", "dc_item_meadow_2")
_mead.hide(25, 12, "BIG_MUSHROOM")
_mead.door("cabin", "house", "cabin", _room("kalos", "SHALOUR_CITY", "house_berry", [
    (13, 2, _say("Beekeeper's wife", "He talks to the Combee all day. The trouble is, he thinks they answer.", _look="sheet:b2_c29.png")),
    (7, 7, _say("Combee", "Combee: Bzzz?", _look="mon:415"))]))
HONEY_MEADOW = _mead.done(route=True, split=True)

# ================================================================================ 2. The Decolore Queen (BW123, D2 12-20)
# Unova's own cruise liner (Black 2's, at Castelia's Cruise Dock) under way, its deck, sun deck, lounge and cabins; Porter by the
# stern rail sails you to every island you've earned. First, though, Castelia's Prime Pier: the crew's free "VIP tickets" are for a
# shabby fake ferry, and you're the one locked in its cabin (kanto_handoff/decolore_map_tools/ship.py makes both ships).
NOTE, KEY, FREE, FERRY_CREW = "dc_ferry_note", "dc_ferry_key", "dc_ferry_free", "dc_ferry_crew"


_q = Map("DECOLORE_FERRY", scene="DECOLORE_QUEEN")
_q.person(23, 74, {"text": "Porter", "action": "EVENT", "_look": STEWARD, "event": {
    "lines": ["Porter: Welcome aboard the Decolore Queen! Where shall we sail?"], "ask": "SAIL WHERE?",
    "cancel": ["Porter: Then enjoy the sea air. The lounge is open all day!"], "travel_choices": [
        _isle("Honey Island", "HONEY_ISLAND", None, [None, 30, 49]), _isle("Scalchop Island", "SCALCHOP_ISLAND", "HONEY_ISLAND", [None, 41, 49]),
        _isle("Grand Spectrala Island", "GRAND_SPECTRALA_ISLAND", "SCALCHOP_ISLAND", [None, 41, 51]), _isle("Torom Island", "TOROM_ISLAND", "GRAND_SPECTRALA_ISLAND", [None, 46, 49]),
        _isle("Pirate Isles", "DECOLORE_PIRATE_ISLES", "TOROM_ISLAND", [None, 23, 89]), _isle("Wayfarer Island", "WAYFARER_ISLAND", "DECOLORE_PIRATE_ISLES", [None, 40, 93]),
        _isle("Capacia Island", "CAPACIA_ISLAND", "WAYFARER_ISLAND", [None, 46, 53]), _isle("Harvest Island", "HARVEST_ISLAND", "CAPACIA_ISLAND", [None, 43, 94]),
        _isle("Frond Island", "FROND_ISLAND", "HARVEST_ISLAND", [None, 38, 74]), _isle("Cave Island", "CAVE_ISLAND", "FROND_ISLAND", [None, 44, 92]),
        _isle("Comet Island", "COMET_ISLAND", "CAVE_ISLAND", [None, 42, 98]), _isle("Observatory Island", "OBSERVATORY_ISLAND", "COMET_ISLAND", [None, 44, 97]),
        _isle("Exploud Island", "EXPLOUD_ISLAND", "OBSERVATORY_ISLAND", [None, 40, 78]), _isle("Paladin Island", "PALADIN_ISLAND", "EXPLOUD_ISLAND", [None, 46, 91]),
        {"text": "Paladin Tower", "to": "PALADIN_TOWER_ISLE", "requires": ["dc_pa_done"], "land": [None, 30, 49]},
        {"text": "Butterfree Isle", "to": "BUTTERFREE_ISLE", "requires": ["dc_pa_done"], "land_floor": [0, 36, 66]}, _isle("Castelia City", "CASTELIA_CITY", None, ["prime_pier", 12, 15])]}})
_q.trainer(20, 12, "Sailor Moby", "d")
_q.trainer(28, 44, "Gentleman Percy", "d")
_q.trainer(16, 52, "Rich Boy Lance", "d")
_q.trainer(26, 38, "Tourist Mae", "l")
_q.trainer(18, 74, "Swimmer Coral", "u", 2)
_q.person(23, 71, _say("Oshawott", "Oshawott: Osha! Osha-wott!", "(It's waiting for its turn in the pool.)", _look="mon:501"))
_q.person(12, 66, _say("Woman at the rail", "Wingull and Ducklett have followed us all the way from Castelia. Look, there they go!", _look="sheet:b2_c22.png"))
_q.person(24, 16, _say("Boy at the bow", "I'm the king of the... Hey, no laughing! Everyone does it!", _look="sheet:b2_c8.png"))
_q.person(18, 30, _say("Captain", "Captain: The islands change colour with the seasons. That's why they're called the Decolore Islands!",
                       "Captain: Honey Island first, then on from island to island. New ports open as you see the old ones.", _look="sheet:b2_c107.png"))
_q.person(23, 56, {"text": "Blimp pilot", "action": "EVENT", "_look": "sheet:b2_c72.png", "condition": ["beat_champion"], "event": {
    "lines": ["Pilot: My blimp's tied up overhead. I fly from this deck to Vermilion City, in Kanto. Coming?"], "ask": "FLY WHERE?",
    "cancel": ["Pilot: The wind's good all day. Just say the word."], "heal": True,
    "travel_choices": [{"text": "Vermilion City", "to": "VERMILLION_CITY", "requires": [], "ride": "oi_blimp", "land": ["harbor", 32, 9]}]}},
          _say("Blimp pilot", "Pilot: My blimp flies from this deck to Vermilion City, in Kanto. I only take Kanto Champions, though!",
               _look="sheet:b2_c72.png", condition=["not:beat_champion"]))
_q.ball(27, 24, "LUXURY_BALL", "a Luxury Ball", "dc_item_queen_1")
_q.ball(24, 63, "SOFT_SAND", "Soft Sand", "dc_item_queen_2")
_q.hide(12, 40, "PEARL")
_L, _S = _q.g["doors"]["lounge"], _q.g["doors"]["sun"]
_q.door("lounge", "house", "lounge", _room("alola", "SEAFOLK_VILLAGE", "restaurant", [
    (13, 9, {"text": "Lounge cook", "action": "EVENT", "_look": "sheet:b2_c66.png", "event": {
        "lines": ["Cook: Welcome to the lounge! Lunch is on the house. Something for the road?"], "heal": True,
        "stock": ["FRESH_WATER", "SODA_POP", "LEMONADE", "MOOMOO_MILK", "HONEY"]}}),
    (3, 5, _say("Passenger by the window", "The Paladin Tournament is at the last island. I'm sailing all the way just to watch!", _look="sheet:b2_c29.png")),
    (7, 6, _say("Passenger with a tablet", "That reporter from Kalos is on again. Malva! She's covering the islands for Holo Caster News.",
                "She's so charming. You'd never guess she's one of the strongest Trainers in Kalos.", _look="sheet:b2_c36.png")),
    (10, 3, _say("Old sailor's wife", "The stairs by the kitchen go up to the sun deck. Mind your head!", _look="sheet:b2_c45.png"))],
    title="Lounge", outs={"v": ([(14, 12)], "OUT:%d,%d" % tuple(_L)), "z": ([(19, 5)], "OUT:%d,%d" % tuple(_S))}))
_q.rows[_S[1]][_S[0]] = "D"
_q.m["inside"]["%d,%d" % tuple(_S)] = "lounge"
_q.door("cabins", "house", "your_cabin", _room("alola", "ALOLA_ROUTE_8", "motel_142", [
    (5, 5, {"text": "Your bed", "action": "EVENT", "_look": "unseen", "no_tag": True, "event": {
        "lines": ["(Your own cabin! You and your Pokemon take a long nap to the sound of the waves...)"], "heal": True}}),
    (7, 6, _say("Cabin steward", "Steward: This is your cabin for the whole cruise. The bed's just been made!", _look=STEWARD))],
    title="Your Cabin"))
_q.m["arrive"] = {"HONEY_ISLAND": [20, 74], "SCALCHOP_ISLAND": [20, 74], "GRAND_SPECTRALA_ISLAND": [20, 74], "TOROM_ISLAND": [20, 74],
                   "DECOLORE_PIRATE_ISLES": [20, 74], "WAYFARER_ISLAND": [20, 74], "CAPACIA_ISLAND": [20, 74], "CAPACIA_PORT": [20, 74], "HARVEST_ISLAND": [20, 74],
                   "FROND_ISLAND": [20, 74], "CAVE_ISLAND": [20, 74], "COMET_ISLAND": [20, 74], "OBSERVATORY_ISLAND": [20, 74], "EXPLOUD_ISLAND": [20, 74],
                   "PALADIN_ISLAND": [20, 74], "CASTELIA_CITY": [20, 74], "VERMILLION_CITY": [19, 56]}
DECOLORE_FERRY = _q.done(route=True, split=True, landings=[[20, 74]])   # (split: the sun deck is up the lounge's stairs)

_o = Map("DECOLORE_OLD_FERRY", scene="OLD_FERRY")
_CABIN_FIGHT = {"text": "Show assistant", "action": "EVENT", "condition": [FREE, "not:" + FERRY_CREW], "_look": CREW, "_from_event": "dc_ferry_crew",
                "event": {"lines": ["Assistant: From the top! Escaped Trainer, take two!"]}}
_o.person(15, 15, _CABIN_FIGHT, {"text": "Ferry owner", "action": "EVENT", "_look": "sheet:b2_c28.png", "condition": [FERRY_CREW], "event": {
    "lines": ["Old sailor: I'm so sorry! They hired my old tub for a comedy show. Nobody said a word about locking people in!",
              "Old sailor: They took off in a speedboat. But the lady dropped this: a real Decolore Queen ticket, first class!",
              "Old sailor: You keep it. You've earned it. Now let me take you back to Castelia."],
    "gift_item": {"DECOLORE_TICKET": 1}, "flag": PASS, "heal": True, "travel": "CASTELIA_CITY", "land": ["prime_pier", 13, 16]}})
_o.person(7, 14, _say("Camera operator", "Camera operator: Still rolling!", _look=CAMERA, condition=[FREE, "not:" + FERRY_CREW]))
_o.m["scenes"] = [{"trigger": {"zone": [6, 14, 17, 16]}, "condition": [FREE, "not:dc_ferry_caught"], "flag": "dc_ferry_caught", "cast": [
    {"person": "Show assistant", "face": "l", "lines": [
        "Assistant: Hey! You weren't supposed to get out until after the commercial break!",
        "Camera operator: Keep going, this is gold. \"Angry Trainer on a boat\"!",
        "Assistant: It's all in fun! The Decolore Queen sails without you, we film your sad little face, everybody laughs...",
        "Assistant: No? Fine. Then give our viewers a battle!"]}], "then": "event:dc_ferry_crew"}]
_o.door("cabin", "house", "cabin", _room("alola", "SEAFOLK_VILLAGE", "huntail", [
    (5, 6, [_do("Cabin door", "unseen", [KEY], FREE, ["(The spare key turns with a horrible squeak... Click! The door is open!)"]),
            _say("Cabin door", "(It's locked from the outside. Through the door you can hear giggling.)", "(There must be a spare key in here somewhere.)",
                 _look="unseen", no_tag=True, condition=["not:" + KEY])]),
    (9, 5, [_do("Old bunk", "unseen", [LURED], NOTE, ["(There's a note under the pillow.)",
                                                      "\"Spare key's behind the life ring. Don't tell the captain I lost the other one again.\""]),
            _say("Old bunk", "(A lumpy old bunk. It smells of fish.)", _look="unseen", no_tag=True, condition=[NOTE])]),
    (8, 7, [_say("Life ring", "(A life ring hangs on the wall. The name on it isn't \"Decolore Queen\". It's \"Soggy Sally\".)",
                 _look="unseen", no_tag=True, condition=["not:" + NOTE]),
            _do("Life ring", "unseen", [NOTE], KEY, ["(You reach behind the life ring... Found it! A rusty spare key.)"]),
            _say("Life ring", "(\"Soggy Sally\".)", _look="unseen", no_tag=True, condition=[KEY])])], title="Old Ferry"))
_o.m["rooms"]["cabin"]["scenes"] = [{"trigger": "enter", "condition": [LURED, "not:dc_ferry_locked"], "flag": "dc_ferry_locked", "cast": [], "call": [
    "(What a dump! This can't be the Decolore Queen...)", "(SLAM! Click!)",
    "Assistant: And that's the door! \"Trainer locked in a cabin\", take one. Smile, you're on Holo Caster News!",
    "(You're locked in! Better look around for a way out.)"]}]
DECOLORE_OLD_FERRY = _o.done(route=True, split=True, landings=[[11, 14]])

# ================================================================================ 3. Scalchop Island (BW126, D3 12-20)
# The island of heaped-up shells, a fan opened from its harbour. Its festival crowns the Scalchop King in five events for Oshawott
# and its kin: beauty, the target throw, the tile break, the Aqua Jet show and a battle on the pontoons (src/minigames/scalchop.py
# has the three played ones). A masked contestant's scalchops fly by themselves: it's the TV crew, with remote-controlled toys.
SC_IN, SC_BEAUTY, SC_THROW, SC_TILES, SC_FISHY = "dc_sc_in", "dc_sc_beauty", "dc_sc_throw", "dc_sc_tiles", "dc_sc_fishy"
SC_CREW, SC_SHOW, SC_KING, SC_PRIZE = "dc_sc_crew", "dc_sc_show", "dc_sc_king", "dc_sc_prize"


def _dock(m, x0, y, to):
    """The end of a dock, three tiles wide: aboard the ship; past it nothing (off the boat you step onto the dock)."""
    for x in range(x0, x0 + 3):
        m.rows[y][x], m.rows[y + 1][x] = "v", "c"
    m.m["exits"]["v"] = to


def _later(look, name, line, before, flag):
    """What a festival judge says until the event before theirs is won."""
    return _say(name, line, _look=look, condition=["not:" + before, "not:" + flag])


_sc = Map("SCALCHOP_ISLAND", {"SCALCHOP_COAST": "^w"})
_dock(_sc, 40, 50, "DECOLORE_FERRY")
HOST, JOY, GEORGE, STACKER = "sheet:b2_c132.png", "sheet:b2_c78.png", "sheet:b2_c46.png", "sheet:b2_c133.png"
BAND, KING, GIRL = "sheet:b2_c56.png", "sheet:b2_c12.png", "sheet:b2_c16.png"
_sc.person(38, 40, _say("Porter", "Porter: Scalchop Island! They say it's built from a million shells, and that a giant Cloyster left the first one.",
                        "Porter: You've picked a fine day. It's the Scalchop King Festival! The Decolore Queen waits at the end of the dock.", _look=STEWARD))
_sc.person(43, 23,
           _do("Freddy the Scoop", HOST, [], SC_IN, [
               "Freddy: Ladies, gentlemen and Oshawott! I'm Freddy the Scoop, and this is the Scalchop King Festival!",
               "Freddy: Five events! Beauty, target throw, tile break, Aqua Jet show, and a battle out on the pontoons!",
               "Freddy: No Oshawott of your own? No problem! The festival lends one to every visitor. Look, this one likes you already!",
               "(An Oshawott hops up and taps its scalchop. Osha!)",
               "Freddy: Start with the beauty show, over by Judge Joy!"]),
           _say("Freddy the Scoop", "Freddy: One event at a time! First the beauty show with Judge Joy, then the target throw, then the tile break!",
                _look=HOST, condition=[SC_IN, "not:" + SC_TILES]),
           _say("Freddy the Scoop", "Freddy: Folks, we've got a mystery! That masked contestant ran off up the hill to the coast.",
                "Freddy: The festival can't go on until somebody finds out what's buzzing in those scalchops!", _look=HOST,
                condition=[SC_TILES, "not:" + SC_CREW]),
           _say("Freddy the Scoop", "Freddy: Remote-control scalchops! What a scoop! Back to the show: the band is ready for your Aqua Jet!",
                _look=HOST, condition=[SC_CREW, "not:" + SC_SHOW]),
           _say("Freddy the Scoop", "Freddy: It's down to two! Cadbury and Caesar are waiting out on the pontoons. The winner is Scalchop King!",
                _look=HOST, condition=[SC_SHOW, "not:" + SC_KING]),
           _do("Freddy the Scoop", HOST, [SC_KING], SC_PRIZE, [
               "Freddy: We have a new SCALCHOP KING! Let's hear it, everybody!",
               "(The whole island cheers. Your Oshawott holds up its scalchop and beams!)",
               "Freddy: Here it is, the prize every Oshawott dreams of: the Golden Scalchop!"],
               gift_item={"GOLDEN_SCALCHOP": 1, "MYSTIC_WATER": 1, "RARE_CANDY": 2}, heal=True),
           _say("Freddy the Scoop", "Freddy: The Scalchop King is in town! Come back and show off that golden shell any time!", _look=HOST,
                condition=[SC_PRIZE]))
_sc.person(37, 23,
           _later(JOY, "Judge Joy", "Judge Joy: I'm the judge for the beauty show. Sign up with Freddy first!", SC_IN, SC_BEAUTY),
           {"text": "Judge Joy", "action": "EVENT", "_look": JOY, "condition": [SC_IN, "not:" + SC_BEAUTY], "event": {
               "lines": ["Judge Joy: Event one, the beauty show! Help your Oshawott look its best."],
               "quiz_flag": SC_BEAUTY, "must_be_right": True, "quiz": [
                   {"q": "There's sand all over its scalchop. What do you do?",
                    "options": ["Scrub it with a rock", "Polish it with a soft cloth", "Leave it sandy"], "right": 1},
                   {"q": "Everyone's looking, and Oshawott turns shy. What now?",
                    "options": ["Cheer it on", "Look the other way", "Tell it to hurry up"], "right": 0},
                   {"q": "Time for the big finish!", "options": ["Hide the scalchop", "Drop the scalchop", "Hold it up to the sun"], "right": 2}],
               "wrong": ["Judge Joy: Hmm, Oshawott doesn't look happy with that. Talk to me and try again!"],
               "after": ["(The scalchop flashes in the sun. Ooooh! goes the crowd.)", "Judge Joy: Beautiful! Full marks. Next is the target throw, with Don George."]}},
           _say("Judge Joy", "Judge Joy: A scalchop comes off an Oshawott's belly and is as hard as a claw. But it's happiest when it's shiny!",
                _look=JOY, condition=[SC_BEAUTY]))
_sc.person(47, 23,
           _later(GEORGE, "Don George", "Don George: Target throw comes second! The beauty show first.", SC_BEAUTY, SC_THROW),
           {"text": "Don George", "action": "EVENT", "_look": GEORGE, "condition": [SC_BEAUTY, "not:" + SC_THROW], "event": {
               "lines": ["Don George: Event two, the target throw! Send that scalchop flying!"], "minigame": "scalchop_throw", "win_flag": SC_THROW,
               "won": ["Don George: Now THAT is an arm! Next, the tile break. My cousin runs it, right there."]}},
           _say("Don George", "Don George: I judge battles all over Unova, but nothing beats a good target throw!", _look=GEORGE, condition=[SC_THROW]))
_sc.person(51, 24,
           _later(STACKER, "Tile stacker", "Tile stacker: I'm still stacking! Do the target throw first.", SC_THROW, SC_TILES),
           {"text": "Tile stacker", "action": "EVENT", "_look": STACKER, "condition": [SC_THROW, "not:" + SC_TILES], "event": {
               "lines": ["Tile stacker: Event three, the tile break! Wait for the right moment, then chop!"], "minigame": "scalchop_tiles",
               "win_flag": SC_TILES, "won": ["Tile stacker: Five stacks! Do you know how long those took me?"]}},
           _say("Tile stacker", "Tile stacker: I'll be sweeping up until next year's festival.", _look=STACKER, condition=[SC_TILES]))
_sc.person(33, 24,
           _later(BAND, "Bandleader", "Bandleader: We play for the Aqua Jet show. That's event four!", SC_TILES, SC_SHOW),
           _say("Bandleader", "Bandleader: We can't play now! Something keeps buzzing in our speakers. Did that masked contestant do it?", _look=BAND,
                condition=[SC_TILES, "not:" + SC_CREW]),
           {"text": "Bandleader", "action": "EVENT", "_look": BAND, "condition": [SC_CREW, "not:" + SC_SHOW], "event": {
               "lines": ["Bandleader: The buzzing's gone! Event four, the Aqua Jet show. A move on every beat, okay? And a-one, and a-two..."],
               "minigame": "scalchop_show", "win_flag": SC_SHOW,
               "won": ["Bandleader: Encore! Encore!", "Cadbury: So it's you and me. Caesar and I will be out on the pontoons!"]}},
           _say("Bandleader", "Bandleader: That Aqua Jet spin at the end! I'm writing a song about it.", _look=BAND, condition=[SC_SHOW]))
_sc.person(40, 25,
           _say("Osharina", "Osharina: My Oshawott comes in last every year. We don't mind. We just love the festival!", _look=GIRL,
                condition=["not:" + SC_PRIZE]),
           {"text": "Osharina", "action": "EVENT", "_look": GIRL, "condition": [SC_PRIZE, "not:dc_sc_oshawott"], "event": {
               "lines": ["Osharina: The Oshawott you borrowed won't let go of your leg! I think it wants to go with you.",
                         "Osharina: Freddy says that's all right. Take good care of it!"], "gift_pokemon": 501, "gift_level": 30, "flag": "dc_sc_oshawott"}},
           _say("Osharina", "Osharina: Is Oshawott eating well? Does it polish its scalchop every night?", _look=GIRL, condition=["dc_sc_oshawott"]))
_sc.person(45, 25,
           _say("Cadbury", "Cadbury: I'm Cadbury, and this is my Dewott, Caesar. We've been Scalchop King three years running!",
                "Cadbury: Do your best. We'd hate to win too easily.", _look=KING, condition=["not:" + SC_TILES]),
           _say("Cadbury", "Cadbury: Real scalchops don't buzz! Catch that cheat. I won't win a crown that way, and neither will you!", _look=KING,
                condition=[SC_TILES, "not:" + SC_CREW]),
           _say("Cadbury", "Cadbury: Toys on a remote control! Thanks for clearing that up. Now show me your Aqua Jet!", _look=KING,
                condition=[SC_CREW, "not:" + SC_SHOW]))
_sc.person(46, 15,
           {"text": "Cadbury ", "action": "EVENT", "_look": KING, "condition": [SC_SHOW, "not:" + SC_KING], "event": {
               "lines": ["Cadbury: The last event: a battle on the water! Mind the edge.", "Cadbury: Caesar, scalchops ready!"], "flag": SC_KING,
               "battle": {"name": "Cadbury", "class": "SCALCHOP KING", "sprite": "school_kid_m.png", "team": [184, 419, 502], "levels": [58, 58, 60],
                          "is_boss_battle": True, "rewards": {"balls": 6},
                          "movesets": {"184": ["AQUA-TAIL", "PLAY-ROUGH", "DOUBLE-EDGE", "RAIN-DANCE"], "419": ["AQUA-JET", "CRUNCH", "ICE-FANG", "PURSUIT"],
                                       "502": ["RAZOR-SHELL", "AQUA-JET", "FURY-CUTTER", "SWORDS-DANCE"]},
                          "dialogue": {"player_won": ["Cadbury: Caesar! ...Ha! Look at him, he's clapping for you. A worthy king at last. Go and see Freddy!"],
                                       "player_lost": ["Cadbury: Still the king! Come back when you've dried off."]}}}},
           _say("Cadbury ", "Cadbury: We're training for next year already. Caesar wants his crown back!", _look=KING, condition=[SC_KING]))
_sc.person(45, 16, _say("Caesar", "Caesar: Dewott! De!", "(It bows, one hand on each scalchop.)", _look="mon:502", condition=[SC_SHOW]))
_sc.person(37, 15, _say("Oshawott", "Oshawott: Osha, osha! Wott!", "(It's practising its dive.)", _look="mon:501"))
_sc.m["scenes"] = [{"trigger": {"zone": [28, 21, 56, 28]}, "condition": [SC_TILES, "not:" + SC_FISHY], "flag": SC_FISHY, "cast": [
    {"sheet": CREW[6:], "from": [42, 18], "path": [[42, 21]], "face": "d", "stay": True, "lines": [
        "Freddy: Next up, our masked contestant, who's asked us not to say their name!",
        "(Five scalchops shoot out over the pool and fly in loops, all by themselves. Bzzzz... go the scalchops.)",
        "Freddy: Incredible! Five at once! And not an Oshawott in sight!",
        "Cadbury: Hang on. Real scalchops don't buzz! Those are toys!",
        "Masked contestant: Er... technical difficulties! We'll be right back after this break!"]},
    {"as": 0, "path": [[42, 21]], "leave": [31, 9], "lines": ["(The masked contestant runs off up the hill path, scalchops buzzing behind.)"]}]}]
_sc.person(36, 27, {"text": "Shell stall", "action": "EVENT", "_look": "sheet:b2_c42.png", "event": {
    "lines": ["Stall keeper: Everything a champion Oshawott needs!"], "stock": ["DIVE_BALL", "NET_BALL", "MYSTIC_WATER", "SHELL_BELL", "HYPER_POTION"]}})
_sc.person(48, 27, {"text": "Snack stall", "action": "EVENT", "_look": "sheet:b2_c66.png", "event": {
    "lines": ["Stall keeper: Scalchop waffles! They're shaped like scalchops. They taste like waffles."],
    "stock": ["CASTELIACONE", "LEMONADE", "SODA_POP", "MOOMOO_MILK"]}})
_sc.person(54, 27, _say("Cinccino", "Cinccino: Cinci!", "(It strolls past, brushes the sand off its tail, and strolls on. It isn't even in the contest.)",
                        _look="mon:573"))
_sc.person(28, 27, _say("Festival visitor", "The paths fan out from the harbour like the ribs of a shell. The higher you go, the older the shells!",
                        _look="sheet:b2_c22.png"))
_sc.person(70, 18, _say("Beachcomber", "This whole beach is shells, all the way down. Put one to your ear and it hums. No, really!", _look="sheet:b2_c153.png"))
_sc.sign(*_sc.board(45, 38), "SCALCHOP ISLAND", "Shaped by shells. Home of the Scalchop King Festival!")
_sc.sign(*_sc.board(45, 1), "SCALCHOP COAST", "Up the steps: the lookout terrace. Left and right: down to the beach.")
_sc.ball(12, 12, "WATER_STONE", "a Water Stone", "dc_item_scalchop_1")
_sc.ball(64, 26, "MAX_ELIXIR", "a Max Elixir", "dc_item_scalchop_2")
_sc.hide(33, 38, "PEARL")
_sc.hide(76, 10, "HEART_SCALE")
_sc.hide(9, 18, "BIG_PEARL")
_sc.door("center", "center", "center", _room("unova", "HUMILAU_CITY", "center", [
    (10, 11, _say("Audino", "Audino: Dino dino!", _look="mon:531")),
    (10, 12, _say("Tired contestant", "My Dewott dropped its scalchop in the pool. It's sulking. Nurse Joy says it only needs a nap.", _look="sheet:b2_c13.png")),
    (4, 15, _say("Reporter's fan", "I saw the Holo Caster News crew on the ferry! They say Malva herself might come and film here one day.",
                 _look="sheet:b2_c53.png"))]))
_sc.door("shop", "house", "snack_shop", _room("kalos", "CYLLAGE_CITY", "cafe", [
    (5, 3, {"text": "Snack shop owner", "action": "EVENT", "_look": "sheet:b2_c42.png", "event": {
        "lines": ["Owner: Scalchop buns, scalchop crackers, scalchop jelly! No real scalchops in any of them."],
        "stock": ["CASTELIACONE", "LEMONADE", "SODA_POP", "FRESH_WATER", "MOOMOO_MILK"]}}),
    (20, 3, _say("Hungry visitor", "I ate twelve scalchop buns. I regret three of them.", _look="sheet:b2_c20.png"))], title="Snack Shop"))
_sc.door("cottage_e", "house", "cottage_e", _room("kalos", "COUMARINE_CITY", "house_scarf", [
    (13, 2, _say("Cadbury's mother", "Cadbury and Caesar practise on our roof. I've stopped buying tiles. I just buy glue.", _look="sheet:b2_c29.png")),
    (7, 7, _say("Azurill", "Azurill: Zuu!", _look="mon:298"))]))
_sc.door("cottage_w", "house", "cottage_w", _room("kalos", "ANISTAR_CITY", "house_lonely", [
    (10, 6, _say("Old shell carver", "The first king wore a scalchop as big as a table. It's still up there, under the lookout rock. The whole hill grew on top of it!",
                 "Some nights it glows a little. Old things do that, on these islands.", _look="sheet:b2_c28.png")),
    (12, 9, _say("Granddaughter", "Grandpa's stories are the best. That TV lady wrote every one down!", _look="sheet:b2_c9.png"))]))
_sc.door("cabin", "house", "cabin", _room("kalos", "SHALOUR_CITY", "house_berry", [
    (13, 2, _say("Fisherman", "Binacle on the rocks, Skrelp in the weeds. They're from Kalos! They must have come over on the ships.",
                 _look="sheet:b2_c150.png"))]))
_guard(_sc, 44, 42)
SCALCHOP_ISLAND = _sc.done(split=True)

# ---- Scalchop Coast: the fan's rim, the terraces and the beach all round; the crew by the lookout rock
_co = Map("SCALCHOP_COAST", {"SCALCHOP_ISLAND": "vw"})
_co.trainer(24, 30, "Fisherman Ray", "l")
_co.trainer(68, 30, "Swimmer Nell", "d")
_co.trainer(56, 40, "Black Belt Taro", "l")
_co.trainer(30, 22, "Beauty Marina", "d")
_co.person(42, 35,
           {"text": "Show assistant", "action": "EVENT", "_look": CREW, "condition": ["dc_sc_caught", "not:" + SC_CREW], "_from_event": "dc_sc_crew",
            "event": {"lines": ["Assistant: You again! Places, everybody!"]}},
           _say("Toy scalchop", "(A toy scalchop lies in the grass. There's a tiny propeller in it... It won't buzz any more.)", _look="unseen",
                no_tag=True, condition=[SC_CREW]))
_co.person(45, 35, _say("Camera operator", "Camera operator: Shh! I'm getting a reading. I mean, a recording!", _look=CAMERA,
                        condition=[SC_FISHY, "not:" + SC_CREW]))
_co.m["scenes"] = [{"trigger": {"zone": [36, 32, 48, 41]}, "condition": [SC_FISHY, "not:dc_sc_caught"], "flag": "dc_sc_caught", "cast": [
    {"sheet": CREW[6:], "from": [42, 35], "path": [[42, 35]], "face": "u", "stay": True, "lines": [
        "Assistant: Five remote-control scalchops, and nobody was going to notice! Who listens to a scalchop?",
        "Camera operator: Boss, look at the meter! It's higher up here than on Honey Island. It's coming from under the rock."]},
    {"as": 0, "path": [[42, 35]], "face": "d", "stay": True, "lines": [
        "Assistant: Old, old energy... Malva will want to hear about... oh. OH. Hello! How long have you been standing there?",
        "Assistant: It was a joke for the show! \"Can toys win a festival?\" You'd have loved it.",
        "Assistant: No? Then let's give the viewers a big finish!"]}], "then": "event:dc_sc_crew"}]
_co.person(28, 14, _say("Shell collector", "Every storm brings up new shells. The oldest ones have little spirals that seem to glow.", _look="sheet:b2_c35.png"))
_co.ball(33, 20, "SHELL_BELL", "a Shell Bell", "dc_item_scoast_1")
_co.ball(70, 38, "RARE_CANDY", "a Rare Candy", "dc_item_scoast_2")
_co.ball(43, 12, "DIVE_BALL", "a Dive Ball", "dc_item_scoast_3")
_co.hide(20, 18, "PEARL")
_co.hide(60, 17, "STAR_PIECE")
_co.hide(10, 36, "SHOAL_SHELL")
SCALCHOP_COAST = _co.done(route=True, split=True)

# ============================================================================ 4. Grand Spectrala Island and its Islet (BW127, D3)
# Nearly everyone has left: a harbour, a restaurant whose owner is overjoyed to see a customer, a broken bridge, and a sandbar the
# sea covers but for low tide. Across it, the misty Islet: giants that vanish when you come near, the TV crew with their meters,
# and a Pokemon Center that closed years ago, where a Nurse Joy still says hello. A Zoroark keeps up the illusions, for its Zorua's
# sake; a real Nurse Joy, come to look into it, thinks the Center might open again.
TIDE, SP_G1, SP_G2, SP_CREW, SP_JOY, SP_FOX = "dc_tide_low", "dc_sp_giant1", "dc_sp_giant2", "dc_sp_crew", "dc_sp_joy", "dc_sp_zoroark"
SP_DONE, TIDY = "dc_sp_done", ["dc_sp_tidy1", "dc_sp_tidy2", "dc_sp_tidy3"]
THIN, THICK = {"color": [186, 196, 204], "near": 12, "far": 52}, {"color": [178, 190, 198], "near": 9, "far": 36}   # (the mist)
_sp = Map("GRAND_SPECTRALA_ISLAND", {"SPECTRALA_WOODS": "^w"})
_dock(_sp, 40, 52, "DECOLORE_FERRY")
OWNER = "sheet:b2_c25.png"
_sp.person(38, 41,
           _say("Porter", "Porter: Grand Spectrala Island. Watch your step in this mist.",
                "Porter: It was a busy place once. Then people started seeing things, and one by one they moved away.", _look=STEWARD,
                condition=["not:" + SP_DONE]),
           _say("Porter", "Porter: You found out what was behind it all? Then I'll tell everyone aboard. This island could use some visitors!",
                _look=STEWARD, condition=[SP_DONE]))
_sp.person(34, 21,
           _say("Woman on the hill path", "The sea's over the sandbar again. You can only cross to the Islet at low tide.",
                "If you're waiting, wait in the restaurant by the harbour. He'll be so happy to see you.", _look="sheet:b2_c26.png",
                condition=["not:" + TIDE]),
           _say("Woman on the hill path", "Low tide! There's the sandbar. The Islet is protected, so be kind to it.", _look="sheet:b2_c26.png", condition=[TIDE]))
_sp.person(47, 28,
           _say("Lookout keeper", "I saw a Heatmor as tall as my house, over on the Islet! I rubbed my eyes, and it was gone.",
                "You don't believe me? Nobody does.", _look="sheet:b2_c72.png", condition=["not:" + SP_FOX]),
           _say("Lookout keeper", "Illusions, you say? So I really did see it! That's a weight off my mind.", _look="sheet:b2_c72.png", condition=[SP_FOX]))
_sp.sign(*_sp.board(45, 40), "GRAND SPECTRALA ISLAND", "Harbour. Restaurant: OPEN! (Please come in.)")
_sp.sign(*_sp.board(27, 15), "SPECTRALA ISLET", "Over the sandbar, at low tide only. The old bridge is closed. (It fell down.)")
_sp.ball(56, 34, "DUSK_BALL", "a Dusk Ball", "dc_item_spectrala_1")
_sp.ball(17, 26, "CLEANSE_TAG", "a Cleanse Tag", "dc_item_spectrala_2")
_sp.hide(52, 21, "HEART_SCALE")
_sp.hide(30, 27, "BIG_PEARL")
_sp.door("cafe", "house", "restaurant", _room("alola", "KONIKONI_CITY", "restaurant", [
    (9, 9, [_do("Restaurant owner", OWNER, [], TIDE, [
        "Owner: A customer? A CUSTOMER! Sit, sit, sit! I haven't had anyone in here since spring!",
        "Owner: You want to get over to the Islet? Not now, the sea's right over the sandbar. And the bridge fell down years ago.",
        "Owner: So eat! By the time you're through dessert, the tide will be out. It's on the house!",
        "(Stew, dumplings, more stew, a cake as big as a Munchlax... You and your Pokemon eat until you can hardly stand.)",
        "Owner: See? Low tide! Two others went over this morning, with a camera and a beeping box. They didn't even order soup."], heal=True),
        {"text": "Restaurant owner", "action": "EVENT", "_look": OWNER, "condition": [TIDE], "event": {
            "lines": ["Owner: My favourite customer! Seconds? Thirds? Something for the road?"], "heal": True,
            "stock": ["FRESH_WATER", "SODA_POP", "LEMONADE", "MOOMOO_MILK", "HYPER_POTION", "FULL_HEAL", "REVIVE"]}}]),
    (5, 9, _say("Munchlax", "Munchlax: Munch...", "(It's asleep with its face in a bowl.)", _look="mon:446")),
    (12, 11, _say("Old fisherman", "There was a Pokemon Center over on the Islet when I was young. It closed when people stopped coming.",
                 "But some nights I still see its lights...", _look="sheet:b2_c28.png"))], title="Restaurant", shut=[(12, 9)]))
_sp.door("cottage_e", "house", "cottage_e", _room("kalos", "SANTALUNE_CITY", "house_cafe", [
    (7, 2, _say("Old woman", "All my neighbours have moved to Castelia. I like the quiet. And the mist is good for the garden.", _look="sheet:b2_c45.png")),
    (4, 4, _say("Old man", "On foggy nights, the giants of Spectrala walk about on the Islet. Don't worry. They only play tricks. Mostly.",
                _look="sheet:b2_c150.png"))]))
_sp.door("cottage_w", "house", "cottage_w", _room("kalos", "COURIWAY_TOWN", "house_quiz", [
    (4, 4, _say("Boy", "I went over to the Islet once! A little black Pokemon with a tuft of red fur laughed at me. Then it turned into ME!",
                _look="sheet:b2_c8.png")),
    (10, 11, _say("Father", "He's got a lively imagination, that boy.", _look="sheet:b2_c24.png"))]))
_sp.door("cabin", "house", "cabin", _room("kalos", "ANISTAR_CITY", "house_lonely", [
    (10, 6, _say("Map maker", "I've drawn the Islet three times. The trees are never in the same place twice!", _look="sheet:b2_c18.png")),
    (4, 3, {"text": "Poke Ball", "action": "EVENT", "no_tag": True, "flag_condition": "not dc_item_spectrala_3",
            "event": {"lines": ["You found a Spell Tag!"], "gift_item": {"SPELL_TAG": 1}, "flag": "dc_item_spectrala_3"}})]))
_guard(_sp, 44, 41)
_LOW = _sp.done(split=True, fog3d=THIN)


def _high_tide(m):
    """The same place before low tide: the sea over the sandbar and the low beaches, and too rough to surf up to the Islet."""
    m = copy.deepcopy(m)
    rows, wet = [list(r) for r in m["art"]], {tuple(q) for q in GEO["GRAND_SPECTRALA_ISLAND"]["wet"]}
    for y, r in enumerate(rows):
        for x, c in enumerate(r):
            assert not ((x, y) in wet and c in "N!"), ("someone in the sea at high tide", x, y)
            if y < 9 and c in "^wos.":
                r[x] = "c"
            elif (x, y) in wet and c == "s":
                r[x] = "o"
    m["art"] = ["".join(r) for r in rows]
    m["edge_to"], m["exits"] = {}, {"v": "DECOLORE_FERRY"}
    m["roofs"]["_picture"]["f"] = "dc_ground/GRAND_SPECTRALA_ISLAND_HIGH.png"
    return m


GRAND_SPECTRALA_ISLAND = dict(_LOW, story_maps=[{"when": ["not:" + TIDE], "map": _high_tide(_LOW)}])

# ---- the Islet: Spectrala Woods
_wo = Map("SPECTRALA_WOODS", {"GRAND_SPECTRALA_ISLAND": "vw"})
FOX, CUB = "sheet:b2_c196.png", "sheet:b2_c195.png"
_wo.trainer(22, 34, "Ranger Elle", "l")
_wo.trainer(46, 38, "Hiker Boulder", "l")
_wo.trainer(52, 41, "Illusionist Ivo", "u")
_wo.trainer(16, 38, "Hex Maniac Wilma", "r")
_wo.sign(*_wo.board(34, 51), "SPECTRALA ISLET", "A protected place. Please leave only footprints.",
         "Left: the high path. Right: the shelf. Pokemon Center: CLOSED")
_wo.person(21, 24, {"text": "Show assistant", "action": "EVENT", "_look": CREW, "condition": ["dc_sp_caught", "not:" + SP_CREW], "_from_event": "dc_sp_crew",
                    "event": {"lines": ["Assistant: Take two! And do try to look scared this time!"]}})
_wo.person(23, 22, _say("Camera operator", "Camera operator: I filmed a giant! Then I played it back, and there's only fog.", _look=CAMERA,
                        condition=["not:" + SP_CREW]))


def _giant(pid, big, x, y, *lines):
    """One of Zoroark's illusions: a Pokemon many times its size, that is gone when its lines are said."""
    return {"sheet": "mon:%d" % pid, "from": [x, y], "path": [[x, y]], "face": "d", "big": big, "no_shadow": True, "cry": pid, "look": [x, y + 3, None, 0, 11, 7], "lines": list(lines)}


_wo.m["scenes"] = [
    {"trigger": {"zone": [22, 41, 30, 44]}, "condition": ["not:" + SP_G1], "flag": SP_G1, "cast": [
        _giant(631, 4.7, 25, 40, "(The ground shakes. A Heatmor as tall as a house looms up out of the fog!)",
               "(It opens its mouth, and a flame rolls over you...)", "(...and it isn't even warm. You take a step forward.)"),
        {"you": [], "look": "you", "lines": ["(It's gone! There's nothing there but fog.)"]}]},
    {"trigger": {"zone": [15, 28, 21, 33]}, "condition": [SP_G1, "not:" + SP_G2], "flag": SP_G2, "cast": [
        _giant(623, 2.6, 18, 29, "(Two huge eyes light up. A Golurk, higher than the trees, bars the way!)", "(You look closely. It has no shadow.)",
               "(You walk straight at it...)"),
        {"you": [], "look": "you", "lines": ["(...and right through it. Somewhere in the trees, somebody giggles.)"]}]},
    {"trigger": {"zone": [16, 20, 26, 27]}, "condition": ["not:dc_sp_caught"], "flag": "dc_sp_caught", "cast": [
        {"sheet": CREW[6:], "from": [21, 23], "path": [[21, 24]], "face": "d", "stay": True, "lines": [
            "Assistant: Giant Pokemon! In the fog! It's the story of the year, and all we have is film of FOG!",
            "Camera operator: But the meter's off the scale. Something here makes pictures out of nothing. Think what the boss could do with that!",
            "Assistant: We only need to catch whatever it is, and... Oh, not YOU again!",
            "Assistant: Fine! If we can't film a giant, we'll film you losing!"]}], "then": "event:dc_sp_crew"}]
_wo.person(35, 30, _say("Zorua", "(A little black tail whisks round the corner of the Center. Did something giggle?)", _look=CUB,
                        condition=[SP_CREW, "not:" + SP_JOY]))
_wo.ball(54, 40, "DUSK_STONE", "a Dusk Stone", "dc_item_swoods_1")
_wo.ball(32, 12, "RARE_CANDY", "a Rare Candy", "dc_item_swoods_2")
_wo.ball(50, 26, "REAPER_CLOTH", "a Reaper Cloth", "dc_item_swoods_3")
_wo.hide(17, 24, "BIG_MUSHROOM")
_wo.hide(54, 46, "ETHER")
_wo.hide(42, 11, "STAR_PIECE")
_JOBS = [(19, 20, "Leaves on the floor", "(You sweep out years and years of leaves. Zorua jumps in the pile. You sweep them out again.)"),
         (10, 16, "Dusty window", "(You wipe the window clean. Light! It's a pretty room, really.)"),
         (22, 16, "Old beds", "(You shake out the beds and find dry blankets. An old Audino bell was under one of them!)")]
_ZORUA = {"text": "Zorua", "action": "EVENT", "_look": CUB, "condition": ["not:dc_sp_zorua"], "event": {
        "lines": ["(Zorua turns into you, sticks out its tongue, and turns back again.)", "(It tugs at your bag. It wants to see the other islands!)",
                  "(Zoroark nuzzles it once, and nods to you.)"], "gift_pokemon": 570, "gift_level": 30, "flag": "dc_sp_zorua"}}
_wo.door("center", "center", "center", _room("alola", "PO_TOWN", "center", [
    (17, 18, [_do("Nurse Joy ", JOY, [SP_FOX] + TIDY, SP_DONE, [
        "Nurse Joy: It's shining! I've already called the mainland. The Islet's Pokemon Center is open again!",
        "Nurse Joy: Zoroark will keep the forest safe, with no more giants. Well, maybe one, on special days.",
        "Nurse Joy: This is from both of us. Thank you!"], gift_item={"RARE_CANDY": 2, "FULL_RESTORE": 3}, heal=True,
            travel="SPECTRALA_WOODS", land_floor=[1, 7, 13]),
        _say("Nurse Joy ", "Nurse Joy: Sweep up the leaves, wipe the window and shake out the beds. Then we'll have a Pokemon Center again!", _look=JOY,
             condition=[SP_FOX, "not:" + SP_DONE, _some_left(*TIDY)])]),
    (12, 17, [{"text": "Zoroark", "action": "EVENT", "_look": FOX, "condition": [SP_JOY, "not:" + SP_FOX], "_from_event": "dc_sp_zoroark",
               "event": {"lines": ["(Zoroark growls. The walls ripple like water...)"]}},
              _say("Zoroark", "Zoroark: Zorr...", "(It dips its head to you, very politely.)", _look=FOX, condition=[SP_FOX])]),
    (13, 18, _say("Zorua", "Zorua: Zoru! Zoru!", "(It giggles and hides behind Zoroark.)", _look=CUB, condition=[SP_FOX, "not:" + SP_DONE]))]
    + [(x, y, [_do(t, "unseen", [SP_FOX], f, [ln]), _say(t, "(Good as new.)", _look="unseen", no_tag=True, condition=[f])])
       for (x, y, t, ln), f in zip(_JOBS, TIDY)], title="Islet Pokemon Center", keep=False))
_wo.m["rooms"]["center"]["fog3d"] = {"color": [178, 190, 198], "near": 90, "far": 300}   # (none indoors)
_wo.m["rooms"]["center"]["scenes"] = [{"trigger": "enter", "condition": [SP_CREW, "not:" + SP_JOY], "flag": SP_JOY, "cast": [
    {"sheet": JOY[6:], "from": [15, 17], "path": [[15, 18]], "face": "d", "lines": [
        "Nurse Joy: Oh, a visitor! Welcome to our Pokemon Center. You look tired. Shall I...", "(She smiles, flickers like a candle, and is gone!)"]},
    {"sheet": JOY[6:], "from": [17, 21], "to": "player", "stay": True, "lines": [
        "Nurse Joy: Excuse me! Did you see her too? The nurse who isn't there?",
        "Nurse Joy: I'm Nurse Joy. A real one, I promise! This Center closed years ago, and I've come to find out why its lights still come on.",
        "Nurse Joy: Dust, leaves, broken lamps... Nobody's worked here for a very long time."]},
    {"sheet": CUB[6:], "from": [11, 17], "path": [[13, 18]], "face": "d", "stay": True, "lines": ["(Somebody giggles. A little Zorua peeks out from behind a bed!)"]},
    {"sheet": FOX[6:], "from": [10, 17], "path": [[12, 17]], "face": "r", "stay": True, "cry": 571, "lines": [
        "(A Zoroark leaps between you and the Zorua. Its eyes glow, and the whole room fills with fog!)",
        "Nurse Joy: So THAT'S who's been making the giants! It thinks we've come to take its home!"]}], "then": "event:dc_sp_zoroark"}]
_MISTY = _wo.done(route=True, split=True, fog3d=THICK)
# Once it is open again: the mist lifts, and the Center is a proper one, clean and tidy (Black 2's, as on the other islands)
_OPEN = dict(copy.deepcopy(_MISTY), fog3d=THIN)
_OPEN["rooms"]["center"] = _room("unova", "HUMILAU_CITY", "center", [
    (7, 10, {"text": "Nurse Joy", "action": "EVENT", "_look": JOY, "event": {"heal": True, "lines": [   # (a route's people know no HEAL)
        "Nurse Joy: Welcome to the Islet's Pokemon Center! Let me look after your Pokemon.", "Nurse Joy: There! All better. Mind the Zorua on your way out!"]}}),
    (4, 4, {"text": "Shop", "action": "SHOP", "_look": "sheet:b2_c79.png"}),
    (10, 13, _say("Audino", "Audino: Audi! Audino!", "(It's wearing the old bell you found.)", _look="mon:531")),
    (3, 12, _say("Zoroark", "Zoroark: Zorr...", "(It dips its head to you, very politely.)", _look=FOX)),
    (5, 13, _ZORUA)], title="Islet Pokemon Center", keep=False)(_MISTY["rooms"]["center"]["exits"]["v"])
_OPEN["rooms"]["center"]["fog3d"] = dict(_MISTY["rooms"]["center"]["fog3d"])
SPECTRALA_WOODS = dict(_MISTY, story_maps=[{"when": [SP_DONE], "map": _OPEN}])

# ================================================================================ 5. Torom Island and Torom Peak (BW128, D4 12-21)
# The island of Rotom: so many live here that the town built them a playground of appliances. But the lights go out every day at
# lunch, and the playground's empty: the TV crew's "lighting rig" up on the peak drinks the power line, and holds a Rotom too.
# Professor Oak is here to meet one, for his paper on Rotom's forms. Three cables to pull, one battle, and the Rotom come home.
TO_OAK, TO_PLANT, TO_CREW, TO_DONE = "dc_to_oak", "dc_to_plant", "dc_to_crew", "dc_to_done"
CABLES = ["dc_to_cable1", "dc_to_cable2", "dc_to_cable3"]
OAK, CHIEF, WORKER, ROTOM = "sheet:pt_ookido.png", "sheet:b2_c103.png", "sheet:b2_c67.png", "mon:479"
RED, GREY, BLACK = "The red cable: striped tape from a TV studio", "The grey cable: TOROM POWER", "The black cable: TOROM POWER"


def _cable(flag, *which):
    """One of the crew's clamps on a power line's tower: pull the one that doesn't belong."""
    return ({"text": "Strange cable", "action": "EVENT", "_look": "unseen", "condition": [TO_PLANT, "not:" + flag], "event": {
        "lines": ["(Three cables run up this tower, humming. You pull on the rubber gloves.)"], "quiz_flag": flag, "must_be_right": True,
        "quiz": [{"q": "Which cable doesn't belong here?", "options": list(which), "right": which.index(RED)}],
        "wrong": ["(That one says TOROM POWER on it. It should stay just where it is!)"],
        "after": ["(You unclip it. Pop! The humming stops, the red cable goes limp, and down in the town a row of lights comes on.)"]}},
            _say("Strange cable", "(Three cables run up this tower, humming. One of them doesn't look right... Better not touch it with bare hands!)",
                 _look="unseen", no_tag=True, condition=["not:" + TO_PLANT]),
            _say("Power tower", "(It hums softly, just as it should. The red cable lies there like a noodle.)", _look="unseen", no_tag=True, condition=[flag]))


_to = Map("TOROM_ISLAND", {"TOROM_PEAK": "^w"})
_dock(_to, 45, 50, "DECOLORE_FERRY")
_to.person(43, 42, _say("Porter", "Porter: Torom Island! Mix the letters up, and what do you get? ROTOM!",
                        "Porter: The Decolore Queen waits at the end of the dock. Her lights work, at least.", _look=STEWARD))
_to.person(48, 28,
           _do("Professor Oak", OAK, [], TO_OAK, [
               "Professor Oak: Well, well! {player_name}! What a place to meet you. I'm here to write a paper on Rotom.",
               "Professor Oak: Rotom love to slip into machines, and hundreds of them live on this island. So the town built them a playground!",
               "Professor Oak: Five appliances of their very own, up on the terrace. I came to meet them. But it's empty! And every day at lunch, the lights go out.",
               "Professor Oak: I don't believe the Rotom are to blame. Would you ask at the power plant? It's the big orange roof up the steps."]),
           _say("Professor Oak", "Professor Oak: The power plant is up the steps, under the big orange roof. I'll wait here with my notes!", _look=OAK,
                condition=[TO_OAK, "not:" + TO_PLANT]),
           _say("Professor Oak", "Professor Oak: Somebody's stealing the electricity? Rotom live on it. They must be getting hungry!",
                "Professor Oak: One tower stands by the playground, and the others are up on the peak. Do be careful!", _look=OAK,
                condition=[TO_PLANT, "not:" + TO_CREW]))
_to.person(65, 13,
           _say("Playground keeper", "Keeper: A plate for the microwave, one for the fan, the fridge, the washing machine and the mower. The Rotom had them all buzzing!",
                "Keeper: Then those TV people came to film them, and one Rotom never came back. The rest won't come down from the peak.",
                _look=WORKER, condition=["not:" + TO_CREW]),
           _say("Playground keeper", "Keeper: They're all back! Listen to that racket. Isn't it wonderful?",
                "Keeper: Got a Rotom of your own? Take it to an appliance. They're happy to share!", _look=WORKER, condition=[TO_CREW]))
_to.person(62, 13,
           _do("Professor Oak ", OAK, [TO_CREW], TO_DONE, [
               "Professor Oak: Look at them all! Now, the polite way to meet a Rotom... Excuse me! Would you kindly give me a shock?",
               "(ZZZAP!)",
               "Professor Oak: M-m-marvellous! Thank you very much! May I have another?",
               "(The Rotom you freed giggles so hard that it falls out of the air. Then it slips into the Professor's Poke Ball, all by itself.)",
               "Professor Oak: Well, bless my soul! It wants to help with the paper. And you've earned my thanks. Take these!"],
               gift_item={"MAGNET": 1, "RARE_CANDY": 3, "MAX_REVIVE": 2}, heal=True),
           _say("Professor Oak ", "Professor Oak: Five appliances, five forms, and five kinds of shock. I've tried them all! My hair may never lie flat again.",
                _look=OAK, condition=[TO_DONE]))
for _x, _y, _n, _f, _c in ((56, 14, "Microwave", "heat", "red"), (60, 10, "Electric fan", "fan", "yellow"), (65, 8, "Lawn mower", "mow", "purple"),
                           (69, 10, "Refrigerator", "frost", "blue"), (73, 14, "Washing machine", "wash", "green")):   # (Platinum's bolt plates)
    _to.person(_x, _y, _say(_n, "(A steel plate with a %s lightning bolt on it.)" % _c,
                            "(This is the %s's place. It was put away safely when the Rotom left.)" % _n.lower(), _look="unseen", no_tag=True, condition=["not:" + TO_CREW]),
               {"text": _n, "action": "EVENT", "_look": "mon:479:%s" % _f, "condition": [TO_CREW], "event": {"world": "rotom_room", "form": _f, "none": [
                   "(A Rotom has moved into the %s. It hums, winks at you, and does a loop.)" % _n.lower(), "(If you had a Rotom with you, it would let it have a go.)"]}}, on=True)
_to.person(67, 14,
           {"text": "Rotom", "action": "EVENT", "_look": ROTOM, "condition": [TO_DONE, "not:dc_to_rotom"], "event": {
               "lines": ["(A small Rotom keeps slipping in and out of your Pokedex. The screen says: LET'S GO!)", "Keeper: That one's taken a shine to you. Off you go, the pair of you!"],
               "gift_pokemon": 479, "gift_level": 30, "flag": "dc_to_rotom"}},
           _say("Rotom", "Rotom: Zzzt! Zzz-zzt!", "(It zips round your head three times and back to its friends.)", _look=ROTOM, condition=["dc_to_rotom"]))
_to.person(72, 7, *_cable(CABLES[0], GREY, BLACK, RED))
_to.person(38, 14, _say("Truck driver", "I brought new bulbs for the whole town. The bulbs aren't the trouble. It's the power!", _look="sheet:b2_c44.png",
                        condition=["not:" + TO_CREW]),
           _say("Truck driver", "Lights on, ovens on, music on. Now everybody wants bulbs!", _look="sheet:b2_c44.png", condition=[TO_CREW]))
_to.person(30, 28, _say("Townsman", "A Rotom got into our lawn mower once. It mowed the lawn, the carpet and Uncle Pete's hat.", _look="sheet:b2_c12.png"))
_to.person(52, 35, _say("Girl", "You can hear the peak hum at night. It's the towers! Dad says they carry power to three islands.", _look="sheet:b2_c9.png"))
_to.person(70, 38, _say("Sunbather", "The rock up there is orange because it's full of iron. Magnemite can't leave it alone!", _look="sheet:b2_c22.png"))
_to.sign(*_to.board(49, 43), "TOROM ISLAND", "Please be kind to the Rotom. They're only playing.")
_to.sign(*_to.board(45, 0), "TOROM PEAK", "Danger: high voltage! Ground-type Pokemon welcome.")
_to.sign(*_to.board(53, 15), "THE APPLIANCE PLAYGROUND", "For Rotom of all ages. Please don't unplug anything!")
_to.ball(16, 34, "CELL_BATTERY", "a Cell Battery", "dc_item_torom_1")
_to.ball(74, 21, "PP_UP", "a PP Up", "dc_item_torom_2")
_to.hide(11, 20, "PEARL")
_to.hide(60, 43, "STAR_PIECE")
_to.hide(50, 3, "AIR_BALLOON")
_to.door("center", "center", "center", _room("unova", "HUMILAU_CITY", "center", [
    (10, 11, _say("Audino", "Audino: Dino dino!", _look="mon:531")),
    (10, 12, [_say("Tourist", "The lights went out just as my Pokemon went into the machine. Nurse Joy did the rest by hand. She's amazing!",
                   _look="sheet:b2_c36.png", condition=["not:" + TO_CREW]),
              _say("Tourist", "Not one blackout all day! I kind of miss the candles.", _look="sheet:b2_c36.png", condition=[TO_CREW])]),
    (4, 15, _say("Cruise passenger", "I left my hair dryer plugged in. When I came back, it was drying the curtains and laughing.", _look="sheet:b2_c53.png"))]))
_to.door("cafe", "house", "diner", _room("kalos", "ANISTAR_CITY", "cafe", [
    (5, 3, {"text": "Diner owner", "action": "EVENT", "_look": "sheet:b2_c66.png", "event": {
        "lines": ["Owner: Welcome to the Blackout Diner! It's all cold food. We learned the hard way."],
        "stock": ["LEMONADE", "SODA_POP", "FRESH_WATER", "MOOMOO_MILK", "CASTELIACONE"]}}),
    (20, 3, _say("Regular", "Twelve o'clock sharp: click, and out go the lights. I eat lunch by feel.", _look="sheet:b2_c28.png"))], title="Blackout Diner"))
_to.door("cottage_e", "house", "cottage_e", _room("kalos", "SHALOUR_CITY", "house_bell", [
    (7, 5, _say("Grandmother", "They say the first Rotom came out of a toy robot, far away in Sinnoh. I leave our old radio on for them.", _look="sheet:b2_c29.png")),
    (4, 8, _say("Magnemite", "Magnemite: Bzzzt.", "(It's holding up the kitchen spoons.)", _look="mon:81"))]))
_to.door("cottage_w", "house", "cottage_w", _room("kalos", "CYLLAGE_CITY", "house_sea", [
    (5, 3, _say("Inventor", "I built the first playground plate from a drawing in an old notebook. The five colours are for the five motors.", _look="sheet:b2_c73.png")),
    (9, 4, {"text": "Inventor's partner", "action": "EVENT", "_look": "sheet:b2_c74.png", "event": {
        "lines": ["Partner: We sell what we don't blow up!"], "stock": ["MAGNET", "METAL_COAT", "UP_GRADE", "CELL_BATTERY", "QUICK_BALL", "TIMER_BALL"]}})]))
_to.door("cabin", "house", "cabin", _room("kalos", "COUMARINE_CITY", "house_song", [
    (8, 4, _say("Old sailor", "Pirates! They took a whole crate of my dried fish, off the back step. Little wet footprints, all the way to the water.",
                "They sail out by the two rocky islands. Officer Jenny's been after them for weeks.", _look="sheet:b2_c150.png")),
    (5, 8, _say("Helioptile", "Helioptile: Helio!", "(It spreads its frills in the window and dozes. The sailor says it came over from Kalos in a crate of lamps.)", _look="mon:694"))]))
_to.door("plant", "house", "plant", _room("alola", "BLUSH_MOUNTAIN", "plant", [
    (13, 10, [
        _do("Plant chief", CHIEF, [TO_OAK], TO_PLANT, [
            "Chief: You want to know about the blackouts? So do I! We make plenty of power. It just never reaches the town.",
            "Chief: Look at this. Three strange cables, clipped on to three of our towers! One by the playground, and two up on the peak.",
            "Chief: My crew can't get near the peak. The wild Pokemon there are starved for a spark. But you look like you can handle yourself.",
            "Chief: Here, rubber gloves. Pull those cables, and find out what's on the other end!"]),
        _say("Plant chief", "Chief: Not now, please! Half the town's in the dark, and nobody can tell me why!", _look=CHIEF, condition=["not:" + TO_OAK]),
        _say("Plant chief", "Chief: One cable by the playground, two up on the peak. Look at the foot of each tower. Wear the gloves!", _look=CHIEF,
             condition=[TO_PLANT, "not:" + TO_CREW]),
        _say("Plant chief", "Chief: A lighting rig that eats half an island's power? For a TV show? Hmm. That's an awful lot of light.",
             "Chief: Anyway, every lamp in town is on. You'd be welcome on my crew any day!", _look=CHIEF, condition=[TO_CREW])]),
    (7, 8, _say("Engineer", "This hall used to be louder. Then the Rotom left. I never thought I'd miss being laughed at by a toaster.", _look=WORKER)),
    (16, 12, _say("Electabuzz", "Electabuzz: Buzz-buzz!", "(It's wearing a tiny hard hat.)", _look="mon:125"))], title="Torom Power Plant"))
_to.m["rooms"]["plant"]["hidden"] = {}

# ---- Torom Peak: orange rock, dry grass and humming towers; the crew's rig on the main mast at the top
_pk = Map("TOROM_PEAK", {"TOROM_ISLAND": "vw"})
_pk.trainer(50, 43, "Scientist Volta", "d")
_pk.trainer(33, 38, "Poke Fan Rita", "d")
_pk.trainer(68, 33, "Engineer Ohm", "l")
_pk.trainer(30, 24, "Hiker Grit", "r")
_pk.person(23, 35, *_cable(CABLES[1], RED, GREY, BLACK))
_pk.person(61, 30, *_cable(CABLES[2], BLACK, RED, GREY))
_pk.person(45, 28,
           {"text": "Show assistant", "action": "EVENT", "_look": CREW, "condition": ["dc_to_caught", "not:" + TO_CREW], "_from_event": "dc_to_crew",
            "event": {"lines": ["Assistant: Back again? Fine! Lights, camera... Oh, who turned off the lights?"]}},
           _say("Lighting rig", "(A tangle of cables, a lot of dials, and hardly any lamps. Whatever it was for, it wasn't lighting.)", _look="unseen",
                no_tag=True, condition=[TO_CREW]))
_pk.person(47, 28, _say("Camera operator", "Camera operator: Don't look at me. I only carry the heavy things.", _look=CAMERA, condition=["dc_to_caught", "not:" + TO_CREW]),
           _say("Humming mast", "(Red cables run up the big mast to a strange machine. It's humming. It's far too strong to touch!)",
                "(Pull the three cables at the towers first.)", _look="unseen", no_tag=True, condition=["not:dc_to_caught"]))
_pk.m["scenes"] = [{"trigger": {"zone": [36, 20, 44, 28]}, "condition": CABLES + ["not:dc_to_caught"], "flag": "dc_to_caught", "cast": [
    {"sheet": CREW[6:], "from": [45, 28], "path": [[45, 28]], "face": "u", "stay": True, "look": [44, 31, None, 0, 30, 11], "lines": [
        "Assistant: No power on one. None on two. None on THREE! Somebody has pulled the plugs on our lighting rig!"]},
    {"sheet": CAMERA[6:], "from": [47, 28], "path": [[47, 28]], "face": "l", "stay": True, "look": [44, 31, None, 0, 30, 11], "lines": [
        "Camera operator: And the Rotom in the machine has stopped glowing. We'd nearly got the big reading!",
        "Camera operator: Enough electricity to wake up something REALLY old, that's what Malva... I mean, what our VIEWERS want."]},
    {"as": 0, "path": [[45, 28]], "face": "l", "stay": True, "lines": [
        "(Zzzt! A small Rotom is shut in a glass case on top of the machine. It looks at you with big eyes.)",
        "Assistant: You! It's always you! That Rotom is a... a guest star! It loves the camera!",
        "Assistant: Places, everybody! This time, YOU'RE the show!"]}], "then": "event:dc_to_crew"}]
_pk.person(41, 43, _say("Climber", "Nobody lives up here but Electric types. Rub your shoes on the carpet and you'll make friends for life.", _look="sheet:b2_c64.png"))
_pk.ball(54, 13, "THUNDER_STONE", "a Thunder Stone", "dc_item_tpeak_1")
_pk.ball(76, 27, "METAL_COAT", "a Metal Coat", "dc_item_tpeak_2")
_pk.ball(17, 42, "RARE_CANDY", "a Rare Candy", "dc_item_tpeak_3")
_pk.hide(38, 21, "NUGGET")
_pk.hide(70, 24, "ZINC")
_pk.hide(9, 40, "BIG_PEARL")
TOROM_PEAK = _pk.done(route=True, split=True)

# ================================================================================= 6. The Pirate Isles (BW129, D4 12-21)
# Four Pokemon their Trainers left behind have turned pirates: Croconaw, Azumarill, Octillery and Ducklett. Officer Jenny can't find
# their cove; it's on the resort island everyone knows. A double battle, a promise, the TV crew's job offer turned down with a face
# full of ink, a storm - and the pirates put to sea to save three Darumaka. They give everything back, and join the Coast Guard,
# whose boats then sail from every dock.
PI_IN, PI_CAVE, PI_MET, PI_GANG, PI_OFFER = "dc_pi_in", "dc_pi_cave", "dc_pi_met", "dc_pi_gang", "dc_pi_offer"
PI_STORM = "dc_pi_storm"
CLUES, GIVEN = ["dc_pi_clue1", "dc_pi_clue2", "dc_pi_clue3"], ["dc_pi_back1", "dc_pi_back2", "dc_pi_back3"]
JENNY, FISHER, SNACKS, FARMER = "sheet:oi_66.png", "sheet:b2_c150.png", "sheet:b2_c43.png", "sheet:b2_c49.png"
AZU, OCTI, DUCK = "mon:184", "mon:224", "mon:580"


def _robbed(name, look, clue, back, before, lost, still, thanks, after):
    """Someone the pirates took from: before you've met Officer Jenny, their clue, and their things brought back."""
    return (_say(name, before, _look=look, condition=["not:" + PI_IN]),
            _do(name, look, [PI_IN], clue, lost),
            _say(name, still, _look=look, condition=[clue, "not:" + PI_STORM]),
            _do(name, look, [PI_STORM, clue], back, thanks),
            _say(name, after, _look=look, condition=[back]))


_pi = Map("DECOLORE_PIRATE_ISLES")
_dock(_pi, 22, 90, "DECOLORE_FERRY")
_pi.person(20, 78, _say("Porter", "Porter: The Pirate Isles! They were only two nice islands with no name, until the pirates came.",
                        "Porter: They were aboard the Decolore Queen last night. They took the cakes, and nothing but the cakes.", _look=STEWARD, condition=["not:" + PI_DONE]),
           _say("Porter", "Porter: The pirates are the Coast Guard now? Then the captain can put the cakes back out!", _look=STEWARD, condition=[PI_DONE]))
_JENNY_ASKS = ["not:" + c for c in CLUES]
_pi.person(25, 73,
           _do("Officer Jenny", JENNY, [], PI_IN, [
               "Officer Jenny: Officer Jenny, Decolore police and Coast Guard! You've come at a bad time, I'm afraid. We have PIRATES.",
               "Officer Jenny: They've taken a fisherman's boat, a whole stall of beach snacks, and a farmer's fruit. And always such small things!",
               "Officer Jenny: They have a hidden cove. I've searched every little island on the chart, and it isn't on any of them.",
               "Officer Jenny: The three who were robbed are all on the resort island, over the boardwalk. Would you ask what they saw?"]),
           _say("Officer Jenny", "Officer Jenny: Webbed feet? Ink? Berries, picked one by one? What sort of pirates ARE they?",
                "Officer Jenny: And every trail leads to the dark rocks on that very island? But it's on all the maps! ...Of course. Who'd look there?", _look=JENNY,
                condition=CLUES + ["not:" + PI_GANG]),
           _say("Officer Jenny", "Officer Jenny: The fisherman, the snack seller and the fruit farmer: they're all over the boardwalk, on the resort island.", _look=JENNY,
                condition=[PI_IN, "not:" + PI_GANG, _some_left(*CLUES)]),
           _say("Officer Jenny", "Officer Jenny: That storm's getting worse. I can't take the launch out in this!", _look=JENNY, condition=[PI_GANG, "not:" + PI_STORM]),
           {"text": "Officer Jenny", "action": "EVENT", "_look": JENNY, "condition": [PI_STORM] + GIVEN + ["not:" + PI_DONE], "event": {"lines": [
               "Officer Jenny: The boat, the snacks and the fruit, all returned, with four very sorry faces. Thank you, {player_name}.",
               "Officer Jenny: And you four! You swim like nobody I've ever seen, and you're not afraid of any sea. My Coast Guard could use you.",
               "(Croconaw looks at Azumarill. Azumarill looks at Octillery. Ducklett is already wearing the hat.)",
               "Croconaw: ...Croco? Croconaw!",
               "Officer Jenny: You'll never be left behind again. That's a promise, from me. Welcome to the Decolore Coast Guard!",
               "Officer Jenny: They'll have a boat at every dock from now on. If you ever need a ride, just ask! And this is for you."],
               "gift_item": {"RARE_CANDY": 3, "NUGGET": 2, "SHELL_BELL": 1}, "heal": True, "flag": PI_DONE}},
           _say("Officer Jenny", "Officer Jenny: I saw it all from the dock! They went out in THAT, for three little Darumaka?",
                "Officer Jenny: Let them take back everything they stole, and say sorry. Then bring them here. I have an idea.", _look=JENNY,
                condition=[PI_STORM, "not:" + PI_DONE, _some_left(*GIVEN)]),
           {"text": "Officer Jenny", "action": "EVENT", "_look": JENNY, "condition": [PI_DONE, "not:decolore_officer_jenny"], "event": {
               "lines": ["Officer Jenny: My sea team's in fine shape. Croconaw's been asking for a rematch, you know. Shall we?"], "flag": "decolore_officer_jenny",
               "battle": {"name": "Officer Jenny", "class": "COAST GUARD", "sprite": "officer.png", "team": [580, 224, 184, 159], "levels": [62, 63, 63, 65],
                          "is_boss_battle": True, "rewards": {"balls": 6},
                          "dialogue": {"player_won": ["Officer Jenny: You'd make a fine officer! Croconaw thinks so too."],
                                       "player_lost": ["Officer Jenny: The sea's safe tonight! Come back any time."]}}}},
           _say("Officer Jenny", "Officer Jenny: No pirates, no storms, and somebody's polished my launch. I could get used to this!", _look=JENNY,
                condition=["decolore_officer_jenny"]))
_pi.person(56, 70, *_robbed("Fisherman", FISHER, CLUES[0], GIVEN[0],
    "Fisherman: My boat! It was right here last night. A boat can't just walk off!",
    ["Fisherman: Somebody took my boat in the night! And they left a Berry on the sand, as if to pay for it.",
     "Fisherman: I found these, too. Little webbed footprints, no bigger than a cookie. They went north, along the beach."],
    "Fisherman: Little webbed footprints, going north. What sort of pirate has webbed feet?",
    ["(Ducklett pulls the boat in by its rope, and bows until its beak is in the sand.)",
     "Fisherman: My boat! And you've scrubbed it, too? ...It never looked this good. All right. No hard feelings, little one!"],
    "Fisherman: That Ducklett comes by every morning and helps me with the ropes. I pay it in Berries!"))
_pi.person(49, 65, *_robbed("Snack seller", SNACKS, CLUES[1], GIVEN[1],
    "Snack seller: Closed! I've got nothing to sell. Somebody cleaned me out!",
    ["Snack seller: Every last corn dog! I ran after them, and PFFT! Something squirted me from behind a rock. Look at my apron. Ink!",
     "Snack seller: By the time I could see again, they were off toward the dark rocks up the hill."],
    "Snack seller: Ink all over my best apron, and a trail up to the dark rocks. I'm not going up there!",
    ["(Octillery holds out a clean, white, beautifully folded apron.)", "Snack seller: You washed it? Oh, come here, you silly thing! Next time you're hungry, just ASK."],
    "Snack seller: The stall's open again! Octillery waves the flag for me at lunchtime. Eight arms, you know."))
_pi.person(47, 65, {"text": "Snack stall", "action": "EVENT", "_look": "sheet:b2_c66.png", "condition": [GIVEN[1]], "event": {
    "lines": ["Stall cook: Beach snacks! Get them while they're hot!"], "stock": ["LEMONADE", "SODA_POP", "CASTELIACONE", "MOOMOO_MILK", "SITRUS_BERRY"]}})
_pi.person(73, 40, *_robbed("Fruit farmer", FARMER, CLUES[2], GIVEN[2],
    "Fruit farmer: Two rows of Sitrus trees, and not one Berry left. Who does such a thing?",
    ["Fruit farmer: They picked every Berry I had, and very neatly, too. Only the ripe ones! I'd have hired them, if they'd asked.",
     "Fruit farmer: I heard them singing on the way down. A bubbly sort of voice. It came from that hollow, in the middle of the rocks."],
    "Fruit farmer: The singing came from the hollow in the middle of the rocks. There's nothing in there but a cave nobody uses.",
    ["(Azumarill puts down a basket of Berries, and starts watering the trees without being asked.)",
     "Fruit farmer: Well, I never! You've picked, you've watered... Can you start on Monday?"],
    "Fruit farmer: Azumarill sings to the trees. I've never had Berries this big!"))
_pi.person(_pi.g["doors"]["cave"][0], _pi.g["doors"]["cave"][1] + 1,
           _do("Ducklett", DUCK, CLUES, PI_CAVE, [
               "(You tell it what you know. Webbed footprints. Ink. A bubbly voice, singing in this very hollow.)",
               "Ducklett: ...Duck.", "(It gulps, drops the corn dog it was hiding behind its back, and runs into the cave.)"]),
           _say("Ducklett", "Ducklett: Duck. Duck-duck.", "(It's standing right in front of the cave, looking very hard at the sky. Nothing to see here, it says.)", _look=DUCK,
                condition=["not:" + PI_CAVE, _some_left(*CLUES)]), on=True)
_pi.trainer(44, 30, "Pirate Bart", "r")
_pi.trainer(68, 20, "Black Belt Reef", "l")
_pi.trainer(44, 69, "Swimmer Isla", "r")
_pi.trainer(77, 58, "Sailor Dexter", "l")
_pi.person(60, 62, _say("Holidaymaker", "I come here every summer. It's on every map, and in every guidebook. What secrets could it have?", _look="sheet:b2_c36.png"))
_pi.person(13, 79, _say("Launch pilot", "She's the fastest launch in the islands. But not in a storm. Nobody goes out in a Decolore storm!", _look="sheet:b2_c75.png"))
_pi.sign(*_pi.board(26, 77), "DECOLORE COAST GUARD", "Lost at sea? Shout! East over the boardwalk: the resort.")
_pi.sign(*_pi.board(56, 66), "THE RESORT ISLAND", "On every map! North: the dark rocks. (Nothing to see there.)")
_pi.sign(*_pi.board(48, 48), "Somebody has written on this sign, in ink:", "\"NO PIRATS HEER\"")
_pi.ball(55, 13, "DAMP_ROCK", "a Damp Rock", "dc_item_pirate_1")
_pi.ball(76, 36, "WAVE_INCENSE", "a Wave Incense", "dc_item_pirate_2")
_pi.ball(38, 38, "RARE_CANDY", "a Rare Candy", "dc_item_pirate_3")
_pi.hide(10, 72, "PEARL")
_pi.hide(62, 34, "NUGGET")
_pi.hide(80, 45, "BIG_PEARL")
_pi.door("cabin", "house", "coast_guard", _room("kalos", "CAMPHRIER_TOWN", "treats", [
    (3, 3, [_say("Coast Guard clerk", "Stolen: one boat, one stall of snacks, two rows of Berries. Left behind: one Berry, one feather, one very small thank-you note.",
                 _look="sheet:b2_c70.png", condition=["not:" + PI_DONE]),
            _say("Coast Guard clerk", "Our four new officers eat a lot. But we've had no crime at all since we hired the criminals!", _look="sheet:b2_c70.png", condition=[PI_DONE])]),
    (9, 8, _say("Herdier", "Herdier: Woof!", "(It's guarding the biscuit tin.)", _look="mon:507"))], title="Coast Guard Station"))
_pi.door("center", "center", "center", _room("unova", "HUMILAU_CITY", "center", [
    (7, 10, {"text": "Nurse Joy", "action": "EVENT", "_look": JOY, "event": {"heal": True, "lines": [   # (a route's people know no HEAL)
        "Nurse Joy: Welcome to the resort's Pokemon Center! Let me look after your Pokemon.", "Nurse Joy: There! All better. Enjoy the beach!"]}}),
    (4, 4, {"text": "Shop", "action": "SHOP", "_look": "sheet:b2_c79.png"}),
    (10, 13, _say("Audino", "Audino: Dino dino!", _look="mon:531")),
    (3, 12, _say("Young traveller", "A Trainer I met left her Pokemon here because it lost a battle. Who DOES that? It was gone by morning, poor thing.", _look="sheet:b2_c13.png")),
    (4, 15, [_say("Darumaka's Trainer", "Our Darumaka went to play on the beach, all three of them. They wouldn't take a raft out in this weather... would they?",
                  _look="sheet:b2_c10.png", condition=["not:" + PI_STORM]),
             _say("Darumaka's Trainer", "Our Darumaka are home! They won't stop doing Croconaw's salute.", _look="sheet:b2_c10.png", condition=[PI_STORM])])], keep=False))
_pi.door("cottage_e", "house", "cottage_e", _room("kalos", "SNOWBELLE_CITY", "house_trade", [
    (3, 7, _say("Retired pirate", "I was a pirate myself, once. For a whole weekend! My treasure's still out there. A chart in a bottle, for the island where the flowers grow tall.",
                _look="sheet:b2_c45.png")),
    (9, 4, _say("Grandson", "Grandpa's chart is real! He drew it. He just can't remember where he threw the bottle.", _look="sheet:b2_c10.png"))]))
_pi.door("cottage_w", "house", "cottage_w", _room("kalos", "DENDEMILLE_TOWN", "house_dex", [
    (4, 4, _say("Resort painter", "The rocks up the hill are nearly purple at sunset. I hear singing up there sometimes. Lovely voice.", _look="sheet:b2_c17.png"))]))

_MEET = {"trigger": "enter", "condition": [PI_CAVE, "not:" + PI_MET], "flag": PI_MET, "cast": [
    {"sheet": DUCK, "from": [18, 9], "path": [[18, 12], [16, 13]], "face": "r", "stay": True, "look": [19, 14], "lines": ["Ducklett: Duck! Duck-duck-DUCK!"]},
    {"sheet": CROC, "from": [21, 11], "path": [[19, 11]], "face": "u", "stay": True, "cry": 159, "look": [19, 14], "lines": [
        "Croconaw: CROCO!", "(So these are the pirates of Decolore! Not one of them comes up to your shoulder.)"]},
    {"sheet": AZU, "from": [23, 11], "path": [[21, 11]], "face": "l", "stay": True, "look": [19, 14], "lines": [
        "(Azumarill acts it out: a Trainer. A battle, lost. A dock, and a boat sailing away without them.)",
        "(Four Pokemon, left behind for four silly reasons. So they made a crew of their own.)"]},
    {"sheet": OCTI, "from": [18, 13], "path": [[17, 12]], "face": "r", "stay": True, "look": [19, 14], "lines": [
        "(Croconaw folds its arms. If you win, they'll listen to you. If they win, you wash the dishes. Two against two!)"]}],
    "then": "event:dc_pi_gang"}
_OFFER = {"trigger": {"zone": [14, 8, 24, 15]}, "condition": [PI_GANG, "not:" + PI_OFFER, "not:" + PI_STORM], "flag": PI_OFFER, "cast": [   # (the TV crew tries to hire them)
    {"sheet": CREW[6:], "from": [18, 8], "to": "player", "stay": True, "lines": [
        "Assistant: Pirates! Real ones! Oh, and you. Well, never mind you.",
        "Assistant: My dears, how would you like to be on TV? All you can eat! You'd only have to find us a few old stones. The kind that glow.",
        "Assistant: And if one's under somebody's house, just dig!"]},
    {"you": [], "look": "you", "cry": 224, "lines": [
        "(The pirates look at the crew. They look at you. They think of the promise they've only just made.)",
        "Octillery: Octi... PFFFFT!", "Assistant: My HAIR! My CAMERA! That's INK! Cut! CUT!"]},
    {"as": 0, "leave": [18, 8], "lines": ["(The Holo Caster News crew runs for it, black from head to foot.)",
                                          "(Four pirates laugh until they have to sit down. Then, outside, the wind begins to howl...)"]}]}


def _cove(out):
    """The pirates' cove: Ultra Moon's Sandy Cave, whole, its dry north shore walked."""
    rows = [list("c" * 40) for _ in range(40)]
    for y, (a, b) in {8: (17, 19), 9: (17, 19), 10: (17, 24), 11: (17, 23), 12: (17, 20), 13: (16, 18), 14: (15, 18), 15: (14, 17)}.items():
        rows[y][a:b + 1] = "." * (b + 1 - a)
    rows[7][17:20] = "^^^"
    gang = lambda look, name, *lines: _say(name, *lines, _look=look, condition=[PI_GANG, "not:" + PI_DONE])
    people = {
        (19, 11): [{"text": "Croconaw", "action": "EVENT", "_look": CROC, "condition": [PI_MET, "not:" + PI_GANG], "_from_event": "dc_pi_gang",
                    "event": {"lines": ["Croconaw: Croco!", "(It slaps its chest. It wants its battle!)"]}},
                   {"text": "Croconaw", "action": "EVENT", "_look": CROC, "condition": [PI_GANG, "not:" + PI_STORM], "event": {
                       "lines": ["(Out past the cave mouth, thunder. Then a small voice, and another. Three Darumaka on three little rafts, out in the storm!)",
                                 "(Croconaw doesn't wait. It dives in, and looks back at you: which way?)"], "minigame": "storm_rescue", "win_flag": PI_STORM,
                       "won": ["(One, two, three Darumaka, wet and safe on the sand! They cling to Croconaw and won't let go.)",
                               "(The four pirates look at each other. Then at the boat, the snacks and the fruit piled up behind them.)",
                               "Croconaw: ...Croco.", "(It wants to give everything back, and say sorry. It would like you to come along.)"]}},
                   _say("Croconaw", "Croconaw: Croco, croconaw!", "(It's got the boat, the snacks and the fruit all ready. To the fisherman, the snack seller and the farmer!)", _look=CROC,
                        condition=[PI_STORM, "not:" + PI_DONE])],
        (21, 11): gang(AZU, "Azumarill", "Azumarill: Maril...", "(It hums a sad little song. Its Trainer went off without it on the day it evolved.)"),
        (17, 12): gang(OCTI, "Octillery", "Octillery: Octi!", "(It writes on the rock, in ink: LOST ONE BATTLE. LEFT ON BEACH.)"),
        (16, 13): gang(DUCK, "Ducklett", "Ducklett: Duck!", "(It wouldn't evolve, so it was left on a dock. It's far too proud to say that it still looks for the boat.)"),
        (23, 10): [_say("Pirate treasure", "(A boat's rope, crates of snacks, baskets of fruit... and a cake with DECOLORE QUEEN on it. Only one slice is gone.)", _look="unseen",
                        no_tag=True, condition=["not:" + PI_STORM]),
                   _say("Empty corner", "(Everything's gone back where it belongs. Somebody has swept.)", _look="unseen", no_tag=True, condition=[PI_STORM])]}
    for x, y in people:
        rows[y][x] = "N"
    return {"theme": "room", "title": "Pirates' Cove", "art": ["".join(r) for r in rows], "exits": {"^": out},
            "people": [people[k] for k in sorted(people, key=lambda q: (q[1], q[0]))], "scenes": [_MEET, _OFFER],
            "roofs": {"_picture": {"f": "sm_ground/A_SANDY_CAVE.png", "at": [0, 0], "px": 32}, "_buildings_in_picture": True, "_signs_in_picture": True}}


_pi.door("cave", "cave", "cove", _cove)
_guard(_to, 49, 47)
_guard(_pi, 25, 86)
TOROM_ISLAND = _to.done(split=True)
DECOLORE_PIRATE_ISLES = _pi.done(route=True, split=True)

# ================================================================================= 7. Wayfarer Island (BW130, D5a 12-21)
# The flying Pokemon's rest stop on their long way over the sea. Every Metapod in the meadow is hatching, and when the wind turns the
# Butterfree leave; one sleepy Caterpie will be left behind. Berries, a swing through the trees, an angry Ursaring - it evolves twice,
# the second time to free its flock from the TV crew's net - and then it's time to say goodbye.
WA_IN, WA_FRIEND, WA_SWING, WA_URSA, WA_CREW, WA_DONE = "dc_wa_in", "dc_wa_friend", "dc_wa_swing", "dc_wa_ursa", "dc_wa_crew", "dc_wa_done"
ORANS = ["dc_wa_berry1", "dc_wa_berry2", "dc_wa_berry3"]
WATCHER, CATER, METAPOD, FREE = "sheet:b2_c53.png", "mon:10", "mon:11", "mon:12"

_wa = Map("WAYFARER_ISLAND")
_dock(_wa, 39, 94, "DECOLORE_FERRY")
_wa.person(37, 82, _say("Porter", "Porter: Wayfarer Island! Everything with wings stops here to rest. Swanna, Swablu, Altaria... and the Butterfree!",
                        "Porter: They cross the whole ocean, you know. And I complain about the stairs!", _look=STEWARD))
_guard(_wa, 43, 84)
_wa.person(39, 63,
           _do("Migration watcher", WATCHER, [], WA_IN, [
               "Watcher: Shh! Look at the meadow. Every Metapod on the island is hatching. When the wind turns, the Butterfree all leave together.",
               "Watcher: But that one down there, by the flowers, is still a Caterpie. It keeps falling asleep! If it doesn't grow up soon, it'll be left behind.",
               "Watcher: It won't come near me. It's shy, and it's hungry. There are Oran Berries in the grove, over to the east. Three ought to do it!"]),
           _say("Migration watcher", "Watcher: The Oran grove is east of here, past the yellow flowers. That Caterpie would love three ripe ones.", _look=WATCHER,
                condition=[WA_IN, "not:" + WA_FRIEND]),
           _say("Migration watcher", "Watcher: It ate from your hand? It's never done that! It went up to the wood, to the northwest. It wants to show you something.", _look=WATCHER,
                condition=[WA_FRIEND, "not:" + WA_URSA]),
           _say("Migration watcher", "Watcher: A Metapod already! And just in time. The flock is up on the lookout, waiting for the wind.",
                "Watcher: There were some TV people carrying a very big net up there, too. What would they want with a net?", _look=WATCHER,
                condition=[WA_URSA, "not:" + WA_CREW]),
           _say("Migration watcher", "Watcher: The wind's turning! Go on, up to the edge of the lookout. You don't want to miss this!", _look=WATCHER,
                condition=[WA_CREW, "not:" + WA_DONE]),
           _say("Migration watcher", "Watcher: I've watched them go for twenty years, and I still cry. They'll be back. They always come back.", _look=WATCHER,
                condition=[WA_DONE]))
_wa.person(36, 61, _say("Caterpie", "(It peeps out from under a leaf, and ducks back in. Its tummy is rumbling.)", _look=CATER, condition=["not:" + WA_IN]),
           _say("Caterpie", "(It hides behind a flower. The flower is much too small. If only you had something good to eat...)", _look=CATER,
                condition=[WA_IN, "not:" + WA_FRIEND, {"any": ["not:" + o for o in ORANS]}]),
           {"text": "Caterpie", "action": "EVENT", "_look": CATER, "condition": ORANS + ["not:" + WA_FRIEND], "event": {"flag": WA_FRIEND, "lines": [
               "(You sit down in the flowers, put the three Oran Berries on the grass, and wait. You don't move at all.)",
               "(One eye. Then two. Then... munch, munch, munch!)", "Caterpie: Cater... pie!",
               "(It climbs up your sleeve and rubs its cheek on yours. Then it points up the hill, to the wood, and sets off as fast as it can.)"]}})
for _i, (_x, _y) in enumerate(((58, 51), (63, 51), (68, 51))):   # (three of the grove's own trees)
    _wa.person(_x, _y, _say("Oran tree", "(An Oran tree, heavy with blue Berries.)", _look="unseen", no_tag=True, condition=["not:" + WA_IN]),
               _do("Oran tree ", "unseen", [WA_IN], ORANS[_i], [("(You picked a ripe Oran Berry. It's bigger than a Caterpie's head!)",
                                                                  "(You shook the tree. Three hard ones, two that a Bidoof has nibbled... and one perfect, ripe Oran Berry!)",
                                                                  "(The best one is right at the top. You climb up, and pick a perfect Oran Berry.)")[_i]]),
               _say("Oran tree", "(Plenty left for everybody else.)", _look="unseen", no_tag=True, condition=[ORANS[_i]]), on=True)
_wa.person(31, 34,
           {"text": "Caterpie", "action": "EVENT", "_look": CATER, "condition": [WA_FRIEND, "not:" + WA_SWING], "event": {
               "lines": ["(Caterpie shoots a string up to a branch, and hangs there, swinging. It looks at the next tree. Then it looks at you.)", "(It wants to train! Tell it when to let go.)"],
               "minigame": "string_swing", "win_flag": WA_SWING,
               "won": ["(Six trees in a row! Caterpie takes a bow, and falls over.)", "(It scampers off up the path, still looking for higher branches...)"]}},
           _say("Marks in the grass", "(Something very small has been practising something very hard here.)", _look="unseen", no_tag=True, condition=[WA_SWING]))
_wa.person(27, 27, _say("Clawed tree", "(Claw marks, as long as your arm. This is an Ursaring's wood.)", _look="unseen", no_tag=True))
_wa.person(24, 23,
           {"text": "Ursaring", "action": "EVENT", "_look": "mon:217", "condition": ["dc_wa_ursa_met", "not:" + WA_URSA], "_from_event": "dc_wa_ursa",
            "event": {"lines": ["Ursaring: Grrrr!", "(Caterpie is still behind you, shaking. But it isn't running away.)"]}},
           _say("Ursaring", "(It's sitting with its back against a rock, eating an Oran Berry in tiny bites. It waves you by.)", _look="mon:217", condition=[WA_URSA]))
_wa.person(56, 23,
           {"text": "Show assistant", "action": "EVENT", "_look": CREW, "condition": ["dc_wa_caught", "not:" + WA_CREW], "_from_event": "dc_wa_crew",
            "event": {"lines": ["Assistant: Back again? Hold the net! Hold the NET! Honestly, do I have to do everything?"]}})
_wa.person(60, 23, _say("Camera operator", "Camera operator: Two hundred tiny cameras, and I had to put all the batteries in.", _look=CAMERA, condition=["dc_wa_caught", "not:" + WA_CREW]))
_wa.m["scenes"] = [
    {"trigger": {"zone": [20, 23, 27, 27]}, "condition": [WA_SWING, "not:dc_wa_ursa_met"], "flag": "dc_wa_ursa_met", "cast": [
        {"sheet": CATER, "from": [23, 26], "path": [[23, 24]], "face": "u", "stay": True, "lines": [
            "(Caterpie has climbed on to a big brown rock, to look for the next branch. The rock is warm. The rock is... snoring.)"]},
        {"sheet": "mon:217", "from": [24, 23], "path": [[24, 23]], "face": "d", "stay": True, "cry": 217, "shake": True, "lines": [
            "Ursaring: GRRRAAAAR!", "(It's an Ursaring, and somebody has just woken it up!)"]},
        {"as": 0, "path": [[25, 26]], "face": "u", "stay": True, "lines": ["(Caterpie hides behind your shoe.)"]}], "then": "event:dc_wa_ursa"},
    {"trigger": {"zone": [52, 20, 62, 27]}, "condition": [WA_URSA, "not:dc_wa_caught"], "flag": "dc_wa_caught", "cast": [
        {"sheet": CREW[6:], "from": [56, 23], "path": [[56, 23]], "face": "d", "stay": True, "look": [58, 27, None, 0, 30, 11], "lines": [
            "Assistant: A little higher with the net! We want every single Butterfree. One tiny camera each, and off they go!"]},
        {"sheet": CAMERA[6:], "from": [60, 23], "path": [[60, 23]], "face": "l", "stay": True, "look": [58, 27, None, 0, 30, 11], "lines": [
            "Camera operator: Remind me why, Boss?",
            "Assistant: They fly along something OLD, under the sea. They can feel it. They'll lead us right to where it sleeps... I mean, it's a NATURE show!"]},
        {"sheet": METAPOD, "from": [58, 25], "path": [[58, 25]], "face": "u", "stay": True, "look": [58, 27, None, 0, 30, 11], "lines": [
            "(Metapod plants itself in front of the net. It's as hard as a rock, and it isn't going to move.)",
            "Assistant: What IS that? A bean? Oh, it's YOU again! Drop the net, roll the cameras. Get them!"]}], "then": "event:dc_wa_crew"},
    {"trigger": {"zone": [50, 15, 63, 21]}, "condition": [WA_CREW, "not:dc_wa_gone"], "flag": "dc_wa_gone", "cast":
        [{"sheet": FREE, "from": [58, 24], "path": [[58, 20]], "face": "d", "stay": True, "air": 6.4, "cry": 12, "look": [57, 19, None, 0, 24, 13], "lines": [
            "(The wind turns. Down in the meadow, hundreds of wings open at once.)"]}] +
        [{"sheet": FREE, "from": [x, y], "path": [[x + dx, 3]], "fly": True, "face": "u", "stay": True, "concurrent": k > 0, "air": [a, a + 4], "no_shadow": True}
         for k, (x, y, dx, a) in enumerate(((60, 40, -3, 8), (54, 33, 1, 9), (62, 31, -1, 8.4), (66, 36, -2, 9.6), (50, 35, 4, 9.8), (57, 30, 1, 10.4), (56, 38, 3, 7.8), (52, 30, 3, 7.4),
                                               (64, 40, -3, 10.2), (48, 39, 5, 8.8), (59, 35, 0, 9.4), (53, 41, 2, 10.6), (61, 37, 1, 7.6), (68, 32, -4, 8.8)))] +
        [{"as": 0, "path": [[58, 20]], "fly": True, "face": "d", "stay": True, "air": 6.4, "look": [57, 19, None, 0, 24, 13], "lines": [
            "(Butterfree looks up at its flock. Then it looks at you, and doesn't move.)",
            "(You tell it that it's strong, and brave, and very good at swinging. And that the sky is waiting. Go on!)",
            "Butterfree: Free... FREE!"]},
         {"as": 0, "path": [[58, 20], [57, 5]], "fly": True, "face": "u", "stay": True, "air": [6.4, 12], "lines": ["(It flies once round your head, and then up, and up, until you can't tell it from the others.)"]}],
     "then": "event:dc_wa_done"}]
_wa.trainer(46, 41, "Bird Keeper Ty", "l")
_wa.trainer(35, 63, "Bug Catcher Nat", "r")
_wa.trainer(33, 29, "Ranger Fern", "d")
_wa.trainer(60, 60, "Backpacker Jo", "u")
_wa.person(30, 73, _say("Painter", "I've painted this meadow every year since I was six. It's never the same yellow twice.", _look="sheet:b2_c17.png"))
_wa.person(57, 72, _say("Little girl", "Metapod doesn't DO anything. I've watched it all day. Then I blinked, and it was a Butterfree!", _look="sheet:b2_c9.png"))
_wa.person(64, 57, _say("Berry picker", "Take what you need, and leave some for the birds. That's the only rule in this grove.", _look="sheet:b2_c49.png"))
_wa.sign(*_wa.board(44, 83), "WAYFARER ISLAND", "A rest stop for wings of all sizes. Please walk around the Metapod.")
_wa.sign(*_wa.board(43, 48), "NORTH: the high meadow", "Left: the wood. Right: the lookout.")
_wa.sign(*_wa.board(34, 34), "URSARING'S WOOD", "It naps at the end of the path. Please, PLEASE don't wake it.")
_wa.sign(*_wa.board(58, 31), "THE LOOKOUT", "The Butterfree leave from here when the wind turns.")
_wa.ball(17, 41, "SHINY_STONE", "a Shiny Stone", "dc_item_wayfarer_1")
_wa.ball(64, 41, "RARE_CANDY", "a Rare Candy", "dc_item_wayfarer_2")
_wa.ball(44, 13, "LEAF_STONE", "a Leaf Stone", "dc_item_wayfarer_3")
_wa.hide(27, 24, "BIG_MUSHROOM")
_wa.hide(62, 17, "STAR_PIECE")
_wa.hide(16, 72, "PEARL")
_wa.door("center", "center", "center", _room("unova", "HUMILAU_CITY", "center", [
    (7, 10, {"text": "Nurse Joy", "action": "EVENT", "_look": JOY, "event": {"heal": True, "lines": [   # (a route's people know no HEAL)
        "Nurse Joy: Welcome to Wayfarer's Pokemon Center! Wings, wheels or feet, everybody rests here.", "Nurse Joy: There! All better. Fly safely!"]}}),
    (4, 4, {"text": "Shop", "action": "SHOP", "_look": "sheet:b2_c79.png"}),
    (10, 13, _say("Swablu", "Swablu: Swa... blu.", "(It's asleep on the counter. Everybody thinks it's a cushion.)", _look="mon:333")),
    (3, 12, _say("Traveller", "Swanna flew over our ship all night, in a perfect V. The one in front was snoring, I'm sure of it.", _look="sheet:b2_c13.png")),
    (4, 15, _say("Photographer", "A pink-winged visitor from Kalos landed on my hat this morning. Vivillon! Nobody knows how it got so far from home.", _look="sheet:b2_c20.png"))], keep=False))
_wa.door("cabin", "house", "hut", _room("kalos", "LAVERRE_CITY", "house_gaddy", [
    (6, 6, _say("Old watcher", "Forty flocks I've counted out, and forty I've counted in. My logbook's thicker than a Snorlax's lunch.", _look="sheet:b2_c28.png")),
    (3, 10, _say("Migration logbook", "(Page after page of tiny drawings. At the bottom of every one: \"All safely away.\")", _look="unseen", no_tag=True)),
    (9, 12, _say("Watcher's grandson", "Grandpa says they fly along a line in the sea that only they can feel. It goes right past the islands, and on to who knows where!", _look="sheet:b2_c8.png"))],
    title="Migration Hut"))
WAYFARER_ISLAND = _wa.done(route=True, split=True)

# ================================================================================= 8. Capacia Island (BW131-133, D5b 12-21)
# The largest island: one long path from port to port. In the southern meadow two friends have quarrelled over a bitter fruit and a shy
# Dunsparce. On the parched heights Gemma is looking for Jirachi, who can bring the lake back; the star reporter herself, Malva, wants
# that wish for her story. And in the far port everybody has gone very strange: a ship from the stars has lost one small round part.
CA_IN, CA_IRIS, CA_FRUIT, CA_SORRY = "dc_ca_in", "dc_ca_iris", "dc_ca_fruit", "dc_ca_sorry"
CA_DUN = ["dc_ca_dun1", "dc_ca_dun2", "dc_ca_dun3"]
CA_GEMMA, CA_STONE, CA_WAKE, CA_MET, CA_MALVA, CA_WISH = "dc_ca_gemma", "dc_ca_stone", "dc_ca_wake", "dc_ca_met", "dc_ca_malva", "dc_ca_wish"
CA_PORT, CA_SHIP, CA_PART, CA_DONE = "dc_ca_port", "dc_ca_ship", "dc_ca_part", "dc_ca_done"
IRIS, CILAN, DUN, GEMMA, JIRACHI, BEHEEYEM = "sheet:b2_c355.png", "sheet:b2_c85.png", "mon:206", "sheet:b2_c21.png", "mon:385", "mon:606"
MALVA = "sheet:dc_malva.png"
SHIP = "sheet:dc_beheeyem_ship.png"   # (Megalo Tower's glowing top, rendered: decolore_map_tools/ship_sheet.py)


def _sneak(n, before, hint, q, options, right, wrong, after):
    """One of the Dunsparce's hiding places: get closer the right way, or it's off with a Screech."""
    return {"text": "Dunsparce", "action": "EVENT", "_look": DUN, "condition": [before, "not:" + CA_DUN[n]], "event": {
        "lines": [hint], "quiz_flag": CA_DUN[n], "must_be_right": True, "quiz": [{"q": q, "options": options, "right": options.index(right)}],
        "wrong": [wrong], "after": after}}


# ---- the southern dock and the meadow
_ca = Map("CAPACIA_ISLAND", {"CAPACIA_HEIGHTS": "^w"})
_dock(_ca, 45, 58, "DECOLORE_FERRY")
_ca.person(43, 45, _say("Porter", "Porter: Capacia Island, the largest of them all! One long path runs from this port to the other.",
                        "Porter: The Decolore Queen will sail round and meet you there. I do so love a head start.", _look=STEWARD,
                        condition=["not:" + CA_SORRY]),
           _say("Porter", "Porter: Two people came down here to say they're friends again. I hadn't asked! But I was very glad to hear it.", _look=STEWARD, condition=[CA_SORRY]))
_guard(_ca, 50, 50)
_ca.person(33, 28,
           _do("Cilan", CILAN, [], CA_IN, [
               "Cilan: Good evening, or morning! Forgive me. Without company, all the hours taste the same.",
               "Cilan: Iris and I were walking to the far port together. Then a shy little Dunsparce came out of the flowers, and I ran up to greet it.",
               "Cilan: It used Screech, and it was gone! She said I'd scared it. So I gave her a fruit to say sorry... and it was BITTER. She thinks I did it on purpose!",
               "Cilan: Now she's in the flower meadow, over to the east, and she won't speak to me."]),
           _say("Cilan", "Cilan: Iris is in the meadow, to the east. I'd go myself, but I seem to make things worse. A bitter aftertaste!", _look=CILAN,
                condition=[CA_IN, "not:" + CA_IRIS]),
           _say("Cilan", "Cilan: She misses me too? Then it must be the perfect fruit this time. It's this tree here... but which branch did that bitter one come from?", _look=CILAN,
                condition=[CA_IRIS, "not:" + CA_FRUIT]),
           _do("Cilan", CILAN, [CA_FRUIT], CA_SORRY, [
               "Cilan: From the sunny side! Of course. The ones in the shade weren't ripe yet. What a lovely, simple answer!",
               "(You walk over to the meadow together. Cilan holds out the fruit. At the very same moment, Iris holds out a bunch of flowers.)",
               "Iris: I'm sorry I...", "Cilan: I'm sorry I...", "(They both start to laugh. The Dunsparce wakes up, looks at them, and goes back to sleep.)",
               "Iris: It's sweet! It's the sweetest thing I've ever eaten! Here, {player_name}, you have some too.",
               "Cilan: Friendship: tart at first, with a sweet, sweet finish! Do walk the whole path, my friend. The heights are dry these days, but the view is still superb."],
               gift_item={"SITRUS_BERRY": 5, "LUM_BERRY": 3, "RARE_CANDY": 2}, heal=True),
           _say("Cilan", "Cilan: My brothers will be on Paladin Island later on. I shall bring them a basket from the sunny side.", _look=CILAN, condition=[CA_SORRY]))
_ca.person(59, 29,
           _say("Iris", "Iris: Shh! I'm waiting for a Dunsparce. I saw it! It was so cute, with its tiny little wings.", _look=IRIS, condition=["not:" + CA_IN]),
           _say("Iris", "Iris: Cilan sent you? Hmph! He ran straight at that Dunsparce, and then he gave me a bitter fruit. What a little kid!",
                "Iris: It's still here in the flowers somewhere. If somebody could get close to it QUIETLY...", _look=IRIS, condition=[CA_IN, "not:" + CA_DUN[2]]),
           _do("Iris", IRIS, [CA_DUN[2]], CA_IRIS, [
               "(The Dunsparce has followed you. It sniffs at Iris's shoes, climbs into her lap, and goes to sleep.)",
               "Iris: Ohhh! It's so warm! ...I wish Cilan could see this.",
               "Iris: He's always there, you know? He cooks, and he talks too much, and... it's no fun being cross all by myself.",
               "Iris: But I'm not going to say sorry FIRST!"]),
           _say("Iris", "Iris: I picked him some flowers. That's not saying sorry! They were just... there.", _look=IRIS, condition=[CA_IRIS, "not:" + CA_SORRY]))
_ca.person(35, 29, _say("Iris ", "Iris: We're going to walk the rest of the way together. Slowly, so that Dunsparce can come too!", _look=IRIS, condition=[CA_SORRY]))
_ca.person(61, 29, _say("Dunsparce", "Dunsparce: Zzz... sparce...", "(It's fast asleep. Its tiny wings twitch.)", _look=DUN, condition=[CA_DUN[2], "not:" + CA_SORRY]))
_ca.person(36, 30, _say("Dunsparce ", "Dunsparce: Duuun!", "(It isn't a bit shy any more.)", _look=DUN, condition=[CA_SORRY]))
_ca.person(62, 19, _sneak(0, CA_IN, "(Two round eyes look out of the yellow flowers. It hasn't seen you yet.)", "How will you get closer?",
                          ["Run at it!", "On tiptoe", "Call its name"], "On tiptoe", "Dunsparce: SCREEEEECH! (You hold your ears. When you look again, it has only gone a little way.)",
                          ["(One step. Then one more. A twig goes snap! Dunsparce flutters off, but this time it didn't screech.)"]))
_ca.person(71, 27, _sneak(1, CA_DUN[0], "(There it is! The wind is blowing from you to the Dunsparce, and its nose is twitching.)", "It can smell you. What now?",
                          ["Go round, against the wind", "Wave your arms", "Hide in the open"], "Go round, against the wind",
                          "Dunsparce: SCREEEEECH! (Every bird on the island takes off. Dunsparce hides in the same flowers again.)",
                          ["(You go the long way round. You're nearly there... and then you sneeze. Dunsparce jumps! But it looks back at you.)"]))
_ca.person(57, 38, _sneak(2, CA_DUN[1], "(It's right in front of you, watching. If you take one more step, it'll be gone.)", "What will you do?",
                          ["Grab it, quick!", "Shout hello", "Sit down and wait"], "Sit down and wait",
                          "Dunsparce: SCREEEEECH! (Your hat blows off. Dunsparce waits for you to find it. It's rather polite, really.)",
                          ["(You sit down in the flowers. Nothing happens for a long, long time.)", "(Then something warm bumps against your knee. Dunsparce looks up at you, and flaps its tiny wings.)"]))
_ca.person(30, 26,
           _say("Fruit tree", "(A big old fruit tree. Half of it stands in the sun, and half in the shade.)", _look="unseen", no_tag=True, condition=["not:" + CA_IRIS]),
           {"text": "Fruit tree ", "action": "EVENT", "_look": "unseen", "condition": [CA_IRIS, "not:" + CA_FRUIT], "event": {
               "lines": ["(Every branch is full of fruit. Which one is ripe and sweet?)"], "quiz_flag": CA_FRUIT, "must_be_right": True,
               "quiz": [{"q": "Pick a branch.", "options": ["The low one, in deep shade", "The sunny one, fruit all gold", "The one with hard green fruit"], "right": 1}],
               "wrong": ["(You take a tiny bite. Bleurgh! BITTER! So that's how it happened.)"],
               "after": ["(You take a tiny bite. It tastes like honey and sunshine! You pick the best one, and wrap it in a leaf.)"]}},
           _say("Fruit tree", "(Sunny side: sweet. Shady side: wait a week.)", _look="unseen", no_tag=True, condition=[CA_FRUIT]), on=True)
_ca.trainer(46, 24, "Backpacker Miles", "l")
_ca.trainer(28, 16, "Bug Catcher Leaf", "r")
_ca.trainer(66, 38, "Picnicker Posy", "u")
_ca.trainer(57, 8, "Ranger Dale", "l")
_ca.person(40, 38, _say("Hiker", "Port to port in one day! I started last week. There are a lot of good naps along this path.", _look="sheet:b2_c64.png"))
_ca.sign(*_ca.board(49, 50), "CAPACIA ISLAND", "North: the heights, and the far port. It's a long walk. Bring lunch!")
_ca.sign(*_ca.board(49, 11), "TO THE HEIGHTS", "The lake is dry. Please carry your own water.")
_ca.ball(20, 24, "MIRACLE_SEED", "a Miracle Seed", "dc_item_capacia_1")
_ca.ball(76, 14, "PP_UP", "a PP Up", "dc_item_capacia_2")
_ca.ball(70, 36, "SUN_STONE", "a Sun Stone", "dc_item_capacia_3")
_ca.hide(24, 40, "TINY_MUSHROOM")
_ca.hide(78, 20, "PEARL")
CAPACIA_ISLAND = _ca.done(route=True, split=True)

# ---- the heights: the dry lake, the two shrines and the wish
_ch = Map("CAPACIA_HEIGHTS", {"CAPACIA_ISLAND": "vw", "CAPACIA_PORT": "^x"})
_ch.person(61, 37,
           _do("Gemma", GEMMA, [], CA_GEMMA, [
               "Gemma: Careful on the bank! There used to be water here. I learned to swim in this lake.",
               "Gemma: It hasn't rained up here for two years. First the flowers went, and then the lake, and then the Pokemon left.",
               "Gemma: But Grandma told me about Jirachi! It sleeps for a thousand years, and when it wakes up, it can make a wish come true.",
               "Gemma: This is the Shrine of the Lake. The star on the stone does SOMETHING. I've been pushing it all week! Will you try?"]),
           _say("Gemma", "Gemma: Try the star stone! Grandma's rhyme goes: Touch the star for every day, Jirachi stays awake to play.", _look=GEMMA,
                condition=[CA_GEMMA, "not:" + CA_STONE]),
           _say("Gemma", "Gemma: The stone's glowing! And there's something on the step... It's so SMALL. Go on. You woke it, so you say hello!", _look=GEMMA,
                condition=[CA_STONE, "not:" + CA_WAKE]),
           _say("Gemma", "Gemma: Jirachi has to go up to the Shrine of the Mountain, on the very top. That's where wishes are made! I'll be right behind you.",
                _look=GEMMA, condition=[CA_WAKE, "not:" + CA_MET]))
_ch.person(64, 33,
           _say("Star stone", "(A tall old stone with a star in it. Seven little notches run round the edge.)", _look="unseen", no_tag=True, condition=["not:" + CA_GEMMA]),
           {"text": "Star stone ", "action": "EVENT", "_look": "unseen", "condition": [CA_GEMMA, "not:" + CA_STONE], "event": {
               "lines": ["(Words are cut into the stone: \"A thousand years I sleep. One week I play.\")", "(The star moves when you touch it.)"],
               "quiz_flag": CA_STONE, "must_be_right": True, "quiz": [{"q": "How many times will you touch the star?", "options": ["1 time", "7 times", "10 times", "1,000 times"], "right": 1}],
               "wrong": ["(The star gives a dull little clunk. That isn't it. How many days are there in a week?)"],
               "after": ["(One... two... three... four... five... six... SEVEN!)", "(Light runs round the star and down into the step. Something is lying there, wrapped in yellow ribbons.)"]}},
           _say("Star stone", "(The star shines softly, even in daylight.)", _look="unseen", no_tag=True, condition=[CA_STONE]), on=True)
_ch.person(64, 36,
           {"text": "Jirachi", "action": "EVENT", "_look": JIRACHI, "condition": [CA_STONE, "not:" + CA_WAKE], "event": {"flag": CA_WAKE, "cry": 385, "lines": [
               "(It's no bigger than a loaf of bread. It yawns, stretches, and opens its eyes.)", "Jirachi: Ji... ra... chiii?",
               "Gemma: It's real! Oh, it's REAL! Jirachi, please, will you help us? We have to go up to the Shrine of the Mountain.",
               "(Jirachi looks at the dry lake for a long time. Then it nods, and flies off up the mountain path.)"]}})
_ch.person(30, 14, {"text": "Malva", "action": "EVENT", "_look": MALVA, "condition": [CA_MET, "not:" + CA_MALVA], "_from_event": "dc_ca_malva", "event": {
    "lines": ["Malva: You again! I do admire persistence. It makes such good television."]}})
_ch.person(35, 15, _say("Camera operator", "Camera operator: Is it time for lunch yet, Miss Malva?", _look=CAMERA, condition=[CA_MET, "not:" + CA_MALVA]))
_ch.person(33, 16,
           {"text": "Gemma ", "action": "EVENT", "_look": GEMMA, "condition": [CA_MALVA, "not:" + CA_WISH], "_from_event": "dc_ca_wish", "event": {"lines": ["Gemma: Are you ready? I've been practising this wish for two years!"]}},
           _say("Gemma ", "Gemma: Look at it! Just LOOK at it! There's a lake, and it's got a sky in it!", "Gemma: Grandma's bringing the whole family up. We're going to swim until our toes go wrinkly!",
                _look=GEMMA, condition=[CA_WISH]))
_ch.person(32, 13,
           _say("Jirachi ", "(Jirachi floats over the old stone step, humming.)", _look=JIRACHI, condition=[CA_MET, "not:" + CA_WISH]),
           {"text": "Jirachi  ", "action": "BOSS", "color": "PURPLE", "_look": JIRACHI, "condition": [CA_WISH, "not:decolore_jirachi"],
            "boss": {"id": 385, "name": "Jirachi", "level": 60, "victory_flag": "decolore_jirachi",
                     "lines": ["(Jirachi has six days left before it sleeps again. It flies round and round your head.)", "(It wants to play. It wants to play with YOU!)"]}},
           _say("Shrine step", "(A little yellow ribbon is tied to the stone. Seven days in a thousand years... See you then!)", _look="unseen", no_tag=True, condition=["decolore_jirachi"]))
_ch.m["scenes"] = [
    {"trigger": {"zone": [27, 13, 37, 16]}, "condition": [CA_WAKE, "not:" + CA_MET], "flag": CA_MET, "cast": [
        {"sheet": JIRACHI, "from": [32, 13], "path": [[32, 13]], "face": "d", "stay": True, "cry": 385, "look": [32, 16, None, 0, 34, 12], "lines": [
            "(Jirachi is waiting at the Shrine of the Mountain. It isn't alone.)"]},
        {"sheet": MALVA[6:], "from": [28, 14], "path": [[30, 14]], "face": "r", "stay": True, "lines": [
            "Reporter: And there it is! A thousand years asleep, and it wakes up for MY camera. Darling, you're a star.",
            "Malva: Oh! We have company. Malva, Holo Caster News. You'll have seen me. Everybody in Kalos has."]},
        {"sheet": CAMERA[6:], "from": [36, 15], "path": [[35, 15]], "face": "l", "stay": True, "lines": ["Camera operator: Rolling, Miss Malva! Shall I get the big box for it?",
            "Malva: Not on air, dear. He means its... dressing room."]},
        {"sheet": GEMMA[6:], "from": [35, 18], "path": [[35, 17], [34, 17]], "face": "u", "stay": True, "lines": [
            "Gemma: Stop! That wish is for the lake!",
            "Malva: A lake? One wish, and she wants a LAKE. Do you know what that power could really do, in the right hands?",
            "Malva: ...For our viewers, I mean. This is an exclusive! I'm afraid I'll have to ask you two to leave my set."]}], "then": "event:dc_ca_malva"}]
_ch.trainer(48, 34, "Hiker Dusty", "d")
_ch.trainer(23, 26, "Veteran Orla", "r")
_ch.trainer(70, 10, "Nature Scout Finn", "l")
_ch.trainer(54, 12, "Scientist Moon", "d")
_ch.person(43, 45, _say("Old farmer", "Two years without a drop! My Mudbray's forgotten what mud is.", _look="sheet:b2_c44.png", condition=["not:" + CA_WISH]),
           _say("Old farmer", "Mud! Beautiful, sticky, wonderful MUD!", _look="sheet:b2_c44.png", condition=[CA_WISH]))
_ch.person(74, 34, _say("Birdwatcher", "I came to count the Ducklett on the lake. So far: none. And no lake.", _look="sheet:b2_c38.png", condition=["not:" + CA_WISH]),
           _say("Birdwatcher", "Forty-one Ducklett! And one Psyduck, who thinks it's a Ducklett. I haven't the heart to tell it.", _look="sheet:b2_c38.png", condition=[CA_WISH]))
_ch.sign(*_ch.board(48, 39), "THE HEIGHTS OF CAPACIA", "Right: the Shrine of the Lake. Left: the Shrine of the Mountain. North: the port.")
_ch.sign(*_ch.board(36, 31), "TO THE SHRINE OF THE MOUNTAIN", "Legend says: bring Jirachi to the top, and make your wish.")
_ch.ball(20, 6, "MOON_STONE", "a Moon Stone", "dc_item_heights_1")
_ch.ball(78, 24, "MAX_REVIVE", "a Max Revive", "dc_item_heights_2")
_ch.ball(17, 45, "HEAT_ROCK", "a Heat Rock", "dc_item_heights_3")
_ch.hide(38, 14, "STAR_PIECE")
_ch.hide(40, 24, "STARDUST")
_ch.hide(66, 6, "HARD_STONE")
CAPACIA_HEIGHTS = _ch.done(route=True, split=True)


def _dry(m):
    """The heights before the wish: the lake is only cracked mud, and its bank too steep to climb down."""
    m = copy.deepcopy(m)
    m["art"] = [r.replace("~", "c") for r in m["art"]]
    return m


_was = _dry(CAPACIA_HEIGHTS)
CAPACIA_HEIGHTS["roofs"]["_picture"]["f"] = "dc_ground/CAPACIA_HEIGHTS_GREEN.png"
CAPACIA_HEIGHTS = dict(CAPACIA_HEIGHTS, story_live=True, story_maps=[{"when": ["not:" + CA_WISH], "map": _was}])

# ---- the port town on the far side
_cp = Map("CAPACIA_PORT", {"CAPACIA_HEIGHTS": "vx"})


def _dazed(x, y, name, word, look, *lines):
    """One of the townspeople: under the Beheeyem's spell until their ship is whole again."""
    _cp.person(x, y, _say(name, "%s: ... ... ... %s" % (name, word), "(They look just like a Beheeyem. They don't seem to see you.)", _look=BEHEEYEM, condition=["not:" + CA_DONE]),
               _say(name, *lines, _look=look, condition=[CA_DONE]))


_cp.person(58, 42,
           _do("Porter", STEWARD, [], CA_PORT, [
               "Porter: Psst! Over here! Don't look anybody in the eye. The whole town has gone very, very odd.",
               "Porter: A light fell out of the sky last night, over in the west field. I was asleep in the engine room. This morning everybody else was... like THAT.",
               "Porter: They walk up and down, looking at the ground, and beeping. I believe they've lost something. Would you go and see? I'll guard this barrel."]),
           _say("Porter", "Porter: It came down in the west field. I'd come with you, but this barrel won't guard itself!", _look=STEWARD, condition=[CA_PORT, "not:" + CA_SHIP]),
           _say("Porter", "Porter: A round gold thing with a hole in it? I saw one! That TV assistant picked it up off the pier. She said it was her lucky coin!",
                _look=STEWARD, condition=[CA_SHIP, "not:" + CA_PART]),
           _say("Porter", "Porter: You've got it! Quick, give it back to them. I'd like my captain to stop beeping.", _look=STEWARD, condition=[CA_PART, "not:" + CA_DONE]),
           _say("Porter", "Porter: The captain remembers nothing. He says he had a wonderful dream about buttons. The Decolore Queen is ready when you are!", _look=STEWARD,
                condition=[CA_DONE]))
_cp.person(76, 35, {"text": "Ship's officer", "action": "EVENT", "_look": "sheet:b2_c107.png", "condition": [CA_DONE], "event": {
    "lines": ["Officer: The Decolore Queen is tied up just round the point. Shall I row you over?"], "ask": "GO ABOARD?", "cancel": ["Officer: Take your time! We won't sail without you."],
    "travel_choices": [{"text": "Yes, please", "to": "DECOLORE_FERRY"}]}},
           _say("Ship's officer", "Officer: ... ... ... bweep.", "(The officer looks just like a Beheeyem. Better not ask for a ride just now.)", _look=BEHEEYEM, condition=["not:" + CA_DONE]))
_guard(_cp, 78, 37)
_cp.person(25, 40, {"text": "Beheeyem's ship", "action": "EVENT", "_look": SHIP, "big": 2, "no_tag": True, "condition": ["not:dc_ca_lift", "not:" + CA_DONE],
                    "event": {"lines": ["(It hums and flickers. On the side there's a round hole, just big enough for a coin.)"]}})
for _x in (23, 24, 26, 27):   # (its sides: you can't walk through it)
    _cp.person(_x, 40, _say("Beheeyem's ship ", "(The metal is warm, and it tickles.)", _look="unseen", no_tag=True, condition=["not:" + CA_DONE]), on=True)
_cp.person(30, 42,
           _do("Beheeyem", BEHEEYEM, [CA_PORT], CA_SHIP, [
               "(Its lights blink: green, yellow, red. Pictures open in your head, like a book.)",
               "(Stars. A long, dark road. A BUMP. Something small and gold, round, with a hole in the middle, spinning away towards the sea...)",
               "Beheeyem: ... ... find?", "(They've sent the whole town out to look for it. They didn't know how else to ask!)"]),
           _say("Beheeyem", "(It draws a circle in the grass, and a smaller circle in the middle. It looks up at you.)", _look=BEHEEYEM, condition=[CA_SHIP, "not:" + CA_PART]),
           _say("Beheeyem", "(It blinks: green, green, green.)", _look=BEHEEYEM, condition=["not:" + CA_PORT]))
_cp.person(21, 41, _say("Beheeyem engineer", "(It's holding two wires, and looking from one to the other.)", _look=BEHEEYEM, condition=["not:" + CA_DONE]))
_cp.person(71, 38,
           {"text": "Show assistant", "action": "EVENT", "_look": CREW, "condition": [CA_SHIP, "not:" + CA_PART], "_from_event": "dc_ca_crew", "event": {"lines": [
               "Assistant: Everyone in town's asleep on their feet, and the camera can't tell! Best story of the year.", "Assistant: This? It's my lucky coin. It hums! The boss will want it for... Oh, no. It's you."]}},
           _say("Show assistant", "Assistant: Don't mind us! Just filming a very quiet town.", _look=CREW, condition=["not:" + CA_SHIP]))
_cp.m["scenes"] = [
    {"trigger": {"zone": [20, 38, 34, 46]}, "condition": [CA_PART, "not:dc_ca_fly"], "flag": "dc_ca_fly", "cast": [
        {"sheet": BEHEEYEM, "from": [30, 42], "path": [[29, 41]], "face": "l", "stay": True, "cry": 606, "set_flag": "dc_ca_lift", "lines": [
            "(You hold out the gold ring. Every light on every Beheeyem turns green at once.)", "(Click! It fits.)"]},
        {"sheet": SHIP, "from": [25, 40], "path": [[25, 39], [25, 38]], "face": "d", "stay": True, "big": 2, "air": [1.8, 5], "no_shadow": True, "look": [28, 40, None, 0, 22, 17], "shake": True, "lines": [
            "(The ship hums, and lifts off the grass, as light as a feather.)", "(A picture opens in your head: you, standing in the grass, waving. It's a very nice picture. That's how they say thank you.)"]},
        {"as": 1, "path": [[27, 32], [32, 18], [38, 2]], "fly": True, "face": "d", "stay": True, "big": 2, "air": [5, 16], "look": [30, 36, 7, 0, 3, 20], "lines": [
            "(It wobbles once round the harbour, and then - whoosh! - it's one more star.)"]}], "then": "event:dc_ca_done"}]
_dazed(44, 35, "Shopkeeper", "bweep.", "sheet:b2_c66.png", "Good morning! Is it morning? Why am I holding a potato?")
_dazed(50, 34, "Fisherman", "bip. bip.", "sheet:b2_c63.png", "I dreamed I was pushing buttons. Hundreds of lovely buttons.")
_dazed(38, 38, "Jogger", "bwoooop.", "sheet:b2_c18.png", "My legs ache! I must have walked round this square a thousand times.")
_dazed(63, 38, "Schoolgirl", "bidi-bip.", "sheet:b2_c16.png", "Did I miss school? I missed SCHOOL! Hooray!")
_dazed(33, 33, "Gardener", "bweeeep.", "sheet:b2_c35.png", "Somebody has watered all my flowers in a perfect circle. How odd!")
_cp.sign(*_cp.board(57, 40), "CAPACIA PORT", "The end of the long path. Well walked!")
_cp.ball(20, 32, "COMET_SHARD", "a Comet Shard", "dc_item_caport_1")
_cp.ball(68, 23, "ELIXIR", "an Elixir", "dc_item_caport_2")
_cp.hide(46, 18, "BIG_PEARL")
_cp.hide(72, 44, "STARDUST")
_cp.door("center", "center", "center", _room("unova", "HUMILAU_CITY", "center", [
    (10, 11, _say("Audino", "Audino: Dino?", "(It's the only one in here that isn't beeping.)", _look="mon:531", condition=["not:" + CA_DONE])),
    (10, 12, [_say("Guest", "... ... ... bip.", _look=BEHEEYEM, condition=["not:" + CA_DONE]), _say("Guest", "I feel wonderfully rested. And I know the name of every star. Is that usual?", _look="sheet:b2_c36.png", condition=[CA_DONE])]),
    (4, 15, _say("Sailor", "I slept in my bunk with my hat over my eyes. When I got up, my whole crew was beeping!", _look="sheet:b2_c53.png"))]))
_cp.door("cafe", "house", "diner", _room("kalos", "ANISTAR_CITY", "cafe", [
    (5, 3, {"text": "Diner owner", "action": "EVENT", "_look": "sheet:b2_c65.png", "event": {
        "lines": ["Owner: I've been in the cellar since last night, counting jars. Has anything happened?"], "stock": ["LEMONADE", "SODA_POP", "FRESH_WATER", "MOOMOO_MILK", "CASTELIACONE"]}}),
    (20, 3, [_say("Regular", "... ... ... bweep. (There's a very neat circle of sugar on the table.)", _look=BEHEEYEM, condition=["not:" + CA_DONE]),
             _say("Regular", "I only came in for one lemonade. Why is it Tuesday?", _look="sheet:b2_c25.png", condition=[CA_DONE])])]))
_cp.door("cottage_e", "house", "cottage_e", _room("kalos", "LAVERRE_CITY", "house_gaddy", [
    (6, 6, _say("Grandma", "Two years I told Gemma that rhyme, and she never forgot a word. Her lake! Well, well, well.", _look="sheet:b2_c45.png", condition=[CA_WISH])),
    (3, 10, _say("Old photograph", "(A blue lake, high in the hills. A little girl is jumping in, with her shoes still on.)", _look="unseen", no_tag=True))]))
_cp.door("cottage_w", "house", "cottage_w", _room("kalos", "COURIWAY_TOWN", "house_quiz", [
    (4, 4, _say("Stargazer", "Mystery lights over the west field! Everybody said it was only the lighthouse. We haven't got a lighthouse!", _look="sheet:b2_c74.png")),
    (10, 11, _say("Stargazer's son", "Dad wears tin foil under his hat. He's the only one who didn't start beeping. I think he's going to be unbearable about it.", _look="sheet:b2_c8.png"))]))
_cp.door("cabin", "house", "cabin", _room("kalos", "ANISTAR_CITY", "house_lonely", [
    (10, 6, _say("Boat builder", "A ship with no sails, no oars and no rudder, and it FLIES. I'd give my best hammer to see it again.", _look="sheet:b2_c67.png"))]))
CAPACIA_PORT = _cp.done(split=True)

# ================================================================================= 9. Harvest Island (BW134, D5b 12-21)
# The Grand Harvest Festival: wheat, pies and Pokemon Sumo. Alexa, a journalist from Kalos, has lost her camera, and has a question about
# that friendly news crew. Whoever wins the sumo gets the last Harvest Berry - or, as the island's old story has it, half of it.
HA_IN, HA_CAMERA, HA_BACK, HA_PIE, HA_PIE2 = "dc_ha_in", "dc_ha_camera", "dc_ha_back", "dc_ha_pie", "dc_ha_pie2"
HA_TREE, HA_R1, HA_R2, HA_R3, HA_SPLIT, HA_DONE = "dc_ha_tree", "dc_ha_round1", "dc_ha_round2", "dc_ha_round3", "dc_ha_split", "dc_ha_done"
ALEXA = "sheet:dc_alexa.png"
RODNEY, MORGAN, ELDER, REF = "sheet:b2_c133.png", "sheet:b2_c22.png", "sheet:b2_c28.png", "sheet:b2_c20.png"

_ha = Map("HARVEST_ISLAND", {})
_dock(_ha, 42, 98, "DECOLORE_FERRY")
_guard(_ha, 47, 83)


def _bout(who, look, needs, flag, lines, rival, won):
    """A round of Pokemon Sumo, asked for by whoever you'll wrestle."""
    return {"text": who, "action": "EVENT", "_look": look, "condition": list(needs) + ["not:" + flag],
            "event": {"lines": lines, "minigame": "pokemon_sumo", "win_flag": flag, "rival": rival, "won": won}}


def _real(who, look, flag, team, levels, sprite, ask, won):
    """Rodney's and Morgan's own battles (the old menu's), once the festival's over."""
    return {"text": who, "action": "EVENT", "_look": look, "condition": [HA_DONE, "not:" + flag], "event": {"lines": [ask], "flag": flag, "battle": {
        "name": who.strip(), "class": "TRAINER", "sprite": sprite, "team": team, "levels": levels, "is_boss_battle": True, "rewards": {"balls": 6}, "dialogue": {"player_won": [won]}}}}


_ha.person(41, 85, _say("Porter", "Porter: The Grand Harvest Festival! Wheat, pies, and very large Pokemon shoving each other. My favourite day of the whole cruise.",
                        "Porter: The town's just up the road. The farm is on the left, and the festival green is up the hill on the right.", _look=STEWARD))
_ha.person(46, 77,
           _do("Alexa", ALEXA, [], HA_IN, [
               "Alexa: Oh! Have you seen a camera walk past? With legs?",
               "Alexa: I'm Alexa. I write for a magazine in Kalos, and I'm here for the festival. My Helioptile carries my camera, but it's terribly shy. All these people! It ran.",
               "Alexa: My Gogoat found tracks going up to the farm. But if Gogoat walks into that wheat, there won't BE any wheat. Would you look?"]),
           _say("Alexa", "Alexa: The big wheat field at the farm, up the road and to the left. It's small and yellow... and so is wheat. Sorry!", _look=ALEXA, condition=[HA_IN, "not:" + HA_CAMERA]),
           _do("Alexa", ALEXA, [HA_CAMERA], HA_BACK, [
               "Alexa: Helioptile! And my camera! You're wonderful, both of you.",
               "Alexa: Let me take your picture. ...Another news crew? Here? Reporter, assistant, camera operator... Holo Caster News?",
               "Alexa: That's odd. I know Malva. Everyone in Kalos does, she's on every evening. But I rang her office before I sailed, to share a boat.",
               "Alexa: They told me she's on holiday. They have NO crew in these islands. None at all.",
               "Alexa: So who's paying for all those nets and cages? Hmm! Keep it to yourself for now. If they're here, they'll be at the sumo ring. So will I."],
               gift_item={"QUICK_BALL": 5, "FULL_RESTORE": 2}, heal=True))
_ha.person(47, 77, _say("Gogoat", "Gogoat: Gooooat.", "(It's chewing the corner of a festival map.)", _look="mon:673", condition=["not:" + HA_BACK]))
_ha.person(37, 44,
           _say("Rustling wheat", "(Something is rustling in the wheat. Only the wind?)", _look="unseen", no_tag=True, condition=["not:" + HA_IN]),
           {"text": "Rustling wheat ", "action": "EVENT", "_look": "mon:694", "no_tag": True, "condition": [HA_IN, "not:" + HA_CAMERA], "event": {
               "lines": ["(Two black frills stick up out of the wheat. There's a camera strap round them.)", "(It's trembling. You're between it and the sun.)"],
               "quiz_flag": HA_CAMERA, "must_be_right": True, "quiz": [{"q": "What will you do?", "options": ["Grab the camera", "Step out of its light", "Clap your hands"], "right": 1}],
               "wrong": ["(Helioptile runs! It races three times round the field, and comes back to the only sunny spot.)"],
               "after": ["(You step aside. The sun falls on Helioptile. Slowly its frills open, like two little fans.)", "(It climbs up your arm, and settles round your neck, camera and all.)"]}})
# ---- the farm
_ha.person(29, 51, _say("Farmer", "This wheat? It'll be bread by tomorrow, and pie by the day after.", _look="sheet:b2_c78.png"))
_ha.person(14, 48, _say("Mudbray", "Mudbray: Brayyy!", "(It has carried hay all morning, and would like you to know it.)", _look="mon:749"))
_ha.trainer(29, 43, "Farmer Hugh", "r")
_ha.trainer(20, 57, "Rancher Nell", "r")
_ha.trainer(44, 24, "Berry Picker Wren", "l")
_ha.trainer(68, 51, "Baker Tom", "d")
# ---- the last tree's hill
_ha.person(31, 27,
           _say("Elder", "Elder: This is the last Harvest Tree. One tree, and one Berry a year. The winner of the sumo gets it!", _look=ELDER, condition=["not:" + HA_PIE2]),
           _do("Elder", ELDER, [HA_PIE2], HA_TREE, [
               "Elder: Sit down, sit down! There's a story that goes with this tree.",
               "Elder: Long ago everybody took more than they needed, and the Berry trees dried up. One was left, with one Berry on it. Ursaring wanted it, and so did Beartic. They pushed and shoved for three days and three nights.",
               "Elder: And while they were pushing, a small child walked up, broke the Berry in two, and gave them half each.",
               "Elder: They were so surprised that they sat down! They ate, they shook paws, and in spring there were trees everywhere.",
               "Elder: That's why we have a sumo every year. Nobody seems to remember the END of the story, though. Off you go, they're starting!"]),
           _say("Elder", "Elder: The ring is on the festival green. Push fair, and don't fall on the pies.", _look=ELDER, condition=[HA_TREE, "not:" + HA_R3]),
           _say("Elder", "Elder: Well? You've won it. It's up in the branches, right over the roots there.", _look=ELDER, condition=[HA_R3, "not:" + HA_SPLIT]),
           _do("Elder", ELDER, [HA_SPLIT], HA_DONE, [
               "Elder: Half each! You remembered how the story ends. Nobody has, in all my years on this hill.",
               "Elder: Two halves, two seeds, two new trees. Here, this is the champion's prize. It ought to belong to somebody who knows when to stop pushing."],
               gift_item={"FOCUS_BAND": 1, "RARE_CANDY": 3, "SITRUS_BERRY": 5}, heal=True),
           _say("Elder", "Elder: Two halves, two seeds, two new trees. You remembered the end of the story!", _look=ELDER, condition=[HA_DONE]))
_ha.person(29, 26,
           _say("Harvest Tree", "(One big golden Berry hangs from the highest branch.)", _look="unseen", no_tag=True, condition=["not:" + HA_R3]),
           {"text": "Harvest Tree ", "action": "EVENT", "_look": "unseen", "condition": [HA_R3, "not:" + HA_SPLIT], "event": {
               "lines": ["(The golden Berry is as big as your head. Rodney is looking at the tree, and trying hard not to.)"], "quiz_flag": HA_SPLIT, "must_be_right": True,
               "quiz": [{"q": "What will you do with it?", "options": ["Break it in two", "Eat it all", "Leave it"], "right": 0}],
               "wrong": ["(You think about Ursaring and Beartic, three days and three nights... How did that story end?)"],
               "after": ["(Crack! Two halves. You hold one out to Rodney.)", "Rodney: For ME? But you won! ...Friend, that's the best thing anybody's ever done for me. And I've been given a PIE.",
                         "(You eat it under the tree. It tastes like the whole summer. You each plant a seed.)"]}},
           _say("Harvest Tree", "(Two little shoots are coming up between the roots.)", _look="unseen", no_tag=True, condition=[HA_SPLIT]), on=True)
_ha.person(27, 27, _real("Rodney  ", RODNEY, "decolore_rodney", [623, 248, 306], [64, 64, 66], "hiker.png",
                        "Rodney: The sumo's for fun. Now for a proper battle, moves and all! Golurk and I are ready.", "Rodney: What a battle for the festival!"),
           _say("Rodney  ", "Rodney: Nice tree. Nice, big, golden... I'm not looking at it! I'm looking at the view.", _look=RODNEY, condition=[HA_R3, "not:" + HA_SPLIT]),
           _say("Rodney  ", "Rodney: Half a Berry each, and two new trees. Morgan's crying. Don't say I told you!", _look=RODNEY, condition=[HA_SPLIT, {"any": ["not:" + HA_DONE, "decolore_rodney"]}]))
_ha.person(32, 29, _do("Alexa ", ALEXA, [HA_DONE], "dc_ha_frond", [
    "Alexa: THAT'S my front page: two halves of a Berry. Hold still... Lovely!",
    "Alexa: And look at this one. The \"Golem\" from the sumo. See the zip? And the label? It says Property of the Studio, Lumiose City.",
    "Alexa: So they DO come from Kalos. But who sent them, if it wasn't the news? I'm going to make some calls.",
    "Alexa: I'm sailing ahead to Frond Island. There's a professor there I'd like to talk to. Come and find me when you get there!"]),
           _say("Alexa ", "Alexa: Frond Island next! Helioptile is already packed.", _look=ALEXA, condition=["dc_ha_frond"]))
# ---- the festival green: the pies, then the ring
_ha.person(52, 48,
           _do("Rodney", RODNEY, [HA_BACK], HA_PIE, [
               "Rodney: MORGAN! You ate my Harvest Pie!", "Morgan: I did NOT! You ate MINE!", "Rodney: I waited a whole YEAR for that pie!",
               "Rodney: You there, friend! You've got an honest face. Somebody took two pies off this table. Find out who, before I say something I'll be sorry for!"]),
           _say("Rodney", "Rodney: Two pies! Gone! And there are crumbs all along the green, over to the right, by the hay...", _look=RODNEY, condition=[HA_PIE, "not:" + HA_PIE2]),
           _say("Rodney", "Rodney: The sumo starts soon! Nobody has ever pushed my Golurk out of the ring. Nobody!", _look=RODNEY, condition=["not:" + HA_BACK]))
_ha.person(55, 47,
           _say("Morgan", "Morgan: I'd never touch his pie. ...I did touch it a little bit. With one finger.", _look=MORGAN, condition=[HA_PIE, "not:" + HA_PIE2]),
           _say("Morgan", "Morgan: Beartic and I train all year for this festival. It's all in the hips.", _look=MORGAN, condition=["not:" + HA_PIE]),
           _real("Morgan  ", MORGAN, "decolore_morgan", [614, 289, 473], [64, 64, 66], "acetrainer_m.png",
                 "Morgan: A real battle this time! Beartic and I have never lost one on Harvest Island.", "Morgan: Well, there's a first time for everything."),
           _say("Morgan  ", "Morgan: Beartic's asleep. It ate nine pies. PAID for, all nine!", _look=MORGAN, condition=["decolore_morgan"]))
_ha.person(69, 39,
           {"text": "Crumbs", "action": "EVENT", "_look": "mon:446", "condition": [HA_PIE, "not:" + HA_PIE2], "event": {"flag": HA_PIE2, "cry": 446, "gift_item": {"LEFTOVERS": 1}, "lines": [
               "(The crumbs go round the hay... and there sits a Munchlax, with a pie dish on its head, and another in its lap.)", "Munchlax: Munch! ...lax?",
               "Rodney: It wasn't you! Oh, Morgan, I'm sorry.", "Morgan: I'm sorry too! Let's settle it the proper way: in the ring. And you, friend, are coming in with us!",
               "Rodney: Ask the Elder about it first, up on the hill behind the farm. No one gets into the ring without hearing the story.",
               "(Munchlax holds something out to you. It's what's left of the pie.)"]}},
           _say("Munchlax", "Munchlax: Lax...", "(It's asleep in the hay, and smells of pie.)", _look="mon:446", condition=[HA_PIE2]))
_ha.person(52, 33,
           _say("Referee", "Referee: Pokemon Sumo! No moves, no items: only pushing. The first one out of the ring loses.", _look=REF, condition=["not:" + HA_TREE]),
           _say("Referee", "Referee: Your first rival is up on the ring. It's... a very round one.", _look=REF, condition=[HA_TREE, "not:" + HA_R1]),
           _say("Referee", "Referee: Next bout: Morgan and Beartic! Push when they're open, and step aside when they charge.", _look=REF, condition=[HA_R1, "not:" + HA_R2]),
           _say("Referee", "Referee: The FINAL! Rodney and Golurk, nine years unbeaten!", _look=REF, condition=[HA_R2, "not:" + HA_R3]),
           {"text": "Referee ", "action": "EVENT", "_look": REF, "condition": [HA_R3], "event": {
               "lines": ["Referee: Champion! Fancy a friendly bout, just for fun? Rodney's Golurk is warmed up."],
               "minigame": "pokemon_sumo", "win_flag": HA_R3, "rival": {"id": 623, "name": "Golurk", "level": 3, "tall": 250}, "won": ["Referee: Still the champion!"]}})
_ha.person(60, 33,
           _bout("Round Golem", "mon:76", [HA_TREE], HA_R1, [
               "(It's a Golem. A very, VERY round Golem. It has a zip.)", "Golem: Go! Lem! I am a real Golem, and I would like to win the Berry, please.",
               "Voice inside: Stop TALKING! Golem don't say please!", "Referee: Ready? PUSH!"], {"id": 76, "name": "the round Golem", "level": 0}, [
               "(You barely touch it. It rolls out of the ring, down the hill, and through a pie stall.)", "(A shoe comes off. Then a head comes off. Inside is the assistant, with a microphone.)",
               "Assistant: The boss WANTED that Berry! Run! No, I can't run, I'm ROUND!", "(Click! Click! Click! Alexa has her camera up. Helioptile looks very pleased.)"]),
           _bout("Morgan ", MORGAN, [HA_R1], HA_R2, [
               "Morgan: That was the silliest thing I've ever seen. Now for a real one!", "Morgan: Beartic is slow, but when it charges, you'd better not be there. Ready?"],
               {"id": 614, "name": "Beartic", "level": 1}, ["Morgan: Out! Oh, well pushed! Beartic wants to shake your hand. Mind your fingers, they'll freeze.", "Morgan: Now you've got Rodney. Don't let Golurk frighten you."]),
           _bout("Rodney ", RODNEY, [HA_R2], HA_R3, [
               "Rodney: So it's you and me! Golurk's gears are oiled, and I've had half a pie. We've never felt better!", "Referee: The final! For the last Harvest Berry! Ready... PUSH!"],
               {"id": 623, "name": "Golurk", "level": 3, "tall": 250}, ["(Golurk takes one step back. Then another. Then it sits down on the grass, with a sound like a falling church bell.)",
                "Rodney: Nine years! Ha! HA! That was the best bout of my life!", "Rodney: The Berry's yours. Come on, up to the tree. I'll... I'll just watch."]))
_ha.person(53, 38, _say("Festival singer", "Push, push, push for the Harvest Berry! ...That's the whole song. We sing it for two hours.", _look="sheet:b2_c56.png"))
_ha.person(66, 33, _say("Sumo fan", "My money's on the big one. They're ALL the big one!", _look="sheet:b2_c25.png"))
_ha.person(64, 39, _say("Little girl", "I pushed my brother out of the ring this morning. He's two.", _look="sheet:b2_c9.png"))
_ha.person(52, 47, {"text": "Pie stall", "action": "EVENT", "_look": "sheet:b2_c66.png", "event": {"lines": ["Cook: Hot from the oven! Well, warm from the sun."],
                    "stock": ["CASTELIACONE", "OLD_GATEAU", "MOOMOO_MILK", "LEMONADE"]}})
_ha.person(65, 47, {"text": "Berry stall", "action": "EVENT", "_look": "sheet:b2_c79.png", "event": {"lines": ["Seller: The harvest was good this year! One tree's worth of everything."],
                    "stock": ["SITRUS_BERRY", "LUM_BERRY", "ORAN_BERRY", "LEPPA_BERRY"]}})
_ha.sign(*_ha.board(46, 90), "HARVEST ISLAND", "Welcome to the Grand Harvest Festival!")
_ha.sign(*_ha.board(46, 63), "UP THE HILL", "Left: the farm, and the last Harvest Tree. Right: the festival green.")
_ha.sign(*_ha.board(60, 51), "THE SUMO RING", "No moves. No items. No biting.")
_ha.sign(*_ha.board(32, 38), "THE LAST HARVEST TREE", "One tree, one Berry a year. Please don't shake it.")
_ha.sign(*_ha.board(26, 53), "SUNNYSIDE FARM", "Beware of the Mudbray. It's bored.")
_ha.ball(52, 16, "PP_MAX", "a PP Max", "dc_item_harvest_1")
_ha.ball(16, 63, "BIG_MUSHROOM", "a Big Mushroom", "dc_item_harvest_2")
_ha.ball(70, 57, "MAX_ELIXIR", "a Max Elixir", "dc_item_harvest_3")
_ha.hide(36, 47, "NUGGET")
_ha.hide(28, 84, "HONEY")
_ha.hide(64, 81, "RARE_CANDY")
_ha.door("center", "center", "center", _room("unova", "HUMILAU_CITY", "center", [
    (10, 11, _say("Audino", "Audino: Dino!", "(It's wearing a wheat crown.)", _look="mon:531")),
    (10, 12, _say("Sore wrestler", "I was in the first round. It was against a Snorlax. That's all I remember.", _look="sheet:b2_c57.png")),
    (4, 15, _say("Cruise passenger", "I've had pie for breakfast, pie for lunch, and I'm here because of the pie.", _look="sheet:b2_c53.png"))]))
_ha.door("cafe", "house", "bakery", _room("kalos", "CYLLAGE_CITY", "cafe", [
    (5, 3, {"text": "Baker", "action": "EVENT", "_look": "sheet:b2_c65.png", "event": {
        "lines": ["Baker: Forty Harvest Pies since sunrise! What can I get you?"], "stock": ["OLD_GATEAU", "CASTELIACONE", "MOOMOO_MILK", "FRESH_WATER", "SODA_POP"]}}),
    (20, 3, _say("Pie judge", "Pie number twelve: crisp. Pie number thirteen: also crisp. I love my job.", _look="sheet:b2_c44.png"))], title="Harvest Bakery"))
_ha.door("cottage_e", "house", "cottage_e", _room("kalos", "SANTALUNE_CITY", "house_cafe", [
    (7, 2, _say("Wrestler's mother", "Morgan and Rodney have been shoving each other since they were three. I had to screw the table to the floor.", _look="sheet:b2_c29.png")),
    (4, 4, {"text": "Quilt maker", "action": "EVENT", "_look": "sheet:b2_c26.png", "event": {
        "lines": ["Quilt maker: Festival things for wrestlers! Belts, scarves, all hand made."], "stock": ["BLACK_BELT", "SILK_SCARF", "MUSCLE_BAND", "SOFT_SAND", "HEAVY_BALL"]}})]))
_ha.door("cottage_w", "house", "cottage_w", _room("kalos", "COUMARINE_CITY", "house_scarf", [
    (13, 2, _say("Old wrestler", "In my day the ring was mud. When you lost, you had to be dug out!", _look="sheet:b2_c24.png")),
    (7, 7, _say("Granddaughter", "Grandpa still practises. He pushed the fridge into the garden.", _look="sheet:b2_c8.png"))]))
_ha.door("barn", "house", "barn", _room("kalos", "SHALOUR_CITY", "house_berry", [
    (13, 2, _say("Farmhand", "Miltank give more milk when you sing to them. They don't like my singing. They like my brother's.", _look="sheet:b2_c68.png")),
    (7, 6, _say("Miltank", "Miltank: Mooo.", "(It's watching television. It's the cooking show, and it looks worried.)", _look="mon:241"))], title="Sunnyside Farmhouse"))
HARVEST_ISLAND = _ha.done(route=True, split=True)

# ================================================================================= 10. Frond Island and the deserted island (BW135, D6 12-21)
# A pirate museum has half of a coded treasure map. The other half is in a bottle, on the island where the flowers grow tall. Joined, they
# lead to an island on no map: an old ship, a stone door in nine squares, and a captain's five Pokemon, who are still on guard.
FR_IN, FR_PROF, FR_CHART, FR_MAP, FR_DONE = "dc_fr_in", "dc_fr_prof", "dc_fr_chart", "dc_fr_map", "dc_fr_done"
DE_LAND, DE_LOG, DE_DOOR, DE_MIS = "dc_de_land", "dc_de_log", "dc_de_door", "dc_de_mis"
DE_NIDO, DE_SHIF, DE_NINE, DE_STAR = "dc_de_nido", "dc_de_shif", "dc_de_nine", "dc_de_star"
DE_CREW, DE_CHEST, DE_TRIO, DE_MALVA = "dc_de_crew", "dc_de_chest", "decolore_eevee_trio", "dc_de_malva"
PROF, CHEST = "sheet:b2_c104.png", "sheet:orre_object_chest.png"
# After the tournament (12-21, Jordan: "Add Meloetta and have Alexa give a Key Stone. Have the search for the Keystone as a part of the
# story"): the captain's log has one more line, his song wakes the singer he left it with, and Alexa sets what she guarded. It's an old,
# rough Key Stone: it answers only the Houndoominite, and only on these islands (Jordan: "a unique Keystone that only works for the
# Houndoom one, A Primitive version"; src/pokemon/forms.py LOCAL_KEY_STONES), so Kalos keeps its own Mega story.
KS_ASK, KS_LOG, KS_SING, MELOETTA_WON, KS_STONE, KS_DONE = "dc_ks_ask", "dc_ks_log", "dc_ks_sing", "decolore_meloetta", "dc_ks_stone", "dc_ks_done"
MELOETTA = "mon:648"

_fr = Map("FROND_ISLAND", {})
_dock(_fr, 37, 78, "DECOLORE_FERRY")
_fr.person(36, 68, _say("Porter", "Porter: Frond Island! A frond is a big leaf, you know. There are two hundred palms here, and I've counted them twice.",
                        "Porter: The town's up the slope. The museum is on the right: it's the one with the blue roof.", _look=STEWARD))
_guard(_fr, 43, 68)
_fr.person(50, 51,
           _do("Alexa", ALEXA, [], FR_IN, [
               "Alexa: {player_name}! Over here. You've come just in time.",
               "Alexa: This is a pirate museum. The professor inside has spent forty years looking for one lost treasure.",
               "Alexa: And this morning three people with a camera asked to buy the map. All of it! With a suitcase full of money!",
               "Alexa: The professor said no. Go in and listen to the story. I'll keep an eye on the street."]),
           _say("Alexa", "Alexa: The professor's in the museum, right behind me. Ask about the captain. Then sit down, because it takes a while.", _look=ALEXA,
                condition=[FR_IN, "not:" + FR_PROF]),
           _say("Alexa", "Alexa: A chart in a bottle, where the flowers grow tall? The tallest flowers here are the red ones, on the very top of the hill.", _look=ALEXA,
                condition=[FR_PROF, "not:" + FR_CHART]),
           _say("Alexa", "Alexa: You found it? You FOUND it! Quick, take it to the professor before somebody with a suitcase comes by.", _look=ALEXA,
                condition=[FR_CHART, "not:" + FR_MAP]))
_fr.person(49, 50, _say("Gogoat", "Gogoat: Gooooat.", "(It has eaten the museum's opening hours.)", _look="mon:673", condition=["not:" + FR_MAP]))
_fr.person(47, 27,
           _say("Tall red flowers", "(Red flowers, right up to your chin. The sea wind goes through them like a hand through hair.)", _look="unseen", no_tag=True, condition=["not:" + FR_PROF]),
           _do("Tall red flowers ", "unseen", [FR_PROF], FR_CHART, [
               "(Forty holes, and not one of them IN the flowers. You part the tall red stems...)",
               "(Clink! Your foot has found a bottle. There's a rolled-up paper inside, and it's all in code.)",
               "Assistant: Hey! What have you got there? Is it a bottle? Is it... just a bottle?",
               "(You hold up the empty bottle. The paper is already in your pocket.)", "Assistant: Bah! Litter. Keep digging, everyone!"]),
           _say("Tall red flowers", "(Red flowers, and a dent where a bottle lay for sixty years.)", _look="unseen", no_tag=True, condition=[FR_CHART]), on=True)
_fr.person(41, 29, _say("Show assistant", "Assistant: We're filming a gardening show! That's why there are forty holes. It's called... Holes With The Stars.", _look=CREW, condition=[FR_PROF, "not:" + FR_MAP]))
_fr.person(40, 31, _say("Camera operator", "Camera operator: She said dig. I said where. She said EVERYWHERE.", _look=CAMERA, condition=[FR_PROF, "not:" + FR_MAP]))
_fr.person(72, 51,
           _say("Boat keeper", "Boat keeper: Boats for hire! Only as far as the rocks, mind. There's a whirlpool out there that never stops.", _look="sheet:b2_c64.png", condition=["not:" + FR_MAP]),
           {"text": "Alexa ", "action": "EVENT", "_look": ALEXA, "condition": [FR_MAP, "not:" + DE_LAND], "event": {
               "lines": ["Alexa: I've hired us a boat! The man says nobody comes back from the whirlpool. I told him we'd be home for supper.",
                         "(The little boat hums out past the last palm. The chart says straight on. There's nothing there but sea.)",
                         "Alexa: Hold on! Do you see that? The water's going ROUND!",
                         "(The boat spins once, twice, three times... The chart has a line that goes through the very middle. So that's where you steer.)",
                         "(All at once it's calm. In front of you is an island that isn't on any map.)"],
               "travel": "DESERTED_ISLAND", "land_floor": [0, 45, 90]}},
           {"text": "Boat keeper ", "action": "EVENT", "_look": "sheet:b2_c64.png", "condition": [DE_LAND, "not:dc_pa_done"], "event": {
               "lines": ["Boat keeper: Back to the place you won't tell me about? I never saw a thing. Mind the whirlpool!"], "travel": "DESERTED_ISLAND", "land_floor": [0, 45, 90]}},
           {"text": "Boat keeper  ", "action": "EVENT", "_look": "sheet:b2_c64.png", "condition": [DE_LAND, "dc_pa_done"], "event": {   # (D12: and under the whirlpool)
               "lines": ["Boat keeper: Where to? I'll tell you a secret, now you're a champion. When the whirlpool spins slow, there's a cave UNDER it."],
               "ask": "SAIL WHERE?", "cancel": ["Boat keeper: Suit yourself. The boat's here all day."], "travel_choices": [
                   {"text": "The island you won't tell me about", "to": "DESERTED_ISLAND", "requires": [], "land_floor": [0, 45, 90]},
                   {"text": "The cave under the whirlpool", "to": "DECOLORE_WHIRLPOOL_GROTTO", "requires": [], "land_floor": [0, 23, 52]}]}})
_fr.trainer(28, 37, "Ghost Pirate", "r")
_fr.trainer(53, 34, "Swimmer Isla", "l")
_fr.trainer(17, 42, "Bird Keeper Palmer", "d")
_fr.trainer(60, 38, "Lass Petal", "u")
_fr.person(47, 57, {"text": "Coconut stall", "action": "EVENT", "_look": "sheet:b2_c66.png", "event": {"lines": ["Seller: Coconuts! Cool drinks! One pirate hat, slightly chewed!"],
                    "stock": ["FRESH_WATER", "SODA_POP", "LEMONADE", "LAVA_COOKIE"]}})
_fr.person(47, 49, {"text": "Treasure stall", "action": "EVENT", "_look": "sheet:b2_c79.png", "event": {"lines": ["Seller: Real treasure! Well, it's shiny, and it's old. Mostly it's shiny."],
                    "stock": ["PEARL", "STARDUST", "DUSK_BALL", "ESCAPE_ROPE", "MAX_REPEL"]}})
_fr.person(30, 53, _say("Little pirate", "Arr! I'm a pirate! My mum says I have to be home by six. Arr.", _look="sheet:b2_c10.png"))
_fr.person(22, 53, _say("Vulpix", "Vulpix: Vul!", "(It smells of paper and glue. Every Vulpix on this island has a paper pirate hat, and this one has just eaten its own.)", _look="mon:37"))
_fr.person(56, 53, _say("Fisher", "On a clear night you can hear the whirlpool from here. It sounds like somebody stirring soup.", _look="sheet:b2_c44.png"))
_fr.sign(*_fr.board(41, 70), "FROND ISLAND", "Two hundred palms and one museum.")
_fr.sign(*_fr.board(41, 46), "TO THE TALL FLOWERS", "Please don't dig. (Somebody has crossed this out.)")
_fr.sign(*_fr.board(65, 54), "BOATS FOR HIRE", "Whirlpool to the east. We mean it.")
_fr.sign(*_fr.board(49, 53), "FROND ISLAND PIRATE MUSEUM", "Come in and hear about the captain!")
_fr.ball(24, 24, "BIG_PEARL", "a Big Pearl", "dc_item_frond_1")
_fr.ball(56, 30, "LEAF_STONE", "a Leaf Stone", "dc_item_frond_2")
_fr.ball(13, 63, "MAX_POTION", "a Max Potion", "dc_item_frond_3")
_fr.hide(31, 34, "TINY_MUSHROOM")
_fr.hide(63, 62, "PEARL")
_fr.hide(20, 16, "HEART_SCALE")
_fr.door("center", "center", "center", _room("unova", "HUMILAU_CITY", "center", [
    (10, 11, _say("Audino", "Audino: Au!", "(It has a stethoscope, and somebody has drawn an eye patch on its chart.)", _look="mon:531")),
    (10, 12, _say("Dizzy sailor", "I sailed into the whirlpool by mistake. It spat me out again. I think it's looking for somebody else.", _look="sheet:b2_c64.png")),
    (4, 15, _say("Cruise passenger", "Everybody here is hunting for treasure. I came for the coconuts.", _look="sheet:b2_c53.png"))]))
_fr.door("museum", "house", "museum", _room("kalos", "AMBRETTE_TOWN", "fossil_lab", [
    (9, 4, [
        _say("Professor", "Professor: Welcome to the Pirate Museum! Forty years I've been... oh, do look round first. It isn't often we get visitors who don't shout.", _look=PROF, condition=["not:" + FR_IN]),
        _do("Professor", PROF, [FR_IN], FR_PROF, [
            "Professor: Alexa sent you? Then sit, sit! This is the story of the Captain of Frond Island.",
            "Professor: He was the kindest pirate who ever sailed. He robbed only other pirates, and gave it all back! His crew were Pokemon. Four of them, and a tiny Vulpix.",
            "Professor: One day he hid his treasure on an island that's on no map. He asked his crew to guard it till he came home... and then a storm came.",
            "Professor: He left a chart, all in code, torn in two. I have this half. The other was sold to a sailor on the Pirate Isles, who put it in a bottle and forgot where he threw it!",
            "Professor: All he remembers is an island where the flowers grow tall."]),
        _say("Professor", "Professor: The island where the flowers grow tall! It could be anywhere. ...Why are you looking out of the window like that?", _look=PROF, condition=[FR_PROF, "not:" + FR_CHART]),
        _do("Professor", PROF, [FR_CHART], FR_MAP, [
            "Professor: The other half! It was on my own hill? Forty years! I can SEE that hill from my bed!",
            "(You lay the two halves side by side. The torn edges fit, and suddenly the squiggles are a picture: an island, seen from high up.)",
            "Professor: A bird's view. Honchkrow drew it! And look, there are lines across it, three by three. Nine squares... It must be a key.",
            "Professor: My knees are too old for whirlpools. You go! Alexa's hiring a boat at the east pier. All I ask is this: tell me if his crew are well."],
            gift_item={"ESCAPE_ROPE": 2, "FULL_HEAL": 3}),
        _say("Professor", "Professor: Nine squares, and a picture that must be put right... East pier! Off you go!", _look=PROF, condition=[FR_MAP, "not:" + FR_DONE]),
        _do("Professor", PROF, [FR_DONE], "dc_fr_thanks", [
            "Professor: So they waited. All those years. And the little one grew up...",
            "Professor: No, don't tell me where. I'll put a new card in the case. \"The treasure: found. It was five friends.\"",
            "Professor: And please take this. The captain would have wanted it to go sailing again."], gift_item={"BIG_NUGGET": 1, "LUXURY_BALL": 5}),
        _say("Professor", "Professor: Forty years of looking, and I've never been so happy to have nothing to put in the case.", _look=PROF, condition=["dc_fr_thanks"])]),
    (5, 11, _say("Captain's coat", "(A red coat with gold buttons. The left pocket has been chewed from the inside. By a small Vulpix, says the card.)", _look="unseen", no_tag=True)),
    (19, 9, _say("Museum helper", "The captain's Pokemon each had a job. Honchkrow kept the lookout, Nidoking rowed, Shiftry filled the sails with their leaves, and Mismagius sang the crew to sleep.",
                 "And Vulpix? Vulpix kept the captain's feet warm.", _look="sheet:b2_c29.png")),
    (20, 13, _say("Visitor", "I've read all the cards twice. Why isn't there a gift shop?", _look="sheet:b2_c25.png"))], title="Pirate Museum", keep=False))
_fr.door("cottage_e", "house", "cottage_e", _room("kalos", "SANTALUNE_CITY", "house_cafe", [
    (7, 2, _say("Grandmother", "When I was a girl, a black bird came to this window every full moon. It looked in, and flew away east. It wore a tiny silver whistle!", _look="sheet:b2_c26.png")),
    (4, 4, _say("Treasure hunter", "I've dug up this whole island. I have found nine spoons.", _look="sheet:b2_c57.png"))]))
_fr.door("cottage_w", "house", "cottage_w", _room("kalos", "COUMARINE_CITY", "house_scarf", [
    (13, 2, _say("Hat maker", "Pirate hats, paper, for Vulpix! It began as a joke. Now they won't leave the house without one.", _look="sheet:b2_c22.png")),
    (7, 7, _say("Eevee fan", "Somebody saw three wild Eevee on a floating log, out by the whirlpool! They were waving.", _look="sheet:b2_c8.png"))]))
_fr.door("cabin", "house", "cabin", _room("kalos", "COUMARINE_CITY", "house_scarf", [
    (13, 2, _say("Old rower", "The whirlpool's there to keep people OUT, if you ask me. The sea doesn't stir itself for nothing.", _look="sheet:b2_c28.png"))]))
FROND_ISLAND = _fr.done(route=True, split=True)


# ---- the island on no map: the bay, the stone door, the wood above, and the star on the mountain top
def _desert(scene, open_):
    """The deserted island, before the star fills with water (the ship still on the sand) and after (its hidden stairs open)."""
    m = Map("DESERTED_ISLAND", {}, scene=scene)
    m.person(47, 90,
             _say("Alexa", "Alexa: Look at that ship! It's been sitting there for a hundred years, and it still has flowers on it.",
                  "Alexa: Helioptile and I will take pictures down here. Your chart must be for that door in the cliff!", _look=ALEXA, condition=[DE_LAND, "not:" + DE_STAR]),
             _say("Alexa", "Alexa: The whole island shook, and the ship just... slid off the sand and floated away into the bay! What did you DO up there?", _look=ALEXA,
                  condition=[DE_STAR, "not:" + DE_MALVA]),
             {"text": "Alexa ", "action": "EVENT", "_look": ALEXA, "condition": [DE_MALVA, "not:" + FR_DONE], "event": {"flag": FR_DONE, "heal": True, "gift_item": {"RARE_CANDY": 3},
              "lines": ["Alexa: They came out of the cave, got into a submarine, and left. A TV crew. With a submarine!",
                        "Alexa: Now, listen. I've got the best story of my whole life in this camera. The ship, the star, the treasure...",
                        "Alexa: And if I print it, there'll be a thousand people here next week. With spades.",
                        "(She looks up at the mountain for a while. Then she presses a button. Beep. Beep. Beep.)",
                        "Alexa: Oops. All gone. How clumsy of me! ...Some places should stay off the map. Shall we go home?",
                        "Alexa: Clair, the dragon master, is on Cave Island this week. I'd love an interview. Meet you there?"]}},
             _say("Alexa", "Alexa: No pictures. Just the two of us, and five very good friends. I think that's the best kind of secret.", _look=ALEXA, condition=[FR_DONE, "not:" + KS_ASK]),
             _say("Alexa", "Alexa: The old ship's in the bay now, but you can still climb aboard from the rocks. Reporters read the last page twice!", _look=ALEXA,
                  condition=[KS_ASK, "not:" + KS_STONE]),
             {"text": "Alexa", "action": "EVENT", "_look": ALEXA, "condition": [KS_STONE, "not:" + KS_DONE], "event": {"flag": KS_DONE, "heal": True,
              "gift_item": {"OLD_KEY_STONE": 1}, "lines": [
                  "Alexa: Meloetta?! The Captain's singer was a MELOETTA? And it kept his stone for a hundred years... Show me!",
                  "(You open your hand. The little grey stone has a twist of light inside, just like the Houndoominite's.)",
                  "Alexa: It's a Key Stone. A very old one, before anybody learned to cut them. Hold still...",
                  "(She takes the strap off her camera, winds it round the stone three times, and ties it round your wrist.)",
                  "Alexa: There! Now, listen. A stone this old only knows one song. It'll wake the Houndoominite, and nothing else.",
                  "Alexa: And it only works here, where it was found. In Kalos you'll need a proper Key Stone, and the people who give those are very particular.",
                  "Alexa: Give a Houndoom the Houndoominite, and the Old Key Stone will do the rest. No pictures this time either. Promise!"]}},
             _say("Alexa", "Alexa: A Mega Houndoom, on the Decolore Islands! Not one reader would believe me. That's how you know it's a good secret.", _look=ALEXA, condition=[KS_DONE]))
    m.person(49, 91, {"text": "Helioptile", "action": "EVENT", "_look": "mon:694", "condition": [DE_LAND], "event": {
        "lines": ["(Helioptile is minding the boat. It's looking forward to going home.)"], "ask": "GO BACK?", "cancel": ["(Helioptile shuts its eyes, and opens its frills to the sun.)"],
        "travel_choices": [{"text": "Frond Island", "to": "FROND_ISLAND", "requires": [], "land_floor": [0, 70, 51]}]}})
    m.person(43, 87,
             _do("Old ship", "unseen", ["not:" + DE_STAR], DE_LOG, [
                 "(An old pirate ship. Roses have climbed right up the mast. In a dry corner there's a book, wrapped in oilcloth.)",
                 "(\"My crew: Honchkrow, on lookout. Nidoking, at the oars. The Shiftry, for wind. The Mismagius, for songs.\")",
                 "(\"And little Vulpix, who keeps my feet warm. I've told them: let nobody by who doesn't know you all. I'll be back before the flowers fade.\")",
                 "(That's the last page.)"]),
             _do("Old ship", "unseen", [KS_ASK], KS_LOG, [
                 "(The old ship rocks in the shallows. You climb up from the rocks. The log is still in its dry corner.)",
                 "(You turn to the last page. Then you turn it again: two pages have stuck together, round a pressed rose.)",
                 "(\"Last of all, my stone for the hound. I've left it with the one who sang for us, who never liked to be seen.\")",
                 "(\"Hum my crew's song at the stone that sings, and she'll come. Honchkrow, on lookout. Nidoking, at the oars...\")"], no_tag=True),
             _say("Old ship", "(\"Hum my crew's song at the stone that sings, and she'll come.\" The stone that sings... the Mismagius on the mountain top?)",
                  _look="unseen", no_tag=True, condition=[KS_LOG]),
             _say("Old ship", "(\"Honchkrow, on lookout. Nidoking, at the oars. The Shiftry, for wind. The Mismagius, for songs. And little Vulpix, who keeps my feet warm.\")",
                  _look="unseen", no_tag=True, condition=[DE_LOG, "not:" + DE_STAR]))
    m.person(42, 81, {"text": "Stone door", "action": "EVENT", "_look": "sheet:dc_code_door.png", "no_tag": True, "condition": ["not:" + DE_DOOR], "event": {
        "lines": ["(The cave mouth is shut by a wall of stone, cut in nine squares. Each has a bit of a picture on it. They're all muddled up.)", "(You unroll the joined chart...)"],
        "minigame": "code_door", "win_flag": DE_DOOR, "won": ["(The nine squares slide back, one after another. Cool air comes out of the dark. It smells of roses and old rope.)"]}}, on=True)
    # the tunnel up through the rock, from the bay to the wood
    x, y = m.g["doors"]["door"]
    x2, y2 = m.g["doors"]["top"]
    make = _room("alola", "VAST_PONI_CANYON", "cave2b", [
        (17, 9, [_say("Mismagius", "(Two Mismagius float across the tunnel, side by side. They're waiting for something. If only you knew more about them...)", "(Perhaps the old ship on the beach could tell you.)",
                      _look="mon:429", condition=["not:" + DE_LOG]),
                 {"text": "Mismagius", "action": "EVENT", "_look": "mon:429", "condition": [DE_LOG, "not:" + DE_MIS], "event": {
                     "lines": ["(Two Mismagius drift out of the wall. When they sing, you hear a man's voice: kind, and a bit hoarse.)", "Voice: If you're a friend of mine, you'll know this. Who kept my feet warm?"],
                     "quiz_flag": DE_MIS, "must_be_right": True, "quiz": [{"q": "Who kept the captain's feet warm?", "options": ["Honchkrow", "Shiftry", "Vulpix", "Nidoking"], "right": 2}],
                     "wrong": ["(The tunnel spins. You walk forward, and come out just where you started. The Mismagius giggle.)"],
                     "after": ["(The singing stops. The two Mismagius look at one another.)", "(One of them bows. Then they fade into the rock, humming, and the way is clear.)"]}}]),
        (8, 7, _say("Star stone", "(An old stone with a star on it. Five points, and a name under each. The top one is smaller than the others, and has a paw print.)", _look="unseen", no_tag=True))],
        title="The Captain's Tunnel", keep=False, shut=[(11, 17)], outs={"v": ([(6, 12)], "OUT:%d,%d" % (x, y)), "z": ([(29, 13), (30, 13)], "OUT:%d,%d" % (x2, y2))})

    def tunnel(out):
        r = make(out)
        for k in ("links", "landings", "split", "wild_tables"):
            r.pop(k, None)
        return r
    m.door("door", "house", "tunnel", tunnel)
    m.rows[y2][x2] = "D"
    m.m["inside"]["%d,%d" % (x2, y2)] = "tunnel"
    # the wood on top of the cliffs
    m.person(40, 58, {"text": "Nidoking", "action": "EVENT", "_look": "mon:34", "condition": ["dc_de_chase", "not:" + DE_NIDO], "_from_event": "dc_de_nido", "event": {
        "lines": ["Nidoking: NIIIDO!", "(It's standing between you and three very small Eevee.)"]}})
    m.person(38, 60, _say("Three Eevee", "Eevee: Vee! Vee! Vee!", "(They're all hiding behind one leaf.)", _look="mon:133", no_tag=True, condition=["dc_de_chase", "not:" + DE_NIDO]))
    m.person(43, 60, _say("Nidoking ", "Nidoking: Nido.", "(It has gone back to its post. It gives you a nod, as one sailor to another.)", _look="mon:34", condition=[DE_NIDO]))
    for i, (a, b) in enumerate(((48, 58), (50, 59), (49, 61))):
        m.person(a, b, _say("Eevee" + " " * i, *(["Eevee: Vee!", "(They follow you everywhere now. When you look round, they stop, and pretend to be flowers.)"],
                            ["Eevee: Veeee?", "(It wants to know what's in your bag. It has already looked twice.)"], ["Eevee: Vee.", "(This one's asleep on the others' tails.)"])[i],
                            _look="mon:133", condition=[DE_NIDO, "not:" + DE_TRIO]))
    # the foot of the mountain: three Shiftry, and their wind
    m.person(60, 55, {"text": "Shiftry", "action": "EVENT", "_look": "mon:275", "condition": [DE_NIDO, "not:" + DE_SHIF], "event": {
        "lines": ["(Three Shiftry lift their leaf fans. WHOOSH! You slide six steps backwards.)", "(They did this for the captain: they filled his sails. But even the best wind has to stop for breath.)"],
        "quiz_flag": DE_SHIF, "must_be_right": True, "quiz": [{"q": "How will you get by?", "options": ["Run straight into the wind", "Go when they breathe in", "Shout at them"], "right": 1}],
        "wrong": ["(WHOOSH! You're back among the trees, with leaves in your hair.)"],
        "after": ["(Whoosh... whoosh... and then all three breathe in. NOW! You run between them and up the slope.)", "(The Shiftry look at each other. Then they clap, with a sound like rain on leaves.)"]}},
             _say("Shiftry", "(Three Shiftry stand across the slope like a fence. They won't look at you: something is roaring in the wood.)", _look="mon:275", condition=["not:" + DE_NIDO]), on=True)
    m.person(59, 55, _say("Shiftry ", "Shiftry: Shiff.", _look="mon:275", no_tag=True, condition=["not:" + DE_SHIF]), on=True)
    m.person(61, 55, _say("Shiftry  ", "Shiftry: Shiff!", _look="mon:275", no_tag=True, condition=["not:" + DE_SHIF]), on=True)
    m.person(63, 57, _say("Shiftry ", "(They're sweeping the path with their leaves. It's the tidiest deserted island you've ever seen.)", _look="mon:275", condition=[DE_SHIF]))
    # the mountain top: four statues, an empty stone, and the star
    m.person(44, 28,
             {"text": "Ninetales", "action": "EVENT", "_look": "mon:38", "condition": ["dc_de_top", "not:" + DE_NINE], "_from_event": "dc_de_nine", "event": {
                 "lines": ["(Nine white tails, and eyes like two lamps. She's standing in front of the empty stone, and she won't let you near it.)"]}},
             {"text": "Ninetales ", "action": "EVENT", "_look": "mon:38", "condition": [DE_NINE, "not:" + DE_STAR], "_from_event": "dc_de_star", "event": {
                 "lines": ["(Ninetales walks round you, once. Then she stops in front of the fifth stone. It's very small. It was made for a Vulpix.)"]}},
             _say("Ninetales ", "Ninetales: Kyuuu...", "(She's looking out over the bay, at the ship. Its mast is full of roses.)", _look="mon:38", condition=[DE_STAR]))
    m.person(39, 32, _say("Statue of Honchkrow", "(A stone Honchkrow, looking far out to sea. \"On lookout,\" says the stone.)", _look="unseen", no_tag=True))
    m.person(53, 32, _say("Statue of Shiftry", "(A stone Shiftry, with its leaf fans. \"For wind,\" says the stone.)", _look="unseen", no_tag=True))
    m.person(41, 40, {"text": "Statue of Mismagius", "action": "EVENT", "_look": "unseen", "no_tag": True, "condition": [KS_LOG, "not:" + KS_SING], "event": {
                 "lines": ["(The stone Mismagius is humming. You put your hand on it, and hum the captain's song with it.)",
                           "(\"Honchkrow, on lookout. Nidoking, at the oars. The Shiftry, for wind...\")"],
                 "quiz_flag": KS_SING, "must_be_right": True, "quiz": [{"q": "What comes next in the captain's song?", "options": [
                     "And Vulpix, at the wheel", "The Mismagius, for songs", "Honchkrow, at the oars"], "right": 1}],
                 "wrong": ["(The humming stops. The stone is just a stone. Perhaps the log on the old ship has it right.)"],
                 "after": ["(\"...The Mismagius, for songs. And little Vulpix, who keeps my feet warm.\")",
                           "(Somebody sings the last line with you. It isn't the statue. It's coming from the star.)"]}},
             _say("Statue of Mismagius", "(A stone Mismagius. You could swear that it's humming. \"For songs,\" says the stone.)", _look="unseen", no_tag=True, condition=["not:" + KS_LOG]),
             _say("Statue of Mismagius", "(A stone Mismagius. You could swear that it's humming. \"For songs,\" says the stone.)", _look="unseen", no_tag=True, condition=[KS_SING]))
    m.person(46, 30,
             {"text": "Meloetta", "action": "BOSS", "color": "PURPLE", "_look": MELOETTA, "condition": [KS_SING, "not:" + MELOETTA_WON],
              "boss": {"id": 648, "name": "Meloetta", "level": 60, "victory_flag": MELOETTA_WON, "lines": [
                  "(A small Pokemon with long green hair floats down onto the star. It has been singing up here, unseen, for a hundred years.)",
                  "(It holds out a little grey stone... then snatches it back, and sings at you. First, it wants to see what kind of crew you are!)"]}},
             _do("Little grey stone", "unseen", [MELOETTA_WON], KS_STONE, [
                 "(Where Meloetta sang, a little grey stone lies in the water that runs round the star.)",
                 "(It's rough, and no bigger than a button, and there's a twist of light inside. The captain's stone for the hound!)",
                 "(Alexa will want to see this. She's waiting down on the beach.)"], no_tag=True))
    m.person(50, 40, _say("Statue of Nidoking", "(A stone Nidoking, with big strong arms. \"At the oars,\" says the stone.)", _look="unseen", no_tag=True))
    m.person(46, 33, _say("Star in the ground", "(A star with five points, cut deep in the earth, and as dry as a bone. Four of its points have a statue. The fifth has only an empty stone.)", _look="unseen", no_tag=True, condition=["not:" + DE_STAR]),
             _say("Star in the ground", "(Clear water runs round the star, from point to point, and never stops.)", _look="unseen", no_tag=True, condition=[DE_STAR]))
    if open_:
        m.door("vault", "house", "vault", _room("kalos", "SEA_SPIRITS_DEN", None, [
            (9, 4, [
                {"text": "Captain's chest", "action": "EVENT", "_look": CHEST, "condition": ["not:" + DE_CREW], "_from_event": "dc_de_crew", "event": {"lines": [
                    "(A sea chest, bound with iron. You put your hand on the lid... and a bright white light goes on behind you.)",
                    "Malva: And there it is! Hold that pose, darling. You found it, you opened the door, you did all the walking. I couldn't have asked for more.",
                    "Malva: Now step aside, please. My assistant will take it from here."]}},
                {"text": "Captain's chest ", "action": "EVENT", "_look": CHEST, "condition": [DE_CREW, "not:" + DE_CHEST], "event": {"flag": DE_CHEST,
                 "gift_item": {"FIRE_STONE": 1, "WATER_STONE": 1, "THUNDER_STONE": 1, "MOON_STONE": 1, "HOUNDOOMINITE": 1}, "lines": [
                    "(The lid creaks open. There's no gold. There's a spyglass, a very old sock, and a box of stones that shine in every colour.)",
                    "(On top lies a note: \"For my crew, so that each of you can become whoever you like. Your friend, the Captain.\")",
                    "(At the very bottom is one more stone. It's round, black and red, with a twist of light inside. You've never seen anything like it.)"]}},
                _say("Captain's chest", "(The spyglass, the sock and the note are still here. They belong here.)", _look=CHEST, condition=[DE_CHEST])]),
            (12, 7, {"text": "Malva", "action": "EVENT", "_look": MALVA, "condition": [DE_CHEST, "not:" + DE_MALVA], "event": {"flag": DE_MALVA, "lines": [
                "Malva: Rubbish, all of it. Pebbles! ...Except that one. The red and black one. Let me see that.",
                "Malva: Houndoominite. Under an old sock, at the end of the world. How perfectly funny.",
                "Malva: You don't know what it is, do you? No. Hardly anybody does, outside Kalos. Name your price. I'm serious.",
                "(You shake your head. For a moment she isn't smiling at all.)",
                "Malva: No? Then look after it. One day somebody will show you what it's for. It might even be me.",
                "(Her heels click away up the stairs. The light goes out.)"]}}),
            (13, 8, _say("Show assistant", "Assistant: A sock. Three weeks at sea for a SOCK.", _look=CREW, condition=[DE_CREW, "not:" + DE_MALVA])),
            (7, 7, [
                {"text": "Three Eevee", "action": "EVENT", "_look": "mon:133", "condition": [DE_CHEST, "not:" + DE_TRIO], "_from_event": "dc_de_trio", "event": {
                    "lines": ["(The three Eevee have followed you down. They look at the box of stones. Then they look at Ninetales, who has come down behind them.)"]}},
                _say("Vaporeon", "Vaporeon: Vapooo!", "(It wants to go and swim in the star.)", _look="mon:134", condition=[DE_TRIO])]),
            (6, 8, _say("Jolteon", "Jolteon: Jolt!", "(All its fur is standing up. It's very proud of that.)", _look="mon:135", condition=[DE_TRIO])),
            (8, 9, _say("Flareon", "Flareon: Flaaa.", "(It has found the captain's sock, and is keeping it warm.)", _look="mon:136", condition=[DE_TRIO]))],
            title="The Captain's Treasure", keep=False))
    m.m["scenes"] = [
        {"trigger": {"zone": [36, 86, 56, 93]}, "condition": ["not:" + DE_LAND], "flag": DE_LAND, "cast": [
            {"sheet": ALEXA[6:], "from": [48, 91], "path": [[47, 90]], "face": "l", "stay": True, "look": [38, 88, None, 0, 34, 16], "lines": [
                "Alexa: Oh... Oh, {player_name}. Look at it.", "(A pirate ship. A real one. It's sitting on the sand as if somebody had only just gone ashore.)"]},
            {"as": 0, "path": [[47, 90]], "face": "u", "look": [42, 82, None, 0, 26, 12], "lines": [
                "Alexa: And there's a door in the cliff! Nine squares, just like the chart. Well, treasure hunter? After you!"]}]},
        {"trigger": {"zone": [28, 54, 36, 62]}, "condition": [DE_MIS, "not:dc_de_chase"], "flag": "dc_de_chase", "cast": [
            {"sheet": "mon:133", "from": [50, 58], "path": [[38, 60]], "face": "l", "stay": True, "look": [42, 58, None, 0, 34, 16], "lines": ["Eevee: Vee! Vee! VEEE!"]},
            {"sheet": "mon:34", "from": [54, 58], "path": [[40, 58]], "face": "l", "stay": True, "cry": 34, "shake": 300, "lines": [
                "Nidoking: NIIIDOOO!", "(Three little Eevee shoot past you and hide behind a leaf. Nidoking has seen you. It has seen a STRANGER.)"]}]},
        {"trigger": {"zone": [40, 38, 52, 42]}, "condition": [DE_SHIF, "not:dc_de_top"], "flag": "dc_de_top", "cast": [
            {"sheet": "mon:430", "from": [39, 26], "path": [[46, 31]], "fly": True, "face": "d", "stay": True, "cry": 430, "look": [46, 31, None, 0, 34, 17], "lines": [
                "Honchkrow: Krow! KROW! KROOOW!", "(A big black bird drops out of the sky, with a tiny silver whistle in its beak. It blows it.)"]},
            {"sheet": "mon:38", "from": [44, 26], "path": [[44, 28]], "face": "d", "stay": True, "cry": 38, "lines": [
                "(Something white comes out from behind the empty stone. One tail. Two. Three... NINE.)"]}]}]
    m.ball(16, 60, "SUN_STONE", "a Sun Stone", "dc_item_deserted_1")
    m.ball(70, 66, "MAX_ELIXIR", "a Max Elixir", "dc_item_deserted_2")
    m.ball(28, 81, "PEARL_STRING", "a Pearl String", "dc_item_deserted_3")
    m.hide(58, 88, "BIG_PEARL")
    m.hide(42, 66, "RARE_CANDY")
    m.hide(20, 40, "BIG_MUSHROOM")
    return m.done(route=True, split=True, landings=[[45, 90]])


DESERTED_ISLAND = dict(_desert("DESERTED_ISLAND_STAR", True), story_live=True, story_maps=[{"when": ["not:" + DE_STAR], "map": _desert("DESERTED_ISLAND", False)}])

# ================================================================================= 11. Cave Island (BW136, D6 12-21)
# Somebody has driven right through the flower meadow, and two Dragonite are blaming each other. The tracks lead to a truck, jammed in the
# mouth of the great cave: the crew's "sound gear" is inside, and every Pokemon that lived there has fled. All but one, which can't.
CV_IN, CV_TRACK, CV_FLEE, CV_TELL, CV_OPEN = "dc_cv_in", "dc_cv_track", "dc_cv_flee", "dc_cv_tell", "dc_cv_open"
CV_S1, CV_S2, CV_CREW, CV_S3, CV_DRUD, CLAIR_WON, CV_DONE = "dc_cv_s1", "dc_cv_s2", "dc_cv_crew", "dc_cv_s3", "dc_cv_drud", "decolore_clair", "dc_cv_done"
CLAIR, DRUD = "sheet:hg_gsleader8.png", "mon:621:shiny"


def _mouth(m, name, letter, to, land):
    """A cave mouth between two maps: out by its very tile, in by the one in front of the other mouth."""
    x, y = m.g["doors"][name]
    m.rows[y][x] = letter
    m.m["exits"][letter] = to
    m.m["edge_to"]["%d,%d" % (x, y)] = list(land)


def _cave_isle(scene, open_):
    """Cave Island, with the truck jammed in the cave mouth, and with it shoved aside."""
    m = Map("CAVE_ISLAND", {}, scene=scene)
    _dock(m, 43, 96, "DECOLORE_FERRY")
    if open_:
        _mouth(m, "mouth", "e", "DECOLORE_GREAT_CAVE", (25, 50))
        _mouth(m, "ledge", "f", "DECOLORE_GREAT_CAVE", (18, 19))
    else:
        for k in ("mouth", "ledge"):
            m.rows[m.g["doors"][k][1]][m.g["doors"][k][0]] = "c"
    m.person(42, 85, _say("Porter", "Porter: Cave Island. The cave's very big and very old, and very quiet. It was quiet, I mean. Do you hear that hum?",
                          "Porter: The path goes up through the wood. The flower meadow's on the right.", _look=STEWARD, condition=["not:" + CV_S3]),
             _say("Porter", "Porter: Quiet again! I can hear my own watch. It's slow.", _look=STEWARD, condition=[CV_S3]))
    _guard(m, 48, 85)
    # ---- the meadow
    m.person(60, 65,
             _say("Clair", "Clair: Look at the flat flowers, just there. Whoever drove through here had better have a very good reason.", _look=CLAIR, condition=[CV_IN, "not:" + CV_FLEE]),
             _do("Clair", CLAIR, [CV_FLEE], CV_TELL, [
                 "Clair: A truck? They drove a TRUCK through here, and jammed it in the cave?",
                 "Iris: So it wasn't your Dragonite! And it wasn't mine! Did you hear that, you two?",
                 "(The two Dragonite look at the tracks. They look at one another. Then they both look towards the cave, and smoke comes out of their noses.)",
                 "Clair: Oh dear. I'd get there first, if I were you."]),
             _say("Clair", "Clair: To the cave, quickly! I've never seen two Dragonite agree so fast.", _look=CLAIR, condition=[CV_TELL, "not:" + CV_OPEN]))
    m.person(63, 66,
             _say("Iris", "Iris: Dragonite, say sorry! ...No? Then YOU say sorry! Ugh! Dragons are such little kids!", _look=IRIS, condition=[CV_IN, "not:" + CV_TELL]),
             _say("Iris", "Iris: Go, Dragonite! Not THROUGH the flowers! Go ROUND!", _look=IRIS, condition=[CV_TELL, "not:" + CV_OPEN]),
             _say("Iris", "Iris: They're planting new flowers together. Well, Clair's is planting, and mine's sitting on them.", _look=IRIS, condition=[CV_OPEN]))
    m.person(65, 67, _say("Cilan", "Cilan: A clash of two strong flavours! It only wants a pinch of patience. And perhaps a biscuit.", _look=CILAN, condition=["not:" + CV_OPEN]),
             _say("Cilan", "Cilan: Fire and thunder, and now a hint of garden soil. What a splendid finish!", _look=CILAN, condition=[CV_OPEN]))
    m.person(60, 60, _say("Clair's Dragonite", "Dragonite: Graaah!", "(It points a claw at the other one, and then at the flowers.)", _look="mon:149", condition=[CV_IN, "not:" + CV_TELL]),
             _say("Clair's Dragonite", "Dragonite: Drago!", "(It's patting down the earth round a very small flower.)", _look="mon:149", condition=[CV_OPEN]))
    m.person(64, 60, _say("Iris's Dragonite", "Dragonite: Groooh!", "(It folds its arms, and turns its back.)", _look="mon:149", condition=[CV_IN, "not:" + CV_TELL]),
             _say("Iris's Dragonite", "Dragonite: Grooo?", "(It's sitting on the watering can.)", _look="mon:149", condition=[CV_OPEN]))
    m.person(62, 68,
             _say("Flat flowers", "(The flowers here are squashed quite flat.)", _look="unseen", no_tag=True, condition=["not:" + CV_IN]),
             {"text": "Flat flowers ", "action": "EVENT", "_look": "unseen", "condition": [CV_IN, "not:" + CV_TRACK], "event": {
                 "lines": ["(You kneel down. Two long lines go through the flowers, side by side, as straight as a ruler. There's a pattern in the mud.)"], "quiz_flag": CV_TRACK, "must_be_right": True,
                 "quiz": [{"q": "What made these?", "options": ["Two dragon tails", "Somebody's sledge", "The wheels of a truck"], "right": 2}],
                 "wrong": ["(No... look at the pattern. Zigzag, zigzag, zigzag. And there's a drop of oil.)"],
                 "after": ["(Wheels! They come up from the beach, go straight through the meadow, and turn left, into the wood. Towards the cave.)"]}},
             _say("Flat flowers", "(Wheel marks, and a drop of oil. They lead off into the wood, to the west.)", _look="unseen", no_tag=True, condition=[CV_TRACK, "not:" + CV_OPEN]),
             _say("New flowers", "(Somebody with very large claws has planted these. They're all a bit crooked, and quite lovely.)", _look="unseen", no_tag=True, condition=[CV_OPEN]))
    # ---- the cave mouth
    m.person(40, 52, _say("Show assistant", "Assistant: No entry! We're recording... silence. For a show about silence. You're ruining it!", "(The truck is stuck fast. Something inside the cave goes hummmmm.)",
                          _look=CREW, condition=[CV_FLEE, "not:" + CV_OPEN]))
    m.person(46, 51, _say("Camera operator", "Camera operator: I told her it wouldn't fit. I said, that's a cave, not a garage.", _look=CAMERA, condition=[CV_FLEE, "not:" + CV_OPEN]))
    if not open_:
        m.person(43, 48, _say("Truck", "(It's jammed right across the cave mouth. You push. It doesn't even wobble.)", _look="unseen", no_tag=True))
    m.person(33, 57, _say("Woobat", "Woobat: Woo...", "(It's hanging from your sleeve, upside down, with its wings over its ears.)", _look="mon:527", condition=[CV_FLEE, "not:" + CV_S3]))
    m.person(48, 55, _say("Roggenrola", "Roggenrola: Rog.", "(It's sitting in the grass, looking at its front door.)", _look="mon:524", condition=[CV_FLEE, "not:" + CV_S3]))
    m.person(28, 58, _say("Foongus", "(It's pretending to be a Poke Ball. It's shaking too much for that.)", _look="mon:590", condition=[CV_FLEE, "not:" + CV_S3]))
    # ---- the ledge, behind the cave
    m.person(59, 40, {"text": "Clair ", "action": "EVENT", "_look": CLAIR, "condition": [CV_DRUD, "not:" + CLAIR_WON], "_from_event": "dc_cv_clair", "event": {"lines": [
        "Clair: So this is where the cave comes out! You can see every island from here.",
        "Clair: You sat down in front of an angry dragon and WAITED. I know grown dragon masters who can't do that.",
        "Clair: I'd like to see what else you can do. Show me your dragon spirit!"]}},
             _say("Clair ", "Clair: Druddigon and I leave for Blackthorn City tomorrow. Come and see us one day. Bring Oran Berries!", _look=CLAIR, condition=[CLAIR_WON]))
    m.person(63, 40, _say("Druddigon", "Druddigon: Drrr.", "(It looks out over the sea, and stretches its wings. It leans on Clair, very carefully, so as not to squash her.)", _look=DRUD, condition=[CV_DRUD]))
    m.person(46, 83,
             _do("Alexa", ALEXA, [CLAIR_WON], CV_DONE, [
                 "Alexa: I missed it? I MISSED it? Two Dragonite, a truck, a rare Druddigon, and I was on the telephone!",
                 "Alexa: But listen. That truck was rented, and so was the submarine. I followed the bills, one by one, all the way back to Kalos.",
                 "Alexa: They aren't paid by the news. They're paid by a laboratory, in Lumiose City. It has no name on the door.",
                 "Alexa: Who has a laboratory, and a famous reporter, and wants every strange energy in the world? ...I don't know yet. But I'm going to.",
                 "Alexa: Take these. And if you see that friendly smile again, don't believe it."],
                 gift_item={"DRAGON_FANG": 1, "RARE_CANDY": 3, "MAX_REVIVE": 2}, heal=True),
             _say("Alexa", "Alexa: A laboratory with no name... I've got a boat to catch. Take care of yourself, {player_name}!", _look=ALEXA, condition=[CV_DONE]))
    m.m["scenes"] = [
        {"trigger": {"zone": [54, 61, 66, 71]}, "condition": ["not:" + CV_IN], "flag": CV_IN, "cast": [
            {"sheet": "mon:149", "from": [60, 60], "path": [[60, 60]], "face": "r", "stay": True, "cry": 149, "look": [62, 62, None, 0, 32, 14], "lines": ["Dragonite: GRAAAH!"]},
            {"sheet": "mon:149", "from": [64, 60], "path": [[64, 60]], "face": "l", "stay": True, "cry": 149, "shake": 300, "lines": ["Dragonite: GROOOH!", "(They're nose to nose. The grass between them has started to smoke.)"]},
            {"sheet": IRIS[6:], "from": [66, 67], "path": [[63, 66]], "face": "l", "stay": True, "lines": ["Iris: YOUR Dragonite squashed the flowers!"]},
            {"sheet": CLAIR[6:], "from": [57, 65], "path": [[60, 65]], "face": "r", "stay": True, "lines": [
                "Clair: Mine was asleep all morning. YOURS did it. Look at those feet!",
                "Clair: ...Forgive me, we have company. I'm Clair, from Blackthorn City. I came to these islands to train with dragons, not to quarrel with one.",
                "Clair: You have sharp eyes. Look at the flowers, over there. Tell me: which of these two did it?"]}]},
        {"trigger": {"zone": [32, 49, 47, 56]}, "condition": [CV_TRACK, "not:" + CV_FLEE], "flag": CV_FLEE, "cast": [
            {"sheet": "mon:527", "from": [47, 50], "path": [[33, 57]], "fly": True, "face": "d", "stay": True, "cry": 527, "look": [43, 49, None, 0, 30, 14], "lines": ["(Woobat, Swoobat, Roggenrola, Foongus... They pour past the truck and out into the wood. Every one of them is running from the noise.)"]},
            {"sheet": CREW[6:], "from": [44, 50], "path": [[40, 52]], "face": "l", "stay": True, "lines": [
                "Assistant: Out, out, out! That's it! Every last one! The boss wants that cave EMPTY by tonight.",
                "Camera operator: What does the boss want with an empty cave?", "Assistant: Energy samples! I mean... atmosphere. For the show. Oh! It's YOU again."]},
            {"sheet": CAMERA[6:], "from": [47, 51], "path": [[46, 51]], "face": "l", "stay": True, "lines": ["Camera operator: The truck's stuck, by the way. Nobody's getting in. Not even us.", "(You'll need somebody a lot stronger than you are. Two somebodies, perhaps.)"]}]},
        {"trigger": {"zone": [32, 49, 47, 56]}, "condition": [CV_TELL, "not:" + CV_OPEN], "flag": "dc_cv_shove", "cast": [
            {"sheet": "mon:149", "from": [58, 60], "path": [[46, 50]], "fly": True, "face": "l", "stay": True, "cry": 149, "look": [43, 49, None, 0, 26, 12], "lines": ["(Something orange comes down out of the sky. And something else orange.)"]},
            {"sheet": "mon:149", "from": [34, 60], "path": [[41, 50]], "fly": True, "face": "r", "stay": True, "cry": 149, "shake": 900, "lines": [
                "Assistant: Not the truck! It's RENTED!", "(Two Dragonite put their shoulders to it, side by side. One... two... HEAVE!)"]}], "then": "event:dc_cv_open"}]
    m.trainer(26, 68, "Hiker Boulder", "r")
    m.trainer(50, 62, "Ace Trainer Drake", "l")
    m.trainer(18, 54, "Ranger Hazel", "r")
    m.trainer(70, 45, "Black Belt Rocco", "l")
    m.person(37, 81, {"text": "Snack stall", "action": "EVENT", "_look": "sheet:b2_c66.png", "event": {"lines": ["Seller: Cave cakes! They only LOOK like rocks."],
                      "stock": ["OLD_GATEAU", "MOOMOO_MILK", "FRESH_WATER", "ESCAPE_ROPE", "MAX_REPEL", "HYPER_POTION"]}})
    m.person(50, 81, _say("Ranger", "The Pokemon in the great cave have lived there longer than there have been people. They never come out by day. So why are they all out?", _look="sheet:b2_c38.png", condition=["not:" + CV_S3]),
             _say("Ranger", "They've all gone home. I counted. And I got a very hard look from a Boldore.", _look="sheet:b2_c38.png", condition=[CV_S3]))
    m.sign(*m.board(47, 88), "CAVE ISLAND", "Up through the wood: the Great Cave. Please whisper.")
    m.sign(*m.board(41, 72), "TWO WAYS", "Left: the Great Cave. Right: the flower meadow.")
    m.sign(*m.board(59, 73), "THE FLOWER MEADOW", "Look, smell, but don't pick. No sitting, Dragonite. (This has been added in pencil.)")
    m.sign(*m.board(26, 55), "THE GREAT CAVE", "Mind your head. Mind the Foongus.")
    m.ball(18, 72, "DRAGON_SCALE", "a Dragon Scale", "dc_item_cave_1")
    m.ball(72, 56, "PP_UP", "a PP Up", "dc_item_cave_2")
    m.ball(22, 47, "HYPER_POTION", "a Hyper Potion", "dc_item_cave_3")
    m.hide(52, 58, "HONEY")
    m.hide(30, 73, "BALM_MUSHROOM")
    m.hide(69, 58, "NUGGET")
    m.door("hut", "house", "hut", _room("kalos", "SANTALUNE_CITY", "house_cafe", [
        (7, 2, _say("Cave guide", "There's a wind in the great cave that comes from nowhere. Follow it, and you'll come out on the ledge behind, over the sea.", _look="sheet:b2_c57.png")),
        (4, 4, {"text": "Nurse on holiday", "action": "EVENT", "_look": "sheet:b2_c78.png", "event": {"lines": ["Nurse: I'm on holiday. But I can't help it! Give me those Poke Balls. ...There! All better."], "heal": True}})], title="Cave Guide's Hut"))
    return m.done(route=True, split=True)


CAVE_ISLAND = dict(_cave_isle("CAVE_ISLAND_OPEN", True), story_live=True, story_maps=[{"when": ["not:" + CV_OPEN], "map": _cave_isle("CAVE_ISLAND", False)}])

# ---- the great cave: Resolution Cave seen in a mirror, in this island's colours (decolore_map_tools/greatcave.py)
_gc = Map("DECOLORE_GREAT_CAVE", {})
_mouth(_gc, "mouth", "e", "CAVE_ISLAND", (43, 45))
for _y in range(13, 23):   # (the way out to the ledge: the passage's whole end, and nothing past it)
    for _x in range(0, 16):
        if _gc.rows[_y][_x] != "c":
            _gc.rows[_y][_x] = "f" if _x == 15 else "c"
            if _x == 15:
                _gc.m["edge_to"]["15,%d" % _y] = [56, 39]
_gc.m["exits"]["f"] = "CAVE_ISLAND"
for _x in (24, 26):   # (the big mouth's whole width is the way out)
    _gc.rows[48][_x] = "e"
    _gc.m["edge_to"]["%d,48" % _x] = [43, 45]
for _y in (45, 46, 47):
    for _x in (24, 25, 26):
        _gc.rows[_y][_x] = "c"
_OFF = "(It's off. There's a sticker on the back: \"Property of the Laboratory. Do not lose!\")"


def _gear(x, y, before, wait, flag, hint, q, options, right, wrong, after):
    """One of the crew's loudspeakers: find the right switch."""
    _gc.person(x, y, _say("Loudspeaker", wait, _look="unseen", no_tag=True, condition=["not:" + before]),
               {"text": "Loudspeaker ", "action": "EVENT", "_look": "unseen", "condition": [before, "not:" + flag], "event": {
                   "lines": [hint], "quiz_flag": flag, "must_be_right": True, "quiz": [{"q": q, "options": options, "right": right}], "wrong": [wrong], "after": after}},
               _say("Loudspeaker", _OFF, _look="unseen", no_tag=True, condition=[flag]), on=True)


_gear(54, 51, CV_OPEN, "(HUMMMMM! It makes your teeth buzz.)", CV_S1, "(HUMMMMM! It makes your teeth buzz. On the back are three knobs, and somebody has written on them.)", "Which one will you turn?",
      ["VOLUME: up", "BASS: up", "VOLUME: down"], 2, "(HUMMMMMMMMMM! A small stone falls on your hat. Not that one!)",
      ["(Hummm... hum... click. The first one's quiet. In the dark, something lets out a long breath.)"])
_gear(33, 39, CV_S1, "(HUMMMMM! There's another one humming down below, by the way in. That one first: you can't hear yourself think.)", CV_S2,
      "(HUMMMMM! This one has no knobs at all. Just a long red cable, and a plug in a battery.)", "What will you do?",
      ["Pull out the plug", "Sing louder than it", "Put your hat over it"], 0, "(It doesn't help. A Woobat looks at you with pity.)",
      ["(Pop! Silence. Two round eyes blink at you from a crack in the wall. Then two more.)"])
_gc.person(31, 16,
           _say("Loudspeaker", "(HUMMMMM! It's the biggest one of all.)", _look="unseen", no_tag=True, condition=["not:" + CV_CREW]),
           _do("Loudspeaker ", "unseen", [CV_CREW], CV_S3, [
               "(The last one. One big red button. You press it with your elbow.)", "(Click.)",
               "(It's so quiet that you can hear water dripping, far away. And then, softly at first, a hundred little voices. They're coming home.)"], cry=527),
           _say("Loudspeaker", _OFF, _look="unseen", no_tag=True, condition=[CV_S3]), on=True)
_gc.person(33, 18, {"text": "Show assistant", "action": "EVENT", "_look": CREW, "condition": [CV_S2, "not:" + CV_CREW], "_from_event": "dc_cv_crew", "event": {"lines": [
    "Assistant: You again! You've switched off my bass AND my treble!", "Assistant: The boss needs this cave empty. There's something humming down there in the rock, and it's older than all of us. We only want to... record it."]}},
           _say("Show assistant", "Assistant: Shh! We're recording!", "(You can't hear a word. The loudspeakers down below are still humming.)", _look=CREW, condition=["not:" + CV_S2]))
_gc.person(35, 17, _say("Camera operator", "Camera operator: What? WHAT? I can't HEAR you!", _look=CAMERA, condition=["not:" + CV_CREW]))
_gc.person(27, 52, _say("Clair", "Clair: Go on ahead. Dragonite and I will hold the way open. ...Listen! Under the hum, there's a voice. Something in here is very angry, and very frightened.", _look=CLAIR, condition=["not:" + CV_S3]))
_gc.person(50, 53, _say("Swoobat", "Swoobat: Swoo!", "(It's back on its own bit of ceiling, and it's thrilled.)", _look="mon:528", condition=[CV_S1]))
_gc.person(38, 37, _say("Boldore", "Boldore: Bol.", "(It's back. It looks as if it had never left. It looks as if it had never moved in its life.)", _look="mon:525", condition=[CV_S2]))
_gc.person(40, 22, _say("Foongus", "(A Poke Ball! ...It winks at you. It's a Foongus, and it feels much better.)", _look="mon:590", condition=[CV_S3]))
_gc.person(21, 18,
           {"text": "Druddigon", "action": "EVENT", "_look": DRUD, "condition": [CV_S3, "not:dc_cv_calm1"], "event": {
               "lines": ["Druddigon: DRRRAAAGH!", "(A Druddigon, in colours you've never seen on one! It has a wall at its back, and its claws are up. The noise hurt it, and it couldn't fly out with the others.)"],
               "quiz_flag": "dc_cv_calm1", "must_be_right": True, "quiz": [{"q": "What will you do?", "options": ["Send out a Pokemon", "Put your Poke Balls on the ground", "Run"], "right": 1}],
               "wrong": ["(It roars so loudly that dust falls from the roof. That only made it more afraid.)"],
               "after": ["(You put them down, slowly, one by one. Druddigon watches your hands. The claws come down. A little.)"]}},
           {"text": "Druddigon ", "action": "EVENT", "_look": DRUD, "condition": ["dc_cv_calm1", "not:dc_cv_calm2"], "event": {
               "lines": ["(It's holding one wing oddly. There's a scratch on it.)"], "quiz_flag": "dc_cv_calm2", "must_be_right": True,
               "quiz": [{"q": "And now?", "options": ["Touch the wing", "Sit down and wait", "Shout for Clair"], "right": 1}],
               "wrong": ["(It snaps at the air, an inch from your nose. Too fast!)"],
               "after": ["(You sit down on the cold stone. You don't look at it. You hum a little tune. Nothing happens for a long, long time.)", "(Then you feel warm breath on the back of your neck.)"]}},
           {"text": "Druddigon  ", "action": "EVENT", "_look": DRUD, "condition": ["dc_cv_calm2", "not:" + CV_DRUD], "event": {
               "lines": ["(It sniffs at your bag. There's an Oran Berry in the side pocket.)"], "quiz_flag": CV_DRUD, "must_be_right": True,
               "quiz": [{"q": "How will you give it the Berry?", "options": ["Throw it", "Hold out an open hand", "Eat it yourself"], "right": 1}],
               "wrong": ["(It looks at you. It looks at the Berry. It looks deeply disappointed.)"],
               "after": ["(You hold out your hand. Very gently, with teeth as long as your fingers, Druddigon takes the Berry.)", "Clair: ...I've been standing here for ten minutes, and I didn't dare to breathe.",
                         "Clair: A Druddigon in those colours. I've dreamed of meeting one since I was small. Hello, you. Would you like to come and see the mountains where I live?",
                         "(Druddigon looks at Clair. It sniffs her cape. Then it puts its big heavy head on her shoulder.)",
                         "Clair: Oh! ...Thank you, {player_name}. Come outside, both of you. The way out is just past this rock, and I believe I owe you a battle."]}}, on=True)
_gc.trainer(45, 53, "Hiker Gus", "l")
_gc.trainer(39, 30, "Spelunker Dina", "d")
_gc.trainer(38, 21, "Ace Trainer Mira", "l")
_gc.ball(21, 53, "HARD_STONE", "a Hard Stone", "dc_item_gcave_1")
_gc.ball(31, 40, "DUSK_STONE", "a Dusk Stone", "dc_item_gcave_2")
_gc.ball(43, 21, "DRACO_PLATE", "a Draco Plate", "dc_item_gcave_3")
_gc.hide(56, 53, "STAR_PIECE")
_gc.hide(37, 33, "BIG_MUSHROOM")
DECOLORE_GREAT_CAVE = _gc.done(route=True, split=True)

# ================================================================================= 12. The comet island (BW137, D7 12-21)
# Every ten years a comet passes over a ruined castle, and the island's Pokemon dance. Tonight's the night; but the crew have knocked over
# Conley's statue, his ghosts are angry, and there's a dish on the summit that would drink the comet dry. Malva's last battle in Decolore.
CO_IN, CO_YARD, CO_GHOST, CO_MEDAL, CO_CALM = "dc_co_in", "dc_co_yard", "dc_co_ghosts", "dc_co_medal", "dc_co_calm"
MALVA_WON, CO_DONE = "decolore_malva_finale", "dc_co_done"
CROWN = "sheet:pt_princess.png"


def _comet(scene, passed):
    """The comet island: the dish on the summit and the comet over it, and the night after they've gone."""
    m = Map("COMET_ISLAND", {}, scene=scene)
    _dock(m, 41, 107, "DECOLORE_FERRY")
    _mouth(m, "castle", "e", "CONLEY_HALL", (15, 25))
    _mouth(m, "lift", "f", "CONLEY_HALL", (15, 4))
    m.person(40, 92, _say("Porter", "Porter: Nobody lives here now. There's only the old castle, up at the top. People come once every ten years, for the comet.",
                          "Porter: That's tonight! I've brought a cushion.", _look=STEWARD, condition=["not:" + CO_DONE]),
             _say("Porter", "Porter: Ten years to the next one. I'll keep the cushion.", _look=STEWARD, condition=[CO_DONE]))
    _guard(m, 47, 92)
    m.person(44, 88,
             _say("Alexa", "Alexa: The path goes round the hill, twice, up to the castle. Conley's statue is in the great hall.",
                  "Alexa: I'll put my camera up. If those three are about, keep an eye on them for me!", _look=ALEXA, condition=[CO_IN, "not:" + MALVA_WON]),
             _say("Alexa", "Alexa: I sent my story to Lumiose. They're printing it on PAGE ONE! They cut out the best bits, but still. Page one!",
                  "Alexa: Come and find me on the next island, {player_name}. There's an observatory. After tonight I want to know every star by name.", _look=ALEXA, condition=[CO_DONE]))
    m.person(49, 88, {"text": "Nurse with a tent", "action": "EVENT", "_look": "sheet:b2_c78.png", "event": {"lines": [
        "Nurse: I've waited ten years for tonight, so I'm not missing it! But my tent's open. Give me those Poke Balls. ...There!"], "heal": True}})
    m.person(35, 86, _say("Stargazer", "You can see it already, even by day. That pale smudge in the north. It'll be right over the castle tonight!", _look="sheet:b2_c33.png", condition=["not:" + CO_DONE]),
             _say("Stargazer", "I was so busy looking that I forgot to take a picture. So now I have to remember it. I think that's better.", _look="sheet:b2_c33.png", condition=[CO_DONE]))
    m.person(37, 87, _say("Stargazer's son", "I was minus two years old the last time. I don't remember it at all.", _look="sheet:b2_c10.png"))
    m.person(32, 78, {"text": "Camp stall", "action": "EVENT", "_look": "sheet:b2_c66.png", "event": {"lines": ["Seller: Hot cocoa! Blankets! Comet biscuits! They've got a tail, look."],
                      "stock": ["FRESH_WATER", "LEMONADE", "MOOMOO_MILK", "FULL_RESTORE", "REVIVE", "MAX_REPEL", "DUSK_BALL"]}})
    m.person(51, 62, _say("Historian", "Wild Pokemon attacked this island, long ago. Everybody ran for the boats. One young man walked the other way: Conley.",
                          "He didn't fight them. He sat down and talked. They became his friends for life. The people built him that ring of stones up there, so that they could all battle for fun.", _look="sheet:b2_c104.png"))
    # ---- the castle yard
    m.person(38, 52, _say("Show assistant", "Assistant: I'm not going back in. Something went \"gengar\" in my ear.", "(The great door is open. Cold air is coming out.)", _look=CREW, condition=[CO_YARD, "not:" + CO_CALM]))
    m.person(36, 53, _say("Camera operator", "Camera operator: We only wanted to see what was under the statue. Now it's under us. I mean... it fell over.", _look=CAMERA, condition=[CO_YARD, "not:" + CO_CALM]))
    m.person(52, 49, _say("Old stones", "(Half a wall, and a doorstep, worn down in the middle by a great many feet. And paws.)", _look="unseen", no_tag=True))
    # ---- the summit
    if not passed:
        m.person(44, 21, {"text": "Malva", "action": "EVENT", "_look": MALVA, "condition": ["dc_co_top", "not:" + MALVA_WON], "_from_event": "decolore_malva_finale", "event": {"lines": [
            "Malva: Still here? How very brave. The light's perfect. Shall we?"]}})
        m.person(39, 19, _say("Show assistant ", "Assistant: It's plugged in. I think it's plugged in. Is it meant to smoke?", _look=CREW, condition=["dc_co_top", "not:" + MALVA_WON]))
        m.person(45, 19, _say("Camera operator ", "Camera operator: She hasn't blinked for ten minutes. She only does that when it's not for the show.", _look=CAMERA, condition=["dc_co_top", "not:" + MALVA_WON]))
        m.person(42, 17, _say("Big dish", "(It isn't for television at all. Fat cables run from it to a row of glass jars. The jars are waiting for something.)", _look="unseen", no_tag=True))
    else:
        m.person(42, 22, _say("The ring of stones", "(A ring of old stones, and a floor worn smooth by battles. When the wind drops you can almost hear somebody cheering.)", _look="unseen", no_tag=True))
        m.person(47, 26, _say("Gengar", "Gengar: Geng! Gengar!", "(It wants to dance again. It'll have to wait ten years. It's practising.)", _look="mon:94"))
    m.m["scenes"] = [
        {"trigger": {"zone": [36, 86, 48, 91]}, "condition": ["not:" + CO_IN], "flag": CO_IN, "cast": [
            {"sheet": ALEXA[6:], "from": [46, 84], "path": [[44, 88]], "face": "l", "stay": True, "look": [43, 90, None, 0, 30, 19], "lines": [
                "Alexa: {player_name}! You made it! Do you know what tonight is?", "Alexa: Every ten years a comet flies right over this island. And when it does, all the Pokemon here dance. ALL of them. It's called the Comet Dance!",
                "Alexa: They learned it from a man called Conley, hundreds of years ago. It was his castle, up there.",
                "Alexa: But I'm worried. A great big energy, once in ten years... Who do we know who'd want THAT in a jar?"]}]},
        {"trigger": {"zone": [35, 47, 50, 53]}, "condition": [CO_IN, "not:" + CO_YARD], "flag": CO_YARD, "cast": [
            {"sheet": CREW[6:], "from": [42, 46], "path": [[42, 49], [38, 52]], "face": "r", "stay": True, "shake": 250, "look": [42, 51, None, 0, 28, 18], "lines": [
                "Assistant: AAAAAH! GHOSTS! REAL ONES! With TEETH!"]},
            {"sheet": CAMERA[6:], "from": [42, 46], "path": [[42, 50], [36, 53]], "face": "r", "stay": True, "lines": [
                "Camera operator: It wasn't me! The statue was like that when I leaned on it!",
                "Assistant: Forget the statue. The boss has the dish up on the summit already. And I'm staying HERE."]}]}]
    if not passed:
        m.m["scenes"] += [
            {"trigger": {"zone": [32, 22, 52, 32]}, "condition": [CO_CALM, "not:dc_co_top"], "flag": "dc_co_top", "cast": [
                {"sheet": MALVA[6:], "from": [42, 18], "path": [[44, 21]], "face": "d", "stay": True, "look": [42, 24, None, 0, 34, 22], "lines": ["Malva: And here's our star, right on time. Look up, darling. Isn't it lovely?"]},
                {"as": 0, "path": [[44, 21]], "face": "d", "look": [42, 17, None, 0, 3, 14], "lines": [
                    "Malva: All that power, and it flies away and nobody USES it. Ten years, and nobody has ever thought to bring a jar.",
                    "(Behind Malva the dish begins to hum. Far above, the comet's tail bends towards it, just a little.)",
                    "Malva: No cameras tonight. No smiles. You've been in every single one of my pictures, from Honey Island to here. I'd like to know what you're made of."]}],
             "then": "event:decolore_malva_finale"},
            {"trigger": {"zone": [30, 18, 54, 33]}, "condition": [MALVA_WON, "not:" + CO_DONE], "flag": "dc_co_dance", "cast": [
                {"sheet": ALEXA[6:], "from": [42, 31], "path": [[44, 27]], "face": "u", "stay": True, "look": [42, 29, None, 0, 32, 20], "lines": [
                    "Alexa: I saw it all from the stairs! I've got it on film! She's gone, {player_name}. The dish has stopped. Oh... oh, LOOK!"]},
                {"sheet": "mon:94", "from": [34, 30], "path": [[38, 24]], "face": "r", "stay": True, "cry": 94, "look": [42, 17, None, 0, 3, 14], "lines": [
                    "(The comet is right above you. The whole sky's as bright as day, and as blue as deep water.)"]},
                {"sheet": "mon:354", "from": [50, 30], "path": [[46, 24]], "fly": True, "face": "l", "stay": True, "lines": ["(Gengar holds out a paw to Banette. Banette takes it.)"]},
                {"sheet": "mon:477", "from": [36, 31], "path": [[42, 21]], "face": "d", "stay": True, "cry": 477, "lines": ["(Dusknoir claps its great big hands: one, two, THREE...)"]},
                {"sheet": "mon:35", "from": [30, 26], "path": [[35, 21]], "face": "r", "stay": True},
                {"sheet": "mon:714", "from": [54, 20], "path": [[48, 20]], "fly": True, "face": "l", "stay": True},
                {"sheet": "mon:607", "from": [53, 29], "path": [[49, 26]], "fly": True, "face": "l", "stay": True, "look": [42, 27, None, 0, 34, 17], "lines": [
                    "(And they dance. Noibat, Clefairy, Litwick, every Pokemon on the island. Round and round the ring of stones, under the comet.)",
                    "(Somebody pulls at your sleeve. It's Gengar. It seems that nobody's allowed to just stand and watch.)"]},
                {"sheet": CROWN[6:], "from": [42, 18], "path": [[42, 19]], "face": "d", "look": [42, 17, None, 0, 6, 13], "lines": [
                    "(On the far side of the ring stands the woman with the crown. She's laughing. The comet's light goes straight through her.)",
                    "Woman with a crown: Thank you. Tell them about Conley, won't you? In ten years somebody will need to know the steps."]}],
             "then": "event:dc_co_done"}]
    m.trainer(56, 74, "Backpacker Tully", "l")
    m.trainer(44, 62, "Psychic Vera", "r")
    m.trainer(26, 64, "Scientist Orbit", "u")
    m.trainer(30, 49, "Ace Trainer Lyle", "l", 5)
    m.sign(*m.board(45, 91), "THE COMET ISLAND", "Up the hill: Conley's castle. No fires, please, on the night of the comet.")
    m.sign(*m.board(56, 78), "CONLEY'S WAY", "He walked up here alone, and came down with a hundred friends.")
    m.sign(*m.board(30, 54), "CONLEY'S CASTLE", "Please don't touch the statue. (Somebody has drawn a very small arrow, and the word SORRY.)")
    m.ball(20, 65, "MOON_STONE", "a Moon Stone", "dc_item_comet_1")
    m.ball(64, 86, "REAPER_CLOTH", "a Reaper Cloth", "dc_item_comet_2")
    m.ball(63, 42, "TWISTED_SPOON", "a Twisted Spoon", "dc_item_comet_3")
    m.ball(32, 26, "MAX_ELIXIR", "a Max Elixir", "dc_item_comet_4")
    m.hide(24, 42, "STARDUST")
    m.hide(66, 54, "STAR_PIECE")
    m.hide(17, 80, "BIG_MUSHROOM")
    return m.done(route=True, split=True)


COMET_ISLAND = dict(_comet("COMET_ISLAND_AFTER", True), story_live=True, story_maps=[{"when": ["not:" + CO_DONE], "map": _comet("COMET_ISLAND", False)}])


# ---- Conley's Hall: Black 2's ruins under the sands, in this castle's cold grey (decolore_map_tools/hall_and_den.py)
def _hall(scene, stands):
    """The great hall, with Conley's statue on its face, and with it back on its stone (and the lift to the summit working)."""
    m = Map("CONLEY_HALL", {}, scene=scene)
    for x in range(13, 17):
        if m.rows[27][x] != "c":
            m.rows[27][x] = "e"
            m.m["edge_to"]["%d,27" % x] = [42, 47]
    m.m["exits"]["e"] = "COMET_ISLAND"
    if stands:
        _mouth(m, "back", "f", "COMET_ISLAND", (42, 31))
        m.person(15, 8, _say("Conley's statue", "(Conley stands in his hall again. Somebody has hung his medal round his neck, and dusted his hat.)",
                             "(\"He sat down and talked,\" says the stone.)", _look="unseen", no_tag=True), on=True)
        m.person(11, 9, _say("Gengar", "Gengar: Gengar!", "(It has polished the statue's left boot. Now it's starting on yours.)", _look="mon:94"))
        m.person(20, 8, _say("Banette", "Banette: Bane!", "(It bows, the way somebody must have taught it, a very long time ago.)", _look="mon:354"))
        m.person(22, 11, _say("Dusknoir", "Dusknoir: Dusk... noir.", "(It points to the far door, and then up. The lift goes to the summit.)", _look="mon:477"))
        m.person(17, 14, _say("Words on the floor", "(\"To the one who comes after: the past is a lamp. Carry it.\" There's a small crown carved underneath.)", _look="unseen", no_tag=True))
    else:
        m.rows[2][15] = "c"
        m.person(15, 2, _say("Stone lift", "(A round stone in a doorway, like the floor of a lift. There's a dent in it, the shape of a medal. It doesn't move.)", _look="unseen", no_tag=True), on=True)
        m.person(14, 9, {"text": "Gengar", "action": "EVENT", "_look": "mon:94", "condition": ["dc_co_boo", "not:" + CO_GHOST], "_from_event": "dc_co_ghosts", "event": {
            "lines": ["Gengar: Geng...", "(Three ghosts, side by side. They're not going to let you past.)"]}},
                 _say("Gengar", "Gengar: Gen...", "(It's trying to lift the statue's hand. Its paws go straight through.)", _look="mon:94", condition=[CO_GHOST]))
        m.person(12, 11, _say("Banette", "Banette: Baaane!", "(It has something in its arms. It's a piece of a stone hat.)", _look="mon:354", condition=["dc_co_boo"]))
        m.person(21, 11, _say("Dusknoir", "Dusknoir: ...", "(It's standing guard over the statue. Its one red eye is wet.)", _look="mon:477", condition=["dc_co_boo"]))
        m.person(16, 13, {"text": "Woman with a crown", "action": "EVENT", "_look": CROWN, "condition": [CO_GHOST, "not:" + CO_MEDAL], "event": {"flag": CO_MEDAL, "lines": [
            "Woman with a crown: Please don't be afraid of them. They're not angry. They're sad. It looks nearly the same, from outside.",
            "Woman with a crown: Conley was their friend. When he grew old, he asked them to look after his hall. That was four hundred years ago. They've never had a day off.",
            "Woman with a crown: He wore this the day the Pokemon came down from the hills. Show it to them, and they'll know you're a friend.",
            "(She puts a small round medal in your hand. It's as cold as snow.)",
            "Woman with a crown: I carry the past to the people of the future. It's quite a long way. You look like a good place to stop.",
            "(You look down at the medal. When you look up, there's nobody there.)"]}})
        m.person(18, 11,
                 _say("Fallen statue", "(A stone man in a round hat, lying on the floor. There are fresh footprints all round him, and a sweet wrapper.)", _look="unseen", no_tag=True, condition=["not:" + CO_MEDAL]),
                 {"text": "Fallen statue ", "action": "EVENT", "_look": "unseen", "condition": [CO_MEDAL, "not:" + CO_CALM], "event": {
                     "lines": ["(You hold up Conley's medal. All three ghosts stop. Nobody makes a sound.)", "(Then Gengar touches the medal, very softly. They're not angry now. But the statue's still on the floor, and it weighs as much as a truck.)"],
                     "quiz_flag": CO_CALM, "must_be_right": True, "quiz": [{"q": "How will you put Conley back?", "options": ["Push as hard as you can", "Lift it, all four together", "Call the TV crew"], "right": 1}],
                     "wrong": ["(You push. You pull. You go red in the face. The statue goes nowhere at all.)"],
                     "after": ["(Dusknoir takes the shoulders. Gengar and Banette take a foot each. You take the hat. One... two... THREE!)",
                               "(BOOM. Conley's on his feet again. The three ghosts throw their arms round one another, and then round you. It's freezing. It's lovely.)",
                               "(You hang the medal round the statue's neck. At the back of the hall something goes clunk, and the stone lift lights up.)"]}})
        m.m["scenes"] = [{"trigger": {"zone": [11, 13, 20, 16]}, "condition": ["not:dc_co_boo"], "flag": "dc_co_boo", "cast": [
            {"sheet": "mon:477", "from": [21, 7], "path": [[21, 11]], "fly": True, "face": "l", "stay": True, "look": [16, 13, None, 0, 20, 17], "lines": ["(It's very cold in here. A statue is lying on the floor. And the shadows round it are... moving.)"]},
            {"sheet": "mon:354", "from": [10, 7], "path": [[12, 11]], "fly": True, "face": "r", "stay": True, "cry": 354, "lines": ["Banette: BAAANE!"]},
            {"sheet": "mon:94", "from": [15, 6], "path": [[14, 9]], "face": "d", "stay": True, "cry": 94, "shake": 400, "lines": ["Gengar: GENGAAAAR!", "(They think that YOU did it!)"]}],
            "then": "event:dc_co_ghosts"}]
    m.ball(8, 13, "SPELL_TAG", "a Spell Tag", "dc_item_hall_1")
    m.hide(24, 6, "NUGGET")
    return m.done(route=True, split=True)


CONLEY_HALL = dict(_hall("CONLEY_HALL", True), story_live=True, story_maps=[{"when": ["not:" + CO_CALM], "map": _hall("CONLEY_HALL_FALLEN", False)}])

# ================================================================================= 13. The observatory island (BW138, D7 12-21)
# A boy only wanted to touch Alexa's Gogoat's horns; now it has galloped off with him. It can feel what people feel, and he badly wanted to
# go somewhere: up to the observatory, with a birthday present for his father. But the rope bridge is down.
OB_IN, OB_ASK, OB_TONY, OB_FOON, OB_LOG = "dc_ob_in", "dc_ob_ask", "dc_ob_tony", "dc_ob_foongus", "dc_ob_log"
OB_GIFT, OB_STAR, ALEXA_WON, OB_DONE = "dc_ob_gift", "dc_ob_star", "decolore_alexa", "dc_ob_done"
GOGOAT, TONY, MUM, JENNY, DAD = "mon:673", "sheet:b2_c8.png", "sheet:b2_c53.png", "sheet:b2_c71.png", "sheet:b2_c73.png"
STOPS = [("Pokemon Center", 57, 87), ("The lookout", 66, 47), ("The observatory", 47, 28), ("The pier", 44, 98)]


def _gogoat(m, i, x, y):
    """Gogoat's rides, once it's a friend: from any of its stops to the others."""
    m.person(x, y, {"text": "Gogoat" + " " * i, "action": "EVENT", "_look": GOGOAT, "condition": [OB_DONE], "event": {
        "lines": ["Gogoat: Goooat!", "(You put a hand on its horns. It knows where you want to go. It would like you to say so anyway.)"], "ask": "RIDE WHERE?",
        "cancel": ["(Gogoat goes on eating the scenery.)"],
        "travel_choices": [{"text": n, "to": "OBSERVATORY_ISLAND", "requires": [], "land_floor": [0, a, b]} for k, (n, a, b) in enumerate(STOPS) if k != i]}})


def _observe(scene, log):
    """The observatory island, with the rope bridge down, and with a palm across the river."""
    m = Map("OBSERVATORY_ISLAND", {}, scene=scene)
    _dock(m, 43, 105, "DECOLORE_FERRY")
    for x in (45, 46, 47):   # (the doors stand back between the building's two wings)
        m.rows[25][x] = "."
    m.person(41, 90, _say("Porter", "Porter: The big blue building is the observatory. You can't miss it. You can't get to it, either: the bridge fell down.", _look=STEWARD, condition=["not:" + OB_LOG]),
             _say("Porter", "Porter: A goat cut down a tree and made a bridge? And I only went for a sandwich!", _look=STEWARD, condition=[OB_LOG]))
    _guard(m, 49, 91)
    m.person(50, 87,
             _say("Alexa", "Alexa: When you touch Gogoat's horns, it feels what you feel. So where did that boy want to go? And why so FAST?", _look=ALEXA, condition=[OB_IN, "not:" + OB_TONY]))
    m.person(53, 88,
             _do("Tony's mother", MUM, [OB_IN], OB_ASK, [
                 "Tony's mother: That was my Tony! On a GOAT! Oh, he's only seven. He's never even been on a donkey!",
                 "Officer Jenny: Now, then. What was he wearing?", "Tony's mother: A goat!",
                 "Officer Jenny: ...I'll take the beach. You take the hill, {player_name}. The path splits at the top: left to the river, right to the lookout. The hoof prints went right."]),
             _say("Tony's mother", "Tony's mother: He's been so quiet all week. I thought he was ill. He kept asking me what day it was.", _look=MUM, condition=[OB_ASK, "not:" + OB_GIFT]),
             _say("Tony's mother", "Tony's mother: His father's birthday! And I'D forgotten it. Don't tell anybody.", _look=MUM, condition=[OB_GIFT]))
    m.person(51, 90, _say("Officer Jenny", "Officer Jenny: One boy, one goat, one bridge down. And I was going to have a quiet week.", _look=JENNY, condition=[OB_IN, "not:" + OB_TONY]))
    # ---- the lookout
    m.person(67, 46,
             _say("Tony", "Tony: Go away! I'm not lost! ...Are you a policeman?", _look=TONY, condition=[OB_IN, "not:" + OB_ASK]),
             _do("Tony", TONY, [OB_ASK], OB_TONY, [
                 "Tony: I didn't steal it! I just touched its horns, and it LOOKED at me, and then it was running!",
                 "Tony: Today's my dad's birthday. He works at the observatory, and he can't come home, because the bridge is broken. I made him a present.",
                 "Tony: I came up here to see if there's another way. There isn't. I can see his window, though.",
                 "(Gogoat puts its big warm nose on Tony's head. It looks at you, and then it looks at the river.)",
                 "Tony: It wants to go down there! It's got an idea! Come on!"]))
    m.person(65, 45, _say("Gogoat ", "Gogoat: Goooat.", "(It's standing between Tony and the edge. It's a very good goat.)", _look=GOGOAT, condition=[OB_IN, "not:" + OB_TONY]))
    m.person(70, 48, _say("Telescope", "(You put in no money at all, and it still works. You can see a man in a white coat. He's sitting by himself, next to a very small cake.)", _look="unseen", no_tag=True))
    # ---- the river
    if not log:
        m.person(51, 49, {"text": "Foongus", "action": "EVENT", "_look": "mon:590", "condition": ["dc_ob_pop", "not:" + OB_FOON], "_from_event": "dc_ob_foongus", "event": {
            "lines": ["Foongus: Foon! Foon!", "(They're all pretending to be Poke Balls again. They're not very good at it.)"]}})
        m.person(52, 51, _say("Tony ", "Tony: The bridge was HERE. The storm took it. Oh no, what are those?", _look=TONY, condition=[OB_TONY, "not:" + OB_FOON]),
                 _say("Tony ", "Tony: Look at Gogoat! It's staring at that tall palm. Do you think it's hungry?", _look=TONY, condition=[OB_FOON]))
        m.person(51, 52, _say("Gogoat  ", "Gogoat: Goooat!", "(It paws the ground. It has seen the Foongus.)", _look=GOGOAT, condition=[OB_TONY, "not:" + OB_FOON]),
                 {"text": "Gogoat by the river", "action": "EVENT", "_look": GOGOAT, "condition": [OB_FOON, "not:" + OB_LOG], "event": {"flag": OB_LOG, "cry": 673, "shake": 900, "lines": [
                     "(You touch its horns. You both look at the river. You both look at the tall palm on the bank. And you both have the same idea.)",
                     "Gogoat: GOOOOAAAT!", "(Vine Whip! Swish... crack... creeeak...)", "(CRASH! The palm falls right across the water, from bank to bank. It's the best bridge you've ever seen.)",
                     "Tony: YES! Dad! DAD! We're COMING!"]}})
    else:
        m.person(50, 53, _say("Bridge builder", "I've come to mend the bridge. But I've walked over that log twice now, and I think it's better than mine.", _look="sheet:b2_c68.png"))
    # ---- up at the observatory
    m.person(49, 29, {"text": "Alexa", "action": "EVENT", "_look": ALEXA, "condition": [OB_STAR, "not:" + ALEXA_WON], "_from_event": "decolore_alexa", "event": {"lines": [
        "Alexa: There you are! I ran over that log in these shoes. I got the whole birthday on film.",
        "Alexa: You know, I've filmed all your battles, from Honey Island to the comet. I've never been IN one.",
        "Alexa: Gogoat's in the mood, and so am I. What do you say? No cameras. Well, one camera."]}},
             _do("Alexa ", ALEXA, [ALEXA_WON], OB_DONE, [
                 "Alexa: So THAT'S what it feels like! No wonder she kept on losing that smile.",
                 "Alexa: I rang Lumiose. My story's out. Nobody at that laboratory will say a word, and she's back on the evening news, as if she'd never been away.",
                 "Alexa: But somebody's reading. I've had one letter. It says, \"Keep looking.\" It isn't signed.",
                 "Alexa: Anyway! Gogoat has taken a shine to you. As long as you're on this island, it'll carry you wherever you like. Just touch its horns.",
                 "Alexa: And there's a message from Iris. A picnic, on the next island. She says to bring cake. She's underlined it."],
                 gift_item={"MIRACLE_SEED": 1, "SITRUS_BERRY": 5, "RARE_CANDY": 3}, heal=True),
             _say("Alexa ", "Alexa: The next island's just over there. Iris and Cilan are waiting, with a picnic. Be quick: that Emolga of hers eats like a Snorlax.", _look=ALEXA, condition=[OB_DONE]))
    m.person(43, 29, _say("Gogoat with a hat", "Gogoat: Goooat.", "(Somebody has put a paper party hat on it.)", _look=GOGOAT, condition=[OB_LOG, "not:" + OB_DONE]))
    for i, (x, y) in enumerate(((55, 88), (64, 47), (42, 28), (46, 97))):
        _gogoat(m, i, x, y)
    m.m["scenes"] = [
        {"trigger": {"zone": [36, 84, 52, 90]}, "condition": ["not:" + OB_IN], "flag": OB_IN, "cast": [
            {"sheet": ALEXA[6:], "from": [51, 86], "path": [[50, 87]], "face": "l", "stay": True, "look": [49, 89, None, 0, 30, 19], "lines": [
                "Alexa: And this is the famous little Pokemon Center with the... {player_name}! Perfect. Hold Gogoat for me, will you? It gets bored when I film."]},
            {"sheet": GOGOAT, "from": [49, 85], "path": [[47, 86]], "face": "l", "stay": True, "cry": 673, "lines": ["Gogoat: Goooat."]},
            {"sheet": TONY[6:], "from": [40, 82], "path": [[46, 86]], "face": "r", "lines": ["Boy: Whoa! Is that a real Gogoat? Can I touch its horns? Just once?"]},
            {"as": 1, "path": [[47, 81], [52, 76]], "face": "r", "shake": 250, "cry": 673, "lines": [
                "Gogoat: GOOOAT!", "(Its eyes go wide. It scoops the boy up on to its back, and away it goes, up the hill!)", "Boy: WAAAAAAH!", "Alexa: Gogoat! Come BACK! ...It's never done that before!"]}]}]
    if not log:
        m.m["scenes"] += [{"trigger": {"zone": [50, 47, 56, 54]}, "condition": [OB_TONY, "not:" + OB_FOON], "flag": "dc_ob_pop", "cast": [
            {"sheet": "mon:590", "from": [51, 47], "path": [[51, 49]], "face": "r", "stay": True, "cry": 590, "look": [48, 54, None, 0, 28, 18], "lines": ["(The rope bridge is gone. There are only two posts, and a lot of cold water. And... four Poke Balls, in the grass?)"]},
            {"sheet": "mon:591", "from": [50, 54], "path": [[52, 53]], "face": "u", "stay": True, "cry": 591, "shake": 250, "lines": ["Foongus: FOOON!", "(They weren't Poke Balls.)", "Tony: They've got SPORES! Hold your breath!"]}],
            "then": "event:dc_ob_foongus"}]
    m.trainer(38, 80, "School Kid Vega", "u")
    m.trainer(54, 66, "Ranger Fern", "d")
    m.trainer(30, 47, "Psychic Luna", "r")
    m.trainer(33, 32, "Scientist Orion", "r")
    m.sign(*m.board(47, 90), "THE OBSERVATORY ISLAND", "Please keep your lamps low. The stars are shy.")
    m.sign(*m.board(53, 69), "TWO WAYS", "Left: the river, and the observatory. Right: the lookout.")
    m.sign(*m.board(59, 57), "THE LOOKOUT", "On a clear day you can see tomorrow.")
    m.sign(*m.board(51, 53), "ROPE BRIDGE", "One at a time. (There's a second sign: \"None at a time. Sorry.\")")
    m.sign(*m.board(40, 33), "DECOLORE OBSERVATORY", "Open from sunset. Ring twice, and wake us.")
    m.ball(16, 62, "SUN_STONE", "a Sun Stone", "dc_item_observe_1")
    m.ball(72, 74, "WIDE_LENS", "a Wide Lens", "dc_item_observe_2")
    m.ball(58, 39, "PP_UP", "a PP Up", "dc_item_observe_3")
    m.ball(20, 46, "BIG_ROOT", "a Big Root", "dc_item_observe_4")
    m.hide(62, 24, "COMET_SHARD")
    m.hide(33, 57, "BALM_MUSHROOM")
    m.hide(34, 85, "STARDUST")
    m.door("center", "center", "center", _room("unova", "HUMILAU_CITY", "center", [
        (10, 11, _say("Audino", "Audino: Audiii!", "(It's holding a sign: WELCOME BACK, TONY. It has spelled Tony with a U.)", _look="mon:531")),
        (4, 15, _say("Astronomer on a break", "I've found nine new stars this year. They won't let me call them all Derek.", _look="sheet:b2_c74.png")),
        (10, 12, _say("Hiker", "I tried to jump the river. I got a third of the way. It's the easiest third.", _look="sheet:b2_c59.png"))]))
    m.door("cottage", "house", "cottage", _room("kalos", "COUMARINE_CITY", "house_song", [
        (7, 6, _say("Star painter", "I paint the sky every night. It never sits still.", _look="sheet:b2_c29.png"))]))
    m.door("cabin", "house", "cabin", _room("kalos", "ANISTAR_CITY", "house_lonely", [
        (7, 5, _say("Tony's drawing", "(It's a drawing of a man looking through a long tube, and a boy holding his hand. Over them is a bird, made of stars.)", _look="unseen", no_tag=True))], title="Tony's House"))
    m.door("observatory", "house", "observatory", _room("alola", "MOUNT_HOKULANI", "observatory", [
        (9, 5, [
            _say("Tony's father", "Tony's father: Welcome to the observatory! I'm... rather glad to see somebody. It's been eleven days.", _look=DAD, condition=["not:" + OB_LOG]),
            _do("Tony's father", DAD, [OB_LOG], OB_GIFT, [
                "Tony: DAD! Happy birthday!", "Tony's father: Tony? How did you... Is that a log? Is that a GOAT?",
                "(Tony takes something out of his shirt. It's a bit squashed. It's a drawing of a man, a boy and a bird made of stars.)",
                "Tony's father: That's the Braviary! You remembered! I showed you those stars when you were three.",
                "Tony: You said it was OUR one. You said that when you're up here, and I'm down there, we can both look at it.",
                "(Nobody says anything for a while. Somebody in the room blows their nose. It might be you.)",
                "Tony's father: Would you like to see it properly? The big telescope's yours. See if you can find the bird!"]),
            _say("Tony's father", "Tony's father: The Braviary has two wide wings and a crest on its head. Look through the big telescope!", _look=DAD, condition=[OB_GIFT, "not:" + OB_STAR]),
            _say("Tony's father", "Tony's father: Tony's staying the night. We're going to find him a star of his own. A big one. He won't let me call it Derek.", _look=DAD, condition=[OB_STAR])]),
        (12, 6, _say("Tony", "Tony: He LIKED it! He's going to put it on the wall, next to the moon!", _look=TONY, condition=[OB_GIFT])),
        (11, 3, [
            _say("Big telescope", "(It's as long as a bus. There's a note on it: \"Ask first! D.\")", _look="unseen", no_tag=True, condition=["not:" + OB_GIFT]),
            {"text": "Big telescope ", "action": "EVENT", "_look": "unseen", "condition": [OB_GIFT, "not:" + OB_STAR], "event": {
                "lines": ["(Click, click, whirr. The roof slides open. There are more stars than you knew there were.)", "(Some of them are joined up with thin lines, like the pictures in a colouring book.)"],
                "quiz_flag": OB_STAR, "must_be_right": True, "quiz": [
                    {"q": "Which one is the Braviary?", "options": ["Seven stars in a long crooked row", "Two wide wings and a crest", "Four stars in a square"], "right": 1}],
                "wrong": ["Tony: No, no, that one's a frying pan! Look for the wings!"],
                "after": ["(There! Two wide wings, and a crest on its head. It's flying straight up, towards the top of the sky.)", "Tony: Hello, bird.",
                          "Tony's father: The brightest star's its eye. Sailors used to steer by it. They said that the Braviary always knows the way home."]}},
            _say("Big telescope", "(The Braviary has moved a little. It's halfway over the sea by now.)", _look="unseen", no_tag=True, condition=[OB_STAR])])],
        title="Observatory", keep=False, shut=[(11, 1)]))
    return m.done(route=True, split=True)


OBSERVATORY_ISLAND = dict(_observe("OBSERVATORY_ISLAND_LOG", True), story_live=True, story_maps=[{"when": ["not:" + OB_LOG], "map": _observe("OBSERVATORY_ISLAND", False)}])

# ================================================================================= 14. The Exploud island (BW139, D7 12-21)
# A picnic with no cakes left: Iris blames Emolga, and Emolga storms off to be somebody else's star. It joins the last of the crew, who are
# packing up in a tunnel, right next to something very large that's trying to sleep.
EX_IN, EX_CLUE, EX_STAR, EX_CREW, EX_RUN, EX_DONE = "dc_ex_in", "dc_ex_clue", "dc_ex_star", "dc_ex_crew", "dc_ex_run", "dc_ex_done"
EMOLGA = "mon:587"

_ex = Map("EXPLOUD_ISLAND", {})
_dock(_ex, 39, 85, "DECOLORE_FERRY")
_mouth(_ex, "mouth", "e", "EXPLOUD_DEN", (48, 57))
_mouth(_ex, "cove", "f", "EXPLOUD_DEN", (45, 13))
_ex.person(38, 71, _say("Porter", "Porter: Shhh! There's something asleep in the mountain. We tie up the boat with two knots here, in case it snores.", _look=STEWARD))
_guard(_ex, 43, 72)
_ex.person(36, 63,
           _say("Iris", "Iris: Twelve cakes! There were TWELVE! It's always Emolga. It winks at you, and then your lunch is gone!", _look=IRIS, condition=[EX_IN, "not:" + EX_CLUE]),
           _say("Iris", "Iris: It wasn't Emolga. And I shouted at it, in front of everybody. ...I can't go. It won't want to see me. Would you look for it, {player_name}? Please?", _look=IRIS, condition=[EX_CLUE, "not:" + EX_RUN]))
_ex.person(33, 62,
           _say("Cilan", "Cilan: A mystery, with a hint of custard! Look closely at the basket. The truth always leaves crumbs.", _look=CILAN, condition=[EX_IN, "not:" + EX_CLUE]),
           {"text": "Cilan ", "action": "EVENT", "_look": CILAN, "condition": [EX_CLUE, "not:" + EX_RUN], "event": {"lines": [
               "Cilan: Emolga flew off towards the cave. Sit down first! There's still soup. ...There. Everybody feels better after soup."], "heal": True}})
_ex.person(35, 65,
           _say("Picnic basket", "(A big basket, a blanket, and four plates. It smells wonderful.)", _look="unseen", no_tag=True, condition=["not:" + EX_IN]),
           {"text": "Picnic basket ", "action": "EVENT", "_look": "unseen", "condition": [EX_IN, "not:" + EX_CLUE], "event": {
               "lines": ["(The basket's empty. There are crumbs, going up the nearest tree. And something else: long, thin threads, as yellow as butter. They're sticky, and they go bzzt when you touch them.)"],
               "quiz_flag": EX_CLUE, "must_be_right": True, "quiz": [{"q": "Who took the cakes?", "options": ["Emolga: it was so cross", "Cilan: he baked them", "A Galvantula: look at the threads"], "right": 2}],
               "wrong": ["Cilan: Hmm. And did they leave sticky yellow threads? I don't believe that I've ever done that."],
               "after": ["(You look up. High in the tree hangs a fat yellow web, with twelve little cakes in it. Next to them sits a very round, very happy Galvantula.)",
                         "Cilan: Aha! The secret ingredient!", "Iris: But then... Emolga didn't do it. It TOLD me it didn't do it. And I didn't listen."]}},
           _say("Picnic basket", "(Somebody has put a new cake in it, with a note: \"For Emolga. ONLY for Emolga. I mean it. Iris.\")", _look="unseen", no_tag=True, condition=[EX_CLUE]))
_ex.person(31, 60, _say("Galvantula", "Galvantula: Bzzzt... urp.", "(It has come down for a drink of water. It has custard on every one of its eyes.)", _look="mon:596", condition=[EX_CLUE]))
_ex.person(44, 43, _say("Exploud's door mat", "(Somebody has laid flat stones in front of the cave, and swept them. There's a sign with a picture of a finger on a pair of lips.)", _look="unseen", no_tag=True))
_ex.person(38, 42, _say("Camera operator", "Camera operator: We found a new star! It does its own stunts. It's got a contract, sunglasses and everything.", "Camera operator: Between you and me, we're out of money. The boss has gone home to Kalos. We're only here to pack.",
                        _look=CAMERA, condition=[EX_STAR, "not:" + EX_RUN]))
_ex.person(66, 27, _say("Leaky boat", "(They've left one of their boats behind. There's a hole in it, and a sticker: PROPERTY OF THE... The rest has been scratched off.)", _look="unseen", no_tag=True))
_ex.person(63, 30,
           _say("Iris ", "Iris: We're even now, Emolga and I. It ate my hat.", "Iris: Oh! Cilan's had a letter. His brothers are on Paladin Island, and something's wrong. We're taking the next boat. You're coming too, aren't you?", _look=IRIS, condition=[EX_DONE]))
_ex.person(61, 31, _say("Emolga", "Emolga: Emol!", "(It's still wearing the sunglasses.)", _look=EMOLGA, condition=[EX_DONE]))
_ex.person(65, 31, _say("Cilan  ", "Cilan: A letter from home. It says \"Come at once,\" and it has no recipe in it at all. That isn't like Chili and Cress.", _look=CILAN, condition=[EX_DONE]))
_ex.m["scenes"] = [
    {"trigger": {"zone": [33, 60, 46, 70]}, "condition": ["not:" + EX_IN], "flag": EX_IN, "cast": [
        {"sheet": IRIS[6:], "from": [35, 63], "path": [[36, 63]], "face": "l", "stay": True, "look": [36, 67, None, 0, 28, 18], "lines": [
            "Iris: Where are my CAKES?"]},
        {"sheet": EMOLGA, "from": [34, 61], "path": [[34, 63]], "fly": True, "face": "r", "stay": True, "cry": 587, "lines": ["Emolga: Emo? Emol! Emol-ga!"]},
        {"sheet": CILAN[6:], "from": [33, 61], "path": [[33, 62]], "face": "r", "stay": True, "lines": [
            "Cilan: Now, now. Let's have a calm, sensible, well-seasoned chat about this.",
            "Iris: It's got crumbs on its chin! You ate them ALL, you greedy little... You're the worst Emolga in the whole WORLD!", "(It goes very quiet.)"]},
        {"as": 1, "path": [[34, 57], [40, 50]], "face": "u", "cry": 587, "lines": [
            "(Emolga looks at Iris. Its ears go down. It turns round and flies away up the hill, without looking back.)",
            "Iris: Fine! GO, then! See if I... Oh, hello, {player_name}. Sorry. It's not a very nice picnic."]}]},
    {"trigger": {"zone": [32, 39, 48, 45]}, "condition": [EX_CLUE, "not:" + EX_STAR], "flag": EX_STAR, "cast": [
        {"sheet": CREW[6:], "from": [44, 41], "path": [[41, 39]], "face": "l", "stay": True, "look": [41, 43, None, 0, 28, 18], "lines": [
            "Assistant: Careful with those crates! And make way for our new STAR!"]},
        {"sheet": EMOLGA, "from": [43, 40], "path": [[40, 40]], "fly": True, "face": "d", "stay": True, "cry": 587, "lines": [
            "(It's Emolga, in a very small pair of sunglasses. It sees you. It lifts its nose in the air, and signs a leaf.)",
            "Assistant: No autographs! It's with US now. It said so. Well, it said \"Emol,\" and I said, \"Sign here.\"",
            "(Emolga takes one quick look back down the hill, towards the picnic. Then it follows them into the cave.)"]}]},
    {"trigger": {"zone": [58, 25, 76, 36]}, "condition": [EX_RUN, "not:" + EX_DONE], "flag": "dc_ex_cove", "cast": [
        {"sheet": CREW[6:], "from": [70, 27], "path": [[77, 30]], "face": "r", "look": [69, 33, None, 0, 34, 20], "lines": [
            "Assistant: Row! ROW! Never mind the boxes!", "Camera operator: I QUIT! I'm going to film WEDDINGS!", "(A small boat goes off over the sea, very fast, in a rather wiggly line. That's the last of the Holo Caster News crew.)"]},
        {"sheet": IRIS[6:], "from": [60, 34], "path": [[63, 30]], "face": "r", "stay": True, "lines": [
            "Iris: Emolga! There you are! I ran all the way round the beach!",
            "Iris: You didn't do it. You said so, and I didn't listen. I shouted at you, and I was wrong. I'm really, really sorry."]},
        {"sheet": EMOLGA, "from": [66, 26], "path": [[64, 28]], "fly": True, "face": "l", "stay": True, "cry": 587, "lines": [
            "(Emolga folds its arms. It looks at the sea. It looks at Iris. It looks at the cake in her hand.)"]},
        {"as": 2, "path": [[63, 29]], "face": "d", "cry": 587, "shake": 200, "lines": [
            "Emolga: EMOLGA!", "(It zaps her. Just a little one. Iris's hair stands straight up. Then it sits down on top of it, and eats the cake.)", "Iris: Ow! ...That's fair."]},
        {"sheet": CILAN[6:], "from": [60, 36], "path": [[65, 31]], "face": "l", "stay": True, "lines": [
            "Cilan: A sharp beginning, and such a sweet finish! What a perfect pairing."]}],
     "then": "event:dc_ex_done"}]
_ex.trainer(58, 59, "Guitarist Riff", "l")
_ex.trainer(26, 57, "Picnicker Tansy", "d")
_ex.trainer(27, 42, "Ranger Moss", "r")
_ex.trainer(52, 61, "Lass Cadence", "u")
_ex.sign(*_ex.board(43, 69), "THE EXPLOUD ISLAND", "Quiet, please! (It's written very, very small.)")
_ex.sign(*_ex.board(27, 52), "TO THE CAVE", "Tiptoe from here.")
_ex.sign(*_ex.board(44, 41), "EXPLOUD'S DEN", "No drums. No trumpets. No sneezing.")
_ex.ball(18, 64, "THUNDER_STONE", "a Thunder Stone", "dc_item_exploud_1")
_ex.ball(65, 62, "LIECHI_BERRY", "a Liechi Berry", "dc_item_exploud_2")
_ex.ball(18, 38, "MAX_REVIVE", "a Max Revive", "dc_item_exploud_3")
_ex.ball(70, 22, "BIG_PEARL", "a Big Pearl", "dc_item_exploud_4")
_ex.hide(50, 52, "HONEY")
_ex.hide(31, 68, "TINY_MUSHROOM")
_ex.hide(74, 40, "PEARL_STRING")
EXPLOUD_ISLAND = _ex.done(route=True, split=True)

# ---- the Exploud's den: Diglett's Tunnel seen in a mirror (decolore_map_tools/hall_and_den.py)
_xd = Map("EXPLOUD_DEN", {})
for _x in range(46, 53):
    if _xd.rows[60][_x] != "c":
        _xd.rows[60][_x] = "e"
        _xd.m["edge_to"]["%d,60" % _x] = [41, 40]
    for _y in range(61, 66):
        _xd.rows[_y][_x] = "c"
for _x in range(42, 49):
    if _xd.rows[10][_x] != "c":
        _xd.rows[10][_x] = "f"
        _xd.m["edge_to"]["%d,10" % _x] = [65, 27]
    for _y in range(0, 10):
        _xd.rows[_y][_x] = "c"
_xd.m["exits"].update(e="EXPLOUD_ISLAND", f="EXPLOUD_ISLAND")
_xd.person(57, 45, {"text": "Show assistant", "action": "EVENT", "_look": CREW, "condition": ["dc_ex_camp", "not:" + EX_CREW], "_from_event": "dc_ex_crew", "event": {"lines": [
    "Assistant: Shhh! And I mean that as a threat!"]}},
           _say("Crates", "(They've dropped everything. Lamps, cables, forty pairs of sunglasses.)", _look="unseen", no_tag=True, condition=[EX_RUN]))
_xd.person(55, 44, _say("Emolga", "Emolga: Emol!", "(It turns its back on you. Then it peeks over its shoulder, to see if you're still there.)", _look=EMOLGA, condition=["dc_ex_camp", "not:" + EX_RUN]))
_xd.person(47, 44, _say("Something large", "(It's round, and warm, and purple, and as big as a bus. It goes in, and out, and in, and out. There's a sort of whistle at the end. ...You take a step back, very quietly.)", _look="mon:295", condition=["not:" + EX_RUN]))
_xd.person(45, 20, _say("Exploud", "Exploud: ...zzzZZZZZ...", "(It has gone back to sleep, across half the tunnel. There's just room to creep round.)", _look="mon:295", condition=[EX_RUN]))
_xd.person(72, 50, _say("Whismur", "Whismur: Whis...", "(You can hardly hear it. It says that it would like you to whisper too.)", _look="mon:293"))
_xd.m["scenes"] = [
    {"trigger": {"zone": [44, 41, 60, 52]}, "condition": [EX_STAR, "not:dc_ex_camp"], "flag": "dc_ex_camp", "cast": [
        {"sheet": CREW[6:], "from": [59, 45], "path": [[57, 45]], "face": "l", "stay": True, "look": [54, 49, None, 0, 24, 17], "lines": [
            "Assistant: Quietly, quietly. That's the last crate. Then it's home, and a bath, and a nice job in a post office."]},
        {"sheet": EMOLGA, "from": [58, 43], "path": [[55, 44]], "fly": True, "face": "l", "stay": True, "cry": 587, "lines": [
            "(Emolga sees you, and jumps. For a moment it looks very glad. Then it remembers that it isn't.)",
            "Assistant: YOU! Oh, not again! Everywhere we go! We're not even doing anything bad today! We're PACKING!",
            "Assistant: ...Shhh! Keep your voice down. Don't you know what sleeps in here? Let's do this QUIETLY."]}],
     "then": "event:dc_ex_crew"},
    {"trigger": {"zone": [44, 41, 60, 52]}, "condition": [EX_CREW, "not:" + EX_RUN], "flag": EX_RUN, "cast": [
        {"sheet": CREW[6:], "from": [57, 45], "path": [[57, 45]], "face": "l", "stay": True, "look": [54, 49, None, 0, 24, 17], "lines": [
            "Assistant: THAT'S IT! I'VE HAD ENOUGH! I HATE THIS JOB!", "(...enough... job... job... says the cave.)", "Assistant: Oh dear."]},
        {"sheet": "mon:295", "from": [47, 44], "path": [[50, 45]], "face": "r", "stay": True, "cry": 295, "shake": 1400, "look": [51, 49, None, 0, 24, 17], "lines": [
            "Exploud: EXPLOOOOOOOUUUUUD!"]},
        {"as": 0, "path": [[54, 43], [49, 42]], "face": "l", "lines": ["Assistant: RUN! The back way! To the boat!"]},
        {"as": 1, "path": [[48, 43]], "face": "l", "shake": 600, "lines": ["(Exploud goes after them, shaking the whole tunnel. Boom. Boom. Boom.)"]},
        {"sheet": EMOLGA, "from": [55, 44], "path": [[53, 45]], "fly": True, "face": "l", "stay": True, "cry": 587, "lines": [
            "(Emolga takes off its sunglasses. It looks at the crates, and the dark, and at you.)", "Emolga: Emol...",
            "(You tell it about the web, and the twelve little cakes. Its ears come up, one at a time. Then it's off, down the tunnel towards the daylight. The back way!)"]}]}]
_xd.trainer(41, 50, "Hiker Echo", "r")
_xd.trainer(68, 44, "Worker Clem", "l")
_xd.trainer(42, 28, "Black Belt Hush", "d")
_xd.ball(55, 49, "HARD_STONE", "a Hard Stone", "dc_item_den_1")
_xd.ball(88, 48, "MAX_ETHER", "a Max Ether", "dc_item_den_2")
_xd.ball(82, 22, "EXPERT_BELT", "an Expert Belt", "dc_item_den_3")
_xd.hide(78, 48, "NUGGET")
_xd.hide(46, 26, "STARDUST")
EXPLOUD_DEN = _xd.done(route=True, split=True)

# ================================================================================= 15. Paladin Island and its fields (BW140, D7 12-21)
# Morana, from Sinnoh, has come to take the Striaton Gym away from Cilan and his brothers. A lighthouse, a battle in the snow, and an old
# Pansage who knows what kindness is worth. Then the Paladin Tournament: four friends from Unova, one after another. The voyage's end.
PA_IN, MORANA_WON, PA_LIGHT, PA_SIGN = "dc_pa_in", "decolore_morana", "dc_pa_light", "dc_pa_sign"
PA_R1, PA_R2, PA_R3, PA_WON, PA_DONE = "dc_pa_r1", "dc_pa_r2", "dc_pa_r3", "paladin_tournament_won", "dc_pa_done"
CUP, CUP_1, CUP_2, CUP_3, CUP_4 = "dc_cup", "dc_cup_1", "dc_cup_2", "dc_cup_3", "dc_cup_4"   # (the tournament played again: all five put away with the prize)
CHILI, CRESS, MORANA = "sheet:b2_c179.png", "sheet:b2_c178.png", "sheet:b2_c31.png"
LENORA, BURGH, ELESA, ALDER = "sheet:b2_c86.png", "sheet:b2_c225.png", "sheet:w1_c88.png", "sheet:b2_c97.png"


def _round(m, x, y, name, look, before, flag, words, after, cup, back):
    """A leader in the ring: their round once it's their turn, a word from the side when it's over. cup: (the flag before, this round's)
    when the tournament is played again; back: their words that time (D8 12-21, Jordan: "We need to also make the tournament replayable")."""
    again = [_say(name, back[0], _look=look, condition=[CUP, "not:" + cup[0]]),
             {"text": name, "action": "EVENT", "_look": look, "condition": [cup[0], "not:" + cup[1]], "_from_event": cup[1], "event": {"lines": back[1:]}}]
    waits = [_say(name, after[0], _look=look, condition=[PA_SIGN, "not:" + before])] if after[0] else []
    m.person(x, y, *waits, {"text": name, "action": "EVENT", "_look": look, "condition": [before, "not:" + flag], "_from_event": flag, "event": {"lines": words}},
             _say(name + " ", after[1], _look=look, condition=[flag, "not:" + CUP]), _say(name + " ", after[1], _look=look, condition=[cup[1]]), *again)


_pa = Map("PALADIN_ISLAND", {"PALADIN_FIELDS": "^w"})
_dock(_pa, 45, 98, "DECOLORE_FERRY")
_pa.person(43, 82, _say("Porter", "Porter: Paladin Island, the last of the Decolores! There's a tournament at the end of every voyage. The captain never misses it.", _look=STEWARD, condition=["not:" + PA_DONE]),
           _say("Porter", "Porter: Congratulations, Champion! The Queen sails wherever you like, whenever you like. I'll carry your trophy.", _look=STEWARD, condition=[PA_DONE]))
_guard(_pa, 51, 83)
_pa.person(48, 81,
           _say("Alexa", "Alexa: Two brothers and a letter! Go on up to the lighthouse, on the left. I'll bring the camera.", _look=ALEXA, condition=[PA_IN, "not:" + PA_LIGHT]),
           _say("Alexa", "Alexa: The ring's just up the path. Four leaders, one after another! I'm taking off my shoes and shouting for you.", _look=ALEXA, condition=[PA_LIGHT, "not:" + PA_WON]),
           {"text": "Alexa", "action": "EVENT", "_look": ALEXA, "condition": [PA_DONE, "not:" + KS_ASK], "event": {"flag": KS_ASK, "lines": [
               "Alexa: Before you go, {player_name}... that red and black stone from the captain's chest. May I tell you what it is?",
               "Alexa: In Kalos we call it a Mega Stone. Give it to a Houndoom, and in battle it can become something new. But only with a Key Stone.",
               "Alexa: A Mega Stone at the bottom of a chest, and no Key Stone? Nobody hides half of a thing. The captain left the other half somewhere.",
               "Alexa: I've read his log in my pictures twenty times. The last page is a bit thick. Shall we go and look? The boat keeper on Frond will take us!",
               "(The Decolore Queen sails back to Frond Island, and the little boat spins through the whirlpool once more.)"],
               "travel": "DESERTED_ISLAND", "land_floor": [0, 45, 90]}},
           _say("Alexa", "Alexa: I'll see you in Kalos one day, {player_name}. Look me up at the Lumiose Press! And if a man ever tells you that he wants to make the world more beautiful... ask him who for.", _look=ALEXA, condition=[KS_ASK]))
# ---- the lighthouse
_pa.person(23, 58, {"text": "Morana", "action": "EVENT", "_look": MORANA, "condition": ["dc_pa_meet", "not:" + MORANA_WON], "_from_event": "decolore_morana", "event": {"lines": [
    "Morana: You again? I don't give up either. That's the only thing I like about you."]}})
_pa.person(29, 41, _say("Morana ", "Morana: I thought that being strong was the same as being cold. Abomasnow never told me. It just waited for me to notice.",
                        "Morana: I'm going home, to build a Gym of my own. In the snow. It'll have a very large fireplace.", _look=MORANA, condition=[PA_LIGHT]))
_pa.person(31, 42, _say("Abomasnow", "Abomasnow: Bomaaa.", "(It has a small green leaf tucked behind its ear.)", _look="mon:460", condition=[PA_LIGHT]))
_pa.person(24, 41,
           _say("Chili", "Chili: She's taken the lighthouse for her \"office\"! I'd melt her, if Cilan would let me!", _look=CHILI, condition=[PA_IN, "not:" + PA_LIGHT]),
           _say("Chili", "Chili: Did you SEE that Solar Beam? I cried! I'm on FIRE and I cried!", _look=CHILI, condition=[PA_LIGHT]))
_pa.person(22, 42,
           _say("Cress", "Cress: Three brothers, one Gym. We should never have told anybody that we were bored.", _look=CRESS, condition=[PA_IN, "not:" + PA_LIGHT]),
           _say("Cress", "Cress: We've written to the Striaton children. They only want to know one thing: is there still going to be lunch?", _look=CRESS, condition=[PA_LIGHT]))
_pa.person(26, 43, _say("Cilan", "Cilan: The Gym stays open! And from now on we'll take turns: a month of battles, and a month to see the world.", _look=CILAN, condition=[PA_LIGHT]))
_pa.person(27, 43, _say("Pansage", "Pansage: Saaage!", "(Some of its leaves are missing. It keeps looking over at Abomasnow, and grinning.)", _look="mon:511", condition=[PA_LIGHT]))
_pa.person(62, 60, _say("Iris", "Iris: I'm sitting at the front! Emolga's sitting on me! Hit them with everything you've got!", _look=IRIS, condition=[PA_LIGHT, "not:" + PA_DONE]),
           _say("Iris", "Iris: One day I'm going to be a Dragon Master. And then I'll battle you in a ring just like this one, and I'll WIN. You'll see!", _look=IRIS, condition=[PA_DONE]))
# ---- the Paladin Tournament, on the paved court
_pa.person(46, 65,
           {"text": "Tournament host", "action": "EVENT", "_look": HOST, "condition": [CUP_4], "event": {
               "gift_item": {"RARE_CANDY": 3, "PP_UP": 1}, "clear": [CUP, CUP_1, CUP_2, CUP_3, CUP_4], "lines": [
                   "Host: STILL the champion! {player_name}! There's no room left on the cup. We'll have to start on the handles!",
                   "Host: Here's your prize. Come back whenever you like. We'll be here, and so will they. They don't like losing!"]}},
           _say("Tournament host", "Host: Round one: Lenora! She's brought a notebook this time!", _look=HOST, condition=[CUP, "not:" + CUP_1]),
           _say("Tournament host", "Host: Round two: Burgh! Mind the easel!", _look=HOST, condition=[CUP_1, "not:" + CUP_2]),
           _say("Tournament host", "Host: Round three: Elesa! We've had to buy more light bulbs!", _look=HOST, condition=[CUP_2, "not:" + CUP_3]),
           _say("Tournament host", "Host: The final, once more! ALDER!", _look=HOST, condition=[CUP_3, "not:" + CUP_4]),
           {"text": "Tournament host", "action": "EVENT", "_look": HOST, "condition": [PA_DONE, "not:" + CUP], "event": {
               "lines": ["Host: Welcome back, Champion! The Paladin Tournament is open again, and our four guests have been practising!"],
               "quiz_flag": CUP, "must_be_right": True, "quiz": [{"q": "Will you defend your cup?", "options": ["Yes, sign me up!", "Not just now"], "right": 0}],
               "wrong": ["Host: Quite right. Have a hot dog first. The ring's not going anywhere!"], "cancel": ["Host: Quite right. Have a hot dog first. The ring's not going anywhere!"],
               "after": ["Host: LADIES and GENTLEMEN! The champion is BACK! Four rounds, and our nurse is standing by. Round one: LENORA!"]}},
           _say("Tournament host", "Host: Welcome to the Paladin Tournament! We begin when all our guests are here. I'm told there's some trouble up at the lighthouse. Snow! On a beach!", _look=HOST, condition=["not:" + PA_LIGHT]),
           _do("Tournament host", HOST, [PA_LIGHT], PA_SIGN, [
               "Host: LADIES and GENTLEMEN! Swanna and Spheal! The snow has stopped, the sun's out, and it's time for the PALADIN TOURNAMENT!",
               "Host: Four of Unova's finest have sailed in to take part. And our challenger is... what's your name? {player_name}!",
               "Host: Four rounds, no running, and the last one standing wins the cup! Our nurse will look after your team between rounds. Round one: LENORA!"]),
           _say("Tournament host", "Host: Round one: Lenora, Nacrene's great museum keeper! She's read all about you!", _look=HOST, condition=[PA_SIGN, "not:" + PA_R1]),
           _say("Tournament host", "Host: Round two: Burgh! He's painted a picture of himself winning. It isn't dry yet!", _look=HOST, condition=[PA_R1, "not:" + PA_R2]),
           _say("Tournament host", "Host: Round three: the dazzling Elesa! Sunglasses on, everybody!", _look=HOST, condition=[PA_R2, "not:" + PA_R3]),
           _say("Tournament host", "Host: The FINAL! It's Alder! He's stopped waving to people! He's gone all serious!", _look=HOST, condition=[PA_R3, "not:" + PA_WON]),
           _say("Tournament host", "Host: The winner of the Paladin Tournament! I've lost my voice. It was worth it.", _look=HOST, condition=[PA_WON, "not:" + PA_DONE]))
_pa.person(41, 64, {"text": "Tournament nurse", "action": "EVENT", "_look": "sheet:b2_c78.png", "event": {"lines": ["Nurse: Let me see your team! ...Good as new. Now go and drink some water. That's for YOU, not for them."], "heal": True}})
_round(_pa, 46, 55, "Lenora", LENORA, PA_SIGN, PA_R1, ["Lenora: So here you are! I've got a whole shelf about you, back in Nacrene.", "Lenora: Round one! Let's research how strong you are!"],
       ["", "Lenora: I'll need a bigger shelf. Go on, honey. Win it!"],
       (CUP, CUP_1), ["Lenora: Round one, and it's you and me again!", "Lenora: You're back! I've been reading up on you, honey.", "Lenora: Chapter two! Let's see if it's as good as the first."])
_round(_pa, 43, 54, "Burgh", BURGH, PA_R1, PA_R2, ["Burgh: Ah! The light on this island! The sea! The hot dogs! I've filled three sketch books.", "Burgh: Round two! My Bug Pokemon are a work of art!"],
       ["Burgh: Shhh. I'm drawing Lenora being magnificent.", "Burgh: I've painted over my picture. It's you, winning. It's my best work."],
       (CUP_1, CUP_2), ["Burgh: I'm next. I've brought a much bigger canvas.", "Burgh: You again! Wonderful! I still had some of your colour left over.", "Burgh: Let's paint the second one!"])
_round(_pa, 49, 54, "Elesa", ELESA, PA_R2, PA_R3, ["Elesa: You have good shoes, and you've come a long way in them. I like that.", "Elesa: The semifinal! Let's make it dazzling!"],
       ["Elesa: I'm not ready for you yet. I have to be dazzling, and that takes a minute.", "Elesa: That sparkle in your eyes. Don't let anybody switch it off."],
       (CUP_2, CUP_3), ["Elesa: Lenora, then Burgh, then me. The best is worth the wait.", "Elesa: New shoes? No. The same ones. Good. They're lucky.", "Elesa: The lights are brighter tonight, and so am I!"])
_round(_pa, 46, 50, "Alder", ALDER, PA_R3, PA_WON, ["Alder: Ha ha! I was only going to WATCH, you know. Then I saw you battle, and my feet walked in here all by themselves!",
                                                 "Alder: The final! The Paladin Tournament crowns the strongest trainer in Unova!"],
       ["Alder: Hello! Lovely day! Is that your dog? Don't mind me, I'm in the final. Get through the others first!", "Alder: Ha ha! I'll tell this one to my grandson. He won't believe me, so you'll have to come too!"],
       (CUP_3, CUP_4), ["Alder: Ha ha! Three to go, and then there's me!", "Alder: There you are! I brought my grandson this time. He's the one asleep, over there.",
                        "Alder: Let's wake him up!"])
for _i, (_x, _y, _l, _w) in enumerate(((38, 58, "sheet:b2_c20.png", "I got here at six in the morning. I've eaten my sandwiches already."), (38, 61, "sheet:b2_c26.png", "In my day the winner got a turnip. Everybody was very pleased with it."),
                                       (55, 58, "sheet:b2_c10.png", "ALDER! ALDER! Who are you? Oh. YOU! YOU!"), (55, 61, "sheet:b2_c28.png", "I've seen fifty of these tournaments. My favourite's always the next one."))):
    _pa.person(_x, _y, _say("Spectator" + " " * _i, _w, _look=_l))
_pa.person(56, 80, {"text": "Hot dog stall", "action": "EVENT", "_look": "sheet:b2_c66.png", "event": {"lines": ["Seller: Hot dogs! Cold drinks! Flags! Whose flag? They're all the same. You wave it, that's all."],
                    "stock": ["LAVA_COOKIE", "FRESH_WATER", "SODA_POP", "FULL_RESTORE", "MAX_POTION", "FULL_HEAL", "MAX_REVIVE"]}})
_pa.person(44, 72, _say("Cup in a glass case", "(A silver cup, as tall as a Lillipup. There are names all round it. There's one space left.)", _look="unseen", no_tag=True, condition=["not:" + PA_WON]),
           _say("Cup in a glass case", "(A silver cup, as tall as a Lillipup. The last name on it is {player_name}. The engraver is still blowing off the dust.)", _look="unseen", no_tag=True, condition=[PA_WON]))
_pa.m["scenes"] = [
    {"trigger": {"zone": [38, 78, 54, 86]}, "condition": ["not:" + PA_IN], "flag": PA_IN, "cast": [
        {"sheet": CHILI[6:], "from": [40, 79], "path": [[43, 80]], "face": "r", "stay": True, "look": [46, 84, None, 0, 28, 18], "lines": ["Chili: CILAN! You got our letter! It's terrible! It's a DISASTER!"]},
        {"sheet": CRESS[6:], "from": [40, 81], "path": [[42, 81]], "face": "r", "stay": True, "lines": ["Cress: Good afternoon, Cilan. What he means is that we've got a visitor. Her name's Morana, and she comes from Sinnoh."]},
        {"sheet": CILAN[6:], "from": [46, 87], "path": [[46, 83]], "face": "u", "stay": True, "lines": [
            "Cilan: Chili! Cress! Who's looking after the Gym?", "Cress: That's just it. She says that a Gym with three leaders and a lunch menu isn't a Gym. She wants it. She's got a paper from the League.",
            "Chili: She battled us both, one after the other. It SNOWED. INDOORS. In the RESTAURANT!",
            "Cilan: ...I see. Then she'd better taste what the third brother can do. Where is she?"]},
        {"as": 0, "path": [[43, 79]], "face": "l", "lines": ["Chili: Up at the lighthouse. She likes the wind there. She would!", "Cilan: {player_name}, will you come with us? I'd like to have a friend there."]}]},
    {"trigger": {"zone": [17, 55, 32, 62]}, "condition": [PA_IN, "not:dc_pa_meet"], "flag": "dc_pa_meet", "cast": [
        {"sheet": MORANA[6:], "from": [25, 53], "path": [[24, 58]], "face": "r", "stay": True, "look": [25, 61, None, 0, 28, 18], "lines": [
            "Woman in blue: Stop there. The lighthouse is taken. I'm waiting for a Gym Leader, and you aren't one.",
            "Morana: I'm Morana. In Sinnoh a Gym is a serious place. Nobody serves soup.",
            "Morana: You came with him? Hmm. You don't look afraid. Then you can be the starter, before the main course. There. I made a joke. It won't happen again."]}],
     "then": "event:decolore_morana"},
    {"trigger": {"zone": [20, 38, 34, 45]}, "condition": [MORANA_WON, "not:dc_pa_snow"], "flag": "dc_pa_snow", "cast": [
        {"sheet": MORANA[6:], "from": [30, 37], "path": [[31, 40]], "face": "l", "stay": True, "look": [27, 44, None, 0, 28, 18], "lines": ["Morana: So. You're the third one. The cook."]},
        {"sheet": CILAN[6:], "from": [25, 45], "path": [[24, 41]], "face": "r", "stay": True, "lines": ["Cilan: The connoisseur. There's a difference. Pansage, if you please!"]},
        {"sheet": "mon:511", "from": [24, 42], "path": [[26, 41]], "face": "r", "stay": True, "cry": 511},
        {"sheet": "mon:460", "from": [32, 38], "path": [[29, 41]], "face": "l", "stay": True, "cry": 460, "shake": 500, "lines": [
            "Morana: Abomasnow! Blizzard!", "(The whole hill goes white. You can't see your own hands. Pansage is a small green dot, and then it isn't there at all.)",
            "Chili: It can't use Solar Beam in this! There isn't any SUN!"]},
        {"as": 1, "path": [[24, 40]], "face": "r", "lines": [
            "(Cilan shuts his eyes. He sniffs.)", "Cilan: No sun... but what's that? Warm brass. Hot oil. A hint of old glass. Of course!", "Cilan: Pansage! The LIGHTHOUSE! Climb up to the lamp!"]},
        {"sheet": "mon:511", "from": [27, 34], "path": [[27, 36]], "face": "d", "stay": True, "cry": 511, "shake": 1000, "look": [27, 39, None, 0, 28, 18], "lines": [
            "(Up on the top the great lamp turns, and turns... and stops. A little green shape stands in front of it, shining like the morning.)", "Pansage: SAAAAAAGE!", "(SOLAR BEAM!)"]}],
     "then": "event:dc_pa_light"},
    {"trigger": {"zone": [42, 82, 50, 92]}, "condition": [PA_WON, "not:" + PA_DONE], "flag": "dc_pa_bye", "cast": [
        {"sheet": ALEXA[6:], "from": [50, 82], "path": [[48, 85]], "face": "l", "stay": True, "look": [46, 89, None, 0, 28, 18], "lines": [
            "Alexa: And that's a wrap! Fifteen islands, one volcano, two Dragonite, a comet, and a goat.", "Alexa: I came here to film some pretty beaches. I'm going home with a mystery. Kalos is a big place, {player_name}. Come and help me look."]},
        {"sheet": IRIS[6:], "from": [42, 82], "path": [[44, 84]], "face": "r", "stay": True, "lines": ["Iris: I'm off to Johto, to train with Clair! She said I could. She said, \"If you must.\" That's a yes!"]},
        {"sheet": CILAN[6:], "from": [42, 84], "path": [[44, 86]], "face": "r", "stay": True, "lines": ["Cilan: And I'm going fishing with my brothers. It's not very exciting. That's the whole recipe."]},
        {"sheet": ALDER[6:], "from": [46, 80], "path": [[46, 83]], "face": "d", "stay": True, "lines": ["Alder: Is this the goodbye? I'm good at these! Ha ha! ...Something's in my eye. It's sea spray. It's very sprayful."]},
        {"sheet": "b2_c107.png", "from": [46, 95], "path": [[46, 88]], "face": "u", "stay": True, "lines": [
            "Captain: All aboard, those who are going aboard! The islands will still be here. They'll only have changed colour."]}],
     "then": "event:dc_pa_done"}]
_pa.sign(*_pa.board(51, 71), "THE PALADIN TOURNAMENT", "Four rounds. One cup. All welcome.")
_pa.sign(*_pa.board(28, 58), "PALADIN LIGHTHOUSE", "Built so that nobody need be lost on the way home.")
_pa.sign(*_pa.board(73, 64), "TO THE PALADIN FIELDS", "Farm, pond and wild Pokemon. Mind the hay.")
_pa.ball(20, 25, "LUXURY_BALL", "a Luxury Ball", "dc_item_paladin_1")
_pa.ball(50, 26, "SHINY_STONE", "a Shiny Stone", "dc_item_paladin_2")
_pa.ball(66, 29, "PP_MAX", "a PP Max", "dc_item_paladin_3")
_pa.hide(63, 27, "BIG_PEARL")
_pa.hide(20, 80, "HEART_SCALE")
_pa.door("center", "center", "center", _room("unova", "HUMILAU_CITY", "center", [
    (10, 11, _say("Audino", "Audino: Audi!", "(It's wearing a badge that says I LOVE ALDER. Under it is another badge, that says I LOVE EVERYBODY.)", _look="mon:531")),
    (10, 12, _say("Fan", "Four Gym Leaders in one place! I've asked them all to sign my arm. I'm never going to wash it. My mum says I am.", _look="sheet:b2_c21.png")),
    (4, 15, _say("Reporter", "Page one of the Lumiose Press, look! \"WHO WANTS THE COMET?\" by somebody called Alexa. Everyone's talking about it. ...Funny, it's not on the Holo Caster at all.", _look="sheet:b2_c22.png"))]))
_pa.door("cafe", "house", "cafe", _room("kalos", "CYLLAGE_CITY", "cafe", [
    (9, 5, {"text": "Cafe owner", "action": "EVENT", "_look": "sheet:b2_c43.png", "event": {"lines": ["Cafe owner: Three brothers came in and changed my whole menu. In ten minutes! It's MUCH better. Try something!"],
            "stock": ["MOOMOO_MILK", "LEMONADE", "OLD_GATEAU", "CASTELIACONE", "SODA_POP"]}}),
    (5, 6, _say("Couple", "We come every year for the tournament. We always sit at this table. We've never once seen the tournament.", _look="sheet:b2_c25.png")),
    (14, 7, _say("Sinnoh tourist", "I know Morana. She once walked for two days through the snow to give a Snover its hat back. She'd never tell you, of course.", _look="sheet:b2_c57.png"))], title="Paladin Cafe", keep=False))
_pa.door("cottage", "house", "cottage", _room("kalos", "COURIWAY_TOWN", "house_quiz", [
    (8, 5, _say("Cup polisher", "I polish the cup every day. I can see my face in it. It's a bit rounder than I remember.", _look="sheet:b2_c29.png"))], keep=False))
_pa.door("cabin", "house", "cabin", _room("kalos", "ANISTAR_CITY", "house_lonely", [
    (10, 5, [
        _say("Lighthouse keeper", "She asked if she could borrow my lighthouse. She did say please. Then it started to snow.", _look="sheet:b2_c64.png", condition=["not:" + PA_LIGHT]),
        _say("Lighthouse keeper", "I'd just lit the lamp when a small green monkey ran up the stairs, and stood in front of it. He SHONE! It was the best night of my life, and it was three in the afternoon.", _look="sheet:b2_c64.png", condition=[PA_LIGHT])])],
    title="Keeper's House", keep=False))
_lx, _ly = _pa.g["doors"]["lighthouse"]
_pa.door("lighthouse", "house", "lamp", _room("johto", "OLIVINE_LIGHTHOUSE", None, [
    (8, 13, _say("Great lamp", "(The great lamp turns and turns, behind its thick old glass. You can see every one of the Decolore Islands from up here: all the way back to a tiny speck with honey on it.)", _look="unseen", no_tag=True)),
    (12, 12, _say("Ampharos", "Ampharos: Phaaa.", "(It's on holiday from another lighthouse. It says that it wanted to see how other people do it.)", _look="mon:181"))],
    title="Lamp Room", keep=False, shut=[(10, 8)], outs={"v": ([(7, 2), (8, 2), (9, 2)], "OUT:%d,%d" % (_lx, _ly))}))
PALADIN_ISLAND = _pa.done(split=True)

_pf = Map("PALADIN_FIELDS", {"PALADIN_ISLAND": "^w"})
_pf.trainer(17, 60, "Ace Trainer Rex", "l")
_pf.trainer(30, 54, "Tourist Joy", "d")
_pf.trainer(12, 74, "Farmer Barley", "u")
_pf.trainer(35, 30, "Battle Girl Kestrel", "d")
_pf.person(22, 77, {"text": "Farm shop", "action": "EVENT", "_look": "sheet:b2_c191.png", "event": {"lines": ["Farmer: Eggs, milk and hay! I don't know who buys the hay. Somebody does."],
                    "stock": ["MOOMOO_MILK", "ORAN_BERRY", "SITRUS_BERRY", "HONEY", "FRESH_WATER"]}})
_pf.person(31, 77, _say("Miltank", "Miltank: Mooo.", "(It would like to be brushed. It turns round, so that you can do the other side.)", _look="mon:241"))
_pf.person(34, 64, _say("Fisher", "Shhh. I've been talking to a Goldeen for an hour. It's a very good listener.", _look="sheet:b2_c44.png"))
_pf.person(34, 33, _say("Painter", "They call them the Decolore Islands because the colours change. Every time I finish a picture I have to begin again. Isn't it wonderful?", _look="sheet:b2_c22.png"))
_pf.person(22, 34, _say("Pancham", "Pancham: Cham!", "(It has a leaf in its mouth. It thinks it looks very tough. It does, a little.)", _look="mon:674"))
_pf.sign(*_pf.board(17, 65), "PALADIN FARM", "Fresh milk. Friendly Miltank. Unfriendly hay (it itches).")
_pf.sign(*_pf.board(33, 47), "PALADIN HILL", "The last hill in the Decolore Islands. Turn round, and look how far you've come.")
_pf.ball(8, 26, "LEAF_STONE", "a Leaf Stone", "dc_item_fields_1")
_pf.ball(38, 37, "PEARL_STRING", "a Pearl String", "dc_item_fields_2")
_pf.ball(41, 52, "RARE_CANDY", "a Rare Candy", "dc_item_fields_3")
_pf.hide(10, 78, "BIG_MUSHROOM")
_pf.hide(9, 43, "BALM_MUSHROOM")
_pf.hide(36, 20, "STAR_PIECE")
_pf.door("barn", "house", "barn", _room("kalos", "SHALOUR_CITY", "house_berry", [
    (13, 2, _say("Farmer's wife", "Morana bought eleven jars of honey for that great snowy beast of hers. She told me it was for \"training.\"", _look="sheet:b2_c23.png")),
    (7, 6, _say("Mareep", "Mareep: Meeep.", "(It's drying its wool in front of the television. The television has gone all wavy.)", _look="mon:179"))], title="Paladin Farm"))
PALADIN_FIELDS = _pf.done(route=True, split=True)

# ================================================================================ 14b. The Whirlpool Grotto (D12, 12-21)
# BW135: the whirlpool that hides the captain's island. Under it, a sea cave of tide pools, reached by the Frond boat keeper's boat once
# the voyage is over (kanto_handoff/decolore_map_tools/grotto.py: Ultra Moon's Seaward Cave in a mirror and the sea's greens). In its
# widest hall lies a second ship, the one that tried to follow the captain through the whirlpool; its ghosts are the cave's.
WG_LOG, WG_JELL = "dc_wg_log", "decolore_jellicent"
_wg = Map("DECOLORE_WHIRLPOOL_GROTTO", {})
for _x in (23, 24):   # (the sea mouth itself: out past the boat, swimming, to Frond's dock)
    _wg.rows[54][_x] = "e"
_wg.m["exits"]["e"] = "FROND_ISLAND"
_wg.person(24, 52, {"text": "Boat keeper", "action": "EVENT", "_look": "sheet:b2_c64.png", "event": {   # (his boat, in the sea mouth: back to his pier)
    "lines": ["Boat keeper: Had enough of the dark? Hop in. Mind your head on the way out!"], "travel": "FROND_ISLAND", "land_floor": [0, 71, 51]}})
_wg.person(39, 12,
           _do("The wreck", "unseen", [], WG_LOG, [
               "(A ship lies on its side in the dark. Its name is still on the bow, in flaking gold: the SEA LANTERN.)",
               "(In the captain's cabin there's a log, swollen with sea water. The last page can still be read.)",
               "\"We followed his flag into the whirlpool. He went through the middle. We did not.\"",
               "\"The Jellicent are kind to us. They bring us fish, and sing. Tell my wife I kept the lamp lit.\"",
               "(Under the log is a little string of pearls, wrapped in a handkerchief. Somebody meant to give it to somebody.)"], gift_item={"PEARL_STRING": 1}),
           {"text": "Jellicent", "action": "BOSS", "color": "PURPLE", "_look": "mon:593", "condition": [WG_LOG, "not:" + WG_JELL],
            "boss": {"id": 593, "name": "Jellicent", "level": 62, "victory_flag": WG_JELL, "lines": [
                "(The water by the bow glows. A great pale Jellicent rises, with a lamp held in its veils. It has kept it lit all this time.)",
                "(It thinks you've come to take the ship away!)"]}},
           _say("The wreck", "(The SEA LANTERN, asleep on its side. Somebody has hung a lamp on the bow. It's still burning.)", _look="unseen", no_tag=True,
                condition=[WG_JELL]), on=True)
_wg.sign(30, 2, "Scratched on the rock: TO THE CAPTAIN - WE TRIED. - THE CREW OF THE SEA LANTERN")
_wg.trainer(25, 40, "Swimmer Marina", "l")
_wg.trainer(16, 35, "Fisherman Morgan", "r")
_wg.trainer(31, 6, "Psychic Ondine", "d")
_wg.ball(28, 3, "SPLASH_PLATE", "a Splash Plate", "dc_item_grotto_1")
_wg.ball(3, 31, "DEEP_SEA_TOOTH", "a Deep Sea Tooth", "dc_item_grotto_2")
_wg.ball(44, 15, "SPOOKY_PLATE", "a Spooky Plate", "dc_item_grotto_3")
_wg.ball(8, 36, "DEEP_SEA_SCALE", "a Deep Sea Scale", "dc_item_grotto_4")
_wg.hide(33, 4, "BIG_PEARL")
_wg.hide(5, 35, "STAR_PIECE")
DECOLORE_WHIRLPOOL_GROTTO = _wg.done(route=True, split=True)

# ================================================================================ 14c. Butterfree Isle (D13, 12-21)
# BW130, "Butterfree and Me!": the Butterfree that rest on Wayfarer Island fly on to somewhere. This is where - a quiet catching island
# south of Wayfarer that the Queen sails to once the voyage is over (kanto_handoff/decolore_map_tools/butterfree.py): a pier and a lawn,
# the Berry farmer's cabin and soil, flower meadows, and up on the hill the roost. The watcher from Wayfarer followed the flock, and the
# Caterpie you helped there is one of them now.
BF_IN, BF_FRIEND, BF_FARM = "dc_bf_in", "dc_bf_friend", "dc_bf_farm"
_bf = Map("BUTTERFREE_ISLE")
_dock(_bf, 34, 72, "DECOLORE_FERRY")
_bf.person(38, 64, _say("Porter", "Porter: Butterfree Isle! Not on any timetable. The captain only stops here because the Butterfree do.",
                        "Porter: Mind where you step. Half the flowers here have somebody asleep in them.", _look=STEWARD))
_bf.sign(*_bf.board(39, 64), "BUTTERFREE ISLE", "Up the hill: the roost. Please let sleeping Butterfree lie.")
_bf.sign(*_bf.board(42, 37), "THE ROOST", "Quiet, please! Every Butterfree in the Decolores rests here.")
_bf.person(40, 28,
           _do("Migration watcher", WATCHER, [], BF_IN, [
               "Watcher: You came too! I couldn't stand it. I watched them leave Wayfarer, and I got on the next boat after them.",
               "Watcher: Twenty years of waving goodbye, and I never knew where they went. Here! They come HERE, to the island with all the flowers.",
               "Watcher: The farmer down by the cabin grows Berries just for them. Nobody's ever told him he's the reason they come back."]),
           _say("Migration watcher", "Watcher: Look at them all. Not one of them is in a hurry. I'm staying till the wind turns again.", _look=WATCHER,
                condition=[BF_IN]))
for _i, (_x, _y) in enumerate(((31, 20), (36, 15), (46, 19), (48, 25), (33, 26), (44, 28))):   # (one name each: same-named people share a spot)
    _bf.person(_x, _y, _say("Butterfree" + " " * (_i + 2), "Butterfree: Free... free!", "(It's resting its wings in the sun. It doesn't mind you at all.)", _look=FREE))
_bf.person(39, 23,
           _say("Butterfree", "Butterfree: Free!", "(It flutters round your head three times, then lands on a branch. It's busy being happy.)", _look=FREE,
                condition=["not:" + WA_DONE]),
           {"text": "Butterfree ", "action": "EVENT", "_look": FREE, "condition": [WA_DONE, BF_IN, "not:" + BF_FRIEND], "event": {"flag": BF_FRIEND, "lines": [
               "(One Butterfree flies straight down off the branch, and bumps into your nose.)",
               "(It has a bit of Oran Berry stuck to its feet. It's the Caterpie from Wayfarer Island, the sleepy one!)",
               "Watcher: Well, I never. It remembers you. The flock's staying here all season... but I don't think this one wants to stay.",
               "(Butterfree settles on your shoulder, and won't get off.)"], "gift_pokemon": 12, "gift_level": 55}},
           _say("Butterfree", "(A gap on the branch where your Butterfree used to sit. The others have left it there.)", _look="unseen", no_tag=True,
                condition=[WA_DONE, BF_FRIEND]))
_bf.person(21, 51,
           _do("Berry farmer", "sheet:b2_c23.png", [], BF_FARM, [
               "Farmer: Visitors! We don't get visitors. We get Butterfree, and Combee, and the odd Tropius with its mouth open.",
               "Farmer: Pick what's ripe off the rows by the cabin. They grow back, and the Butterfree see to the rest.",
               "Farmer: Take a few to start you off. I've more Berries than mouths, and I've a LOT of mouths."],
               gift_item={"PECHA_BERRY": 3, "SITRUS_BERRY": 2, "LUM_BERRY": 1}),
           _say("Berry farmer", "Farmer: The Butterfree like the sweet ones best. So do I, if I'm honest.", _look="sheet:b2_c23.png", condition=[BF_FARM]))
_bf.door("cabin", "house", "cabin", _room("kalos", "SHALOUR_CITY", "house_berry", [
    (13, 2, _say("Farmer's wife", "He talks to the Butterfree. He says they're good listeners. They are, to be fair.", _look="sheet:b2_c22.png")),
    (7, 6, _say("Combee", "Combee: Bzz!", "(It's very busy doing nothing in particular.)", _look="mon:415"))], title="Berry farm"))
_bf.trainer(30, 44, "Pokefan Lila", "r")
_bf.trainer(50, 56, "Ranger Hollis", "l")
_bf.ball(56, 40, "MIRACLE_SEED", "a Miracle Seed", "dc_item_bfisle_1")
_bf.ball(26, 22, "BIG_ROOT", "a Big Root", "dc_item_bfisle_2")
_bf.ball(15, 38, "ABSORB_BULB", "an Absorb Bulb", "dc_item_bfisle_3")
_bf.hide(52, 47, "HONEY")
_bf.hide(46, 30, "BALM_MUSHROOM")
# The farmer's Berry rows: X's own Berry-plant pictures (as on Kalos's Route 7 fields), one ripe pick each, then growing again.
for _i, (_x, _y, _b) in enumerate(((14, 50, "Pecha"), (16, 50, "Oran"), (18, 50, "Cheri"), (14, 52, "Rawst"), (16, 52, "Pecha "), (18, 52, "Sitrus"))):
    _bf.person(_x, _y,
               _do("%s tree" % _b, "sheet:obj_berry_ripe.png", [BF_FARM], "dc_bf_berry_%d" % (_i + 1),
                   ["(You picked a ripe %s Berry. A Butterfree lands on the branch at once, to see if you left any.)" % _b.strip()],
                   gift_item={_b.strip().upper() + "_BERRY": 2}),
               _say("%s tree" % _b, "(A %s tree, heavy with Berries. They're the farmer's - better ask him first.)" % _b.strip(),
                    _look="sheet:obj_berry_ripe.png", no_tag=True, condition=["not:" + BF_FARM]),
               _say("%s tree" % _b, "(New Berries are growing. The Butterfree are keeping an eye on them.)",
                    _look="sheet:obj_berry_plant.png", no_tag=True, condition=["dc_bf_berry_%d" % (_i + 1)]))
BUTTERFREE_ISLE = _bf.done(route=True, split=True)

# ================================================================================ 15. The Paladin Tower (D11, 12-21)
# Jordan: "add a few optional areas and a Trainer Tower" - "Own islet", "Yes, build the Paladin Tower". FireRed's Trainer Tower rules
# (src/world/paladin_tower.py), on an islet east of Paladin that the Queen sails to once the tournament is won. X's Battle Maison is
# the tower: its lobby the Maison's, its eight floors the Maison's battle hall, its roof the Battle Chateau's tower room. Who stands on a
# floor is whoever that climb puts there (pt_here_<name>, set at the counter); the stairs up open once the floor's Trainers are beaten.
PT_SHEETS = json.load(open(os.path.join("assets", "data", "dungeon_sprites.json"), encoding="utf-8"))["trainers_UNOVA"]
PT = json.load(open(os.path.join("assets", "data", "paladin_tower.json"), encoding="utf-8"))
PT_SPOTS = [(16, 4), (15, 5), (17, 5)]   # (in front of the stairs up: one trainer, two side by side, or three in a row)


def _pt_trainers(n):
    """Floor n's people: on each spot, the one each climb puts there."""
    spots = [[], [], []]
    for c, floors in PT["climbs"].items():
        f = PT["floors"][floors[n - 1]]
        ts = f["trainers"]
        who = [(ts[0], ts[0]["people"][0]), (ts[1], ts[1]["people"][1])] if f["type"] == "DOUBLE" else [(t, t["people"][0]) for t in ts]
        for i, (t, (nm, pic)) in enumerate(who):
            spots[i].append({"text": t["name"] if f["type"] != "DOUBLE" else nm, "action": "EVENT", "_look": "sheet:" + PT_SHEETS[pic],
                             "condition": ["pt_here_" + nm.strip().replace(" ", "_")],   # (a Double pair: each their own name)
                             "event": {"world": "paladin_tower", "tt": "trainer", "name": t["name"]}})
    for opts in spots:   # (only one climb at a time, so only one of them stands there: said so, for the voices check)
        for i, o in enumerate(opts):
            o["condition"] += ["not:" + q["condition"][0] for q in opts[:i]]
    return [(x, y, opts if len(opts) > 1 else opts[0]) for (x, y), opts in zip(PT_SPOTS, spots) if opts]


def _pt_room(town, name, people, outs, bars=(), title=None):
    def make(out):
        m = _room("kalos", town, name, people, title=title)(out)
        rows = [list(r) for r in m["art"]]
        for y, r in enumerate(rows):
            for x, c in enumerate(r):
                if c in "^v":
                    rows[y][x] = "c"
        m["exits"] = {}
        for ch, (tiles, to) in outs.items():
            for x, y in tiles:
                rows[y][x] = ch
            m["exits"][ch] = out if to == "OUT" else to
        m["art"] = ["".join(r) for r in rows]
        if bars:
            m["barred"] = [{"tiles": [list(t) for t in tiles], "until": {"condition": [cond]}, "lines": list(lines)} for tiles, cond, lines in bars]
        return m
    return make


_pti = Map("PALADIN_TOWER_ISLE")
_dock(_pti, 29, 56, "DECOLORE_FERRY")
_pti.door("tower", "house", "lobby", _pt_room("KILOUDE_CITY", "maison", [
    (11, 3, {"text": "Receptionist", "action": "EVENT", "_look": "sheet:b2_c53.png", "event": {"world": "paladin_tower", "tt": "desk"}}),
    (6, 2, {"text": "Nurse", "action": "EVENT", "_look": "sheet:b2_c51.png", "event": {
        "lines": ["Nurse: I'll restore your Pokemon to full health.", "Your Pokemon are all healed."], "heal": True}}),
    (16, 2, {"text": "Clerk", "action": "EVENT", "_look": "sheet:b2_c52.png", "event": {
        "lines": ["Clerk: Welcome! How may I help you?"],
        "stock": ["ULTRA_BALL", "DUSK_BALL", "FULL_RESTORE", "MAX_POTION", "HYPER_POTION", "REVIVE", "FULL_HEAL", "MAX_REPEL"]}}),
    (4, 13, _say("Sailor", "Sailor: The captain built this place for the paladins who lost in the first round. Now everybody climbs it!",
                 "Sailor: Eight floors and the roof. The owner keeps everybody's best time on a board up there.", _look="sheet:b2_c62.png")),
    (18, 10, _say("Lady", "Lady: The trainers upstairs are as strong as your strongest Pokemon. Bring a good team, not just one star!", _look="sheet:b2_c17.png"))],
    {"v": ([(10, 17), (11, 17), (12, 17)], "OUT"), "^": ([(10, 0), (11, 0), (12, 0)], "ROOM:f1")},
    [([(10, 0), (11, 0), (12, 0)], "pt_on", ["Receptionist: The stairs are for challengers! Please sign up at the counter first."])],
    title="Paladin Tower"))
for _n in range(1, 9):
    _pti.m["rooms"]["f%d" % _n] = _pt_room("KILOUDE_CITY", "maison_hall", _pt_trainers(_n), {
        "v": ([(15, 28), (16, 28), (17, 28)], "ROOM:" + ("lobby" if _n == 1 else "f%d" % (_n - 1))),
        "^": ([(15, 0), (16, 0), (17, 0)], "ROOM:" + ("roof" if _n == 8 else "f%d" % (_n + 1)))},
        [([(15, 0), (16, 0), (17, 0)], "pt_floor_%d" % _n, ["The way up opens once this floor's Trainers are beaten."])],
        title="Paladin Tower %dF" % _n)(None)
_pti.m["rooms"]["roof"] = _pt_room("BATTLE_CHATEAU", "tower", [
    (6, 7, {"text": "Owner", "action": "EVENT", "_look": "sheet:b2_c32.png", "event": {"world": "paladin_tower", "tt": "owner"}}),
    (9, 9, {"text": "Lift attendant", "action": "EVENT", "_look": "sheet:b2_c53.png", "event": {
        "lift": [["Down to the lobby", "lobby", 11, 15]], "ask": "THE LIFT"}})],
    {"v": ([(6, 0)], "ROOM:f8")}, title="Paladin Tower roof")(None)
_pti.person(33, 45, _say("Sailor", "Sailor: That's the Paladin Tower. The captain says every paladin needs somewhere to keep getting stronger!",
                         _look="sheet:b2_c62.png"))
PALADIN_TOWER_ISLE = _pti.done()

MAPS = {"HONEY_ISLAND": HONEY_ISLAND, "UNOVA_ROUTE_24": UNOVA_ROUTE_24, "HONEY_MEADOW": HONEY_MEADOW, "DECOLORE_FERRY": DECOLORE_FERRY,
        "DECOLORE_OLD_FERRY": DECOLORE_OLD_FERRY, "SCALCHOP_ISLAND": SCALCHOP_ISLAND, "SCALCHOP_COAST": SCALCHOP_COAST,
        "GRAND_SPECTRALA_ISLAND": GRAND_SPECTRALA_ISLAND, "SPECTRALA_WOODS": SPECTRALA_WOODS, "TOROM_ISLAND": TOROM_ISLAND, "TOROM_PEAK": TOROM_PEAK,
        "DECOLORE_PIRATE_ISLES": DECOLORE_PIRATE_ISLES, "WAYFARER_ISLAND": WAYFARER_ISLAND, "CAPACIA_ISLAND": CAPACIA_ISLAND,
        "CAPACIA_HEIGHTS": CAPACIA_HEIGHTS, "CAPACIA_PORT": CAPACIA_PORT, "HARVEST_ISLAND": HARVEST_ISLAND, "FROND_ISLAND": FROND_ISLAND,
        "DESERTED_ISLAND": DESERTED_ISLAND, "CAVE_ISLAND": CAVE_ISLAND, "DECOLORE_GREAT_CAVE": DECOLORE_GREAT_CAVE,
        "COMET_ISLAND": COMET_ISLAND, "CONLEY_HALL": CONLEY_HALL, "OBSERVATORY_ISLAND": OBSERVATORY_ISLAND, "EXPLOUD_ISLAND": EXPLOUD_ISLAND,
        "EXPLOUD_DEN": EXPLOUD_DEN, "PALADIN_ISLAND": PALADIN_ISLAND, "PALADIN_FIELDS": PALADIN_FIELDS,
        "PALADIN_TOWER_ISLE": PALADIN_TOWER_ISLE, "DECOLORE_WHIRLPOOL_GROTTO": DECOLORE_WHIRLPOOL_GROTTO,
        "BUTTERFREE_ISLE": BUTTERFREE_ISLE}


def _undrawn(o):
    """The things you only look at: a route's own word for "nothing drawn" beside the towns' "unseen"."""
    for v in o.values() if isinstance(o, dict) else o if isinstance(o, list) else ():
        _undrawn(v)
    if isinstance(o, dict) and o.get("_look") == "unseen":
        o["draw"] = "none"


def _again(o):
    """Whoever stands for a story event ("_from_event") gets the event itself, after their own words: a battle you lost can be fought again
    (D5b 12-21: they only spoke, so losing one left its story stuck)."""
    for v in o.values() if isinstance(o, dict) else o if isinstance(o, list) else ():
        _again(v)
    if isinstance(o, dict) and o.get("_from_event") and "flag" not in o["event"]:
        ev = json.loads(json.dumps(story_events.EVENTS[o["_from_event"]]))
        o["event"] = dict(ev, lines=o["event"]["lines"] + (ev.get("lines") or []))


_again(MAPS)
_undrawn(MAPS)
