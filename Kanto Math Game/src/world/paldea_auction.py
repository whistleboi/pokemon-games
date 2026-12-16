"""Porto Marinada Market's daily auctions (Paldea gap G5, 12-14; Bulbapedia's "Porto Marinada Market": its venue tables,
discounts, starting bids, bidding and the eight bidders, as in Scarlet). After Kofu's Gym Test the market's auctioneers
sell one lot each a day:

    each venue draws its lot for the day from its weighted table (the same lot all day; a new one at midnight); the lot's
    quantity is drawn from its range, a discount comes off for a bundle ((100 - quantity x rate) / 100) and the opening
    bid is quantity x minimum price x discount, rounded to the nearest $100
    two of the market's eight regulars bid against you, each with a budget (quantity x base price x their rate x
    discount; a higher rate - and more high bids - for the one whose wish item is up, who says so at the start)
    you bid first (open at the start or $500 more; then $500 or $1,000 more), then each bidder raises low or high or
    drops out once a raise would pass their budget; while all three are in you may skip a turn; last one in wins
    lots whose base price is $10,000 or more are "expensive": every raise is ten times as much
    you can only bid what you have; won or lost, the venue's lot is gone till tomorrow

Venue 4 (Jordan 12-15) sells the legends' own items, one of each for good: an item is in the draw while its Pokemon is in your
party or Boxes and you don't have the item (the first such row counts double); the auctioneer shows the next one up if you ask.

Ours: left out of the tables are Bottle Caps (Hyper Training's caps come only from its vendors) and venue 4's Prison Bottle (Hoopa
has no Unbound form here). Atticus's stall sells ninja suits, not Scarlet's replica clothes: src/world/paldea_ninja.py. The "expensive" line ($10,000 base) is ours - Bulbapedia doesn't give it.

Event: {"world": "paldea_auction", "venue": 1|2|3|4}."""
import datetime
import random

EVENT_HANDLES = ()
OPEN_FLAG = "pd_kofu_test"   # (Cascarrafa's Gym Test passed: the auctioneers sell to you)
EXPENSIVE = 10000
# venue: [(item, minimum price, base price, (fewest, most), discount rate, weight)] - Bulbapedia's table, weights /1001
VENUES = {
    1: [("POKE_BALLS", 50, 130, (50, 100), 0.7, 32), ("GREAT_BALL", 200, 350, (10, 50), 1, 60),
        ("ULTRA_BALL", 400, 600, (10, 30), 1, 90), ("PREMIER_BALL", 50, 130, (50, 100), 0.5, 60),
        ("HEAL_BALL", 100, 200, (3, 50), 1, 30), ("NET_BALL", 300, 1000, (3, 20), 1, 50),
        ("NEST_BALL", 300, 1000, (3, 20), 1, 50), ("REPEAT_BALL", 300, 1000, (3, 20), 1, 50),
        ("DIVE_BALL", 300, 1000, (3, 20), 1, 70), ("LUXURY_BALL", 900, 3000, (3, 20), 1, 70),
        ("QUICK_BALL", 300, 1000, (3, 20), 1, 70), ("DUSK_BALL", 300, 1000, (3, 20), 1, 70),
        ("TIMER_BALL", 500, 1000, (3, 20), 1, 50)],
    2: [("POTION", 50, 130, (50, 100), 0.7, 32), ("FRESH_WATER", 50, 130, (20, 50), 1, 90),
        ("SODA_POP", 150, 250, (10, 50), 1, 90), ("SUPER_POTION", 200, 500, (10, 50), 1, 30),
        ("LEMONADE", 150, 250, (10, 50), 1, 90), ("MOOMOO_MILK", 150, 300, (10, 50), 1, 90),
        ("HYPER_POTION", 800, 1000, (10, 50), 1, 60)]
       + [(v, 5000, 10000, (3, 30), 1, 40) for v in ("HP_UP", "PROTEIN", "IRON", "CARBOS", "CALCIUM", "ZINC")],
    3: [(w, 200, 500, (10, 50), 0.5, 50) for w in ("HEALTH_WING", "MUSCLE_WING", "RESIST_WING", "GENIUS_WING",
                                                   "CLEVER_WING", "SWIFT_WING")]
       + [(b, 100, 300, (10, 100), 0.5, 70) for b in ("POMEG_BERRY", "KELPSY_BERRY", "HONDEW_BERRY", "GREPA_BERRY",
                                                      "QUALOT_BERRY", "TAMATO_BERRY")],
}
VENUES[2] += [("PP_UP", 3000, 10000, (3, 20), 0.5, 20), ("PP_MAX", 10000, 30000, (1, 3), 0, 10)]
VENUES[3] += [("PP_UP", 3000, 10000, (3, 20), 0.5, 20), ("PP_MAX", 10000, 30000, (1, 3), 0, 10)]
for _v in (1, 2, 3):   # (in all three venues)
    VENUES[_v] += ([(s, 1500, 3000, (1, 1), 0, 10) for s in ("SUN_STONE", "MOON_STONE", "SHINY_STONE", "DUSK_STONE", "DAWN_STONE")]
                   + [("KINGS_ROCK", 3000, 10000, (1, 1), 0, 10), ("METAL_COAT", 1000, 3000, (1, 1), 0, 10),
                      ("RAZOR_CLAW", 5000, 15000, (1, 1), 0, 10), ("CRACKED_POT", 3000, 10000, (1, 1), 0, 10),
                      ("CHIPPED_POT", 3000, 10000, (1, 1), 0, 10)]
                   + [("FRIED_FILLET", 200, 360, (20, 50), 0.5, 24), ("HERBED_SAUSAGE", 200, 400, (20, 50), 0.5, 24),
                      ("HORSERADISH", 200, 410, (20, 50), 0.5, 24), ("CURRY_POWDER", 200, 450, (20, 50), 0.5, 23),
                      ("KLAWF_STICK", 300, 500, (20, 50), 0.5, 23)]   # (sandwich fillings, in since sandwiches: sign-off 12-15)
                   + [(b, 100000, 200000, (1, 1), 0, 2) for b in ("FAST_BALL", "LEVEL_BALL", "LURE_BALL", "HEAVY_BALL",
                                                                  "LOVE_BALL", "FRIEND_BALL", "MOON_BALL", "DREAM_BALL")])
