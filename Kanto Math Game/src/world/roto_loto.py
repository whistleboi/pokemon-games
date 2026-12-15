"""Roto Loto (Ultra Sun / Ultra Moon's Rotom Dex; Alola gap G3, 12-14 - Jordan: every Power, as 24-hour boosts).

Once you have the Rotom Dex (sm_rotom_dex), the MENU's ROTO LOTO spins Rotom's reel once a day and gives one Roto Power,
working for 24 hours through src/world/boosts.py (source "roto_loto", one slot per kind). HP / PP Restore act at once.
Rotom's affection (ROTOM_FLAG, 0-100) grows with every spin; at AFFECTION_SECOND it spins twice a day, at AFFECTION_LV2
its Powers are a level higher. (USUM's Roto Boost - every stat up in your next battle - isn't here: the boosts have no
battle-stat kind.)
"""
import datetime
import random

from src.world import boosts

SOURCE = "roto_loto"
HOURS = 24
POWERS = (("exp", "Roto Exp. Points"), ("capture", "Roto Catch"), ("encounter", "Roto Encounter"),
          ("hatching", "Roto Hatch"), ("prize", "Roto Prize Money"), ("bargain", "Roto Bargain"),
          ("stealth", "Roto Stealth"), ("befriending", "Roto Friendship"), ("hp_restore", "Roto HP Restore"),
          ("pp_restore", "Roto PP Restore"))
WORDS = {"exp": "more Exp. Points", "capture": "Poke Balls catch better", "encounter": "more wild Pokemon",
         "hatching": "Eggs hatch sooner", "prize": "more prize money", "bargain": "shop prices go down",
         "stealth": "fewer wild Pokemon", "befriending": "Pokemon grow fond of you faster",
         "hp_restore": "your lead Pokemon's HP comes back", "pp_restore": "your lead Pokemon's PP comes back"}
UNLOCK = "sm_rotom_dex"
ROTOM_FLAG, DAY_FLAG = "al_rotom_affection", "al_roto_loto"   # (DAY_FLAG: {"day": iso, "spins": n})
SPIN_GAIN, AFFECTION_SECOND, AFFECTION_LV2 = 5, 50, 80
RNG = random


def affection(story):
    return int((story.story_flags or {}).get(ROTOM_FLAG, 0) or 0)


def spins_a_day(story):
    return 2 if affection(story) >= AFFECTION_SECOND else 1


def spins_left(story):
    d = (story.story_flags or {}).get(DAY_FLAG) or {}
    used = int(d.get("spins", 0)) if d.get("day") == datetime.date.today().isoformat() else 0
    return max(0, spins_a_day(story) - used)


def unlocked(story):
    try:
        here = str(story.get_current_region()).upper() == "ALOLA"
    except Exception:
        here = False
    return here and bool((story.story_flags or {}).get(UNLOCK))


def spin(story, pick=None):
    """One spin: (kind, label, lines). Uses a spin, raises Rotom's affection, starts the Power."""
    today = datetime.date.today().isoformat()
    d = story.story_flags.get(DAY_FLAG) or {}
    used = int(d.get("spins", 0)) if d.get("day") == today else 0
    story.story_flags[DAY_FLAG] = {"day": today, "spins": used + 1}
    story.story_flags[ROTOM_FLAG] = min(100, affection(story) + SPIN_GAIN)
    kind, label = POWERS[pick] if pick is not None else RNG.choice(POWERS)
    level = 2 if affection(story) >= AFFECTION_LV2 else 1
    lines = boosts.start(story, kind, level=level, minutes=HOURS * 60, label=label, source=SOURCE)
    if kind not in boosts.NOW:
        lines = [f"Rotom Dex: Bzzt! {label}! For the next {HOURS} hours, {WORDS[kind]}, zzt!"]
    return kind, label, lines


def open_loto(game, back):
    from src.states.roto_loto import RotoLotoState
    game.change_state(RotoLotoState(game, back))
