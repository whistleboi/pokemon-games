"""Hoenn re-audit batch H4 (11-23): canon fixes laid over the Emerald maps, after oras_fill and oras_extras.

Found by kanto_handoff/hoenn_rom_tools/hcanon.py (kanto_handoff/hoenn_check/CANON.md); Jordan's answers in
kanto_handoff/hoenn_check/DECISIONS.md. Kept here, one place, instead of hand edits in emerald.py (which hdrift.py would
have to carry): each entry names the area, the floor (or a town's room) and the tile.

- PEOPLE: someone (an area option, by its text; or a whole person dict) set on an open tile, as oras_fill does.
- HIDDEN: an item hidden on a tile (dungeon.py "hidden": stepped on / faced, the Itemfinder beeps).
- LISTS: a person who already stands there gets more to say, first come first: [new options..., what they had]. With two
  showing at once the player picks from a small menu (walk_town: a person that is a list).
The options themselves (texts, conditions, lines) are the area data's (hoenn_area_data.json / hoenn_oras.json).
- H4 items (11-23): the missing ORAS / Emerald item balls (PEOPLE, made by _ball: a "found" item stepped into once) and
  hidden items (HIDDEN), each on the tile its walkthrough line or Emerald's map gives. Routes 107, 129 and 130's seabed
  Plates, Orbs and shards are on their seabeds (H6, below).
- H6 seabeds (Jordan 11-24, DECISIONS #24): Routes 107, 129 and 130 get ORAS's seabeds, from the approved draft
  (kanto_handoff/hoenn_check/seabeds), written to dev/builders/data/h6_seabeds.json by
  kanto_handoff/hoenn_rom_tools/h_h6_seabeds.py: _seabeds() below.
- H7 people (Jordan 11-24, DECISIONS #25): Emerald's people still missing on Routes 109 and 110, in the Space Center and
  on Mt. Chimney (PEOPLE, SET); the Seashore House's five ORAS trainers moved inside off the beach (ROOM_TRAINERS) and the
  beach's Soda Pop ball taken away (DROP): _h7() below. The rooms themselves: hoenn_rom_tools/h_h7_rooms.py.
"""
import json
import os

from . import oras_fill as _F

SEABEDS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "h6_seabeds.json")

# Every ORAS Mega Stone obtainable (Jordan 11-23, DECISIONS #20): the stones that were area options with no spot.
# The post-Primal ones (ORAS: "after capturing or defeating Groudon / Kyogre") wait for cave_of_origin_cleared in the data.
PEOPLE = [
    ("LITTLEROOT_TOWN", None, None, 4, 18, "A Glinting Stone: Mewtwonite X"),   # (south-west of Birch's Lab)
    ("LAVARIDGE_TOWN", None, None, 6, 10, "A Glinting Stone: Houndoominite"),   # (by the sand baths)
    ("HOENN_ROUTE_110", 0, None, 29, 15, "MANECTITE"),                           # (east of the Cycling Road's north gate)
    ("HOENN_ROUTE_119", 0, None, 24, 131, "VENUSAURITE"),                        # (the southernmost long grass)
    ("HOENN_ROUTE_123", None, None, 6, 9, "ABOMASITE"),                          # (the Berry fields, west)
    ("HOENN_ROUTE_124", 0, None, 15, 75, "PINSIRITE"),                           # (the lone sandbar in the south-west)
    ("HOENN_PETALBURG_WOODS", None, None, 20, 10, "SCIZORITE"),                  # (past the Cut trees)
    ("HOENN_JAGGED_PASS", None, None, 21, 31, "TYRANITARITE"),                   # (by the southernmost grass)
    # ORAS: the Team grunt in the Oceanic Museum gives TM Thief (oras_fill had put him in Slateport's street as
    # "Team MagmaOR/AquaAS Grunt"; his option is taken out of hoenn_oras.json and stands here instead)
    ("HOENN_OCEANIC_MUSEUM", 0, None, 16, 3,
     {"text": "Bored grunt", "action": "EVENT", "flag_condition": "not oras_slateport_city_6",
      "event": {"lines": ["Grunt: Ugh, guarding a museum. Here, take this TM off my hands. I never use it anyway."],
                "gift_item": {"TM018": 1}, "flag": "oras_slateport_city_6"}}),
    # ORAS (H5, Dev Map clean-hoenn-main-reveal-glass-shop): Mauville's mirror shop owner gives the Reveal Glass once you
    # bring one of the forces of nature (Tornadus, Thundurus, Landorus: the Soaring storm cloud's); main's item and its form switch
    ("MAUVILLE_CITY", None, "shopper_house", 6, 3, [
        {"text": "Mirror shop owner", "action": "EVENT", "flag_condition": "not got_reveal_glass_hoenn",
         "condition": {"any": ["party_has:641", "party_has:642", "party_has:645"]},
         "event": {"lines": ["Mirror shop owner: Oh my! That Pokemon with you... it's one of the forces of nature!",
                             "Mirror shop owner: This old mirror is said to show such Pokemon's true form. It should be yours."],
                   "gift_item": {"REVEAL_GLASS": 1}, "flag": "got_reveal_glass_hoenn"}},
        {"text": "Mirror shop owner", "action": "EVENT",   # (only when the gift can't be given: two shown would be a menu)
         "condition": {"any": [["not:party_has:641", "not:party_has:642", "not:party_has:645"], "got_reveal_glass_hoenn"]},
         "event": {"lines": ["Mirror shop owner: Welcome! Mirrors of every shape. One of them is said to reveal the truth...",
                             "Mirror shop owner: ...but only to a Pokemon that commands the wind, the thunder or the land."]}}]),
]
TRAINERS = [   # (trainers in the area data with no spot on the map: set on open water near the route's others)
    ("HOENN_ROUTE_129", 0, 55, 25, "Scuba Diver Colten"),
    ("HOENN_ROUTE_129", 0, 70, 33, "Free Diver Coral"),
]
# Mauville (Jordan 11-23, #18): ORAS's Ultimate Move Studio and Pledge Move Dojo, in Mauville Hills (Emerald's Mauville has
# no mall); as every tutor now, they sell their moves as TMs (src/pokemon/tutors.py), at the TM's price as Johto's
PEOPLE += [
    ("MAUVILLE_CITY", None, "hills", 10, 5,
     {"text": "Ultimate Move tutor", "action": "EVENT",
      "event": {"lines": ["Tutor: The ultimate moves! Only a fully evolved first partner who loves its Trainer can learn one."],
                "tutor": {"choices": ["FRENZY-PLANT", "BLAST-BURN", "HYDRO-CANNON"], "min_friend": 220, "price": "tm"}}}),
    ("MAUVILLE_CITY", None, "hills", 12, 5,
     {"text": "Pledge tutor", "action": "EVENT",
      "event": {"lines": ["Tutor: Pledge moves! Fire, Water and Grass, each stronger together. Want to learn one?"],
                "tutor": {"choices": ["GRASS-PLEDGE", "FIRE-PLEDGE", "WATER-PLEDGE"], "price": "tm"}}}),
]
# Sootopolis (H5, Jordan #11): after the Cave of Origin Steven gives the Eon Flute (ORAS's timing), by the Center
PEOPLE += [("SOOTOPOLIS_CITY", None, None, 44, 33, "Steven")]
HIDDEN = [
    ("HOENN_GRANITE_CAVE", 1, 36, 11, "STEELIXITE"),   # (1F, the south side east of the big rock: hidden, as ORAS)
]


def _ball(item, text, flag, name):
    """An item ball: a "found" item you step into, once (the area data's found items, worded the same)."""
    return {"text": text, "action": "EVENT", "color": "GOLD", "found": True, "flag_condition": f"not {flag}",
            "event": {"lines": [f"You found {name}!"], "gift_item": {item: 1}, "flag": flag}}


# H4 items (11-23): the ORAS / Emerald item balls and hidden items hcanon.py found missing (CANON.md "item ball",
# "hidden item"). Each sits where ORAS's walkthrough says, or on Emerald's own tile when the check gives one.
PEOPLE += [
    # Magma Hideout (Emerald's tiles; the PP Max's own tile holds the Cameruptite, so it lies one step east)
    ("HOENN_MAGMA_HIDEOUT", 2, None, 21, 7, _ball("MAX_ELIXIR", "MAX ELIXIR far side", "got_h4_magma_max_elixir", "a Max Elixir")),
    ("HOENN_MAGMA_HIDEOUT", 4, None, 6, 9, _ball("PP_MAX", "PP MAX side room", "got_h4_magma_pp_max", "a PP Max")),
    # Route 107: on the beach by Dewford
    ("HOENN_ROUTE_107", None, None, 2, 12, _ball("SUPER_REPEL", "SUPER REPEL beach", "got_h4_r107_super_repel", "a Super Repel")),
    # Route 111: north-east of the south entrance
    ("HOENN_ROUTE_111", None, None, 23, 135, _ball("STARDUST", "STARDUST south", "got_h4_r111_stardust", "some Stardust")),
    # Route 123: south-west of Ace Trainer Julie
    ("HOENN_ROUTE_123", None, None, 133, 15, _ball("PP_UP", "PP UP east", "got_h4_r123_pp_up", "a PP Up")),
    # Route 134: the islet in the south-west
    ("HOENN_ROUTE_134", 0, None, 26, 29, _ball("HEART_SCALE", "HEART SCALE islet", "got_h4_r134_heart_scale", "a Heart Scale")),
    # Granite Cave: B2F's north side (Emerald's Repel and Rare Candy tiles), its south side (the TM by the big rock),
    # and the second Escape Rope east of Hiker Davian
    ("HOENN_GRANITE_CAVE", 3, None, 4, 4, _ball("REPEL", "REPEL north side", "got_h4_granite_repel", "a Repel")),
    ("HOENN_GRANITE_CAVE", 3, None, 29, 4, _ball("RARE_CANDY", "RARE CANDY north side", "got_h4_granite_rare_candy", "a Rare Candy")),
    ("HOENN_GRANITE_CAVE", 3, None, 14, 11, _ball("TM061", "TM061 SHADOW CLAW", "got_h4_granite_tm_shadow_claw", "TM Shadow Claw")),
    ("HOENN_GRANITE_CAVE", 0, None, 10, 7, _ball("ESCAPE_ROPE", "ESCAPE ROPE by the Hiker", "got_h4_granite_escape_rope", "an Escape Rope")),
    # Jagged Pass: south of Hiker Eric, on the middle slope
    ("HOENN_JAGGED_PASS", None, None, 19, 12, _ball("FULL_HEAL", "FULL HEAL slope", "got_h4_jagged_full_heal", "a Full Heal")),
]
HIDDEN += [
    # Pacifidlog: east of the south-east house's door
    ("PACIFIDLOG_TOWN", None, 14, 24, "HEART_SCALE"),
    # Route 106: the water's edge north-east of Fisherman Elliot
    ("HOENN_ROUTE_106", None, 59, 12, "POKE_BALLS"),
    # Route 109: north-west of Sailor Huey (the blue umbrella); the island south of the beach
    ("HOENN_ROUTE_109", None, 15, 11, "HEART_SCALE"),
    ("HOENN_ROUTE_109", None, 31, 30, "HEART_SCALE"),
    # Route 111: east of Picnicker Becky
    ("HOENN_ROUTE_111", None, 28, 132, "STARDUST"),
    # Route 116: the closed-off part by Rusturf Tunnel's east end
    ("HOENN_ROUTE_116", None, 72, 7, "BLACK_GLASSES"),
    # Route 123: north of Psychic Cameron
    ("HOENN_ROUTE_123", None, 30, 13, "PP_UP"),
    # Route 126, the seabed: bare spots in the seaweed
    ("HOENN_ROUTE_126", 1, 11, 4, "HEART_SCALE"),     # (northern area)
    ("HOENN_ROUTE_126", 1, 28, 4, "ULTRA_BALL"),      # (south-east of the north-west dive spot)
    ("HOENN_ROUTE_126", 1, 19, 16, "MIND_PLATE"),     # (the dead end north, then west, of the crater)
    ("HOENN_ROUTE_126", 1, 38, 12, "BIG_PEARL"),      # (north-north-west of the crater)
    ("HOENN_ROUTE_126", 1, 11, 34, "BLUE_SHARD"),     # (north of the western dive spot)
    ("HOENN_ROUTE_126", 1, 22, 60, "PEARL"),          # (the crater's south-west side)
    ("HOENN_ROUTE_126", 1, 37, 67, "STARDUST"),       # (just west of the way into Sootopolis)
    ("HOENN_ROUTE_126", 1, 64, 60, "YELLOW_SHARD"),   # (east-south-east of the crater)
    # Route 128: the sand ring's south side, the sandbar east of it, the south-central island; the Adamant Orb inside
    # the rocky ring by its north wall
    ("HOENN_ROUTE_128", 0, 59, 22, "HEART_SCALE"),
    ("HOENN_ROUTE_128", 0, 68, 26, "HEART_SCALE"),
    ("HOENN_ROUTE_128", 0, 47, 39, "HEART_SCALE"),
    ("HOENN_ROUTE_128", 0, 75, 13, "ADAMANT_ORB"),
    # Route 134: the largest island, east of the Carbos
    ("HOENN_ROUTE_134", 0, 52, 17, "HEART_SCALE"),
    ("HOENN_ROUTE_134", 0, 55, 14, "HEART_SCALE"),
    # Petalburg Woods: a break in the trees up north; the south-east corner below the ledge
    ("HOENN_PETALBURG_WOODS", None, 26, 6, "TINY_MUSHROOM"),
    ("HOENN_PETALBURG_WOODS", None, 44, 22, "TINY_MUSHROOM"),
    # Granite Cave: B1F's dead-end tunnel in the south and its east corner; B2F by the middle ladder, and the Everstone
    # inside the big rock (Emerald's own tile: walk into the rock)
    ("HOENN_GRANITE_CAVE", 2, 15, 22, "PARALYZE_HEAL"),
    ("HOENN_GRANITE_CAVE", 2, 29, 12, "X_DEFENSE"),
    ("HOENN_GRANITE_CAVE", 3, 13, 3, "SUPER_POTION"),
    ("HOENN_GRANITE_CAVE", 3, 15, 11, "EVERSTONE"),
    # Jagged Pass: between Expert Shelby and Hiker Eric
    ("HOENN_JAGGED_PASS", None, 15, 8, "FULL_HEAL"),
    # Shoal Cave: the Ice room's north-west corner (off the ice)
    ("HOENN_SHOAL_CAVE", 4, 4, 7, "ICE_HEAL"),
    # Cave of Origin: 1F north-east of the way down; B1F by the north stairs
    ("HOENN_CAVE_OF_ORIGIN", 1, 14, 16, "X_ATTACK"),
    ("HOENN_CAVE_OF_ORIGIN", 2, 11, 6, "REVIVE"),
]
PATCH = [   # (someone already on the map gets more to their event)
    # 12-15: feeding in Hoenn is ORAS's (src/pokemon/contest.py): no sheen, a block is refused only once its conditions are full
    ("LILYCOVE_CITY", None, "pokeblock_house", "Pok\u00e9block Master",
     {"lines": ["Pok\u00e9block Master: Travelling alone at your age? Good for you! Let me teach you about Pok\u00e9blocks.",
                "Each colour raises one condition: red Cool, blue Beauty, pink Cute, green Smart, yellow Tough.",
                "A Pok\u00e9mon can eat as many as you like, until that condition can't go any higher.",
                "Here, one of each to start you off."],
      "done": ["Pok\u00e9block Master: Feed the colour that matches the Contest you're entering!"]}),
    # H5 (Jordan 11-23, DECISIONS #3): every HM from ORAS's giver, no more HMs on badges (src/world/hms.py)
    ("RUSTBORO_CITY", None, "cut_house", "Cutter",
     {"lines": ["That look in your eye, the way you move... you're a skilled Trainer, I can tell!",
                "Here, take this HM. A Pokemon that knows Cut can clear skinny trees. You'll need the Stone Badge to use it out here."],
      "gift_item": {"HM_CUT": 1}, "flag": "got_cut_hoenn",
      "done": ["Cutter: When Rustboro was growing, my Pokemon cut a path for every new house."]}),
    ("PETALBURG_CITY", None, "wally_home", "Wally's father",
     {"requires": ["has_balance_badge"],
      "fail": ["You're the one who went catching Pokemon with Wally! Thank you.",
               "He's been frail since he was a baby, so we sent him to stay with family in Verdanturf. The air there is cleaner."],
      "lines": ["You beat your father at his own Gym? Wally would be so proud of you.",
                "Please, take this. It's Surf: with it your Pokemon can carry you across the water."],
      "gift_item": {"HM_SURF": 1}, "flag": "got_surf_hoenn",
      "done": ["Wally's father: Wally writes to us about you. Go see the world!"]}),
    ("MOSSDEEP_CITY", None, "steven", "Steven",
     {"requires": ["has_mind_badge"],
      "fail": ["Steven: Mossdeep's Gym Leaders are twins. They battle as one. Win, and come and see me."],
      "lines": ["Steven: You beat Tate and Liza! Then you're ready for this. It's Dive: it takes your Pokemon down into the deep sea.",
                "Steven: The cavern under the sea between Mossdeep and Sootopolis... Dive down from Route 128, and be careful."],
      "gift_item": {"HM_DIVE": 1}, "flag": "got_dive_hoenn",
      "done": ["Steven: Dive down from Route 128. The cavern under the sea is where they've gone."]}),
    # Petalburg Woods: ORAS's Devon researcher gives the Exp. Share; ours retired it, so a Lucky Egg (as Kanto; #22)
    ("HOENN_PETALBURG_WOODS", None, None, "Devon researcher",
     {"lines": ["I came looking for Shroomish, and that thug came after my papers! Thank you for stepping in.",
                "Here, take this. A Pokemon holding it learns faster from every battle."],
      "gift_item": {"LUCKY_EGG": 1}, "flag": "got_lucky_egg_hoenn",
      "done": ["Devon researcher: Thanks again! I'll get these papers back to the company safe and sound."]}),
]
FLOOR_POOLS = [   # (a seabed with its own wild list: ORAS's Route 128 seaweed has Corsola, the shared underwater list doesn't)
    ("HOENN_ROUTE_128", 1, "HOENN_ROUTE_128_DIVE_PERCENTAGES"),
]
DOUBLES = [   # (a pair's person-event battles, written into emerald.py: real doubles, as every ORAS pair; #5)
    ("HOENN_ROUTE_111", "Interviewers Gabby & Ty"),
    ("HOENN_ROUTE_118", "Interviewers Gabby & Ty"),
]
LISTS = [
    # Granite Cave (H5): ORAS's Steven gives TM Steel Wing for the Letter (shown once the letter talk is done)
    ("HOENN_GRANITE_CAVE", 0, None, 7, 8, ["Steven's Steel Wing"]),
    # Rusturf Tunnel: Wanda's boyfriend digs out the Aggronite once the tunnel is cleared (ORAS)
    ("HOENN_RUSTURF_TUNNEL", None, None, 23, 5, ["AGGRONITE"]),
    # Littleroot: after the Delta Episode Mom has your version's Lati stone (ORAS: Latiasite in Omega Ruby, Latiosite in
    # Alpha Sapphire; the options' hoenn_version conditions pick)
    ("LITTLEROOT_TOWN", None, "home", 2, 6, ["Mom's news", "Mom", "Mom's Second Stone"]),   # (H5: Mom's news starts the Delta Episode)
]


