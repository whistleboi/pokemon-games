"""Math OFF (Jordan 12-17: "a math setting of 'off' where all math checks are removed globally"): story.math_difficulty "OFF".
No question is shown anywhere; each place goes on as its own code says (the 12-17 Systems notes list them): a battle move lands
as a plain right answer (no quick bonus, no weak hit), a ball is thrown with its usual odds, a minigame's question counts as
answered right, a care screen's step goes as an ordinary right answer. Math Stats and answer streaks don't count while it's
off (story.note_answer). The level it would ask at is still worked out (as AUTO), for what uses it otherwise.
"""
OFF = "OFF"
NAME = "OFF"
DESC = "No math questions"
TEXT = "Off: no math questions - the game plays like a normal Pokemon game."


def on(who):
    """Math is off for this save: who is the game, its story manager, or anything with .game."""
    story = getattr(who, "story_manager", None) or getattr(getattr(who, "game", None), "story_manager", None) or who
    return str(getattr(story, "math_difficulty", "") or "").upper() == OFF


def coop_setting(own, host):
    """A co-op guest's math (12-17: each player follows their own): asked at the host's level as before, unless either has math
    OFF - then the guest's own setting (OFF stays off; a guest with math on still gets questions from an OFF host)."""
    return own if OFF in (str(own).upper(), str(host).upper()) else host


def right(options, answer):
    """The index of the right answer among the options (0 if it isn't one of them)."""
    opts = [str(o) for o in options or []]
    return opts.index(str(answer)) if str(answer) in opts else 0
