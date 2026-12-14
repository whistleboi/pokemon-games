"""XD's lost Bonsly (Orre canon gaps G5b, Jordan's cards 12-13; Bulbapedia's S.S. Libra, Poke Spot and Bonsly Card pages).

S.S. Libra: Bonsly hides past the crates. It runs if you come at it too fast, so you creep up; one step away your P*DA goes
off (Acri's e-mail) and the ringtone scares it off the ship. It leaves Leftovers behind (xd_bonsly_fled).
After that it comes to a stocked Poke Spot now and then (src/world/poke_snacks.py, 30%) instead of a wild Pokemon. At the
snack tray you creep up again; reach it and it comes with you (xd_bonsly_found) - never yours: the girl at ONBS takes it home
and gives you the Bonsly Card (Battle Bingo's Special card). The page gives no speed or distance: here it starts FAR steps
off; each turn it is either peeking at you or has its back turned (shown before you pick). TIPTOE: one step, always safe.
STEP: two steps, safe only while its back is turned - if it's peeking, it bolts (at a Poke Spot: gone until the next visit).
    step(dist, choice, peeking) -> (new distance, fled)
    event(state, ev, lines, show): ev {"world": "orre_bonsly", "libra": true} (the ship)
    approach(state, done(found)) - the Poke Spot's"""
import random

FAR = 5
PEEK = 0.4
FLED, FOUND = "xd_bonsly_fled", "xd_bonsly_found"


def step(dist, choice, peeking):
    if choice == "step":
        return (dist, True) if peeking else (max(0, dist - 2), False)
    return max(0, dist - 1), False


def _creep(state, dist, stop_at, done, rng):
    from src.states.systems.pick_list import PickListState
    from src.states.overworld.common import _say_then
    game = state.game
    if dist <= stop_at:
        done(True)
        return
    peeking = rng.random() < PEEK
    look = "It's peeking at you!" if peeking else "It has its back to you."

    def picked(choice):
        if choice == "leave":
            _say_then(state, ["You back away quietly."], lambda: done(False))
            return
        nd, fled = step(dist, choice, peeking)
        if fled:
            _say_then(state, ["Bonsly sees you coming! It squeaks and dashes off."], lambda: done(False))
            return
        _creep(state, nd, stop_at, done, rng)

    rows = [("TIPTOE (1 step)", "tiptoe"), ("STEP (2 steps)", "step"), ("BACK OFF", "leave")]
    _say_then(state, [f"Bonsly is {dist} step{'s' if dist != 1 else ''} away. {look}"],
              lambda: game.change_state(PickListState(game, state, "SLOWLY NOW...", rows, picked)))


def approach(state, done, rng=None):
    _creep(state, FAR, 0, done, rng or random)


def event(state, ev, lines, show):
    game = state.game
    story = game.story_manager
    from src.states.overworld.common import _say_then
    if story.story_flags.get(FLED):
        _say_then(state, ["Only a few crumbs where Bonsly was hiding."], lambda: None)
        return

    def near(ok):
        if not ok:
            _say_then(state, ["Bonsly ducks back behind the crates. Try again - slowly."], lambda: None)
            return
        story.story_flags[FLED] = True
        story.add_item("LEFTOVERS", 1)
        _say_then(state, ["One more step... BEEP-BEEP-BEEP! Your P*DA goes off: an e-mail from Acri.",
                          "The ringtone scares Bonsly! It leaps clean over the rail and scurries off across the sand.",
                          "It dropped something where it was hiding.",
                          f"{getattr(game, 'player_name', 'You')} found LEFTOVERS!",
                          "Worker: Gone, eh? Little ones like that go where lots of Pokemon gather. Try a Poke Spot."],
                  lambda: None)

    _say_then(state, list(lines) + ["Something small is hiding behind the crates... a Bonsly! It must be the girl's lost Pokemon.",
                                    "It looks skittish. Come at it too fast and it'll run."],
              lambda: _creep(state, FAR, 1, near, random))
