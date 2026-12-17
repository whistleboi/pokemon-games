"""Watts (Galar canon gap G11, batch 1, 12-15 - Bulbapedia's "Watt" and "Watt Trader").

- The wallet: story flag gl_watts (W), shown by every Watt Trader.
- Dens: a Galar map's Max Raid den pays Watts the first time each day you take it on - 300 W, or 2,000 W once Eternatus is
  caught (Bulbapedia: a glowing den with a raid; ours has one every visit, so it's "the day's first"). A Wishing Piece
  used from the Bag there makes the den glow again: its Watts once more, and the next raid is a 4- or 5-star one.
- Watt Traders: the seven in the Wild Area (Meetup Spot, East Lake Axewell, Dappled Grove, Giant's Seat, Bridge Field,
  Hammerlocke Hills, Giant's Cap) sell one kind of Poke Ball, a Wishing Piece and five TRs, by Bulbapedia's daily rule:
  the first trader's first TR is the day's (0-49, one on each day), each next trader's seven on; the others are the
  first + 24, + 42, + 67 and + 96 (past 99: less 100); the ball is the first TR's number mod 9 (Net, Dive, Nest, Repeat,
  Timer, Luxury, Dusk, Heal, Quick), but Repeat for TR47, Quick for 48, Heal for 49. The Fields of Honor's (the Isle) has
  its fixed stock; Snowslide Slope's (the Crown Tundra) three balls, a Hyper Potion, a Wishing Piece and ten TRs in a row
  (ours by the day: Bulbapedia hasn't its pattern), and "today's highlight", once a day.
  A TR here is our TM for that move (tutors sell their TMs, 11-19); the six TR moves with no TM in the game are left out.
- The Digging Duo: 500 W a dig (src/world/galar_dig.py).
Map event: {"world": "galar_watts", "trader": <key of TRADERS>}.
"""
import datetime
import random

FLAG = "gl_watts"
TODAY = lambda: datetime.date.today()   # (a check may replace it)
DEN_PAID = "gl_watts_dens"   # ({area: date} - the dens paid today)
ETERNATUS = "gl_eternatus"   # (Eternatus caught: story_events galar_eternatus_catch)
DEN_WATTS, DEN_WATTS_LATE = 300, 2000
WISH_STARS = (4, 5)
# TR00-TR99: (move, W) - Bulbapedia's Watt Trader list.
TRS = [("SWORDS-DANCE", 2000), ("BODY-SLAM", 3000), ("FLAMETHROWER", 5000), ("HYDRO-PUMP", 8000), ("SURF", 5000),
       ("ICE-BEAM", 5000), ("BLIZZARD", 8000), ("LOW-KICK", 3000), ("THUNDERBOLT", 5000), ("THUNDER", 8000),
       ("EARTHQUAKE", 8000), ("PSYCHIC", 5000), ("AGILITY", 2000), ("FOCUS-ENERGY", 1000), ("METRONOME", 1000),
       ("FIRE-BLAST", 8000), ("WATERFALL", 3000), ("AMNESIA", 2000), ("LEECH-LIFE", 3000), ("TRI-ATTACK", 2000),
       ("SUBSTITUTE", 3000), ("REVERSAL", 2000), ("SLUDGE-BOMB", 5000), ("SPIKES", 2000), ("OUTRAGE", 8000),
       ("PSYSHOCK", 3000), ("ENDURE", 1000), ("SLEEP-TALK", 2000), ("MEGAHORN", 8000), ("BATON-PASS", 2000),
       ("ENCORE", 2000), ("IRON-TAIL", 5000), ("CRUNCH", 3000), ("SHADOW-BALL", 3000), ("FUTURE-SIGHT", 3000),
       ("UPROAR", 3000), ("HEAT-WAVE", 5000), ("TAUNT", 2000), ("TRICK", 2000), ("SUPERPOWER", 8000),
       ("SKILL-SWAP", 1000), ("BLAZE-KICK", 3000), ("HYPER-VOICE", 5000), ("OVERHEAT", 8000), ("COSMIC-POWER", 2000),
       ("MUDDY-WATER", 5000), ("IRON-DEFENSE", 2000), ("DRAGON-CLAW", 3000), ("BULK-UP", 2000), ("CALM-MIND", 2000),
       ("LEAF-BLADE", 5000), ("DRAGON-DANCE", 2000), ("GYRO-BALL", 3000), ("CLOSE-COMBAT", 8000), ("TOXIC-SPIKES", 2000),
       ("FLARE-BLITZ", 8000), ("AURA-SPHERE", 3000), ("POISON-JAB", 3000), ("DARK-PULSE", 3000), ("SEED-BOMB", 3000),
       ("X-SCISSOR", 3000), ("BUG-BUZZ", 5000), ("DRAGON-PULSE", 3000), ("POWER-GEM", 3000), ("FOCUS-BLAST", 8000),
       ("ENERGY-BALL", 5000), ("BRAVE-BIRD", 8000), ("EARTH-POWER", 5000), ("NASTY-PLOT", 2000), ("ZEN-HEADBUTT", 3000),
       ("FLASH-CANNON", 5000), ("LEAF-STORM", 8000), ("POWER-WHIP", 8000), ("GUNK-SHOT", 8000), ("IRON-HEAD", 5000),
       ("STONE-EDGE", 8000), ("STEALTH-ROCK", 3000), ("GRASS-KNOT", 3000), ("SLUDGE-WAVE", 5000), ("HEAVY-SLAM", 3000),
       ("ELECTRO-BALL", 3000), ("FOUL-PLAY", 3000), ("STORED-POWER", 2000), ("ALLY-SWITCH", 2000), ("SCALD", 3000),
       ("WORK-UP", 1000), ("WILD-CHARGE", 5000), ("DRILL-RUN", 3000), ("HEAT-CRASH", 3000), ("HURRICANE", 8000),
       ("PLAY-ROUGH", 5000), ("VENOM-DRENCH", 2000), ("DAZZLING-GLEAM", 3000), ("DARKEST-LARIAT", 5000),
       ("HIGH-HORSEPOWER", 5000), ("THROAT-CHOP", 3000), ("POLLEN-PUFF", 5000), ("PSYCHIC-FANGS", 5000),
       ("LIQUIDATION", 3000), ("BODY-PRESS", 3000)]
