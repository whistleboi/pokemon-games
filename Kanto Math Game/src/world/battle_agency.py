"""Festival Plaza's Battle Agency (Ultra Sun / Ultra Moon; Alola gap G11 c, 12-14 - Bulbapedia's Battle Agency page). It
replaces Royal Avenue's old Agency counter. The receptionist stands at the castle gate, and the Agency opens once
Captain Sophocles's trial is cleared.

- You're an agent with a grade (0-50). Every Pokemon in the battle is Lv. 50 + your grade.
- A challenge is three Single Battles in a row, three Pokemon a side, none of them yours. You rent one of the three on the
  screen. The other two are borrowed from plaza visitors (each is borrowing one today), or from a Festival Fan.
- The foes are Battle Tree Trainers (Ultra Moon's sets, alola_tree.json), stronger as your grade climbs. Lose and come back
  the same day, and you face the same Trainers.
- Festival Coins for the wins (5 for taking part), by the game's table. Clear enough challenges and your grade goes up
  (1 a grade to 9, 2 to 19 ... 5 to 49): Rare Candies at the desk. At grade 50 the challenges go on, a Rare Candy each.
- The last challenge before grades 10, 20, 30, 40 and 50 ends with a boss: Sophocles, or, once Team Rainbow Rocket has
  been to the plaza, a copy of Giovanni. Beating one gives a Gold Bottle Cap.
- Episode RR's prologue: Team Rainbow Rocket hacks the plaza and locks everyone's Pokemon. You beat a Grunt here with
  rentals at grade 0, and Sophocles throws them out (festival_plaza.py runs the takeover).
Left out: the Agent Sunglasses (no clothes in this game), battle weather, and the Switcheroo (Exchange) facility.
Kept in festival_plaza's flag, under "agency"."""
import random

from src.world import festival_plaza as fp

TRIAL = "al_sophocles_trial"   # (Captain Sophocles's trial: dev/builders/town_maps/alola.py SOPHOCLES_DONE)
RR_ON = "al_plaza_rr"          # (Team Rainbow Rocket in the plaza: the takeover, the Grunt at the gate)
RR_DONE = "al_rr_plaza"        # (the Grunt beaten, the Rockets thrown out)
TOP = 50
BOSS_GRADES = (9, 19, 29, 39, 49)
BATTLES = 3
FAN = "Festival Fan"
# (the visitors round the ring: dev/builders/town_maps/alola_gaps.py _FP_GUESTS, in the same order)
VISITORS = ["Tourist Alana", "Leilani", "Keoni", "Malia", "Kai", "Nalu", "Iolana", "Makoa", "Pua", "Ikaika"]

# The bosses' sets (Bulbapedia's Battle Agency page): (species, moves, item, nature, EVs) - three of the ten in a battle
_E = lambda **k: {s: v for s, v in (("HP", k.get("hp")), ("ATTACK", k.get("atk")), ("DEFENSE", k.get("df")),   # noqa: E731
                                     ("SPATK", k.get("sa")), ("SPDEF", k.get("sd")), ("SPEED", k.get("sp"))) if v}
SOPHOCLES = [(738, ["THUNDERBOLT", "MUD-SHOT", "FLASH-CANNON", "VOLT-SWITCH"], "ELECTRIUM_Z", "MODEST", _E(hp=252, sa=252)),
             (777, ["ZING-ZAP", "NUZZLE", "FELL-STINGER", "POISON-JAB"], "RED_CARD", "ADAMANT", _E(hp=252, atk=252)),
             (466, ["WILD-CHARGE", "EARTHQUAKE", "FIRE-PUNCH", "ICE-PUNCH"], "EXPERT_BELT", "ADAMANT", _E(hp=252, atk=252)),
             (738, ["MUD-SHOT", "THUNDER", "BUG-BUZZ", "GUILLOTINE"], "GROUNDIUM_Z", "MODEST", _E(hp=252, sa=252)),
             (777, ["ENDEAVOR", "ZING-ZAP", "U-TURN", "SPIKY-SHIELD"], "ELECTRIUM_Z", "JOLLY", _E(atk=252, sp=252)),
             (76, ["WILD-CHARGE", "DOUBLE-EDGE", "ROCK-BLAST", "EARTHQUAKE"], "AIR_BALLOON", "BRAVE", _E(hp=252, atk=252)),
             (462, ["THUNDER", "FLASH-CANNON", "MAGNET-RISE", "THUNDER-WAVE"], "BRIGHT_POWDER", "TIMID", _E(sa=252, sp=252)),
             (76, ["ROCK-SLIDE", "EARTHQUAKE", "EXPLOSION", "ROCK-POLISH"], "WEAKNESS_POLICY", "JOLLY", _E(atk=252, sp=252)),
             (462, ["THUNDERBOLT", "FLASH-CANNON", "TRI-ATTACK", "VOLT-SWITCH"], "ASSAULT_VEST", "MODEST", _E(hp=252, sa=252)),
             (466, ["WILD-CHARGE", "FEINT", "ICE-PUNCH", "CROSS-CHOP"], "LIFE_ORB", "ADAMANT", _E(hp=252, atk=252))]