PLATES = ("FLAME", "SPLASH", "ZAP", "MEADOW", "ICICLE", "FIST", "TOXIC", "EARTH", "SKY", "MIND", "INSECT", "STONE", "SPOOKY",
          "DRACO", "DREAD", "IRON", "PIXIE")
# venue 4: (item, the Pokemon whose item it is) - a row each, one chance each
LEGEND_LOTS = ([("SOUL_DEW", 380), ("SOUL_DEW", 381), ("METEORITE", 386), ("ROTOM_CATALOG", 479), ("ADAMANT_ORB", 483),
                ("ADAMANT_CRYSTAL", 483), ("LUSTROUS_ORB", 484), ("LUSTROUS_GLOBE", 484), ("GRISEOUS_ORB", 487),
                ("GRISEOUS_CORE", 487), ("GRACIDEA", 492)] + [(p + "_PLATE", 493) for p in PLATES]
               + [("REVEAL_GLASS", n) for n in (641, 642, 645, 905)]
               + [("DNA_SPLICERS", 646), ("N_SOLARIZER", 800), ("N_LUNARIZER", 800), ("RUSTED_SWORD", 888), ("RUSTED_SHIELD", 889),
                  ("SCROLL_OF_DARKNESS", 891), ("SCROLL_OF_WATERS", 891), ("REINS_OF_UNITY", 898)])
LEGEND_PRICE = (500, 4000)   # (the minimum and the base price of every one)
GOT_FLAG, SHOWN_FLAG = "pd_auction_legends", "pd_auction_shown"   # ([row won], {"day", "row"}: the one up now)
# the market's regulars: (who, wish item, base budget rate, wish budget rate, low raise, high raise, wish line)
BIDDERS = [
    ("Boy", "MOOMOO_MILK", 1.0, 1.3, 500, 500, "Oooh, I want this lot real bad!!!"),
    ("Girl", "LEMONADE", 1.0, 1.3, 500, 500, "This lot is mine!"),
    ("Man in Yellow", "KINGS_ROCK", 1.1, 1.5, 500, 1500, "I'll outbid all of ya!"),
    ("Woman in a Skirt", "METAL_COAT", 1.1, 1.5, 500, 1500, "I really wanna win!"),
    ("Burly Man", "BOTTLE_CAP", 1.2, 1.6, 500, 1500, "Time for this old geezer to shine!"),
    ("Older Woman", "GOLD_BOTTLE_CAP", 1.2, 1.6, 500, 1500, "I'm taking this home for sure!"),
    ("Old Man", "DREAM_BALL", 1.8, 2.0, 1500, 2000, "No way I'm lettin' this lot go!"),
    ("Grandma", "MOON_BALL", 1.8, 2.0, 1500, 2000, "Time to empty the pension pot!"),
]
LOW_BID = 7001 / 10001   # (a bidder's chance of the low raise; 3,001 / 10,001 when it's their wish item)


