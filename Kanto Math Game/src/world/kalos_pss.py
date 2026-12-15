"""Kalos's PSS, played alone (12-15, Systems 2; Jordan: "Yes build that pss"): the Player Search System on the Kalos device.

- Friends: your rival (Serena or Calem), Shauna, Tierno and Trevor. One battle a day each. Their teams are X's own battles
  where there is one, and the same Pokemon a step younger or older in between; the levels go by your badges, never past the
  next Leader's ace (after the title: X's rival in Kiloude City, Lv. 70). A friend may call to challenge you as you arrive.
- Passersby: Kalos Trainers you've beaten (no Team Flare, no story-only villains). Three of the near ones want a rematch each
  day, with the stronger teams the VS Seeker makes (vs_seeker.made_team), never past the next Leader's ace.
- Trades: every other day or so someone offers a Pokemon for one of yours. Wonder Trade: once a day, a surprise.
  Never an Egg, a Legendary, a Shadow or a special Pokemon, nor the only Pokemon in your party.
Saved in story_flags: "kalos_pss", the day's record (rolled when the PSS opens or rings on a new day); "kalos_pss_on", opened once. Screen: src/states/kalos_pss.py."""
import datetime
import random

KEY = "kalos_pss"
FRIENDS = ("RIVAL", "SHAUNA", "TIERNO", "TREVOR")
PAGE = 12            # passersby on one page
WANTS = 3            # rematches a day
OFFER = 0.5          # the chance of a trade offer, a day
CALL = 0.3           # the chance a friend calls as you arrive, once a day
BALLS = 3            # Poke Balls for a win
CHAMP_TOP = 70       # (X's rival in Kiloude City)
BADGES = 8
# (places Team Flare or Xerosic holds: nobody there is a passerby)
VILLAIN_AREAS = {"KALOS_POWER_PLANT", "LYSANDRE_LABS", "POKEBALL_FACTORY", "GEOSENGE_FLARE_HQ", "XEROSIC_HIDEOUT"}
NOT_PLACES = ("HYPERSPACE", "WILD_ZONE", "FRIEND_SAFARI", "UNKNOWN_DUNGEON", "TERMINUS_DEPTHS", "SEA_SPIRITS_DEN", "BATTLE_CHATEAU")

# Each friend's team at 0-8 badges, then as Champion: [(species, level), ...]. "S1" / "S2" / "S3": the starter they took,
# at its stage; "EV": the rival's Eevee, evolved against your starter. The last is the strongest.
TEAMS = {
    "RIVAL": [[(661, 7), ("S1", 9)], [(677, 18), (359, 18), ("S2", 20)], [(678, 28), (359, 28), ("S2", 30)],
              [(678, 31), (359, 31), ("S2", 33)], [(678, 34), (359, 34), ("S3", 36)], [(678, 37), (359, 39), ("S3", 39)],
              [(678, 44), ("EV", 44), (359, 44), ("S3", 46)], [(678, 49), ("EV", 49), (334, 50), (359, 50), ("S3", 52)],
              [(678, 57), ("EV", 57), (334, 58), (359, 59), ("S3", 61)],
              [(678, 66), ("EV", 66), (334, 67), (36, 68), (359, 68), ("S3", 70)]],
    "SHAUNA": [[("S1", 8)], [(300, 17), ("S2", 19)], [(301, 27), ("S2", 29)], [(301, 30), ("S2", 32)],
               [(301, 33), (704, 33), ("S2", 35)], [(301, 36), (704, 36), ("S3", 38)], [(301, 43), (705, 43), ("S3", 45)],
               [(301, 49), (706, 50), ("S3", 51)], [(301, 57), (706, 58), ("S3", 60)], [(301, 66), (700, 66), (706, 67), ("S3", 69)]],
    "TIERNO": [[(341, 8)], [(661, 17), (341, 19)], [(662, 27), (341, 29)], [(662, 30), (342, 32)], [(662, 33), (315, 33), (342, 35)],
               [(663, 36), (315, 36), (342, 38)], [(663, 43), (407, 43), (342, 45)], [(663, 48), (407, 49), (342, 52)],
               [(663, 57), (407, 57), (342, 60)], [(701, 66), (407, 66), (663, 67), (342, 69)]],
    "TREVOR": [[(669, 8)], [(25, 17), (669, 18)], [(25, 27), (670, 29)], [(26, 30), (670, 32)],
               [(26, 33), (142, 33), (670, 35)], [(26, 36), (142, 36), (670, 38)], [(26, 43), (142, 43), (671, 45)],
               [(26, 49), (142, 49), (671, 51)], [(26, 57), (142, 58), (671, 60)], [(697, 66), (26, 66), (142, 67), (671, 69)]],
}
STARTER = {650: (650, 651, 652), 653: (653, 654, 655), 656: (656, 657, 658)}
RIVAL_TAKES = {650: 653, 653: 656, 656: 650}    # (X: the rival takes the one strong against yours, Shauna the one weak to it)
SHAUNA_TAKES = {650: 656, 653: 650, 656: 653}
RIVAL_EEVEE = {650: 135, 653: 136, 656: 134}    # (Jolteon, Flareon, Vaporeon: X's trainers 435-437 and on)
# their own battles in X, for the moves: (friend, badges) -> an event in src/world/story_events.py
MOVES_FROM = {("RIVAL", 2): "xy_tower_rival", ("RIVAL", 3): "xy_coumarine_rival", ("RIVAL", 4): "xy_r14_rival", ("RIVAL", 5): "xy_r14_rival",
              ("RIVAL", 6): "xy_anistar_rival", ("SHAUNA", 7): "xy_r19_shauna", ("TIERNO", 7): "xy_r19_tierno", ("TREVOR", 7): "xy_r19_trevor"}