# ---- H7 (Jordan 11-24, DECISIONS #25): Emerald's people still missing on the routes and in the caves, on Emerald's own
# tiles, in our own words (their looks: Emerald's sprite at the tile, dungeon_sprites.json "figures", written by
# kanto_handoff/hoenn_rom_tools/h_h7_data.py). The route buildings themselves (the Seashore House, the Cycling Road
# gates, the Safari Zone gate, Mt. Chimney's cable car station) are rooms in emerald.py (h_h7_rooms.py).
def _say(text, *lines, **more):
    return dict({"text": text, "action": "EVENT", "event": {"lines": list(lines)}}, **more)


_R110_GRUNTS = ["oceanic_museum_cleared", "not:mt_chimney_boss_defeated"]   # (as the three already there)
_INVASION = ["badge_mind_earned", "not:space_center_cleared"]                 # (as the Space Center's notice)
PEOPLE += [
    # Route 109: Mr. Briney at the end of the beach, where his boat ties up once he has sailed you to Slateport
    ("HOENN_ROUTE_109", None, None, 21, 24, _say("Mr. Briney", "Mr. Briney: Ahoy! Peeko and I tie up here when we bring folk to Slateport.",
                                                 "Mr. Briney: Fine sailing weather today, isn't it? Peeko loves a day at the beach!", condition="met_steven")),
    # Route 110: the low road's walkers, the Cycling Road's riders (on the deck, floor 1), its judge by the ramp, and the
    # two grunts the first three stood with
    ("HOENN_ROUTE_110", 0, None, 17, 90, _say("Undecided camper", "Race along the Cycling Road straight to Mauville, or stroll the low road under it? I can't decide!")),
    ("HOENN_ROUTE_110", 1, None, 29, 79, _say("Trick rider", "Learn a few Bike tricks and riding gets even more fun. Some places you can only reach with the right moves!")),
    ("HOENN_ROUTE_110", 0, None, 14, 69, _say("Strolling lady", "I don't have a Bike, so I'm taking a nice slow walk along the low road.")),
    ("HOENN_ROUTE_110", 1, None, 9, 57, _say("Bike fan", "Hey, that Bike's from Rydel's shop, isn't it? His name's right there on the frame!")),
    ("HOENN_ROUTE_110", 0, None, 10, 11, _say("Old man", "Two roads, one up above and one down below. One for people, one for Pokémon. Maybe that's how it should be.")),
    ("HOENN_ROUTE_110", 1, None, 27, 24, _say("Long-haired rider", "See how my hair streams out behind me when I ride? I grew it long just for that!")),
    ("HOENN_ROUTE_110", 0, None, 15, 7, _say("Boy", "Wouldn't it be great to zoom down the Cycling Road at full speed?")),
    ("HOENN_ROUTE_110", 0, None, 27, 92, _say("Cycling Road judge", "This is the Seaside Cycling Road! Ride from Slateport to Mauville as fast as you can, and try not to bump into anyone.")),
    ("HOENN_ROUTE_110", 0, None, 8, 83, _say("Rowdy grunt", "I can't wait to get to Slateport and stir up some trouble!", condition=_R110_GRUNTS)),
    ("HOENN_ROUTE_110", 0, None, 8, 82, _say("Silent grunt", "...Hmph. Keep walking, kid.", condition=_R110_GRUNTS)),
    # Mossdeep's Space Center: the two launch scientists on 1F; on 2F the grunt by the leader, while the team is inside
    ("HOENN_SPACE_CENTER", 0, None, 7, 2, _say("Launch scientist", "The next rocket launch is coming up soon! Every launch so far has gone up safely.")),
    ("HOENN_SPACE_CENTER", 0, None, 2, 2, _say("Launch engineer", "A rocket launch has to be perfect. Not even the tiniest mistake is allowed!")),
    ("HOENN_SPACE_CENTER", 1, None, 0, 8, _say("Fuel thief grunt", "Grunt: We came all this way for the rocket fuel, and you get in our way again!", condition=_INVASION)),
]
# (Mt. Chimney's south end: Emerald's other-team grunt stands where the Lava Cookie lady sells, until the fight is over;
# then she is back. The person on the tile becomes the pair, one at a time)
SET = [
    # (12-15: Pacifidlog's watcher says when Mirage Island is out, as Emerald's does)
    ("PACIFIDLOG_TOWN", None, "mirage_house", 9, 4, [
        _say("Mirage watcher", "I look for Mirage Island every day. I can't see it today...", condition="not:mirage_island:today"),
        _say("Mirage watcher", "Look, out to sea! I can see Mirage Island today!", condition="mirage_island:today")]),
    ("HOENN_MT_CHIMNEY", None, None, 19, 39, [
        _say("Worried grunt", "If they make more land, where will all the Water Pokémon live?", condition="not:mt_chimney_boss_defeated"),
        {"text": "Lava Cookie lady", "action": "SHOP", "stock": ["LAVA_COOKIE"], "condition": "mt_chimney_boss_defeated"}]),
]
# The Seashore House (ORAS: "battling all the Trainers in the building", six Soda Pop from Mr. Sea): the five ORAS
# trainers oras_fill stood on the beach go inside, on Emerald's three trainer tiles and two more of the room's; each one
# beaten sets its flag (hoenn_oras.json "victory_flag"), Mr. Sea's challenge counts them (h_h7_rooms.py MR_SEA)
ROOM_TRAINERS = [   # (area, room, [(name, x, y, how they move, the beach tile's own ground they leave)])
    ("HOENN_ROUTE_109", "seashore_house", [
        ("Sailor Dwayne", 2, 3, {"m": "face", "d": "d", "s": 2}, "="),
        ("Beauty Johanna", 10, 5, {"m": "look", "d": "lr", "s": 2}, "="),
        ("Delinquent Destinee", 4, 7, {"m": "face", "d": "d", "s": 2}, "="),
        ("Street Thug Blair", 12, 7, {"m": "face", "d": "l", "s": 2}, "="),
        ("Tuber Simon", 14, 9, {"m": "face", "d": "l", "s": 2}, "o")]),
]
DROP = [   # (someone oras_fill stood on a map who is now elsewhere: area, floor, text, the tile's own ground)
    ("MOSSDEEP_CITY", None, "Battle Courtney", "."),   # (12-15: their battle is in the Space Center; nothing stood here)
    ("MOSSDEEP_CITY", None, "Battle Matt", "."),
    ("HOENN_ROUTE_109", None, "SODA POP", "="),   # (ORAS's six Soda Pop are Mr. Sea's prize, not a ball on the beach)
]


def _h7(maps):
    for key, floor, room, x, y, people in SET:
        m = maps.get(key)
        p = _part(m, floor, room) if m else None
        i = _at(p, x, y) if p else None
        if i is None:
            print(ascii(f"  hoenn_canon: nobody stands on {key} {x},{y} to set"))
            continue
        p["people"][i] = list(people)
    for key, floor, text, ground in DROP:
        m = maps.get(key)
        p = _part(m, floor, None) if m else None
        if not p:
            continue
        spots = [(cx, cy) for cy, r in enumerate(p["art"]) for cx, c in enumerate(r) if c == "N"]
        ppl = list(p.get("people") or [])
        at = [n for n, q in enumerate(ppl) if (q if isinstance(q, str) else (q or {}).get("text") if isinstance(q, dict) else None) == text]
        if not at or at[0] >= len(spots):
            print(ascii(f"  hoenn_canon: no {text} on {key} to take away"))
            continue
        x, y = spots[at[0]]
        rows = [list(r) for r in p["art"]]
        rows[y][x] = ground
        p["art"] = ["".join(r) for r in rows]
        p["people"] = ppl[:at[0]] + ppl[at[0] + 1:]
        (p.get("moves") or {}).pop(f"{x},{y}", None)
    for key, room, moves in ROOM_TRAINERS:
        m = maps.get(key)
        if not m or room not in (m.get("rooms") or {}):
            continue
        f = _part(m, None, None)
        rows = [list(r) for r in f["art"]]
        spots = [(cx, cy) for cy, r in enumerate(rows) for cx, c in enumerate(r) if c == "X"]
        names = list(f.get("trainer_spots") or [])
        keep = []
        for xy, n in zip(spots, names):
            hit = next((t for t in moves if t[0] == n), None)
            if hit:
                rows[xy[1]][xy[0]] = hit[4]
                (f.get("moves") or {}).pop(f"{xy[0]},{xy[1]}", None)
            else:
                keep.append(n)
        left = {t[0] for t in moves} - set(names)
        if left:
            print(ascii(f"  hoenn_canon: {key}: not on the map to move inside: {sorted(left)}"))
        f["art"] = ["".join(r) for r in rows]
        f["trainer_spots"] = keep + names[len(spots):]
        _F._put(m["rooms"][room], "X", "trainer_spots", [[x, y, n, spec] for n, x, y, spec, _g in moves if n not in left])


def _slateport_sub(maps):
    """H5 (ORAS): two grunts hold you up at Slateport's harbour while the sub is stolen - Mightyena Lv 36, then Numel /
    Carvanha with Golbat Lv 34, by version (hoenn.py applies "team_by_version" to a villain's battle)."""
    m = maps.get("SLATEPORT_CITY")
    for sc in (m or {}).get("scenes") or []:
        cast = sc.get("cast") or []
        g = next((c for c in cast if ((c.get("event") or {}).get("battle") or {}).get("name") == "Team Grunt (harbour)"), None)
        if g is None or len(cast) > 2:
            continue
        b = g["event"]["battle"]
        b.update(team=[262], levels=[36], team_by_version={"OMEGA_RUBY": [262], "ALPHA_SAPPHIRE": [262]})
        import copy
        g2 = copy.deepcopy(g)
        g2["lines"] = ["Grunt: And me! You're not getting past either of us!"]
        g2["event"]["flag"] = "slateport_sub_grunt_2"
        g2["event"]["battle"].update(name="Team Grunt (harbour 2)", team=[322, 42], levels=[34, 34],
                                     team_by_version={"OMEGA_RUBY": [322, 42], "ALPHA_SAPPHIRE": [318, 42]})
        g2["event"]["battle"]["dialogue"] = {"player_won": ["Grunt: Too late! The sub's already gone!"]}
        b["dialogue"] = {"player_won": ["Grunt: Hmph. My partner will deal with you!"]}
        cast.append(g2)


def _museum_queue(maps):
    """H5 (hoenn_gates #14): the Grunts' queue reaches the Oceanic Museum's door, as Emerald's (its head stands below the
    door at 31,27); ours stopped at x 29, so row 27 let you walk round it and in before seeing the Shipyard."""
    m = maps.get("SLATEPORT_CITY")
    bar = (m or {}).get("barred") or []
    like = next((b for b in bar if "butt in" in str(b.get("lines"))), None)
    if like is None:
        return
    import copy
    taken = {tuple(t) for b in bar for t in b.get("tiles") or []}
    for (x, y), line in (((30, 27), "Grunt: The Boss said wait for the signal. So I'm waiting. In line."),
                         ((31, 27), "Grunt: First in line! Nobody gets in before me!")):
        if (x, y) not in taken:
            b = copy.deepcopy(like)
            b.update(tiles=[[x, y]], face="u", lines=[line])
            bar.append(b)


# Every TV in Hoenn's houses: Emerald's own (behaviour 0x86 in the game file, kanto_handoff/hoenn_rom_tools em/*.json),
# (area, room, x, y) in our rooms. Not built here: Emerald maps 18_0 and 2_1
# and three Frontier lounges (26_45, 26_47, 26_52).
TVS = [("LITTLEROOT_TOWN", "home", 4, 4), ("LITTLEROOT_TOWN", "home_2", 4, 1), ("LITTLEROOT_TOWN", "rival", 6, 4),
       ("LITTLEROOT_TOWN", "rival_2", 4, 1), ("PETALBURG_CITY", "wally_home", 2, 1), ("RUSTBORO_CITY", "trade_house", 3, 1),
       ("RUSTBORO_CITY", "school_house", 8, 1), ("RUSTBORO_CITY", "nickname_house", 8, 1), ("DEWFORD_TOWN", "island_house", 5, 1),
       ("DEWFORD_TOWN", "hall", 9, 1), ("SLATEPORT_CITY", "nature_house", 2, 1), ("MAUVILLE_CITY", "rock_smash_house", 2, 1),
       ("VERDANTURF_TOWN", "friend_house", 2, 1), ("HOENN_ROUTE_111", "rest_house", 5, 1), ("FALLARBOR_TOWN", "reminder_house", 2, 1),
       ("HOENN_ROUTE_114", "fossil_house", 9, 1), ("LAVARIDGE_TOWN", "egg_house", 5, 1),
       ("FORTREE_CITY_UPPER", "hidden_power_house", 6, 1), ("FORTREE_CITY_UPPER", "wingull_house", 6, 1),
       ("LILYCOVE_CITY", "motel", 10, 1), ("LILYCOVE_CITY", "pokeblock_house", 2, 1), ("LILYCOVE_CITY", "move_deleter", 2, 1),
       ("LILYCOVE_CITY", "fan_club", 8, 1), ("HOENN_ROUTE_123", "berry_master", 2, 1), ("MOSSDEEP_CITY", "block_house", 2, 1),
       ("MOSSDEEP_CITY", "rod_house", 2, 1), ("PACIFIDLOG_TOWN", "friend_house", 7, 1), ("PACIFIDLOG_TOWN", "sky_house", 7, 1),
       ("SOOTOPOLIS_CITY", "brick_house", 7, 1), ("SOOTOPOLIS_CITY", "ruin_house", 7, 1), ("SOOTOPOLIS_CITY", "crater_house", 7, 1),
       ("SOOTOPOLIS_CITY", "old_trainer", 7, 1), ("HOENN_BATTLE_FRONTIER", "lounge_trade", 4, 2),
       ("HOENN_BATTLE_FRONTIER", "lounge_tutors", 4, 2), ("HOENN_BATTLE_FRONTIER", "lounge_bet", 4, 2),
       ("HOENN_BATTLE_FRONTIER", "lounge_breeder", 4, 2), ("HOENN_BATTLE_FRONTIER", "lounge_whisper", 4, 2),
       ("HOENN_BATTLE_FRONTIER", "lounge_news", 6, 1)]
TV_LINE = "It's a TV."


def _tvs(maps):
    """Hoenn G13e (12-14): every TV shows Emerald's TV shows (src/world/hoenn_tv.py) - the outbreak news first while there
    is one (Dev Map clean-hoenn-main-swarm-tv: once only your house's TV). Each TV becomes a sign ('!', its line in reading
    order) that runs the show."""
    for area, rk, x, y in TVS:
        room = (((maps.get(area) or {}).get("rooms") or {}).get(rk))
        if not room or room["art"][y][x] != "c":
            continue
        room["art"][y] = room["art"][y][:x] + "!" + room["art"][y][x + 1:]
        spots = [(cx, cy) for cy, row in enumerate(room["art"]) for cx, c in enumerate(row) if c == "!"]
        signs = room.setdefault("signs", [])
        signs.insert(spots.index((x, y)), [TV_LINE])
        room.setdefault("sign_events", {})[f"{x},{y}"] = {"text": "TV", "action": "EVENT",
                                                         "event": {"world": "hoenn_tv", "tv": f"{area}:{rk}"}}


