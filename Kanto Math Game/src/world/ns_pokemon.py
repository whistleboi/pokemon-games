"""N's Pokemon (Black 2 / White 2; Jordan 12-13): the Pokemon N released, met in the wild once you've seen him say good-bye.

As the game has it (Bulbapedia's "N's Pokemon"): after the Memory Link shows "Meeting Friends, Saying Good-Bye" - here, once
the past's story is done (N and Ghetsis beaten two years ago: story flag "w1_ghetsis_beaten") - fourteen of them turn up in
the wild where N let them go: Route 2, Pinwheel Forest, Wellspring Cave, Desert Resort and Chargestone Cave. One of each:
caught, it's gone for good (story flag "b2_ns_caught_<id>"); beaten or run from, it can turn up again. Each has its set
level, moves, nature (as a Mint's), ability, gender and IVs of 30, is never shiny, comes at full friendship, and counts as
N's own (traded: the Name Rater won't rename it, and it learns faster, as a traded Pokemon). Zorua, the fifteenth, is
Rood's gift in Driftveil (built as a gift). Data: assets/data/b2_ns_pokemon.json.

Hook: an area whose data has "wild_world": "ns_pokemon" (dev/builders/unova_ns_pokemon.py marks them) asks wild() here
for each wild Pokemon it makes (src/states/overworld/dungeon.py _make_wild); None lets the area's own tables pick."""
import json
import os
import random

UNLOCK = "w1_ghetsis_beaten"
CHANCE = 0.12   # (Bulbapedia doesn't know the game's rate; about one wild Pokemon in eight, while one is still out there)
GROUPS = {"UNOVA_ROUTE_2": "UNOVA_ROUTE_2", "PINWHEEL_FOREST": "PINWHEEL_FOREST", "PINWHEEL_FOREST_OUTSIDE": "PINWHEEL_FOREST",
          "WELLSPRING_CAVE": "WELLSPRING_CAVE", "WELLSPRING_CAVE_B1F": "WELLSPRING_CAVE", "DESERT_RESORT": "DESERT_RESORT",
          "CHARGESTONE_CAVE": "CHARGESTONE_CAVE", "CHARGESTONE_CAVE_B1F": "CHARGESTONE_CAVE",
          "CHARGESTONE_CAVE_B2F": "CHARGESTONE_CAVE"}
_DATA = None


def data():
    global _DATA
    if _DATA is None:
        here = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        with open(os.path.join(here, "assets", "data", "b2_ns_pokemon.json"), encoding="utf-8") as f:
            _DATA = json.load(f)["pokemon"]
    return _DATA


def caught_flag(e):
    return "b2_ns_caught_%d" % int(e["id"])


def waiting(story, area_key):
    """N's Pokemon still out there in this place (none before the good-bye)."""
    flags = story.story_flags
    if not flags.get(UNLOCK):
        return []
    group = GROUPS.get(area_key)
    return [e for e in data() if e["area"] == group and not flags.get(caught_flag(e))]


def make(game, e):
    """The Pokemon itself, as N left it."""
    from src.pokemon.data import Pokemon
    from src.pokemon import abilities
    raw = game.loader._fetch_raw(id_pool=[int(e["id"])], area_data={})
    if not raw or int(raw.get("id", 0) or 0) != int(e["id"]):
        return None
    p = Pokemon(raw, game.assets, size_mult=3.125)
    p.is_shiny = False
    p.level = int(e["level"])
    p.ivs = {k: 30 for k in p.IV_KEYS}
    p.moves = list(e["moves"])
    p.mint = e.get("nature")   # (a set nature, kept as a Mint's: items.NATURE_STATS)
    if e.get("gender") in ("M", "F"):
        p.gender = e["gender"]
    def bare(s):   # (species_data.json keys are letters only: ZENMODE)
        return "".join(c for c in str(s or "").upper() if c.isalpha())
    for slot in (0, 1, 2):
        if bare(abilities.key_for(game, p.id, slot)) == bare(e.get("ability")):
            p.ability_slot = slot
            break
    p.friendship = 255
    p.traded = True   # (N's ID: the Name Rater leaves it be, and it learns faster)
    p.special = "ns_pokemon"
    p.catch_flag = caught_flag(e)   # (set only on the catch: the battle copies it - dungeon.py _battle_wild)
    if hasattr(p, "recalc_stats"):
        p.recalc_stats()
    p.current_hp = p.get_max_hp()
    return p


def wild(game, area_key, rng=None):
    """Now and then, one of N's Pokemon instead of the place's usual wild Pokemon."""
    out = waiting(game.story_manager, area_key)
    if not out or (rng or random).random() >= CHANCE:
        return None
    return make(game, (rng or random).choice(out))
