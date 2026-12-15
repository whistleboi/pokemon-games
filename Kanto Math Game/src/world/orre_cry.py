"""XD's Cry Analyzer (Orre canon gaps G5b, Jordan's cards 12-13; Bulbapedia's "Cry Analyzer" page and the XD walkthrough).

Beluh's Lucky Egg errand, its second half: once the Voice Cases run out (Shroomish, xd_le_c5), Dr. Kaminko hands over his Cry
Analyzer (xd_le_analyzer) - Chobin has stuck more Pokemon Translators on Pokemon in Gateon and Phenac. Played to one of them,
the Analyzer asks a quiz about it; the right answer frees it (xd_cq_<n>). All eight freed, Kaminko has the last word on
Senilor's Wobbuffet (xd_le_kaminko_done). The eight Pokemon, places and answers are the page's; its questions aren't
given, so they're written to fit the answers. A wrong answer just buzzes: ask again.
    event(state, ev, lines, show): ev {"world": "orre_cry", "quiz": n}"""
ANALYZER = "xd_le_analyzer"

# n -> (the Pokemon, question, [choices], answer, what it says once freed)
QUIZZES = {
    1: ("Oddish", "Which item makes Oddish's evolution Gloom evolve into Bellossom?", ["Leaf Stone", "Sun Stone", "Moon Stone"],
        "Sun Stone", "Oddish: Oddi! Oddish!"),
    2: ("Magnemite", "What does Magnemite evolve into?", ["Electrode", "Magneton", "Voltorb"], "Magneton", "Magnemite: Bzzt! Magne-mite!"),
    3: ("Krabby", "What is this Krabby's name? (Its claw tag reads 'KRAB-I...')", ["Krabetty", "Krabilly", "Krabbo"], "Krabilly",
        "Krabilly: Krab! Krab!"),
    4: ("Krabby", "What is this Krabby's name? (Its claw tag reads '...ETTY')", ["Krabilly", "Krabetty", "Krabella"], "Krabetty",
        "Krabetty: Kraaab!"),
    5: ("Castform", "What kind of Pokemon is Castform?", ["Cloud Pokemon", "Weather Pokemon", "Sky Pokemon"], "Weather Pokemon",
        "Castform: Cast! Castform!"),
    6: ("Azumarill", "What does Azumarill evolve from?", ["Azurill", "Marill", "Wooper"], "Marill", "Azumarill: Azu-marill!"),
    7: ("Linoone", "Its owner brags it's the fastest in Phenac. What number is it?", ["No. 3", "No. 2", "No. 1"], "No. 1",
        "Linoone: Linoo! Linoone!"),
    8: ("Seedot", "What is the name of this Pokemon?", ["Nuzleaf", "Seedot", "Lotad"], "Seedot", "Seedot: Seedot! Dot!"),
}
FLAGS = [f"xd_cq_{n}" for n in QUIZZES]


def freed(story, n):
    return bool(story.story_flags.get(f"xd_cq_{n}"))


def all_freed(story):
    return all(story.story_flags.get(f) for f in FLAGS)


def answer(story, n, choice):
    """A pick at quiz n: True (and it's freed) when right."""
    if choice != QUIZZES[n][3]:
        return False
    story.story_flags[f"xd_cq_{n}"] = True
    return True


def event(state, ev, lines, show):
    game = state.game
    story = game.story_manager
    from src.states.overworld.common import _say_then
    n = int(ev["quiz"])
    name, q, choices, right, said = QUIZZES[n]
    if freed(story, n):
        _say_then(state, [said], lambda: None)
        return
    if not story.story_flags.get(ANALYZER):
        _say_then(state, [f"{name} doesn't make a sound. A small machine is stuck to it."], lambda: None)
        return
    from src.states.systems.pick_list import PickListState

    def done(choice):
        if answer(story, n, choice):
            out = ["Ding-ding! The Cry Analyzer flashes: correct!",
                   f"The Pokemon Translator on {name} clicks off and drops away.", said]
            if all_freed(story):
                out.append("That's every translator Chobin handed out. Dr. Kaminko will want to hear about this.")
        else:
            out = ["Bzzzt! The Cry Analyzer buzzes: wrong answer. The translator stays put. Try again!"]
        _say_then(state, out, lambda: None)

    def ask():
        game.change_state(PickListState(game, state, "CRY ANALYZER", [(c.upper(), c) for c in choices], done))
    _say_then(state, list(lines) + [f"You point the Cry Analyzer at {name}. It beeps, then asks:", q], ask)
