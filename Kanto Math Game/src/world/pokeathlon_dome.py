"""The Pokeathlon Dome's counters and its Aprijuice stand (HGSS; Johto gaps 12-14). SoulSilver's own lists
(assets/data/pokeathlon_shop.json, kanto_handoff/johto_map_tools/j_athlon_shop.py) and its own lines (message banks 137, 138),
Bulbapedia's rules (Pokeathlon Dome, Apriblender, Data Card).

- The Athlete Shop: the day of the week's six prizes (twelve once you have the National Pokedex), each once a day, paid in
  Athlete Points.
- The vending machine: Fresh Water, Soda Pop, Lemonade, paid in money or in Athlete Points.
- The Data Card counter: the 27 cards in the file's five sets, one set at a time (the next comes in a day after the last is
  sold out); the monitor beside it shows what each card you own counts (story flag "athlon_tally", src/world/pokeathlon.py).
- The Aprijuice stand: the Apriblender for anyone with the Apricorn Box; then put in up to five Apricorns, walk 100 steps
  (each trip to another area counts 25) and the juice is ready - enough for three Pokemon. Bulbapedia's mixing rules: a
  strong taste +4 (a Black Apricorn +2 to every flavour), a weak one -2, each flavour 0-63; raising a flavour that isn't one of
  the two strongest makes it 10 less mild; past 100 in all, a flavour not raised is cut back. A Pokemon that drinks it keeps
  its flavours (its "aprijuice"), and src/world/pokeathlon.py's stars count them till the next drink. Every 100 steps the
  juice in the blender grows 1 milder (to 255).
- The jogger outside: 1,000 dashes in the Pokeathlon, three Rare Candies.
The shelf of other trainers' juices isn't here (their juices come from Link play and the file's default trainers)."""
import datetime
import json
import os
import random

_DATA = {}
APRICORNS = ("RED_APRICORN", "YLW_APRICORN", "BLU_APRICORN", "GRN_APRICORN", "PNK_APRICORN", "WHT_APRICORN", "BLK_APRICORN")
# each Apricorn's tastes: +1 strong, -1 weak, by flavour (spicy, sour, dry, bitter, sweet) - Bulbapedia's chart
TASTES = {"RED_APRICORN": (1, -1, 0, 0, 0), "YLW_APRICORN": (0, 1, -1, 0, 0), "BLU_APRICORN": (0, 0, 1, -1, 0),
          "GRN_APRICORN": (0, 0, 0, 1, -1), "PNK_APRICORN": (-1, 0, 0, 0, 1), "WHT_APRICORN": (-1, -1, -1, -1, -1),
          "BLK_APRICORN": (1, 1, 1, 1, 1)}
FLAVOURS = ("spicy", "sour", "dry", "bitter", "sweet")
STEPS_PER_TRIP = 25
JUICE_USES = 3
# the Data Cards: what each counts (its item text in the file), and where the count is kept
CARDS = {1: ("Pokeathlon wins", "wins"), 2: ("Pokeathlon losses", "losses"), 3: ("Dashes", "dash"), 4: ("Jumps", "jump"),
         5: ("Hurdle Dash wins", "won_hurdle"), 6: ("Relay Run wins", "won_relay"), 7: ("Pennant Capture wins", "won_pennant"),
         8: ("Block Smash wins", "won_block"), 9: ("Disc Catch wins", "won_disc"), 10: ("Snow Throw wins", "won_snow"),
         11: ("Points scored", "points"), 12: ("Times failed", "fail"), 13: ("Times they got in each other's way", "impede"),
         14: ("Tackles", "tackle"), 15: ("Falls", "fall"), 16: ("Ring Drop wins", "won_ring"), 17: ("Lamp Jump wins", "won_lamp"),
         18: ("Circle Push wins", "won_circle"), 19: ("Link Pokeathlon wins", None), 20: ("Link Pokeathlon losses", None),
         21: ("Events won", "event_won"), 22: ("Events lost", "event_lost"), 23: ("Switches", "switch"),
         24: ("Goal Roll wins", "won_goal"), 25: ("Individual prizes", "prizes"), 26: ("Instructions to your Pokemon", "order"),
         27: ("Time in the Pokeathlon", "time")}
DAYS = ("monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday")


def data():
    if not _DATA:
        _DATA.update(json.load(open(os.path.join("assets", "data", "pokeathlon_shop.json"), encoding="utf-8")))
    return _DATA


