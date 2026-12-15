"""Wyndon's Battle Tower as Sword / Shield have it (Galar G4, 12-14 - Bulbapedia's Battle Tower (Galar) page).

- Single and Double Battles each have their own rank: eleven ranks (1-10, then MAX) in five tiers (Beginner, Poke Ball,
  Great Ball, Ultra Ball, Master Ball). Wins move you up (2, 2, 2, 3, 3, 3, 4, 4, 4, 6 to leave each rank); a loss never
  takes a rank away - you simply try again.
- Flat Rules: every Pokemon battles at Lv. 50 (yours above it for that battle only: the battle option "level_cap").
- 2 BP for every win; each rank reached pays its own rewards (Rare Candies, Bottle Caps, Mints, an Ability Capsule, a Gold
  Bottle Cap at MAX), and so do the win counts (PP Up at 10 ... a Lansat Berry at 100, then every 100 from 200).
- Leon is the last battle before each new tier, with Charizard (it Gigantamaxes at once) and a team drawn from that tier's
  roster; at MAX he comes back every tenth win. The first time he's beaten: his rare League Card.
- The receptionist on the right lends rental teams (three for singles, two for doubles - Mr. Al Rent's, Lv. 50).
The other trainers are still the Frontier's Gen IV sets (frontier.py next_plain), harder as the tier goes up.
Kept in the story flag "gl_tower": {"singles": {...}, "doubles": {...}, "rental": None or a team's name}."""
import random

FLAG = "gl_tower"
FORMATS = {"singles": "gtower", "doubles": "gtower2"}
TIERS = ["Beginner", "Poke Ball", "Great Ball", "Ultra Ball", "Master Ball"]
NEED = [2, 2, 2, 3, 3, 3, 4, 4, 4, 6]          # (wins to leave rank 1, 2, ... 10)
MAX_RANK = 11
TIER_OF = {1: 0, 2: 0, 3: 0, 4: 1, 5: 1, 6: 1, 7: 2, 8: 2, 9: 2, 10: 3, 11: 4}
BP_WIN = 2
# Reaching each rank (2 .. MAX): (BP, Rare Candies, Bottle Caps, Mints, Ability Capsules, Gold Bottle Caps)
RANK_PRIZES = {2: (3, 1, 0, 0, 0, 0), 3: (3, 1, 0, 0, 0, 0), 4: (5, 2, 1, 1, 0, 0), 5: (5, 2, 0, 1, 0, 0),
               6: (5, 2, 0, 1, 0, 0), 7: (10, 3, 1, 1, 0, 0), 8: (10, 3, 0, 1, 0, 0), 9: (10, 3, 0, 1, 0, 0),
               10: (20, 5, 2, 1, 1, 0), 11: (50, 10, 3, 1, 1, 1)}
# Win counts in a format: once at these, then every 100 from the second number
MILESTONES = [(10, None, "PP_UP"), (20, 210, "MINT"), (30, 230, "BOTTLE_CAP"), (40, 220, "PP_MAX"),
              (50, 275, "GOLD_BOTTLE_CAP"), (100, 250, "LANSAT_BERRY"), (None, 200, "STARF_BERRY"),
              (None, 240, "ABILITY_CAPSULE")]

_SP = {"Charizard": 6, "Rhyperior": 464, "Seismitoad": 537, "Haxorus": 612, "Aegislash": 681, "Rillaboom": 812,
       "Cinderace": 815, "Inteleon": 818, "Mr. Rime": 866, "Dragapult": 887, "Gengar": 94, "Togekiss": 468, "Gyarados": 130,
       "Kommo-o": 784, "Falinks": 870, "Tyranitar": 248, "Duraludon": 884, "Grimmsnarl": 861, "Snorlax": 143,
       "Mimikyu": 778, "Rotom": 479, "Hippowdon": 450, "Pelipper": 279, "Ludicolo": 272, "Barraskewda": 847,
       "Raichu": 26, "Ferrothorn": 598, "Lucario": 448, "Oranguru": 765, "Hatterene": 858, "Torkoal": 324,
       "Dhelmise": 781, "Copperajah": 879}


