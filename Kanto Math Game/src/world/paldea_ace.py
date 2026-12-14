"""Paldea's Academy Ace Tournament (Batch 11, paldea-2 12-09; Scarlet / Violet's post-game), through main's region hook
({"world": "paldea_ace", "first": true} on Nemona at the Academy's front steps; {"world": "paldea_ace", "desk": true} at
the Entrance Hall's front desk).

Bulbapedia ("Academy Ace Tournament"): once Geeta's Gym Inspections are done (all eight Leaders again: story events
"paldea_insp_*"), Nemona starts the first tournament in front of the Academy: Arven, Jacq, Dendra, then Geeta, healed
before each battle. After that you may enter again at the front desk: rounds 1-3 drawn from Arven, Penny, Jacq, Dendra,
Saguaro, Salvatore, Tyme, Miriam and Raifort, the final from Nemona, Geeta, Hassel and Clavell. A loss ends the run (no
whiting out). Prizes: the first win the Sporty Cap (the Bag's, SPORTY_CAP) and, for each Pokemon that won it with you, the
Paldea Champion Ribbon (src/pokemon/contest.py; on its Summary) - later winners' too; each later win one item from Bulbapedia's list. Teams: Scarlet's own (assets/data/paldea_postgame.json;
dev/builders/paldea_postgame.py). Flags: pd_ace_run (the run now), pd_ace_won (the first tournament won), pd_ace_wins."""
import json
import os
import random

OPEN = ("pd_insp_katy", "pd_insp_brassius", "pd_insp_iono", "pd_insp_kofu", "pd_insp_larry", "pd_insp_ryme",
        "pd_insp_tulip", "pd_insp_grusha")
WON = "pd_ace_won"
ROUNDS = ("the first round", "the second round", "the semifinal", "the final")
PRIZES = [("FAST_BALL", 1), ("LEVEL_BALL", 1), ("LURE_BALL", 1), ("HEAVY_BALL", 1), ("LOVE_BALL", 1), ("FRIEND_BALL", 1),
          ("MOON_BALL", 1), ("DREAM_BALL", 1), ("BEAST_BALL", 1), ("RARE_CANDY", 3), ("NUGGET", 1), ("BIG_NUGGET", 1),
          ("HP_UP", 3), ("PROTEIN", 3), ("IRON", 3), ("CALCIUM", 3), ("ZINC", 3), ("CARBOS", 3), ("PP_UP", 1),
          ("PP_MAX", 1), ("BOTTLE_CAP", 1), ("GOLD_BOTTLE_CAP", 1), ("ADAMANT_MINT", 1), ("MODEST_MINT", 1),
          ("JOLLY_MINT", 1), ("TIMID_MINT", 1), ("TERA_SHARD", 5)]   # (Bulbapedia's list; 12-10: the Tera Shards too -
#  "TERA_SHARD" draws one of the 18 types, zpower's <TYPE>_TERA_SHARD; how many Scarlet gives is our guess, SKIPPED)
_DATA = None


def data(game=None):
    global _DATA
    if _DATA is None:
        base = getattr(getattr(game, "assets", None), "assets_dir", None) or os.path.join(os.path.dirname(__file__), "..", "..", "assets")
        with open(os.path.join(base, "data", "paldea_postgame.json"), encoding="utf-8") as f:
            _DATA = json.load(f)
    return _DATA


def _flags(game):
    return game.story_manager.story_flags


def is_open(game):
    f = _flags(game)
    return all(f.get(k) for k in OPEN)


def entry(game, key):
    """A trainer's team for this save: Nemona's and Clavell's by your first partner."""
    from src.states.overworld.common import _region_starter_id
    t = data(game)["trainers"][key]
    by = t.get("by_starter") or {}
    return dict(t, **(by.get(str(_region_starter_id(game))) or {}))


def draw(game):
    d = data(game)
    return random.sample(d["early"], 3) + [random.choice(d["final"])]


def battle_info(game, run):
    t = entry(game, run["opponents"][run["round"] - 1])
    return {"name": t["name"], "class": t["class"], "sprite": t["sprite"], "team": list(t["team"]),
            "levels": list(t["levels"]), "tera": list(t["tera"]), "rewards": {"balls": 3}, "is_boss_battle": True}


def start_battle(game, run, said=()):
    from src.states.overworld.common import _start_event_battle
    info = battle_info(game, run)
    rnd = ROUNDS[run["round"] - 1]
    intro_lines = list(said) + ["Announcer: The Academy Ace Tournament, %s! %s versus %s!" % (rnd, game.player_name, info["name"]),
                                "%s: %s" % (info["name"].split()[-1], random.choice(["Let's give the whole Academy a show!",
                                                                                    "No holding back now!", "I've been looking forward to this!"]))]
    intro = _start_event_battle(game, game.story_manager.current_area_key, dict(info, _intro_lines=intro_lines), None)
    battle = getattr(intro, "next_state", None) or intro
    battle.facility = {"world": "paldea_ace"}
    battle.back_to_town = True
    game.change_state(intro)


