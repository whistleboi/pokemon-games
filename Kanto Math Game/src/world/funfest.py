"""Black 2 / White 2's Funfest Missions and Pass Powers (12-13, Jordan's gap card 5: "Funfest Missions (solo, at the
Entralink) + Pass Powers"), from Bulbapedia's Funfest Mission and Entralink pages.

Missions. Talk to the Entree on the Entralink (reached by the C-Gear from almost any walked place in Unova, or the Nuvema
lab aide): pick a mission and its level, and you're sent back to where you were with a timer running. Each mission's task
is the game's own: sparkling spots to step on (Berries, lost items, ores...), people who turn up on the maps (lost boys,
bargain clerks, the black-clad salesmen, Black Belts and Ace Trainers to battle, Harlequins' memory quizzes, Preschoolers'
rock-paper-scissors, Youngsters wanting an item, Backpackers and Ladies trading), Pokemon from rustling grass, dust clouds
and bird shadows (Audino, Emolga, Steelix, any), the Super Rod, Hidden Grottoes, Foongus hiding as items, the Celestial
Tower's bell, and Eggs hatching. Reach the target in time and the reward is paid as the game pays it (base, bonus score,
the double-score item); the score feeds the Entree (its Black level in Black 2, White in White 2). Levels 2 and 3 open as
you clear the one below; level 4 (the game's button code) opens here once level 3 is cleared. Missions open as the game
opens them (after another mission, after the Champion, a place visited - for the ones a person teaches you, the place
where they stand). The visiting adventurer from the other version hosts missions too: joining theirs feeds the other
colour (as joining a White 2 player's mission does), so every Pass Power can be had alone.
Only the walked route, cave, forest and bridge maps hold a mission's spots and people (the walked towns don't).

Pass Powers. Bought at the Entree with Pass Orbs (one use each), up to three carried in the C-Gear; used from the C-Gear
(the Bag): three minutes of their effect (the S ones longer), HP and PP at once. Which you can buy follows the Entree's
Black and White levels, as Bulbapedia's table. One works at a time.

State (story_flags): ff (the mission running), ff_stars {key: best level}, ff_done {key: times cleared}, ff_hosted,
ff_joined, ff_cleared, ff_best (best total score), ff_exp_black / ff_exp_white, pp_held [keys], pp_on {kind, val, until},
pp_used, ff_return (where the Entralink sends you back to)."""
import random
import time

ORB = "PASS_ORB"


def _m(key, name, minutes, targets, reward, base, bonus=None, kind="sparkle", **kw):
    d = dict(key=key, name=name, minutes=minutes, targets=targets, reward=reward, base=base, bonus=bonus, kind=kind)
    d.update(kw)
    return d