def _key(s, sep):
    return s.upper().replace("'", "").replace(".", "").replace(" ", sep).replace("-", sep)


def _set(line):
    """"Species|Item|move|move|move|move" -> {"id", "held", "moves"}."""
    sp, item, *moves = line.split("|")
    return {"id": _SP[sp], "held": _key(item, "_"), "moves": [_key(m, "-") for m in moves]}


# Leon's rosters by tier (Bulbapedia): Charizard always, the rest drawn at random
LEON = [[_set(s) for s in t.split(";")] for t in (
    "Charizard|Charti Berry|Fire Pledge|Dragon Pulse|Air Slash|Will-O-Wisp;Rhyperior|Weakness Policy|Rock Polish|Rock Blast|"
    "Earthquake|Dragon Rush;Seismitoad|Damp Rock|Rain Dance|Weather Ball|Mud Shot|Gastro Acid;Haxorus|Scope Lens|Breaking "
    "Swipe|Rock Slide|Leer|Snarl;Aegislash|Sitrus Berry|King's Shield|Swords Dance|Shadow Sneak|Iron Head;Rillaboom|Assault "
    "Vest|Grass Pledge|Earth Power|Focus Blast|Snarl;Cinderace|Choice Scarf|Fire Pledge|Shadow Ball|Focus Blast|Electro Ball;"
    "Inteleon|Expert Belt|Water Pledge|Shadow Ball|Blizzard|Mud Shot;Mr. Rime|Rocky Helmet|Fake Out|Slack Off|Freeze-Dry|"
    "Psychic",
    "Charizard|Charti Berry|Heat Wave|Dragon Pulse|Air Slash|Protect;Rhyperior|Weakness Policy|Rock Polish|Rock Blast|"
    "Earthquake|Dragon Rush;Rhyperior|Passho Berry|Rock Slide|High Horsepower|Ice Punch|Protect;Seismitoad|Damp Rock|Rain "
    "Dance|Weather Ball|Mud Shot|Gastro Acid;Seismitoad|Big Root|Toxic|Bounce|Protect|Drain Punch;Haxorus|Lum Berry|Attract|"
    "Outrage|Earthquake|Poison Jab;Haxorus|Scope Lens|Breaking Swipe|Rock Slide|Leer|Snarl;Aegislash|Assault Vest|Shadow "
    "Sneak|Sacred Sword|Shadow Ball|Flash Cannon;Aegislash|Sitrus Berry|King's Shield|Swords Dance|Shadow Sneak|Iron Head;"
    "Rillaboom|Assault Vest|Grass Pledge|Earth Power|Focus Blast|Snarl;Rillaboom|Leftovers|Protect|Drain Punch|Swords Dance|"
    "Leech Seed;Cinderace|Choice Scarf|Fire Pledge|Shadow Ball|Focus Blast|Electro Ball;Cinderace|Focus Sash|Blaze Kick|"
    "Feint|Focus Energy|Sucker Punch;Inteleon|Expert Belt|Water Pledge|Shadow Ball|Blizzard|Mud Shot;Inteleon|Bright Powder|"
    "Muddy Water|Shadow Ball|Baton Pass|Double Team;Mr. Rime|Terrain Extender|Icy Wind|Dazzling Gleam|Psychic|Psychic "
    "Terrain;Mr. Rime|Rocky Helmet|Fake Out|Slack Off|Freeze-Dry|Psychic",
    "Charizard|Charti Berry|Fire Pledge|Dragon Pulse|Air Slash|Protect;Rhyperior|Passho Berry|Rock Slide|High Horsepower|"
    "Ice Punch|Protect;Rhyperior|Rindo Berry|Rock Slide|High Horsepower|Thunder Punch|Protect;Seismitoad|Big Root|Toxic|"
    "Bounce|Protect|Drain Punch;Seismitoad|Rindo Berry|Sludge Wave|Muddy Water|Focus Blast|Earth Power;Haxorus|Lum Berry|"
    "Attract|Outrage|Earthquake|Poison Jab;Haxorus|Focus Sash|Dragon Dance|Dual Chop|Reversal|Rock Slide;Aegislash|Weakness "
    "Policy|King's Shield|Shadow Ball|Flash Cannon|Air Slash;Aegislash|Assault Vest|Shadow Sneak|Sacred Sword|Shadow Ball|"
    "Flash Cannon;Rillaboom|Leftovers|Protect|Drain Punch|Swords Dance|Leech Seed;Rillaboom|Life Orb|Drum Beating|High "
    "Horsepower|Darkest Lariat|Body Slam;Cinderace|Focus Sash|Blaze Kick|Feint|Focus Energy|Sucker Punch;Cinderace|King's "
    "Rock|Double Kick|Fire Fang|Zen Headbutt|Iron Head;Inteleon|Bright Powder|Muddy Water|Shadow Ball|Baton Pass|Double "
    "Team;Inteleon|Assault Vest|Sucker Punch|Waterfall|Icicle Spear|Fell Stinger;Mr. Rime|Life Orb|Fake Out|Ice Shard|Sucker "
    "Punch|Zen Headbutt;Mr. Rime|Terrain Extender|Icy Wind|Dazzling Gleam|Psychic|Psychic Terrain;Dragapult|Liechi Berry|"
    "Dragon Darts|Psychic Fangs|Sucker Punch|Acrobatics",
    "Charizard|Charti Berry|Heat Wave|Solar Beam|Hurricane|Hyper Beam;Rhyperior|Rindo Berry|Rock Slide|High Horsepower|"
    "Thunder Punch|Protect;Rhyperior|Assault Vest|Earthquake|Stone Edge|Avalanche|Hammer Arm;Seismitoad|Rindo Berry|Sludge "
    "Wave|Muddy Water|Focus Blast|Earth Power;Seismitoad|Life Orb|Liquidation|Power Whip|Earthquake|Drain Punch;Haxorus|"
    "Focus Sash|Dragon Dance|Dual Chop|Reversal|Rock Slide;Haxorus|Life Orb|First Impression|Dual Chop|Close Combat|Poison "
    "Jab;Aegislash|Life Orb|King's Shield|Shadow Sneak|Psycho Cut|Sacred Sword;Aegislash|Weakness Policy|King's Shield|"
    "Shadow Ball|Flash Cannon|Air Slash;Rillaboom|Life Orb|Drum Beating|High Horsepower|Darkest Lariat|Body Slam;Rillaboom|"
    "Eject Pack|Wood Hammer|U-turn|Superpower|Fake Out;Cinderace|King's Rock|Double Kick|Fire Fang|Zen Headbutt|Iron Head;"
    "Cinderace|Life Orb|Double-Edge|Pyro Ball|High Jump Kick|Sucker Punch;Inteleon|Assault Vest|Sucker Punch|Waterfall|"
    "Icicle Spear|Fell Stinger;Inteleon|Focus Sash|Snipe Shot|Air Slash|Dark Pulse|Focus Energy;Mr. Rime|Expert Belt|Grass "
    "Knot|Psychic|Blizzard|Thunder;Mr. Rime|Life Orb|Fake Out|Ice Shard|Sucker Punch|Zen Headbutt;Dragapult|Eject Button|"
    "Draco Meteor|Scald|Shadow Ball|U-turn;Dragapult|Liechi Berry|Dragon Darts|Psychic Fangs|Sucker Punch|Acrobatics",
    "Charizard|Charti Berry|Fire Blast|Solar Beam|Hurricane|Weather Ball;Rhyperior|Weakness Policy|Rock Polish|Rock Blast|"
    "Earthquake|Dragon Rush;Rhyperior|Assault Vest|Earthquake|Stone Edge|Avalanche|Hammer Arm;Seismitoad|Life Orb|"
    "Liquidation|Power Whip|Earthquake|Drain Punch;Seismitoad|Rindo Berry|Sludge Wave|Muddy Water|Focus Blast|Earth Power;"
    "Haxorus|Life Orb|First Impression|Dual Chop|Close Combat|Poison Jab;Haxorus|Focus Sash|Dragon Dance|Dual Chop|Reversal|"
    "Rock Slide;Aegislash|Life Orb|King's Shield|Shadow Sneak|Psycho Cut|Sacred Sword;Aegislash|Sitrus Berry|King's Shield|"
    "Swords Dance|Shadow Sneak|Iron Head;Rillaboom|Eject Pack|Wood Hammer|U-turn|Superpower|Fake Out;Rillaboom|Life Orb|Drum "
    "Beating|High Horsepower|Darkest Lariat|Body Slam;Cinderace|Life Orb|Double-Edge|Pyro Ball|High Jump Kick|Sucker Punch;"
    "Cinderace|Choice Scarf|Fire Pledge|Shadow Ball|Focus Blast|Electro Ball;Inteleon|Focus Sash|Snipe Shot|Air Slash|Dark "
    "Pulse|Focus Energy;Inteleon|Expert Belt|Water Pledge|Shadow Ball|Blizzard|Mud Shot;Mr. Rime|Expert Belt|Grass Knot|"
    "Psychic|Blizzard|Thunder;Mr. Rime|Rocky Helmet|Fake Out|Slack Off|Freeze-Dry|Psychic;Dragapult|Liechi Berry|Dragon "
    "Darts|Psychic Fangs|Sucker Punch|Acrobatics;Dragapult|Eject Button|Draco Meteor|Scald|Shadow Ball|U-turn")]

