"""Snacksworth and the old legends (F11b, 12-12): the man at Blueberry Academy's front gate after The Hidden Treasure of Area
Zero. He makes treats legendary Pokemon can't resist and hands you one for every TEN Blueberry Quests done; a treat brings its
Pokemon to its own spot in Paldea, there until you catch it (beaten, it's back the next day: battle.py legend_back).

    {"world": "paldea_snacks"}                   Snacksworth himself
    condition "world:paldea_snacks:<key>"        that Pokemon's treat is yours (the Pokemon on its map)
    condition "world:paldea_snacks:ready"        a treat is waiting

Where each stands, its battle music and which side's Trainers get its treat: Scarlet's own file (s2_sub_012_legend_poke,
s2_sub_013-037); level, Tera Type and moves: Bulbapedia's pages of the places. Your version's treats come first, then the
other's and the three Scarlet keeps for group quests (there's no Union Circle here). story_flags["pd_snacks"] = the treats
handed over, in order; a catch is snacksworth_<key>_caught, as the old menu had it."""
import random

TEN = 10
FLAG = "pd_snacks"
# key, national no., name, level, whose quests give the treat (S, V, SV, "" = group quests only), the map (paldea_geo.json), the tile
#   on it, where that is in words, Tera Type, moves
LEGENDS = [
    ("articuno", 144, "Articuno", 70, "SV", "GLASEADO", (149, 13), "up on Glaseado Mountain", "ICE",
     ["HURRICANE", "HAZE", "BLIZZARD", "SHEER-COLD"]),
    ("zapdos", 145, "Zapdos", 70, "SV", "POCO_PATH", (180, 18), "on the cliffs by Poco Path", "ELECTRIC",
     ["THUNDER", "DETECT", "MAGNETIC-FLUX", "ZAP-CANNON"]),
    ("moltres", 146, "Moltres", 70, "SV", "ASADO_DESERT", (290, 75), "in the Asado Desert", "FIRE",
     ["HURRICANE", "ENDURE", "OVERHEAT", "SKY-ATTACK"]),
    ("raikou", 243, "Raikou", 70, "S", "WEST_ONE_NORTH", (183, 405), "in West Province (Area One)", "ELECTRIC",
     ["EXTRASENSORY", "DISCHARGE", "REFLECT", "RAIN-DANCE"]),
    ("entei", 244, "Entei", 70, "S", "EAST_THREE", (761, 234), "at the far east of East Province (Area Three)", "FIRE",
     ["EXTRASENSORY", "LAVA-PLUME", "SWAGGER", "SUNNY-DAY"]),
    ("suicune", 245, "Suicune", 70, "S", "CASSEROYA", (283, 400), "at Casseroya Lake", "WATER",
     ["EXTRASENSORY", "SURF", "MIRROR-COAT", "RAIN-DANCE"]),
    ("lugia", 249, "Lugia", 70, "V", "NORTH_SEA_1", (94, 29), "out in the North Paldean Sea", "WATER",
     ["EXTRASENSORY", "RECOVER", "AEROBLAST", "RAIN-DANCE"]),
    ("hooh", 250, "Ho-Oh", 70, "S", "AREA_FOUR", (151, 327), "in South Province (Area Four)", "FIRE",
     ["EXTRASENSORY", "RECOVER", "SACRED-FIRE", "SUNNY-DAY"]),
    ("latias", 380, "Latias", 70, "V", "AREA_FOUR", (315, 370), "by the coast of South Province (Area Four)", "PSYCHIC",
     ["REFLECT-TYPE", "PSYCHIC", "GUARD-SPLIT", "HEALING-WISH"]),
    ("latios", 381, "Latios", 70, "S", "NORTH_TWO", (106, 508), "in North Province (Area Two)", "PSYCHIC",
     ["LUSTER-PURGE", "DRAGON-PULSE", "ZEN-HEADBUTT", "DRAGON-BREATH"]),
    ("kyogre", 382, "Kyogre", 70, "V", "CASSEROYA", (154, 129), "in the north of Casseroya Lake", "WATER",
     ["MUDDY-WATER", "ICE-BEAM", "SHEER-COLD", "AQUA-RING"]),
    ("groudon", 383, "Groudon", 70, "S", "ALFORNADA_CAVERN", (175, 214), "deep in Alfornada Cavern", "FIRE",
     ["EARTHQUAKE", "HAMMER-ARM", "FISSURE", "REST"]),
    ("rayquaza", 384, "Rayquaza", 70, "", "AREA_THREE", (236, 38), "on the rim of the Great Crater, above South Province (Area Three)",
     "FLYING", ["DRAGON-PULSE", "HYPER-VOICE", "REST", "FLY"]),
    ("cobalion", 638, "Cobalion", 70, "V", "NORTH_TWO", (148, 405), "in North Province (Area Two)", "FIGHTING",
     ["SACRED-SWORD", "SWORDS-DANCE", "IRON-HEAD", "CLOSE-COMBAT"]),
    ("terrakion", 639, "Terrakion", 70, "V", "WEST_ONE_NORTH", (734, 346), "in West Province (Area One), by the crater's wall", "FIGHTING",
     ["SACRED-SWORD", "SWORDS-DANCE", "STONE-EDGE", "CLOSE-COMBAT"]),
    ("virizion", 640, "Virizion", 70, "V", "TAGTREE", (304, 47), "in Tagtree Thicket", "FIGHTING",
     ["SACRED-SWORD", "SWORDS-DANCE", "LEAF-BLADE", "CLOSE-COMBAT"]),
    ("reshiram", 643, "Reshiram", 70, "S", "EAST_ONE", (135, 93), "in East Province (Area One)", "DRAGON",
     ["FLAMETHROWER", "FUSION-FLARE", "HYPER-VOICE", "FIRE-BLAST"]),
    ("zekrom", 644, "Zekrom", 70, "V", "AREA_FIVE", (551, 220), "in South Province (Area Five)", "DRAGON",
     ["THUNDERBOLT", "FUSION-BOLT", "HYPER-VOICE", "THUNDER"]),
    ("kyurem", 646, "Kyurem", 70, "", "DALIZAPA", (246, 19), "in Dalizapa Passage", "DRAGON",
     ["HYPER-VOICE", "SCARY-FACE", "BLIZZARD", "IMPRISON"]),
    ("solgaleo", 791, "Solgaleo", 70, "S", "LEAGUE_ROOF", (29, 30), "on the Pokemon League's roof", "PSYCHIC",
     ["METAL-BURST", "WILD-CHARGE", "SOLAR-BEAM", "FLARE-BLITZ"]),
    ("lunala", 792, "Lunala", 70, "V", "CASSEROYA", (73, 662), "in the southwest of Casseroya Lake", "PSYCHIC",
     ["PSYCHIC", "MOONBLAST", "PHANTOM-FORCE", "DREAM-EATER"]),
    ("necrozma", 800, "Necrozma", 70, "", "SOCARRAT_TRAIL", (258, 124), "on the Socarrat Trail", "PSYCHIC",
     ["STORED-POWER", "ROCK-BLAST", "IRON-DEFENSE", "POWER-GEM"]),
    ("kubfu", 891, "Kubfu", 30, "SV", "NORTH_TWO", (168, 383), "in North Province (Area Two)", "FIGHTING",
     ["SCARY-FACE", "HEADBUTT", "BRICK-BREAK", "DETECT"]),
    ("glastrier", 896, "Glastrier", 70, "S", "GLASEADO", (346, 319), "in the snow of Glaseado Mountain", "ICE",
     ["IRON-DEFENSE", "THRASH", "TAUNT", "DOUBLE-EDGE"]),
    ("spectrier", 897, "Spectrier", 70, "V", "GLASEADO", (145, 505), "on the south of Glaseado Mountain", "GHOST",
     ["AGILITY", "THRASH", "DISABLE", "DOUBLE-EDGE"]),
]
BY_KEY = {row[0]: row for row in LEGENDS}


