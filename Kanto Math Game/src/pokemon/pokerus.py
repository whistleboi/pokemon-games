"""Pokerus (12-13, Jordan's canon-gap cards), in every region as in the games (Gen 3 on):

- caught: when a wild battle starts, 3 in 65,536 a party Pokemon picks it up (a strain lasting 1-4 days);
- spread: after any battle, each infected Pokemon may pass it (1 in 3) to the party Pokemon next to it;
- cured: when its days are up (counted in the party: a Pokemon in the PC waits), at the date's turn - it then can't
  catch it again;
- effect: infected or cured, a Pokemon earns double effort points from battle (items.gain_battle_evs);
- shown: the summary's Pokerus row, and the Pokemon Center nurse mentions it.

pokemon.pokerus: None, {"days": 1-4, "since": date ordinal it last counted}, or "CURED". Its own random roller, so
no region's seeded rolls move.
"""
import datetime
import random

CHANCE = 3 / 65536
SPREAD = 1 / 3
_RNG = random.Random()
CURED = "CURED"


def _today():
    return datetime.date.today().toordinal()


def state(pokemon):
    """None, "INFECTED" or "CURED"."""
    p = getattr(pokemon, "pokerus", None) if pokemon is not None else None
    if p == CURED:
        return CURED
    return "INFECTED" if isinstance(p, dict) else None


def doubles(pokemon):
    """Does it earn double effort points (infected or cured)?"""
    return state(pokemon) is not None


def infect(pokemon, rng=None, days=None):
    """Give it the virus (never again once cured; not an Egg)."""
    if pokemon is None or getattr(pokemon, "is_egg", False) or state(pokemon):
        return False
    pokemon.pokerus = {"days": int(days or (rng or _RNG).randint(1, 4)), "since": _today()}
    return True


def maybe_catch(game, rng=None):
    """A wild battle starts: one party Pokemon may pick it up. The infected one, or None."""
    rng = rng or _RNG
    if rng.random() >= CHANCE:
        return None
    team = [p for p in game.story_manager.player_team if p is not None and not getattr(p, "is_egg", False)]
    if not team:
        return None
    mon = rng.choice(team)
    return mon if infect(mon, rng) else None


def spread(game, rng=None):
    """After a battle: each infected Pokemon may pass it to its party neighbours. The newly infected."""
    rng = rng or _RNG
    team = list(game.story_manager.player_team)
    carriers = [i for i, p in enumerate(team) if state(p) == "INFECTED"]
    got = []
    for i in carriers:
        for j in (i - 1, i + 1):
            if 0 <= j < len(team) and rng.random() < SPREAD and infect(team[j], rng):
                got.append(team[j])
    return got


def tick(game, today=None):
    """The days go by for the party's infected Pokemon: cured when theirs are up. The cured."""
    today = _today() if today is None else today
    cured = []
    for p in game.story_manager.player_team:
        if state(p) != "INFECTED":
            continue
        d = p.pokerus
        passed = max(0, today - int(d.get("since", today)))
        if passed:
            d["days"] = int(d.get("days", 1)) - passed
            d["since"] = today
            if d["days"] <= 0:
                p.pokerus = CURED
                cured.append(p)
    return cured


def nurse_lines(story):
    """What the nurse says when a party Pokemon has it."""
    if any(state(p) == "INFECTED" for p in story.player_team):
        return ["Your Pokemon may be infected by Pokerus.",
                "Little is known about it, except that it's a tiny life-form that attaches to Pokemon.",
                "While infected, Pokemon are said to grow exceptionally well."]
    return []


def label(pokemon):
    """The summary's row, or None."""
    s = state(pokemon)
    return {"INFECTED": "Infected (PKRS)", CURED: "Cured"}.get(s)