def today():
    return datetime.date.today().isoformat()


def _flag(venue):
    return "pd_auction_%d" % int(venue)


def discount(qty, rate):
    return (100 - qty * rate) / 100 if rate else 1.0


def legend_rows(story):
    """Venue 4's rows up for you: the Pokemon's with you (party or Boxes), and the item isn't yet."""
    have = {int(getattr(p, "id", 0) or 0) for p in list(story.player_team) + list(story.pc_pokemon) if p}
    got = story.story_flags.get(GOT_FLAG) or []
    return [i for i, (item, pid) in enumerate(LEGEND_LOTS)
            if pid in have and i not in got and not story.inventory.get(item, 0)]


def legend_row(story, next_one=False, day=None):
    """The row up at venue 4 today (None: nothing for you); next_one: the auctioneer puts the next one up instead."""
    rows = legend_rows(story)
    if not rows:
        return None
    day = day or today()
    shown = story.story_flags.get(SHOWN_FLAG)
    if not isinstance(shown, dict) or shown.get("day") != day or shown.get("row") not in rows:
        row = random.Random("%s|4" % day).choices(rows, weights=[2] + [1] * (len(rows) - 1))[0]
    elif next_one:
        row = rows[(rows.index(shown["row"]) + 1) % len(rows)]
    else:
        row = shown["row"]
    story.story_flags[SHOWN_FLAG] = {"day": day, "row": row}
    return row


def lot(venue, day=None, legend=None):
    """Today's lot at a venue: {"item", "qty", "start", "base", "expensive", "bidders": [...]} - the same all day.
    legend: venue 4's row (legend_row)."""
    rng = random.Random("%s|%d" % (day or today(), int(venue)))
    rows = VENUES[int(venue)] if legend is None else [(LEGEND_LOTS[legend][0],) + LEGEND_PRICE + ((1, 1), 0, 1)]
    item, low, base, (q0, q1), rate, _w = rng.choices(rows, weights=[r[5] for r in rows])[0]
    qty = rng.randint(q0, q1)
    disc = discount(qty, rate)
    start = max(100, int(round((qty * low * disc + 0.5) / 100.0)) * 100)
    bidders = []
    for who, wish, rate_b, rate_w, lo, hi, line in rng.sample(BIDDERS, 2):
        keen = wish == item
        bidders.append({"name": who, "keen": keen, "line": line if keen else "",
                        "budget": int(qty * base * (rate_w if keen else rate_b) * disc + 0.5),
                        "low": lo, "high": hi})
    return {"item": item, "qty": qty, "start": start, "base": base, "expensive": base >= EXPENSIVE, "bidders": bidders}


def sold_today(story, venue):
    return story.story_flags.get(_flag(venue)) == today()


def rival_turn(au, bidder, top, rng=random):
    """One bidder's turn: their new bid, or None (they drop out). top: the standing bid (None: nobody has bid)."""
    if top is None:
        return au["start"] if au["start"] <= bidder["budget"] else None
    times = 10 if au["expensive"] else 1
    lo_chance = (1 - LOW_BID) if bidder["keen"] else LOW_BID
    ups = [bidder["low"], bidder["high"]] if rng.random() < lo_chance else [bidder["high"], bidder["low"]]
    for up in ups:
        if top + up * times <= bidder["budget"]:
            return top + up * times
    return None


def _name(item, qty):
    from src.pokemon import forms
    label = "Poke Ball" if item == "POKE_BALLS" else forms.item_label(item)
    return "%s x%d" % (label, qty) if qty > 1 else label


def give(story, item, qty):
    if item == "POKE_BALLS":
        story.balls_left = getattr(story, "balls_left", 0) + qty
        return True
    return story.add_item(item, qty)