BERRIES_1 = [("ORAN_BERRY", 25), ("RAWST_BERRY", 15), ("PECHA_BERRY", 20), ("CHESTO_BERRY", 15), ("CHERI_BERRY", 20), ("SITRUS_BERRY", 5)]
MISSIONS = [
    _m("first_berry", "The First Berry Search!", 3, (5, 5, 5, 5), ORB, (5, 5, 5, 5), items=BERRIES_1, only=1,
       unlock=[]),
    _m("collect_berries", "Collect Berries!", 3, (3, 6, 12, 25), ORB, (2, 4, 8, 15), ("PREMIER_BALL", 1), items=BERRIES_1,
       unlock=["done:first_berry"]),
    _m("lost_items", "Find Lost Items!", 5, (10, 15, 20, 40), ORB, (3, 5, 10, 15), ("PREMIER_BALL", 1),
       items=[("balls", 20), ("ANTIDOTE", 22), ("FRESH_WATER", 10), ("PARALYZE_HEAL", 22), ("ESCAPE_ROPE", 20), ("BIG_PEARL", 6)],
       unlock=["done:collect_berries"]),
    _m("lost_boys", "Find Lost Boys!", 3, (4, 8, 16, 50), ORB, (4, 8, 16, 25), ("MOOMOO_MILK", 12), kind="npc", who="boy",
       unlock=["done:first_berry"]),
    _m("enjoy_shopping", "Enjoy Shopping!", 3, (3, 6, 12, 25), ORB, (2, 5, 10, 15), ("NUGGET", 1), kind="npc", who="clerk",
       unlock=["done:lost_boys"]),
    _m("find_audino", "Find Audino!", 5, (1, 5, 10, 50), ORB, (5, 10, 20, 50), ("MAX_REPEL", 10), kind="wild", species=531,
       how=("rustle",), unlock=["done:first_berry"]),
    _m("search_pokemon", "Search for {n} Pokemon!", 3, (3, 5, 10, 50), ORB, (5, 10, 15, 20), kind="wild",
       how=("rustle", "ripple", "dust", "shadow"), stop=True, add=30, unlock=["done:find_audino"]),
    _m("martial", "Train with Martial Artists!", 5, (2, 4, 8, 100), ORB, (3, 6, 12, 60), ("MAX_REVIVE", 1), kind="npc",
       who="black_belt", unlock=["visited_CASTELIA_CITY"]),
    _m("sparring", "Sparring with {n} Trainers!", 3, (10, 30, 50, 100), ORB, (2, 4, 8, 10), kind="npc", who="black_belt",
       stop=True, add=60, unlock=["done:martial"]),
    _m("get_rich", "Get Rich Quick!", 3, (3, 6, 12, 25), ORB, (2, 5, 10, 15), ("STAR_PIECE", 5), ver="B2",
       items=[("TINY_MUSHROOM", 20), ("PEARL", 30), ("BIG_PEARL", 10), ("STARDUST", 20), ("BIG_MUSHROOM", 15), ("NUGGET", 5)],
       unlock=["visited_DESERT_RESORT"]),
    _m("treasure_hunting", "Treasure Hunting!", 3, (6, 12, 24, 50), ORB, (2, 5, 10, 15), ("STAR_PIECE", 5), ver="W2",
       items=[("TINY_MUSHROOM", 20), ("PEARL", 10), ("BIG_PEARL", 5), ("STARDUST", 15), ("EVERSTONE", 20), ("ESCAPE_ROPE", 30)],
       unlock=["visited_DESERT_RESORT"]),
    _m("trading", "Exciting Trading!", 5, (2, 4, 8, 50), ORB, (3, 6, 12, 50), ("NUGGET", 1), kind="npc", who="backpacker",
       name_w2="Exhilarating Trading!", unlock=["visited_ANVILLE_TOWN"]),
    _m("find_emolga", "Find Emolga!", 5, (1, 5, 10, 30), ORB, (3, 10, 15, 40), ("MAX_REPEL", 10), kind="wild", species=587,
       how=("rustle",), unlock=["visited_UNOVA_ROUTE_5"]),
    _m("wings", "Wings Falling on the Drawbridge", 3, (5, 10, 40, 100), ORB, (1, 2, 10, 30), ("RARE_CANDY", 1), kind="find",
       find="wing", unlock=["visited_DRIFTVEIL_DRAWBRIDGE"]),
    _m("find_treasures", "Find Treasures!", 3, (5, 10, 20, 100), ORB, (1, 2, 10, 30), ("COMET_SHARD", 1), kind="find",
       find="dust", unlock=["visited_RELIC_PASSAGE_NORTH"]),
    _m("mushrooms", "Mushrooms' Hide-and-Seek!", 5, (3, 10, 30, 5), "BIG_MUSHROOM", (5, 10, 30, 5), ("BALM_MUSHROOM", 1),
       kind="fake", unlock=["visited_UNOVA_ROUTE_6"]),
    _m("ores", "Find Mysterious Ores!", 5, (10, 20, 30, 30), ORB, (1, 2, 3, 5), ("MAX_REVIVE", 5), name_w2="Find Shining Ores!",
       items=[("REVIVE", 25), ("RED_SHARD", 25), ("BLUE_SHARD", 25), ("FIRE_STONE", 10), ("WATER_STONE", 10), ("DUSK_STONE", 5)],
       items_w2=[("REVIVE", 25), ("YELLOW_SHARD", 25), ("GREEN_SHARD", 25), ("THUNDER_STONE", 10), ("LEAF_STONE", 10),
                 ("SHINY_STONE", 5)], unlock=["visited_CHARGESTONE_CAVE"]),
    _m("lost_treasures", "The {n} Lost Treasures", 5, (2, 4, 10, 30), ORB, (2, 4, 10, 30), stop=True, add=30, rare=True,
       items=[("PEARL", 20), ("BIG_PEARL", 20), ("TINY_MUSHROOM", 30), ("STARDUST", 20), ("RELIC_GOLD", 8), ("RELIC_VASE", 2)],
       unlock=["done:ores"]),
    _m("big_harvest", "Big Harvest of Berries!", 3, (6, 12, 24, 100), ORB, (3, 6, 8, 50), ("LUM_BERRY", 10),
       items=[("ORAN_BERRY", 20), ("LUM_BERRY", 5), ("ASPEAR_BERRY", 20), ("SITRUS_BERRY", 20), ("PERSIM_BERRY", 20),
              ("LEPPA_BERRY", 15)], unlock=["visited_MISTRALTON_CITY"]),
    _m("ring_bell", "Ring the Bell...", 3, (1, 2, 8, 10), ORB, (3, 6, 12, 30), ("STAR_PIECE", 5), kind="bell",
       unlock=["visited_CELESTIAL_TOWER"]),
    _m("bell_times", "The Bell That Rings {n} Times", 3, (3, 5, 7, 10), ORB, (1, 3, 12, 30), kind="bell", stop=True, add=60,
       unlock=["done:ring_bell"]),
    _m("path_ace", "Path to an Ace!", 5, (3, 6, 12, 50), ORB, (3, 6, 12, 50), ("RARE_CANDY", 1), kind="npc", who="ace",
       unlock=["visited_OPELUCID_CITY"]),
    _m("shocking", "Shocking Shopping!", 3, (4, 8, 32, 100), ORB, (4, 8, 15, 100), ("RARE_CANDY", 1), kind="npc", who="salesman",
       stock="shocking", unlock=["visited_UNDELLA_TOWN"]),
    _m("memory", "Memory Training!", 3, (6, 10, 12, 50), "HEART_SCALE", (3, 4, 5, 10), kind="npc", who="harlequin", stop=True,
       add=30, unlock=["visited_HUMILAU_CITY"]),
    _m("memory_limit", "Push the Limit of Your Memory...", 5, (5, 10, 40, 10), ORB, (6, 12, 40, 1), ("HEART_SCALE", 5),
       kind="npc", who="harlequin", unlock=["done:memory"]),
    _m("rustling", "Find Rustling Grass!", 10, (5, 10, 20, 100), ORB, (5, 10, 20, 50), ("MAX_REPEL", 10), kind="wild",
       how=("rustle", "ripple", "dust", "shadow"), unlock=["beat_unova_champion"]),
    _m("shards", "Find Shards!", 3, (3, 16, 32, 100), ORB, (2, 4, 8, 30), ("STAR_PIECE", 5),
       items=[("RED_SHARD", 25), ("BLUE_SHARD", 25), ("YELLOW_SHARD", 25), ("GREEN_SHARD", 25)], unlock=["beat_unova_champion"]),
    _m("forgotten", "Forgotten Lost Items!", 2, (5, 10, 50, 100), ORB, (1, 2, 10, 30), ("PREMIER_BALL", 5),
       name_w2="Not-Found Lost Items!",
       items=[("ESCAPE_ROPE", 25), ("SUPER_POTION", 25), ("MAX_REPEL", 25), ("MAGMARIZER", 10), ("DUBIOUS_DISC", 5),
              ("COVER_FOSSIL", 10)],
       items_w2=[("ESCAPE_ROPE", 25), ("HYPER_POTION", 25), ("SUPER_REPEL", 25), ("ELECTIRIZER", 10), ("UP_GRADE", 5),
                 ("PLUME_FOSSIL", 10)], unlock=["beat_unova_champion"]),
    _m("best_price", "What Is the Best Price?", 3, (6, 12, 40, 50), ORB, (2, 4, 8, 10), ("HEART_SCALE", 1), kind="npc",
       who="salesman", stock="best", name_w2="What Is the Real Price?", unlock=["beat_unova_champion"]),
    _m("give_item", "Give Me the Item!", 5, (10, 15, 20, 40), "MAX_REPEL", (5, 7, 10, 15), ("PP_MAX", 1), kind="npc",
       who="youngster", unlock=["beat_unova_champion"]),
    _m("trade_up", "Do a Great Trade-Up!", 3, (3, 6, 80, 10), ORB, (5, 8, 10, 5), ("NUGGET", 1), kind="npc", who="lady",
       unlock=["done:give_item"]),
    _m("grottoes", "Search Hidden Grottoes!", 10, (1, 3, 10, 3), ORB, (3, 10, 30, 10), ("BIG_MUSHROOM", 10), kind="grotto",
       unlock=["beat_unova_champion"]),
    _m("grottoes_vs", "Noisy Hidden Grottoes!", 10, (3, 5, 10, 30), ORB, (3, 10, 20, 30), ("PREMIER_BALL", 5), kind="grotto",
       name_w2="Quiet Hidden Grottoes!", unlock=["done:grottoes"]),
    _m("fishing", "Fishing Competition!", 3, (5, 10, 20, 30), ORB, (3, 6, 12, 50), ("DIVE_BALL", 10), kind="fish",
       unlock=["has_item:SUPER_ROD"]),
    _m("mulch", "Mulch Collector!", 3, (6, 12, 24, 9), ORB, (1, 2, 4, 2), ("PEARL_STRING", 1),
       items=[("GROWTH_MULCH", 25), ("DAMP_MULCH", 25), ("STABLE_MULCH", 25), ("GOOEY_MULCH", 25)],
       unlock=["visited_ABUNDANT_SHRINE"]),
    _m("hearts", "Where Are Fluttering Hearts?", 5, (10, 20, 40, 100), ORB, (2, 4, 8, 50), ("HEART_SCALE", 10),
       items=[("HEART_SCALE", 20), ("DESTINY_KNOT", 80)], unlock=["beat_unova_champion", "visited_HUMILAU_CITY"]),
    _m("rps", "Rock-Paper-Scissors Competition!", 3, (5, 10, 50, 100), ORB, (10, 15, 30, 100), ("LUCKY_PUNCH", 5), kind="npc",
       who="preschooler", unlock=["visited_STRIATON_CITY"]),
    _m("eggs", "Take a Walk with Eggs!", 10, (3, 12, 50, 100), ORB, (3, 6, 12, 20), ("RARE_CANDY", 1), kind="eggs",
       unlock=["egg"]),
    _m("find_steelix", "Find Steelix!", 5, (1, 5, 10, 30), ORB, (3, 10, 15, 40), ("MAX_REPEL", 10), kind="wild", species=208,
       how=("dust",), unlock=["beat_unova_champion"]),
    _m("berry_adventure", "The Berry-Hunting Adventure!", 3, (5, 20, 30, 100), ORB, (5, 10, 15, 50), ("PREMIER_BALL", 10),
       event=True, items=[("ORAN_BERRY", 20), ("SITRUS_BERRY", 20), ("LEPPA_BERRY", 20), ("CHESTO_BERRY", 20), ("LUM_BERRY", 20)],
       unlock=["meloetta", "visited_CASTELIA_CITY"]),
]
BY_KEY = {m["key"]: m for m in MISSIONS}
DESC = {"sparkle": "Look for shining places on routes, in caves and forests, and step on them!",
        "wild": "Find Pokemon in rustling grass, dust clouds and bird shadows, and defeat or catch them!",
        "find": "Find items from bird shadows and dust clouds!", "fake": "Find Foongus hiding as items, and battle them!",
        "bell": "Ring the bell at the top of the Celestial Tower! (Leave the tower to ring it again.)",
        "fish": "Fish up Pokemon with the Super Rod!", "grotto": "Find Pokemon in Hidden Grottoes!",
        "eggs": "Hatch Pokemon Eggs! Travel a lot!"}
