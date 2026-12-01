"""Alola's Ribbons (Ultra Sun / Ultra Moon; Alola batch 19, Jordan: "Alola's ribbons on each Pokemon, shown on its summary,
given where USUM gives them"). Each Pokemon keeps a list of ribbon keys (Pokemon.ribbons, saved with it; the names are
src/pokemon/contest.py SPECIAL_RIBBONS), shown on its Summary.
- Footprint Ribbon: the Pokemon Breeder in the Hano Grand Resort's lobby, for a lead Pokemon 30 or more levels above the
  level it was met at (met_level below).
- Best Friends Ribbon: the girl in Malie City's community center, for a lead Pokemon at the most affection (or friendship).
- Alola Champion Ribbon: every Pokemon on the team the first time you become Alola's Champion (src/states/hall_of_fame.py).
- Battle Tree Great / Master Ribbon: every Pokemon on the team when a Battle Legend falls in a normal / Super challenge
  (src/world/frontier.py after_battle).
Events {"world": "alola_ribbons", "breeder" | "best_friends": true}."""

FOOTPRINT_LEVELS = 30
MAX_BOND = 255


def met_level(p):
    """The level it was met at: recorded once (the level it was caught at, else its level now) and kept after."""
    lv = getattr(p, "met_level", None)
    if lv is None:
        lv = getattr(p, "caught_level", None) or int(getattr(p, "level", 1) or 1)
        try:
            p.met_level = int(lv)
        except Exception:
            pass
    return int(lv)


def label(key):
    from src.pokemon.contest import ribbon_label
    return ribbon_label(key)


def give(mons, key):
    """Give the ribbon to each Pokemon that hasn't got it. Returns the Pokemon given it."""
    got = []
    for p in mons or []:
        if p is None or getattr(p, "is_egg", False):
            continue
        rib = getattr(p, "ribbons", None)
        if rib is None:
            rib = p.ribbons = []
        if key not in rib:
            rib.append(key)
            got.append(p)
    return got


def team(story):
    return [p for p in story.player_team if p is not None and not getattr(p, "is_egg", False)]


def _lead(story):
    return next(iter(team(story)), None)


def best_friends(p):
    from src.pokemon import affection
    return (int(getattr(p, "affection", 0) or 0) >= affection.MAX_AFFECTION
            or int(getattr(p, "friendship", 0) or 0) >= MAX_BOND)


def event(state_, ev, lines, show):
    story = state_.game.story_manager
    lead = _lead(story)
    if lead is None:
        return show(list(lines or []) or ["..."])
    name = lead.display_name
    if ev.get("breeder"):
        grown = int(getattr(lead, "level", 1) or 1) - met_level(lead)
        if "FOOTPRINT" in (lead.ribbons or []):
            return show([f"Breeder: {name} still wears that Footprint Ribbon proudly. What a bond!"])
        if grown >= FOOTPRINT_LEVELS:
            give([lead], "FOOTPRINT")
            return show(list(lines or []) + [f"Breeder: {name} has grown {grown} levels since you met! That takes real care.",
                                             f"{name} received the {label('FOOTPRINT')}!"])
        return show(list(lines or []) + [f"Breeder: {name} has grown {max(0, grown)} level{'s' if grown != 1 else ''} since you "
                                         f"met. Come back when it's grown {FOOTPRINT_LEVELS}!"])
    if ev.get("best_friends"):
        if "BEST_FRIENDS" in (lead.ribbons or []):
            return show([f"Girl: You and {name} are the best of friends. I can tell!"])
        if best_friends(lead):
            give([lead], "BEST_FRIENDS")
            return show(list(lines or []) + [f"Girl: {name} adores you! You two are best friends - here, this is for it.",
                                             f"{name} received the {label('BEST_FRIENDS')}!"])
        return show(list(lines or []) + [f"Girl: {name} likes you... but best friends? Spend more time together and come back!"])
    return show(list(lines or []) or ["..."])


def condition(story, arg):
    return False
