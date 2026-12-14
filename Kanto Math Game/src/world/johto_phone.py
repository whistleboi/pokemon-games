"""Johto's phone friends on their own days, as HeartGold / SoulSilver (Johto gaps 12-14; the game's schedule, from Bulbapedia's
Pokegear page, which reads it from the game):
- Each trainer in the phone has a day and a time of day: they ring about a rematch only on their day, and when you call them
  they say whether now is their time ("Call me on Monday afternoon!").
- The trainers who give things ring once a week on their day ("I've got a Leaf Stone for you!"), and hand it over the next
  time you come to their route. Their rematch wins give nothing more (the gift is the call's); the rematch gifts that are a
  rematch's (Joey's HP Up, Vance's Carbos...) stay as they are (src/world/phone.py rematch_info).
src/world/phone.py asks: ring() -> ring(); rematch_info() -> gives_by_call(); book() -> book_line()."""
import datetime
import random

DAYS = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]
DAY_NAMES = {"mon": "Monday", "tue": "Tuesday", "wed": "Wednesday", "thu": "Thursday", "fri": "Friday", "sat": "Saturday",
             "sun": "Sunday"}
TIME_NAMES = {"morning": "morning", "day": "afternoon", "night": "night"}

# (trainer: (day, time)) - SoulSilver's rematch schedule. Beverly and Derek take no rematch calls: any day (None).
SCHEDULE = {
    "Youngster Joey": ("mon", "day"), "Bug Catcher Wade": ("tue", "night"), "Picnicker Liz": ("thu", "day"),
    "Fisherman Ralph": ("wed", "morning"), "Hiker Anthony": ("fri", "night"), "Picnicker Gina": ("sun", "day"),
    "Camper Todd": ("sat", "morning"), "Bug Catcher Arnie": ("tue", "morning"), "School Kid Jack": ("mon", "morning"),
    "School Kid Alan": ("wed", "day"), "Lass Dana": ("thu", "night"), "School Kid Chad": ("fri", "morning"),
    "Sailor Huey": ("wed", "night"), "Fisherman Tully": ("sun", "day"), "Picnicker Tiffany": ("tue", "day"),
    "Pokemaniac Brent": ("mon", "morning"), "Bird Keeper Vance": ("wed", "night"), "Fisherman Wilton": ("thu", "morning"),
    "Blackbelt Kenji": ("sat", "day"), "Hiker Parry": ("fri", "day"), "Picnicker Erin": ("sat", "night"),
    "Ace Trainer Jamie": ("fri", "day"), "Ace Trainer Gaven": ("thu", "morning"), "Ace Trainer Reena": ("sun", "morning"),
    "Bird Keeper Jose": ("sat", "night"), "Pokefan Beverly": (None, None), "Pokefan Derek": (None, None),
    # (12-14: the last four, Bulbapedia's Pokegear page)
    "Youngster Ian": ("sat", "morning"), "Firebreather Walt": ("mon", "day"), "Lass Krise": ("sun", "morning"),
    "Gentleman Alfred": ("tue", "day")}

# (trainer: what they ring to give - one, picked each time)
GIFTS = {"Bug Catcher Wade": ["ORAN_BERRY", "PECHA_BERRY", "SITRUS_BERRY"], "Picnicker Gina": ["LEAF_STONE"],
         "School Kid Alan": ["FIRE_STONE"], "Lass Dana": ["THUNDER_STONE"], "Fisherman Tully": ["WATER_STONE"],
         "Picnicker Tiffany": ["POKE_DOLL"], "Pokefan Beverly": ["NUGGET"], "Pokefan Derek": ["NUGGET"],
         "Bird Keeper Jose": ["STAR_PIECE"], "Fisherman Wilton": ["balls", "GREAT_BALL", "ULTRA_BALL"]}

_NOW = None   # (checks set a datetime here to stand on a given day and hour)


def now():
    return _NOW or datetime.datetime.now()


def time_of_day(t=None):
    """SoulSilver's three times: morning 4:00-9:59, day 10:00-19:59, night the rest."""
    h = (t or now()).hour
    return "morning" if 4 <= h < 10 else "day" if 10 <= h < 20 else "night"


def today():
    return DAYS[now().weekday()]


def their_day(name):
    """Is today this trainer's day (or are they someone with no day)? Trainers not in the schedule: always."""
    day = SCHEDULE.get(name, (None, None))[0]
    return day is None or day == today()


def their_time(name):
    day, tm = SCHEDULE.get(name, (None, None))
    return day is None or (day == today() and tm == time_of_day())


def when(name):
    day, tm = SCHEDULE.get(name, (None, None))
    return f"{DAY_NAMES[day]} {TIME_NAMES[tm]}" if day else ""


def gives_by_call(name):
    return name in GIFTS


def _label(item):
    return "some Poke Balls" if item == "balls" else item.replace("_", " ").title()


def ring(game, area_key, contacts, data):
    """Arriving somewhere: a gift waiting for you here is handed over; else a gift-giver whose day it is rings (once a week).
    Lines, or []."""
    story = game.story_manager
    flags = story.story_flags
    week = "%d-%02d" % now().isocalendar()[:2]
    for k in list(contacts):
        area, name = k.split("|", 1)
        held = flags.get(f"phone_gift_waiting_{k}")
        if held and area == area_key:
            flags.pop(f"phone_gift_waiting_{k}", None)
            if held == "balls":
                story.balls_left = getattr(story, "balls_left", 0) + 3
            else:
                story.add_item(held, 1)
            who = name.split(" ")[-1]
            return [f"{who}: There you are! This is what I called about.", f"{getattr(game, 'player_name', 'You')} received "
                    f"{'3 Poke Balls' if held == 'balls' else _label(held)}!"]
    for k in list(contacts):
        area, name = k.split("|", 1)
        if name not in GIFTS or flags.get(f"phone_gift_waiting_{k}") or flags.get(f"phone_giftcall_{k}") == week:
            continue
        if not their_day(name) or area == area_key:
            continue
        item = random.choice(GIFTS[name])
        flags[f"phone_giftcall_{k}"] = week
        flags[f"phone_gift_waiting_{k}"] = item
        who = name.split(" ")[-1]
        where = (data.get(area) or {}).get("route_name") or area.replace("_", " ").title()
        return ["Ring, ring! Your phone is ringing!", f"{who}: Hi, it's {who}! I've got {'' if item == 'balls' else 'a '}"
                f"{_label(item)} for you!", f"{who}: Come and get it on {where}. I'll be waiting!"]
    return []


def book_line(name, where, ready):
    """What a phone trainer says when you call (the PHONE screen)."""
    who = name.split(" ")[-1]
    if name not in SCHEDULE:
        return None
    if SCHEDULE[name][0] is None:
        return f"{who}: Hi! I'm on {where}. Come and see me some time!"
    if ready and their_time(name):
        return f"{who}: A rematch? You bet! I'm on {where}. Come and battle me!"
    if ready:
        return f"{who}: I'm busy right now... Call me on {when(name)} and we'll battle on {where}!"
    return f"{who}: I'm still training on {where}. Call me on {when(name)} and we'll see!"