# Hoenn G9 part 2 (12-14): Omega Ruby / Alpha Sapphire's four Contest Halls. Lilycove keeps Emerald's own lobby; Slateport,
# Verdanturf and Fallarbor (Emerald's Battle Tents stand there) get the same lobby (Ruby and Sapphire built all four halls
# from Lilycove's: Emerald map 13_4), reached by the Contest Hall guide at the Tent's counter. Each lobby: the reception
# (the town's Contest Hall), a few visitors in our own words, and by the door the fans who wait after a contest with gifts
# (src/world/spectacular.py). The Lilycove lobby's doors up to its stage hall stay Lilycove's own.
HALL_FOLK = {
    "SLATEPORT_CITY": {"14,2": "Prize desk",
                       "3,4": ("Sailor fan", "I sail back to Slateport for every Contest. The sea air makes the Water types sparkle!"),
                       "8,7": ("Market shopper", "I bought a scarf at the market for my Pokemon. If it matches the Contest, the audience loves it!"),
                       "23,8": ("Combo coach", "Some moves follow others well. Use the right one next turn and the audience gives you three more hearts!"),
                       "26,5": ("Shy entrant", "Normal Rank first... then Super, Hyper and Master. One win at a time!")},
    "VERDANTURF_TOWN": {"14,2": "Prize desk",
                        "3,4": ("Wind lover", "The wind here is so gentle. My Pokemon's coat stays beautiful all day."),
                        "8,7": ("Repeat watcher", "Using the same move twice in a row? The audience gets bored and you lose a heart!"),
                        "23,8": ("Mega dreamer", "When the audience is wildly excited, a Pokemon holding its Mega Stone Mega Evolves on stage!"),
                        "26,5": ("Quiet grandpa", "I come to watch the young ones. Every Contest is a little festival.")},
    "FALLARBOR_TOWN": {"14,2": "Prize desk",
                       "3,4": ("Ash-dusted girl", "The volcanic ash got on my Pokemon's fur... a little grooming and it's Contest-ready!"),
                       "8,7": ("Startle survivor", "Some moves startle the Pokemon that went before them. Going last can be scary!"),
                       "23,8": ("Order thinker", "The best appeal last turn goes first next turn. Some moves change the order, too."),
                       "26,5": ("Professor's helper", "Prof. Cozmo says even meteorites look pretty under the stage lights.")},
}
HALL_FAN = (13, 10)
HALL_COSPLAY = (5, 10)
HALL_BLENDERS = ((23, 5), (27, 5), (23, 9), (27, 9))


def _contest_halls(maps):
    import copy
    lily = ((maps.get("LILYCOVE_CITY") or {}).get("rooms") or {}).get("contest_lobby")
    if not lily:
        return
    fan = {"text": "Fans", "action": "EVENT", "event": {"world": "spectacular", "fans": True, "lines": []},
           "condition": ["world:spectacular:fans"]}
    for key, folk in HALL_FOLK.items():
        m = maps.get(key)
        tent = ((m or {}).get("rooms") or {}).get("tent")
        if not tent:
            continue
        old = [(x, y) for y, r in enumerate(lily["art"]) for x, c in enumerate(r) if c == "N"]
        old_people = dict(zip(old, lily["people"]))
        room = copy.deepcopy(lily)
        rows = [list(r) for r in room["art"]]
        people, moves = [], {}
        for (x, y) in old:
            k = f"{x},{y}"
            if k in folk or (x, y) == (15, 2):
                who = folk.get(k)
                if (x, y) == (15, 2):
                    who = "door:contest"
                elif who == "Prize desk":
                    who = old_people[(x, y)]
                else:
                    who = {"text": who[0], "action": "EVENT", "event": {"lines": [who[1]]}}
                people.append(who)
                if k in lily.get("moves", {}):
                    moves[k] = lily["moves"][k]
            else:
                rows[y][x] = "."   # (every visitor's spot in 13_4 is open floor in Emerald: checked 12-14)
        for y, r in enumerate(rows):   # (the doors up to Lilycove's stage hall: not in these towns)
            for x, c in enumerate(r):
                if c == "<":
                    rows[y][x] = "c"
        room["art"] = ["".join(r) for r in rows]
        room["people"], room["moves"] = people, moves
        room["exits"] = {"n": tent["exits"]["n"]}
        room["title"] = "Contest Hall"
        m["rooms"]["contest_lobby"] = room
        tent["people"] = [{"text": "Contest Hall guide", "action": "EVENT",
                           "event": {"world": "spectacular", "lobby": "contest_lobby",
                                     "lines": ["The Contest Hall is right through here. Good luck on stage!"]}}
                          if q == "door:contest" else q for q in tent["people"]]
    for key in list(HALL_FOLK) + ["LILYCOVE_CITY"]:
        room = (((maps.get(key) or {}).get("rooms") or {}).get("contest_lobby"))
        if room:
            _F._put(room, "N", "people", [[HALL_FAN[0], HALL_FAN[1], dict(fan)]])
            # (G9 part 4: the Berry Blenders on the lobby's four tables - each a sign that starts the Blender)
            for bx, by in HALL_BLENDERS:
                if room["art"][by][bx] != "c":
                    continue
                room["art"][by] = room["art"][by][:bx] + "!" + room["art"][by][bx + 1:]
                spots = [(cx, cy) for cy, row in enumerate(room["art"]) for cx, c in enumerate(row) if c == "!"]
                room.setdefault("signs", []).insert(spots.index((bx, by)), ["A Berry Blender. Blend Berries with the people here!"])
                room.setdefault("sign_events", {})[f"{bx},{by}"] = {"text": "Berry Blender", "action": "EVENT",
                                                                     "event": {"world": "spectacular", "blender": True}}
            # (G9 part 3: Cosplay Pikachu - its giver after your first contest, then the Breeder who changes its costume)
            _F._put(room, "N", "people", [[HALL_COSPLAY[0], HALL_COSPLAY[1], [
                {"text": "Pikachu lover", "action": "EVENT", "event": {"world": "spectacular", "cosplay": "gift", "lines": []},
                 "condition": ["world:spectacular:cosplay_gift"]},
                {"text": "Costume Breeder", "action": "EVENT", "event": {"world": "spectacular", "cosplay": "change", "lines": []},
                 "condition": ["world:spectacular:cosplay_owner"]}]]])



def _emerald_paths(maps):
    """H7 layout review (Jordan 11-24): ground you can walk in Emerald that was wall in ours.
    - Routes 111 and 115: the mountain tops past Emerald's muddy slopes ('7': up them on the Bicycle) - "a bike path up to
      the mountaintop";
    - Rustboro: the path along the south-east fence, "a walk path from the route to the south": it meets Route 104's top
      edge at x 33 (Emerald's map join), so both maps get that edge tile.
    The tiles come from hlayout_review (Emerald open and reachable, ours wall): dev/builders/data/h7_emerald_paths.json."""
    import os as _os
    p = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "..", "data", "h7_emerald_paths.json")
    tiles = json.load(open(p, encoding="utf-8"))
    for key, spots in tiles.items():
        m = maps.get(key)
        if not m:
            continue
        part = m["floors"][0] if m.get("floors") else m
        art = [list(r) for r in part["art"]]
        for x, y in spots:
            if art[y][x] == "c":
                art[y][x] = "."
        part["art"] = ["".join(r) for r in art]
    for key, (x, y), ch, other, to in (("RUSTBORO_CITY", (33, 59), "v", "HOENN_ROUTE_104", (33, 0)),
                                       ("HOENN_ROUTE_104", (33, 0), "^", "RUSTBORO_CITY", (33, 59))):
        m = maps.get(key)
        if not m:
            continue
        part = m["floors"][0] if m.get("floors") else m
        if part.get("exits", {}).get(ch) != other:
            print(ascii(f"  hoenn_canon: {key} has no {ch!r} exit to {other}: path link left out"))
            continue
        row = list(part["art"][y])
        row[x] = ch
        part["art"][y] = "".join(row)
        part.setdefault("edge_to", {})[f"{x},{y}"] = list(to)
        if key == "RUSTBORO_CITY":
            part["split"] = True   # (the path is its own part, fenced off from the town: reached from Route 104 only, as in Emerald)


# Lavaridge Gym (Emerald 4.1 / 4.2): a warp there is two-way only as a place to land. On 1F only the sand pits drop you
# (behaviour 0x68), on B1F only the vents send you up (0x29); the rest of the warps are where the other floor's pit or
# vent sets you down. Found by the Hoenn playthrough (H8, 11-24): the tile inside the door (13,17) dropped you straight to
# B1F, onto a Kindler. Read from em/4_1.json and em/4_2.json (tile [3] = behaviour).
_LAVARIDGE_LANDINGS = {"gym": [(3, 6), (4, 16), (4, 18), (13, 17)],
                       "gym_2": [(2, 15), (3, 10), (3, 14), (5, 2), (5, 6), (5, 9), (8, 6), (10, 6), (14, 6)]}
_LAVARIDGE_SOLID = {("gym", 4, 16)}   # (Emerald's collision bit: solid)


def _lavaridge_pads(maps):
    rooms = (maps.get("LAVARIDGE_TOWN") or {}).get("rooms") or {}
    for name, spots in _LAVARIDGE_LANDINGS.items():
        r = rooms.get(name)
        if not r:
            continue
        art = [list(row) for row in r["art"]]
        for x, y in spots:
            r.get("links", {}).pop(f"{x},{y}", None)
            if art[y][x] == "1":
                art[y][x] = "c" if (name, x, y) in _LAVARIDGE_SOLID else "."
        r["art"] = ["".join(row) for row in art]


def _route110_grunts(maps):
    """H8 (11-24, the Hoenn playthrough): the five grunts on Route 110 after the Museum stood across the walking path north
    (x 7-10, rows 82-83), so without the Bicycle there was no way to Mauville. They stand in a file along the west wall
    now (the same order, so each keeps their words), looking at the path."""
    m = maps.get("HOENN_ROUTE_110")
    if not m or not m.get("floors"):
        return
    f = m["floors"][0]
    old = [(8, 82), (7, 83), (8, 83), (9, 83), (10, 83)]
    new = [(7, 80), (7, 81), (7, 82), (7, 83), (7, 84)]
    art = [list(r) for r in f["art"]]
    if any(art[y][x] != "N" for x, y in old) or any(art[y][x] not in ".N" for x, y in new):
        print("  hoenn_canon: Route 110's grunts are not where they were: left as they are")
        return
    for x, y in old:
        art[y][x] = "."
    for x, y in new:
        art[y][x] = "N"
    f["art"] = ["".join(r) for r in art]
    mv = f.setdefault("moves", {})
    for x, y in old:
        mv.pop(f"{x},{y}", None)
    for x, y in new:
        mv[f"{x},{y}"] = {"m": "face", "d": "r"}


def _slateport_dock(maps):
    """H8 (11-24): the Grunts' queue at the Oceanic Museum steps aside once you have been to the Shipyard
    (slateport_saw_dock, as ORAS: Captain Stern isn't there, he's at the Museum), but nothing set that flag, so the Museum
    could never be entered. Dock tells you, as you come in, and sets it."""
    r = ((maps.get("SLATEPORT_CITY") or {}).get("rooms") or {}).get("shipyard")
    if not r:
        return
    r.setdefault("scenes", []).append(
        {"who": "Dock", "trigger": "enter", "condition": "not:oceanic_museum_cleared", "flag": "slateport_saw_dock",
         "lines": ["Dock: Captain Stern? He went over to the Oceanic Museum.",
                   "Dock: There's a long line of strange-looking people outside it, though. Take care!"]})


def _rusturf_west(maps):
    """H8 (11-24): Rusturf Tunnel has two ways in from Route 116; the thief with the Devon Parts is in the west half (its
    rocks shut the east half off till Rock Smash). The Journal's Devon Parts mission leads to the west way in, then to the
    thief: this shout, as you reach the west half, marks that you're there (rusturf_west_reached)."""
    m = maps.get("HOENN_RUSTURF_TUNNEL")
    if not m:
        return
    part = m["floors"][0] if m.get("floors") else m
    part.setdefault("scenes", []).append(
        {"trigger": {"zone": [3, 1, 23, 10]}, "condition": "not:rusturf_rescued", "flag": "rusturf_west_reached", "cast": [],
         "call": ["Grunt: Hey! Don't come any closer! These Devon Parts are mine now!"]})


_STRAYS = [("RUSTBORO_CITY", "devon", (14, 0)), ("SOOTOPOLIS_CITY", "gym_2", (11, 21)),
           ("HOENN_ROUTE_112", None, (11, 35))]   # (None: the map itself: above Fiery Path's mouth)


def _stray_tiles(maps):
    """H8 (11-24): a lone floor tile beside a room's stairs, with nothing else round it, is where you came down: Devon's
    1F (14,0) above its stairs, Sootopolis Gym B1F (11,21) above its way up - stuck there, no way to walk on. Wall."""
    for key, room, (x, y) in _STRAYS:
        m = maps.get(key) or {}
        r = (m.get("rooms") or {}).get(room) if room else ((m.get("floors") or [m])[0] if m else None)
        if r and r["art"][y][x] == ".":
            row = list(r["art"][y])
            row[x] = "c"
            r["art"][y] = "".join(row)


def _r112_cable_side(maps):
    """H8 (11-24): Route 112's Cable Car stands on its south side; its north end (Jagged Pass, the way down from Route
    111's north) joins it only through Fiery Path. Coming back from Meteor Falls you are on the north end, so the
    Journal's Mt. Chimney mission leads through Fiery Path first, till you're on the south side (this flag)."""
    m = maps.get("HOENN_ROUTE_112")
    if not m:
        return
    part = m["floors"][0] if m.get("floors") else m
    part.setdefault("scenes", []).append(
        {"trigger": {"zone": [0, 20, 39, 59]}, "condition": "meteor_falls_cleared", "flag": "r112_cable_side", "cast": []})


def _r112_no_battles(maps):
    """12-15: Route 112's two battling grunts were in no game (Emerald and ORAS: only the two who block the Cable Car,
    who stay); out of the area data too, where they were the pool's last, so nobody else's beaten mark moves."""
    m = maps.get("HOENN_ROUTE_112")
    if not m:
        return
    rows = [list(r) for r in m["art"]]
    spots = [(x, y) for y, r in enumerate(rows) for x, c in enumerate(r) if c == "X"]
    keep = []
    for (x, y), n in zip(spots, list(m.get("trainer_spots") or [])):
        if n in ("Team Magma Grunt", "Team Aqua Grunt"):
            rows[y][x] = "."
            (m.get("moves") or {}).pop(f"{x},{y}", None)
        else:
            keep.append(n)
    m["art"] = ["".join(r) for r in rows]
    m["trainer_spots"] = keep


def _fortree_gym_side(maps):
    """H8 (11-24): Fortree's ground is in parts joined by the tree-top walkways (FORTREE_CITY_UPPER); Winona's Gym stands
    in the part under the ladder at 25,6. The Journal's Feather Badge mission leads to that ladder on the walkways till
    you're down beside the Gym (this flag)."""
    m = maps.get("FORTREE_CITY")
    if m:
        m.setdefault("scenes", []).append({"trigger": {"zone": [17, 7, 26, 13]}, "flag": "fortree_gym_side", "cast": []})
        m["scenes"].append({"trigger": {"zone": [32, 7, 39, 10]}, "flag": "fortree_east_side", "cast": []})   # (the part by the way east, to Route 120)


def _sootopolis_wallace(maps):
    """H8 (11-24): Wallace stands in the Cave of Origin's mouth till you've met him (his scene as you come into
    Sootopolis); once the cave is cleared he is never in the way, whichever way you came (else, out of the cave, you are
    shut in on its doorstep)."""
    for b in (maps.get("SOOTOPOLIS_CITY") or {}).get("barred") or []:
        if [31, 17] in b.get("tiles", []) and (b.get("until") or {}).get("flag_condition") == "sootopolis_wallace_met":
            b.pop("until")
            b["until_any"] = [{"flag_condition": "sootopolis_wallace_met"}, {"flag_condition": "cave_of_origin_cleared"}]


def _seafloor_lookout(maps):
    """H8 (11-24): the Seafloor Cavern's lookout stood in the only way on (the passage at 10,1), with nothing to do but
    talk - so the cavern couldn't be crossed. He battles you now, and is gone once beaten (the team's Lv 36-38, as the
    cavern's own grunts)."""
    m = maps.get("HOENN_SEAFLOOR_CAVERN")
    f = (m or {}).get("floors", [None])[0] if m else None
    for p in (f or {}).get("people") or []:
        if isinstance(p, dict) and p.get("text") == "Lookout grunt":
            p["condition"] = ["not:seafloor_cavern_cleared", "not:seafloor_lookout_beaten"]
            p["event"] = {"lines": ["Hey! How did you get down here without a sub?!", "Nobody gets past me!"],
                          "flag": "seafloor_lookout_beaten",
                          "battle": {"name": "Team Grunt (lookout)", "class": "ROCKET", "villain": "grunt",
                                     "sprite": "magma_grunt.png", "team": [262, 42], "levels": [36, 38], "rewards": {"balls": 3},
                                     "team_by_version": {"OMEGA_RUBY": [262, 324], "ALPHA_SAPPHIRE": [262, 319]},
                                     "dialogue": {"player_won": ["Grunt: Gah! Fine, go on in... The Boss will finish you!"]}}}


def _devon_chase(maps):
    """H8 (11-24): the grunt running off with the Devon Parts as you leave Roxanne's Gym (ORAS) is how you hear they
    were stolen: it sets the Devon Parts mission's flag too (else it waits till you talk to Devon Corp, Jordan 11-05)."""
    for sc in (maps.get("RUSTBORO_CITY") or {}).get("scenes") or []:
        if sc.get("flag") == "rustboro_devon_chase":
            sc["event"] = dict(sc.get("event") or {}, flag="heard_devon_parts_stolen")


# (Team Hideout: each version its own item balls, Jordan 11-24 Q13 - Omega Ruby's 8 + the Master Ball and Nugget, Alpha
#  Sapphire's 10, gated by "hoenn_version:" in hoenn_oras.json / hoenn_area_data.json; the 11-24 clean-up that dropped
#  Alpha Sapphire's spots is undone)


def _pyre_admin(maps):
    """Clean-up (11-24): at Mt. Pyre's summit the leader leaves the second admin (Courtney / Matt, the one you battle
    there) to deal with you - {admin_b}, not {admin} (Tabitha / Shelly)."""
    for f in (maps.get("HOENN_MT_PYRE") or {}).get("floors") or []:
        for sc in f.get("scenes") or []:
            for c in sc.get("cast") or []:
                c["lines"] = [l.replace("{admin}, deal with this child", "{admin_b}, deal with this child") for l in c.get("lines") or []]


