"""Emerald's Trainer Hill off Route 111 (Hoenn G6c, 12-14). The maps: area HOENN_TRAINER_HILL (kanto_handoff/hoenn_rom_tools/
h_g6_hill.py): the lobby (floor 0), the four modes' four floors (floors 1-16: Normal 1F-4F, Variety, Unique, Expert) and
the roof (floor 17). Its 32 Trainers: the area's trainer pool, from Emerald's own challenge tables (dump.py --hill).

Emerald's rules, kept (pokeemerald src/trainer_hill.c, data/maps/TrainerHill_Entrance/scripts.inc):
- The lobby is open from the start; the challenge only once you've entered the Hall of Fame ("still getting ready").
- Four modes: Normal, Variety, Unique, Expert, each its own four floors and eight Trainers. You need two Pokemon.
- Signing up heals your team and starts the clock (src/ui/challenge_clock.py), which runs till you talk to the owner on
  the roof. You needn't beat every Trainer: reaching the owner ends it.
- Every Trainer's Pokemon are at your party's highest level ("party_level"); no Exp. or prize money ("no_xp", "no_prize").
  Two who both see you battle you together (the walked map's pair battle: Emerald's tag battles).
- Lose a battle: the challenge ends, your team is healed and you're back in the lobby.
- The owner gives one prize a challenge, by your time (under 12 minutes the mode's grand prize), and keeps your best
  time for each mode.
Map options: {"world": "trainer_hill", "th": "desk" | "mart" | "owner"}; the map's "warp_world": warp (its stairs by mode);
a Trainer's "facility": after_battle (route_encounters gives the battle its facility)."""

AREA = "HOENN_TRAINER_HILL"
MODES = ["NORMAL", "VARIETY", "UNIQUE", "EXPERT"]
WORDS = {"NORMAL": "Normal", "VARIETY": "Variety", "UNIQUE": "Unique", "EXPERT": "Expert"}
LOBBY_SPOT = [9, 8]   # (in front of the receptionist, where Emerald's lobby script stands you)
GRAND = {"NORMAL": "TM049", "VARIETY": "ELIXIR", "UNIQUE": "TM111", "EXPERT": "TM058"}   # (Sunny Day, Elixir, Giga Drain, Brick Break)
BY_TIME = [(13 * 60, "ETHER"), (14 * 60, "MAX_POTION"), (16 * 60, "REVIVE"), (18 * 60, "FLUFFY_TAIL")]   # (else a Great Ball)
MART_BASIC = ["SUPER_POTION", "ANTIDOTE", "PARALYZE_HEAL", "AWAKENING", "X_SPEED", "X_SP_ATK", "X_ATTACK", "X_DEFENSE",
              "DIRE_HIT", "GUARD_SPEC", "X_ACCURACY"]
MART_AFTER = ["HYPER_POTION", "MAX_POTION", "FULL_RESTORE", "FULL_HEAL", "REVIVE", "X_SPEED", "X_SP_ATK", "X_ATTACK",
              "X_DEFENSE", "DIRE_HIT", "GUARD_SPEC", "X_ACCURACY"]   # (after the Hall of Fame: Emerald's expanded shelf)


def mode(story):
    """The mode you're signed up for now (None: no challenge)."""
    f = story.story_flags
    return f.get("th_mode") if f.get("th_on") and f.get("th_mode") in MODES else None


def _able(story):
    return [p for p in story.player_team if p and not getattr(p, "is_egg", False) and getattr(p, "current_hp", 0) > 0]


def _clear_run(story):
    for k in ("th_on", "th_mode"):
        story.story_flags.pop(k, None)


def _to_lobby(game, lines):
    from src.states.overworld import AreaTransitionState
    game.arrive_floor = (AREA, 0, list(LOBBY_SPOT))
    game.change_state(AreaTransitionState(game, AREA, initial_message=list(lines)))


def _say(state, lines, then):
    from src.world.trainer_tower import state_say
    state_say(state, lines, then)


def event(state, ev, lines, show):
    kind = ev.get("th")
    if kind == "desk":
        return _desk(state, show)
    if kind == "mart":
        return _mart(state, show)
    if kind == "owner":
        return _owner(state, show)
    show(lines or ["..."])


