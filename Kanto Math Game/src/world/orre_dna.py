"""The Shadow Pokemon Lab's DNA lock (Colosseum; Orre canon gaps G5, Jordan's cards 12-13: "you enter three Pokemon").

Colosseum's three DNA Samples come from three of nine Pokemon, different in every save: Bayleef, Croconaw, Entei,
Mightyena, Misdreavus, Quilava, Raikou, Sudowoodo, Suicune (Bulbapedia's walkthrough). The DNA Analyzer by Ein's door
reads the samples you carry and names them; then the lock asks for the three, one at a time, from the nine. Right:
the flag LOCK opens the door (the floor's "barred" entry waits on it - orre_story._g5). Wrong: try again.

The save's three are drawn once, when the analyzer first reads them (story_flags[SET])."""
import random

NINE = ["BAYLEEF", "CROCONAW", "ENTEI", "MIGHTYENA", "MISDREAVUS", "QUILAVA", "RAIKOU", "SUDOWOODO", "SUICUNE"]
SAMPLES = ("orre_dna_1", "orre_dna_2", "orre_dna_3")
SET = "orre_dna_set"
READ = "orre_dna_read"
LOCK = "orre_dna_lock"


def answer(story):
    """This save's three (drawn once)."""
    have = story.story_flags.get(SET)
    if not (isinstance(have, list) and len(have) == 3):
        have = random.sample(NINE, 3)
        story.story_flags[SET] = have
    return list(have)


def check_entry(story, picked):
    return list(picked) == answer(story)


def event(state, ev, lines, show):
    game = state.game
    story = game.story_manager
    flags = story.story_flags
    if flags.get(LOCK):
        show(["The lock's light is green. The way to Ein's room is open."])
        return
    if not all(flags.get(f) for f in SAMPLES):
        n = sum(1 for f in SAMPLES if flags.get(f))
        show(["DNA ANALYZER: insert DNA samples to identify them.",
              f"(You have {n} of the 3 samples. The lock beside it asks for three Pokemon.)"])
        return
    from src.states.overworld.common import _say_then
    from src.states.systems.pick_list import PickListState
    three = answer(story)
    said = []
    if not flags.get(READ):
        flags[READ] = True
        said = ["You put the three samples into the DNA Analyzer..."] + [
            f"Sample {i + 1}: {name.title()}'s DNA sample!" for i, name in enumerate(three)]
    said += ["The lock beside the door asks for a password: three Pokemon, in order."]
    picked = []

    def ask():
        rows = [(n.title(), n) for n in NINE]
        game.change_state(PickListState(game, state, f"POKEMON {len(picked) + 1} OF 3", rows, chose))

    def chose(name):
        if name is None:
            show(["You stepped away from the lock."])
            return
        picked.append(name)
        if len(picked) < 3:
            ask()
            return
        if check_entry(story, picked):
            flags[LOCK] = True
            show(["Beep! Password accepted.", "The door to Ein's room slides open!"])
        else:
            show(["Bzzt! Wrong password.", "The samples read: " + ", ".join(n.title() for n in three) + "."])
    _say_then(state, said, ask)
