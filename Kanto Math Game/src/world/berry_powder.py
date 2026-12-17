"""Berry Powder (FireRed; Jordan 12-13, canon gaps, Kanto G10): Cerulean's Berry Powder man, in his cottage up north, gives
you the Powder Jar and asks you to make powder with the Berry crusher at the Pokemon Centers' upstairs Direct Corner; then
he swaps powder for medicine and vitamins, FireRed's list and prices. The crush itself: src/states/berry_crush.py, started
from the Center 2F's Union Room desk (src/world/coop_desk.py) once you have the Jar.
    event {"world": "berry_powder"}                    the man
    story_flags["berry_powder"]                        the powder in your Jar (99,999 at most, as FireRed)"""

JAR = "POWDER_JAR"
FLAG = "berry_powder"
MAX = 99999
GOT_JAR = "got_powder_jar"
# FireRed's exchange (powder each)
EXCHANGE = [("ENERGY_POWDER", 50), ("ENERGY_ROOT", 80), ("HEAL_POWDER", 50), ("REVIVAL_HERB", 300), ("PROTEIN", 1000),
            ("IRON", 1000), ("CARBOS", 1000), ("CALCIUM", 1000), ("ZINC", 1000), ("HP_UP", 1000), ("PP_UP", 3000)]


def amount(story):
    return int(story.story_flags.get(FLAG, 0) or 0)


def add(story, n):
    story.story_flags[FLAG] = max(0, min(MAX, amount(story) + int(n)))
    return amount(story)


def berries(story):
    """The Berries in your Bag (key, count), for the crusher."""
    from src.pokemon import items
    out = []
    for k, n in sorted((story.inventory or {}).items()):
        if n and str(k).endswith("_BERRY") and (items.info(k) or {}).get("berry", True):
            out.append((k, int(n)))
    return out


def _label(k):
    return k.replace("_", " ").title().replace("Hp Up", "HP Up").replace("Pp Up", "PP Up")


def event(state, ev, lines, show):
    game = state.game
    story = game.story_manager
    if not story.inventory.get(JAR):
        story.add_item(JAR)
        story.story_flags[GOT_JAR] = True
        show(list(lines or []) + [
            "I make all kinds of medicine from Berry Powder. With good powder, I can make anything!",
            "There's a new machine for crushing Berries upstairs in every Pokemon Center, at the Direct Corner.",
            "Would you make Berry Powder for me with it? Here, keep it in this.",
            f"{getattr(game, 'player_name', None) or 'You'} received the POWDER JAR!",
            "Bring me Berry Powder, and I'll make medicine for you in return."])
        return
    have = amount(story)
    from src.states.systems.pick_list import PickListState
    from src.states.overworld.common import _say_then
    head = list(lines or []) + ["Er-hem! Have you brought me some Berry Powder?", f"(Your Powder Jar holds {have} units.)"]

    def done(v):
        game.change_state(state)
        if v is None:
            _say_then(state, ["Come and see me if you'd like to trade your Berry Powder."], None)
            return
        item, cost = v
        if amount(story) < cost:
            _say_then(state, ["Hm? You don't have enough Berry Powder."], None)
            return
        if not story.has_room(item):
            _say_then(state, [f"Hm? Your Bag can't hold any more {_label(item)}."], None)
            return
        add(story, -cost)
        story.story_flags["berry_powder_traded"] = True   # (the Journal's page: J14 12-15)
        story.add_item(item)
        _say_then(state, ["This is fine Berry Powder indeed. It will make excellent medicine.",
                          f"{getattr(game, 'player_name', None) or 'You'} received {_label(item).upper()}!",
                          f"(Your Powder Jar holds {amount(story)} units.)"], None)

    rows = [(f"{_label(k)}  -  {c}", (k, c)) for k, c in EXCHANGE]
    _say_then(state, head, lambda: game.change_state(PickListState(game, state, f"Trade powder ({have} units)", rows, done)))


def crush(state):
    """At the Direct Corner: pick a Berry, crush it with sums, and its powder goes in your Jar."""
    game = state.game
    story = game.story_manager
    from src.states.overworld.common import _say_then
    have = berries(story)
    if not have:
        _say_then(state, ["To use the Berry crusher, you need at least one Berry."], None)
        return
    from src.states.systems.pick_list import PickListState

    def picked(berry):
        game.change_state(state)
        if not berry:
            _say_then(state, ["Please come again!"], None)
            return
        story.inventory[berry] = int(story.inventory.get(berry, 0)) - 1
        if story.inventory[berry] <= 0:
            story.inventory.pop(berry, None)
        from src.states.berry_crush import BerryCrushState

        def made(powder):
            total = add(story, powder)
            _say_then(state, ([f"You ended up with {powder} units of Berry Powder." if powder else "No good Berry Powder could be made..."]
                              + [f"Your total amount of Berry Powder is {total}."]), None)
        game.change_state(BerryCrushState(game, state, berry, made))

    game.change_state(PickListState(game, state, "Which Berry will you crush?",
                                    [(f"{_label(k)}  x{n}", k) for k, n in have], picked))