def _woods_researcher(maps):
    """Clean-up (11-24): after the grunt, the Devon researcher walks up, thanks you and leaves - and his Lucky Egg (his own
    option, gone once he has left) could be missed. His scene now runs his option before he goes: the egg, every time."""
    m = maps.get("HOENN_PETALBURG_WOODS")
    for f in (m or {}).get("floors") or ([m] if m else []):
        for sc in f.get("scenes") or []:
            if sc.get("who") == "Devon researcher" and sc.get("flag") == "woods_researcher_left":
                sc["then"] = "talk"


_DUPES = [("MAUVILLE_CITY", None, {"TM060 U-TURN", "TM126 THUNDERBOLT"}), ("HOENN_ROUTE_111", 0, {"MACHO BRACE"})]


def _drop_dupes(maps):
    """Clean-up (11-24): ground items the overlay added beside a person's gift of the same (Mauville's U-turn and
    Thunderbolt TMs, Route 111's Macho Brace): their options are gone from hoenn_oras.json (h_oddities.py), their spots
    too. Plus two stray lines: the sandcastle girl offers nothing; the Trick House is open."""
    for key, floor, names in _DUPES:
        m = maps.get(key)
        if not m:
            continue
        f = m["floors"][floor] if floor is not None and m.get("floors") else m
        spots = [(x, y) for y, r in enumerate(f["art"]) for x, c in enumerate(r) if c == "N"]
        people = f.get("people") or []
        art = [list(r) for r in f["art"]]
        keep = []
        for (x, y), p in zip(spots, people):
            if isinstance(p, str) and p in names:
                art[y][x] = "."
                (f.get("moves") or {}).pop(f"{x},{y}", None)
            else:
                keep.append(p)
        f["people"] = keep + people[len(spots):]
        f["art"] = ["".join(r) for r in art]
    r109 = maps.get("HOENN_ROUTE_109")
    for f in (r109 or {}).get("floors") or ([r109] if r109 else []):
        for p in f.get("people") or []:
            if isinstance(p, dict) and p.get("text") == "Sandcastle girl":
                p["event"] = {"lines": ["We're building the biggest sandcastle on the whole beach!"]}
    r110 = maps.get("HOENN_ROUTE_110")
    for f in (r110 or {}).get("floors") or ([r110] if r110 else []):
        f["signs"] = [["TRICK HOUSE", "Puzzles inside! Can you reach the end?"] if s == ["TRICK HOUSE", "Under construction."] else s
                      for s in f.get("signs") or []]


def _mauville_slots(maps):
    """Hub / encyclopedia (11-24): Mauville Game Corner's slot machines (Emerald's 10.3: four rows of machines, two wide)
    were plain wall 'c', so walk_town._game_machine - an 'm' in a column of three or more, in a room with the Game Corner
    counter - never found one. They are 'm' now; the room is drawn from Emerald's picture, so the look is the same."""
    r = ((maps.get("MAUVILLE_CITY") or {}).get("rooms") or {}).get("game_corner")
    if not r:
        return
    art = [list(row) for row in r["art"]]
    for x0 in (2, 7, 14, 18):
        for y in range(6, 10):
            for x in (x0, x0 + 1):
                if art[y][x] == "c":
                    art[y][x] = "m"
    r["art"] = ["".join(row) for row in art]


def _coin_case(maps):
    """Encyclopedia (11-24): Hoenn had no Coin Case anywhere, and each region starts its own Bag, so Mauville's Game Corner
    (and the Frontier's) turned everyone away. Emerald hands it out in Mauville; here the Game Corner's Coin Case man
    gives one, once."""
    r = ((maps.get("MAUVILLE_CITY") or {}).get("rooms") or {}).get("game_corner")
    for p in (r or {}).get("people") or []:
        if isinstance(p, dict) and p.get("text") == "Coin Case man":
            p["event"] = {"lines": ["You need a Coin Case to play. Here, I've got a spare one!", "Keep your Coins safe in it!"],
                          "gift_item": {"COIN_CASE": 1}, "flag": "got_coin_case_hoenn",
                          "done": ["Coin Case man: Keep your Coins safe in that Coin Case!"]}


def _wally_victory_road(maps):
    """Jordan 11-24 (questions/HOENN.md #4, Emerald): after his battle, Wally stays at Victory Road, beside where he
    stopped you, with a word for you."""
    m = maps.get("HOENN_VICTORY_ROAD")
    if not m or not m.get("floors"):
        return
    _F._put(m["floors"][0], "N", "people", [[32, 8, {
        "text": "Wally ", "action": "EVENT", "condition": "defeated_wally_victory",
        "event": {"lines": ["Wally: {player_name}... I'm not giving up. I'll keep training until I can beat you!",
                            "Wally: Go on. The Pokemon League is waiting for you!"]}}]])


def _steven_meteor_falls(maps):
    """Jordan 11-24 (questions/HOENN.md #3, Emerald): Meteor Falls' hidden room (24.107, built as a room by h_h7_rooms.py)
    opens off 1F's north-west corner, and after the Champion Steven waits in it to battle you (Emerald's team and levels:
    Skarmory 77, Claydol 75, Aggron 76, Cradily 76, Armaldo 76, Metagross 78); once beaten he has gone on his way."""
    m = maps.get("HOENN_METEOR_FALLS")
    if not m or not m.get("floors") or "steven_cave" not in (m.get("rooms") or {}):
        return
    f0 = m["floors"][0]
    art = [list(r) for r in f0["art"]]
    if art[2][4] == "c":
        art[2][4] = "1"   # (the opening in the cave wall: Emerald's warp at 4,2)
    f0["art"] = ["".join(r) for r in art]
    room = m["rooms"]["steven_cave"]
    for p in room.get("people") or []:
        if isinstance(p, dict) and p.get("text") == "Steven":
            p["condition"] = ["beat_hoenn_champion", "not:meteor_falls_steven_beaten"]
            p["event"] = {"lines": ["Steven: Oh, wow, {player_name}. I'm amazed you knew where to find me.",
                                    "Steven: We battled side by side at the Mossdeep Space Center, and you became the Champion.",
                                    "Steven: Now I want to see how strong you've grown. Shall we?"],
                          "flag": "meteor_falls_steven_beaten",
                          "battle": {"name": "Steven", "class": "CHAMPION", "sprite": "steven.png",
                                     "team": [227, 344, 306, 346, 348, 376], "levels": [77, 75, 76, 76, 76, 78],
                                     "rewards": {"balls": 5},
                                     "dialogue": {"player_won": ["Steven: I see... You really are the Champion.",
                                                                 "Steven: I'll keep travelling, looking for rare stones. Until we meet again!"]}}}


def _ship_legends(maps):
    """Jordan 11-24 (questions/HOENN.md #8, ORAS's Sea Mauville): after the title Lugia and Ho-Oh wait in the Abandoned
    Ship's storeroom (its BOSS options LUGIA / HO-OH; the Sea Mauville mission, hoenn_s29, points here)."""
    m = maps.get("HOENN_ABANDONED_SHIP")
    if not m or len(m.get("floors") or []) < 9:
        return
    _F._put(m["floors"][8], "N", "people", [[3, 3, "LUGIA"], [5, 3, "HO-OH"]])
    m.setdefault("figure_floors", {}).update({"LUGIA": 8, "HO-OH": 8})


def _hideout_one_horde(maps):
    """Jordan 11-24 (questions/HOENN.md #10, as ORAS): the Team Hideout has one five-Poochyena group, your version's team
    (hoenn_oras.json "Team Magma Grunts", villain grunt) - the other team's spot goes."""
    m = maps.get("HOENN_TEAM_HIDEOUT")
    f = ((m or {}).get("floors") or [None])[0]
    names = list((f or {}).get("trainer_spots") or [])
    if "Team Aqua Grunts" not in names:
        return
    k = names.index("Team Aqua Grunts")
    xs = [(x, y) for y, r in enumerate(f["art"]) for x, c in enumerate(r) if c == "X"]
    x, y = xs[k]
    art = [list(r) for r in f["art"]]
    art[y][x] = "."
    f["art"] = ["".join(r) for r in art]
    f["trainer_spots"] = names[:k] + names[k + 1:]


def _frontier_slots(maps):
    """Clean-up (11-24, Dev Map clean-hoenn-encyclopedia-frontier-game-corner): the Battle Frontier's secret Game Corner is a
    room of a route map, where a slot machine is a "slot" tile (dungeon.py _beside("decor:slot")); its machines (Emerald's
    Mauville Game Corner rows, two wide, rows 6-8) were plain wall."""
    room = ((maps.get("HOENN_BATTLE_FRONTIER") or {}).get("rooms") or {}).get("secret_corner")
    if not room:
        return
    dec = dict(room.get("decor") or {})
    for x0 in (2, 7, 14, 18):
        for x in (x0, x0 + 1):
            for y in (6, 7, 8):
                if room["art"][y][x] == "c":
                    dec[f"{x},{y}"] = "slot"
    room["decor"] = dec


def _wallace_131(maps):
    """Clean-up (11-24, Dev Map clean-hoenn-delta-run-stuck): in the Delta Episode Wallace waits by Sky Pillar's door
    (ORAS), not wherever the route had room for him - he was set down in sea pockets you couldn't surf to. His spot: beside
    the door (36, 6), talked to from the water below him."""
    m = maps.get("HOENN_ROUTE_131")
    f = ((m or {}).get("floors") or [m])[0] if m else None
    if not f or "BATTLE WALLACE" in (f.get("people") or []):
        return
    _F._put(f, "N", "people", [[37, 6, "BATTLE WALLACE"]])


def _jagged_lookout(maps):
    """Clean-up (11-24): Jagged Pass's lookout grunt stood on the one tile in front of the Magma Hideout's hidden door
    (16, 18) for good - after the title the hideout is the other team's (Jordan, HOENN.md #9) and the door opens, but
    nobody could reach it. He's gone once you're Champion."""
    m = maps.get("HOENN_JAGGED_PASS")
    f = ((m or {}).get("floors") or [m])[0] if m else None
    for p in (f or {}).get("people") or []:
        if isinstance(p, dict) and p.get("text") == "Lookout grunt":
            p["condition"] = "not:beat_hoenn_champion"


def _part(m, floor, room):
    if room:
        return m["rooms"][room]
    if floor is not None and m.get("floors"):
        return m["floors"][floor]
    return m


def _at(part, x, y):
    """The index in the part's people list of the person on (x, y) (people go to the N tiles in reading order)."""
    spots = [(cx, cy) for cy, r in enumerate(part["art"]) for cx, c in enumerate(r) if c == "N"]
    return spots.index((x, y)) if (x, y) in spots else None


def _seabeds(maps):
    """H6: each of Routes 107, 129 and 130 becomes two floors, the sea and its seabed (ORAS's own size and shape, in
    Emerald's seabed tiles). On the sea: ORAS's dark dive patches (":"), its dive links (each patch to its own sunlit patch
    below: dungeon.py's "dive_links"), its own picture with the patches drawn in, and Route 129's Big Pearl and Heart
    Scale on its south-middle island. The seven divers move down to their ORAS tiles on the seabed (figure_floors 1;
    everyone else stays on the sea, 0). The seabed: its sunlit tiles (":"), its hidden items, the seaweed's own wild list,
    and the 129 <-> 130 seabed edge (exits + edge_to; the floor you arrive on follows the floor you left from)."""
    if not os.path.exists(SEABEDS):
        return
    plan = json.load(open(SEABEDS, encoding="utf-8"))
    for key, p in plan.items():
        m = maps.get(key)
        if not m or m.get("floors"):
            continue
        sea = dict(m)
        art = [list(r) for r in sea["art"]]
        names = list(sea.get("trainer_spots") or [])
        spots = [(x, y) for y, r in enumerate(art) for x, c in enumerate(r) if c == "X"]
        moved = set(p["surface"]["divers_moved"])
        keep = []
        for (x, y), name in zip(spots, names):
            if name in moved:
                art[y][x] = "o"
                (sea.get("moves") or {}).pop(f"{x},{y}", None)
            else:
                keep.append(name)
        missing = moved - set(names)
        if missing:
            print(ascii(f"  hoenn_canon: {key}: divers not on the sea to move down: {sorted(missing)}"))
        for x, y in p["surface"]["deep"]:
            if art[y][x] == "o":
                art[y][x] = ":"
        sea["art"] = ["".join(r) for r in art]
        sea["trainer_spots"] = keep
        sea["dive"] = 1
        sea["dive_links"] = p["surface"]["dive_links"]
        sea["roofs"] = dict(sea.get("roofs") or {}, _picture=dict((sea.get("roofs") or {}).get("_picture") or {}, f=p["surface"]["picture"]))
        if p["surface"]["hidden"]:
            sea["hidden"] = dict(sea.get("hidden") or {}, **p["surface"]["hidden"])
        bed = dict(p["seabed"])
        on = {name: 0 for name in keep}
        on.update({name: 1 for name in bed["trainer_spots"]})
        for q in sea.get("people") or []:
            on[q.get("text") if isinstance(q, dict) else q] = 0
        m.clear()
        m.update(floors=[sea, bed], floor_names=[sea.get("name") or key.replace("HOENN_ROUTE_", "Route "), "The seabed"],
                 figure_floors=on)