GIOVANNI = [(105, ["BONE-RUSH", "DOUBLE-KICK", "ENDEAVOR", "SMACK-DOWN"], "RED_CARD", "SASSY", _E(hp=252, sd=252)),
            (103, ["PSYSHOCK", "GRASS-KNOT", "LIGHT-SCREEN", "SYNTHESIS"], "PETAYA_BERRY", "MILD", _E(sa=170, sd=170, sp=170)),
            (51, ["FISSURE", "TOXIC", "SUBSTITUTE", "SANDSTORM"], "BRIGHT_POWDER", "TIMID", _E(hp=252, sp=252)),
            (105, ["EARTHQUAKE", "STONE-EDGE", "BRICK-BREAK", "BRUTAL-SWING"], "THICK_CLUB", "JOLLY", _E(atk=252, sp=252)),
            (115, ["FAKE-OUT", "FACADE", "ROCK-SLIDE", "SUCKER-PUNCH"], "KANGASKHANITE", "JOLLY", _E(atk=252, sp=252)),
            (103, ["LEAF-STORM", "PSYCHIC", "SLUDGE-BOMB", "GRASSY-TERRAIN"], "GRASSIUM_Z", "MODEST", _E(hp=252, sa=252)),
            (130, ["DRAGON-DANCE", "WATERFALL", "ICE-FANG", "EARTHQUAKE"], "WACAN_BERRY", "JOLLY", _E(atk=252, sp=252)),
            (59, ["OVERHEAT", "SUNNY-DAY", "SOLAR-BEAM", "EXTREME-SPEED"], "WHITE_HERB", "TIMID", _E(sa=252, sp=252)),
            (115, ["FAKE-OUT", "DOUBLE-EDGE", "EARTHQUAKE", "SUCKER-PUNCH"], "KANGASKHANITE", "JOLLY", _E(atk=252, sp=252)),
            (130, ["DRAGON-DANCE", "WATERFALL", "STONE-EDGE", "CRUNCH"], "GYARADOSITE", "JOLLY", _E(atk=252, sp=252)),
            (59, ["CLOSE-COMBAT", "FLARE-BLITZ", "CRUNCH", "EXTREME-SPEED"], "FIGHTINIUM_Z", "JOLLY", _E(atk=252, sp=252))]
GRUNT = [(20, ["SUPER-FANG", "QUICK-ATTACK", "BITE", "FOCUS-ENERGY"], "ORAN_BERRY", "MODEST", _E(df=252, sa=252)),
         (24, ["POISON-STING", "BITE", "GLARE", "WRAP"], "LUM_BERRY", "MILD", _E(df=252, sa=252)),
         (42, ["SCREECH", "BITE", "WING-ATTACK", "TOXIC"], "ROCKY_HELMET", "QUIET", _E(sa=252, sd=252))]


