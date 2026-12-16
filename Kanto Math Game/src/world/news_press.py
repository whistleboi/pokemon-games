"""The Pokemon News Press in Solaceon Town (Pokemon Platinum, Sinnoh G6 12-14;
pret/pokeplatinum res/field/maps/solaceon_town_pokemon_news_press/scripts.s):
- The editor asks for a Pokemon you have seen (GetRandomSeenSpecies) and wants it the same day (SetNewsPressDeadline 1).
- Bring one in your party that day: 3 of one Poke Ball, one of twelve kinds at random, and a Heart Scale.
- One assignment a day; miss the day and it's lost.
Event {"world": "news_press"}. State: story_flags["news_press"] {"day", "want", "paid"}. Our lines are our own."""
import datetime
import random

BALLS = ["ULTRA_BALL", "GREAT_BALL", "POKE_BALL", "NET_BALL", "DIVE_BALL", "NEST_BALL", "REPEAT_BALL", "TIMER_BALL",
         "LUXURY_BALL", "DUSK_BALL", "HEAL_BALL", "QUICK_BALL"]


def _today():
    return datetime.date.today().toordinal()


def seen(game):
    data = game.data.data if getattr(game, "data", None) else {}
    have = {int(x) for x in data.get("seen_pokemon", [])}
    have |= {int(v.get("id", k)) for k, v in (data.get("pokedex") or {}).items() if isinstance(v, dict) and str(v.get("id", k)).isdigit()}
    return sorted(p for p in have if p > 0)


def _name(game, pid):
    try:
        return str(game.loader.fetch_specific(int(pid)).get("name") or pid).upper()
    except Exception:
        return str(pid)


def event(state_, ev, lines, show, rng=None):
    rng = rng or random
    game = state_.game
    story = game.story_manager
    st = story.story_flags.setdefault("news_press", {})
    today = _today()
    if st.get("paid") == today:
        show(["Editor: Great work today! Come back tomorrow for another assignment."])
        return
    if st.get("want") and st.get("day") != today:   # (Platinum's deadline: the day it was given)
        missed = _name(game, st["want"])
        st.clear()
        show([f"Editor: The deadline for that {missed} story has passed...", "Editor: Never mind. Here's a fresh assignment!"] + _assign(game, st, today, rng))
        return
    if not st.get("want"):
        show(list(lines or []) + ["Editor: You're a Trainer? Perfect. We need a picture for tomorrow's paper!"] + _assign(game, st, today, rng))
        return
    want = int(st["want"])
    if not any(p and not getattr(p, "is_egg", False) and int(getattr(p, "id", 0) or 0) == want for p in story.player_team):
        show([f"Editor: Still no {_name(game, want)}? Bring it here before the day is out!"])
        return
    ball = rng.choice(BALLS)
    story.add_item(ball, 3)
    story.add_item("HEART_SCALE", 1)
    st.update(want=None, paid=today)
    story.story_flags["news_press_done"] = True   # (the Journal's page: J14 12-15)
    from src.world import hms
    show([f"Editor: That's the {_name(game, want)}! Perfect for the front page!", "Editor: Here's your pay.",
          f"You received 3 {hms.item_name(ball)}s!", "You received a HEART SCALE!", "Editor: Help us again tomorrow!"])


def _assign(game, st, today, rng):
    pool = seen(game)
    if not pool:
        return ["Editor: Hmm, you haven't seen many Pokemon yet. Come back once you've explored a bit!"]
    want = rng.choice(pool)
    st.update(day=today, want=want)
    return [f"Editor: Bring me a {_name(game, want)} today. Show it to me in your party!"]
