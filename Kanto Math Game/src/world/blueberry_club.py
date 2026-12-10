"""Blueberry Academy's League Club (The Indigo Disk, D3-B/D3-D/D3-E, 12-10; Jordan's picks: Blueberry Quests earn BP, BP buys
the Club Room's upgrades that change play - the cosmetic ones are shut, on Paldea's final-pass list). A region hook:
    {"world": "blueberry_club", "club_pc": true}   the Club Room's computer, as in Scarlet's (common/clubroom_pc):
        - send BP to the Science Club for a biome's upgrade (3,000 BP each, Scarlet's price): the Pokemon IGN's Blueberry
          Pokedex lists "once environment is upgraded" come to that biome (dlc_area_data.json "upgrades": flag
          pd_bb_up_<biome>, src/world/version_pools.py); a cave's upgrade comes with the biome over it
        - invite a special coach (200 BP each): Paldea's people come to the Club Room to battle you (doubles, their
          su2_bukatu_* teams from Scarlet's file: paldea.py's D3-E); with 10 invited, Director Cyrano comes too
    {"world": "blueberry_club", "bp_shop": key}    a BP counter (battle_points.SHOPS: "sv_blueberry", the School Store;
                                                   "sv_blueberry_tms", the Club Room's TM seller - the Indigo Disk's TMs)
    {"world": "blueberry_club", "bbq": true}       the BBQ board: Blueberry Quests (below)
Conditions ("world:blueberry_club:<arg>"): "coaches10" (ten coaches invited: Cyrano's).

Blueberry Quests (BBQs; Scarlet's solo quests, from the phone - here a board in the Entrance Hall and the Club Room): three
at a time, each a count of something done since you took it (src/world/feats.py's counts, in the region you're in:
Pokemon caught - of a type too - trainers beaten, steps, evolutions); a finished one pays its BP when you next look at
the board and a new one takes its place. Our quests and pay (Scarlet's are its own; Paldea's final-pass list): enough
over a few hours' play for the four biome upgrades (12,000 BP), the coaches and the TMs."""
import random

UPGRADES = [   # (flag, name, BP): Scarlet's price, 3,000 BP each
    ("pd_bb_up_savanna_biome", "Savanna Biome", 3000),
    ("pd_bb_up_coastal_biome", "Coastal Biome", 3000),
    ("pd_bb_up_canyon_biome", "Canyon Biome", 3000),
    ("pd_bb_up_polar_biome", "Polar Biome", 3000),
]
COACH_BP = 200
# The special coaches (Scarlet's ClubNpcTradeList; the 23 with a su2_bukatu_* team in the file - the rest are on the
# final-pass list): (key, name, team id - or {player's starter: team id} - battle picture)
COACHES = [
    ("nemona", "Nemona", {"906": "su2_bukatu_nemo_kusa", "909": "su2_bukatu_nemo_honoo", "912": "su2_bukatu_nemo_mizu"}, "nemona.png"),
    ("arven", "Arven", "su2_bukatu_pepa", "arven.png"),
    ("penny", "Penny", "su2_bukatu_botan", "penny.png"),
    ("clavell", "Clavell", {"906": "su2_bukatu_claver_kusa", "909": "su2_bukatu_claver_honoo", "912": "su2_bukatu_claver_mizu"}, "clavell.png"),
    ("geeta", "Geeta", "su2_bukatu_omodaka", "geeta.png"),
    ("katy", "Katy", "su2_bukatu_mushi", "katy.png"),
    ("brassius", "Brassius", "su2_bukatu_kusa", "brassius.png"),
    ("iono", "Iono", "su2_bukatu_denki", "iono.png"),
    ("kofu", "Kofu", "su2_bukatu_mizu", "kofu.png"),
    ("larry", "Larry", "su2_bukatu_hikou", "larry.png"),
    ("ryme", "Ryme", "su2_bukatu_ghost", "ryme.png"),
    ("tulip", "Tulip", "su2_bukatu_esper", "tulip.png"),
    ("grusha", "Grusha", "su2_bukatu_Koori", "grusha.png"),
    ("rika", "Rika", "su2_bukatu_zimen", "rika.png"),
    ("poppy", "Poppy", "su2_bukatu_hagane", "poppy.png"),
    ("hassel", "Hassel", "su2_bukatu_doragon", "hassel.png"),
    ("jacq", "Jacq", "su2_bukatu_zinia", "jacq.png"),
    ("dendra", "Dendra", "su2_bukatu_kihada", "dendra.png"),
    ("miriam", "Miriam", "su2_bukatu_mimoza", "miriam.png"),
    ("raifort", "Raifort", "su2_bukatu_rehool", "raifort.png"),
    ("saguaro", "Saguaro", "su2_bukatu_sawaro", "saguaro.png"),
    ("salvatore", "Salvatore", "su2_bukatu_seizi", "salvatore.png"),
    ("tyme", "Tyme", "su2_bukatu_time", "tyme.png"),
]
TYPES = ["NORMAL", "FIRE", "WATER", "GRASS", "ELECTRIC", "ICE", "FIGHTING", "POISON", "GROUND", "FLYING", "PSYCHIC", "BUG",
         "ROCK", "GHOST", "DRAGON", "DARK", "STEEL", "FAIRY"]