BALLS = [("NET_BALL", 50), ("DIVE_BALL", 50), ("NEST_BALL", 50), ("REPEAT_BALL", 50), ("TIMER_BALL", 50),
         ("LUXURY_BALL", 100), ("DUSK_BALL", 50), ("HEAL_BALL", 20), ("QUICK_BALL", 50)]
WISHING = ("WISHING_PIECE", 3000)
WILD = ["meetup", "axewell", "dappled", "seat", "bridge", "hills", "cap"]   # (the daily rule's order)
TRADERS = {"meetup": "Meetup Spot", "axewell": "East Lake Axewell", "dappled": "Dappled Grove", "seat": "Giant's Seat",
           "bridge": "Bridge Field", "hills": "Hammerlocke Hills", "cap": "Giant's Cap", "honor": "Fields of Honor",
           "snowslide": "Snowslide Slope"}
HONOR = [("POKE_BALLS", 10), ("GREAT_BALL", 30), ("ULTRA_BALL", 40), ("POTION", 10), ("SUPER_POTION", 40),
         ("HYPER_POTION", 80), ("POKE_DOLL", 20), WISHING]
TUNDRA_BALLS = BALLS + [("BEAST_BALL", 39980), ("DREAM_BALL", 39980)]
HIGHLIGHTS = [("GALARICA_TWIG", 1980), ("ARMORITE_ORE", 1980), ("DYNITE_ORE", 1980), ("STRAWBERRY_SWEET", 7980),
              ("LOVE_SWEET", 7980), ("BERRY_SWEET", 7980), ("CLOVER_SWEET", 7980), ("FLOWER_SWEET", 7980),
              ("STAR_SWEET", 7980), ("RIBBON_SWEET", 7980), ("RARE_CANDY", 4980), ("PP_UP", 6980), ("MAX_ELIXIR", 980),
              ("BOTTLE_CAP", 8000), ("RED_APRICORN", 1980), ("BLU_APRICORN", 1980),
              ("YLW_APRICORN", 1980), ("GRN_APRICORN", 1980), ("PNK_APRICORN", 1980), ("WHT_APRICORN", 1980),
              ("BLK_APRICORN", 1980), ("MAGMARIZER", 4980), ("LUCKY_EGG", 5980), ("KINGS_ROCK", 2980),
              ("LANSAT_BERRY", 1980), ("STARF_BERRY", 4980), ("ELECTIRIZER", 4980)]