WHO = {"boy": ("Lost boy", "b2_c12.png"), "clerk": ("Bargain clerk", "b2_c53.png"),
       "salesman": ("Man in black", "b2_c52.png"), "black_belt": ("Black Belt", "b2_c46.png"),
       "ace": ("Ace Trainer", "b2_c31.png"), "harlequin": ("Harlequin", "b2_c54.png"),
       "preschooler": ("Preschooler", "b2_c153.png"), "youngster": ("Youngster", "b2_c11.png"),
       "backpacker": ("Backpacker", "b2_c48.png"), "lady": ("Lady", "b2_c17.png")}
NPC_DESC = {"boy": "Find lost children on routes and in caves, and talk to them!",
            "clerk": "Find shop clerks out on the routes, and buy their bargains!",
            "salesman": "Speak to men wearing black, and buy rare items! Every time you speak to them, the prices change.",
            "black_belt": "Fight novice martial artists, and help their training!",
            "ace": "Be a training partner for Ace Trainers!",
            "harlequin": "Speak to Clowns and answer their quizzes!",
            "preschooler": "Find Preschoolers and play rock-paper-scissors!",
            "youngster": "Find Youngsters who lost their items, and help them!",
            "backpacker": "Trade items with Backpackers who travel all over the world!",
            "lady": "Trade items with Ladies out on the routes!"}

BARGAIN = [("ANTIDOTE", 50, 10), ("AWAKENING", 125, 10), ("BURN_HEAL", 125, 10), ("LUXURY_BALL", 400, 5), ("MAX_REPEL", 280, 5),
           ("PARALYZE_HEAL", 100, 10), ("POTION", 150, 10), ("PREMIER_BALL", 500, 5), ("REPEL", 175, 10), ("REVIVE", 600, 5),
           ("SUPER_POTION", 350, 10)]
SHOCKING = [("ORAN_BERRY", 20, 10), ("LEPPA_BERRY", 30, 10), ("SITRUS_BERRY", 30, 10), ("LUM_BERRY", 50, 5), ("LUXURY_BALL", 50, 10),
            ("DUSK_BALL", 50, 10), ("QUICK_BALL", 50, 10), ("MAX_POTION", 100, 10), ("BIG_MUSHROOM", 100, 5), ("HEART_SCALE", 100, 10),
            ("GOOEY_MULCH", 100, 1), ("STAR_PIECE", 200, 5), ("FIRE_STONE", 300, 1), ("THUNDER_STONE", 300, 1),
            ("WATER_STONE", 300, 1), ("LEAF_STONE", 300, 1)]   # (item, price step, odds: the price is step x 8-49)
BEST = [("ORAN_BERRY", 20, 10), ("LEPPA_BERRY", 30, 10), ("SITRUS_BERRY", 30, 10), ("LUM_BERRY", 50, 10), ("HEART_SCALE", 100, 10),
        ("NUGGET", 300, 10), ("OLD_AMBER", 500, 1), ("PP_UP", 980, 5), ("RARE_CANDY", 1000, 10), ("SWEET_HEART", 1000, 10)]
BEST_B2 = [("SUN_STONE", 500, 1), ("DEEP_SEA_TOOTH", 500, 5), ("DOME_FOSSIL", 500, 5), ("ROOT_FOSSIL", 500, 1),
           ("SKULL_FOSSIL", 500, 1), ("COVER_FOSSIL", 500, 1)]
BEST_W2 = [("MOON_STONE", 500, 1), ("DEEP_SEA_SCALE", 500, 5), ("HELIX_FOSSIL", 500, 5), ("CLAW_FOSSIL", 500, 1),
           ("ARMOR_FOSSIL", 500, 1), ("PLUME_FOSSIL", 500, 1)]
WANTED = ["GREAT_BALL", "balls", "LUXURY_BALL", "PREMIER_BALL", "HEAL_BALL", "POTION", "POTION", "ANTIDOTE", "BURN_HEAL",
          "AWAKENING", "PARALYZE_HEAL", "HYPER_POTION", "SUPER_POTION", "FULL_HEAL", "REVIVE", "FRESH_WATER", "SODA_POP",
          "LEMONADE", "SUPER_REPEL", "MAX_REPEL", "REPEL"]   # (Black 2's list without the Mail: Potion twice as likely)
TRADES = {"backpacker": [["ESCAPE_ROPE", "balls", "REPEL", "SUPER_REPEL", "MAX_REPEL", "MAX_REVIVE"],
                         ["POTION", "SUPER_POTION", "ORAN_BERRY", "FRESH_WATER", "MOOMOO_MILK", "RAGE_CANDY_BAR", "OLD_GATEAU"],
                         ["ANTIDOTE", "AWAKENING", "BURN_HEAL", "ICE_HEAL", "PARALYZE_HEAL", "MAX_ELIXIR"],
                         ["EVERSTONE", "HARD_STONE", "BLUE_SHARD", "YELLOW_SHARD", "WATER_STONE", "THUNDER_STONE", "RED_SHARD",
                          "GREEN_SHARD", "FIRE_STONE", "LEAF_STONE"]],
          "lady": [["ESCAPE_ROPE", "REPEL", "balls", "ELIXIR", "LUCK_INCENSE", "METAL_COAT"],
                   ["POTION", "HYPER_POTION", "MAX_POTION", "FRESH_WATER", "STICK", "ODD_INCENSE"],
                   ["GOOEY_MULCH", "GROWTH_MULCH", "STABLE_MULCH", "DAMP_MULCH", "THICK_CLUB", "REAPER_CLOTH"],
                   ["RED_SHARD", "BLUE_SHARD", "YELLOW_SHARD", "GREEN_SHARD", "OVAL_STONE", "DAWN_STONE"]]}
BELTS = [("Mathis", 532), ("Donny", 559), ("Grigor", 447), ("Andrey", 532), ("Gordon", 559), ("Rodrigo", 447)]
ACES = [("Layla", 563), ("Trish", 581), ("Jacqueline", 530), ("Eve", 586), ("Nina", 596), ("Natasha", 614)]
FAKE_SPOTS = {"UNOVA_ROUTE_6": (590, 3), "UNOVA_ROUTE_7": (590, 2), "UNOVA_ROUTE_11": (591, 2), "UNOVA_ROUTE_22": (591, 2),
              "UNOVA_ROUTE_23": (591, 3)}   # (where Black 2's disguised Foongus / Amoonguss sit)