# ---------------------------------------------------------------- the lobby
def _desk(state, show):
    from src.states.systems.pick_list import PickListState
    game = state.game
    story = game.story_manager
    if not story.story_flags.get("beat_hoenn_champion"):
        show(["Receptionist: This is the Trainer Hill, where you can battle many Trainers in a row.",
              "Receptionist: I'm sorry, we're still getting things ready. Please come back later!"])
        return
    if mode(story):
        def quit_(yes):
            game.change_state(state)
            if yes:
                from src.ui import challenge_clock
                challenge_clock.stop(story)
                _clear_run(story)
                show(["Receptionist: Your challenge has been cancelled. Please do visit us again!"])
            else:
                show(["Receptionist: Good luck! The owner is waiting on the roof."])
        _say(state, ["Receptionist: You're in the middle of a challenge. Would you like to give it up?"],
             lambda: game.change_state(PickListState(game, state, "GIVE UP THE CHALLENGE?", [("Yes, give up", True), ("No", False)], quit_)))
        return

    def picked(m):
        game.change_state(state)
        if m is None:
            show(["Receptionist: Please do visit us again!"])
            return
        if m == "INFO":
            show(["Receptionist: Here we hold the Time Attack: a race from this counter to our owner on the roof.",
                  "Receptionist: Trainers wait on every floor, their Pokemon as strong as your strongest. Lose, and it's over.",
                  "Receptionist: Battles here give no Exp. Points and no prize money. The fastest times go on the Time Board!"])
            return
        if len(_able(story)) < 2:
            show(["Receptionist: I'm sorry, you'll need at least two Pokemon to take part."])
            return
        from src.ui import challenge_clock
        from src.states.overworld.area_transition import heal_team
        _clear_run(story)
        story.story_flags["th_on"] = True
        story.story_flags["th_mode"] = m
        story.defeated_trainers.pop(AREA, None)   # (every Trainer waits again)
        heal_team(game)
        challenge_clock.start(story, "TRAINER HILL")
        show([f"Receptionist: {WORDS[m]} mode! I will time your progress. Best of luck!",
              "Receptionist: On your marks... Get set... Go!"])
    _say(state, ["Receptionist: Welcome to the Trainer Hill! Trainers are gathered in every room.",
                 "Receptionist: Would you like to challenge them?"],
         lambda: game.change_state(PickListState(game, state, "WHICH MODE?",
                                                 [(WORDS[m], m) for m in MODES] + [("What's this?", "INFO")], picked)))


def _mart(state, show):
    from src.states.overworld.common import _say_then
    from src.states.systems.mart import PokeMartState
    game = state.game
    stock = MART_AFTER if game.story_manager.story_flags.get("beat_hoenn_champion") else MART_BASIC
    _say_then(state, ["Clerk: Welcome! How may I serve you?"], lambda: game.change_state(PokeMartState(game, state, stock=list(stock))))


# ---------------------------------------------------------------- the stairs (the map's warp_world)
def warp(state, door, to):
    """The lobby's stairs go to the chosen mode's 1F (none chosen: the receptionist stops you); the roof's stairs down to
    the same mode's 4F. The modes' own floors keep their own stairs."""
    story = state.game.story_manager
    here = int(getattr(getattr(state, "run", None), "index", 0) or 0)
    i, x, y = to
    m = mode(story)
    if here == 0 and 1 <= i <= 16:
        if not m:
            return (0, door[0], door[1] + 1, ["Receptionist: Please sign up at the counter before you go up!"])
        return (1 + MODES.index(m) * 4, x, y)
    if here == 17 and 1 <= i <= 16:
        return (4 + MODES.index(m or "NORMAL") * 4, x, y)
    return None


# ---------------------------------------------------------------- the floors' Trainers
def after_battle(game, info, won):
    if won:
        return None
    story = game.story_manager
    from src.ui import challenge_clock
    challenge_clock.stop(story)
    _clear_run(story)
    return lambda: _to_lobby(game, ["Receptionist: That was too bad. You put in a tremendous effort!",
                                    "Receptionist: Your Pokemon have been healed. Please come back and try again!"])


# ---------------------------------------------------------------- the owner on the roof
def prize_for(m, seconds):
    if seconds < 12 * 60:
        return GRAND[m]
    return next((it for limit, it in BY_TIME if seconds < limit), "GREAT_BALL")


def _owner(state, show):
    from src.ui import challenge_clock
    from src.pokemon import forms
    game = state.game
    story = game.story_manager
    m = mode(story)
    if not m:
        best = [f"{WORDS[x]}: {challenge_clock.text(story.story_flags[f'th_best_{x}'])}" for x in MODES if story.story_flags.get(f"th_best_{x}")]
        show(["Owner: Hm! Hm! I'm the owner of the Trainer Hill. Come race to my rooftop, and do it marvelously quickly!"]
             + (["Your best times: " + ", ".join(best) + "."] if best else []))
        return
    t = challenge_clock.stop(story)
    out = ["Owner: Hm! Hm! You finally came! Yes, you have arrived!",
           f"Your time: {challenge_clock.text(t)}."]
    prize = prize_for(m, t)
    story.add_item(prize, 1)
    label = forms.item_label(prize).upper() if not prize.startswith("TM") else prize
    out += ["For a marvelous someone like you, I have a marvelous gift!", f"{getattr(game, 'player_name', 'You')} received the {label}!"]
    best = story.story_flags.get(f"th_best_{m}")
    if best is None or t < float(best):
        story.story_flags[f"th_best_{m}"] = round(t, 2)
        out.append("And that's a new record! Marvelous!")
    else:
        out.append(f"Hm... your record is {challenge_clock.text(best)}. Come back and beat it!")
    out.append("The lift will take you back down to the lobby.")
    _clear_run(story)
    story.story_flags[f"th_beaten_{m}"] = story.story_flags["th_cleared"] = True   # (the Journal's page: J14 12-15)
    show(out)