def _oras_scenes(maps):
    """Story scenes played as ORAS plays them (G10, 12-14: oras_cast.py, from hoenn_oras_scenes.json - Omega Ruby's own
    steps; our 2D sheets, our own words). Each replaces the cast of one of our scenes, keeping its trigger, condition
    and flag."""
    from . import oras_cast as _oc
    m = maps.get("LITTLEROOT_TOWN")
    if m:
        # Littleroot (zone 6, script 12): Mom stops you at the edge of town after your first Pokemon, walks up, has her
        # say, then runs back home (ORAS shows off the Running Shoes here). Its tiles onto ours by its doors (part 3).
        f = _oc.zone_fit(6)
        cast = _oc.cast(6, 12, f, None, {
            1: ["Mom: {player_name}! Wait a moment!"],
            2: ["Mom: {player_name}! Did you meet the Professor? And you've got a Pok\u00e9mon of your own!"],
            5: ["Mom: I'm so proud of you. Just don't push yourself too hard. Come home whenever you need a rest!"],
        }, pick={"gender": 0}, start={6: (5, 9)})
        for sc in m.get("scenes") or []:
            if sc.get("flag") == "hoenn_mom_sendoff":
                sc["cast"] = cast
                sc["oras"] = [6, 12]
                sc["stage3d"] = _oc.stage("z6", [((100, 162), (10, 4)), ((94, 171), (5, 8)), ((106, 171), (14, 8))])   # (by the
                #  scene's own spots - ORAS's north way out and the two doors - not every door of the town: they put you on the truck)
    if m:
        # The truck (G11 part 3; ORAS zone 5, scripts 1/3: you step east out of the moving truck's back, then Mom, zone 6
        # script 13, greets you outside and goes in). The truck is Emerald's own (object 94, read from the game by
        # hoenn_rom_tools/em_obj.py) at Emerald's own spot by your house, (2,10); you start at its open back (REGION_START
        # "start_pos"), and it stays till you've been out to Route 101.
        gone = {"flag_condition": "hoenn_birch_chased"}
        # In 3D (oras_stage): ORAS's Littleroot has its own truck, on the east side (Emerald's is on the west), so ours is
        # left off the stage and the scene plays on the open ground before your house, where ORAS's Mom waits, at ORAS's own
        # scale (one tile a tile).
        truck3d = _oc.stage("z6", [((99, 174), (4, 10)), ((100, 175), (5, 11))], hide=["ow:em:truck"])
        m.setdefault("barred", []).extend([
            {"tiles": [[2, 10]], "look": "ow:em:truck", "until": gone, "lines": ["The moving truck. The movers are still unloading boxes."]},
            {"tiles": [[1, 9], [2, 9], [3, 9], [1, 10]], "look": "unseen", "until": gone, "lines": ["The moving truck."]}])
        m.setdefault("scenes", []).insert(0, {
            "trigger": "enter", "condition": ["not:received_starter_hoenn", "not:hoenn_birch_chased"], "flag": "hoenn_truck_intro",
            "oras": [5, 1], "stage3d": truck3d, "cast": [
                {"you_by": [[1, 0]], "face": "r"},
                {"sheet": "b2_mom.png", "from": [5, 9], "to": "player", "leave": [5, 9], "lines": [
                    "Mom: {player_name}, we're here! This is Littleroot Town, our new home in Hoenn.",
                    "Mom: The movers' Pok\u00e9mon are bringing in the boxes, so it's a mess inside for now.",
                    "Mom: Professor Birch lives right here in town. Why don't you go and say hello?"]}]})
    m = maps.get("HOENN_ROUTE_101")
    if m:
        # Route 101 (zone 23, script 1; G11 part 1): Birch cries for help, the screen fades in on him running rings in the
        # grass with a Poochyena at his heels, you run up, it rounds on you, he begs you to take a Pokemon from his bag -
        # then the bag and the battle as ever (hoenn_area_data's starter_event, "scene_flag"). The route has no doors to fit
        # by: its chase ring is set on our grass by hand (Birch's last stand, ORAS 95,147 = ours 9,13, where he stays).
        f = lambda t: (int(round(9 + (t[0] - 95) * 0.6)), int(round(13 + (t[1] - 147) * 0.6)))
        cast = _oc.cast(23, 1, f, {4: "em_64.png"}, {      # (4: ORAS's Birch at a stand, a model of its own)
            0: ["Help! Somebody, help me!"],
            1: ["Professor Birch: You there! Please, help me! This Poochyena won't leave me be! In my bag - grab a Pok\u00e9 Ball!"],
        }, start={5: (6, 15), 2: (5, 15)})
        m.setdefault("scenes", []).insert(0, {"trigger": "enter", "condition": "not:received_starter_hoenn",
                                              "flag": "hoenn_birch_chased", "cast": cast, "oras": [23, 1],
                                              "stage3d": _oc.stage("z23", [((95, 147), (9, 13)), ((105, 157), (15, 19))])})
        for bar in m.get("barred") or []:      # (Birch and the Poochyena stand where the chase left them; the bag too)
            if bar.get("look") in ("sheet:em_64.png", "mon:261", "ow:em:bag"):
                bar["when"] = {"flag_condition": "hoenn_birch_chased"}
    m = maps.get("HOENN_ROUTE_102")
    if m:
        # Wally's lesson, walked (zone 24, script 6; G11 part 2): Norman sends you both out (story event norman_wally ->
        # here); Wally comes up from Petalburg, you go to the grass together, he steps in, something stirs, the catch
        # (the catching screen, WallyCatchState), back out, his thanks, and you both head back to the Gym. ORAS's west
        # end of the route onto our west grass by hand (no doors): its 130,133 (the grass) = ours 8,6.
        f = lambda t: (int(round(1 + (t[0] - 120) * 0.7)), int(round(8 + (t[1] - 136) * 0.7)))
        words = {
            0: ["Wally: So this is where wild Pok\u00e9mon live... The grass is taller than I thought."],
            1: ["Wally: I'll go in a little way. Zigzagoon, stay close to me, okay?"],
            2: ["Wally: Th-the grass moved! There's a Pok\u00e9mon in there!"],
            3: ["Wally: Here I go!"],
            4: ["Wally: I caught a Ralts! Me! Thank you for staying with me, {player_name}.",
                "Wally: Let's go back and show your dad!"],
        }
        cast = _oc.cast(24, 6, f, {2: "em_135.png"}, words)
        for c in cast:
            if c.get("lines") == words[3]:
                c["event"] = {"lines": ["Wally creeps into the tall grass with Zigzagoon at his side..."], "scene": "wally_catch",
                              "after": ["Wally: It's in the Ball... it's really in there!"]}
        m.setdefault("scenes", []).insert(0, {
            "trigger": "enter", "condition": "hoenn_wally_lesson", "flag_condition": "not helped_wally",
            "flag": "hoenn_wally_caught", "cast": cast, "oras": [24, 6],
            "stage3d": _oc.stage("z24", [((120, 136), (1, 8)), ((130, 146), (8, 15))]),
            "event": {"lines": ["Norman: Wally, you caught a Pok\u00e9mon on your own. Well done!",
                                "Wally: I'll take good care of Ralts. Thank you both! I'm off to Verdanturf now.",
                                "Norman: {player_name}, I'm a Gym Leader. Earn four badges, then come and challenge me.",
                                "Norman: Start with Roxanne in Rustboro City, past Route 104 and Petalburg Woods."],
                      "flag": "helped_wally", "travel": "PETALBURG_CITY", "land": ["gym", 4, 4]}})
        for p in (maps.get("HOENN_ROUTE_104") or {}).get("people") or []:
            if isinstance(p, dict) and p.get("text") == "Mr. Briney":
                # Mr. Briney's boat (G11 part 3; ORAS zone 27 script 11: will you sail? then off, the boat over the sea): once
                # Mr. Stone has sent you, he asks, and the boat crosses Emerald's own sea map by map (hoenn_area_data
                # RIDE_SCENES "hoenn_briney_dewford") to Dewford's pier.
                p["event"] = {"stages": [{"ready": ["met_mr_stone"],
                                          "lines": ["Mr. Briney: Ahoy, {player_name}! Peeko and the sea are calling. Shall we sail?"],
                                          "ask": "SAIL TO?", "cancel": ["Mr. Briney: Whenever you're ready. Peeko and I will wait right here."],
                                          "travel_choices": [{"text": "Dewford Town", "to": "DEWFORD_TOWN", "land": [None, 11, 9],
                                                              "ride": "hoenn_briney_dewford"}]}],
                              "done": p["event"]["lines"]}
        for sc in (maps.get("PETALBURG_CITY") or {}).get("scenes") or []:   # (Dad's welcome: then off with Wally, walked)
            if sc.get("then") == "event:norman_wally":
                sc["then"] = "event:norman_wally_walk"
                sc["lines"] = list(sc.get("lines") or []) + [
                    "A thin boy comes up behind your dad. Wally: Um... excuse me. I'm Wally.",
                    "Wally: I'm moving to Verdanturf Town, where the air is cleaner. I'd like a Pok\u00e9mon to keep me company...",
                    "Wally: But I've never caught one before.",
                    "Norman: Then borrow my Zigzagoon and this Pok\u00e9 Ball. {player_name}, go with Wally to Route 102!"]
    m = maps.get("HOENN_RUSTURF_TUNNEL")
    if m:
        # Rusturf (zone 75, script 3; G11 bundle 3): the grunt beaten, Mr. Briney hurries in from the west, runs to Peeko,
        # thanks you, and the two head home together. The tunnel's three ways out fit ORAS's onto ours (west, south, east).
        f = _oc.fit([((14, 20), (4, 10)), ((39, 34), (18, 20)), ((59, 27), (29, 16))])
        words = {5: ["Mr. Briney: Peeko! Oh, Peeko, you're safe and sound!"],
                 6: ["Mr. Briney: You saved my Peeko from those rascals! I'm Mr. Briney - and you must be {player_name}."],
                 8: ["Mr. Briney: Thank you, truly. If you ever need to cross the sea, come to my cottage by Petalburg Woods!",
                     "Mr. Briney: Come along, Peeko. Home we go!"],
                 9: ["Peeko: Pii pihyoh!"]}
        cast = _oc.cast(75, 3, f, {11: "em_21.png", 0: "mon:278"}, words, start={0: (14, 4)})
        first = next(i for i, c in enumerate(cast) if c.get("sheet"))
        cast = cast[first:]      # (the grunt's own words come first in ORAS's script: ours has its own grunt scene)
        for c in cast:
            if "as" in c:
                c["as"] -= first
            if c.get("as") == 3 and c.get("path") == [[13, 5]]:   # (ORAS's finer tiles put him and Peeko on one of ours)
                c["path"] = [[12, 5]]
            if c.get("as") == 3 and (c.get("path") or [[0]])[0] == [12, 5]:
                c["path"] = c["path"][1:]
            if c.get("path") and len(c["path"]) >= 4:   # (ORAS walks them off the screen west; ours on to the west way out)
                x = c["path"][-1][0]
                c["path"] = c["path"] + [[i, 5] for i in range(x - 1, 3, -1)] + [[4, j] for j in range(6, 10)]
        for sc in m.get("scenes") or []:
            if sc.get("flag") == "rusturf_briney_thanks":
                sc["cast"] = cast
                sc["oras"] = [75, 3]
                sc["stage3d"] = _oc.stage("z75", [((14, 20), (4, 10)), ((39, 34), (18, 20)), ((59, 27), (29, 16))], indoor=True)
    # (In 3D, oras_stage: the Museum's upstairs is ORAS zone 274, the Space Center's control room zone 338 - our floor's
    # walls onto ORAS's room's walls.)
    STAGE_ROOMS = {
        "HOENN_OCEANIC_MUSEUM": _oc.stage("z274", [((5, 8), (0, 2)), ((25, 24), (19, 8))], indoor=True),
        "HOENN_SPACE_CENTER": _oc.stage("z338", [((8, 8), (0, 2)), ((33, 26), (15, 9))], indoor=True)}
    # Two leaders who only stood at their spots (G11 bundle 3, the story figures): as ORAS has them, they come to you once
    # their people are beaten - the Museum's upstairs (zone 274 script 1) and the Space Center's top floor (zone 333).
    for key, fl, who, beaten, done, flag, lines in (
            ("HOENN_OCEANIC_MUSEUM", 1, "Aqua Leader Archie", ["museum_grunt_1_beaten", "museum_grunt_2_beaten"], "oceanic_museum_cleared",
             "museum_leader_met", ["{leader}: So you're the kid my people keep losing to.",
                                   "{leader}: {team} needs Captain Stern's submarine. If you want to stop us, you'll have to beat me!"]),
            ("HOENN_SPACE_CENTER", 1, "Magma Leader Maxie", ["space_center_admin_beaten"], "space_center_cleared",
             "space_center_leader_met", ["{leader}: Enough. You and Steven have meddled for the last time.",
                                         "{leader}: The rocket fuel is {team}'s now. Come - both of you, together, if you dare!"])):
        mm = maps.get(key)
        if mm and len(mm.get("floors") or []) > fl:
            mm["floors"][fl].setdefault("scenes", []).insert(0, {
                "who": "trainer:" + who, "trigger": {"zone": [0, 0, 60, 60]}, "condition": beaten + ["not:" + done],
                "flag": flag, "approach": True, "lines": lines, "then": "talk", "after": "stay",
                "stage3d": STAGE_ROOMS[key]})
    m = maps.get("HOENN_SEAFLOOR_CAVERN")
    if m and len(m.get("floors") or []) >= 10:
        # The Primal awakening (G11 bundle 3; ORAS zone 111 / 110, script 2): the leader, beaten, walks up to the sleeping
        # super-ancient Pokemon and raises the Orb - the cavern goes white - and (a second scene, so the sleeping one is
        # gone from its spot) Primal Groudon / Kyogre wakes with a roar and bursts away; the other team's leader runs in
        # with word of the weather up top, and everyone flees. Our cavern's own layout: placed by hand.
        f9 = m["floors"][9]
        deep3d = _oc.stage("z111", [((18, 16), (17, 38)), ((17, 25), (16, 42))], indoor=True)   # (in 3D: the sleeping one and the
        #  leader's spot on ORAS's own cavern, zone 111's people 1 and 0)
        for bar in f9.get("barred") or []:
            w = bar.get("when") or {}
            if "not:seafloor_awakening_seen" in (w.get("condition") or []):
                w["condition"] = list(w["condition"]) + ["not:seafloor_orb_raised"]
        f9["scenes"] = [sc for sc in f9.get("scenes") or [] if sc.get("flag") != "seafloor_awakening_seen"] + [
            {"trigger": {"zone": [3, 30, 24, 44]}, "condition": ["seafloor_cavern_cleared", "not:seafloor_awakening_seen"],
             "flag_condition": "not seafloor_orb_raised", "flag": "seafloor_orb_raised", "oras": [111, 2], "stage3d": deep3d, "cast": [
                {"sheet": "@leader", "from": [9, 42], "path": [[10, 42], [13, 42], [16, 42]], "face": "u", "look": [17, 38],
                 "stay": True, "lines": ["{leader}: You beat me... but it changes nothing now.",
                                         "{leader}: Behold - the super-ancient {legend}, asleep beneath the sea since the world was young."]},
                {"as": 0, "wait": 20, "lines": ["{leader}: {legend}! Take the power of the {orb}, and become what you once were!"]},
                {"as": 0, "fade": 40, "lines": ["The {orb} blazes with light!"]}]},
            {"trigger": {"zone": [3, 30, 24, 44]}, "condition": ["seafloor_orb_raised", "not:seafloor_awakening_seen"],
             "flag": "seafloor_awakening_seen", "shake": True, "oras": [111, 2], "stage3d": deep3d, "cast": [
                {"sheet": "@legend_primal", "from": [17, 38], "stay": True,
                 "lines": ["Primal {legend} has awoken! Its roar shakes the whole cavern!"]},
                {"sheet": "@leader", "from": [16, 42], "face": "u", "stay": True,
                 "lines": ["{leader}: Yes... YES! At last, the world we dreamed of begins today!"]},
                {"as": 0, "path": [[17, 37], [17, 36], [17, 35]]}, {"as": 0},
                {"as": 1, "lines": ["{legend} burst up through the rock toward the surface!"]},
                {"sheet": "@other_leader", "from": [5, 38], "path": [[6, 40], [8, 41], [10, 42], [14, 42]], "stay": True, "emote": True,
                 "lines": ["{other_leader}: You fool! My people up top say the weather has gone wild - far worse than anything we planned!",
                           "{leader}: That... can't be. {legend} was meant to answer to us..."]},
                {"as": 4, "lines": ["{other_leader}: Primal {legend} answers to nobody! Everyone out of here, now - you too, kid!"]},
                {"as": 1, "path": [[13, 42], [10, 42], [8, 41]]}, {"as": 4, "path": [[10, 42], [7, 41], [6, 40]], "concurrent": True},
                {"as": 1}, {"as": 4}],
             "event": {"lines": ["The sky above Hoenn is changing... {legend} is heading for Sootopolis City!"]}}]
    m = maps.get("HOENN_SOUTHERN_ISLAND")
    if m and len(m.get("floors") or []) >= 2:
        # The Lati@s flight (G11 bundle 3; ORAS zone 45 script 3 -> zone 214 script 2): Steven on Route 118 (hoenn_area_data
        # "MEET STEVEN": the ride "hoenn_eon_flight" over Emerald's own maps), the landing on the beach and the Eon Pokemon
        # flying off, Steven's uneasy feeling, then in the island's heart the grunt (ORAS: a multi battle with Steven; ours:
        # the grunt alone), and this story's Eon comes down to you (hoenn.event "eon_gift"), and home the way you came.
        beach, heart = m["floors"][0], m["floors"][1]
        heart3d = _oc.stage("z214", [((23, 20), (13, 12)), ((24, 21), (14, 13))])   # (in 3D: the heart's sandy clearing on ORAS's island)
        m.setdefault("figure_floors", {}).update({"Team Grunt (Southern Island)": 1, "SEEK THE EON POKEMON": 1})   # (the grunt
        #  stood on the beach floor: a map of floors names nobody's floor, and the default is the first)
        beach.setdefault("scenes", []).insert(0, {
            "trigger": "enter", "condition": ["hoenn_eon_flight", "not:got_mega_bracelet"], "flag": "hoenn_eon_island_landed",
            "oras": [214, 2], "stage3d": _oc.stage("z214", [((24, 29), (15, 21)), ((25, 30), (16, 22))]), "cast": [
                {"sheet": "em_134.png", "from": [15, 21], "face": "l", "stay": True, "lines": [
                    "Steven: Here we are - Southern Island. Thank you, both of you."]},
                {"sheet": "@eon", "from": [13, 21], "face": "r", "stay": True, "emote": True},
                {"sheet": "@other_eon", "from": [16, 21], "face": "l", "stay": True},
                {"as": 1, "path": [[13, 20], [12, 20]]}, {"as": 2, "path": [[16, 20], [16, 19]], "concurrent": True},
                {"as": 1}, {"as": 2},
                {"as": 0, "face": "u", "lines": [
                    "Steven: Strange... It isn't fear, exactly. More like walking through a dream.",
                    "Steven: Something is waiting for us in the middle of the island. Let's go and see."]},
                {"as": 0, "path": [[15, 20], [15, 19], [15, 18], [15, 17]]}, {"as": 0}]})
        heart.setdefault("scenes", []).insert(0, {
            "who": "trainer:Team Grunt (Southern Island)", "trigger": {"zone": [8, 6, 19, 17]},
            "condition": ["hoenn_eon_flight", "not:southern_island_grunt_beaten"], "flag": "southern_island_grunt_met",
            "approach": True, "lines": ["Grunt: Hah! The boss wants the Pok\u00e9mon of this island, and nobody's stopping me!"],
            "stage3d": heart3d,
            "then": "talk", "after": "leave", "exit": [14, 17]})   # (off by the path back to the beach)
        heart["scenes"].insert(1, {
            "trigger": {"zone": [8, 6, 19, 17]}, "condition": ["southern_island_grunt_beaten", "not:got_mega_bracelet"],
            "flag": "hoenn_eon_met", "oras": [214, 3], "stage3d": heart3d, "cast": [
                {"sheet": "em_134.png", "from": [14, 17], "to": "player", "stay": True, "lines": [
                    "Steven: Well battled. They won't trouble this island again."]},
                {"sheet": "@eon", "from": [13, 7], "to": "player", "emote": True, "stay": True, "lines": [
                    "{eon} drifts down from the treetops and looks at you for a long moment...",
                    "Steven: It has chosen you, {player_name}. I think it has been waiting for you all along."],
                 "event": {"world": "hoenn", "eon_gift": True, "lines": ["{eon} wants to come with you!"]}},
                {"as": 1},
                {"as": 0, "lines": ["Steven: Shall we head back? My partner will carry us both."]}],
            "event": {"lines": [], "ride": "hoenn_eon_flight_back", "travel": "HOENN_ROUTE_118", "land_floor": [0, 44, 7]}})

    _delta_a(maps)
    _delta_b(maps)
    _delta_c(maps)
    _delta_d(maps)
    _delta_stages(maps)
    _g11_stages(maps)
    for _m in maps.values():   # (the Delta scenes' people speak again and stay on - "as" without "stay" would walk them off
        for _part in [_m] + list((_m.get("rooms") or {}).values()) + list(_m.get("floors") or []):   # after their line)
            for _sc in _part.get("scenes") or []:
                if str(_sc.get("flag", "")).startswith(("delta_", "got_meteorite_shard")):
                    for _c in _sc.get("cast") or []:
                        if _c.get("as") is not None and len(_c) > 1:
                            _c.setdefault("stay", True)