WORDS = {
    "RIVAL": {"ask": "I won't go easy on you, neighbour!", "won": "You're really strong, {player_name}. I'll catch up!",
              "lost": "I did it! Let's go again soon.", "call": "I've been training. Got time for a battle?"},
    "SHAUNA": {"ask": "Yay! Let's make a memory!", "won": "Aww! That was still super fun!",
               "lost": "Wow, I won? I'm remembering this forever!", "call": "Hey! I want to battle with you!"},
    "TIERNO": {"ask": "Check out my team's new moves!", "won": "Whoa, your team's got rhythm!",
               "lost": "Did you see those steps?", "call": "My team's got a new dance. Come and see it in a battle!"},
    "TREVOR": {"ask": "I-I've studied your team!", "won": "I'll write all of that down...",
               "lost": "My notes were right!", "call": "Um, could we battle? I'd like to learn more."},
}
PEOPLE = ("Miki", "Arno", "Lucie", "Dario", "Hana", "Teo", "Ines", "Koji", "Saskia", "Omar", "Elin", "Bruno", "Yuna", "Felix", "Noor", "Pilar")
TOWNS = ("Goldenrod City", "Vermilion City", "Slateport City", "Hearthome City", "Castelia City", "Olivine City", "Lilycove City",
         "Jubilife City", "Nimbasa City", "Celadon City", "Sunyshore City", "Driftveil City")


def today():
    return datetime.date.today().isoformat()


# ------------------------------------------------------------------ who and where
def _prog(game):
    return game.loader.area_data.get("STORY_PROGRESSION", {})


def in_kalos(story):
    return str(story.get_current_region() or "").upper() == "KALOS"


def badges(story):
    return min(BADGES, len(story.badges.get("KALOS", []) or []))


def rung(story):
    """0-8 by badges, 9 as Champion."""
    return 9 if story.is_region_champion("KALOS") else badges(story)


def top_level(story):
    """No PSS battle goes past this: the next Leader's ace, the Champion's with every badge, then X's Kiloude rival."""
    from src.world import levels
    r = rung(story)
    if r == 9:
        return CHAMP_TOP
    aces = levels.gym_aces("KALOS")
    return max(aces[:r + 1]) if r < len(aces) else levels.CHAMPION_ACE["KALOS"]


def friends(game):
    """Your friends' keys, once you've met them in Aquacorde Town."""
    story = game.story_manager
    return list(FRIENDS) if story.story_flags.get("xy_shauna_battled") or badges(story) else []


def friend_name(game, who):
    if who != "RIVAL":
        return who.title()
    name = str(getattr(game, "rival_name", None) or "Serena")
    return name.title() if name.isupper() else name


def friend_sprite(who):
    return "{rival_character}" if who == "RIVAL" else who.lower() + ".png"


