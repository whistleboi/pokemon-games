"""The BB League's Elite Trials (The Indigo Disk, D3-F, paldea-2 12-10; IGN's four "Biome Elite Four" pages, our words).
Each of the Elite Four waits at their biome's plaza; the desk there takes 50 BP to start their trial (Drayton's is free:
he pays it himself), and once it's passed you can battle them - doubles, the file's teams (paldea.py "D3 part F").
A region hook:
    {"world": "blueberry_trials", "pay": "crispin" | "amarys" | "lacey" | "drayton"}   the trial desk
    {"world": "blueberry_trials", "rings": true}     Amarys's: the Canyon's flying course (src/states/blueberry_rings.py)
    {"world": "blueberry_trials", "quiz": true}      Lacey's: her five questions; a wrong answer, and the student who set
                                                     that question battles you (fairychallenge_01-05), then ask again
    {"world": "blueberry_trials", "trivia": true}    Crispin's trial: the student's riddle ("mayonnaise", once you have it)
Crispin's trial is people's trades and battles on the map (flags pd_bb_cr_*); Drayton's, three students who battle only
a party caught in the Terarium (condition "world:blueberry_trials:terarium_party").
Conditions ("world:blueberry_trials:<arg>"): "terarium_party", "sandwich" (every spicy ingredient), "e4" (all four beaten)."""
TRIAL_BP = 50
WHO = {"crispin": "Crispin", "amarys": "Amarys", "lacey": "Lacey", "drayton": "Drayton"}
TERARIUM = {"TERARIUM_CENTRAL_PLAZA", "SAVANNA_BIOME", "COASTAL_BIOME", "CANYON_BIOME", "POLAR_BIOME",
            "CHARGESTONE_CAVERN", "TORCHLIT_LABYRINTH"}
SANDWICH = ("pd_bb_cr_jal1", "pd_bb_cr_jal2", "pd_bb_cr_onion", "pd_bb_cr_chorizo", "pd_bb_cr_mustard", "pd_bb_cr_mayo",
            "pd_bb_cr_chili")
QUIZ = [   # (question, choices, the right one) - Lacey's five, in Scarlet's order
    ("Question 1! Where does Pikachu store its electricity?", ["Its tail", "Its cheeks", "Its ears"], "Its cheeks"),
    ("Question 2! Venonat's body has a radar of sorts. Which part?", ["Its antennae", "Its eyes", "Its fangs"], "Its eyes"),
    ("Question 3! Three Sinistea in three cups. Spin them... One cup has a maker's mark on the bottom - the Antique Form. Which?",
     ["The left cup (plain)", "The middle cup (marked)", "The right cup (plain)"], "The middle cup (marked)"),
    ("Question 4! A pink Minior goes under the left shell. Left and middle swap, then middle and right swap. Where is it?",
     ["Left", "Middle", "Right"], "Middle"),
    ("Question 5! Where on my Granbull do I like to nap?", ["Its head", "Its back", "Its tummy"], "Its tummy"),
]
E4_FLAGS = ("pd_bb_e4_crispin", "pd_bb_e4_amarys", "pd_bb_e4_lacey", "pd_bb_e4_drayton")


def trial_flag(k):
    return "pd_bb_%s_on" % k


def condition(story, arg):
    f = story.story_flags
    if arg == "terarium_party":
        team = [p for p in story.player_team if p and not getattr(p, "is_egg", False)]
        return bool(team) and all(getattr(p, "caught_area", None) in TERARIUM for p in team)
    if arg == "sandwich":
        return all(f.get(k) for k in SANDWICH)
    if arg == "e4":
        return all(f.get(k) for k in E4_FLAGS)
    return False


def event(state, ev, lines, show):
    if ev.get("pay"):
        return _pay(state, ev, lines, show)
    if ev.get("rings"):
        return _rings(state, ev, lines, show)
    if ev.get("quiz"):
        return _quiz(state, ev, show)
    if ev.get("trivia"):
        return _trivia(state, ev, show)
    show(lines or ["..."])
    return True


