"""The Villa in the Resort Area (Pokemon Platinum; Sinnoh G6, 12-14).
Sources: pret/pokeplatinum res/field/maps/villa/scripts.s, src/overlay005/villa_furniture.c and
include/constants/villa_visitors.h; Bulbapedia's Villa and Villa furniture pages (prices, unlocks, who a piece brings).

- Its owner is moving away and gives you the Villa. The catalog is on the table, which comes free.
- Twenty pieces of furniture, bought with money; some are only listed once you've done something (Platinum's own rules).
  Each stands where Platinum stands it, drawn from Platinum's own model (sinnoh_map_tools/s_g6_villa_art.py), and blocks
  the tiles Platinum's collision box blocks.
- A visitor a day, or nobody, drawn by the date. Buying the Small Sofa brings Dawn, the Bookshelf Prof. Rowan, a
  Houseplant Gardenia and the Piano Cynthia, that same day. Our lines are our own.
  Not as Platinum: every visitor waits inside (Platinum has some knock and some walk in as you pass the table).

The room (RESORT_AREA house_0201) is built by sinnoh_map_tools/s_g6_villa.py.
Events {"world": "villa", ...}: "owner", "catalog", "piece": key, "visitor": key.
Conditions "world:villa:<arg>": "owned", "unowned", "has:<KEY>", "visitor:<KEY>".
State: story_flags "villa_owned", "villa_furniture" (keys owned), "villa_visitor" {"day", "who"} (a forced visitor)."""
import datetime
import hashlib

# key: (name, price, unlock (None: listed from the start), what you see when you look at it). Platinum's order
# (enum VillaFurnitureType); the build models are t7_o01..t7_o20 in the same order.
FURNITURE = {
    "TABLE": ("Table", 0, None, "A curved table. The furniture catalog lies open on it."),
    "BIG_SOFA": ("Big Sofa", 120000, None, "A big, soft sofa. It's hard not to sit down."),
    "SMALL_SOFA": ("Small Sofa", 90000, None, "A smaller sofa, just as soft as the big one."),
    "BED": ("Bed", 187000, None, "A bed with a canopy. It looks perfect for a long nap."),
    "NIGHT_TABLE": ("Night Table", 58000, None, "A little table by the bed, with a lamp on it."),
    "TV": ("TV", 220000, None, "A brand-new TV. Nothing good is on right now."),
    "AUDIO_SYSTEM": ("Audio System", 160000, None, "Soft, breezy music plays from the speakers."),
    "BOOKSHELF": ("Bookshelf", 150000, None, "Prof. Rowan's old books fill the shelves."),
    "RACK": ("Rack", 127000, None, "A lovely rack, with nothing on it yet."),
    "HOUSEPLANT": ("Houseplant", 120000, None, "The plants make the whole room smell fresh."),
    "PC_DESK": ("PC Desk", 168000, None, "A thin, stylish PC on a neat desk."),
    "MUSIC_BOX": ("Music Box", 25300, "rack", "The music box plays a gentle tune from home until it winds down."),
    "POKEMON_BUST": ("Pokemon Bust", 150000, "frontier_all", "A Pokemon statue so real it almost moves."),
    "POKEMON_BUST_SILVER": ("Pokemon Bust", 150000, "silver_print", "A silver Pokemon statue. Together, the two make a pair."),
    "PIANO": ("Piano", 146700, "hof10", "You play a few notes. The Champion's theme rings out!"),
    "GUEST_SET": ("Guest Set", 208000, "battleground50", "Comfy chairs around a round table, ready for guests."),
    "WALL_CLOCK": ("Wall Clock", 52000, "berries50", "Tick, tock. The clock keeps perfect time."),
    "MASTERPIECE": ("Masterpiece", 140000, "eggs30", "A painting so beautiful there are no words for it."),
    "TEA_SET": ("Tea Set", 108000, "guest_set", "A fancy tea set for a fancy afternoon."),
    "CHANDELIER": ("Chandelier", 120000, "steps300k", "The glass sparkles and throws light all over the room."),
}
UNLOCK_SAY = {"rack": "Buy the Rack", "frontier_all": "Battle at all five Battle Frontier facilities",
              "silver_print": "Win a Silver Print at the Battle Frontier", "hof10": "Enter Sinnoh's Hall of Fame 10 times",
              "battleground50": "Beat 50 Trainers at the Battleground", "berries50": "Plant 50 Berries in Sinnoh",
              "eggs30": "Hatch 30 Eggs", "guest_set": "Buy the Guest Set", "steps300k": "Walk 300,000 steps in Sinnoh"}
