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


def _room(region, town, name, people, title=None, outs=None):
    """A room already in the game, with our own people: people(rows) -> [(x, y, option(s))]. outs: {letter: (its tiles, where to)}: other
    ways out than the one door."""
    src = importlib.import_module("town_maps." + region).MAPS[town]["rooms"][name]

    def make(out):
        m = copy.deepcopy(src)
        rows = [list(r.replace("N", "." if name != "center" else "N")) for r in m["art"]]
        old = iter(m.get("people") or [])
        at = {(x, y): next(old) for y, r in enumerate(rows) for x, c in enumerate(r) if c == "N"}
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
        _isle("Honey Island", "HONEY_ISLAND", None, [None, 30, 49]), _isle("Scalchop Island", "SCALCHOP_ISLAND", "HONEY_ISLAND"),
        _isle("Grand Spectrala Island", "GRAND_SPECTRALA_ISLAND", "SCALCHOP_ISLAND"), _isle("Torom Island", "TOROM_ISLAND", "GRAND_SPECTRALA_ISLAND"),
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
_q.m["arrive"] = {"HONEY_ISLAND": [20, 74], "CASTELIA_CITY": [20, 74], "VERMILLION_CITY": [19, 56]}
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

MAPS = {"HONEY_ISLAND": HONEY_ISLAND, "UNOVA_ROUTE_24": UNOVA_ROUTE_24, "HONEY_MEADOW": HONEY_MEADOW, "DECOLORE_FERRY": DECOLORE_FERRY,
        "DECOLORE_OLD_FERRY": DECOLORE_OLD_FERRY}


def _undrawn(o):
    """The things you only look at: a route's own word for "nothing drawn" beside the towns' "unseen"."""
    for v in o.values() if isinstance(o, dict) else o if isinstance(o, list) else ():
        _undrawn(v)
    if isinstance(o, dict) and o.get("_look") == "unseen":
        o["draw"] = "none"


_undrawn(MAPS)