# The rental desk's teams (Mr. Al Rent's, Lv. 50): (name, format, blurb, six sets). Rotom is the Heat Rotom's set on a
# plain Rotom (rentals come in their base form here).
RENTALS = [
    ("Basic Team", "singles", "A simple team built round three Pokemon close to every Galarian's heart.",
     "Rillaboom|Sitrus Berry|Drum Beating|Wood Hammer|Superpower|Earthquake;Cinderace|Life Orb|Pyro Ball|Zen Headbutt|Gunk "
     "Shot|Iron Head;Inteleon|Blunder Policy|Snipe Shot|Hydro Pump|Blizzard|Shadow Ball;Gengar|Focus Sash|Shadow Ball|Sludge "
     "Wave|Dazzling Gleam|Destiny Bond;Haxorus|Lum Berry|Outrage|Earthquake|Poison Jab|Dragon Dance;Togekiss|Expert Belt|Air "
     "Slash|Dazzling Gleam|Flamethrower|Nasty Plot"),
    ("Skill Team", "singles", "Stat boosts galore - send out Duraludon first for Reflect or Light Screen.",
     "Gyarados|Wacan Berry|Waterfall|Ice Fang|Earthquake|Dragon Dance;Kommo-o|Sitrus Berry|Clanging Scales|Flash Cannon|"
     "Flamethrower|Clangorous Soul;Falinks|Focus Sash|No Retreat|Megahorn|Close Combat|Throat Chop;Tyranitar|Chople Berry|"
     "Stone Edge|Crunch|Low Kick|Dragon Dance;Duraludon|Light Clay|Stealth Rock|Light Screen|Reflect|Steel Beam;Grimmsnarl|"
     "Leftovers|Darkest Lariat|Spirit Break|Drain Punch|Bulk Up"),
    ("Tough Team", "singles", "Heavy hitters - use their status moves wisely and you'll get out of any sticky spot.",
     "Snorlax|Sitrus Berry|Double-Edge|Earthquake|Curse|Recycle;Dragapult|White Herb|Dragon Darts|Phantom Force|Draco Meteor|"
     "U-turn;Mimikyu|Life Orb|Shadow Claw|Play Rough|Swords Dance|Shadow Sneak;Rotom|Choice Scarf|Overheat|Volt Switch|"
     "Will-O-Wisp|Trick;Hippowdon|Rocky Helmet|Earthquake|Ice Fang|Yawn|Slack Off;Aegislash|Leftovers|Shadow Ball|Shadow "
     "Sneak|King's Shield|Brick Break"),
    ("Rain Team", "doubles", "Send out Pelipper first to start the rain, and the rest of the team takes off.",
     "Pelipper|Focus Sash|Hurricane|Scald|Tailwind|Protect;Ludicolo|Assault Vest|Energy Ball|Scald|Ice Beam|Fake Out;"
     "Barraskewda|Life Orb|Liquidation|Close Combat|Poison Jab|Protect;Raichu|Bright Powder|Fake Out|Thunder|Encore|Feint;"
     "Ferrothorn|Choice Band|Power Whip|Gyro Ball|Iron Head|Toxic;Seismitoad|Rindo Berry|Hydro Pump|Sludge Bomb|Earth Power|"
     "Muddy Water"),
    ("Slow Team", "doubles", "Slow and bulky - until Trick Room turns it round. Hurry into a Trick Room!",
     "Lucario|Choice Scarf|Final Gambit|Crunch|Close Combat|Quick Guard;Oranguru|Room Service|Trick Room|Instruct|Psychic|"
     "Protect;Hatterene|Mental Herb|Trick Room|Psychic|Mystical Fire|Protect;Torkoal|Charcoal|Eruption|Heat Wave|Solar Beam|"
     "Protect;Dhelmise|Iron Ball|Gyro Ball|Phantom Force|Power Whip|Protect;Copperajah|Life Orb|Iron Head|High Horsepower|"
     "Power Whip|Protect"),
]
RENTAL_SETS = {name: [_set(s) for s in sets.split(";")] for name, _f, _b, sets in RENTALS}
LEVEL = 50


