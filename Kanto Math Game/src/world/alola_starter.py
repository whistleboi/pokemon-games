"""Alola's starter condition (alola-ahead, 11-30): "world:alola_starter:<species id>" - your Alola starter is that species
(or one of its evolutions: give the base form, 722 Rowlet / 725 Litten / 728 Popplio). Ultra Moon gives some story
trainers a different move by your starter (Ilima's Smeargle in Hau'oli: trainers 52 / 215 / 216), which team_choice
can't say (it picks species): each variant is its own person option, shown by this.
(The side picked at the start: "world:alola_story:version_sun" / "version_moon", src/world/alola_story.py.)"""

LINES = {722: (722, 723, 724), 725: (725, 726, 727), 728: (728, 729, 730)}


def condition(story, arg):
    want = int(arg)
    sid = story.story_flags.get("starter_alola")
    if not sid:
        team = getattr(story, "player_team", None) or []
        sid = team[0].id if team else None
    try:
        sid = int(sid)
    except (TypeError, ValueError):
        return False
    return sid in LINES.get(want, (want,))