def place_name(game, area):
    from src.ui import theme
    return theme.pokemon_word((_prog(game).get(area) or {}).get("route_name") or str(area).replace("KALOS_", "").replace("_", " ").title())


def places(game):
    """Kalos's towns, routes and caves you've been to (the gates between them left out)."""
    story = game.story_manager
    return [k for k, a in _prog(game).items() if str(a.get("region") or "").upper() == "KALOS" and story.story_flags.get("visited_" + k)
            and not k.startswith(NOT_PLACES) and "GATE" not in k and k not in VILLAIN_AREAS]


def wild_here(game, area):
    from src.world import levels
    pool = game.loader.area_data.get((_prog(game).get(area) or {}).get("wild_pool_percentages") or "") or {}
    return [int(x) for x in pool if str(x).isdigit() and int(x) <= 721 and not levels.is_legendary(x)]


def _rng(story, *what):
    return random.Random("|".join([str(story.trainer_id), today()] + [str(w) for w in what]))


def friend_place(game, who):
    seen = places(game)
    return place_name(game, _rng(game.story_manager, "place", who).choice(seen)) if seen else "Aquacorde Town"


def passersby(game):
    """["AREA|index", ...]: the Kalos Trainers you've beaten who aren't anybody's henchmen."""
    from src.world import vs_seeker
    story, prog, out = game.story_manager, _prog(game), []
    for area, done in (story.defeated_trainers or {}).items():
        a = prog.get(area) or {}
        if str(a.get("region") or "").upper() != "KALOS" or area in VILLAIN_AREAS or area.startswith("HYPERSPACE"):
            continue
        pool = a.get("trainer_pool") or []
        for i in sorted(done):
            if isinstance(i, int) and 0 <= i < len(pool) and pool[i].get("team") and vs_seeker._route_trainer(story, pool[i]):
                out.append("%s|%d" % (area, i))
    return out


def trainer(game, key):
    """(area, index, the Trainer's data) of "AREA|index"."""
    area, i = str(key).rsplit("|", 1)
    return area, int(i), _prog(game)[area]["trainer_pool"][int(i)]


def name_of(game, who):
    return friend_name(game, who) if who in FRIENDS else str(trainer(game, who)[2]["name"])


def sprite_of(game, who):
    return friend_sprite(who) if who in FRIENDS else trainer(game, who)[2].get("sprite")


# ------------------------------------------------------------------ the day
def signed_in(story):
    """You've opened the PSS once (friends call from then on)."""
    return bool(story.story_flags.get(KEY + "_on"))


def day(game):
    """Today's record, rolled on a new day: who's near, who wants a battle, the offer, what you've done."""
    story = game.story_manager
    rec = story.story_flags.get(KEY)
    if not isinstance(rec, dict):
        rec = story.story_flags[KEY] = {}
    rng = _rng(story, "day")
    if rec.get("day") != today():
        rec.clear()
        rec.update({"day": today(), "beat": [], "near": [], "wants": [], "offer": None, "offered": False, "call": None, "wonder": None})
    have = passersby(game)
    rec["near"] = [k for k in rec["near"] if k in have]
    new = [k for k in have if k not in rec["near"]]
    rng.shuffle(new)
    rec["near"] += new
    beaten = story.story_flags.get("trainers_beaten_on") or {}

    def fresh(k):   # (beaten this very day: a rest first)
        area, i = k.rsplit("|", 1)
        return (beaten.get(area) or {}).get(i) == today() and k not in rec["beat"]
    rec["wants"] = [k for k in rec["wants"] if k in have]
    if stage(story) >= 0:
        for k in rec["near"][:PAGE]:
            if len(rec["wants"]) >= WANTS:
                break
            if k not in rec["wants"] and not fresh(k):
                rec["wants"].append(k)
    if not rec["offered"] and friends(game) and story.catch_unlocked():
        rec["offered"] = True
        if _rng(story, "offer?").random() < OFFER:
            rec["offer"] = make_offer(game, _rng(story, "offer"))
    return rec


def status(game, who):
    """BATTLE, TRADE, or how they're spending the day: ONLINE, EXPLORING, IDLE."""
    rec = day(game)
    if (rec["offer"] or {}).get("who") == who:
        return "TRADE"
    if who not in rec["beat"] and (who in FRIENDS or who in rec["wants"]):
        return "BATTLE"
    return _rng(game.story_manager, "mood", who).choice(("ONLINE", "EXPLORING", "IDLE"))


