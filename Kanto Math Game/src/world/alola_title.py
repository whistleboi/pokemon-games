"""Alola's title defenses (Ultra Sun / Ultra Moon's post-game; Alola batch 14d, 12-01).

Once you're Champion, the League runs again: the Elite Four first (their rematch teams - the Champion's platform waits for
all four: story flags al_e4r_<name>), then in the Champion's chamber a challenger comes for your title - one after another
from USUM's list (src/world/alola_title_data.py, Ultra Moon's own teams; Hau, Gladion and Kukui by your starter). Win, and
it's a defense: the count goes up, the Elite Four reset for the next run, and the guardians of Alola you beat but didn't
catch return to their ruins (as in the games).

Region hooks (questions 11-23 "world:<module>"): event {"world": "alola_title"} - the challenger's battle; {"world":
"alola_title", "after": true} - a won defense counted (the Champion's chamber's scene); condition
"world:alola_title:pending" - a defense won and not yet counted. Each counted defense is a Hall of Fame entry (batch 18c).
"""
from src.world.alola_title_data import CHALLENGERS, ELITE_FOUR

E4 = ("molayne", "olivia", "acerola", "kahili")
TAPUS = ("RUINS_OF_CONFLICT", "RUINS_OF_LIFE", "RUINS_OF_ABUNDANCE", "RUINS_OF_HOPE")
TAPU_IDS = {"RUINS_OF_CONFLICT": 785, "RUINS_OF_LIFE": 786, "RUINS_OF_ABUNDANCE": 787, "RUINS_OF_HOPE": 788}


def won(story):
    """Defenses won so far (story flags al_title_won_<n>)."""
    n = 0
    while story.story_flags.get(f"al_title_won_{n}"):
        n += 1
    return n


def counted(story):
    return int(story.story_flags.get("al_title_counted", 0) or 0)


def condition(story, arg):
    if arg == "pending":
        return won(story) > counted(story)
    return False


def challenger(story, n=None):
    """The n-th defense's challenger (in USUM's turn), as a battle."""
    n = won(story) if n is None else n
    c = CHALLENGERS[n % len(CHALLENGERS)]
    team = c["team"]
    if "team" not in team:   # (by your starter: Hau, Gladion, Kukui)
        from src.states.overworld.common import _region_starter_id
        team = team.get(str(_region_starter_id(story.game))) or team["722"]
    return dict(team, name=c["name"], **{"class": c["class"]}, sprite=c["sprite"], is_boss_battle=True,
                rewards={"balls": 10}, dialogue={"player_won": [c["line"].split(":")[0] + ": ...You really are the Champion."]},
                _line=c["line"])


def elite_four(name):
    """An Elite Four member's rematch battle (USUM's: Lv. 66)."""
    t = dict(ELITE_FOUR[name])
    return t


def hall_of_fame(state, said, show):
    """A defense's Hall of Fame entry (batch 18c: USUM records your team after every defense, as after the first title):
    the team one by one and the group shot (no call from Mom this time), saved in hall_of_fame_records with the
    defense's number; then back to the chamber and the lines."""
    game = state.game
    story = game.story_manager
    from src.states.hall_of_fame import HallOfFameState
    back = getattr(game, "current_state", None)

    def then(_said):
        if back is not None:
            if hasattr(back, "is_resuming"):
                back.is_resuming = True
            game.change_state(back)
        show(list(said) + ["Your team was entered in the Hall of Fame!"])
    hof = HallOfFameState(game, "ALOLA", then, call=False)
    recs = story.story_flags.get("hall_of_fame_records") or []
    if recs:
        recs[-1]["defense"] = won(story)
    game.change_state(hof)


def event(state, ev, lines, show):
    game = state.game
    story = game.story_manager
    flags = story.story_flags
    if ev.get("after"):   # (a defense won: counted; the Elite Four reset; the Tapus back)
        flags["al_title_counted"] = won(story)
        for e in E4:
            flags.pop(f"al_e4r_{e}", None)
        from src.world import beast_hunt
        back = []
        for area in TAPUS:
            if flags.get(f"{area}_boss_defeated") and not beast_hunt.owns(story, TAPU_IDS[area]):
                flags.pop(f"{area}_boss_defeated", None)
                back.append(area)
        said = list(lines or []) + [f"You defended your title! ({won(story)} defense{'s' if won(story) != 1 else ''} so far)"]
        if back:
            said.append("(Somewhere in Alola, a guardian stirs again at its ruins.)")
        return hall_of_fame(state, said, show)
    from src.states.overworld.common import _start_event_battle, _say_then
    n = won(story)
    info = challenger(story, n)
    said = list(lines or []) + [info.pop("_line")]
    _say_then(state, said, lambda: game.change_state(_start_event_battle(game, story.current_area_key, info, f"al_title_won_{n}")))