def _g11_stages(maps):
    """G11 bundle 4 (12-15): the early story's walked scenes on Omega Ruby's own places (oras_stage; zones from
    oras_map_tools/scene_stages.py), and Birch's lab played out - the Pokedex and Poke Balls after Route 103 (ORAS zone
    227 script 4: you walk up, Birch at his desk, the rival at his side hands you the Balls). Fits by each place's ways
    out and doors; Route 103 at one tile a tile round the rival's clearing."""
    from . import oras_cast as _oc
    lab3d = _oc.stage("z227", [((7, 9), (0, 2)), ((20, 22), (12, 12))], indoor=True)   # (the lab's corners)
    lab = ((maps.get("LITTLEROOT_TOWN") or {}).get("rooms") or {}).get("lab")
    if lab is not None:
        lab.setdefault("scenes", []).insert(0, {
            "trigger": "enter", "condition": ["hoenn_rival_103", "not:received_pokedex_hoenn"], "flag": "hoenn_lab_dex_scene",
            "oras": [227, 4], "stage3d": lab3d, "cast": [
                {"you_by": [[0, -1], [0, -1], [0, -1], [0, -1]], "face": "u"},
                {"person": "Professor Birch", "lines": [
                    "Professor Birch: {player_name}! {rival_name} told me all about your battle on Route 103.",
                    "Professor Birch: Only a few days with your partner and already that strong. Then you should have this!"]},
                {"sheet": "@rival", "from": [8, 4], "path": [[7, 4], [7, 5]], "face": "l", "lines": [
                    "{rival_name}: And these are from me. You can't catch anything without Pok\u00e9 Balls!"]},
                {"as": 2, "path": [[7, 6], [7, 9], [7, 11], [6, 12]], "lines": [
                    "{rival_name}: I'm off to fill my own Pok\u00e9dex. Don't fall behind, {player_name}!"]}],
            "event": {"lines": ["{player_name} received a Pok\u00e9dex and 10 Pok\u00e9 Balls!",
                                "Professor Birch: It records every Pok\u00e9mon you meet. Fill it up for me!",
                                "Professor Birch: Your dad is in Petalburg City, west past Route 102. Go and see him!"],
                      "flag": "received_pokedex_hoenn", "gift_item": {"balls": 10}}})
    stages = {
        "OLDALE_TOWN": _oc.stage("z7", _oc.zone_pairs(7)),
        "HOENN_ROUTE_103": _oc.stage("z25", [((101, 53), (10, 3)), ((111, 58), (20, 8))]),
        "HOENN_PETALBURG_WOODS": _oc.stage("z82", [((26, 19), (14, 5)), ((28, 64), (16, 38)), ((53, 64), (36, 38))]),
        "HOENN_ROUTE_104": _oc.stage("z26", [((106, 269), (5, 18)), ((113, 284), (10, 30))]),   # (the north half, ORAS zone 26:
        #  the Flower Shop's door and the woods' north way in)
        "HOENN_ROUTE_101": _oc.stage("z23", [((95, 147), (9, 13)), ((105, 157), (15, 19))]),
        "HOENN_ROUTE_102": _oc.stage("z24", [((120, 136), (1, 8)), ((130, 146), (8, 15))]),
        "PETALBURG_CITY": _oc.stage("z13", _oc.zone_pairs(13))}
    # Bundle 5 (12-15): the mid-game's walked scenes. Towns and routes by their doors / ways out (oras_cast.zone_pairs,
    # else by hand from a top view of the stage: ORAS spot -> ours); a room or floor by its own corners or the scene's
    # spot. Left flat: Mauville (Emerald's town, ORAS's is a covered mall) and the Battle Frontier (Emerald's; ORAS has none).
    hide = {"OMEGA_RUBY": _oc.stage("z171", [((40, 70), (17, 12)), ((50, 75), (27, 17))], indoor=True),
            "ALPHA_SAPPHIRE": _oc.stage("z94", [((40, 70), (17, 12)), ((50, 75), (27, 17))], indoor=True)}
    stages.update({
        "HOENN_RUSTURF_TUNNEL": _oc.stage("z75", [((14, 20), (4, 10)), ((39, 34), (18, 20)), ((59, 27), (29, 16))], indoor=True),
        ("HOENN_ROUTE_110", "floor", 0): _oc.stage("z33", [((57, 84), (34, 55)), ((67, 94), (44, 65))]),   # (ORAS's rival by the water)
        "HOENN_ROUTE_111": _oc.stage("z37", [((222, 206), (13, 113)), ((232, 216), (23, 123))]),   # (the Winstrates' door)
        "HOENN_ROUTE_112": _oc.stage("z39", _oc.zone_pairs(39)),
        "HOENN_ROUTE_113": _oc.stage("z40", [((254, 89), (33, 5)), ((338, 100), (88, 9)), ((222, 100), (0, 10))]),
        "HOENN_ROUTE_114": _oc.stage("z41", _oc.zone_pairs(41)),
        ("HOENN_METEOR_FALLS", "floor", 0): _oc.stage("z71", [((20, 64), (6, 39)), ((58, 35), (27, 18)), ((41, 27), (12, 12))], indoor=True),
        "HOENN_MT_CHIMNEY": _oc.stage("z83", [((31, 61), (17, 36)), ((41, 71), (27, 46))]),
        "HOENN_ROUTE_118": _oc.stage("z45", [((81, 96), (0, 9)), ((199, 84), (58, 0)), ((245, 100), (79, 11))]),
        "HOENN_ROUTE_119": _oc.stage("z46", [((90, 131), (6, 32)), ((155, 99), (39, 8))]),
        "HOENN_ROUTE_120": _oc.stage("z48", [((91, 100), (0, 8)), ((106, 119), (8, 15)), ((158, 257), (39, 90))]),
        "HOENN_ROUTE_121": _oc.stage("z50", [((59, 10), (37, 5)), ((1, 17), (0, 9)), ((130, 13), (79, 6))]),
        ("HOENN_MT_PYRE", "floor", 1): _oc.stage("z91", [((40, 15), (22, 5)), ((38, 62), (22, 31)), ((19, 46), (9, 23))]),
        "HOENN_ROUTE_123": _oc.stage("z52", [((265, 94), (22, 6)), ((458, 86), (119, 0)), ((240, 100), (0, 11))]),
        ("HOENN_ROUTE_128", "floor", 0): _oc.stage("z57", [((327, 178), (40, 22)), ((337, 188), (50, 32))]),
        ("HOENN_TEAM_HIDEOUT", "floor", 2): {"versions": hide},
        "RUSTBORO_CITY": _oc.stage("z16", _oc.zone_pairs(16)),
        "SLATEPORT_CITY": _oc.stage("z14", _oc.zone_pairs(14)),
        ("SLATEPORT_CITY", "room", "shipyard"): _oc.stage("z276", [((2, 3), (0, 1)), ((17, 14), (20, 14))], indoor=True),
        "FALLARBOR_TOWN": _oc.stage("z10", _oc.zone_pairs(10)),
        "FORTREE_CITY": _oc.stage("z17", _oc.zone_pairs(17)),
        "LILYCOVE_CITY": _oc.stage("z18", _oc.zone_pairs(18)),
        "MOSSDEEP_CITY": _oc.stage("z19", [((229, 159), (38, 8)), ((230, 172), (37, 17)), ((206, 159), (19, 9))]),
        "SOOTOPOLIS_CITY": _oc.stage("z20", [((90, 59), (43, 31)), ((35, 59), (17, 29)), ((61, 70), (31, 32)), ((29, 17), (9, 6)),
                                              ((89, 23), (45, 6)), ((25, 34), (9, 17)), ((94, 40), (44, 17)), ((25, 51), (9, 26)),
                                              ((110, 58), (53, 28)), ((22, 69), (8, 35)), ((104, 52), (48, 25))]),
        ("EVER_GRANDE_CITY", "room", "league_champion"): _oc.stage("z358", [((20, 12), (6, 5)), ((20, 34), (6, 12)), ((30, 12), (16, 5))], indoor=True),
        ("EVER_GRANDE_CITY", "room", "hall_of_fame"): _oc.stage("z359", [((15, 58), (7, 16)), ((14, 5), (7, 2)), ((25, 30), (17, 9))], indoor=True)})
    for key, st in stages.items():
        k, kind, which = key if isinstance(key, tuple) else (key, None, None)
        m = maps.get(k) or {}
        part = m if kind is None else ((m.get("floors") or [])[which] if kind == "floor" and len(m.get("floors") or []) > which
                                       else (m.get("rooms") or {}).get(which) if kind == "room" else None)
        for sc in (part or {}).get("scenes") or []:
            if not sc.get("stage3d") and not str(sc.get("flag", "")).startswith("delta_"):
                sc["stage3d"] = st


def _delta_stages(maps):
    """The Delta Episode's walked scenes on Omega Ruby's own places (12-15, the hub's 3D pass; src/world/oras_stage.py):
    each scene's "stage3d" - the zone's map and our tiles onto it, by the town's doors (hoenn_oras_places.json) or, in
    caves and rooms, by where ORAS's own script stands Zinnia (model 212), Aster (4153) or Steven (182) against ours.
    The hideout is each version's own: Magma's (zone 174) in Omega Ruby, Aqua's (97) in Alpha Sapphire."""
    from . import oras_cast as _oc
    zin = lambda oras, ours: [(oras, ours)]
    room = dict(indoor=True)
    sc2 = _oc.stage("z338", [((8, 8), (0, 2)), ((33, 26), (15, 9))], indoor=True)   # (the control room, as G11's)
    by_flag = {
        "delta_zinnia_littleroot": _oc.stage("z6", [((100, 162), (10, 4)), ((94, 171), (5, 8)), ((106, 171), (14, 8))]),
        "delta_rival_keystone": _oc.stage("z226", [((6, 7), (0, 0)), ((17, 15), (8, 7))], **room),
        "delta_admin_petalburg_met": _oc.stage("z13", _oc.zone_pairs(13)),
        "delta_steven_call_petalburg": _oc.stage("z13", _oc.zone_pairs(13)),
        "delta_devon_raid_seen": _oc.stage("z16", _oc.zone_pairs(16)),
        "delta_shifter_stolen": _oc.stage("z16", _oc.zone_pairs(16)),
        "delta_devon_story": _oc.stage("z288", [((10, 10), (2, 1)), ((34, 25), (18, 8))], **room),   # (its stairs and far corner)
        "delta_zinnia_granite_met": _oc.stage("z81", [((20, 7), (8, 9)), ((21, 8), (9, 9))], **room),
        "got_meteorite_shard": _oc.stage("z81", [((20, 7), (8, 9)), ((21, 8), (9, 9))], **room),
        "delta_draconid_story": _oc.stage("z72", zin((23, 4), (10, 3)), **room),
        "delta_admin_space_glimpse": _oc.stage("z19", [((229, 159), (38, 8)), ((230, 172), (37, 17)), ((206, 159), (19, 9))]),
        "delta_wallace_sootopolis": _oc.stage("z20", [((90, 59), (43, 31)), ((35, 59), (17, 29)), ((61, 70), (31, 32)), ((29, 17), (9, 6)), ((89, 23), (45, 6)), ((25, 34), (9, 17)),
                                                         ((94, 40), (44, 17)), ((25, 51), (9, 26)), ((110, 58), (53, 28)), ((22, 69), (8, 35)), ((104, 52), (48, 25))]),   # (its doors)
        "delta_hideout_keystone": {"versions": {"OMEGA_RUBY": _oc.stage("z174", zin((22, 53), (24, 11)), **room),
                                                "ALPHA_SAPPHIRE": _oc.stage("z97", zin((20, 52), (24, 11)), **room)}},
        "delta_space_center_horde_met": _oc.stage("z337", [((21, 28), (7, 9)), ((35, 11), (13, 1))], **room),
        "delta_space_center_plan": sc2,
        "delta_shifter_crushed": sc2,
        "delta_lorekeeper_told": sc2,
        "delta_apex_scene": _oc.stage("z181", [((40, 27), (14, 6)), ((40, 23), (14, 2))], **room),
        "delta_dragon_ascent": _oc.stage("z181", [((40, 27), (14, 6)), ((40, 23), (14, 2))], **room)}
    pillar = {1: (10, 3), 2: (2, 4), 3: (12, 3), 4: (4, 2), 5: (12, 3)}   # (Zinnia on each floor: ours; ORAS's at (40, 38))
    for n, at in pillar.items():
        by_flag["delta_pillar_ch%d" % n] = _oc.stage("z176", zin((40, 38), at), **room)
    for m in maps.values():
        for part in [m] + list((m.get("rooms") or {}).values()) + list(m.get("floors") or []):
            for sc in part.get("scenes") or []:
                st = by_flag.get(sc.get("flag"))
                if st is not None and "stage3d" not in sc:
                    sc["stage3d"] = st


def _delta_a(maps):
    """The Delta Episode's opening, walked (G12 bundle A; Bulbapedia's ORAS walkthrough part 23, ORAS's own scripts where the
    game files have them: Petalburg zone 13 script 11, Devon zone 288 script 2, Granite Cave zone 81 script 2). Littleroot's
    part is a cutscene in ORAS (not in the script files): staged here from the walkthrough. Every line in our own words."""
    m = maps.get("LITTLEROOT_TOWN")
    if m:
        # Out of your door after Mom's news: Zinnia and Aster (her Whismur) are waiting. She knows all about you and your
        # Key Stone, and is gone up Route 101.
        m.setdefault("scenes", []).append({
            "trigger": {"zone": [3, 9, 8, 11]}, "condition": ["delta_started", "not:delta_zinnia_littleroot"],
            "flag": "delta_zinnia_littleroot", "cast": [
                {"sheet": "g5_zinnia.png", "from": [9, 10], "to": "player", "emote": True, "stay": True, "lines": [
                    "???: So you're the one. The new Champion... and a Key Stone on your wrist, too.",
                    "Zinnia: I'm Zinnia. And this is Aster. Don't mind us - we were only passing through."]},
                {"sheet": "mon:293", "from": [10, 10], "to": [10, 10], "stay": True, "lines": ["Aster: Murrr!"]},
                {"as": 0, "lines": ["Zinnia: You'll be seeing me again soon, I think. Bye-bye!"]},
                {"as": 0, "path": [[9, 9], [10, 9], [10, 5], [10, 2], [10, 1]]},
                {"as": 1, "path": [[10, 9], [11, 9], [11, 5], [11, 2], [11, 1]], "concurrent": True},
                {"as": 0}, {"as": 1}]})
        room = (m.get("rooms") or {}).get("rival_2")
        if room is not None:
            # Next door, upstairs: your friend's Key Stone is gone - someone came in by the window.
            room.setdefault("scenes", []).append({
                "trigger": "enter", "condition": ["delta_zinnia_littleroot", "not:delta_rival_keystone"],
                "flag": "delta_rival_keystone", "cast": [
                    {"sheet": "@rival", "from": [5, 3], "to": [5, 3], "face": "u", "stay": True, "lines": [
                        "{rival_name}: It's gone... My Key Stone was right here a minute ago!"]},
                    {"as": 0, "path": [[4, 3], [3, 3], [2, 3]], "emote": True, "lines": [
                        "{rival_name}: {player_name}! A girl with a Whismur climbed in at the window and took it - just like that!",
                        "{rival_name}: She said something about Petalburg City on her way out. Be careful - she looked really strong."]}]})
    _ad = json.load(open(os.path.join(os.path.dirname(__file__), "..", "..", "..", "assets", "data", "hoenn_area_data.json"),
                         encoding="utf-8"))["STORY_PROGRESSION"]
    _opt = lambda area, text: next(o for k in ("explore_options", "route_menu") for o in _ad[area].get(k) or []
                                   if isinstance(o, dict) and o.get("text") == text)   # (its battle: the scene plays it; the button
    m = maps.get("PETALBURG_CITY")                                                      #  shows after, for a try again)
    if m:
        # Petalburg (ORAS zone 13 script 11): this version's admin has Wally cornered by his door, after a Key Stone he
        # hasn't got; Wally sees you, and the admin turns on you instead. Afterwards Wally's own is missing too, he goes
        # in, and Steven gets through on the PokeNav Plus's Entry Call. ORAS's tiles onto ours by the town's doors.
        for ver, who in (("OMEGA_RUBY", "Battle Courtney"), ("ALPHA_SAPPHIRE", "Battle Matt")):
            m.setdefault("scenes", []).append({
                "trigger": {"zone": [1, 9, 12, 13]}, "condition": ["delta_rival_keystone", "hoenn_version:" + ver, "not:delta_admin_petalburg_met"],
                "flag": "delta_admin_petalburg_met", "oras": [13, 11], "event": _opt("PETALBURG_CITY", who)["event"], "cast": [
                    {"sheet": "em_135.png", "from": [7, 6], "to": [7, 6], "face": "d", "stay": True, "look": [7, 8]},
                    {"sheet": "@admin_b", "from": [7, 8], "to": [7, 8], "face": "u", "stay": True, "lines": [
                        "{admin_b}: Don't play dumb with me. Hand over your Key Stone, and nobody gets hurt.",
                        "Wally: I keep telling you - I don't have it!"]},
                    {"as": 0, "emote": True, "lines": ["Wally: {player_name}!"]},
                    {"as": 1, "path": [[7, 9], [7, 10], [6, 10], [6, 11]], "emote": True, "look": "you", "lines": [
                        "{admin_b}: The Champion, wearing a Key Stone of their own. Even better.",
                        "{admin_b}: We need every Key Stone we can get. Yours is next!"]}]})
            m["scenes"].append({
                "trigger": {"zone": [0, 0, 30, 30]}, "condition": ["hoenn_version:" + ver, "delta_" + who.split()[-1].lower() + "_petalburg",
                                                                    "not:delta_steven_call_petalburg"],
                "flag": "delta_steven_call_petalburg", "oras": [13, 11], "cast": [
                    {"sheet": "em_135.png", "from": [7, 6], "to": "player", "stay": True, "lines": [
                        "Wally: Thank you, {player_name}. But my Key Stone went missing before they even got here...",
                        "Wally: I'd better go and tell Mom and Dad. Be careful!"]},
                    {"as": 0, "path": [[7, 6], [7, 5]]}, {"as": 0},
                    {"you_by": [], "lines": [
                        "Your PokeNav Plus rings: an Entry Call!",
                        "Steven: {player_name}? It's Steven. Sorry to call out of nowhere - this app is still being tested.",
                        "Steven: Something has come up. Please come to Devon in Rustboro City. I'll tell you everything there."]}]})
    room = ((maps.get("RUSTBORO_CITY") or {}).get("rooms") or {}).get("devon_3")
    if room is not None:
        # Devon's top floor (ORAS zone 288 script 2): Steven is with his father, who tells you about the falling star and
        # the plan to stop it - and asks you to bring a Meteorite Shard from Granite Cave.
        room.setdefault("scenes", []).append({
            "trigger": "enter", "condition": ["delta_steven_call_petalburg", "not:delta_devon_story"],
            "flag": "delta_devon_story", "oras": [288, 2], "cast": [
                {"sheet": "em_134.png", "from": [15, 7], "to": "player", "stay": True, "lines": [
                    "Steven: Thank you for coming. My father has something to tell you."]},
                {"person": "Mr. Stone", "lines": [
                    "Mr. Stone: Three thousand years ago, far from here, a man built a weapon that ran on Pok\u00e9mon's own life.",
                    "Mr. Stone: My grandfather learned of it, and set out to use that same power for good. Devon calls it Infinity Energy.",
                    "Mr. Stone: Now a meteoroid more than six miles wide is on its way to us. The Space Center and Devon have a plan: a rocket.",
                    "Mr. Stone: For it to work, we need a Meteorite Shard. Will you bring one from Granite Cave, by Dewford Town?"]},
                {"as": 0, "lines": [
                    "Steven: I'll take the Link Cable to the Space Center in Mossdeep and start getting ready. See you there."]},
                {"as": 0, "path": [[14, 7], [10, 7], [6, 7], [3, 7], [3, 3], [2, 2]]}, {"as": 0}]})
    m = maps.get("HOENN_GRANITE_CAVE")
    if m and m.get("floors"):
        # Granite Cave's back room (ORAS zone 81 script 2): Zinnia is talking to the old wall painting with Aster; she
        # notices you, asks if you came for a Meteorite Shard - and has to battle you first. Afterwards she gives you one
        # and goes. ORAS's room runs south to north; ours north to south (its way in at the top): placed by hand.
        f0 = m["floors"][0]
        f0.setdefault("scenes", []).append({
            "trigger": "enter", "condition": ["delta_devon_story", "not:delta_zinnia_granite"],
            "flag_condition": "not delta_zinnia_granite_met", "flag": "delta_zinnia_granite_met", "oras": [81, 2],
            "event": _opt("HOENN_GRANITE_CAVE", "BATTLE ZINNIA")["event"], "cast": [
                {"sheet": "g5_zinnia.png", "from": [8, 9], "to": [8, 9], "face": "d", "stay": True, "look": [8, 10], "lines": [
                    "Zinnia: Hmm... it's just like they said. The painting shows the old ones in their Primal shapes.",
                    "Zinnia: My ancestors lived here once - the ones who passed down how to keep the world safe."]},
                {"sheet": "mon:293", "from": [9, 9], "to": [9, 9], "face": "u", "emote": True, "cry": 293, "stay": True, "lines": ["Aster: Murrr?"]},
                {"as": 0, "face": "u", "emote": True, "lines": ["Zinnia: What is it, Aster? ...Oh!"]},
                {"as": 0, "path": [[8, 8], [8, 7], [8, 6], [7, 5]], "stay": True, "look": "you", "lines": [
                    "Zinnia: We keep running into each other, {player_name}. Did you come for the painting?",
                    "Zinnia: Or for a Meteorite Shard - the kind that gives a rocket its power?",
                    "Zinnia: Either way... I can't help it. I have to battle you! Show me everything you and your team have got!"]}]})
        f0["scenes"].append({
            "trigger": {"zone": [0, 0, 15, 14]}, "condition": ["delta_zinnia_granite", "not:got_meteorite_shard"], "flag": "got_meteorite_shard",
            "oras": [81, 2], "cast": [
                {"sheet": "g5_zinnia.png", "from": [7, 6], "to": "player", "stay": True, "lines": [
                    "Zinnia: Ahh, that was fun! Here - a Meteorite Shard. Take it. I won't stop you.",
                    "Zinnia: But tell me, {player_name}... do you really know what that rocket of theirs will do?"],
                 "event": {"lines": ["You received a Meteorite Shard!"], "gift_item": {"METEORITE_SHARD": 1}}},
                {"sheet": "mon:293", "from": [8, 6], "to": [8, 6], "stay": True, "cry": 293},
                {"as": 0, "path": [[7, 5], [7, 4]]}, {"as": 1, "path": [[8, 5], [8, 4]], "concurrent": True},
                {"as": 0}, {"as": 1},
                {"you_by": [], "lines": [
                    "Your PokeNav Plus rings: an Entry Call!",
                    "Steven: {player_name}, did you get the Meteorite Shard? Wonderful. Please bring it to the Space Center in Mossdeep."]}]})