def _name(key):
    return key.replace("_", " ").title().replace("Kings", "King's").replace("Pp Up", "PP Up")


def _points(story):
    return int(story.story_flags.get("athlon_points", 0))


def _today(date=None):
    return (date or datetime.date.today())


def _pick(state, title, rows, then):
    from src.states.systems.pick_list import PickListState
    state.game.change_state(PickListState(state.game, state, title, rows, then))


# ---------------------------------------------------------------- the Athlete Shop
def todays_prizes(story, date=None):
    """[(item, points)] on sale today: the day of the week's, the last six once you have the National Pokedex."""
    from src.states.systems.pokedex import has_national_dex
    day = data()["shop"][DAYS[_today(date).weekday()]]
    return [tuple(p) for p in day["always"] + (day["national_dex"] if has_national_dex(story) else [])]


def _bought(story, date=None):
    f = story.story_flags
    today = _today(date).isoformat()
    if f.get("athlon_shop_day") != today:
        f["athlon_shop_day"], f["athlon_shop_bought"] = today, []
    return f["athlon_shop_bought"]


def buy_prize(story, k, date=None):
    """Buy today's prize k. Returns the lines to say."""
    item, price = todays_prizes(story, date)[k]
    bought = _bought(story, date)
    if k in bought:
        return ["That one's sold out today. Please come back tomorrow for a whole new set of prizes!"]
    if _points(story) < price:
        return ["Not enough points..."]
    if not story.has_room(item):
        return [f"Your Bag can't hold any more {_name(item)}."]
    story.story_flags["athlon_points"] = _points(story) - price
    story.add_item(item)
    bought.append(k)
    return [f"You got {_name(item)}! ({price} Athlete Points)", "Thank you, please come again."]


def shop(state, show):
    story = state.game.story_manager
    prizes = todays_prizes(story)
    bought = _bought(story)
    if len(bought) >= len(prizes):
        return show(["We are closed for the day. Please come back tomorrow for a whole new set of prizes!"])
    rows = [(f"{_name(i)}  {p} pts" + ("  (SOLD)" if k in bought else ""), k) for k, (i, p) in enumerate(prizes)]

    def picked(k):
        if k is None:
            return show(["Thank you, please come again."])
        show(buy_prize(story, k))
        state.game.data.save()
    _pick(state, f"ATHLETE SHOP - {_points(story)} POINTS", rows, picked)


# ---------------------------------------------------------------- the vending machine
def buy_drink(story, k, with_points):
    item, money, pts = data()["vending"][k]
    if not story.has_room(item):
        return [f"Your Bag can't hold any more {_name(item)}."]
    if with_points:
        if _points(story) < pts:
            return ["Not enough points..."]
        story.story_flags["athlon_points"] = _points(story) - pts
    else:
        if getattr(story, "money", 0) < money:
            return ["Not enough money..."]
        story.money -= money
    story.add_item(item)
    return [f"Clang! A can of {_name(item)} dropped down."]


def vending(state, show):
    story = state.game.story_manager
    rows = [(f"{_name(i)}  ${m} / {p} pts", k) for k, (i, m, p) in enumerate(data()["vending"])]

    def drink(k):
        if k is None:
            return show(["Decided not to buy a drink."])
        i, m, p = data()["vending"][k]
        _pick(state, f"PAY FOR {_name(i).upper()}", [(f"${m}", False), (f"{p} ATHLETE POINTS", True)],
              lambda pts: show(["Decided not to buy a drink."]) if pts is None else (show(buy_drink(story, k, pts)), state.game.data.save()))
    _pick(state, "VENDING MACHINE", rows, drink)


# ---------------------------------------------------------------- Data Cards
def card_on_sale(story, date=None):
    """The set of cards on sale now ([(card, points)]), or None with the reason: run out for today, or all collected."""
    f = story.story_flags
    own = set(f.get("athlon_cards", []))
    for k, s in enumerate(data()["cards"]):
        left = [(c, p) for c, p in s if c not in own]
        if left:
            if k and f.get("athlon_card_set_done") == _today(date).isoformat():
                return None, "later"
            return left, None
    return None, "all"


