"""Paldea's Pokedexes beyond the Paldea one (REGION_START.PALDEA.kitakami_dex, dev/builders/paldea_dex.py).

- "kitakami:<n>": at least n of the Kitakami Pokedex's 200 registered (seen or caught, as the Pokedex counts a
  sighting). Scarlet's Perrin waits for 150 (Bulbapedia's Perrin page).
"""


def kitakami_dex(story):
    return list((story.get_region_start("PALDEA") or {}).get("kitakami_dex") or [])


def registered(story, dex):
    """The species of dex you've seen or caught."""
    game = getattr(story, "game", None)
    data = getattr(getattr(game, "data", None), "data", None) or {}
    have = {int(v) for v in data.get("seen_pokemon", []) or [] if str(v).isdigit()}
    have |= {int(v.get("id", 0)) for v in (data.get("pokedex") or {}).values() if isinstance(v, dict)}
    return [p for p in dex if p in have]


def condition(story, arg):
    kind, _, n = arg.partition(":")
    if kind == "kitakami":
        return len(registered(story, kitakami_dex(story))) >= int(n or 0)
    return False