def _delta_b(maps):
    """The Delta Episode, bundle B (G12; Bulbapedia's ORAS walkthrough part 23, ORAS's own scripts where the files have
    them: Meteor Falls zone 72 script 1, the Space Center's grunts zone 337 script 12; the Space Center's 2F talks are
    cutscenes, staged from the walkthrough and zone 338's people). Every line in our own words."""
    m = maps.get("HOENN_SPACE_CENTER")
    if m and len(m.get("floors") or []) > 1:
        f1 = m["floors"][1]
        m.setdefault("figure_floors", {}).update({"Team Grunts (Delta)": 0, "Team Grunt (Delta 2F)": 1})   # (their own floors: not
        #                                                                                                    spread at random)
        for p in f1.get("people") or []:   # (the main story's Steven at the window: not there in the Delta Episode)
            if isinstance(p, dict) and p.get("text") == "Steven ":
                c = p.get("condition") or []
                p["condition"] = (c if isinstance(c, list) else [c]) + ["not:delta_started"]
        # 2F: Steven and Professor Cozmo take the Meteorite Shard; Cozmo's plan, Zinnia's warning, and the second shard.
        f1.setdefault("scenes", []).append({
            "trigger": "enter", "condition": ["got_meteorite_shard", "not:delta_space_center_plan"], "flag": "delta_space_center_plan",
            "oras": [338, 7], "cast": [
                {"sheet": "em_134.png", "from": [10, 5], "to": "player", "stay": True, "lines": [
                    "Steven: {player_name}! You got a Meteorite Shard? Professor - here it is."]},
                {"sheet": "em_46.png", "from": [9, 3], "to": [12, 3], "stay": True, "look": "you", "lines": [
                    "Cozmo: Splendid! Now listen. The rocket runs on Infinity Energy - and we'll add the energy in Key Stones to it.",
                    "Cozmo: Together that's as much power as a Mega Evolution. Fired from the rocket, it will open a warp hole...",
                    "Cozmo: ...and the meteoroid will fall through it, far away from us!"]},
                {"sheet": "g5_zinnia.png", "from": [15, 5], "path": [[14, 5], [14, 4], [14, 3]], "stay": True, "look": "you", "lines": [
                    "Zinnia: Infinity Energy again? Then you'll only make the same mistake as long ago.",
                    "Zinnia: No - something even worse. All that knowledge, and that's the best plan you have?"]},
                {"sheet": "mon:293", "from": [15, 6], "path": [[15, 5], [15, 4]], "stay": True, "concurrent": True},
                {"as": 2, "path": [[14, 4], [14, 5], [15, 5]]}, {"as": 3, "path": [[15, 5], [15, 6]], "concurrent": True},
                {"as": 2}, {"as": 3},
                {"as": 1, "lines": [
                    "Cozmo: Ahem. One shard isn't enough, though. The warp hole needs a second, purer one...",
                    "Cozmo: ...and the only place to find one is Meteor Falls."]},
                {"as": 0, "lines": ["Steven: Then I'm going to Meteor Falls. Follow me as soon as you can, {player_name}."]},
                {"as": 0, "path": [[14, 2], [14, 3], [14, 4], [15, 4], [15, 5]]}, {"as": 0}]})
        # After the multi battle (2F): Aster snatches the dimensional shifter, and Zinnia crushes it - it would save this
        # world by sending the meteoroid to another one. She takes the admin's Key Stone and goes for their leader's next.
        f1["scenes"].append({
            "trigger": {"zone": [0, 0, 16, 10]}, "condition": ["delta_space_center_multi", "not:delta_shifter_crushed"],
            "flag": "delta_shifter_crushed", "cast": [
                {"sheet": "em_134.png", "from": [14, 2], "to": [14, 2], "face": "l", "stay": True, "lines": [
                    "Steven: It's over. Now, give back the dimensional shifter - the Link Cable can't work without it."]},
                {"sheet": "mon:293", "from": [15, 5], "path": [[15, 4], [15, 3], [14, 3]], "emote": True, "cry": 293, "stay": True,
                 "lines": ["Aster: Murrr!", "Aster snatched the dimensional shifter!"]},
                {"sheet": "g5_zinnia.png", "from": [15, 5], "path": [[15, 4], [15, 3]], "stay": True, "look": "you", "lines": [
                    "Zinnia: Good boy, Aster. This little thing could save our world, all right...",
                    "Zinnia: But my people's stories say Mega Evolution bends space - and that there's another world, a lot like this one.",
                    "Zinnia: A world with no Mega Evolution, no ancient war, no weapon. If the meteoroid lands there, nobody can stop it."]},
                {"as": 2, "shake": True, "lines": ["Zinnia crushed the dimensional shifter!",
                                                   "Zinnia: I'll protect both worlds - my own way."]},
                {"as": 0, "lines": ["Steven: No... that was our only hope..."]},
                {"as": 2, "path": [[14, 3]], "lines": [
                    "Zinnia snatched the Key Stone from {admin_b}!",
                    "Zinnia: Thanks for this. Next is your leader's Key Stone - I'll go and get it at your base."]},
                {"as": 2, "path": [[15, 3], [15, 4], [15, 5]]}, {"as": 1, "path": [[15, 3], [15, 4], [15, 5]], "concurrent": True},
                {"as": 2}, {"as": 1}]})
        # 1F (ORAS zone 337 script 12): the team's grunts hold the stairs; they line up, and battle you all at once.
        f0 = m["floors"][0]
        for ver, team, pic in (("OMEGA_RUBY", "Magma", "magma_grunt.png"), ("ALPHA_SAPPHIRE", "Aqua", "aqua_grunt.png")):
            f0.setdefault("scenes", []).append({
                "trigger": "enter", "condition": ["delta_shifter_stolen", "hoenn_version:" + ver, "not:delta_space_center_horde"],
                "flag_condition": "not delta_space_center_horde_met", "flag": "delta_space_center_horde_met", "oras": [337, 12],
                "event": {"flag": "delta_space_center_horde", "battle": {
                    "name": f"Team {team} Grunts", "class": "TEAM_" + team.upper(), "sprite": pic, "team": [262] * 5, "levels": [25] * 5,
                    "rewards": {"balls": 3}, "dialogue": {"player_won": ["Grunt: All five of us... beaten by one kid!"]}}},
                "cast": [{"sheet": "@grunt", "from": [x, 3], "to": [x, 3], "face": "d", "stay": True} for x in (9, 10, 11, 12, 13)] + [
                    {"as": 2, "path": [[11, 4]], "emote": True, "lines": ["Grunt: It's the Champion! Nobody goes up those stairs!"]},
                    {"as": 0, "path": [[9, 4]], "lines": ["Grunt: Our Admin's busy up there."]},
                    {"as": 4, "path": [[13, 4]], "lines": ["Grunt: All together now - get 'em!"]}]})
    m = maps.get("MOSSDEEP_CITY")
    if m:
        # Outside the Space Center: this version's admin and grunts hurrying in, the dimensional shifter with them.
        m.setdefault("scenes", []).append({
            "trigger": {"zone": [62, 19, 66, 24]}, "condition": ["delta_shifter_stolen", "not:delta_admin_space_glimpse"],
            "flag": "delta_admin_space_glimpse", "cast": [
                {"sheet": "@grunt", "from": [63, 17], "to": [63, 17], "face": "u", "stay": True, "look": [64, 17]},
                {"sheet": "@grunt", "from": [65, 17], "to": [65, 17], "face": "u", "stay": True, "concurrent": True},
                {"sheet": "@admin_b", "from": [64, 17], "to": [64, 17], "face": "u", "stay": True, "concurrent": True},
                {"as": 2, "lines": ["{admin_b}: Inside, quickly! The rocket's upstairs - and so is that meddling Steven."]},
                {"as": 2, "path": [[64, 16], [64, 15]]},
                {"as": 0, "path": [[64, 17], [64, 16], [64, 15]], "concurrent": True},
                {"as": 1, "path": [[64, 17], [64, 16], [64, 15]], "concurrent": True},
                {"as": 2}, {"as": 0}, {"as": 1, "look": "you"}]})
    m = maps.get("HOENN_METEOR_FALLS")
    if m and len(m.get("floors") or []) > 1:
        # Meteor Falls' upper room (ORAS zone 72 script 1): Steven with the Draconids' elder. She tells of Rayquaza and the
        # first Mega Evolution, and of the Lorekeeper - Zinnia, who taught the team to wake the ancient ones.
        m["floors"][1].setdefault("scenes", []).append({
            "trigger": {"zone": [8, 4, 12, 5]}, "condition": ["delta_space_center_plan", "not:delta_draconid_story"],
            "flag": "delta_draconid_story", "oras": [72, 1], "cast": [
                {"sheet": "em_134.png", "from": [10, 3], "to": [10, 3], "face": "l", "emote": True, "stay": True,
                 "lines": ["Steven: {player_name}, over here."]},
                {"you": [[9, 4], [9, 3]], "face": "r"},
                {"as": 0, "face": "r", "lines": ["Steven: This is an elder of the Draconids - the people who keep the story of Mega Evolution."]},
                {"person": "AN OLD WOMAN", "lines": [
                    "Elder: Long ago, whenever disaster came to Hoenn, Rayquaza came down and saved us.",
                    "Elder: Our Lorekeeper made a wish before a stone that shone like a rainbow, and Rayquaza was wrapped in light...",
                    "Elder: ...and it changed. Strong enough to stand against even the ancient ones. Later, people called it Mega Evolution.",
                    "Elder: Today's Lorekeeper is Zinnia. It was she who taught {team} how to wake the ancient Pok\u00e9mon...",
                    "Elder: ...so that Rayquaza would come - and stop the falling star."]},
                {"as": 0, "lines": ["Steven: Zinnia did that? Knowing how many people the ancient ones could hurt?"]},
                {"person": "AN OLD WOMAN", "lines": [
                    "Elder: The world keeps its balance. Even your plan asks something in return, young man.",
                    "Elder: And Zinnia will hold to hers until the very end - even if it costs her own life."]},
                {"as": 0, "lines": ["Steven: ...I need to think about this. I'm going back to Devon, {player_name}."]},
                {"as": 0, "path": [[10, 4], [9, 4], [9, 5], [9, 6], [9, 7]]}, {"as": 0}]})
    m = maps.get("RUSTBORO_CITY")
    if m:
        # Devon (after Meteor Falls): a scientist runs out with the team's grunts on his heels. Beat all three; then he tells
        # you they took the dimensional shifter - the Link Cable's control device - to the Space Center.
        m.setdefault("scenes", []).append({
            "trigger": {"zone": [7, 16, 24, 25]}, "condition": ["delta_draconid_story", "not:delta_devon_raid_seen"],
            "flag": "delta_devon_raid_seen", "cast": [
                {"sheet": "em_46.png", "from": [11, 15], "path": [[11, 16], [11, 17]], "emote": True, "look": "you", "lines": [
                    "Scientist: Help! Somebody help! {team} burst into Devon!"]},
                {"person": "Team Magma Grunt (Devon 1)", "lines": ["Grunt: Out of the way! Orders from the top!"]},
                {"person": "Team Aqua Grunt (Devon 1)", "lines": ["Grunt: Out of the way! Orders from the top!"]}]})
        m["scenes"].append({
            "trigger": {"zone": [0, 0, 40, 40]}, "condition": ["h4_rustboro_city_delta_grunt_1", "h4_rustboro_city_delta_grunt_2",
                                                                "h4_rustboro_city_delta_grunt_3", "not:delta_shifter_stolen"],
            "flag": "delta_shifter_stolen", "cast": [
                {"sheet": "em_46.png", "from": [11, 15], "to": "player", "stay": True, "lines": [
                    "Scientist: Thank you! But it's too late - one of them got away with the dimensional shifter.",
                    "Scientist: It controls the Link Cable! Without it the rocket plan can't work.",
                    "Scientist: I think they're heading for the Space Center in Mossdeep - and Steven's there!"]},
                {"as": 0, "path": [[11, 16], [11, 15]]}, {"as": 0}]})


