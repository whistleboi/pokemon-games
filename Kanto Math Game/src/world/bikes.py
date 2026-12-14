"""Hoenn's two bikes from Rydel's Cycles (Hoenn G5b, 12-14; Emerald).

Rydel in Mauville lets you pick the Mach Bike or the Acro Bike, and swaps one for the other whenever you come back
(Emerald's Rydel). What each rides over on the walked maps:
  the Mach Bike  muddy slopes (a map's "slope:" decor: Granite Cave, Routes 111 / 115 / 119, the Safari Zone) and
                 Sky Pillar's cracked floors while you keep moving (the map's "cracked", dungeon._cracked_floor)
  the Acro Bike  round stones and the white rails, hopping (a map's "stones:" decor: Jagged Pass's bumpy slope,
                 Route 119, the Safari Zone) - its wheelie and bunny hop are the Acro frames on them
Both ride Cycling Road, the bike ramps and a map's "cycling" stretch. Every other region's single Bicycle (and an
old Hoenn save's) still does all of it: kind() is None for it."""
BIKES = ("MACH_BIKE", "ACRO_BIKE")
FLAG = "got_bike_hoenn"
EVENT_HANDLES = ("gift_item", "flag")
NAME = {"MACH_BIKE": "MACH BIKE", "ACRO_BIKE": "ACRO BIKE"}


def has(story):
    """A bike of any kind: every region's Bicycle, or Hoenn's Mach / Acro."""
    inv = story.inventory
    return any(inv.get(k, 0) > 0 for k in ("BICYCLE",) + BIKES)


def kind(story):
    """"MACH" / "ACRO" when Rydel's own bike is what you ride, else None (the Bicycle: does everything)."""
    inv = story.inventory
    if inv.get("BICYCLE", 0) > 0:
        return None
    return "MACH" if inv.get("MACH_BIKE", 0) > 0 else "ACRO" if inv.get("ACRO_BIKE", 0) > 0 else None


def can(story, what):
    """Can your bike take what: "slope" (Mach), "stones" (Acro), "crack" (keep riding over cracked floor: Mach)."""
    if not has(story):
        return False
    k = kind(story)
    need = {"slope": "MACH", "crack": "MACH", "stones": "ACRO"}.get(what)
    return k is None or need is None or k == need


def blocked_words(story, what):
    """What a slope / the stones say when your bike can't take them."""
    other = {"slope": "a MACH BIKE", "stones": "an ACRO BIKE"}[what]
    if has(story):
        return [f"Your bike can't manage this. {other[0].upper() + other[1:]} could.", "Rydel in Mauville will swap bikes for you."]
    return None


def give(story, item):
    for k in BIKES + ("BICYCLE",):
        story.inventory.pop(k, None)
    story.inventory[item] = 1
    story.story_flags[FLAG] = True


def event(state, ev, lines, show):
    """Rydel: pick a bike the first time (back out and he picks the Mach Bike); after, swap it for the other."""
    from src.states.systems.pick_list import PickListState
    game = state.game
    story = game.story_manager
    mine = next((k for k in BIKES if story.inventory.get(k, 0) > 0), None)
    old = story.inventory.get("BICYCLE", 0) > 0 and story.story_flags.get(FLAG)
    if mine is None and not old:
        def chose(v):
            item = v or "MACH_BIKE"
            give(story, item)
            show((["Rydel: Can't decide? Then take the MACH BIKE. You can swap it any time!"] if v is None else [])
                 + [f"{getattr(game, 'player_name', 'You')} received the {NAME[item]}!",
                    "Rydel: Ride it everywhere, and tell people about my shop! Come back if you want the other one."])
        first = ["Rydel: Welcome to Rydel's Cycles! You came all the way from Littleroot?",
                 "Then take a bike! The MACH BIKE is fast: it climbs muddy slopes and races over cracked floors.",
                 "The ACRO BIKE does wheelies and bunny hops: it hops across stones and along narrow rails."]
        _then(state, show, first, lambda: game.change_state(PickListState(game, game.current_state, "WHICH BIKE?",
                                                                        [("Mach Bike", "MACH_BIKE"), ("Acro Bike", "ACRO_BIKE")], chose)))
        return
    other = "ACRO_BIKE" if mine == "MACH_BIKE" else "MACH_BIKE"

    def swap(v):
        if v is None:
            show(["Rydel: How's the bike? Treat it well!"])
            return
        give(story, v)
        show([f"Rydel: There you go! {getattr(game, 'player_name', 'You')} swapped for the {NAME[v]}!"])
    rows = [(f"Swap for the {NAME[other].title()}", other)] if mine else [("Mach Bike", "MACH_BIKE"), ("Acro Bike", "ACRO_BIKE")]
    _then(state, show, ["Rydel: How's the bike? Want to swap it for the other kind?"],
          lambda: game.change_state(PickListState(game, game.current_state, "SWAP BIKES?", rows, swap)))


def _then(state, show, lines, after):
    from src.states.overworld.common import _say_then
    _say_then(state, lines, after)