# ---------------------------------------------------------------- the record
def state(story):
    a = story.story_flags.get(FLAG)
    if not isinstance(a, dict):
        a = story.story_flags[FLAG] = {}
    for f in FORMATS:
        a.setdefault(f, {"rank": 1, "at": 0, "wins": 0, "master": 0, "leon": False})
    a.setdefault("rental", None)
    return a


def rank_name(rank):
    return "MAX" if rank >= MAX_RANK else str(rank)


def tier(rank):
    return TIERS[TIER_OF[min(rank, MAX_RANK)]]


def leon_next(rec):
    """Leon is the last battle before a new tier (out of ranks 3, 6, 9 and 10), and at MAX every tenth win."""
    r = rec["rank"]
    if r >= MAX_RANK:
        return rec["master"] % 10 == 9
    return TIER_OF[r + 1] != TIER_OF[r] and rec["at"] == NEED[r - 1] - 1


# ---------------------------------------------------------------- the battles
def _leon_info(game, fmt, rank):
    roster = LEON[TIER_OF[min(rank, MAX_RANK)]]
    n = 4 if fmt == "doubles" else 3
    picked, kinds = [roster[0]], {6}
    for s in random.sample(roster[1:], len(roster) - 1):
        if s["id"] not in kinds:
            picked.append(s)
            kinds.add(s["id"])
        if len(picked) == n:
            break
    info = {"name": "Leon", "class": "CHAMPION", "sprite": "leon.png", "is_boss_battle": True,
            "team": [s["id"] for s in picked], "team_moves": [s["moves"] for s in picked],
            "held": [s["held"] for s in picked], "rewards": {"balls": 0},
            "battle_options": {"foe_dynamax": True, "foe_dynamax_slot": 0},   # (Charizard, Gigantamaxed at once)
            "dialogue": {"intro": ["Leon: The Battle Tower's my house now - and here, I'm still the one to beat!",
                                   "Leon: Charizard! Let's have a champion time!"],
                         "player_won": ["Leon: Ha! That's the stuff! Up you go - the next tier's yours."],
                         "player_lost": ["Leon: Not today! Come back stronger - I'll be here."]}}
    if fmt == "doubles":
        info["double"] = True
    return info