def flag(key):
    return "snacksworth_%s_caught" % key


def treats(story):
    """The treats handed over, in order."""
    got = story.story_flags.get(FLAG)
    return [k for k in got if k in BY_KEY] if isinstance(got, list) else []


def quests_done(story):
    data = story.story_flags.get("pd_bbq")
    return int(data.get("done", 0) or 0) if isinstance(data, dict) else 0


def left(story):
    """The treats still to come: your version's own, or when those are out, the rest."""
    has = set(treats(story))
    out = [r for r in LEGENDS if r[0] not in has and not _caught(story, r[0])]
    mine = "V" if story.story_flags.get("paldea_version") == "VIOLET" else "S"
    return [r[0] for r in out if mine in r[4]] or [r[0] for r in out]


def _caught(story, key):
    """Caught (not just beaten: a beaten one is back the next day)."""
    f = story.story_flags
    return bool(f.get(flag(key))) and not f.get("legend_rematch_" + flag(key))


GROUP_EVERY = 3   # (G11 12-15: Tera Raids won with friends count as Scarlet's group quests; every three bring one of the
                 #  group-only treats - Rayquaza, Kyurem, Necrozma - sooner. Solo, they still come once the rest are out.)


def group_done(story):
    return int(((getattr(story, "feat_counts", None) or {}).get("PALDEA") or {}).get("group_quests", 0) or 0)