def _pay(state, ev, lines, show):
    from src.world import battle_points as bpl
    story = state.game.story_manager
    k = ev["pay"]
    if story.story_flags.get(trial_flag(k)):
        return show(["Desk: %s's Elite Trial is under way. Good luck!" % WHO[k]])
    if k == "drayton":
        story.story_flags[trial_flag(k)] = True
        return show(["Desk: That's 50 BP for Drayton's Elite Trial, please.",
                     "Drayton: Nah, put it on my account. Don't sweat it, Champ-to-be.",
                     "Desk: ...Very well. Drayton's Elite Trial begins!"])
    if bpl.bp(story) < TRIAL_BP:
        return show(["Desk: %s's Elite Trial costs %d BP. You have %d. Blueberry Quests earn BP!" % (WHO[k], TRIAL_BP, bpl.bp(story))])
    bpl.add_bp(story, -TRIAL_BP)
    story.story_flags[trial_flag(k)] = True
    show(["Desk: That's %d BP, thank you. %s's Elite Trial begins!" % (TRIAL_BP, WHO[k]),
          "(You have %d BP left.)" % bpl.bp(story)] + list(ev.get("after") or []))
    return True


def _rings(state, ev, lines, show):
    from src.states.blueberry_rings import RingFlightState
    from src.states.overworld.common import _say_then
    game = state.game
    story = game.story_manager

    def fly():
        def done(won):
            game.change_state(state)
            if won:
                story.story_flags["pd_bb_amarys_trial"] = True
                show(["Amarys: ...You made it. Fine. I'll battle you."])
            else:
                show(["Amarys: Out of time. Talk to me when you want to fly it again."])
        game.change_state(RingFlightState(game, done))
    _say_then(state, list(lines or []), fly)
    return True


def _quiz(state, ev, show):
    from src.states.systems.pick_list import PickListState
    from src.states.overworld.common import _start_event_battle
    game = state.game
    story = game.story_manager
    n = next((i for i in range(len(QUIZ)) if not story.story_flags.get("pd_bb_lq%d" % (i + 1))), None)
    if n is None:
        story.story_flags["pd_bb_lacey_trial"] = True
        return show(["Lacey: Full marks! You've passed my Elite Trial. Now let's battle!"])
    q, choices, right = QUIZ[n]

    def chose(v):
        game.change_state(state)
        if v is None:
            return show(["Lacey: Take your time. Come back when you're ready!"])
        if v == right:
            story.story_flags["pd_bb_lq%d" % (n + 1)] = True
            if n + 1 >= len(QUIZ):
                story.story_flags["pd_bb_lacey_trial"] = True
                return show(["Lacey: Correct! That's five out of five - full marks! Now, let's battle!"])
            return _quiz(state, ev, show)
        b = (ev.get("students") or [])[n] if n < len(ev.get("students") or []) else None
        if not b:
            return show(["Lacey: Wrong! Try that one again."])
        from src.states.overworld.common import _say_then
        _say_then(state, ["Lacey: Wrong! The student who set that question gets to battle you. Then try again!"],
                  lambda: game.change_state(_start_event_battle(game, story.current_area_key, dict(b), None)))
    from src.states.overworld.common import _say_then
    _say_then(state, ["Lacey: " + q], lambda: game.change_state(PickListState(game, state, "LACEY'S QUIZ - QUESTION %d" % (n + 1),
                                                                             [(c, c) for c in choices], chose)))
    return True


def _trivia(state, ev, show):
    from src.states.systems.pick_list import PickListState
    game = state.game
    story = game.story_manager
    if story.story_flags.get("pd_bb_cr_eov"):
        return show(["Student: Enjoy those eggs, oil and vinegar!"])
    rows = [("Ketchup", "ketchup"), ("Mayonnaise", "mayo"), ("Mustard", "mustard")]

    def chose(v):
        game.change_state(state)
        if v == "mayo" and story.story_flags.get("pd_bb_cr_mayo"):
            story.story_flags["pd_bb_cr_eov"] = True
            return show(["Student: Mayonnaise - right! It's made of eggs, oil and vinegar. Have some!",
                         "(You got eggs, olive oil and vinegar.)"])
        if v == "mayo":
            return show(["Student: Right answer... but you need some to show me! Carmela's got a jar."])
        show(["Student: Nope! Think about what's made of eggs, oil and vinegar..."])
    game.change_state(PickListState(game, state, "WHAT AM I? EGGS, OIL AND VINEGAR...", rows, chose))
    return True