QUESTS = ([("caught", "Catch %d Pokemon", n, bp) for n, bp in ((3, 250), (6, 450), (10, 700))]
          + [("caught_" + t, "Catch %%d %s-type Pokemon" % t.title(), n, bp) for t in TYPES for n, bp in ((1, 200), (3, 500))]
          + [("trainers", "Win %d battles against trainers", n, bp) for n, bp in ((2, 300), (5, 650))]
          + [("steps", "Walk %d steps", n, bp) for n, bp in ((1500, 250), (4000, 550))]
          + [("evolved", "Evolve %d Pokemon", n, bp) for n, bp in ((1, 300), (2, 550))])
ACTIVE = 3


AFTER_MOCHI = {"nemona", "arven", "penny"}   # (Scarlet: your Paldea friends join the club only after the epilogue, Mochi Mayhem -
                                            #  pd_mochi_done, paldea.py D5-C)


def ready(story, key):
    """Can this coach be invited yet?"""
    return key not in AFTER_MOCHI or bool(story.story_flags.get("pd_mochi_done"))


def coach_flag(key):
    return "pd_bb_coach_" + key


def invited(story):
    return [k for k, *_ in COACHES if story.story_flags.get(coach_flag(k))]


def condition(story, arg):
    if arg == "coaches10":
        return len(invited(story)) >= 10
    return False


def event(state, ev, lines, show):
    game = state.game
    if ev.get("bp_shop"):
        from src.states.game_corner import BPShopState
        return game.change_state(BPShopState(game, state, ev["bp_shop"]))
    if ev.get("club_pc"):
        return _club_pc(state, show)
    if ev.get("bbq"):
        return _bbq_board(state, show)
    if lines:
        show(lines)


def buy(story, flag):
    """Spend the BP for one upgrade. Returns a line to show."""
    from src.world import battle_points as bpl
    name, cost = next((n, c) for f, n, c in UPGRADES if f == flag)
    if story.story_flags.get(flag):
        return f"The {name} has had its upgrade already."
    if bpl.bp(story) < cost:
        return f"The {name}'s upgrade needs {cost} BP. You have {bpl.bp(story)}."
    bpl.add_bp(story, -cost)
    story.story_flags[flag] = True
    return f"You sent {cost} BP to the Science Club. New Pokemon will come to the {name}! You have {bpl.bp(story)} BP left."


def invite(story, key):
    """Spend the BP to invite one coach. Returns a line to show."""
    from src.world import battle_points as bpl
    name = next(n for k, n, *_ in COACHES if k == key)
    if story.story_flags.get(coach_flag(key)):
        return f"{name} is a coach at the club already."
    if not ready(story, key):
        return f"{name} is busy back in Paldea for now."
    if bpl.bp(story) < COACH_BP:
        return f"Inviting {name} needs {COACH_BP} BP. You have {bpl.bp(story)}."
    was = len(invited(story))
    bpl.add_bp(story, -COACH_BP)
    story.story_flags[coach_flag(key)] = True
    out = f"You sent {COACH_BP} BP. {name} will come to the Club Room as a special coach! You have {bpl.bp(story)} BP left."
    if was < 10 <= was + 1:
        out += " ...Someone else wants to visit the Club Room, too."
    return out


def _club_pc(state, show):
    from src.world import battle_points as bpl
    from src.states.systems.pick_list import PickListState
    game = state.game
    story = game.story_manager

    def top(v):
        game.change_state(state)
        if v == "up":
            return _upgrades(state, show)
        if v == "coach":
            return _coaches(state, show)
        show(["(You log off the club's computer.)"])
    game.change_state(PickListState(game, state, f"LEAGUE CLUB - {bpl.bp(story)} BP",
                                    [("Upgrade a biome (Science Club)", "up"), ("Invite a special coach", "coach")], top))