def can_battle(game, who):
    rec = day(game)
    return who not in rec["beat"] and (who in friends(game) or who in rec["wants"])


# ------------------------------------------------------------------ battles
def _own_starter(game):
    """Your Kalos starter's family: 650, 653 or 656."""
    from src.states.overworld.common import _region_starter_id
    try:
        sid = int(_region_starter_id(game) or 0)
    except (TypeError, ValueError):
        sid = 0
    return next((k for k, fam in STARTER.items() if sid in fam), 650)


def friend_info(game, who):
    """A friend's Trainer data, at your badges."""
    story = game.story_manager
    r, mine = rung(story), _own_starter(game)
    fam = STARTER[(RIVAL_TAKES if who == "RIVAL" else SHAUNA_TAKES)[mine]]
    team = [(fam[int(p[1]) - 1] if p in ("S1", "S2", "S3") else RIVAL_EEVEE[mine] if p == "EV" else p, lv) for p, lv in TEAMS[who][r]]
    w = WORDS[who]
    info = {"name": friend_name(game, who), "class": "PKMN_TRAINER", "sprite": friend_sprite(who), "team": [p for p, _lv in team],
            "levels": [lv for _p, lv in team], "_intro_lines": ["%s: %s" % (friend_name(game, who), w["ask"])],
            "dialogue": {"player_won": ["%s: %s" % (friend_name(game, who), w["won"])], "player_lost": ["%s: %s" % (friend_name(game, who), w["lost"])]}}
    ev = MOVES_FROM.get((who, r))
    if ev:
        from src.world import story_events
        moves = story_events.EVENTS[ev]["battle"].get("movesets") or {}
        info["movesets"] = {k: v for k, v in moves.items() if int(k) in info["team"]}
    return info


def stage(story):
    """Which of the VS Seeker's stronger teams the passersby bring: -1 (none yet) to 4."""
    from src.world import vs_seeker
    return max((i for i, ok in enumerate(vs_seeker._made_unlocked(story, "KALOS")) if ok), default=-1)


def passer_info(game, key):
    from src.world import vs_seeker
    area, i, info = trainer(game, key)
    story = game.story_manager
    out = {k: info[k] for k in ("name", "class", "sprite", "double") if k in info}
    team, lv = vs_seeker.made_team(game, area, i, info, max(0, stage(story)))
    cap = max([top_level(story)] + [int(x) for x in info.get("levels") or []])
    out.update(team=team, levels=[min(cap, x) for x in lv], _intro_lines=["I've trained since we last met!"],
               dialogue={"player_won": ["You're still the stronger one!"], "player_lost": ["All that training paid off!"]})
    return out


def battle_info(game, who):
    info = friend_info(game, who) if who in FRIENDS else passer_info(game, who)
    info["rewards"] = {"balls": 0}                   # (given for a win only: _after)
    info["battle_options"] = {"loss_ok": True}       # (a friendly: no white-out)
    return info


def able(game):
    return any(p is not None and not getattr(p, "is_egg", False) and p.current_hp > 0 for p in game.story_manager.player_team or [])


def _after(who):
    def done(battle, won):
        if not won:   # (lost: try again today)
            return
        rec = day(battle.game)
        if who not in rec["beat"]:
            rec["beat"].append(who)
            battle.game.story_manager.balls_left += BALLS
    return done


def start_battle(game, who, back):
    """The battle, from the map `back` (the state under the MENU), and back there after."""
    from src.states.overworld.common import _start_event_battle
    story = game.story_manager
    info = battle_info(game, who)
    info["dialogue"]["player_won"] = info["dialogue"]["player_won"] + ["(You got %d Poke Balls!)" % BALLS]
    game.change_state(back)
    intro = _start_event_battle(game, getattr(back, "area_key", None) or story.current_area_key, info, None)
    battle = getattr(intro, "next_state", None) or intro
    battle.after_battle = _after(who)
    if hasattr(back, "_play_data"):
        battle.play_state_data = back._play_data()
    game.change_state(intro)
    return battle


