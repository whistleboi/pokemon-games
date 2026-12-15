"""Hoenn's TV shows (Emerald; Hoenn G13e, 12-14): every TV in Hoenn's houses (Emerald's own, behaviour 0x86 in the game
file: dev/builders/town_maps/hoenn_canon.py TVS) shows one of Emerald's shows, a different one in each house and each
day - built from what you've done, as Emerald's are. While there's a mass outbreak (after the Hall of Fame,
swarms.SWARMS["HOENN"]) every TV breaks in with the news first, as Emerald's does.

The shows (Emerald's names; the words are our own): Pokemon Today (your lead Pokemon), The Name Rater Show (a
nickname of yours), Trainer Fan Club Special (your Badges), Bravo Trainer: Battle Frontier Profile (your best streak),
Dewford Trends (the word the Mauville Hipster taught you), The Bard's Hit Parade (the Bard's song, as you wrote it) and
The World of Masters (your Pokedex).

Event {"world": "hoenn_tv", "tv": "<area>:<room>"} (the TV's own name picks its show)."""
import datetime
import zlib


def _lead(story):
    return next((p for p in getattr(story, "player_team", None) or [] if p and not getattr(p, "is_egg", False)), None)


def _name(p):
    return str(getattr(p, "display_name", None) or getattr(p, "name", "") or "").strip()


def _species(p):
    return str(getattr(p, "name", "") or "").replace("-", " ").title()


def pokemon_today(story):
    p = _lead(story)
    if p is None:
        return None
    return ["POKEMON TODAY! Today's star is a Trainer's partner seen out and about in Hoenn...",
            f"{_name(p)} the {_species(p)}, Lv. {getattr(p, 'level', '?')}! What a fine-looking Pokemon!",
            "The bond between them was plain to see. That's all for POKEMON TODAY!"]


def name_rater(story):
    p = next((q for q in getattr(story, "player_team", None) or []
              if q and getattr(q, "nickname", None) and str(q.nickname).strip() and str(q.nickname) != getattr(q, "name", None)), None)
    if p is None:
        return None
    nick = str(p.nickname).strip()
    verdict = "short and snappy" if len(nick) <= 4 else "a grand, sweeping name" if len(nick) >= 9 else "a name with real character"
    return ["THE NAME RATER SHOW! Today we rate a nickname sent in by a viewer...",
            f"A {_species(p)} named {nick.upper()}! That's {verdict}!",
            f"Name Rater: I give {nick.upper()} top marks. Treasure that name!"]


def fan_club(story):
    n = sum(len(v) for v in (getattr(story, "badges", None) or {}).values())
    if n <= 0:
        return None
    return ["TRAINER FAN CLUB SPECIAL! The Lilycove Fan Club has news of a rising star...",
            f"A Trainer called {getattr(story, 'player_name', None) or 'YOU'} has won {n} Gym Badge{'s' if n != 1 else ''}!",
            "The members can't stop talking about it. Could they be the next Champion?"]


def frontier(story):
    best = max([int(v or 0) for k, v in story.story_flags.items()
                if str(k).startswith("frontier_") and str(k).endswith("_best")] or [0])
    if best <= 0:
        return None
    return ["BRAVO TRAINER: BATTLE FRONTIER PROFILE! Tonight, a challenger from the Battle Frontier...",
            f"Their best run: {best} win{'s' if best != 1 else ''} in a row! The Frontier Brains are watching!",
            "Will the streak go on? Tune in next time!"]


def dewford_trends(story):
    words = story.story_flags.get("mauville_hipster_words") or []
    if not words:
        return None
    w = str(words[-1]).upper()
    return ["DEWFORD TRENDS! What's the word on the street in Dewford Town?",
            f"Everyone's saying \"{w}\"! \"{w} POKEMON!\" \"{w} BATTLE!\" It's everywhere!",
            "Remember, you heard it here first!"]


def hit_parade(story):
    words = story.story_flags.get("mauville_bard_song")
    if not words:
        return None
    w = [str(x).title() for x in words]
    return ["THE BARD'S HIT PARADE! At number one this week, from Mauville City...",
            f"♪ {w[0]} {w[1]}, {w[2]} {w[3]}... {w[4]} {w[5]}! ♪",
            "Lyrics by a Trainer passing through! What a hit!"]


def masters(story):
    dex = getattr(story, "pokedex", None) or {}
    n = sum(1 for v in (dex.values() if isinstance(dex, dict) else []) if (v.get("caught") if isinstance(v, dict) else v))
    if n <= 0:
        return None
    return ["THE WORLD OF MASTERS! Tonight, a Trainer working on their Pokedex...",
            f"{n} kind{'s' if n != 1 else ''} of Pokemon caught so far! A true master in the making!",
            "Keep it up! There are still more out there!"]


SHOWS = [pokemon_today, name_rater, fan_club, frontier, dewford_trends, hit_parade, masters]
NOTHING = ["It's a TV. A cooking show is on... nothing special."]


def show_for(game, tv, day=None):
    """What this TV shows today: the outbreak news first, else this TV's show of the day (one with something to tell)."""
    from src.world import swarms
    story = game.story_manager
    news = swarms.news(game, "HOENN")
    if news:
        return ["BREAKING NEWS! " + news[0]] + list(news[1:])
    day = datetime.date.today().toordinal() if day is None else day
    ready = [lines for lines in (s(story) for s in SHOWS) if lines]
    if not ready:
        return NOTHING
    return ready[(day + zlib.crc32(str(tv).encode())) % len(ready)]


def event(state_, ev, lines, show):
    show(show_for(state_.game, ev.get("tv") or ""))