def _plain_info(game, fmt, rank):
    """A tower trainer (the Frontier's Gen IV sets) as strong as the tier: the streak counters set for the draw only."""
    from src.world import frontier
    fac = FORMATS[fmt]
    flags = game.story_manager.story_flags
    keep = {k: flags.get(k) for k in (f"frontier_{fac}_wins", f"frontier_{fac}_silver")}
    t = TIER_OF[min(rank, MAX_RANK)]
    flags[f"frontier_{fac}_silver"] = t >= 2
    flags[f"frontier_{fac}_wins"] = (1, 4, 2, 6, 9)[t]
    try:
        info = frontier.next_plain(game, fac)
    finally:
        for k, v in keep.items():
            if v is None:
                flags.pop(k, None)
            else:
                flags[k] = v
    info["rewards"] = {"balls": 0}
    return info


def battle(game, fmt, intro=None):
    from src.states.overworld.common import _start_event_battle
    from src.world import frontier
    story = game.story_manager
    a = state(story)
    rec = a[fmt]
    leon = leon_next(rec)
    info = _leon_info(game, fmt, rec["rank"]) if leon else _plain_info(game, fmt, rec["rank"])
    info["levels"] = [LEVEL] * len(info["team"])
    opts = dict(info.get("battle_options") or {}, level_cap=LEVEL, no_xp=True, no_prize=True)
    team = a.get("rental")
    if team and RENTAL_SETS.get(team):
        opts.update(rental=[dict(s) for s in RENTAL_SETS[team]], flat_level=LEVEL)
    info["battle_options"] = opts
    frontier.heal(game)
    words = ["Rank %s (%s Tier). Battle!" % (rank_name(rec["rank"]), tier(rec["rank"]))]
    intro_state = _start_event_battle(game, story.current_area_key, dict(info, _intro_lines=intro or words), None)
    b = getattr(intro_state, "next_state", None) or intro_state
    b.facility = {"world": "galar_tower", "fmt": fmt, "leon": leon}
    game.change_state(intro_state)