def _group_left(story):
    has = set(treats(story))
    return [r[0] for r in LEGENDS if r[4] == "" and r[0] not in has and not _caught(story, r[0])]


def group_owed(story):
    given = sum(1 for k in treats(story) if BY_KEY[k][4] == "")
    return min(max(0, group_done(story) // GROUP_EVERY - given), len(_group_left(story)))


def waiting(story):
    """How many treats he owes you."""
    solo = max(0, quests_done(story) // TEN - (len(treats(story)) - _group_given_early(story)))
    return min(solo, len(left(story))) + group_owed(story)


def _group_given_early(story):
    """Group-only treats handed over for group quests (not counted against the solo ones)."""
    data = story.story_flags.get("pd_snacks_group")
    return int(data or 0)


def condition(story, arg):
    if arg == "ready":
        return waiting(story) > 0
    return arg in treats(story)


def give(story, rng=random):
    """Hand over the next treat -> its key, or None."""
    if waiting(story) <= 0:
        return None
    if group_owed(story) > 0:
        key = rng.choice(_group_left(story))
        story.story_flags["pd_snacks_group"] = _group_given_early(story) + 1
    else:
        key = rng.choice(left(story))
    story.story_flags[FLAG] = treats(story) + [key]
    return key


def event(state, ev, lines, show):
    from src.states.overworld.common import _say_then
    story = state.game.story_manager
    f = story.story_flags
    said = []
    if not f.get("pd_snacksworth_met"):
        f["pd_snacksworth_met"] = True
        said += ["Snacksworth: There you are! Word is you're quite the Trainer. The name's Snacksworth.",
                 "Snacksworth: I make snacks for Pokemon. Not just any Pokemon - the ones out of legends!",
                 "Snacksworth: Do %d Blueberry Quests and I'll give you a treat. Its Pokemon will smell it from anywhere and come to Paldea." % TEN]
    n = 0
    while True:
        key = give(story)
        if key is None:
            break
        n += 1
        row = BY_KEY[key]
        said += ["Snacksworth: Raids won with your friends - that's teamwork! Here - a treat for the whole group." if row[4] == ""
                 and group_done(story) >= GROUP_EVERY else
                 "Snacksworth: %s quests done! Here - fresh out of the oven." % (TEN * (len(treats(story)) - _group_given_early(story))),
                 "%s received the %s Treat!" % (state.game.player_name, row[2]),
                 "Snacksworth: Look for %s %s. It won't run off, so go when you're ready." % (row[2], row[7])]
    if not n:
        if not left(story):
            said.append("Snacksworth: That's every treat I know how to bake. What a collection of friends you've made!")
        else:
            more = TEN * (len(treats(story)) - _group_given_early(story) + 1) - quests_done(story)
            said.append("Snacksworth: %d more Blueberry Quest%s and the next treat's yours. The League Club's board has plenty."
                        % (more, "" if more == 1 else "s"))
    _say_then(state, said, lambda: _where(state, show))
    return True


def _where(state, show):
    """Your treats, to hear again where each one's Pokemon is."""
    from src.states.systems.pick_list import PickListState
    game = state.game
    story = game.story_manager
    out = [BY_KEY[k] for k in treats(story) if not _caught(story, k)]
    if not out:
        return

    def chose(key):
        game.change_state(state)
        if key:
            row = BY_KEY[key]
            show(["Snacksworth: %s? You'll find it %s." % (row[2], row[7])])
    game.change_state(PickListState(game, state, "WHERE DID IT TURN UP?", [("%s Treat" % r[2], r[0]) for r in out], chose))