BRINGS = {"SMALL_SOFA": "COUNTERPART", "BOOKSHELF": "ROWAN", "HOUSEPLANT": "GARDENIA", "PIANO": "CYNTHIA"}

# Platinum's fifteen visitors (villa_visitors.h), each with lines of our own; a pair speaks in turn.
VISITORS = {
    "RIVAL": ("Barry", ["Barry: There you are! Too slow, as always!", "Barry: I'm going to beat the Battle Tower one of these days. Just watch!",
                        "Barry: Nice place. I'm coming here to hang out, like, all the time now."]),
    "COUNTERPART": ("Dawn", ["Dawn: A whole Villa, just for you? Lucky!", "Dawn: I have to share a room at home. This is like a dream.",
                             "Dawn: There are so many Pokemon around the Battle Zone. Mind if I rest a while?"]),
    "ROWAN": ("Prof. Rowan", ["Prof. Rowan: Hm! I was nearby on an errand. A fine place to rest.",
                              "Prof. Rowan: Some Pokemon evolve only in certain places. There is still so much to learn.",
                              "Prof. Rowan: This place reminds me of a house I shared with an old friend."]),
    "MOM": ("Mom", ["Mom: Oh my, what a grand Villa! I'll come and visit all the time.",
                    "Mom: If this were my place, I'd move that over there... Oops! It's yours, dear."]),
    "ROARK": ("Roark", ["Roark: The Underground runs under the Resort Area too. I wonder how far it goes...",
                        "Roark: If this were my place, I'd fill it with Fossils. Like a little museum!"]),
    "GARDENIA": ("Gardenia", ["Gardenia: This place is so dreamy! I just had to come and see it!",
                              "Gardenia: Grass-type Pokemon smell so nice, don't you think?"]),
    "FANTINA": ("Fantina", ["Fantina: Ah, c'est magnifique! A perfect place to practice the dance!",
                            "Fantina: I visit the Ribbon Syndicate often. So I will visit you often, too!"]),
    "MAYLENE": ("Maylene", ["Maylene: Um... thank you for letting me in. I'll tell you how my training is going!",
                            "Maylene: My training lets me feel how strong someone is. You're very strong!"]),
    "CRASHER_WAKE": ("Crasher Wake", ["Crasher Wake: Wahahaha! What a spread! It's... spectacular!",
                                      "Crasher Wake: A place like this needs a pool! Don't you think so?"]),
    "BYRON": ("Byron", ["Byron: Gwahahaha! A fancy place! I'm more used to the mines of Iron Island.",
                        "Byron: Roark and I don't always agree. That's why we battle! Gwahaha!"]),
    "CANDICE": ("Candice", ["Candice: Wow, it's so cozy here! I could stay all day!",
                            "Candice: Focus on what you love, and you'll get stronger. That's my motto!"]),
    "VOLKNER": ("Volkner", ["Volkner: Flint said to meet him here. ...He didn't tell you either?",
                            "Volkner: This place gives me ideas for my Gym."]),
    "CYNTHIA": ("Cynthia", ["Cynthia: I heard a lovely piano from outside, so I came in.",
                            "Cynthia: A quiet place like this helps me think about the old myths of Sinnoh."]),
    "FLINT_VOLKNER": ("Flint and Volkner", ["Flint: Hey! This is the place, Volkner! Make yourself at home!",
                                            "Volkner: It's not your house, Flint.",
                                            "Flint: Fire types are the way of the future! Don't listen to him!"]),
    "MAYLENE_CANDICE": ("Maylene and Candice", ["Candice: Isn't this place great, Maylene?", "Maylene: Y-yes! And the tea is delicious!",
                                                "Candice: Have some more! You're a growing girl!"]),
}
DAILY = [k for k in VISITORS if k != "CYNTHIA"]   # (Cynthia comes for the Piano)
NOBODY = 4                                        # (one day in five, as near as we can: no one visits)


def _today():
    return datetime.date.today()


def owned(story):
    return set(story.story_flags.get("villa_furniture") or [])


def has(story, key):
    return key == "TABLE" or key in owned(story)


def _count(story, kind):
    return int(((getattr(story, "feat_counts", None) or {}).get("SINNOH") or {}).get(kind, 0) or 0)