def _give(story, item, n=1):
    if n > 0:
        story.inventory[item] = story.inventory.get(item, 0) + n


def _mint(story):
    from src.pokemon import items as itemlib
    m = random.choice(sorted(itemlib.MINTS))
    _give(story, m)
    return m


def _label(item):
    from src.pokemon import forms
    return forms.item_label(item)


def rank_prizes(story, rank):
    """The prizes for reaching this rank: lines."""
    from src.world import battle_points
    bp, candy, caps, mints, capsule, gold = RANK_PRIZES[rank]
    got = ["%d BP" % battle_points.add_bp(story, bp)] if bp else []
    for item, n in (("RARE_CANDY", candy), ("BOTTLE_CAP", caps), ("ABILITY_CAPSULE", capsule), ("GOLD_BOTTLE_CAP", gold)):
        if n:
            _give(story, item, n)
            got.append("%s x%d" % (_label(item), n) if n > 1 else _label(item))
    for _ in range(mints):
        got.append(_label(_mint(story)))
    return got


def milestone(story, wins):
    """The prize for this many wins in a format, or None."""
    for once, every, item in MILESTONES:
        if wins == once or (every is not None and wins >= every and (wins - every) % 100 == 0):
            return _mint(story) if item == "MINT" else (_give(story, item) or item)
    return None