# ---- Pass Powers: (kind, name, [(arrows, orbs, min Black, min White, minutes, value), ...]) - Bulbapedia's table
POWERS = [
    ("encounter_up", "Encounter Power", [("+", 2, 9, 3, 3, 1.5), ("++", 3, 12, 8, 3, 2.0), ("+++", 4, 19, 14, 3, 3.0)]),
    ("encounter_down", "Encounter Power", [("-", 2, 0, 5, 3, 0.66), ("--", 3, 0, 10, 3, 0.5), ("---", 4, 0, 26, 3, 0.33)]),
    ("hatching", "Hatching Power", [("+", 3, 0, 13, 3, 1.25), ("++", 4, 0, 22, 3, 1.5), ("+++", 5, 0, 30, 3, 2.0)]),
    ("befriending", "Befriending Power", [("+", 2, 0, 7, 3, 1), ("++", 3, 0, 19, 3, 2), ("+++", 4, 0, 25, 3, 3)]),
    ("bargain", "Bargain Power", [("+", 3, 13, 0, 3, 0.9), ("++", 4, 22, 0, 3, 0.75), ("+++", 5, 30, 0, 3, 0.5)]),
    ("hp", "HP Restoring Power", [("+", 2, 0, 0, 0, 20), ("++", 3, 0, 2, 0, 50), ("+++", 4, 0, 16, 0, 200)]),
    ("pp", "PP Restoring Power", [("+", 2, 7, 0, 0, 5), ("++", 3, 19, 0, 0, 10), ("+++", 4, 25, 0, 0, 999)]),
    ("exp_up", "Exp. Point Power", [("+", 2, 0, 0, 3, 1.2), ("++", 3, 2, 0, 3, 1.5), ("+++", 4, 16, 0, 3, 2.0)]),
    ("exp_down", "Exp. Point Power", [("-", 2, 3, 9, 3, 0.8), ("--", 3, 8, 12, 3, 0.66), ("---", 4, 14, 19, 3, 0.5)]),
    ("prize", "Prize Money Power", [("+", 2, 5, 0, 3, 1.5), ("++", 3, 10, 0, 3, 2.0), ("+++", 4, 26, 0, 3, 3.0)]),
    ("capture", "Capture Power", [("+", 4, 5, 5, 3, 1.1), ("++", 5, 11, 11, 3, 1.2), ("+++", 6, 30, 30, 3, 1.3)]),
    ("exploring", "Exploring Power", [("+", 5, 0, 0, 3, 0.10), ("++", 10, 5, 5, 3, 0.15), ("+++", 15, 15, 15, 3, 0.20),
                                      ("S", 50, 0, 100, 10, 0.20)]),
    ("grotto", "Grotto Power", [("+", 5, 10, 10, 3, 0.10), ("++", 10, 20, 20, 3, 0.20), ("+++", 15, 30, 30, 3, 0.30),
                                ("S", 50, 50, 50, 20, 0.50)]),
    ("lucky", "Lucky Power", [("+", 10, 7, 7, 3, 1), ("++", 20, 21, 21, 3, 2), ("+++", 30, 49, 49, 3, 3), ("S", 50, 100, 0, 10, 3)]),
]
ARROW = {"+": "Lv. 1", "++": "Lv. 2", "+++": "Lv. 3", "-": "Lv. 1", "--": "Lv. 2", "---": "Lv. 3", "S": "S"}


def power_list():
    """[(key, kind, label, orbs, min Black, min White, minutes, value)] - every Pass Power."""
    out = []
    for kind, name, rows in POWERS:
        for arrows, orbs, b, w, mins, val in rows:
            word = ("up " if arrows[0] == "+" and kind.endswith("_up") else "down " if arrows[0] == "-" else "")
            out.append((f"{kind}:{arrows}", kind, f"{name} {word}{ARROW[arrows]}".replace("  ", " "), orbs, b, w, mins, val))
    return out


POWER_BY_KEY = {p[0]: p for p in power_list()}


# ---------------------------------------------------------------- the Entree's levels
def _need(lv):
    """Experience from level lv-1 to lv: 5, 10, 15 ... 45, then 50 a level."""
    return min(50, 5 * lv)


def level_of(exp):
    lv = 0
    while exp >= _need(lv + 1):
        exp -= _need(lv + 1)
        lv += 1
    return lv


def levels(story):
    f = story.story_flags
    return level_of(int(f.get("ff_exp_black", 0))), level_of(int(f.get("ff_exp_white", 0)))


def _gain(story, colour, n):
    """The Entree grows: never more than 10 levels from one mission."""
    f = story.story_flags
    k = "ff_exp_" + colour
    before = level_of(int(f.get(k, 0)))
    exp = int(f.get(k, 0)) + int(n)
    while level_of(exp) > before + 10:
        exp -= 1
    f[k] = exp
    return level_of(exp) - before


def white2(story):
    return story.story_flags.get("unova_version") == "WHITE_2"


def name(m, w2):
    return m.get("name_w2") if w2 and m.get("name_w2") else m["name"]


# ---------------------------------------------------------------- which missions are open
def _cond(story, c):
    f = story.story_flags
    if c.startswith("done:"):
        return int((f.get("ff_done") or {}).get(c[5:], 0)) > 0
    if c.startswith("has_item:"):
        return story.inventory.get(c[9:], 0) > 0
    if c == "egg":
        return any(getattr(p, "is_egg", False) for p in story.player_team if p) or bool(f.get("ff_had_egg")) \
            or int((getattr(story, "feat_counts", {}) or {}).get("UNOVA", {}).get("eggs", 0)) > 0
    if c == "meloetta":
        return any(p and int(getattr(p, "id", 0)) == 648 for p in story.player_team)
    return bool(f.get(c))


def own_list(story, w2=None):
    """The missions of a version (its own exclusives, not the other's)."""
    w2 = white2(story) if w2 is None else w2
    return [m for m in MISSIONS if m.get("ver") in (None, "W2" if w2 else "B2")]


def unlocked(story, visitor=False):
    """The missions you can pick now: your own (or, from the visiting adventurer, theirs: the other version's list)."""
    f = story.story_flags
    w2 = white2(story) != bool(visitor)
    first_done = int((f.get("ff_done") or {}).get("first_berry", 0)) > 0
    out = []
    for m in own_list(story, w2):
        if m["key"] == "first_berry":
            if not first_done and not visitor:
                out.append(m)
            continue
        if not first_done:
            continue
        if all(_cond(story, c) for c in m.get("unlock") or []):
            out.append(m)
    return out


def max_level(story, m):
    if m.get("only"):
        return 1
    stars = int((story.story_flags.get("ff_stars") or {}).get(m["key"], 0))
    return 4 if stars >= 3 else min(3, stars + 1)


def complete(story):
    """Funfest Complete: every mission of your version (no event mission, not the First Berry Search) cleared at Lv. 1-3."""
    stars = story.story_flags.get("ff_stars") or {}
    want = [m for m in own_list(story) if not m.get("event") and m["key"] != "first_berry"]
    return all(int(stars.get(m["key"], 0)) >= 1 for m in want), len(want)


# ---------------------------------------------------------------- a mission running
def active(story):
    ff = story.story_flags.get("ff")
    return ff if isinstance(ff, dict) and ff.get("key") in BY_KEY else None


def mission(story):
    ff = active(story)
    return BY_KEY[ff["key"]] if ff else None


def _now():
    return time.time()


def left(story):
    ff = active(story)
    return max(0, int(round(ff["ends"] - _now()))) if ff else 0


def start(story, key, level, visitor=False):
    m = BY_KEY[key]
    level = max(1, min(int(level), 4))
    story.story_flags["ff"] = {"key": key, "level": level, "target": m["targets"][level - 1], "score": 0,
                               "ends": _now() + m["minutes"] * 60, "seed": random.randrange(1 << 30), "visitor": bool(visitor),
                               "taken": {}, "maps": [], "npc_done": [], "beaten": 0, "right": 0, "bell_in": False,
                               "prices": {}, "asks": {}}
    f = story.story_flags
    if visitor:
        f["ff_joined"] = int(f.get("ff_joined", 0)) + 1
    else:
        f["ff_hosted"] = int(f.get("ff_hosted", 0)) + 1
    return f["ff"]


def score(story, n=1):
    """A point: the score goes up; a mission that adds time adds it; one that stops at its target ends there."""
    ff, m = active(story), mission(story)
    if not ff:
        return
    ff["score"] += n
    if m.get("add"):
        ff["ends"] += m["add"] * n
    if m.get("stop") and ff["score"] >= ff["target"]:
        ff["done_early"] = True


def over(story):
    ff = active(story)
    return bool(ff) and (ff.get("done_early") or _now() >= ff["ends"])


def give_up(story):
    story.story_flags.pop("ff", None)


def _add(story, item, n):
    if item == "balls":
        story.balls_left = getattr(story, "balls_left", 0) + n
        return
    story.add_item(item, n)


def _label(item):
    if item == "balls":
        return "Poke Ball"
    return str(item).replace("_", " ").title().replace("Pp ", "PP ").replace("Hp ", "HP ")