def _upgrades(state, show):
    from src.world import battle_points as bpl
    from src.states.systems.pick_list import PickListState
    game = state.game
    story = game.story_manager
    rows = [(f"{name}: new Pokemon - {'done' if story.story_flags.get(flag) else str(cost) + ' BP'}", flag)
            for flag, name, cost in UPGRADES]

    def chose(flag):
        game.change_state(state)
        if flag is None:
            return show(["(You log off the club's computer.)"])
        show([buy(story, flag)])
    game.change_state(PickListState(game, state, f"BIOME UPGRADES - {bpl.bp(story)} BP", rows, chose))


def _coaches(state, show):
    from src.world import battle_points as bpl
    from src.states.systems.pick_list import PickListState
    game = state.game
    story = game.story_manager
    rows = [(f"{name}: {'coaching' if story.story_flags.get(coach_flag(k)) else (str(COACH_BP) + ' BP' if ready(story, k) else 'not yet')}", k)
            for k, name, *_ in COACHES]

    def chose(k):
        game.change_state(state)
        if k is None:
            return show(["(You log off the club's computer.)"])
        show([invite(story, k)])
    game.change_state(PickListState(game, state, f"SPECIAL COACHES - {bpl.bp(story)} BP ({len(invited(story))} invited)", rows, chose))


# ------------------------------------------------------------------ Blueberry Quests
def _counts(story, region):
    return (getattr(story, "feat_counts", None) or {}).get(region) or {}


def _region(story):
    try:
        return str(story.get_current_region() or "PALDEA")
    except Exception:
        return "PALDEA"


def _new_quest(story, rng, taken):
    region = _region(story)
    pool = [q for q in QUESTS if q[0] not in taken]
    kind, text, goal, bp = rng.choice(pool)
    return {"kind": kind, "text": text % goal, "goal": goal, "bp": bp, "region": region,
            "from": int(_counts(story, region).get(kind, 0))}


def progress(story, q):
    return max(0, int(_counts(story, q["region"]).get(q["kind"], 0)) - int(q["from"]))


def quests(story):
    """Your three quests: {"active": [...], "done": n} (kept in story_flags["pd_bbq"])."""
    data = story.story_flags.get("pd_bbq")
    if not isinstance(data, dict):
        data = story.story_flags["pd_bbq"] = {"active": [], "done": 0}
    rng = random.Random()
    while len(data["active"]) < ACTIVE:
        data["active"].append(_new_quest(story, rng, {q["kind"] for q in data["active"]}))
    return data


def claim(story):
    """Pay every finished quest and put new ones in their place. Returns the lines to show."""
    from src.world import battle_points as bpl
    data = quests(story)
    lines, keep = [], []
    for q in data["active"]:
        if progress(story, q) >= q["goal"]:
            bpl.add_bp(story, q["bp"])
            data["done"] = int(data.get("done", 0)) + 1
            lines.append(f"Quest complete: {q['text']}! You got {q['bp']} BP.")
        else:
            keep.append(q)
    data["active"] = keep
    quests(story)
    if lines:
        lines.append(f"You have {bpl.bp(story)} BP.")
    return lines


def swap(story, i):
    data = quests(story)
    if 0 <= i < len(data["active"]):
        old = data["active"].pop(i)
        data["active"].insert(i, _new_quest(story, random.Random(), {q["kind"] for q in data["active"]} | {old["kind"]}))


def _bbq_board(state, show):
    from src.world import battle_points as bpl
    from src.states.systems.pick_list import PickListState
    game = state.game
    story = game.story_manager
    paid = claim(story)

    def board():
        data = quests(story)
        rows = [(f"{q['text']} ({min(progress(story, q), q['goal'])}/{q['goal']}) - {q['bp']} BP", i)
                for i, q in enumerate(data["active"])]

        def chose(i):
            game.change_state(state)
            if i is None:
                return show(["(Blueberry Quests: finish one, then come back to the board for your BP.)"])
            from src.states.systems.pick_list import PickListState as _P

            def sure(v):
                game.change_state(state)
                if v == "swap":
                    swap(story, i)
                    return board()
                show(["(You keep that quest.)"])
            game.change_state(_P(game, state, "SWAP THIS QUEST FOR ANOTHER?", [("Swap it", "swap"), ("Keep it", "keep")], sure))
        game.change_state(PickListState(game, state, f"BLUEBERRY QUESTS - {bpl.bp(story)} BP ({data.get('done', 0)} done)", rows, chose))
    if paid:
        from src.states.overworld.common import _say_then
        return _say_then(state, paid, board)
    board()