def buy_card(story, card, date=None):
    f = story.story_flags
    price = dict(c for s in data()["cards"] for c in [tuple(x) for x in s])[card]
    if _points(story) < price:
        return ["Not enough points..."]
    f["athlon_points"] = _points(story) - price
    f.setdefault("athlon_cards", []).append(card)
    its_set = next(s for s in data()["cards"] if card in [c for c, _p in s])
    if all(c in f["athlon_cards"] for c, _p in its_set):
        f["athlon_card_set_done"] = _today(date).isoformat()   # (the next set comes in from tomorrow)
    return [f"You got Data Card {card:02d}! It shows: {CARDS[card][0]}.", "You can check it at the monitor next to me."]


def cards(state, show):
    story = state.game.story_manager
    left, why = card_on_sale(story)
    if why == "later":
        return show(["We have run out of Data Cards. But don't be disappointed. There are more Data Cards to come!",
                     "I will make sure to get them for you. Please come back later."])
    if why == "all":
        return show(["You have collected all the Data Cards! Wonderful! You are a true Pokeathlete!"])
    rows = [(f"Data Card {c:02d}: {CARDS[c][0]}  {p} pts", c) for c, p in left]

    def picked(c):
        if c is None:
            return show(["Thank you. Please come again!"])
        show(buy_card(story, c))
        state.game.data.save()
    _pick(state, f"DATA CARDS - {_points(story)} POINTS", rows, picked)


def card_value(story, card):
    f = story.story_flags
    key = CARDS[card][1]
    if key is None:
        return "0 (no Link play here)"
    if key == "wins":
        return str(int(f.get("athlon_wins", 0)))
    if key == "losses":
        return str(int(f.get("athlon_losses", 0)))
    v = int(f.get("athlon_tally", {}).get(key, 0))
    if key == "time":
        return f"{v // 3600}:{v // 60 % 60:02d}:{v % 60:02d}"
    return str(v)


def monitor(state, show):
    story = state.game.story_manager
    own = sorted(story.story_flags.get("athlon_cards", []))
    if not own:
        return show(["Opening the Pokeathlon Data...", "No Data Cards. The counter next to the monitor sells them."])
    show(["Opening the Pokeathlon Data..."] + [f"{CARDS[c][0]}: {card_value(story, c)}" for c in own] + ["Thank you for accessing!"])


# ---------------------------------------------------------------- the Aprijuice stand
def blender(story):
    return story.story_flags.setdefault("apriblender", {"flav": [0] * 5, "mild": 0, "uses": 0, "mixing": [], "steps": 0})


def mix(juice, apricorn, rng=random):
    """One Apricorn into the juice (Bulbapedia's steps)."""
    flav = juice["flav"]
    order = sorted(range(5), key=lambda k: (-flav[k], k))
    top2 = set(order[:2])
    t = TASTES[apricorn]
    raised = []
    for k in range(5):
        if t[k] > 0:
            flav[k] = min(63, flav[k] + (2 if apricorn == "BLK_APRICORN" else 4))
            raised.append(k)
        elif t[k] < 0:
            flav[k] = max(0, flav[k] - 2)
    if any(k not in top2 and any(flav) for k in raised):
        juice["mild"] = max(0, juice["mild"] - 10)
    over = sum(flav) - 100
    if over > 0:
        if apricorn == "BLK_APRICORN":
            k = rng.randrange(5)
        elif apricorn == "WHT_APRICORN":
            k = None
        else:
            rest = [k for k in range(5) if k not in raised] or list(range(5))
            k = sorted(rest, key=lambda k: (-flav[k], k))[0]
        if k is not None:
            flav[k] = max(0, flav[k] - over)