def _delta_c(maps):
    """G12 bundle C (12-14): the Delta Episode from the hideout to Sky Pillar's five floors (ORAS zone 97 script 1, the
    Space Center, Sootopolis zone 20, Route 131 zone 60, Sky Pillar zone 176). Lines in our own words."""
    m = maps.get("HOENN_TEAM_HIDEOUT")
    if m and len(m.get("floors") or []) > 2:
        # The leader's room (ORAS zone 97 script 1): Zinnia has just beaten this version's leader; she snatches his Key
        # Stone, tells you to follow her to the old sealed tower and goes. The leader has his admin hand you his Mega Stone,
        # then Steven calls. ORAS's room onto B2F's east room, round the spot Matt stood in.
        f2 = m["floors"][2]
        for ver, stone, name in (("OMEGA_RUBY", "CAMERUPTITE", "Cameruptite"), ("ALPHA_SAPPHIRE", "SHARPEDONITE", "Sharpedonite")):
            f2.setdefault("scenes", []).append({
                "trigger": {"zone": [15, 2, 33, 9]}, "condition": ["delta_shifter_crushed", "hoenn_version:" + ver, "not:delta_hideout_keystone"],
                "flag": "delta_hideout_keystone", "oras": [97, 1], "cast": [
                    {"sheet": "@leader", "from": [24, 12], "to": [24, 12], "face": "u", "stay": True, "look": [24, 11]},
                    {"sheet": "@admin_a", "from": [26, 12], "to": [26, 12], "face": "l", "stay": True, "concurrent": True},
                    {"sheet": "g5_zinnia.png", "from": [24, 11], "to": [24, 11], "face": "d", "stay": True, "concurrent": True},
                    {"sheet": "mon:293", "from": [25, 11], "to": [25, 11], "face": "d", "stay": True, "concurrent": True},
                    {"as": 0, "lines": ["{leader}: Ngh... Beaten - by her?!"]},
                    {"as": 2, "lines": ["Zinnia: And the winner is... me! Nice work, Aster."]},
                    {"as": 3, "cry": 293, "lines": ["Aster: Murrr! Murrr!"]},
                    {"as": 2, "face": "u", "emote": True, "lines": [
                        "Zinnia: Oh, hey, {player_name}! Don't just stand there - come say hi."]},
                    {"as": 0, "emote": True, "lines": ["{leader}: You?! What are you doing here?"]},
                    {"as": 2, "face": "d", "lines": [
                        "Zinnia: A minute too late, I'm afraid.",
                        "Zinnia grabbed the Key Stone from {leader}!"]},
                    {"as": 1, "emote": True, "lines": ["{admin}: {leader}! Are you all right?"]},
                    {"as": 2, "face": "u", "lines": [
                        "Zinnia: That's every piece, Aster. Now we can call Rayquaza down.",
                        "Zinnia: Come after me, {player_name}. I'll be at the old tower that's been sealed since ancient times.",
                        "Zinnia: Don't know it? Ask your old Champion. See you there!"]},
                    {"as": 2, "path": [[23, 11], [20, 11], [17, 11], [16, 11]]},
                    {"as": 3, "path": [[25, 10], [21, 10], [17, 10], [16, 10]], "concurrent": True},
                    {"as": 2}, {"as": 3},
                    {"as": 0, "face": "u", "lines": [
                        "{leader}: Hmph. What use is a Mega Stone without a Key Stone to go with it?",
                        "{leader}: {admin}. Give the kid my " + name + "."]},
                    {"as": 1, "face": "u", "lines": [
                        "{admin}: ...Are you sure? ...All right. Here."],
                     # (one of each stone, 12-15: the floor's glint before the League - Jordan 11-06 - and this gift share a flag)
                     "event": {"lines": ["You received the " + name + "!"], "gift_item": {stone: 1}, "flag": "got_" + stone.lower(),
                               "done": ["{admin}: ...You already have one? Then keep it. You'll need it."]}},
                    {"as": 0, "lines": [
                        "{leader}: That woman is no ordinary Trainer. Whatever she's after, you're the one who can stop her."]},
                    {"you_by": [], "lines": [
                        "Your PokeNav Plus rings: an Entry Call!",
                        "Steven: {player_name}! Are you all right? ...She took the Key Stone, and spoke of an old sealed tower?",
                        "Steven: I think I see now. Meet me at the Space Center in Mossdeep."]}]})
    m = maps.get("HOENN_SPACE_CENTER")
    if m and len(m.get("floors") or []) > 1:
        # Steven again on 2F: only a Lorekeeper can open Sky Pillar - and Wallace is one. Find him at the Cave of Origin.
        m["floors"][1].setdefault("scenes", []).append({
            "trigger": "enter", "condition": ["delta_hideout_keystone", "not:delta_lorekeeper_told"], "flag": "delta_lorekeeper_told",
            "cast": [
                {"sheet": "em_134.png", "from": [14, 4], "to": "player", "stay": True, "lines": [
                    "Steven: Thank you for coming, {player_name}. The tower Zinnia spoke of must be Sky Pillar.",
                    "Steven: It has been sealed for ages. Only a Lorekeeper - one who keeps the old knowledge - can open it.",
                    "Steven: Wallace is one of them. He should be at the Cave of Origin in Sootopolis City.",
                    "Steven: I'll stay here with the professor and work on another way to stop the meteoroid. Zinnia is yours. Good luck!"]},
                {"as": 0, "path": [[14, 3], [14, 4], [14, 5]]}, {"as": 0}]})
    m = maps.get("SOOTOPOLIS_CITY")
    if m:
        # Outside the Cave of Origin (ORAS zone 20 script 1): Wallace, of Sootopolis's old line, will open Sky Pillar for
        # you - an altar to Rayquaza on one of Route 131's islets - and goes ahead.
        m.setdefault("scenes", []).append({
            "trigger": {"zone": [21, 5, 33, 9]}, "condition": ["delta_lorekeeper_told", "not:delta_wallace_sootopolis"],
            "flag": "delta_wallace_sootopolis", "oras": [20, 1], "cast": [
                {"sheet": "g5_hoenn_wallace.png", "from": [25, 3], "to": "player", "emote": True, "stay": True, "lines": [
                    "Wallace: {player_name}. Steven told me you'd come.",
                    "Wallace: My family descends from Sootopolis's first people. I can open the way into Sky Pillar for you.",
                    "Wallace: The tower is an altar raised to Rayquaza. Only the Draconids know how to call it down.",
                    "Wallace: It stands on a small islet on Route 131. I'll go ahead and break the seal - follow when you're ready."]},
                {"as": 0, "path": [[25, 4], [25, 3]]}, {"as": 0}]})
    m = maps.get("HOENN_SKY_PILLAR")
    if m and len(m.get("floors") or []) > 6:
        # Sky Pillar 1F-5F (ORAS zone 176): Zinnia waits on each floor and tells the next part of the Draconids' story,
        # then climbs on ahead. ORAS's one tall room onto Emerald's five small floors.
        chapters = [
            (2, {"zone": [9, 2, 13, 6]}, [10, 3], [[10, 2]], [
                "Zinnia: Long ago, the world brimmed with energy, and Primal Groudon and Primal Kyogre fought over it without end.",
                "Zinnia: People could only watch as disaster followed disaster.",
                "Zinnia: Then a rain of meteoroids fell from the dark beyond the sky - onto a waterfall where a tribe of dragon tamers lived..."]),
            (3, {"zone": [0, 2, 4, 6]}, [2, 4], [[2, 3], [2, 2], [3, 2]], [
                "Zinnia: The fallen stones shone like rainbows, as if alive. Drawn by that light, a Pokemon glowing emerald came down from the heavens.",
                "Zinnia: Rayquaza. It overpowered both Primal Pokemon, and peace returned. The people called it their savior.",
                "Zinnia: A thousand years on, a far bigger meteoroid struck the sea. The crater it left became Sootopolis."]),
            (4, {"zone": [10, 2, 13, 5]}, [12, 3], [[12, 2], [11, 2]], [
                "Zinnia: That strike split the land, and natural energy poured out. The Primal pair woke again, hungry for it.",
                "Zinnia: The people remembered, and wished for the emerald Pokemon. The great Meteorite in Sootopolis blazed like a Key Stone.",
                "Zinnia: Rayquaza came again - and as the people prayed, it changed, wrapped in light, into a form beyond anything known."]),
            (5, {"zone": [2, 2, 6, 3]}, [4, 2], [[3, 2]], [
                "Zinnia: Its golden streamers filled the sky. The wind and emerald light drained the Primal pair, and they sank away into land and sea.",
                "Zinnia: A tall stranger from a distant land saw it all, and named it Delta - born of the world's turmoil, calming it through people's wishes and the stones.",
                "Zinnia: So the Draconids built this tower to hold the rainbow stone, and painted their history on its walls."]),
            (6, {"zone": [10, 2, 13, 4]}, [12, 3], [[11, 3], [10, 3], [10, 2]], [
                "Zinnia: A thousand years of peace followed. But the Draconids knew their history turns in circles.",
                "Zinnia: They foretold another meteoroid - bigger than any before, big enough to end the world.",
                "Zinnia: The Lorekeepers' answer: call Rayquaza down before it strikes. That's why I'm here."])]
        for n, (fl, trig, at, way, lines) in enumerate(chapters, 1):
            flag = "delta_pillar_ch%d" % n
            m["floors"][fl].setdefault("scenes", []).append({
                "trigger": trig, "condition": ["delta_wallace_131", "not:" + flag] + (["delta_pillar_ch%d" % (n - 1)] if n > 1 else []),
                "flag": flag, "oras": [176, n], "cast": [
                    {"sheet": "g5_zinnia.png", "from": at, "to": at, "face": "d", "stay": True, "look": at, "lines": lines},
                    {"as": 0, "path": way}, {"as": 0, "look": "you"}]})



def _delta_d(maps):
    """G12 bundle D (12-14): the Sky Pillar's apex, in ORAS's order (Walkthrough Part 23): Zinnia and Aster under the meteor
    shower, she knocks you out and calls Rayquaza; it can't Mega Evolve until your Meteorite Shard lights up and it swallows
    it; it tests you (SUMMON RAYQUAZA); Zinnia teaches it Dragon Ascent and battles you; then the ride into space
    (src/states/delta_ride.py) and Deoxys; back on top, the ending (src/states/delta_ending.py). ORAS zone 181's scenes onto
    Emerald's top floor (floor 7)."""
    m = maps.get("HOENN_SKY_PILLAR")
    if not m or len(m.get("floors") or []) < 8:
        return
    top = m["floors"][7]
    top.setdefault("scenes", []).append({
        "trigger": {"zone": [9, 10, 19, 12]}, "condition": ["delta_pillar_ch5", "not:delta_apex_scene"],
        "flag": "delta_apex_scene", "oras": [181, 4], "cast": [
            {"sheet": "g5_zinnia.png", "from": [14, 6], "to": [14, 6], "face": "u", "stay": True, "look": [14, 7]},
            {"sheet": "mon:293", "from": [13, 6], "to": [13, 6], "face": "u", "stay": True, "concurrent": True},
            {"as": 0, "lines": ["Streaks of light cross the night sky - the meteor shower has begun."]},
            {"as": 0, "lines": [
                "Zinnia: Pretty, isn't it? I used to watch these with someone. My very first Aster.",
                "Zinnia: Some things you lose, you never get back. I'm not letting this world be one of them."]},
            {"as": 1, "cry": 293, "lines": ["Aster: Murrr..."]},
            {"as": 0, "face": "d", "emote": True, "lines": [
                "Zinnia: Sorry, {player_name}. This next part is mine alone. Aster - Hyper Voice!"]},
            {"as": 1, "shake": True, "lines": ["A roaring blast of sound! Everything goes dark..."]},
            {"as": 0, "lines": ["...When you come to, Zinnia is kneeling before the altar."]},
            {"as": 0, "face": "u", "lines": [
                "Zinnia: Lord of the sky, guardian of this land - hear me! The Lorekeeper calls you!"]},
            {"sheet": "mon:384", "from": [14, 2], "to": [14, 4], "face": "d", "stay": True, "cry": 384, "shake": True},
            {"as": 0, "emote": True, "lines": [
                "Zinnia: You came...! Now, Rayquaza - Mega Evolve! Stop the meteoroid!"]},
            {"as": 0, "lines": ["Rayquaza only looks down at her. Nothing happens."]},
            {"as": 0, "lines": [
                "Zinnia: No... The stones inside it have faded after all these centuries. It can't change any more...",
                "Zinnia: Then everything I've done... was for nothing."]},
            {"as": 0, "lines": ["Your Meteorite Shard starts to glow, bright as a Key Stone!"]},
            {"as": 2, "emote": True, "cry": 384, "shake": True, "lines": ["Rayquaza swooped down and swallowed the glowing shard!"]},
            {"as": 0, "face": "d", "emote": True, "lines": [
                "Zinnia: The power's back in it - I can feel it! Ha... of course it was you, {player_name}.",
                "Zinnia: But Rayquaza won't fly for just anyone. It wants to see what you're made of. Show it!"]},
            {"as": 2}, {"as": 0, "path": [[13, 6]], "face": "d"}, {"as": 1}]})
    top["scenes"].append({
        "trigger": {"zone": [9, 4, 19, 17]}, "condition": ["rayquaza_awakened", "not:delta_dragon_ascent"],
        "flag": "delta_dragon_ascent", "oras": [181, 5], "cast": [
            {"sheet": "g5_zinnia.png", "from": [13, 6], "to": "player", "emote": True, "stay": True, "lines": [
                "Zinnia: It chose you. ...Good. I knew it would.",
                "Zinnia: One last thing I can give it - the move the Draconids kept for it alone. Hold still, Rayquaza."],
             "event": {"teach": {"384": {"move": "DRAGON-ASCENT", "replace": "FLY"}}}},
            {"as": 0, "lines": [
                "Zinnia: Dragon Ascent. It'll carry the two of you past the sky.",
                "Zinnia: Now - the last duty of the last Lorekeeper. Let me see you ride that power. Battle me!"]}],
        "event": {"flag": "delta_zinnia_defeated", "battle": {
            "name": "Lorekeeper Zinnia", "class": "ROCKET_LEADER", "sprite": "zinnia.png", "team": [706, 697, 334, 715, 373],
            "levels": [60, 60, 60, 60, 62], "is_boss_battle": True, "rewards": {"balls": 10},
            "movesets": {"706": ["DRAGON-PULSE", "MUDDY-WATER", "ICE-BEAM", "THUNDERBOLT"], "697": ["DRAGON-CLAW", "EARTHQUAKE", "STONE-EDGE", "CRUNCH"],
                         "334": ["DRAGON-PULSE", "FLAMETHROWER", "HYPER-VOICE", "MOONBLAST"], "715": ["DRAGON-PULSE", "AIR-SLASH", "SHADOW-BALL", "SUPER-FANG"],
                         "373": ["DRAGON-CLAW", "FIRE-FANG", "THUNDER-FANG", "CRUNCH"]},
            "dialogue": {"player_won": ["Zinnia: Ha! That's the power that'll save Hoenn. I'm sure of it now."],
                         "player_lost": ["Zinnia: Shake it off. The sky's still waiting for you."]}}}})
    top["scenes"].append({   # (back from Deoxys: the ending - Zinnia's letter, the montage, the meteor shower, home; on Omega
        "trigger": {"zone": [0, 0, 40, 40]}, "condition": ["delta_episode_cleared", "not:delta_ending_seen"],   #  Ruby's 3D stages
        "flag": "delta_ending_seen", "cast": [                                                                  #  with our 2D people,
            {"sheet": "mon:293", "from": [13, 6], "to": "player", "emote": True, "stay": True, "lines": [         #  Jordan via the hub)
                "Rayquaza set you down gently on the top of Sky Pillar, and flew off into the clear sky."]}],
        "event": {"minigame": "delta_ending"}})

def apply(maps):
    _slateport_sub(maps)
    _museum_queue(maps)
    _tvs(maps)
    _emerald_paths(maps)
    _lavaridge_pads(maps)
    _slateport_dock(maps)
    _rusturf_west(maps)
    _stray_tiles(maps)
    _r112_cable_side(maps)
    _r112_no_battles(maps)
    _fortree_gym_side(maps)
    _sootopolis_wallace(maps)
    _seafloor_lookout(maps)
    _devon_chase(maps)
    _pyre_admin(maps)
    _woods_researcher(maps)
    _drop_dupes(maps)
    _mauville_slots(maps)
    _coin_case(maps)
    _wally_victory_road(maps)
    _steven_meteor_falls(maps)
    _ship_legends(maps)
    _hideout_one_horde(maps)
    _frontier_slots(maps)
    _wallace_131(maps)
    _jagged_lookout(maps)
    _h7(maps)
    _oras_scenes(maps)
    for key, floor, room, x, y, who in PEOPLE:
        m = maps.get(key)
        if m:
            _F._put(_part(m, floor, room), "N", "people", [[x, y, who]])
    for key, floor, x, y, name in TRAINERS:
        m = maps.get(key)
        if m:
            _F._put(_part(m, floor, None), "X", "trainer_spots", [[x, y, name]])
    for key, floor, x, y, item in HIDDEN:
        m = maps.get(key)
        if m:
            p = _part(m, floor, None)
            p.setdefault("hidden", {})[f"{x},{y}"] = item
    for key, floor, room, text, ev in PATCH:
        m = maps.get(key)
        if not m:
            continue
        p = _part(m, floor, room)
        who = next((q for q in p.get("people") or [] if isinstance(q, dict) and q.get("text") == text), None)
        if who is None:
            print(ascii(f"  hoenn_canon: no {text} on {key}: left out"))
            continue
        who["event"] = dict(who.get("event") or {}, **ev)
    for key, floor, pool in FLOOR_POOLS:
        m = maps.get(key)
        if m:
            _part(m, floor, None)["pool"] = pool
    for key, name in DOUBLES:
        m = maps.get(key)
        for p in ((m.get("floors") or [m]) if m else []):
            for q in p.get("people") or []:
                b = (q.get("event") or {}).get("battle") if isinstance(q, dict) else None
                if isinstance(b, dict) and b.get("name") == name:
                    b["double"] = True
    for key, floor, room, x, y, more in LISTS:
        m = maps.get(key)
        if not m:
            continue
        p = _part(m, floor, room)
        i = _at(p, x, y)
        if i is None:
            print(ascii(f"  hoenn_canon: nobody stands on {key} {room or floor} {x},{y}: {more} left out"))
            continue
        had = p["people"][i]
        p["people"][i] = list(more) + (had if isinstance(had, list) else [had])
    _seabeds(maps)
    _route110_grunts(maps)   # (after PEOPLE: two of the five are placed there)
    _contest_halls(maps)   # (G9 part 2: the Contest Hall lobbies)