def unlocked(story, key):
    rule = FURNITURE[key][2]
    f = story.story_flags
    if rule is None:
        return True
    if rule == "rack":
        return has(story, "RACK")
    if rule == "guest_set":
        return has(story, "GUEST_SET")
    if rule == "frontier_all":
        from src.world import frontier
        return all(any(f"frontier_{fac}_{s}" in f for s in ("wins", "best", "silver")) for fac in frontier.SINNOH_FIVE)
    if rule == "silver_print":
        from src.world import frontier
        return any(f.get(f"frontier_{fac}_silver") for fac in frontier.SINNOH_FIVE)
    if rule == "hof10":
        from src.world import battleground
        return battleground.hof_entries(story) >= 10
    if rule == "battleground50":
        from src.world import battleground
        return battleground.wins(story) >= 50
    if rule == "berries50":
        return _count(story, "berries") >= 50
    if rule == "eggs30":
        return int(f.get("eggs_hatched", 0) or 0) >= 30
    if rule == "steps300k":
        return _count(story, "steps") >= 300000
    return False


def visitor(story, day=None):
    """Today's visitor's key, or None."""
    if not story.story_flags.get("villa_owned"):
        return None
    day = day or _today()
    forced = story.story_flags.get("villa_visitor") or {}
    if forced.get("day") == day.toordinal():
        return forced.get("who")
    n = int(hashlib.md5(f"villa:{day.isoformat()}".encode()).hexdigest(), 16)
    if n % NOBODY == 0:
        return None
    pool = DAILY + (["CYNTHIA"] if has(story, "PIANO") else [])
    return pool[(n // NOBODY) % len(pool)]


def condition(story, arg):
    if arg == "owned":
        return bool(story.story_flags.get("villa_owned"))
    if arg == "unowned":
        return not story.story_flags.get("villa_owned")
    if arg.startswith("has:"):
        return bool(story.story_flags.get("villa_owned")) and has(story, arg[4:])
    if arg.startswith("visitor:"):
        return visitor(story) == arg[8:]
    return False


def buy(story, key):
    """Lines; the piece is bought if you can (the catalog's check)."""
    name, price = FURNITURE[key][:2]
    if has(story, key):
        return [f"You already have the {name}."]
    if not unlocked(story, key):
        return [f"The {name} isn't in the catalog yet."]
    if getattr(story, "money", 0) < price:
        return [f"The {name} costs ${price:,}. You don't have enough money."]
    story.money -= price
    story.story_flags["villa_furniture"] = sorted(owned(story) | {key})
    out = [f"You bought the {name} for ${price:,}!", "It was delivered to the Villa right away!"]
    if key in BRINGS:
        story.story_flags["villa_visitor"] = {"day": _today().toordinal(), "who": BRINGS[key]}
        out.append(f"...It sounds like someone's at the door. It's {VISITORS[BRINGS[key]][0]}!")
    return out


def catalog_rows(story):
    """(label, key) for every piece listed now and not yet bought."""
    return [(f"{v[0].upper()}  ${v[1]:,}", k) for k, v in FURNITURE.items() if k != "TABLE" and not has(story, k) and unlocked(story, k)]


def event(state_, ev, lines, show):
    game = state_.game
    story = game.story_manager
    f = story.story_flags
    if ev.get("owner"):
        if f.get("villa_owned"):
            show(["The Villa is yours. Enjoy it!"])
            return
        f["villa_owned"] = True
        show(list(lines or []) + ["Owner: Oh, a Trainer! I'm moving far away, and I can't take this Villa with me.",
                                  "Owner: Someone strong like you should have it. Please, take it - it's free!",
                                  f"{getattr(game, 'player_name', 'You')} got the Villa!",
                                  "Owner: The furniture catalog is on the table. Fill the place with things you love!"])
        return
    if ev.get("piece"):
        key = ev["piece"]
        show([FURNITURE[key][3]])
        return
    if ev.get("visitor"):
        who = VISITORS[ev["visitor"]]
        said = who[1]
        if ev["visitor"] in ("FLINT_VOLKNER", "MAYLENE_CANDICE"):
            show(list(said))
            return
        show([said[_today().toordinal() % len(said)]])
        return
    if not ev.get("catalog"):
        return
    if not f.get("villa_owned"):
        show(["It's a curved table. A furniture catalog lies on it."])
        return
    rows = catalog_rows(story)
    soon = [UNLOCK_SAY[v[2]] for k, v in FURNITURE.items() if k != "TABLE" and not has(story, k) and not unlocked(story, k)]
    if not rows:
        show(["You've bought everything in the catalog!" if not soon else "Nothing else is listed in the catalog yet.",
              *([f"(More is listed once you: {soon[0]}.)"] if soon else [])])
        return
    from src.states.overworld.common import _say_then
    from src.states.systems.pick_list import PickListState

    def picked(key):
        if key:
            show(buy(story, key))

    ask = [f"It's the furniture catalog. You have ${getattr(story, 'money', 0):,}."]
    _say_then(state_, ask, lambda: game.change_state(PickListState(game, state_, "BUY FURNITURE?", rows, picked)))