def finish(story):
    """The mission ends (time up, or its target met): the results, paid as the game pays them. Returns the lines."""
    ff, m = active(story), mission(story)
    if not ff:
        return []
    f = story.story_flags
    w2 = white2(story)
    lv, sc, tgt = ff["level"], ff["score"], ff["target"]
    secs = max(0, int(ff["ends"] - _now()))
    f.pop("ff", None)
    title = name(m, w2 != bool(ff.get("visitor"))).replace("{n}", str(tgt))
    lines = [f"Funfest Mission over! {title} (Lv. {lv})", f"Score: {sc} / target {tgt}."]
    f["ff_best"] = max(int(f.get("ff_best", 0)), sc)
    f["ff_total"] = int(f.get("ff_total", 0)) + sc   # (every mission's score added up: the Scored 100 / 1,000 Medals)
    if sc < tgt:
        return lines + ["The mission wasn't cleared. Try again!"]
    base = m["base"][lv - 1]
    bonus = min(99, sc + secs * lv // 45) if m.get("stop") else min(99, sc * lv // 3)
    if m["key"] == "first_berry":
        bonus = 0
    _add(story, m["reward"], base + bonus)
    lines.append(f"Mission cleared! You got {base} {_label(m['reward'])}" + (f" and {bonus} more as a bonus!" if bonus else "!"))
    if m.get("bonus") and lv >= 3 and not m.get("stop") and sc >= 2 * tgt:
        item, n = m["bonus"]
        _add(story, item, n)
        lines.append(f"Double score! You also got {n} {_label(item)}!")
    colour = ("white" if not w2 else "black") if ff.get("visitor") else ("white" if w2 else "black")
    grown = _gain(story, colour, sc)
    if grown:
        b, w = levels(story)
        lines.append(f"The Entree grew! {'Black' if colour == 'black' else 'White'} Lv. {b if colour == 'black' else w}.")
    done = f.setdefault("ff_done", {})
    done[m["key"]] = int(done.get(m["key"], 0)) + 1
    f["ff_cleared"] = int(f.get("ff_cleared", 0)) + 1
    if lv <= 3:
        stars = f.setdefault("ff_stars", {})
        stars[m["key"]] = max(int(stars.get(m["key"], 0)), lv)
    return lines


# ---------------------------------------------------------------- the maps: sparkling spots and mission people
def _where_ok(ds):
    """A walked route, cave, forest or bridge of today's Unova, not a room."""
    story = ds.game.story_manager
    if str(story.get_current_region()).upper() != "UNOVA" or str(ds.area_key).startswith("PAST_"):
        return False
    if ds.area_key in ("ENTRALINK",):
        return False
    f = ds.run.floor
    return not getattr(ds.run, "_indoors", lambda i: False)(ds.run.index) and not getattr(f, "indoors", False)


def _open_tiles(ds):
    from src.dungeon import core
    f = ds.run.floor
    return [(x, y) for y in range(1, f.h - 1) for x in range(1, f.w - 1)
            if f.tile(x, y) in (core.FLOOR, core.GRASS) and not f.occupied(x, y)]


def _map_key(ds):
    return f"{ds.area_key}#{ds.run.index}"


def _spots(ds, ff, m):
    """This map's spots for the mission (the same each time you come, from the mission's seed), minus those taken."""
    key = _map_key(ds)
    cache = getattr(ds, "_ff_cache", None)
    if cache and cache[0] == (ff["seed"], key):
        spots = cache[1]
    else:
        tiles = _open_tiles(ds)
        rng = random.Random(f"{ff['seed']}:{key}")
        if m["kind"] == "fake":
            sp, n = FAKE_SPOTS.get(ds.area_key, (0, 0))
            k = n
        else:
            k = max(2, min(8, len(tiles) // 180))
            if m.get("rare"):
                k = max(1, k // 3)
        spots = rng.sample(tiles, min(k, len(tiles))) if tiles else []
        ds._ff_cache = ((ff["seed"], key), spots)
    taken = set(map(tuple, ff["taken"].get(key, [])))
    return [s for s in spots if tuple(s) not in taken]


def _take(ff, key, spot):
    maps = ff.setdefault("maps", [])
    if key not in maps:
        maps.append(key)
        while len(maps) > 6:   # (only the six latest maps are kept: an older map's spots come back)
            ff["taken"].pop(maps.pop(0), None)
    ff["taken"].setdefault(key, []).append(list(spot))


def sync(ds):
    """Put the mission's people on this map (and take away any whose part is done)."""
    story = ds.game.story_manager
    _fight_won(ds)
    ff, m = active(story), mission(story)
    movers = ds.run.floor.movers
    mine = [mv for mv in movers if isinstance(mv.payload, dict) and mv.payload.get("_ff")]
    if not ff or m["kind"] not in ("npc", "fake") or not _where_ok(ds):
        for mv in mine:
            movers.remove(mv)
        return
    key = _map_key(ds)
    want = {f"{ff['seed']}:{key}:{x},{y}": (x, y) for x, y in _spots(ds, ff, m)}
    for mv in mine:
        if mv.payload.get("_ff") not in want:
            movers.remove(mv)
    have = {mv.payload.get("_ff") for mv in movers if isinstance(mv.payload, dict)}
    from src.dungeon.core import Mover
    for nid, (x, y) in want.items():
        if nid in have:
            continue
        if m["kind"] == "fake":
            label, look = "Item ball", "sheet:w1_item_ball.png"
        else:
            label, look = WHO[m["who"]][0], "sheet:" + WHO[m["who"]][1]
        movers.append(Mover("figure", x, y, {"text": label, "action": "FUNFEST", "_ff": nid, "_look": look}))
    if hasattr(ds, "_sync_figures"):
        ds._sync_figures()


def on_step(ds):
    """After a step on a walked map: onto a sparkle (a point and its item); then the timer. True: something was said."""
    story = ds.game.story_manager
    if not active(story):
        return False
    sync(ds)
    ff, m = active(story), mission(story)
    if over(story):
        ds.say(finish(story))
        sync(ds)
        return True
    if m["kind"] == "bell" and "CELESTIAL_TOWER" not in str(ds.area_key):
        ff["bell_in"] = False
    if m["kind"] == "sparkle" and _where_ok(ds):
        t = tuple(ds.run.player)
        if t in [tuple(s) for s in _spots(ds, ff, m)]:
            _take(ff, _map_key(ds), t)
            items = m.get("items_w2") if white2(story) != bool(ff.get("visitor")) and m.get("items_w2") else m["items"]
            item = random.choices([i for i, _ in items], weights=[w for _, w in items])[0]
            _add(story, item, 1)
            score(story)
            ds.flash(f"Something sparkled! You found a {_label(item)}! ({ff['score']}/{ff['target']})", 120)
            if over(story):
                ds.say(finish(story))
            return False
    return False


def on_town_step(town):
    """A walked town: only the timer (towns hold no spots). Returns lines to say, or None."""
    story = town.game.story_manager
    ff = active(story)
    if ff and "CELESTIAL_TOWER" not in str(story.current_area_key):
        ff["bell_in"] = False
    if ff and over(story):
        return finish(story)
    return None


# ---------------------------------------------------------------- what the game tells this module
def note(game, what, species=None, how=None):
    """Something a mission may count: "wild" (a Pokemon beaten or caught, species, how it was met), "fish", "grotto",
    "wing", "dust", "bell", "egg"."""
    story = game.story_manager
    ff, m = active(story), mission(story)
    if what == "egg":
        story.story_flags["ff_had_egg"] = True
    if not ff:
        return
    k = m["kind"]
    if what == "wild" and k == "wild" and how in m["how"] and (not m.get("species") or int(species or 0) == m["species"]):
        score(story)
    elif what == "wild" and k == "fake" and how == "fake":
        score(story)
    elif what == "fish" and k == "fish":
        score(story)
    elif what == "grotto" and k == "grotto":
        score(story)
    elif what == k or (k == "find" and what == m.get("find")):
        if what == "bell":
            if ff.get("bell_in"):
                return
            ff["bell_in"] = True
        score(story)
    elif what == "egg" and k == "eggs":
        score(story)


def battle_over(battle, how):
    """A wild battle ended ("won", "caught", "fled", "lost"): a mission that counts it scores."""
    game = battle.game
    met = getattr(game, "_ff_meet", None)
    game._ff_meet = None
    if not met or getattr(battle, "_ff_seen", False):
        return
    battle._ff_seen = True
    foe = getattr(battle, "opponent_pokemon", None) or next(iter(getattr(battle, "opponent_team", None) or []), None)
    sp = int(getattr(foe, "id", 0) or 0)
    if met == "fish":
        if how in ("won", "caught", "fled"):
            note(game, "fish")
        return
    if met == "grotto":
        note(game, "grotto")
        return
    if how in ("won", "caught"):
        note(game, "wild", sp, met)


def meet(game, how):
    """A wild Pokemon is about to be met this way: "rustle", "ripple", "dust", "shadow", "fish", "grotto", "fake"."""
    game._ff_meet = how


# ---------------------------------------------------------------- talking to a mission's people
def _pick(state, title, options, then):
    from src.states.systems.pick_list import PickListState
    state.game.change_state(PickListState(state.game, state, title, options, then))


def _gone(ds, mover, said):
    story = ds.game.story_manager
    ff = active(story)
    if ff:
        key = _map_key(ds)
        x, y = mover.x, mover.y
        _take(ff, key, (x, y))
        score(story)
        said = list(said) + [f"({ff['score']}/{ff['target']})"]
    if mover in ds.run.floor.movers:
        ds.run.floor.movers.remove(mover)
    if over(story):
        said = list(said) + finish(story)
    ds.say(said)
    sync(ds)


def talk(ds, mover):
    """Someone of the mission's: what they do (B2W2's own)."""
    story = ds.game.story_manager
    ff, m = active(story), mission(story)
    if not ff:
        ds.say(["..."])
        return
    who = m.get("who") if m["kind"] == "npc" else "fake"
    nid = mover.payload.get("_ff")
    rng = random.Random(f"{nid}:{ff['seed']}")
    if who == "boy":
        _gone(ds, mover, ["I'm lost... Where am I?", f"{ds.game.player_name} showed the boy the Town Map.",
                          "Oh! I know where I am now! Thank you!"])
    elif who == "fake":
        sp = FAKE_SPOTS.get(ds.area_key, (590, 0))[0]
        _fake_battle(ds, mover, sp)
    elif who == "clerk":
        item, price, _ = rng.choices(BARGAIN, weights=[o for *_, o in BARGAIN])[0]
        _buy(ds, mover, item, price, f"Bargain! A {_label(item)} for only ${price}! Want it?")
    elif who == "salesman":
        table = SHOCKING if m.get("stock") == "shocking" else BEST + (BEST_W2 if white2(story) != bool(ff.get("visitor")) else BEST_B2)
        item, step, _ = random.Random(f"{nid}:{ff['seed']}:i").choices(table, weights=[o for *_, o in table])[0]
        price = step * random.randint(8, 49)
        _buy(ds, mover, item, price, f"Psst... A rare {_label(item)}. Yours for ${price:,}. Want it?")
    elif who in ("black_belt", "ace"):
        _battle(ds, mover, who, rng, ff)
    elif who == "harlequin":
        _quiz(ds, mover, ff)
    elif who == "preschooler":
        _rps(ds, mover)
    elif who == "youngster":
        ask = ff["asks"].setdefault(nid, rng.choice(WANTED))
        have = story.balls_left if ask == "balls" else story.inventory.get(ask, 0)

        def chose(v):
            if v != "yes":
                ds.say(["Oh... OK."])
            elif have <= 0:
                ds.say([f"You don't have a {_label(ask)}..."])
            else:
                if ask == "balls":
                    story.balls_left -= 1
                else:
                    story.inventory[ask] = story.inventory.get(ask, 0) - 1
                _gone(ds, mover, [f"You gave the boy a {_label(ask)}.", "Thank you! I won't lose it again!"])
        ds.say([f"I lost my {_label(ask)}... Could you give me one?"],
               lambda: _pick(ds, f"GIVE A {_label(ask).upper()}?", [("Yes", "yes"), ("No", "no")], chose))
    elif who in ("backpacker", "lady"):
        _trade(ds, mover, who, nid, ff)


def _buy(ds, mover, item, price, line):
    story = ds.game.story_manager

    def chose(v):
        if v != "yes":
            ds.say(["Come again!"])
        elif story.money < price:
            ds.say(["You don't have enough money..."])
        elif item != "balls" and story.inventory.get(item, 0) >= 999:
            ds.say(["Your Bag can't hold any more of that."])
        else:
            story.money -= price
            _add(story, item, 1)
            _gone(ds, mover, [f"You bought the {_label(item)} for ${price:,}!", "Thank you!"])
    ds.say([line], lambda: _pick(ds, f"BUY FOR ${price:,}?", [("Yes", "yes"), ("No", "no")], chose))


def _battle(ds, mover, who, rng, ff):
    story = ds.game.story_manager
    beaten = int(ff.get("beaten", 0))
    if who == "black_belt":
        nm, sp = rng.choice(BELTS)
        lv, cls, pic, intro = min(45, 15 + beaten), "BLACK_BELT", "b2_black_belt.png", "Hiyah! Help me train!"
    else:
        nm, sp = rng.choice(ACES)
        lv, cls, pic, intro = 40 + beaten, "ACE_TRAINER", "b2_ace_trainer_f.png", "Let's train together!"
    nid = mover.payload["_ff"]
    flag = "ff_npc_" + str(abs(hash(nid)) % 10 ** 9)
    title = "Black Belt" if who == "black_belt" else "Ace Trainer"
    ev = {"lines": [intro], "flag": flag,
          "battle": {"name": f"{title} {nm}", "class": cls, "sprite": pic, "team": [sp], "levels": [lv],
                     "dialogue": {"player_won": ["You're strong! Thanks for the training!"]}}}
    ff["fight"] = {"flag": flag, "map": _map_key(ds), "spot": [mover.x, mover.y]}   # (kept in the save: the map is rebuilt after a battle)
    from src.states.overworld.common import _run_story_event
    _run_story_event(ds, ev, lambda c: True, lambda lines: ds.say(lines))


def _fight_won(ds):
    """Back on the map after a mission battle: won, the trainer has gone and it's a point. True if so."""
    story = ds.game.story_manager
    ff = active(story)
    fight = (ff or {}).get("fight")
    if not fight:
        return False
    if not story.story_flags.pop(fight["flag"], None):
        return False
    ff.pop("fight", None)
    _take(ff, fight["map"], tuple(fight["spot"]))
    ff["beaten"] = int(ff.get("beaten", 0)) + 1
    score(story)
    for mv in list(ds.run.floor.movers):
        if isinstance(mv.payload, dict) and mv.payload.get("_ff") and (mv.x, mv.y) == tuple(fight["spot"]):
            ds.run.floor.movers.remove(mv)
    ds.flash(f"Thanks for the training! ({ff['score']}/{ff['target']})", 120)
    return True


def _fake_battle(ds, mover, sp):
    from src.pokemon.data import Pokemon
    from src.dungeon.core import Mover
    from src.world import levels as _lv
    raw = ds.game.loader._fetch_raw(id_pool=[sp], area_data=ds.area_data)
    if not raw:
        ds.say(["It's an item... no, it moved!"])
        return
    p = Pokemon(raw, ds.game.assets, size_mult=3.125)
    _lv.set_wild(ds.game, p, ds.area_key)
    story = ds.game.story_manager
    ff = active(story)
    _take(ff, _map_key(ds), (mover.x, mover.y))
    ds.run.floor.movers.remove(mover)
    m = Mover("wild", mover.x, mover.y, p)
    ds.run.floor.movers.append(m)
    meet(ds.game, "fake")
    ds._meet_wild(m)


def _rps(ds, mover):
    def go(v):
        if v is None:
            ds.say(["Aww..."])
            return
        them = random.choice(("Rock", "Paper", "Scissors"))
        if them == v:
            ds.say([f"You: {v}! Preschooler: {them}! A tie! Again!"],
                   lambda: _pick(ds, "ROCK-PAPER-SCISSORS!", [("Rock", "Rock"), ("Paper", "Paper"), ("Scissors", "Scissors")], go))
        elif (v, them) in (("Rock", "Scissors"), ("Paper", "Rock"), ("Scissors", "Paper")):
            _gone(ds, mover, [f"You: {v}! Preschooler: {them}! You win!", "Wow, you're strong!"])
        else:
            ds.say([f"You: {v}! Preschooler: {them}! You lose...", "Hee hee! Play again any time!"])
    ds.say(["Let's play rock-paper-scissors!"],
           lambda: _pick(ds, "ROCK-PAPER-SCISSORS!", [("Rock", "Rock"), ("Paper", "Paper"), ("Scissors", "Scissors")], go))


def _quiz(ds, mover, ff):
    """The Harlequin's memory quiz: a run of Unova Pokemon (3, then more as you get them right), then which was number k."""
    names = _unova_names(ds.game)
    right = int(ff.get("right", 0))
    n = min(10, 3 + max(0, right - 3))
    seq = random.sample(names, n)
    k = random.randrange(n)
    opts = random.sample([x for x in names if x != seq[k]], 4) + [seq[k]]
    random.shuffle(opts)

    def chose(v):
        if v == seq[k]:
            ff["right"] = right + 1
            _gone(ds, mover, ["Correct! Splendid memory!"])
        else:
            ds.say([f"Wrong! It was {seq[k]}. Talk to me again for another!"])
    ds.say(["Remember these Pokemon in order!"] + [f"{i + 1}: {s}!" for i, s in enumerate(seq)],
           lambda: _pick(ds, f"WHICH WAS NUMBER {k + 1}?", [(o, o) for o in opts], chose))


def _unova_names(game):
    out = []
    dex = getattr(getattr(game, "data", None), "data", {}).get("pokedex", {}) if hasattr(game, "data") else {}
    for v in (dex.values() if isinstance(dex, dict) else []):
        if isinstance(v, dict) and 494 <= int(v.get("id", 0) or 0) <= 649 and v.get("name"):
            out.append(str(v["name"]).title())
    return sorted(set(out)) or ["Snivy", "Tepig", "Oshawott", "Patrat", "Lillipup", "Purrloin", "Pidove", "Blitzle",
                                "Roggenrola", "Woobat", "Drilbur", "Audino", "Timburr", "Tympole", "Sewaddle"]


def _trade(ds, mover, who, nid, ff):
    story = ds.game.story_manager
    groups = TRADES[who]
    rng = random.Random(f"{nid}:{ff['seed']}:g")
    g1 = rng.randrange(3)
    g2 = 3 if rng.random() < 0.05 else rng.choice([g for g in range(3) if g != g1])
    want, give = random.choice(groups[g1]), random.choice(groups[g2])
    have = story.balls_left if want == "balls" else story.inventory.get(want, 0)

    def chose(v):
        if v == "well":
            _trade(ds, mover, who, nid, ff)
        elif v != "yes":
            ds.say(["Maybe next time."])
        elif have <= 0:
            ds.say([f"You don't have a {_label(want)}..."])
        else:
            if want == "balls":
                story.balls_left -= 1
            else:
                story.inventory[want] = story.inventory.get(want, 0) - 1
            _add(story, give, 1)
            _gone(ds, mover, [f"You traded your {_label(want)} for a {_label(give)}!", "A great trade!"])
    ds.say([f"Will you trade your {_label(want)} for my {_label(give)}?"],
           lambda: _pick(ds, "TRADE?", [("Yes", "yes"), ("Well...", "well"), ("No", "no")], chose))


# ---------------------------------------------------------------- drawing: sparkles and the timer
def draw(ds, screen, at):
    story = ds.game.story_manager
    ff, m = active(story), mission(story)
    if not ff:
        return
    import math
    import pygame
    if m["kind"] == "sparkle" and _where_ok(ds):
        ms = pygame.time.get_ticks()
        for x, y in _spots(ds, ff, m):
            r = at(x, y)
            for k in range(4):
                ph = (ms / 500.0 + k * 0.25) % 1.0
                a = int(255 * math.sin(ph * math.pi))
                rad = max(2, int(r.w * 0.08 + r.w * 0.1 * math.sin(ph * math.pi)))
                ox = int(r.w * 0.28 * math.cos(k * 1.57 + ms / 700.0))
                oy = int(r.h * 0.22 * math.sin(k * 1.57 + ms / 700.0))
                s = pygame.Surface((rad * 4, rad * 4), pygame.SRCALPHA)
                c = (255, 250, 200, a)
                pygame.draw.line(s, c, (0, rad * 2), (rad * 4, rad * 2), 2)
                pygame.draw.line(s, c, (rad * 2, 0), (rad * 2, rad * 4), 2)
                pygame.draw.circle(s, (255, 255, 255, a), (rad * 2, rad * 2), max(1, rad // 2))
                screen.blit(s, s.get_rect(center=(r.centerx + ox, r.centery + oy)))


def hud(game, screen):
    story = game.story_manager
    ff, m = active(story), mission(story)
    if not ff:
        return
    import pygame
    from src.ui import theme
    secs = left(story)
    w2 = white2(story) != bool(ff.get("visitor"))
    text = f"{name(m, w2).replace('{n}', str(ff['target']))}  {ff['score']}/{ff['target']}  {secs // 60}:{secs % 60:02d}"
    font = pygame.font.Font(None, 30)
    img = font.render(text, True, (255, 255, 255))
    box = pygame.Rect(0, 0, img.get_width() + 28, img.get_height() + 14)
    box.midtop = (screen.get_width() // 2, 8)
    bg = pygame.Surface(box.size, pygame.SRCALPHA)
    bg.fill((20, 24, 40, 210))
    screen.blit(bg, box)
    pygame.draw.rect(screen, (240, 200, 80) if secs > 30 else (230, 90, 80), box, 2)
    screen.blit(img, img.get_rect(center=box.center))
    _ = theme


# ---------------------------------------------------------------- Pass Powers
def can_buy(story, key):
    _k, _kind, _label_, orbs, b, w, _mins, _v = POWER_BY_KEY[key]
    lb, lw = levels(story)
    return (b == 0 and w == 0) or (b > 0 and lb >= b) or (w > 0 and lw >= w)


def buy(story, key):
    p = POWER_BY_KEY[key]
    held = story.story_flags.setdefault("pp_held", [])
    if len(held) >= 3:
        return False, "Your C-Gear can hold three Pass Powers. Use one first."
    if story.inventory.get(ORB, 0) < p[3]:
        return False, f"You need {p[3]} Pass Orbs for that."
    story.inventory[ORB] -= p[3]
    held.append(key)
    return True, f"You registered {p[2]} in your C-Gear!"


def use(story, key):
    """Use a held Pass Power: HP and PP at once, the rest for their minutes (one at a time). Returns the lines."""
    held = story.story_flags.get("pp_held") or []
    if key not in held:
        return ["You don't have that Pass Power."]
    held.remove(key)
    _k, kind, label, _o, _b, _w, mins, val = POWER_BY_KEY[key]
    f = story.story_flags
    f["pp_used"] = int(f.get("pp_used", 0)) + 1
    lead = next((p for p in story.player_team if p and not getattr(p, "is_egg", False)), None)
    if kind == "hp":
        if lead is not None:
            lead.current_hp = min(lead.get_max_hp(), lead.current_hp + int(val))
        return [f"{label}! Your lead Pokemon's HP was restored."]
    if kind == "pp":
        if lead is not None:
            for mv in getattr(lead, "moves", []) or []:
                if isinstance(mv, dict) and "pp" in mv and "max_pp" in mv:
                    mv["pp"] = min(mv["max_pp"], mv["pp"] + int(val))
                elif hasattr(mv, "pp") and hasattr(mv, "max_pp"):
                    mv.pp = min(mv.max_pp, mv.pp + int(val))
            pp = getattr(lead, "pp", None)
            if isinstance(pp, dict):
                full = getattr(lead, "max_pp", None) or {}
                for k in list(pp):
                    pp[k] = min(int(full.get(k, pp[k] + val)) if isinstance(full, dict) else pp[k] + val, pp[k] + int(val))
        return [f"{label}! Your lead Pokemon's PP was restored."]
    f["pp_on"] = {"kind": kind, "val": val, "until": _now() + mins * 60, "label": label}
    return [f"{label} is working! It lasts {mins} minutes."]


def power(story, kind):
    """The value of a Pass Power of this kind working now, else None."""
    on = story.story_flags.get("pp_on")
    if not isinstance(on, dict) or on.get("kind") != kind:
        return None
    if _now() >= float(on.get("until", 0)):
        story.story_flags.pop("pp_on", None)
        return None
    return on["val"]


def mult(story, kind, default=1.0):
    v = power(story, kind)
    return default if v is None else v


def encounter_mult(story):
    return mult(story, "encounter_up", None) or mult(story, "encounter_down", 1.0)


def exp_mult(story):
    return mult(story, "exp_up", None) or mult(story, "exp_down", 1.0)


# ---------------------------------------------------------------- the Entree and the C-Gear
EVENT_HANDLES = ("gift_item", "flag")


def event(state, ev, lines, show):
    """The Entree ("funfest": "entree"), the visiting adventurer ("visitor")."""
    kind = ev.get("funfest")
    if kind == "entree":
        return entree(state, show)
    if kind == "visitor":
        return missions_menu(state, show, visitor=True)
    show(lines or ["..."])


def entree(state, show):
    story = state.game.story_manager
    b, w = levels(story)
    head = [f"The Entree. Black Lv. {b} / White Lv. {w}. Pass Orbs: {story.inventory.get(ORB, 0)}."]
    opts = [("Funfest Missions", "missions"), ("Pass Powers", "powers"), ("Leave", None)]

    def chose(v):
        if v == "missions":
            missions_menu(state, show)
        elif v == "powers":
            powers_menu(state, show)
        else:
            show(["The Entree rustles softly."])
    _say(state, head, lambda: _pick(state, "THE ENTREE", opts, chose))


def _say(state, lines, then):
    say = getattr(state, "say", None)
    if say is not None and hasattr(state, "run"):
        say(lines, then)
        return
    say = getattr(state, "show_message", None) or getattr(state, "show_dialogue", None)
    say(lines, callback=then)


def missions_menu(state, show, visitor=False):
    story = state.game.story_manager
    if active(story):
        m = mission(story)
        show([f"A mission is already running: {name(m, white2(story))}. Finish it first, or give up from your C-Gear."])
        return
    ms = unlocked(story, visitor)
    if not ms:
        show(["The visiting adventurer: Clear a mission of your own first, then come and join mine!"] if visitor
             else ["No missions yet."])
        return
    w2 = white2(story) != bool(visitor)
    stars = story.story_flags.get("ff_stars") or {}
    opts = [(f"{name(m, w2).replace('{n}', str(m['targets'][0]))} {'*' * int(stars.get(m['key'], 0))}", m["key"]) for m in ms]

    def chose(key):
        if not key:
            show(["Come back any time."])
            return
        m = BY_KEY[key]
        top = max_level(story, m)
        lv_opts = [(f"Lv. {i}: target {m['targets'][i - 1]}, {m['minutes']} min.", i) for i in range(1, top + 1)]

        def go(lv):
            if not lv:
                show(["Come back any time."])
                return
            start(story, key, lv, visitor)
            desc = DESC.get(m["kind"]) or NPC_DESC.get(m.get("who"), "")
            back = story.story_flags.get("ff_return")
            lines = [f"Mission start! {name(m, w2).replace('{n}', str(m['targets'][lv - 1]))}",
                     f"Target: {m['targets'][lv - 1]} in {m['minutes']} minutes. {desc}"]
            from src.states.overworld.common import _run_story_event
            if back:
                ev = {"lines": lines + ["Your C-Gear hums... You're back where you were!"], "travel": back["to"]}
                ev.update({k: v for k, v in back.items() if k in ("land", "land_floor")})
            else:
                ev = {"lines": lines + ["Your C-Gear hums... You're back in Nuvema."], "travel": "NUVEMA_TOWN", "land": ["lab", 4, 9]}
            _run_story_event(state, ev, lambda c: True, show)
        _pick(state, "WHICH LEVEL?", lv_opts, go)
    _pick(state, "THE VISITOR'S MISSIONS" if visitor else "FUNFEST MISSIONS", opts, chose)


def powers_menu(state, show):
    story = state.game.story_manager
    opts = []
    for key, kind, label, orbs, b, w, mins, v in power_list():
        if can_buy(story, key):
            opts.append((f"{label} ({orbs} Orbs)", key))
    held = story.story_flags.get("pp_held") or []

    def chose(key):
        if not key:
            show(["Come back any time."])
            return
        ok, line = buy(story, key)
        show([line, f"Pass Orbs left: {story.inventory.get(ORB, 0)}. Use Pass Powers from the C-Gear in your Bag."])
    _pick(state, f"PASS POWERS (C-Gear {len(held)}/3, {story.inventory.get(ORB, 0)} Orbs)", opts, chose)


def cgear(bag, back_to_bag):
    """The C-Gear from the Bag: go to the Entralink, use a Pass Power, a mission's state / give it up."""
    game = bag.game
    story = game.story_manager
    prev = getattr(bag, "previous_state", None)
    opts = []
    there = _return_point(game, prev)
    if there and not active(story):
        opts.append(("Go to the Entralink", "go"))
    for key in story.story_flags.get("pp_held") or []:
        opts.append((f"Use {POWER_BY_KEY[key][2]}", "use:" + key))
    if active(story):
        opts.append(("Give up the mission", "quit"))
    from src.world import dream_radar as _dr
    if _dr.can_open(game):   # (12-13: the Dream Radar, beside the game as on the 3DS)
        opts.append(("Pokemon Dream Radar", "radar"))
    on = power(story, (story.story_flags.get("pp_on") or {}).get("kind", ""))
    head = []
    if active(story):
        m = mission(story)
        ff = active(story)
        head.append(f"Mission: {name(m, white2(story)).replace('{n}', str(ff['target']))} - {ff['score']}/{ff['target']}, "
                    f"{left(story) // 60}:{left(story) % 60:02d} left.")
    if on is not None:
        head.append(f"{story.story_flags['pp_on']['label']} is working.")
    if not opts:
        back_to_bag(head + ["The C-Gear: nothing to do here. (The Entralink can be reached from routes and towns of Unova today.)"])
        return

    def chose(v):
        if not v:
            back_to_bag(head or ["You put the C-Gear away."])
        elif v == "go":
            story.story_flags["ff_return"] = there
            game.change_state(prev)
            from src.states.overworld.common import _run_story_event
            _run_story_event(prev, {"lines": ["Your C-Gear hums... The Entralink unfolds around you!"], "travel": "ENTRALINK",
                                    "land_floor": [0, 32, 42]}, lambda c: True, lambda lines: None)
        elif v == "quit":
            give_up(story)
            back_to_bag(["You gave up the mission."])
        elif v == "radar":
            _dr.open_radar(bag, bag, back_to_bag)
        else:
            back_to_bag(use(story, v[4:]))
    _pick(bag, "C-GEAR", opts, chose)


def _return_point(game, st):
    """Where the Entralink sends you back to: a walked map of today's Unova (its floor and tile, or a town's spot)."""
    story = game.story_manager
    area = story.current_area_key
    if str(story.get_current_region()).upper() != "UNOVA" or str(area).startswith("PAST_") or area == "ENTRALINK":
        return None
    if st is not None and hasattr(st, "run") and getattr(st, "area_key", None) == area:
        return {"to": area, "land_floor": [st.run.index, st.run.player[0], st.run.player[1]]}
    if st is not None and hasattr(st, "player") and not hasattr(st, "run"):
        room = getattr(st, "room", None)
        if room:
            return None   # (not from inside a building, as in the game)
        x, y = st.player
        return {"to": area, "land": [None, x, y]}
    return None