def on_travel(game, rng=random):
    """A trip: 25 steps for the blender - the mixing comes along, the juice grows milder. Returns lines or []."""
    story = game.story_manager
    b = story.story_flags.get("apriblender")
    if not b:
        return []
    before = b["steps"]
    b["steps"] += STEPS_PER_TRIP
    if b["uses"] > 0 and not b["mixing"]:
        b["mild"] = min(255, b["mild"] + b["steps"] // 100 - before // 100)
    if b["mixing"] and b["steps"] >= 100:
        for a in b["mixing"]:
            mix(b, a, rng)
        b["mixing"], b["uses"] = [], JUICE_USES
        return ["The Aprijuice in the Apriblender is ready!"]
    return []


def taste(b):
    flav = b["flav"]
    if not any(flav):
        return "There's no flavour to it yet."
    k = sorted(range(5), key=lambda k: (-flav[k], k))[0]
    v = flav[k]
    strength = "a hint of" if v <= 20 else "quite" if v <= 40 else "a strong" if v < 63 else "the ultimate"
    return f"It tastes {strength} {FLAVOURS[k]}! (Flavour {sum(flav)}, mildness {b['mild']})"


def feed(story, mon):
    b = blender(story)
    if b["uses"] <= 0 or b["mixing"]:
        return ["There's no Aprijuice ready in the Apriblender."]
    mon.__dict__["aprijuice"] = {"flav": list(b["flav"]), "mild": int(b["mild"])}
    b["uses"] -= 1
    if b["uses"] <= 0:
        b["flav"], b["mild"] = [0] * 5, 0
    return [f"{mon.name} drank the Aprijuice! Its Performance changed.", taste({"flav": mon.__dict__["aprijuice"]["flav"],
                                                                                  "mild": mon.__dict__["aprijuice"]["mild"]})]


def stand(state, show):
    game = state.game
    story = game.story_manager
    f = story.story_flags
    if "apriblender" not in f:
        if story.inventory.get("APRICORN_BOX", 0) <= 0:
            return show(["Energy drink! Welcome to the Aprijuice stand!",
                         "Aprijuice is made from Apricorns. Come back when you have something to carry them in!"])
        blender(story)
        game.data.save()
        return show(["Energy drink! Welcome to the Aprijuice stand! You don't know about Aprijuice? There, take this!",
                     "You received the Apriblender! You put it away in the Apricorn Box.",
                     "Put Apricorns in the Apriblender - as many as you can, the more the merrier! Then you walk, and it mixes.",
                     "Aprijuice improves a Pokemon's Performance. Give it before a Pokeathlon event!"])
    b = blender(story)
    rows = [("PUT IN APRICORNS", "put"), ("GIVE APRIJUICE", "give"), ("TASTE", "taste")]

    def picked(c):
        if c is None:
            return show(["Charge yourself with friendship! Come back again when you want more!"])
        if c == "taste":
            if b["mixing"]:
                return show([f"It's still mixing: {len(b['mixing'])} Apricorns, {max(0, 100 - b['steps'])} steps to go."])
            return show([taste(b) if b["uses"] else "The Apriblender is empty."])
        if c == "give":
            team = [p for p in story.player_team if p is not None and not p.__dict__.get("is_egg")]
            return _pick(state, f"GIVE APRIJUICE ({b['uses']} LEFT)", [(p.name, k) for k, p in enumerate(team)],
                         lambda k: None if k is None else (show(feed(story, team[k])), game.data.save()))
        if b["mixing"]:
            return show(["It's still mixing. Walk a little more!"])
        put_in([])

    def put_in(chosen):
        have = [a for a in APRICORNS if story.inventory.get(a, 0) - chosen.count(a) > 0]
        if len(chosen) >= 5 or not have:
            return start(chosen)
        rows_a = [(f"{_name(a)} (x{story.inventory[a] - chosen.count(a)})", a) for a in have] + [("DONE", "done")]
        _pick(state, f"APRICORNS IN: {len(chosen)} OF 5", rows_a,
              lambda a: start(chosen) if a in (None, "done") else put_in(chosen + [a]))

    def start(chosen):
        if not chosen:
            return show(["You didn't put anything in."])
        for a in chosen:
            story.inventory[a] -= 1
        b["mixing"], b["steps"] = list(chosen), 0
        game.data.save()
        show([f"You put {len(chosen)} Apricorn{'s' if len(chosen) > 1 else ''} in the Apriblender.",
              "Walk 100 steps and it'll be Aprijuice!"])
    _pick(state, "APRIJUICE STAND", rows, picked)


# ---------------------------------------------------------------- the jogger
DASH_GOAL = 1000


def jogger(state, show):
    story = state.game.story_manager
    f = story.story_flags
    if f.get("athlon_jogger_candy"):
        return show(["I've become your fan! I would run anywhere for you! I'll be supporting you!"])
    if int(f.get("athlon_tally", {}).get("dash", 0)) >= DASH_GOAL:
        f["athlon_jogger_candy"] = True
        story.add_item("RARE_CANDY", 3)
        state.game.data.save()
        return show(["...Oh, you have done the dash 1,000 times? I thought it was basically impossible!",
                     "Thank you! Please take this!", "You got 3 Rare Candies!"])
    show(["Huff huff! Everyday training is the sure way to glory! Dashing 1,000 times! That's my goal for now.",
          "What's your goal? Having a goal lets you enjoy life more."])