def after_battle(game, facility, won):
    """(battle.py, the facility battle's end) the result, said back in the lobby."""
    from src.world import battle_points, frontier
    story = game.story_manager
    frontier.heal(game)
    a = state(story)
    fmt = facility.get("fmt", "singles")
    rec = a[fmt]
    if not won:
        return ["You lost... but your rank stays %s. Challenge again any time!" % rank_name(rec["rank"])]
    lines = []
    rec["wins"] += 1
    got = battle_points.add_bp(story, BP_WIN)
    lines.append("You won! %d BP. (%d BP in all.)" % (got, battle_points.bp(story)))
    if facility.get("leon") and not story.story_flags.get("gl_tower_leon_card"):
        story.story_flags["gl_tower_leon_card"] = True
        lines.append("Leon handed you his rare League Card!")
    if facility.get("leon") and rec["rank"] >= MAX_RANK and not story.story_flags.get("gl_tower_master_" + fmt):
        story.story_flags["gl_tower_master_" + fmt] = True
        from src.world import alola_ribbons
        if alola_ribbons.give(alola_ribbons.team(story), "TOWER_MASTER"):
            lines.append("Your team received the Tower Master Ribbon!")
    if rec["rank"] >= MAX_RANK:
        rec["master"] += 1
    else:
        rec["at"] += 1
        if rec["at"] >= NEED[rec["rank"] - 1]:
            rec["rank"] += 1
            rec["at"] = 0
            if facility.get("leon"):
                rec["leon"] = True
            lines.append("Your %s rank went up to %s (%s Tier)!" % (fmt[:-1].title(), rank_name(rec["rank"]), tier(rec["rank"])))
            lines.append("Rank-up rewards: " + ", ".join(rank_prizes(story, rec["rank"])) + ".")
    m = milestone(story, rec["wins"])
    if m:
        lines.append("%d wins in %s! You received a %s." % (rec["wins"], "Single Battles" if fmt == "singles"
                                                             else "Double Battles", _label(m)))
    return lines


# ---------------------------------------------------------------- the desks
def desk(state_, fmt, show):
    """A receptionist: your rank, then the next battle (with a rental team, if one's lent to you)."""
    from src.states.overworld.common import _say_then
    game, story = state_.game, state_.game.story_manager
    a = state(story)
    rec = a[fmt]
    team = a.get("rental")
    if team and next(f for n, f, _b, _s in RENTALS if n == team) != fmt:
        team = None
    able = [p for p in story.player_team if p is not None and not getattr(p, "is_egg", False)]
    if not team and fmt == "doubles" and len(able) < 2:
        show(["Receptionist: Double Battles take at least two Pokemon. Bring more - or borrow a rental team on the right."])
        return True
    a["rental"] = team
    words = ["Receptionist: Welcome to the Battle Tower! %s, rank %s - the %s Tier." % (
        "Single Battles" if fmt == "singles" else "Double Battles", rank_name(rec["rank"]), tier(rec["rank"])),
        "Receptionist: Every Pokemon battles at Lv. 50%s." % (" - with the %s" % team if team else ""),
        ("Receptionist: Win this one and you'll face Leon himself next!" if not leon_next(rec) and
         rec["rank"] < MAX_RANK and TIER_OF.get(rec["rank"] + 1) != TIER_OF[rec["rank"]] and rec["at"] == NEED[rec["rank"] - 1] - 2
         else "Receptionist: Leon is waiting for you!" if leon_next(rec) else "Receptionist: Good luck!")]
    _say_then(state_, words, lambda: battle(game, fmt))
    return True


def rental_desk(state_, show):
    """The receptionist on the right: lend a rental team, or give it back."""
    from src.states.systems.pick_list import PickListState
    game, story = state_.game, state_.game.story_manager
    a = state(story)
    rows = [("%s (%s)" % (n, "Single" if f == "singles" else "Double"), n) for n, f, _b, _s in RENTALS]
    rows.append(("Use my own team", ""))

    def picked(v):
        if v is None:
            show(["Receptionist: Come back any time."])
            return
        a["rental"] = v or None
        if not v:
            show(["Receptionist: Your own team it is. Good luck up there!"])
            return
        blurb = next(b for n, _f, b, _s in RENTALS if n == v)
        names = ", ".join(str(game.loader.fetch_specific(s["id"]).get("name", s["id"])).title() for s in RENTAL_SETS[v])
        show(["Receptionist: The %s - %s" % (v, blurb), "(%s, all Lv. 50.)" % names,
              "Receptionist: They'll battle for you at the desk for that format till you give them back."])
    game.change_state(PickListState(game, state_, "RENTAL TEAMS", rows, picked))
    return True


def event(state_, ev, lines, show):
    """{"world": "galar_tower", "desk": "singles" | "doubles"} / {"rental": true}."""
    if ev.get("rental"):
        return rental_desk(state_, show)
    return desk(state_, ev.get("desk", "singles"), show)
