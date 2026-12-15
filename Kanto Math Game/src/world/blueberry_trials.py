"""The BB League's Elite Trials (The Indigo Disk, D3-F, paldea-2 12-10; IGN's four "Biome Elite Four" pages, our words).
Each of the Elite Four waits at their biome's plaza; the desk there takes 50 BP to start their trial (Drayton's is free:
he pays it himself), and once it's passed you can battle them - doubles, the file's teams (paldea.py "D3 part F").
A region hook:
    {"world": "blueberry_trials", "pay": "crispin" | "amarys" | "lacey" | "drayton"}   the trial desk
    {"world": "blueberry_trials", "rings": true}     Amarys's: the Canyon's flying course (src/states/blueberry_rings.py)
    {"world": "blueberry_trials", "party": true}     Drayton's: your party isn't all from the Terarium - who isn't, and an
                                                     offer to swap in those of your PC's that are (Scarlet picks your six)
    {"world": "blueberry_trials", "quiz": true}      Lacey's: her five questions (shown: src/states/lacey_quiz.py); a wrong answer, and the student who set
                                                     that question battles you (fairychallenge_01-05), then ask again
    {"world": "blueberry_trials", "trivia": true}    Crispin's trial: the student's riddle ("mayonnaise", once you have it)
Crispin's trial is people's trades and battles on the map (flags pd_bb_cr_*); Drayton's, three students who battle only
a party caught in the Terarium (condition "world:blueberry_trials:terarium_party"; one caught before the game noted where,
12-02, counts if its kind lives there).
Conditions ("world:blueberry_trials:<arg>"): "terarium_party", "sandwich" (every spicy ingredient), "e4" (all four beaten)."""
TRIAL_BP = 50
WHO = {"crispin": "Crispin", "amarys": "Amarys", "lacey": "Lacey", "drayton": "Drayton"}
TERARIUM = {"TERARIUM_CENTRAL_PLAZA", "SAVANNA_BIOME", "COASTAL_BIOME", "CANYON_BIOME", "POLAR_BIOME",
            "CHARGESTONE_CAVERN", "TORCHLIT_LABYRINTH"}
SANDWICH = ("pd_bb_cr_jal1", "pd_bb_cr_jal2", "pd_bb_cr_onion", "pd_bb_cr_chorizo", "pd_bb_cr_mustard", "pd_bb_cr_mayo",
            "pd_bb_cr_chili")
QUIZ = [   # (question, what's shown: src/states/lacey_quiz.py, choices, the right one) - Lacey's five, in Scarlet's order
    ("Where does Pikachu store its electricity?", {"mon": 25}, ["Its tail", "Its cheeks", "Its ears"], "Its cheeks"),
    ("Venonat's body has a radar of sorts. Which part is it?", {"mon": 48}, ["Its antennae", "Its eyes", "Its fangs"], "Its eyes"),
    ("One of these Sinistea has a maker's mark under its cup: the Antique Form. Where does it end up?", {"shuffle": "cups"}, [], None),
    ("A pink Minior goes under a shell, and the shells get shuffled. Where is it?", {"shuffle": "shells", "form": "altform/774.png"}, [], None),
    ("Where on my Granbull do I like to nap?", {"mon": 210}, ["Its head", "Its back", "Its tummy"], "Its tummy"),
]
E4_FLAGS = ("pd_bb_e4_crispin", "pd_bb_e4_amarys", "pd_bb_e4_lacey", "pd_bb_e4_drayton")


def trial_flag(k):
    return "pd_bb_%s_on" % k


def condition(story, arg):
    f = story.story_flags
    if arg == "terarium_party":
        team = [p for p in story.player_team if p and not getattr(p, "is_egg", False)]
        return bool(team) and all(from_terarium(story, p) for p in team)
    if arg == "sandwich":
        return all(f.get(k) for k in SANDWICH)
    if arg == "e4":
        return all(f.get(k) for k in E4_FLAGS)
    return False


_lives = {}


def from_terarium(story, p):
    """Caught in the Terarium: by its catch place; with none noted, if its kind lives in one of the biomes."""
    area = getattr(p, "caught_area", None)
    if area is not None:
        return area in TERARIUM
    if not _lives:
        data = getattr(getattr(story.game, "loader", None), "area_data", None) or {}
        for k, pool in data.items():
            if k.endswith("_PERCENTAGES") and isinstance(pool, dict) and k.startswith(tuple(a for a in TERARIUM if "PLAZA" not in a) + ("TERARIUM",)):
                _lives.update((str(s).split(":")[0].split("-")[0], True) for s in pool)
    return str(int(p.id)) in _lives


def _party(state, ev, lines, show):
    """Who in your party isn't from the Terarium; the PC's own that are can be swapped in."""
    from src.states.overworld.common import _say_then
    from src.states.systems.pick_list import PickListState
    game = state.game
    story = game.story_manager
    team = story.player_team
    out = [p for p in team if p and not getattr(p, "is_egg", False) and not from_terarium(story, p)]
    said = list(lines or []) + ["(Not caught in the Terarium: {}.)".format(", ".join(p.display_name.title() for p in out))]
    spare = [i for i, p in enumerate(story.pc_pokemon) if p and not getattr(p, "is_egg", False) and from_terarium(story, p)]
    spare.sort(key=lambda i: -int(getattr(story.pc_pokemon[i], "level", 1) or 1))
    stay = [p for p in team if p and (getattr(p, "is_egg", False) or p not in out)]
    if not spare and not [p for p in stay if not getattr(p, "is_egg", False)]:
        return show(said + ["(Catch some Pokemon in the Terarium first!)"])
    if list(story.pc_pokemon).count(None) + len(spare) < len(out):
        return show(said + ["(Your PC is too full to swap them out.)"])

    def swap(yes):
        if not yes:
            return
        new = stay + [story.pc_pokemon[i] for i in spare[:max(0, 6 - len(stay))]]
        for i in spare[:max(0, 6 - len(stay))]:
            story.pc_pokemon[i] = None
        for p in out:
            story.pc_pokemon[story.pc_pokemon.index(None)] = p
        team[:] = new
        show(["(Your party is all from the Terarium now. The others are waiting in your PC.)"])
    _say_then(state, said, lambda: game.change_state(PickListState(
        game, state, "ONLY TERARIUM POKEMON?", [("Swap them in from the PC" if spare else "Leave the others in the PC", True)], swap)))
    return True


def event(state, ev, lines, show):
    if ev.get("party"):
        return _party(state, ev, lines, show)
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
    from src.states.lacey_quiz import LaceyQuizState
    from src.states.overworld.common import _start_event_battle
    game = state.game
    story = game.story_manager
    n = next((i for i in range(len(QUIZ)) if not story.story_flags.get("pd_bb_lq%d" % (i + 1))), None)
    if n is None:
        story.story_flags["pd_bb_lacey_trial"] = True
        return show(["Lacey: Full marks! You've passed my Elite Trial. Now let's battle!"])
    q, shown, choices, right = QUIZ[n]

    def chose(v):
        if v is None:
            return show(["Lacey: Take your time. Come back when you're ready!"])
        if v:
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
    _say_then(state, ["Lacey: Question %d! %s" % (n + 1, q)],
              lambda: game.change_state(LaceyQuizState(game, state, n, q, shown, choices, right, chose)))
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
