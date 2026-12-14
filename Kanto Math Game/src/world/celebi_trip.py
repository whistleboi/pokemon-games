"""Celebi's time trip (HeartGold / SoulSilver; Jordan 12-13, the Johto gap cards: "add the time-travel scene").

As SoulSilver's scripts (D36R0101 Ilex Forest, R22, D45R0102 Tohjo Falls' hidden room): step up to Ilex Forest's shrine
with Celebi leading your team (ours: the one the GS Ball calls there) and Lyra comes by; Celebi's Time Travel takes you
both three years back. On Route 22 you watch the young Silver argue with Giovanni after Team Rocket broke up; Celebi
jumps again, to the hidden room behind Tohjo Falls, where Giovanni hears the Radio Tower call him back and you battle
him (SoulSilver's own team and levels, trainer 700). Then Celebi takes you home to the shrine and Lyra's Marill.
Lose and Celebi takes you home anyway; the trip can be made again (SoulSilver resets it the same way).

The scenes are the maps' own (dev/builders/town_maps/johto.py: ILEX_FOREST, JOHTO_PAST_ROUTE_22 - our Route 22 as it
was - and TOHJO_FALLS' hidden room); each ends with one of the story events here (src/world/story_events.py
celebi_trip_*: {"world": "celebi_trip", "step": ...})."""

PAST = "JOHTO_PAST_ROUTE_22"
R22, TOHJO, DONE = "celebi_past_r22", "celebi_past_tohjo", "celebi_trip_done"
STARTED = "celebi_trip_started"   # (the shrine scene's own flag: cleared after a loss, so it plays again)
SEEN = ("celebi_r22_seen", "celebi_tohjo_seen")
LAND_R22 = (PAST, 0, (17, 14))        # (east of the League gate, the pair in sight to the west)
LAND_TOHJO = ("TOHJO_FALLS", 1, (5, 7))   # (SoulSilver's 6,8 in the hidden room; our room is drawn one tile in)
LAND_HOME = ("ILEX_FOREST", 0, (16, 57))  # (before the shrine, SoulSilver's own spot)
LAND_RETRY = ("ILEX_FOREST", 0, (16, 59))  # (a step back: the shrine scene waits till you walk up again)

# SoulSilver's trainer 700 (Rocket Boss Giovanni), read from the game file: species, level, moves
GIOVANNI = [(34, 42, ["Focus Energy", "Fury Attack", "Double Kick", "Shadow Claw"]),
            (115, 40, ["Dizzy Punch", "Sucker Punch", "Leer", "Outrage"]),
            (430, 43, ["Dark Pulse", "Nasty Plot", "Swagger", "Shadow Ball"]),
            (31, 46, ["Earth Power", "Superpower", "Crunch", "Roar"])]


def _travel(game, land, lines=None):
    from src.states.overworld import AreaTransitionState
    area, floor, (x, y) = land
    game.arrive_floor = (area, floor, [x, y])
    game.change_state(AreaTransitionState(game, area, initial_message=lines or None))


def _celebi_ok(story):
    lead = next((p for p in story.player_team if p and getattr(p, "current_hp", 0) > 0), None)
    return lead is not None and int(lead.id) == 251


def battle_info():
    return {"name": "Giovanni", "class": "BOSS", "sprite": "ss_giovanni.png", "is_boss_battle": True,
            "team": [s for s, _l, _m in GIOVANNI], "levels": [l for _s, l, _m in GIOVANNI],
            "team_moves": [[m.upper().replace(" ", "-") for m in mv] for _s, _l, mv in GIOVANNI],
            "rewards": {"balls": 3},
            "dialogue": {"player_won": ["Giovanni: How is this possible...? Three years of waiting, wasted?",
                                        "Giovanni: How can a child crush my dream a second time...?"],
                         "player_lost": ["Giovanni: Mark my words. Not knowing your own strength shows you're still a child."]}}


def event(state, ev, lines, show):
    """{"world": "celebi_trip", "step": "go" | "falls" | "giovanni"}: the trip's next jump, or the battle."""
    game, flags = state.game, state.game.story_manager.story_flags
    step = ev.get("step")
    if step == "go":   # the shrine: three years back, to Route 22
        flags[R22] = True
        for k in SEEN:
            flags.pop(k, None)
        _travel(game, LAND_R22, ["Celebi used Time Travel!"])
        return
    if step == "falls":   # Route 22: on to the hidden room behind Tohjo Falls
        flags.pop(R22, None)
        flags[TOHJO] = True
        _travel(game, LAND_TOHJO, ["Celebi used Time Travel again!"])
        return
    if step == "giovanni":
        if not flags.get(TOHJO):
            show(lines or ["..."])
            return
        from src.states.overworld.common import _start_event_battle
        intro = ["Giovanni: My old comrades need me. We will not repeat the failure of three years ago!",
                 "Giovanni: Team Rocket will be born again - and I will rule the world!"]
        start = _start_event_battle(game, game.story_manager.current_area_key, dict(battle_info(), _intro_lines=intro), None)
        battle = getattr(start, "next_state", None) or start
        battle.facility = {"world": "celebi_trip"}
        game.change_state(start)
        return
    show(lines or ["..."])


def after_battle(game, info, won):
    """battle.py at the battle's end (a facility battle: no whiting out): what is said in the hidden room, then Celebi
    takes you home - for good if you won, else to try again."""
    from src.states.overworld.area_transition import heal_team
    story = game.story_manager
    flags = story.story_flags
    for k in (R22, TOHJO) + SEEN:
        flags.pop(k, None)
    if won:
        flags[DONE] = True
        said = ["Giovanni vanished into the dark of the falls...",
                "Radio: ...Hey! Where has Giovanni gone? Is he listening to our broadcast...?",
                "Lyra: They keep calling for their boss. They don't know he isn't coming...",
                "Lyra: And in three years, {player_name}, you'll beat them! ...Wait. You're here with me. Then who beats Team Rocket?!"]
        if not _celebi_ok(story):   # (SoulSilver: the friend revives Celebi when it can't carry you home)
            said += ["Lyra: Celebi! It has to get better, or we'll never get home!", "Lyra used a Max Revive on Celebi!"]
            heal_team(game)
        said += ["Time Travel...! This is it! Please take us back to our own time!"]
        land = LAND_HOME
    else:
        flags.pop(STARTED, None)
        heal_team(game)
        said = ["Celebi is traveling through time...", "...back to the moment before this strange adventure began."]
        land = LAND_RETRY
    from src.states.overworld.common import _fill_names
    said = [_fill_names(game, s) for s in said]

    def go():
        st = game.states.get("play")
        if st is not None and hasattr(st, "npc_say"):
            st.npc_say(said, lambda: _travel(game, land))
            game.change_state(st)
        else:
            _travel(game, land, said)
    return go
