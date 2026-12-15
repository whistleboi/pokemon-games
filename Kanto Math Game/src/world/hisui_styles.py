"""Hisui's battles in Legends: Arceus's way (canon gaps G8, 12-15), on Systems' S12 (src/states/battle_styles.py).

Every battle in Hisui (wild, trainers, Nobles) is fought with the "styles" battle option on:
- the action order (a much faster Pokemon can act twice) and Frostbite / Drowsy in place of Freeze / Sleep, always;
- Agile / Strong Style on a mastered move once Zisu has shown you how (her first lesson at the Training Grounds:
  hi_zisu_lesson). The foe picks its own.
A move is mastered as in the game: its Pokemon has reached the move's mastery level (the game's own learnsets,
dev/builders/hisui_mastery.py -> assets/data/hisui_mastery.json), or a Seed of Mastery was used on it (Zisu, the
Training Grounds: kept in the Pokemon's counters["hi_mastered"]). Foes' moves all count as mastered.

Hooks: hisui_grit.wild_battle (wild), noble._arm (Nobles), battle_double.battle_options -> trainer_options (trainers).
"""
import json
import os
import re

REGION = "HISUI"
LESSON = "hi_zisu_lesson"
SEED = "SEED_OF_MASTERY"
KEPT = "hi_mastered"
_DATA = None


def _here(story):
    try:
        return str(story.get_current_region()).upper() == REGION
    except Exception:
        return False


def key(move):
    return re.sub(r"[^a-z0-9-]", "", str(move or "").lower().replace(" ", "-").replace("_", "-"))


def data():
    global _DATA
    if _DATA is None:
        try:
            with open(os.path.join(os.path.dirname(__file__), "..", "..", "assets", "data", "hisui_mastery.json"),
                      encoding="utf-8") as f:
                _DATA = json.load(f)
        except (OSError, ValueError):
            _DATA = {}
    return _DATA


OUTSIDER_LEVEL = 30   # (a species Legends: Arceus doesn't have: every move it knows mastered from here - ours)


def level_of(mon, move):
    """The level this Pokemon masters this move at (the game's learnset), or None: not by level. A species from outside
    the game masters any move at OUTSIDER_LEVEL."""
    own = data().get(str(getattr(mon, "id", "")))
    if own is None:
        return OUTSIDER_LEVEL
    return own.get(key(move))


def seeded(mon):
    return [key(m) for m in ((getattr(mon, "counters", None) or {}).get(KEPT) or [])]


def is_mastered(mon, move):
    lv = level_of(mon, move)
    return (lv is not None and int(getattr(mon, "level", 1) or 1) >= lv) or key(move) in seeded(mon)


def mastered_list(mon):
    """The moves it knows that are mastered (as its moves are written)."""
    return [m for m in (getattr(mon, "moves", None) or []) if is_mastered(mon, m)]


def unmastered(mon):
    return [m for m in (getattr(mon, "moves", None) or []) if not is_mastered(mon, m)
            and key(m) not in ("teleport", "mimic", "splash", "struggle")]


def master(mon, move):
    """A Seed of Mastery's work: the move is mastered from now on."""
    c = mon.counters if isinstance(getattr(mon, "counters", None), dict) else {}
    have = list(c.get(KEPT) or [])
    if key(move) not in [key(m) for m in have]:
        have.append(key(move))
    c[KEPT] = have
    mon.counters = c


def options(story):
    """The battle's "styles" option in Hisui."""
    taught = bool((getattr(story, "story_flags", None) or {}).get(LESSON))
    return {"choose": taught, "foe": taught, "order": True, "statuses": True, "mastered": "all"}


def _dress(story):
    for p in getattr(story, "player_team", None) or []:
        if p is not None:
            p.mastered_moves = mastered_list(p)


def prepare(battle):
    """A battle in Hisui: the styles on, your Pokemon's mastered moves set."""
    story = battle.game.story_manager
    if not _here(story):
        return
    opts = getattr(battle, "battle_options", None)
    if not isinstance(opts, dict):
        opts = battle.battle_options = {}
    opts.setdefault("styles", options(story))
    _dress(story)


def trainer_options(story, opts):
    """battle_double.battle_options's hook: a trainer battle in Hisui gets the styles too."""
    if story is not None and _here(story) and "styles" not in opts:
        opts = dict(opts, styles=options(story))
        _dress(story)
    return opts


# ---------------------------------------------------------------------------------------------- Zisu's Seed of Mastery
def seed_menu(state, game, story, show):
    """Zisu: "Master a move" - a Seed of Mastery on one of your Pokemon's moves."""
    from src.states.systems.pick_list import PickListState
    if story.inventory.get(SEED, 0) <= 0:
        return show(["Zisu: You'll need a Seed of Mastery for that. Lost satchels and Vessa's wisps turn them up."])
    team = [(p.display_name.upper(), i) for i, p in enumerate(story.player_team) if p is not None and unmastered(p)]
    if not team:
        return show(["Zisu: Your Pokemon have mastered every move they know. Impressive!"])

    def chose_mon(i):
        if i is None:
            return show(["Zisu: Another time, then."])
        mon = story.player_team[i]
        moves = [(str(m).replace("-", " ").upper(), m) for m in unmastered(mon)]

        def chose_move(m):
            if m is None:
                return show(["Zisu: Another time, then."])
            story.inventory[SEED] = story.inventory.get(SEED, 0) - 1
            if story.inventory[SEED] <= 0:
                story.inventory.pop(SEED, None)
            master(mon, m)
            show([f"Zisu: Watch closely, {mon.display_name.upper()}... There!",
                  f"{mon.display_name.upper()} mastered {str(m).replace('-', ' ').upper()}! It can use it in Agile or Strong Style."])
        game.change_state(PickListState(game, state, "MASTER WHICH MOVE?", moves, chose_move))
    game.change_state(PickListState(game, state, "SEED OF MASTERY x%d" % story.inventory.get(SEED, 0), team, chose_mon))