# (Bulbapedia's list also has the Gigantamix: not in the game.)


# ------------------------------------------------------------------ the wallet
def watts(story):
    return int(story.story_flags.get(FLAG, 0) or 0)


def add(story, n):
    story.story_flags[FLAG] = max(0, watts(story) + int(n))
    return watts(story)


def spend(story, n):
    if watts(story) < n:
        return False
    add(story, -n)
    return True


# ------------------------------------------------------------------ dens
def galar(story):
    return str(story.get_current_region() if hasattr(story, "get_current_region") else "").upper() == "GALAR"


def den_watts(story):
    return DEN_WATTS_LATE if story.story_flags.get(ETERNATUS) else DEN_WATTS


def at_den(story, area=None):
    """A Galar den taken on: the day's Watts if it hasn't paid today. Returns the lines (none if it already paid)."""
    if not galar(story):
        return []
    area = area or story.current_area_key
    paid = story.story_flags.setdefault(DEN_PAID, {})
    today = TODAY().isoformat()
    if paid.get(area) == today:
        return []
    paid[area] = today
    n = den_watts(story)
    add(story, n)
    return ["The den's red glow faded... You got %s W!" % format(n, ",")]


def raid_area(game):
    """Is there a Max Raid den where you are (a Galar map whose menu has MAX RAID)?"""
    story = game.story_manager
    if not galar(story):
        return False
    area = (game.loader.area_data.get("STORY_PROGRESSION") or {}).get(story.current_area_key) or {}
    opts = area.get("options") or []
    return any(isinstance(o, dict) and o.get("action") == "MAX_RAID" for o in opts) or bool(area.get("max_raid_den"))


def wish(game, rng=random):
    """A Wishing Piece thrown in: the den glows again (its Watts once more) and its next raid is a 4- or 5-star one."""
    story = game.story_manager
    if not raid_area(game):
        return None
    (story.story_flags.setdefault(DEN_PAID, {})).pop(story.current_area_key, None)
    story.story_flags["gl_wish_star"] = rng.choice(WISH_STARS)
    return ["You threw the Wishing Piece into the Pokemon Den!", "A pillar of light shot up from the den!"]


def wish_star(story):
    """The star a Wishing Piece promised (used once), else None."""
    return story.story_flags.pop("gl_wish_star", None)


# ------------------------------------------------------------------ the traders
def _day(today=None):
    return (today or TODAY()).toordinal()


def wild_stock(game, key, today=None):
    """A Wild Area Watt Trader's stock today: [(item, W)] - its ball, a Wishing Piece, its five TRs (Bulbapedia's rule)."""
    first = (_day(today) + 7 * WILD.index(key)) % 50
    nums = [first, first + 24, first + 42, (first + 67) % 100, (first + 96) % 100]
    ball = {47: 3, 48: 8, 49: 7}.get(first, first % 9)
    return [BALLS[ball], WISHING] + [t for t in (tr(game, n) for n in nums) if t]


def tr(game, n):
    """TR n as ours: (the TM for its move, its Watt price), or None if no TM teaches it here."""
    from src.pokemon import tms
    move, price = TRS[n]
    key = _tm_of(game, move)
    return (key, price) if key else None


_TM_BY_MOVE = {}


def _tm_of(game, move):
    if not _TM_BY_MOVE:
        import json
        import os
        base = getattr(getattr(game, "assets", None), "assets_dir", None) or os.path.join(os.path.dirname(__file__), "..", "..", "assets")
        with open(os.path.join(base, "data", "tms.json"), encoding="utf-8") as f:
            for k, v in json.load(f).items():
                _TM_BY_MOVE.setdefault(v.get("move"), k)
    return _TM_BY_MOVE.get(move)


def tundra_stock(game, today=None):
    d = _day(today)
    balls = [TUNDRA_BALLS[(d + i) % len(TUNDRA_BALLS)] for i in range(3)]
    trs = [t for t in (tr(game, (d * 10 + i) % 100) for i in range(10)) if t]
    return balls + [("HYPER_POTION", 80), WISHING] + trs


def highlight(today=None):
    item, price = HIGHLIGHTS[_day(today) % len(HIGHLIGHTS)]
    return item, price