def _heal(game):
    from src.states.overworld.area_transition import heal_team
    heal_team(game)


def begin(game, said=(), first=False):
    run = {"round": 1, "opponents": list(data(game)["first"]) if first else draw(game), "first": bool(first)}
    _flags(game)["pd_ace_run"] = run
    _heal(game)
    start_battle(game, run, list(said) + ["Announcer: Welcome to the Academy Ace Tournament! Students and teachers alike -"
                                          " win four battles in a row to take the title!"])


def event(state, ev, lines, show):
    """{"first": true}: Nemona starts the first tournament (once the eight Gyms are inspected). {"desk": true}: the front desk,
    a tournament any time once you've won the first."""
    game = state.game
    from src.states.overworld.common import _say_then
    f = _flags(game)
    if ev.get("first"):
        if not is_open(game) or f.get(WON):
            show(lines or ["..."])
            return
        _say_then(state, list(lines or []) + ["Nemona: Your Pokemon are all healed up - let's go!"], lambda: begin(game, first=True))
        return
    if ev.get("desk"):
        if not f.get(WON):
            show(["Receptionist: The Academy Ace Tournament? Nemona's putting the first one together - ask her out front!"])
            return
        _say_then(state, list(lines or []) + ["Receptionist: Entering the Academy Ace Tournament? Good luck - you'll need it!"],
                  lambda: begin(game))
        return
    show(lines or ["..."])


def _back(game, lines):
    """Back where you entered (the walked town), the lines said there."""
    def go():
        from src.states.overworld import CityState
        st = CityState(game)
        game.states["city"] = st
        game.change_state(st)
        if hasattr(st, "npc_say"):
            st.npc_say(list(lines), lambda: None)
        else:
            st.show_message(list(lines))
    return go


def after_battle(game, info, won):
    """battle.py at a tournament battle's end: lines to say, or a function that goes on itself."""
    f = _flags(game)
    run = dict(f.get("pd_ace_run") or {})
    _heal(game)
    if not run:
        return ["..."]
    if not won:
        f.pop("pd_ace_run", None)
        return _back(game, ["Announcer: What a battle! But that's the end of the road this time.",
                            "Nemona: Aww, so close! Come back and try again any time - the front desk will sign you up."
                            if not f.get(WON) else "Receptionist: Thank you for taking part! Come back any time."])
    if run["round"] < len(ROUNDS):
        run["round"] += 1
        f["pd_ace_run"] = run
        return lambda: start_battle(game, run, ["Announcer: What a win! On to %s!" % ROUNDS[run["round"] - 1],
                                                "Your Pokemon were healed."])
    f.pop("pd_ace_run", None)
    f["pd_ace_wins"] = int(f.get("pd_ace_wins", 0) or 0) + 1
    from src.world import alola_ribbons
    new = alola_ribbons.give(alola_ribbons.team(game.story_manager), "PALDEA_CHAMPION")
    ribbon = ["Your Pokemon received the Paldea Champion Ribbon!"] if new else []
    if run.get("first") and not f.get(WON):
        f[WON] = True
        game.story_manager.inventory["SPORTY_CAP"] = 1
        return _back(game, ["Announcer: And the winner of the Academy Ace Tournament is... %s!" % game.player_name,
                            "Geeta: Splendid. Paldea's Champion, through and through.",
                            "Nemona: You won the whole thing! The Academy's greatest! Here - a Sporty Cap and the Paldea"
                            " Champion Ribbon, for the winner!",
                            "%s received the Sporty Cap!" % game.player_name] + ribbon + [
                            "Nemona: And the front desk will sign you up whenever you want a rematch. Every time - I'll be there!"])
    story = game.story_manager
    item, n = random.choice(PRIZES)
    if item == "TERA_SHARD":
        from src.pokemon import zpower
        item = random.choice(sorted(zpower.CRYSTAL)) + "_TERA_SHARD"
    story.inventory[item] = story.inventory.get(item, 0) + n
    return _back(game, ["Announcer: And the winner of the Academy Ace Tournament is... %s!" % game.player_name,
                        "Receptionist: Congratulations! Here's your prize!",
                        "%s received %s%s!" % (game.player_name, "" if n == 1 else "%d " % n, item.replace("_", " ").title())] + ribbon)