def needed(grade):
    """Challenges to clear before the next grade: 1 a grade up to 9, 2 to 19 ... 5 to 49."""
    return min(5, grade // 10 + 1)


def coins(grade, wins):
    """Festival Coins for a challenge (Bulbapedia's table): 5 for taking part."""
    return [5, 20 + 5 * grade, 65 + 10 * grade, min(935, 200 + 15 * grade)][max(0, min(BATTLES, wins))]


def open_(story):
    return bool(story.story_flags.get(TRIAL))


def state(story):
    a = fp.state(story).setdefault("agency", {})
    a.setdefault("grade", 0)
    a.setdefault("cleared", 0)   # (challenges cleared at this grade)
    a.setdefault("total", 0)     # (challenges cleared in all: the screen reshuffles after each)
    a.setdefault("bosses", 0)
    a.setdefault("rental", None)
    a.setdefault("mates", [])
    a.setdefault("run", None)
    return a


def level(story):
    return 50 + min(TOP, state(story)["grade"])


def is_boss(story, battle_no):
    a = state(story)
    if battle_no != BATTLES - 1:
        return False
    if a["grade"] >= TOP:   # (grade 50: every fifth challenge)
        return a["total"] % 5 == 4
    return a["grade"] in BOSS_GRADES and a["cleared"] == needed(a["grade"]) - 1


# ---------------------------------------------------------------- the Pokemon to rent
def _sets(game):
    from src.world import battle_tree
    return battle_tree.tree_data(game)["sets"]


def _window(game, grade):
    """Tree set numbers fit for a grade: weaker sets first, the window moving up as the grade climbs (no legends)."""
    from src.world import battle_tree
    data = _sets(game)
    n = len(data)
    lo = int(min(grade, TOP) * n * 0.6 / TOP)
    return [i for i in range(lo, min(n, lo + n // 3)) if int(data[i][0]) not in battle_tree.BANNED]


def rental(game, i):
    pid, moves, held = _sets(game)[int(i)]
    return {"id": int(pid), "moves": list(moves), "held": held}


def name(game, i):
    pid, _m, held = _sets(game)[int(i)]
    from src.world import frontier_rules, hms
    nm = frontier_rules._name(game, pid)
    return "%s (%s)" % (nm, hms.item_name(held)) if held else nm


def screen(game):
    """The three Pokemon on the screen behind the desk: new each day and after each cleared challenge."""
    story = game.story_manager
    a = state(story)
    r = random.Random("screen|%s|%d|%d" % (fp._today(), a["grade"], a["total"]))
    return r.sample(_window(game, a["grade"]), 3)


def visitors(game):
    """What each visitor is borrowing today: [(name, set number)]."""
    a = state(game.story_manager)
    w = _window(game, a["grade"])
    return [(v, random.Random("visitor|%s|%d" % (fp._today(), k)).choice(w)) for k, v in enumerate(VISITORS)]


def fan(game, seed):
    return random.Random("fan|%s|%s" % (fp._today(), seed)).choice(_window(game, 0))


# ---------------------------------------------------------------- the battles
def _boss_info(game, sets, who, sprite, cls, seed):
    r = random.Random(seed)
    picked, kinds = [], set()
    for s in r.sample(sets, len(sets)):
        if s[0] not in kinds:
            picked.append(s)
            kinds.add(s[0])
        if len(picked) == 3:
            break
    return {"name": who, "class": cls, "sprite": sprite, "team": [s[0] for s in picked],
            "team_moves": [s[1] for s in picked], "held": [s[2] for s in picked],
            "team_natures": [s[3] for s in picked], "team_evs": [s[4] for s in picked]}


def foe(game, battle_no):
    """The challenge's battle_no'th opponent (the same all day, for this grade and challenge)."""
    from src.world import battle_tree
    story = game.story_manager
    a = state(story)
    seed = "foe|%s|%d|%d|%d" % (fp._today(), a["grade"], a["total"], battle_no)
    if is_boss(story, battle_no):
        if story.story_flags.get(RR_DONE):
            info = _boss_info(game, GIOVANNI, "Giovanni?", "leader_giovanni.png", "ROCKET_BOSS", seed)
        else:
            info = _boss_info(game, SOPHOCLES, "Sophocles", "sm_sophocles.png", "PKMN_TRAINER", seed)
        info["is_boss_battle"] = True
        return info
    pool = battle_tree.tree_data(game)["trainers"]
    lo = min(a["grade"], TOP) * len(pool) * 3 // (4 * TOP)
    r = random.Random(seed)
    t = r.choice(pool[lo:lo + len(pool) // 4] or pool)
    was = random.getstate()
    random.seed(seed)   # (the Tree's own team draw, made the same all day)
    team, moves, held = battle_tree.tree_team(game, t["sets"], 3)
    random.setstate(was)
    return {"name": t["name"], "class": t["class"], "sprite": t["sprite"], "team": team, "movesets": moves, "held": held}


def _team(game):
    a = state(game.story_manager)
    return [rental(game, a["rental"])] + [rental(game, m["set"]) for m in a["mates"]]


def _fight(game, info, rentals, lv, facility, intro):
    from src.states.overworld.common import _start_event_battle
    info = dict(info, levels=[lv] * len(info["team"]), rewards={"balls": 0},
                battle_options={"rental": rentals, "flat_level": lv, "no_bag": True, "no_xp": True, "no_prize": True},
                _intro_lines=intro)
    intro_state = _start_event_battle(game, game.story_manager.current_area_key, info, None)
    battle = getattr(intro_state, "next_state", None) or intro_state
    battle.facility = facility
    game.change_state(intro_state)


def battle(game, battle_no):
    story = game.story_manager
    a = state(story)
    a["run"] = {"won": battle_no, "day": fp._today()}
    info = foe(game, battle_no)
    words = "Battle %d of %d." % (battle_no + 1, BATTLES)
    if info.get("is_boss_battle"):
        words = ("Sophocles: Surprise! The Agency's top program - me! Let's see what my rentals can do against yours!"
                 if info["name"] == "Sophocles" else "Giovanni?: ...A copy of me, made of data. Even so, I don't lose.")
    _fight(game, info, _team(game), level(story), {"world": "battle_agency", "n": battle_no}, [words])


def after_battle(game, facility, won):
    """(battle.py, a facility battle's end) the next battle, or the challenge's result (lines)."""
    story = game.story_manager
    if facility.get("rr"):
        return rr_after(game, won)
    a = state(story)
    n = int(facility.get("n", 0))
    if won and n + 1 < BATTLES:
        return lambda: battle(game, n + 1)
    wins = n + 1 if won else n
    boss = won and is_boss(story, n)
    a["run"] = None
    lines = ["%d win%s out of %d." % (wins, "" if wins == 1 else "s", BATTLES)] + fp.pay(story, coins(a["grade"], wins))
    if not won:
        return lines + ["Receptionist: Come back and try again! Today's opponents will be waiting."]
    a["total"] += 1
    if boss:
        a["bosses"] += 1
        fp._give(story, "GOLD_BOTTLE_CAP")
        lines.append("You beat the boss program! The receptionist gave you a Gold Bottle Cap.")
    if a["grade"] >= TOP:
        fp._give(story, "RARE_CANDY")
        return lines + ["Receptionist: Another challenge cleared - here's a Rare Candy, agent!"]
    a["cleared"] += 1
    if a["cleared"] >= needed(a["grade"]):
        a["grade"] += 1
        a["cleared"] = 0
        a["rental"], a["mates"] = None, []
        candy = 5 if a["grade"] >= TOP else 1 if a["grade"] <= 9 else 2
        fp._give(story, "RARE_CANDY", candy)
        lines += ["Your agent grade went up to %d! Your rentals go back - choose a new team next time." % a["grade"],
                  "The receptionist gave you %s!" % ("a Rare Candy" if candy == 1 else "%d Rare Candies" % candy)]
    return lines


# ---------------------------------------------------------------- the desk ({"world": "festival_plaza", "agency": True})
RULES = ["Receptionist: Here you battle as an agent, with Pokemon that aren't your own - three battles in a row.",
         "Receptionist: Rent one Pokemon from the screen, and invite two visitors to lend you theirs.",
         "Receptionist: Every Pokemon is Lv. 50 plus your grade. Clear challenges and your grade goes up!"]


def desk(state_, show):
    game, story = state_.game, state_.game.story_manager
    from src.states.overworld.common import _say_then
    from src.states.systems.pick_list import PickListState
    if not open_(story):
        show(["Receptionist: The Battle Agency opens to Trainers who've cleared Captain Sophocles's trial. See you then!"])
        return
    a = state(story)

    def pick(title, rows, done):
        game.change_state(PickListState(game, state_, title, rows, done))

    def go():
        battle(game, 0)

    def mates(chosen):
        taken = [m["name"] for m in chosen]
        if len(chosen) == 2:
            a["mates"] = chosen
            return _say_then(state_, ["Receptionist: Your team: %s." % ", ".join(
                [name(game, a["rental"])] + ["%s's %s" % (m["name"], name(game, m["set"])) for m in chosen]),
                "Receptionist: Good luck, agent!"], go)
        rows = [("%s: %s" % (v, name(game, i)), {"name": v, "set": i}) for v, i in visitors(game) if v not in taken]
        rows.append(("A %s" % FAN, {"name": FAN, "set": fan(game, len(chosen) + len(taken) * 7)}))

        def chose(m):
            if m is None:
                return
            mates(chosen + [m])
        pick("INVITE A TEAMMATE (%d of 2)" % (len(chosen) + 1), rows, chose)

    def rent():
        def chose(i):
            if i is None:
                return
            a["rental"] = i
            mates([])
        pick("RENT A POKEMON (GRADE %d)" % a["grade"], [(name(game, i), i) for i in screen(game)], chose)

    def menu(v):
        if v == "go":
            go()
        elif v == "new" or (v == "start" and a["rental"] is None):
            rent()
        elif v == "start":
            go()
        elif v == "rules":
            show(RULES)

    head = ["Receptionist: Welcome to the Battle Agency, agent! Grade %d - %d of %d challenges cleared." % (
        a["grade"], a["cleared"], needed(a["grade"])) if a["grade"] < TOP else
        "Receptionist: Welcome back, top agent! Grade %d." % a["grade"]]
    rows = ([("Battle with this team", "go"), ("Choose a new team", "new")] if a["rental"] is not None and len(a["mates"]) == 2
            else [("Take a challenge", "start")]) + [("How it works", "rules"), ("No thanks", None)]
    _say_then(state_, head, lambda: pick("BATTLE AGENCY", rows, menu))


# ---------------------------------------------------------------- Episode RR's Grunt
def rr_fight(state_, show):
    """The Grunt at the gate: rent one of three, two Festival Fans beside you, all at Lv. 50."""
    game, story = state_.game, state_.game.story_manager
    from src.states.overworld.common import _say_then
    from src.states.systems.pick_list import PickListState
    offer = random.Random("rr|screen|%s" % fp._today()).sample(_window(game, 0), 3)

    def chose(i):
        if i is None:
            return
        fans = [fan(game, "rr1"), fan(game, "rr2")]
        info = _boss_info(game, GRUNT, "Team Rainbow Rocket Grunt", "rocket_grunt_m.png", "ROCKET", "rr|%s" % fp._today())
        _fight(game, info, [rental(game, i)] + [rental(game, f) for f in fans], 50, {"world": "battle_agency", "rr": True},
               ["Grunt: Rentals, huh? Fine - you'll lose with somebody else's Pokemon, then!"])
    _say_then(state_, ["Grunt: Nobody can use their own Pokemon in here now. That's the patch, kid!",
                       "Sophocles: The Battle Agency still works! Rent a Pokemon - two Festival Fans will lend you theirs."],
              lambda: game.change_state(PickListState(game, state_, "RENT A POKEMON", [(name(game, i), i) for i in offer], chose)))


def rr_after(game, won):
    story = game.story_manager
    if not won:
        return ["Grunt: Ha! Told you. This plaza's ours!", "Sophocles: Don't give up - rent another and try again!"]
    flags = story.story_flags
    flags.pop(RR_ON, None)
    flags[RR_DONE] = True
    fp._give(story, "EJECT_BUTTON")
    return ["Grunt: No way... beaten by rentals?!",
            "Sophocles: Got it! Admin access is mine again - and you lot are banned! Out!",
            "(The Team Rainbow Rocket Grunts vanish from the plaza.)",
            "Sophocles: Phew... They kept the castle's new look, though. I can change it back any time - just ask.",
            "Sophocles: Thanks for buying me the time. Take this!",
            "%s received an Eject Button!" % getattr(game, "player_name", "You")]
