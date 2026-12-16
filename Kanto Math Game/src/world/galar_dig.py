"""The Digging Duo in Bridge Field (Sword / Shield; Jordan 12-07: "Build the Digging Duo" - the Region Checklist's "every
species in one playthrough": Sword's fossil man gives two Birds, so its second Drake comes from here, as in the games).

The two brothers dig up a handful of items for 500 Watts a dig (G11 12-15: src/world/galar_watts.py; it was money).
    Skill brother    - one dig is a gamble: often one or two items, now and then a big haul.
    Stamina brother  - steady: two or three items every time.
The haul is drawn from DIG (the games' own kinds: the four fossils, the evolution stones, the weather rocks and the
like). Both versions dig the same things, so either side can join every fossil pair at Cara Liss on Route 6.

Map event: {"world": "galar_dig", "brother": "skill" | "stamina", "lines": [...]} (assets/data/town_maps.json WILD_AREA_NORTH).
"""
import random

PRICE = 500   # (W)
DIG = {   # (item: weight - the fossils most often)
    "FOSSILIZED_BIRD": 10, "FOSSILIZED_FISH": 10, "FOSSILIZED_DRAKE": 10, "FOSSILIZED_DINO": 10,
    "FIRE_STONE": 3, "WATER_STONE": 3, "THUNDER_STONE": 3, "LEAF_STONE": 3, "MOON_STONE": 3, "SUN_STONE": 3,
    "SHINY_STONE": 2, "DUSK_STONE": 2, "DAWN_STONE": 2, "ICE_STONE": 2,
    "EVERSTONE": 4, "HARD_STONE": 4, "OVAL_STONE": 3, "FLOAT_STONE": 3, "LIGHT_CLAY": 2, "IRON_BALL": 2,
    "DAMP_ROCK": 2, "HEAT_ROCK": 2, "SMOOTH_ROCK": 2, "ICY_ROCK": 2,
    "RARE_BONE": 3, "STAR_PIECE": 2, "COMET_SHARD": 1, "WISHING_PIECE": 2,
}
SKILL = {1: 40, 2: 30, 3: 15, 4: 8, 6: 5, 10: 2}   # (how many items one dig turns up: weights)
STAMINA = {2: 60, 3: 40}


def haul(brother, rng=random):
    """The items one dig turns up."""
    counts = SKILL if brother == "skill" else STAMINA
    n = rng.choices(list(counts), weights=list(counts.values()))[0]
    return rng.choices(list(DIG), weights=list(DIG.values()), k=n)


def event(state, ev, lines, show):
    from src.pokemon import forms
    from src.states.overworld.common import _say_then
    from src.states.systems.pick_list import PickListState
    game = state.game
    story = game.story_manager
    brother = ev.get("brother") or "skill"
    who = "Skill brother" if brother == "skill" else "Stamina brother"

    def picked(v):
        if not v:
            show([f"{who}: No dig today? Right you are."])
            return
        from src.world import galar_watts
        if not galar_watts.spend(story, PRICE):
            show([f"{who}: That's {PRICE} W a dig, mate. Come back when you've got the Watts."])
            return
        story.story_flags["gl_dug"] = True   # (the Journal's page: J14)
        got = haul(brother)
        out = [f"{getattr(game, 'player_name', 'You')} paid {PRICE} W.", f"{who}: Here goes... *dig dig dig*"]
        for item in sorted(set(got), key=got.index):
            story.inventory[item] = story.inventory.get(item, 0) + got.count(item)
            n = got.count(item)
            out.append(f"{getattr(game, 'player_name', 'You')} received {'' if n == 1 else f'{n} x '}{forms.item_label(item).upper()}!")
        out.append(f"{who}: " + ("What a haul! Back any time." if len(got) >= 4 else "Not bad! Back any time."))
        show(out)

    _say_then(state, list(lines or []), lambda: game.change_state(
        PickListState(game, state, f"DIG FOR {PRICE} W?", [("DIG", True)], picked)))
    return True
