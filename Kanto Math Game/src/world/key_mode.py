"""Unova's Challenge Mode and Easy Mode (Black 2 / White 2's Key System; Jordan 12-13: a difficulty option for Unova trainers).

As the games have them (Bulbapedia's "Key System"):
- Challenge Mode (Black 2's Challenge Key): every trainer's Pokemon battle at higher levels - 1 more at the start, rising as
  the badges come (Roxie +1, Burgh +2, Clay +3, Drayden and on +4), 5 more after the Hall of Fame. The Gym Leaders, the
  Elite Four and Iris use their Challenge teams from the file: one more Pokemon, other moves and items, IVs of 30
  (assets/data/b2_challenge_teams.json, dev/builders/unova_key_modes.py). Stats stay those of the Normal Mode level; the
  higher level counts for Exp. and prize money.
- Easy Mode (White 2's Easy Key): the same steps lower. Stats and Exp. stay the Normal Mode level's; the prize money follows
  the lower level.
Here the mode is an option (Options > GAMEPLAY > "Unova trainers"), open from the start - in the games a key sent from another
player's game lets you play the story in its mode. Only Unova of today: not the past (Black and White had no keys) and not the
battle facilities (the PWT, the Subway, the Black Tower and White Treehollow, the Battle Institute keep their own levels).

Hook: TrainerBattleState.start() calls apply() once per battle (src/states/battle.py)."""
import json
import os

MODES = [("NORMAL", "Normal"), ("CHALLENGE", "Challenge"), ("EASY", "Easy")]
TEXT = {"NORMAL": "Unova's trainers as the game has them.",
        "CHALLENGE": "Black 2's Challenge Mode: Unova's trainers a few levels higher; Leaders, the Elite Four and Iris bring more.",
        "EASY": "White 2's Easy Mode: Unova's trainers a few levels lower."}
FACILITY_AREAS = {"PWT"}   # (the Subway, the Black Tower / White Treehollow and the Battle Institute mark their battles: battle.facility)
_TEAMS = None


def mode(story):
    from src.core import settings
    return settings.get(story, "unova_key")


def teams():
    global _TEAMS
    if _TEAMS is None:
        here = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        with open(os.path.join(here, "assets", "data", "b2_challenge_teams.json"), encoding="utf-8") as f:
            _TEAMS = json.load(f)["teams"]
    return _TEAMS


def steps(story):
    """How many levels up (Challenge) or down (Easy): 1 at the start, one more every two badges, at most 4; 5 after the Hall of Fame."""
    if story.story_flags.get("beat_unova_champion"):
        return 5
    return min(4, 1 + len(story.badges.get("UNOVA", [])) // 2)


def applies(battle):
    game = battle.game
    story = game.story_manager
    area = str(getattr(battle, "area_name", None) or story.current_area_key or "")
    if str(story.get_current_region() or "") != "UNOVA" or area.startswith("PAST_") or area in FACILITY_AREAS:
        return False
    if getattr(battle, "facility", None) or battle.battle_options.get("level_cap") or battle.battle_options.get("pwt"):
        return False
    from src.states.battle import WildBattleState
    return not isinstance(battle, WildBattleState)


def _challenge_team(game, battle):
    """A Leader's, one of the Four's or Iris's Challenge team (the one nearest their usual levels: first or rematch)."""
    cls = str(getattr(battle, "trainer_class", "") or "").upper()
    if not any(k in cls for k in ("LEADER", "ELITE", "CHAMPION")):
        return None
    name = str(getattr(battle, "trainer_name", "") or "").split()[-1:] or [""]
    options = teams().get(name[0])
    if not options:
        return None
    top = max([int(getattr(p, "level", 0) or 0) for p in battle.opponent_team if p] or [0])
    e = min(options, key=lambda o: abs(max(o["levels"]) - top))
    from src.pokemon.data import Pokemon
    from src.pokemon import forms
    team = [Pokemon(game.loader.fetch_specific(pid), game.assets, size_mult=3.125) for pid in e["team"]]
    forms.mark_trainer_team(team, e)
    for p, lv in zip(team, e["levels"]):
        p.level = int(lv)
        p.ivs = {k: int(e.get("ivs", 30)) for k in p.IV_KEYS}
    return team


def apply(battle):
    """Once per battle: Challenge or Easy levels (and Challenge teams) for an Unova trainer."""
    if getattr(battle, "_key_mode_done", False):
        return
    battle._key_mode_done = True
    story = battle.game.story_manager
    m = mode(story)
    if m not in ("CHALLENGE", "EASY") or not applies(battle):
        return
    if m == "CHALLENGE":
        team = _challenge_team(battle.game, battle)
        if team:
            battle.opponent_team = team
            battle.current_opponent_idx = 0
            battle.opponent_pokemon = team[0]
    n = steps(story) * (1 if m == "CHALLENGE" else -1)
    for p in battle.opponent_team:
        if p is None or p.__dict__.get("_key_mode"):
            continue
        normal = int(p.level)
        p._key_mode = m
        p._stat_level = normal   # (stats stay the Normal Mode level's: src/pokemon/data.py stat_value / get_max_hp)
        if m == "EASY":
            p._exp_level = normal   # (Exp. as for the Normal Mode level: battle.py's Exp. sum)
        p.level = max(1, min(100, normal + n))
        p.current_hp = p.get_max_hp()