# ------------------------------------------------------------------ trades
def tradeable(p):
    """Why a Pokemon stays with you ("" if it may go)."""
    from src.pokemon import forms
    from src.world import levels
    if getattr(p, "is_egg", False):
        return "An Egg can't be traded."
    if levels.is_legendary(p.id):
        return "It's far too rare to trade away."
    if getattr(p, "special", None) or str(getattr(p, "form", "normal") or "normal").lower() == "shadow" or forms.is_changed(p):
        return "It won't leave you."
    return ""


def yours(game, species=None):
    """[(where, index, Pokemon)]: what you may trade, party then Boxes. The only Pokemon in your party never goes."""
    story = game.story_manager
    team = [(i, p) for i, p in enumerate(story.player_team or []) if p is not None]
    alone = sum(1 for _i, p in team if not getattr(p, "is_egg", False)) <= 1
    out = [] if alone else [("party", i, p) for i, p in team]
    out += [("pc", i, p) for i, p in enumerate(story.pc_pokemon or []) if p is not None]
    return [(w, i, p) for w, i, p in out if not tradeable(p) and (species is None or int(p.id) == int(species))]


def mon_name(p):
    name = str(p.display_name)
    return name.title() if name.isupper() else name


def label(where, i, p):
    return "%s Lv. %d  (%s)" % (mon_name(p), p.level, "party" if where == "party" else "Box %d" % (i // 30 + 1))


def species_name(game, pid):
    try:
        return str(game.loader.fetch_specific(int(pid)).get("name") or pid).replace("-", " ").title()
    except Exception:
        return str(pid)


def make_offer(game, rng):
    """{"who", "want", "give"}: a friend or a Trainer nearby, after something you have or something from a route you know."""
    areas = [a for a in places(game) if wild_here(game, a)]
    wild = sorted({s for a in areas for s in wild_here(game, a)})
    if len(wild) < 2:
        return None
    mine = sorted({int(p.id) for _w, _i, p in yours(game)} - {s for fam in STARTER.values() for s in fam})
    want = rng.choice(mine) if mine and rng.random() < 0.6 else rng.choice(wild)
    give = rng.choice([s for s in wild if s != want])
    near = (game.story_manager.story_flags.get(KEY) or {}).get("near") or []
    return {"who": rng.choice(friends(game) + near[:PAGE]), "want": want, "give": give}


def swap(game, where, i, species):
    """Your Pokemon at (where, i) for a new one of that species, at its level. Returns (old, new), or None if it may not go."""
    from src.pokemon.data import Pokemon, roll_size
    story = game.story_manager
    box = story.player_team if where == "party" else story.pc_pokemon
    old = box[i]
    if not any(w == where and k == i for w, k, _p in yours(game)):
        return None
    new = Pokemon(game.loader.fetch_specific(int(species)), game.assets, size_mult=2.5)
    new.level = old.level
    new.current_hp = new.get_max_hp()
    new.caught_region = story.get_current_region()
    new.caught_area = story.current_area_key
    new.size = roll_size()
    new.traded = True
    box[i] = new
    game.data.mark_seen(new.id)
    game.data.add_pokemon(new)
    return old, new


def take_offer(game, where, i):
    rec = day(game)
    o = rec["offer"]
    if not o or not any(w == where and k == i for w, k, _p in yours(game, o["want"])):
        return None
    got = swap(game, where, i, o["give"])
    if got:
        rec["offer"] = None
        rec["traded"] = [o["who"], species_name(game, o["give"])]
    return got


def wonder_ready(game):
    return not day(game).get("wonder")


def wonder_species(game, level, rng=random):
    """What the Wonder Trade brings: Kalos's own Pokedex, nothing Legendary, no higher a stage than its level allows. Mostly
    what people catch on the routes; now and then anything; seldom a starter."""
    from src.world import levels
    story = game.story_manager
    start = story.get_region_start("KALOS")
    lo, hi = start.get("dex_range") or [650, 721]
    starters = {s for fam in STARTER.values() for s in fam} | set(range(1, 10))
    dex = [s for s in list(range(lo, hi + 1)) + [int(x) for x in start.get("dex_extra") or []] if not levels.is_legendary(s)]
    prog = _prog(game)
    wild = sorted({s for k, a in prog.items() if str(a.get("region") or "").upper() == "KALOS" and not k.startswith(NOT_PLACES)
                   for s in wild_here(game, k)})
    r = rng.random()
    if r < 0.05:
        pid = rng.choice([1, 4, 7, 650, 653, 656])
    elif r < 0.7:
        pid = rng.choice(wild)
    else:
        pid = rng.choice([s for s in dex if s not in starters])
    return _grown(game, pid, level, rng)


def _grown(game, pid, level, rng):
    """The first stage of its family, grown as far as the level allows (never a Lv. 5 Florges, nor a kind Kalos never saw)."""
    from src.pokemon import evolution
    data = evolution._data(game)
    pairs = [tuple(int(x) for x in k.split(">")) for k in data.get("pairs", {}) if all(x.isdigit() for x in k.split(">"))]
    pairs = [(a, b) for a, b in pairs if a <= 721 and b <= 721]
    for _ in range(3):
        pid = next((a for a, b in pairs if b == pid), pid)
    for _ in range(3):
        nxt = sorted(b for a, b in pairs if a == pid and int(data.get("min_level", {}).get(str(b), 999)) <= level)
        if not nxt:
            break
        pid = rng.choice(nxt)
    return pid


def wonder(game, where, i, rng=random):
    """The day's Wonder Trade: (old, new, who it came from), or None."""
    rec = day(game)
    if rec.get("wonder") or not any(w == where and k == i for w, k, _p in yours(game)):
        return None
    box = game.story_manager.player_team if where == "party" else game.story_manager.pc_pokemon
    got = swap(game, where, i, wonder_species(game, box[i].level, rng))
    if not got:
        return None
    who = "%s of %s" % (rng.choice(PEOPLE), rng.choice(TOWNS))
    rec["wonder"] = [who, mon_name(got[1])]
    return got[0], got[1], who


# ------------------------------------------------------------------ news and calls
def feed(game):
    """[(kind, line)]: today's news, newest first. Kinds: CHALLENGE, TRADE, WONDER, CLIP, NEWS."""
    from src.world.kalos_story import HOLO_CLIPS
    rec, flags, out = day(game), game.story_manager.story_flags, []
    if rec.get("call") and rec["call"] not in rec["beat"]:
        out.append(("CHALLENGE", "%s challenges you to a battle!" % friend_name(game, rec["call"])))
    o = rec.get("offer")
    if o:
        out.append(("TRADE", "%s: my %s for your %s?" % (name_of(game, o["who"]), species_name(game, o["give"]), species_name(game, o["want"]))))
    if rec.get("traded"):
        out.append(("TRADE", "You got %s from %s." % (rec["traded"][1], name_of(game, rec["traded"][0]))))
    if rec.get("wonder"):
        out.append(("WONDER", "%s came from %s." % (rec["wonder"][1], rec["wonder"][0])))
    wants = [k for k in rec["wants"] if k not in rec["beat"]]
    if wants:
        out.append(("CHALLENGE", "%d Trainer%s nearby want%s a rematch." % (len(wants), "s" if len(wants) > 1 else "", "" if len(wants) > 1 else "s")))
    areas = [a for a in places(game) if wild_here(game, a)]
    if areas and friends(game):
        rng = _rng(game.story_manager, "news")
        area = rng.choice(areas)
        out.append(("NEWS", "%s caught %s at %s." % (friend_name(game, rng.choice(FRIENDS[1:])), species_name(game, rng.choice(wild_here(game, area))),
                                                     place_name(game, area))))
    last = [title for flag, title, _own in HOLO_CLIPS if flags.get(flag)]
    if last:
        out.append(("CLIP", "Holo Clip: " + last[-1]))
    if not rec.get("wonder") and friends(game) and game.story_manager.catch_unlocked():
        out.append(("WONDER", "Wonder Trade is ready."))
    return out


def ring(game, rng=random):
    """Arriving somewhere in Kalos: once a day a friend may call to challenge you (once you've opened the PSS). Lines, or []."""
    story = game.story_manager
    if not in_kalos(story) or not signed_in(story) or story.inventory.get("HOLO_CASTER", 0) <= 0:
        return []
    rec = day(game)
    free = [w for w in friends(game) if w not in rec["beat"]]
    if rec.get("call") or not free or rng.random() >= CALL:
        return []
    who = rec["call"] = rng.choice(free)
    return ["(Your Holo Caster chimes. It's the PSS!)", "%s: %s" % (friend_name(game, who), WORDS[who]["call"]),
            "(Open the PSS from your MENU to battle.)"]
