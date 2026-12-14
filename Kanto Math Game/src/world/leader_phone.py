"""Kanto's Gym Leaders in your phone (HGSS; Jordan 12-13, Kanto G6: "Phone numbers for the Leaders").

After the title, with a phone (the Pokegear) and their badge, each Leader is met where HeartGold/SoulSilver has them, away
from their Gym, and gives you their number, with the day and time to call:
  Brock     Diglett's Cave (Route 2 end)       Saturday night
  Misty     Route 25, the cape (her date)      Wednesday morning
  Lt. Surge Route 10, by the Power Plant       Friday morning (only with a Pikachu in your party, as in HGSS)
  Erika     Celadon City, by her Gym           Sunday morning
  Koga      Route 22's League gate             Monday, around noon (HGSS: Janine, on her way to her father)
  Sabrina   Olivine Port, by the S.S. Aqua     Sunday, around noon (SoulSilver's spot, on the dock outside the ship: Johto's
                                               map, placed by the Johto lane, 3f4f46ddf)
  Blaine    Cinnabar Island, by his Gym        Tuesday evening
  your rival  Daisy, at home in Pallet Town    Sunday night (HGSS: Blue's number, from his sister)
Their rematches stay where they were (their Gyms, the League); the phone book shows when they like a call, and on their
day they ring you once. Words are our own. Their spots ask for Kanto's title and their badge, wherever
the map is: Sabrina's dock is Johto's (a phone there is the Pokegear too).

Map people: {"action": "EVENT", "condition": "world:leader_phone:can:BROCK", "event": {"world": "leader_phone",
"who": "BROCK", "lines": [...]}}. Saved: story_flags["kanto_phone_<WHO>"], and "kanto_phone_rang_<WHO>_<date>"."""
import datetime

WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

# who: (name, badge, weekday (Mon 0), time of day, where their battle is, their words when they give the number)
LEADERS = {
    "BROCK": ("Brock", "BOULDER", 5, "night", "Pewter Gym",
              ["Brock: Caves are calming, aren't they? All this rock around you...",
               "Brock: Say, how about we swap numbers? Call me any Saturday night and we'll battle!"]),
    "MISTY": ("Misty", "CASCADE", 2, "morning", "Cerulean Gym",
              ["Misty: I love the sunset here... It always cheers me up.",
               "Misty: Hey, why don't we swap numbers? Call me on a Wednesday morning if you want another battle!"]),
    "SURGE": ("Lt. Surge", "THUNDER", 4, "morning", "Vermilion Gym",
              ["Lt. Surge: Whoa! Is that a Pikachu? That's my favourite Pokemon, kid!",
               "Lt. Surge: Here's my number. Ring me on a Friday morning and we'll have a shocking battle!"]),
    "ERIKA": ("Erika", "RAINBOW", 6, "morning", "Celadon Gym",
              ["Erika: Oh, hello. I was just enjoying the flowers by the Gym.",
               "Erika: Would you like my number? I'm usually free on Sunday mornings."]),
    "KOGA": ("Koga", "SOUL", 0, "day", "Fuchsia Gym",
             ["Koga: Fwahaha! You walk the road to the League as if you own it.",
              "Koga: Take my number. On Mondays around noon, I will make time to test you again."]),
    "SABRINA": ("Sabrina", "MARSH", 6, "day", "Saffron Gym",
                ["Sabrina: I had a feeling I'd find you out here, by the sea...",
                 "Sabrina: Here is my number. Call me on a Sunday, around noon. I already know you will."]),
    "BLAINE": ("Blaine", "VOLCANO", 1, "evening", "Cinnabar Gym",
               ["Blaine: Hah! My Gym's flames burn as hot as ever, and so do I!",
                "Blaine: Let's swap numbers! Tuesday evenings are best for a fiery battle!"]),
    "RIVAL": ("{rival_name}", None, 6, "night", "the Pokemon League",
              ["Daisy: My little brother's always out training these days.",
               "Daisy: Would you like his number? He says he's free on Sunday nights... Hee hee!"]),
}
WHEN = {"morning": "morning", "day": "around noon", "evening": "evening", "night": "night"}


def _flag(who):
    return f"kanto_phone_{who}"


def registered(story, who):
    return bool(story.story_flags.get(_flag(who)))


def _has_phone(story):
    from src.world import phone
    return phone.has_phone(story)


def can(story, who):
    """They'd give you their number now: Kanto's Champion, their badge, a phone, not in it yet (Surge: a Pikachu with you)."""
    spec = LEADERS.get(str(who).upper())
    if spec is None or registered(story, who) or not story.is_region_champion("KANTO") or not _has_phone(story):
        return False
    if spec[1] and not story.has_badge(spec[1]):
        return False
    if who == "SURGE" and not any(getattr(p, "id", None) == 25 for p in story.player_team or []):
        return False
    return True


def condition(story, arg):
    what, _, who = str(arg).partition(":")
    if what == "can":
        return can(story, who.upper())
    if what == "has":
        return registered(story, who.upper())
    return False


def event(state, ev, lines, show):
    """Their words, and their number if they'd give it now (else the event's own lines)."""
    story = state.game.story_manager
    who = str(ev.get("who", "")).upper()
    own = list(lines or ev.get("lines") or [])
    if not can(story, who):
        if own:   # (nothing to say: a scene's closing event - Misty's date - just carries on)
            show(own)
        return
    name, _b, day, time, _w, words = LEADERS[who]
    story.story_flags[_flag(who)] = True
    out = (own if who == "RIVAL" else []) + list(words) + [f"{name} was registered in the phone!"]
    show([_fill(state.game, s) for s in out])


def _fill(game, s):
    try:
        from src.states.overworld.common import _resolve_lines
        return _resolve_lines(game, [s])[0]
    except Exception:
        return s


def _now():
    return datetime.datetime.now()


def _time_of(hour):
    from src.world import game_clock   # (morning, day, evening, night: the game's parts of the day)
    t = game_clock.four(hour)
    return "day" if t == "night" and game_clock.part(hour) == "late_night" else t   # (12-14: 0:00-3:59 has always read as
    # "day" here - kept so nothing changes in the fold-in; likely a slip, the games' night runs to 4:00: the hub was told)


def their_time(who, now=None):
    """Is it their day and time now?"""
    now = now or _now()
    spec = LEADERS[who]
    t = _time_of(now.hour)
    return now.weekday() == spec[2] and (t == spec[3] or (spec[3] == "night" and t == "evening"))


def book(game):
    """[(name, where, line)] for the phone screen: the Leaders in your phone."""
    story = game.story_manager
    out = []
    for who, (name, _b, day, time, where, _w) in LEADERS.items():
        if not registered(story, who):
            continue
        nm = _fill(game, name)
        line = (f"{nm}: It's our time! Come to {where} for our battle!" if their_time(who)
                else f"{nm}: Call me on {WEEKDAYS[day]} {WHEN[time]}. I'll be waiting at {where}!")
        out.append((nm, where, line))
    return out


def ring(game):
    """On a Leader's day and time, they ring you once that day. Lines, or []."""
    story = game.story_manager
    today = _now().date().isoformat()
    for who, (name, _b, day, time, where, _w) in LEADERS.items():
        f = f"kanto_phone_rang_{who}_{today}"
        if registered(story, who) and their_time(who) and not story.story_flags.get(f):
            story.story_flags[f] = True
            nm = _fill(game, name)
            return ["Ring, ring! Your phone is ringing!", f"{nm}: Hey, it's {nm}! It's {WEEKDAYS[day]} {WHEN[time]}...",
                    f"{nm}: You know what that means. I'm ready for our battle at {where}!"]
    return []
