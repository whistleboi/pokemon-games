"""Route 113's volcanic ash and the Glass Workshop (Hoenn G5, 12-13; Emerald / ORAS).

The Glass Workshop's owner gives you the Soot Sack the first time you talk to him. With it, every ash-covered grass tile
you walk through on Route 113 (where the ash falls: weather_fx map_fx's zone) puts 1 ash in the sack, and that patch is
swept clean until you leave the route. The owner blows the ash into glass: the five flutes for ash (Emerald's prices;
ORAS's decorations we leave out - no Secret Bases). Ash kept: story_flags["soot_ash"] (to 9,999, as the sack shows)."""
SACK = "SOOT_SACK"
FLAG = "soot_ash"
MAX = 9999
AREA = "HOENN_ROUTE_113"
PRICES = [("BLUE_FLUTE", 250), ("YELLOW_FLUTE", 500), ("RED_FLUTE", 500), ("WHITE_FLUTE", 1000), ("BLACK_FLUTE", 1000)]
EVENT_HANDLES = ()


def ash(story):
    return int(story.story_flags.get(FLAG, 0) or 0)


def add(story, n):
    story.story_flags[FLAG] = max(0, min(MAX, ash(story) + int(n)))


def _ash_zone(game):
    from src.world import seasons
    for e in (seasons._areas(game).get(AREA) or {}).get("map_fx") or []:
        if e.get("fx") == "ASH":
            return e.get("zone") or []
    return []


def on_step(ds):
    """A step on Route 113's map: onto ash-covered grass with the Soot Sack, 1 ash (each patch once a visit)."""
    if getattr(ds, "area_key", None) != AREA or not hasattr(ds, "run"):
        return
    story = ds.game.story_manager
    if story.inventory.get(SACK, 0) <= 0 or getattr(ds.run, "index", 0) != 0:
        return
    from src.dungeon import core
    x, y = tuple(ds.run.player)
    if ds.run.floor.tile(x, y) != core.GRASS:
        return
    if not any(x0 <= x <= x1 and y0 <= y <= y1 for x0, y0, x1, y1 in _ash_zone(ds.game)):
        return
    swept = ds.__dict__.setdefault("_swept_ash", set())
    if (x, y) in swept:
        return
    swept.add((x, y))
    add(story, 1)


def event(state, ev, lines, show):
    """The Glass Workshop's owner: the Soot Sack first; after, his flutes for ash."""
    game = state.game
    story = game.story_manager
    if story.inventory.get(SACK, 0) <= 0:
        story.inventory[SACK] = 1
        show(["Owner: Ah, a visitor! The volcano's ash falls on the grass out there, and I make it into glass.",
              "Take this Soot Sack. Walk through the ash-covered grass and it'll gather the ash for you.",
              f"{getattr(game, 'player_name', 'You')} received the SOOT SACK!",
              "Bring me ash and I'll blow you a glass flute. Blue, 250 ash; Yellow and Red, 500; White and Black, 1,000."])
        return
    from src.states.game_corner import BPShopState

    class AshShopState(BPShopState):
        def __init__(self, game, previous_state):
            super().__init__(game, previous_state, items=PRICES, title="Glass Workshop")
            self.message = f"Which glass item would you like? You have {ash(game.story_manager):,} ash."

        def buy(self, prize):
            self.message = trade(self.game, prize[1], prize[2])

        def _wallet(self):
            return f"{ash(self.story):,} ash"

        def _price(self, cost):
            return f"{cost:,} ash"

    game.change_state(AshShopState(game, game.current_state))


def trade(game, item, cost):
    story = game.story_manager
    if ash(story) < cost:
        return f"You need {cost:,} ash for that. You have {ash(story):,}."
    if not story.has_room(item):
        return f"Your Bag can't hold any more {item.replace('_', ' ').title()}."
    add(story, -cost)
    story.story_flags["ash_glass"] = True   # (the Journal's page: J14 12-15)
    story.add_item(item, 1)
    return f"The owner blew you a {item.replace('_', ' ').title()}! ({ash(story):,} ash left)"
