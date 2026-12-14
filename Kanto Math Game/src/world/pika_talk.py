"""Talking to the rowdy Pikachu (Pokemon Yellow; Jordan 12-13, Kanto G7: "talk-to Pikachu, with mood").

In Yellow you turn round to Pikachu walking behind you and press A: it answers with a face and a cry that show how it
feels. Here: face Pikachu (or tap it) and press the action key, on a walked town or route. How it feels comes from its
friendship, as Yellow's does, and from how it is (asleep, poisoned, hurt), which comes first. Words are our own.

mood(mon) -> one of MOODS; lines(mon) -> what you see."""

MOODS = ("fainted", "asleep", "hurt", "status", "angry", "wary", "content", "happy", "adoring")

LINES = {
    "fainted": ["Pikachu is too worn out to answer... Better get it to a Pokemon Center."],
    "asleep": ["Pikachu: Zzz... pika... zzz...", "Pikachu is fast asleep."],
    "hurt": ["Pikachu: Pi... ka...", "Pikachu looks tired. It could do with a rest."],
    "status": ["Pikachu: Pika... chu...", "Pikachu doesn't look well. Something's bothering it."],
    "angry": ["Pikachu: Pika!", "Pikachu turned away with a huff. It doesn't want to talk to you."],
    "wary": ["Pikachu: ...Pika?", "Pikachu looks at you, then looks away. It isn't sure about you yet."],
    "content": ["Pikachu: Pika pika!", "Pikachu seems happy to be walking with you."],
    "happy": ["Pikachu: Pika-chu!", "Pikachu is beaming. It's really enjoying itself!"],
    "adoring": ["Pikachu: Pikaaa-chu!", "Pikachu leapt up and hugged you! It loves you!"],
}


def mood(mon):
    """How Pikachu feels now: its state first, then its friendship (0-255), in Yellow's bands."""
    if mon is None:
        return None
    if int(getattr(mon, "current_hp", 1) or 0) <= 0:
        return "fainted"
    st = str(getattr(mon, "status", "") or "").upper()
    if st.startswith("SL"):
        return "asleep"
    if st:
        return "status"
    try:
        if mon.current_hp * 4 <= mon.get_max_hp():
            return "hurt"
    except Exception:
        pass
    f = int(getattr(mon, "friendship", 0) or 0)
    if f < 50:
        return "angry"
    if f < 100:
        return "wary"
    if f < 200:
        return "content"
    if f < 250:
        return "happy"
    return "adoring"


def lines(mon):
    m = mood(mon)
    return list(LINES.get(m) or ["Pikachu: Pika?"])


def at(state, tile):
    """The rowdy Pikachu walking behind you, if it stands on tile (else None)."""
    from src.pokemon import rowdy
    mon = rowdy.in_party(state.game.story_manager)
    if mon is None or getattr(state, "partner", None) is None:
        return None
    try:
        if state.follower() is not mon:
            return None
    except Exception:
        return None
    return mon if tuple(state.partner) == tuple(tile) and tuple(state.partner) != tuple(_player(state)) else None


def _player(state):
    run = getattr(state, "run", None)
    return run.player if run is not None and hasattr(run, "player") else state.player
