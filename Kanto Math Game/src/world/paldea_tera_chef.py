"""The chef at Medali's Treasure Eatery (12-14, Paldea gap G3; Bulbapedia's Tera Shard and Medali pages): 50 Tera Shards of
a type cooked into a meal that changes a Pokemon's Tera Type to it - Scarlet's one way to change it (till G3 it was 10
shards from the Bag). {"world": "paldea_tera_chef"}: pick a type you've 50 shards of, then the Pokemon.
"""
from src.pokemon import zpower

TYPES = tuple(zpower.TYPES) + ("STELLAR",)   # (Stellar Tera Shards: the Terarium's crystals, the Item Printer - 12-15)
KEEPS = {1017: "Ogerpon's Tera Type comes from its mask", 1024: "Terapagos is Stellar through and through"}   # (as in Scarlet)


def can_cook(story):
    """The types you have enough shards for, in type order."""
    return [t for t in TYPES if story.inventory.get(f"{t}_TERA_SHARD", 0) >= zpower.SHARDS_TO_CHANGE]


def cook(story, p, t):
    """Change p's Tera Type to t for 50 of its shards. Returns the lines."""
    item = f"{t}_TERA_SHARD"
    name = getattr(p, "display_name", None) or getattr(p, "name", "It")
    if getattr(p, "is_egg", False):
        return ["Chef: An Egg can't eat, friend!"]
    if int(getattr(p, "id", 0) or 0) in KEEPS:
        return ["Chef: No meal can change this one! %s." % KEEPS[int(p.id)]]
    if zpower.tera_type(p) == t:
        return [f"Chef: {name}'s Tera Type is already {t.title()}. Keep your shards!"]
    if story.inventory.get(item, 0) < zpower.SHARDS_TO_CHANGE:
        return [f"Chef: That takes {zpower.SHARDS_TO_CHANGE} {t.title()} Tera Shards - you've {story.inventory.get(item, 0)}."]
    story.inventory[item] -= zpower.SHARDS_TO_CHANGE
    if story.inventory[item] <= 0:
        story.inventory.pop(item)
    p.tera_type = t
    story.story_flags["pd_tera_meal"] = True   # (the Journal's page: J14 12-15)
    return ["Chef: One special, coming right up!", f"(The chef cooked {zpower.SHARDS_TO_CHANGE} {t.title()} Tera Shards "
            f"into a sparkling meal. {name} ate it all up!)", f"{name}'s Tera Type became {t.title()}!"]


def _back(state, game):
    if hasattr(state, "is_resuming"):
        state.is_resuming = True
    game.change_state(state)


def event(state, ev, lines, show):
    from src.states.overworld.common import _say_then
    from src.states.systems.party_menu import PokemonPartyMenuState
    from src.states.systems.pick_list import PickListState
    game = state.game
    story = game.story_manager
    types = can_cook(story)
    if not types:
        return show(list(lines or []) + [
            f"Chef: Bring me {zpower.SHARDS_TO_CHANGE} Tera Shards of one type and I'll cook them into a meal that changes a "
            "Pokemon's Tera Type.", "Chef: Tera Raid Battles are where you find them!"])

    def chose(t):
        def picked(i):
            team = story.player_team
            _back(state, game)
            if i is None or i >= len(team) or team[i] is None:
                return
            show(cook(story, team[i], t))
        game.change_state(PokemonPartyMenuState(game, state, context="use_item", on_select=picked,
                                                on_cancel=lambda: _back(state, game)))
    opts = [(f"{t.title()} - {story.inventory.get(f'{t}_TERA_SHARD', 0)} shards", t) for t in types]
    _say_then(state, list(lines or []) + ["Chef: Tera Shards! Which type shall I cook?"],
              lambda: game.change_state(PickListState(game, state, "Tera Shards", opts, chose)))
