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
        self.person(x, y, {"text": "Poke Ball", "action": "EVENT", "no_tag": True, "flag_condition": "not " + flag,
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
    src = importlib.import_module("town_maps." + region).MAPS[town]["rooms"][name]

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


# ============================================================================================ 1. Honey Island (BW124, D1)
# The "Holo Caster News" crew's rigged dessert lottery sends you over the mountain (Route 24) to a factory that isn't there:
# a pit trap, their battle, the Beedrill swarm; the beekeeper's Miltank, paralysed by a Victreebel, needs a remedy of three
# Berries; Nurse Joy's honey buffet ends it. The coast path up the east beach is the safe way to the meadow, as Joy says.
CAMERA = "sheet:g5_hoenn_cameraman.png"   # (until the Sprites lane's red and black recolours)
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
                 condition=[ASKED, "not:" + MILTANK]))   # (the first that shows: with all three Berries, the one above)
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


def _isle(text, to, after, land=None):
    o = {"text": text, "to": to, "requires": ["visited_" + after] if after else []}
    if land:
        o["land"] = land
    return o


_q = Map("DECOLORE_FERRY", scene="DECOLORE_QUEEN")
_q.person(23, 74, {"text": "Porter", "action": "EVENT", "_look": STEWARD, "event": {
    "lines": ["Porter: Welcome aboard the Decolore Queen! Where shall we sail?"], "ask": "SAIL WHERE?",
    "cancel": ["Porter: Then enjoy the sea air. The lounge is open all day!"], "travel_choices": [
        _isle("Honey Island", "HONEY_ISLAND", None, [None, 30, 49]), _isle("Scalchop Island", "SCALCHOP_ISLAND", "HONEY_ISLAND", [None, 41, 49]),
        _isle("Grand Spectrala Island", "GRAND_SPECTRALA_ISLAND", "SCALCHOP_ISLAND", [None, 41, 51]), _isle("Torom Island", "TOROM_ISLAND", "GRAND_SPECTRALA_ISLAND"),
        _isle("Pirate Isles", "DECOLORE_PIRATE_ISLES", "TOROM_ISLAND"), _isle("Wayfarer Island", "WAYFARER_ISLAND", "DECOLORE_PIRATE_ISLES"),
        _isle("Capacia Island", "CAPACIA_ISLAND", "WAYFARER_ISLAND"), _isle("Harvest Island", "HARVEST_ISLAND", "CAPACIA_ISLAND"),
        _isle("Frond Island", "FROND_ISLAND", "HARVEST_ISLAND"), _isle("Cave Island", "CAVE_ISLAND", "FROND_ISLAND"),
        _isle("Paladin Island", "PALADIN_ISLAND", "CAVE_ISLAND"), _isle("Castelia City", "CASTELIA_CITY", None, ["prime_pier", 12, 15])]}})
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
_q.m["arrive"] = {"HONEY_ISLAND": [20, 74], "SCALCHOP_ISLAND": [20, 74], "GRAND_SPECTRALA_ISLAND": [20, 74], "CASTELIA_CITY": [20, 74], "VERMILLION_CITY": [19, 56]}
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
             condition=[SP_FOX, "not:" + SP_DONE])]),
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

MAPS = {"HONEY_ISLAND": HONEY_ISLAND, "UNOVA_ROUTE_24": UNOVA_ROUTE_24, "HONEY_MEADOW": HONEY_MEADOW, "DECOLORE_FERRY": DECOLORE_FERRY,
        "DECOLORE_OLD_FERRY": DECOLORE_OLD_FERRY, "SCALCHOP_ISLAND": SCALCHOP_ISLAND, "SCALCHOP_COAST": SCALCHOP_COAST,
        "GRAND_SPECTRALA_ISLAND": GRAND_SPECTRALA_ISLAND, "SPECTRALA_WOODS": SPECTRALA_WOODS}


def _undrawn(o):
    """The things you only look at: a route's own word for "nothing drawn" beside the towns' "unseen"."""
    for v in o.values() if isinstance(o, dict) else o if isinstance(o, list) else ():
        _undrawn(v)
    if isinstance(o, dict) and o.get("_look") == "unseen":
        o["draw"] = "none"


_undrawn(MAPS)