def event(state, ev, lines, show):
    from src.states.systems.pick_list import PickListState
    from src.states.overworld.common import _say_then
    game = state.game
    story = game.story_manager
    venue = int(ev.get("venue", 1))
    if not story.story_flags.get(OPEN_FLAG):
        return show(["Auctioneer: Sorry, the auctions are for regulars. Kofu's Gym Test is the way in."])
    if sold_today(story, venue):
        return show(["Auctioneer: Today's lot is sold! A new one goes up tomorrow."])
    row = None
    if venue == 4:
        row = legend_row(story, ev.get("_next"))
        if row is None:
            return show(["Auctioneer: I deal in rare keepsakes of legendary Pokemon. They only mean something to whoever travels with one!",
                         "Auctioneer: Nothing here for you today. Come back with a legend of your own."])
    au = lot(venue, legend=row)
    what = _name(au["item"], au["qty"])
    times = 10 if au["expensive"] else 1

    def money(v):
        return "${:,}".format(v)

    def close(lines_):
        story.story_flags[_flag(venue)] = today()
        _say_then(state, lines_, lambda: None)

    def round_(top, leader, inn, said):
        """Your turn. top/leader: the standing bid and who made it ("you" or a name; None); inn: the bidders still in."""
        purse = int(getattr(story, "money", 0) or 0)
        if leader == "you" and not inn:
            story.money = purse - top
            story.story_flags["pd_auction_won"] = True   # (the Journal's page: J14 12-15)
            give(story, au["item"], au["qty"])
            if row is not None:
                story.story_flags[GOT_FLAG] = list(story.story_flags.get(GOT_FLAG) or []) + [row]
            return close(said + ["Auctioneer: Going once... going twice... Sold! %s for %s!" % (what, money(top)),
                                 "You got %s!" % what])
        if top is None:
            raises = [au["start"], au["start"] + 500 * times]
            words = ["Open at", "Open at"]
        else:
            raises = [top + 500 * times, top + 1000 * times]
            words = ["Raise to", "Raise to"]
        rows = [("%s %s" % (w, money(v)), v) for w, v in zip(words, raises) if v <= purse]
        if leader != "you" and len(inn) == 2:
            rows.append(("Skip this turn", "skip"))
        if top is None and row is not None:   # (venue 4: look without joining in)
            if len(legend_rows(story)) > 1:
                rows.append(("See another lot", "next"))
            rows.append(("Not today", "leave"))
        else:
            rows.append(("Drop out", "out"))
        head = said + ["(The bid stands at %s%s. You have %s.)" % (money(top), " - " + leader if leader else "", money(purse))
                       if top is not None else "(You have %s.)" % money(purse)]

        def picked(v):
            game.change_state(state)
            if v == "leave" or (v is None and top is None and row is not None):
                return None
            if v == "next":
                return event(state, dict(ev, _next=True), [], show)
            if v is None or v == "out":
                return rivals_only(top, leader, inn, ["You dropped out."])
            mine, who = (top, leader) if v == "skip" else (v, "you")
            said2 = ["You: Pass!"] if v == "skip" else ["You: %s!" % money(v)]
            rivals(mine, who, list(inn), said2)
        _say_then(state, head, lambda: game.change_state(PickListState(game, state, "YOUR BID - %s" % what, rows, picked)))

    def rivals(top, leader, inn, said):
        """Each bidder still in takes a turn after you; then it's yours again (or you've won)."""
        still = []
        for b in inn:
            if leader != b["name"]:
                new = rival_turn(au, b, top)
                if new is None:
                    said.append("%s: I'm out." % b["name"])
                    continue
                top, leader = new, b["name"]
                said.append("%s: %s!" % (b["name"], money(new)))
            still.append(b)
        round_(top, leader, still, said)

    def rivals_only(top, leader, inn, said):
        """You're out: the bidders left finish it between them."""
        inn = list(inn)
        while inn and not (len(inn) == 1 and leader == inn[0]["name"]):
            for b in list(inn):
                if leader != b["name"]:
                    new = rival_turn(au, b, top)
                    if new is None:
                        inn.remove(b)
                    else:
                        top, leader = new, b["name"]
        if inn:
            return close(said + ["Auctioneer: Sold to the %s for %s!" % (leader.lower(), money(top))])
        close(said + ["Auctioneer: No sale today, folks!"])

    intro = list(lines or []) + ["Auctioneer: Today's lot: %s! We start at %s." % (what, money(au["start"]))]
    intro += ["%s: %s" % (b["name"], b["line"]) for b in au["bidders"] if b["line"]]
    round_(None, None, list(au["bidders"]), intro)
    return True
