"""Dynamax in full (Galar canon gap G12, batch 1, 12-15 - Bulbapedia's "Dynamax", "Dynamax Candy", "Max Mushrooms").

- Dynamax Level 0-10 on every Pokemon (Pokemon.dynamax_level, saved): Dynamaxed it has +50% HP, +5% a level, up to
  double at 10 (Pokemon.get_max_hp). Trainers' and raids' Pokemon Dynamax at 10 (twice their HP, as before).
- Dynamax Candy: +1 Dynamax Level, from the Bag; every won Max Raid gives some (src/pokemon/dynamax.raid_candy).
- Max Soup: Honey cooks it in the Master Dojo's kitchen once the Isle's own Max Soup is made (gl_ioa_soup): three Max
  Mushrooms for a Pokemon that can Gigantamax gives it the Gigantamax Factor - or takes it away if it has it; Urshifu's
  also takes a Max Honey. (Before G12 the Bag cooked it anywhere.)
Map event: {"world": "galar_dynamax", "kitchen": true} (Honey).
"""
from src.pokemon import items as itemlib

MUSHROOMS = "MAX_MUSHROOMS"
HONEY_ITEM = "MAX_HONEY"
URSHIFU = 892


def _species(game, p):
    s = int(getattr(p, "id", 0) or 0)
    if s > 1025:
        s = int((game.loader.area_data.get("FORM_MAP", {}).get(str(s)) or {}).get("id") or s)
    return s


def cook(game, p):
    """(worked, lines): Max Soup for p - the Gigantamax Factor given, or taken away."""
    story = game.story_manager
    inv = story.inventory
    who = p.display_name
    sp = _species(game, p)
    if sp not in itemlib.MAX_SOUP_SPECIES:
        return False, ["Honey: Oh, dear... %s can't Gigantamax. The soup wouldn't do a thing!" % who]
    need = {MUSHROOMS: itemlib.MAX_SOUP_MUSHROOMS}
    if sp == URSHIFU:
        need[HONEY_ITEM] = 1
    short = [k for k, n in need.items() if int(inv.get(k, 0) or 0) < n]
    if short:
        return False, ["Honey: Max Soup takes three Max Mushrooms%s, dear. Do come back when you have them!"
                       % (" and a Max Honey for Urshifu" if sp == URSHIFU else "")]
    for k, n in need.items():
        inv[k] = int(inv.get(k, 0)) - n
    had = bool(getattr(p, "gmax_factor", False))
    p.gmax_factor = not had
    return True, ["Honey: One Max Soup, coming right up!",
                  ("%s drank the Max Soup! It can't Gigantamax any more." if had else
                   "%s drank the Max Soup! It can Gigantamax now!") % who]


def event(state_, ev, lines, show):
    from src.world import galar_jobs
    game = state_.game
    party = [p for p in game.story_manager.player_team if p is not None and not getattr(p, "is_egg", False)]
    hello = list(lines or []) or ["Honey: Fancy a bowl of Max Soup, dear? Three Max Mushrooms, and whoever drinks it can"
                                  " Gigantamax - or stop, if they already could!"]
    rows = [("%s  Lv. %d%s" % (p.display_name, p.level, "  (G-Max)" if getattr(p, "gmax_factor", False) else ""), i)
            for i, p in enumerate(party)]

    def chose(i):
        if i is None:
            return
        galar_jobs._say(state_, cook(game, party[i])[1])
    galar_jobs._pick(state_, "MAX SOUP", rows, chose, hello)
    return True
