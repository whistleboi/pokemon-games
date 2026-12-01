"""The Battle Institute's Battle Test (Lumiose's North Boulevard; X, Kalos Batch 15 - Bulbapedia's Battle Institute page,
12-01). After the League the receptionist runs it: five battles in a row, singles (three Pokemon) or doubles (four), every
Pokemon at Lv. 50, healed between battles, no quitting and no whiting out. The trainers are the Battle Maison's, stronger
each round. At the end a score and a rank, with Battle Points and an item:

    1000 a battle won, 80 for each of the foe's Pokemon that fainted, -80 for each of yours
    rank      points      BP   item
    Beginner  0-999        3   a Wing (not the Pretty Wing)
    Novice    1000-1999    5   a Wing
    Normal    2000-2999    7   a Wing
    Super     3000-3999    9   a vitamin
    Hyper     4000-4999   11   a vitamin
    Elite     5000-5999   13   a vitamin
    Master    6000+       15   a PP Up
(X's smaller bonuses - a new move used, a switch, damage - aren't counted.) The high score per mode stays as a story flag.
Event {"world": "kalos_story", "battle_test": true}; the battles are facility battles (battle.py: after_battle here)."""
import random

FLAG = "xy_battle_test"
ROUNDS = 5
LEVEL = 50
GROUPS = [[0], [0, 1], [1, 2], [2, 3], [3]]   # (Gen IV's Frontier groups: the Maison's - weakest first)
WINGS = ["HEALTH_WING", "MUSCLE_WING", "RESIST_WING", "GENIUS_WING", "CLEVER_WING", "SWIFT_WING"]
VITAMINS = ["HP_UP", "PROTEIN", "IRON", "CALCIUM", "ZINC", "CARBOS"]
RANKS = [(6000, "Master", 15, ["PP_UP"]), (5000, "Elite", 13, VITAMINS), (4000, "Hyper", 11, VITAMINS),
         (3000, "Super", 9, VITAMINS), (2000, "Normal", 7, WINGS), (1000, "Novice", 5, WINGS), (0, "Beginner", 3, WINGS)]


def rank(score):
    return next(r for r in RANKS if score >= r[0])


def _flags(game):
    return game.story_manager.story_flags


def _info(game, rnd, mode):
    from src.world import frontier
    src = frontier.data4(game) if frontier.data4(game).get("groups") else frontier.data(game)
    t = random.choice(src["trainers"])
    cls = t["class"].rstrip("♂♀")
    n = 4 if mode == "double" else 3
    team = frontier._team(game, GROUPS[rnd], n=n, fac="kmaison")
    info = {"name": f"{cls} {t['name']}", "class": cls.upper().replace(" ", "_").replace("É", "E").replace("é", "E"),
            "sprite": t["sprite"], "team": team, "levels": [LEVEL] * len(team), "rewards": {"balls": 0},
            "battle_options": {"level_cap": LEVEL, **({"double": True} if mode == "double" else {})},
            "facility": {"world": "battle_test", "round": rnd, "mode": mode}}
    return info


def start(game, mode):
    """Battle 1 of a new test (your team healed first)."""
    from src.states.overworld.area_transition import heal_team
    heal_team(game)
    _flags(game)[FLAG + "_run"] = {"mode": mode, "round": 0, "score": 0}
    _battle(game, 0, mode)


def _battle(game, rnd, mode):
    from src.states.battle import TrainerBattleState, TrainerIntroState
    from src.states.battle_double import battle_options
    from src.states.overworld.common import _trainer_sprite, Pokemon
    from src.pokemon import forms
    from src.world import levels
    info = _info(game, rnd, mode)
    team = [Pokemon(game.loader.fetch_specific(s), game.assets, size_mult=3.125) for s in info["team"]]
    forms.mark_trainer_team(team, info)
    levels.set_team(team, list(info["levels"]), exact=True)
    sprite = _trainer_sprite(game, info["sprite"])
    battle = TrainerBattleState(game, team, trainer_sprite=sprite, trainer_class=info["class"], trainer_name=info["name"],
                                rewards=dict(info["rewards"]), battle_type="event", area_name=game.story_manager.current_area_key,
                                victory_flag=None, options=battle_options(info))
    battle.facility = info["facility"]
    game.change_state(TrainerIntroState(game, sprite, ["Battle Test, battle %d of %d. %s: Let's begin!" % (rnd + 1, ROUNDS, info["name"])], battle))


def score_battle(game, battle, won):
    """This battle's points (X's main ones)."""
    foes = sum(1 for p in (getattr(battle, "opponent_team", None) or []) if p is not None and p.current_hp <= 0)
    mine = sum(1 for p in (game.story_manager.player_team or []) if p is not None and p.current_hp <= 0)
    return (1000 if won else 0) + 80 * foes - 80 * mine


def after_battle(game, info, won):
    """battle.py at a test battle's end: the next battle at once, or the result to say."""
    from src.states.overworld.area_transition import heal_team
    from src.world import battle_points as bp
    f = _flags(game)
    run = dict(f.get(FLAG + "_run") or {"mode": info.get("mode", "single"), "round": 0, "score": 0})
    battle = getattr(game, "current_state", None)
    run["score"] = max(0, int(run["score"]) + score_battle(game, battle, won))
    run["round"] = int(info.get("round", 0)) + 1
    f[FLAG + "_run"] = run
    heal_team(game)
    if run["round"] < ROUNDS:
        return lambda: _battle(game, run["round"], run["mode"])
    f.pop(FLAG + "_run", None)
    score = run["score"]
    _lo, name, got_bp, items = rank(score)
    best = f.setdefault(FLAG, {})
    best[run["mode"]] = max(int(best.get(run["mode"], 0) or 0), score)
    if name == "Master":
        f[FLAG + "_master"] = True
    item = random.choice(items)
    bp.add_bp(game.story_manager, got_bp)
    game.story_manager.add_item(item, 1)
    from src.pokemon import forms
    return ["The Battle Test is over. Your score: %d points - %s Rank." % (score, name),
            "You earned %d BP, and received a %s!" % (got_bp, forms.item_label(item))]
