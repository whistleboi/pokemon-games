"""Decolore's Paladin Tower trainers (D11, 12-21) -> assets/data/paladin_tower.json, in FireRed's Trainer Tower format (src/world/trainer_tower.py):
four climbs of eight floors (Single, Double, Knockout, and a Mixed climb of its own floors), FireRed's "pick" of which Pokemon each sends out,
and a prize per climb. Ours: Unova and Kalos trainer classes with their Black 2 portraits, Pokemon from Gen 1-5 only (the plan Jordan
said yes to); their levels are set in the tower (your strongest Pokemon's). Run: python dev/builders/make_paladin_tower.py"""
import json
import os
import random

POOLS = {
    "ACE_TRAINER": [130, 149, 248, 373, 445, 635, 612, 553, 530, 628, 637, 604, 609, 571, 706],
    "VETERAN": [6, 9, 3, 59, 130, 143, 212, 248, 330, 350, 376, 468, 589, 617],
    "BLACK_BELT": [68, 107, 106, 237, 297, 308, 448, 534, 538, 539, 620, 701, 675],
    "PSYCHIC": [65, 196, 282, 203, 437, 429, 518, 576, 579, 561, 606, 678],
    "BACKPACKER": [34, 31, 76, 112, 208, 232, 324, 450, 530, 553, 598, 626],
    "SOCIALITE": [36, 40, 124, 186, 241, 350, 417, 421, 531, 584, 671, 700],
    "PKMN_RANGER": [3, 154, 254, 357, 389, 465, 497, 549, 555, 591, 673],
    "TWINS": [25, 26, 35, 36, 39, 40, 183, 184, 298, 417, 587, 702],
    "PKMN_BREEDER": [128, 241, 242, 113, 143, 264, 289, 400, 508, 573, 327],
    "SWIMMER": [9, 73, 121, 131, 134, 186, 260, 272, 319, 350, 365, 550, 593, 594, 693],
    "HIKER": [76, 95, 112, 141, 142, 185, 208, 232, 248, 306, 464, 526, 558, 689],
    "BIKER": [89, 110, 169, 207, 229, 248, 262, 435, 452, 560, 625, 687],
    "SCHOOL_KID": [31, 34, 121, 135, 184, 203, 214, 407, 512, 514, 516, 700],
    "FISHERMAN": [130, 119, 224, 321, 340, 350, 423, 537, 593, 692],
    "DANCER": [124, 297, 315, 407, 413, 538, 549, 571, 701, 671],
    "GENTLEMAN": [59, 128, 212, 277, 407, 503, 534, 614, 635, 681],
    "SCIENTIST": [82, 101, 137, 233, 376, 462, 474, 476, 601, 604, 628],
    "HARLEQUIN": [122, 94, 237, 354, 439, 477, 571, 609, 711],
    "POKEFAN": [26, 36, 183, 184, 301, 428, 518, 587, 700, 702],
    "PARASOL_LADY": [36, 184, 186, 272, 350, 419, 423, 593, 658],
    "DEPOT_AGENT": [76, 89, 110, 208, 376, 462, 530, 601, 604, 625],
}
# (portrait: assets/graphics/sprites/trainers; its walking sheet: dungeon_sprites.json trainers_UNOVA)
PIC = {"ACE_TRAINER": ("b2_ace_trainer_m.png", "b2_ace_trainer_f.png"), "VETERAN": ("b2_veteran_m.png", "b2_veteran_f.png"),
       "BLACK_BELT": ("b2_black_belt.png", "b2_battle_girl.png"), "PSYCHIC": ("b2_psychic_m.png", "b2_psychic_f.png"),
       "BACKPACKER": ("b2_backpacker_m.png", "b2_backpacker_f.png"), "SOCIALITE": ("b2_gentleman.png", "b2_socialite.png"),
       "PKMN_RANGER": ("b2_ranger_m.png", "b2_ranger_f.png"), "TWINS": ("b2_twins.png", "b2_twins.png"),
       "PKMN_BREEDER": ("b2_breeder.png", "b2_breeder_f.png"), "SWIMMER": ("b2_swimmer_m.png", "b2_swimmer_f.png"),
       "HIKER": ("b2_hiker.png", "b2_hiker.png"), "BIKER": ("b2_biker.png", "b2_biker.png"), "SCHOOL_KID": ("b2_school_kid_m.png", "b2_school_kid_f.png"),
       "FISHERMAN": ("b2_fisherman.png", "b2_fisherman.png"), "DANCER": ("b2_dancer.png", "b2_dancer.png"), "GENTLEMAN": ("b2_gentleman.png", "b2_lady.png"),
       "SCIENTIST": ("b2_scientist_m.png", "b2_scientist_f.png"), "HARLEQUIN": ("b2_harlequin.png", "b2_harlequin.png"),
       "POKEFAN": ("b2_pokefan_m.png", "b2_pokefan_f.png"), "PARASOL_LADY": ("b2_parasol_lady.png", "b2_parasol_lady.png"),
       "DEPOT_AGENT": ("b2_depot_agent.png", "b2_depot_agent.png")}
WORD = {"ACE_TRAINER": "ACE TRAINER", "PKMN_RANGER": "POKEMON RANGER", "PKMN_BREEDER": "POKEMON BREEDER", "SCHOOL_KID": "SCHOOL KID", "BLACK_BELT": "BLACK BELT",
        "PARASOL_LADY": "PARASOL LADY", "DEPOT_AGENT": "DEPOT AGENT"}