def stock(game, key, today=None):
    if key == "honor":
        return list(HONOR)
    if key == "snowslide":
        return tundra_stock(game, today)
    from src.world import galar_bike   # (the Wild Area's traders also tune the Rotom Bike: G11 batch 2)
    up = galar_bike.next_price(game.story_manager) if galar_bike.has_bike(game.story_manager) else None
    return wild_stock(game, key, today) + ([(galar_bike.UPGRADE_ITEM, up)] if up else [])


def buy(game, item, cost):
    from src.pokemon import forms, tms
    story = game.story_manager
    if item == "ROTOM_BIKE_UPGRADE":   # (src/world/galar_bike.py: the next of the three upgrades)
        from src.world import galar_bike
        if galar_bike.next_price(story) != cost:
            return "Your Rotom Bike's already tuned up."
        if not spend(story, cost):
            return "You haven't enough Watts for that."
        n = galar_bike.upgrade(story)
        return "Your Rotom Bike's turbo recharges faster now! (Upgrade %d of 3)" % n
    if tms.is_tm(item) and story.inventory.get(item, 0) > 0:
        return "You already have that TM."
    if watts(story) < cost:
        return "You haven't enough Watts for that."
    if not story.add_item(item, 1):   # (999 already: no sale, 12-17)
        return "Your Bag can't hold any more %s." % forms.item_label(item)
    spend(story, cost)
    story.story_flags["gl_watt_bought"] = True   # (the Journal's page: J14)
    return "Here you are! (%s)" % (tms.label(game, item) if tms.is_tm(item) else forms.item_label(item))


def _shop(game, back, key):
    from src.states.game_corner import BPShopState

    class WattShopState(BPShopState):
        def __init__(self):
            super().__init__(game, back, items=stock(game, key), title="Watt Trader - " + TRADERS[key])
            self.message = "What would you like? Paid for in Watts (W)."

        def buy(self, prize):
            self.message = buy(game, prize[1], prize[2])

        def _wallet(self):
            return "%s W" % format(watts(self.story), ",")

        def _price(self, cost):
            return "%s W" % format(cost, ",")

    return WattShopState()


def event(state_, ev, lines, show):
    """A Watt Trader: the shop (Snowslide Slope's: today's highlight too)."""
    from src.states.systems.pick_list import PickListState
    from src.pokemon import forms
    game = state_.game
    story = game.story_manager
    key = ev.get("trader", "meetup")
    hello = list(lines or []) or ["Watt Trader: Hello there! I'm your Watt Trader! (You have %s W.)" % format(watts(story), ",")]
    if key != "snowslide":
        game.change_state(_shop(game, state_, key))
        return True

    def chose(v):
        if v == "shop":
            game.change_state(_shop(game, state_, key))
        elif v == "highlight":
            item, price = highlight()
            if story.story_flags.get("gl_watt_highlight") == TODAY().isoformat():
                show(["Watt Trader: I'm fresh out of my daily highlight. Check back tomorrow!"])
            elif not story.has_room(item):
                show(["Watt Trader: Today's highlight is %s, but your Bag can't hold any more of those!" % forms.item_label(item)])
            elif not spend(story, price):
                show(["Watt Trader: Today's highlight is %s - just %s W! ...You haven't enough Watts, I'm afraid."
                      % (forms.item_label(item), format(price, ","))])
            else:
                story.story_flags["gl_watt_highlight"] = TODAY().isoformat()
                story.add_item(item, 1)
                show(["Watt Trader: You've got a keen eye! Thanks for your business!",
                      "You received %s!" % forms.item_label(item)])

    from src.states.overworld.common import _say_then
    _say_then(state_, hello, lambda: game.change_state(PickListState(
        game, state_, "WATT TRADER", [("REGULAR INVENTORY", "shop"), ("TODAY'S HIGHLIGHT", "highlight")], chose)))
    return True


def use_item(bag, back_to_bag):
    """The Wishing Piece from the Bag (items.FIELD "world_item"): thrown into the den where you are."""
    game = bag.game
    story = game.story_manager
    lines = wish(game)
    if not lines:
        back_to_bag(["There's no Pokemon Den here to throw it into."])
        return
    story.inventory["WISHING_PIECE"] = max(0, story.inventory.get("WISHING_PIECE", 0) - 1)
    walk = getattr(game, "dungeon_state", None)   # (the den's next raid rolls fresh: the 4- or 5-star one)
    if walk is not None:
        walk._raid_next = None
        walk.__dict__.pop("_raid_rolls", None)
    back_to_bag(lines)