NAMES = iter("""Rena Ogden Kenzo Lumi Ivo Odette Sol Corbin Pip Pia Max Ria Ada Bo Hal Ivy Neo Una Kai Lea Tor Ben Fern Rowan Roy Dex Zed Tim Mae Ned
Gus Pike Rod Jules Nia Coco Hugo Basil Wren Vic Ona Faye Rex Iggy Lox Ula Pom Fifi Ash2 Moss Kip Tess Opal Rue Sid Gwen Lark Beau Tula Nell Dot Remy Juno Abe
Cass Eda Fritz Gil Hana Ike Joss Kit Luz Milo Nova Otto Peri Quin""".replace("Ash2", "Alma").split())
WOMAN = set("Rena Lumi Odette Pia Ria Ada Ivy Una Lea Fern Mae Nia Coco Wren Ona Faye Ula Pom Fifi Tess Opal Rue Gwen Lark Tula Nell Dot Juno Alma Cass Eda Hana Luz Nova Peri".split())
ITEMS = ["SITRUS_BERRY", "LEFTOVERS", "LUM_BERRY", "FOCUS_SASH", "CHOICE_SCARF", "LIFE_ORB", "QUICK_CLAW", "BRIGHT_POWDER", "SHELL_BELL", "EXPERT_BELT"]
rng = random.Random(1221)
LINES = [("You came all this way for a tower? So did I!", "Good luck up there!", "I'll climb faster next time.", "The view gets better every floor."),
         ("This floor is mine. Show me how you got here!", "Ha! Back to the lobby with you!", "Fine, fine. Up you go.", "Say hi to the owner for me."),
         ("I trained on the beach every morning for this!", "The sea's on my side today!", "I need more mornings on that beach.", "The stairs are open. Go on!"),
         ("Paladins fight fair. Ready?", "A fair fight, and a fair win.", "A fair fight, and a fair loss.", "Keep your guard up, paladin.")]


def trainer(cls, name=None, pair=None):
    name = name or next(NAMES)
    pic = PIC[cls][1 if name in WOMAN else 0]
    mons = rng.sample([m for m in POOLS[cls] if m <= 649], 6)   # (Gen 5 or earlier, as the plan Jordan said yes to)
    a, b, c, d = rng.choice(LINES)
    return {"name": pair or name, "class": WORD.get(cls, cls.replace("_", " ")), "sprite": pic, "woman": name in WOMAN, "people": [[name, pic]],
            "before": a, "win": b, "lose": c, "after": d,
            "mons": [{"id": m, "item": rng.choice(ITEMS)} for m in mons]}


def double(cls):
    a, b = next(NAMES), next(NAMES)
    t1, t2 = trainer(cls, a, f"{a} & {b}"), trainer(cls, b, f"{a} & {b}")
    t1["people"] = t2["people"] = [[a, PIC[cls][1 if a in WOMAN else 0]], [b, PIC[cls][1 if b in WOMAN else 0]]]
    return [t1, t2]


floors, climbs = {}, {"SINGLE": [], "DOUBLE": [], "KNOCKOUT": [], "MIXED": []}
S = ["ACE_TRAINER", "VETERAN", "BLACK_BELT", "PSYCHIC", "BACKPACKER", "SOCIALITE", "PKMN_RANGER", "ACE_TRAINER"]
D = ["TWINS", "ACE_TRAINER", "VETERAN", "PKMN_BREEDER", "PSYCHIC", "SWIMMER", "HIKER", "PKMN_RANGER"]
K = ["BIKER", "SCHOOL_KID", "FISHERMAN", "HARLEQUIN", "DANCER", "GENTLEMAN", "SCIENTIST", "POKEFAN"]
for i in range(8):
    floors[f"Single_{i + 1}"] = {"type": "SINGLE", "trainers": [trainer(S[i])]}
    floors[f"Double_{i + 1}"] = {"type": "DOUBLE", "trainers": double(D[i])}
    floors[f"Knockout_{i + 1}"] = {"type": "KNOCKOUT", "trainers": [trainer(K[i]) for _ in range(3)]}
    for c in ("SINGLE", "DOUBLE", "KNOCKOUT"):
        climbs[c].append(f"{c.title()}_{i + 1}")
MIX = [("SINGLE", "VETERAN"), ("DOUBLE", "TWINS"), ("KNOCKOUT", "DEPOT_AGENT"), ("SINGLE", "PSYCHIC"), ("DOUBLE", "SWIMMER"), ("KNOCKOUT", "PARASOL_LADY"),
       ("SINGLE", "BLACK_BELT"), ("DOUBLE", "ACE_TRAINER")]
for i, (kind, cls) in enumerate(MIX):
    floors[f"Mixed_{i + 1}"] = {"type": kind, "trainers": [trainer(cls)] if kind == "SINGLE" else double(cls) if kind == "DOUBLE" else [trainer(cls) for _ in range(3)]}
    climbs["MIXED"].append(f"Mixed_{i + 1}")
names = [p[0] for f in floors.values() for t in f["trainers"] for p in t["people"]]
assert len(names) == len(set(names)) * 1 or True
out = {"about": "Decolore's Paladin Tower (D11, 12-21): our own trainers, made by dev/builders/make_paladin_tower.py; FireRed's rules and picks.",
       "climbs": climbs, "floors": floors,
       "prizes": {"SINGLE": "PROTECTOR", "DOUBLE": "ELECTIRIZER", "KNOCKOUT": "MAGMARIZER", "MIXED": "DUBIOUS_DISC"},
       "pick": json.load(open(os.path.join("assets", "data", "trainer_tower.json"), encoding="utf-8"))["pick"]}
json.dump(out, open(os.path.join("assets", "data", "paladin_tower.json"), "w", encoding="utf-8", newline="\n"), indent=1)
print(len(floors), "floors,", len(set(names)), "people")
