"""The Master Dojo's post-game (Galar canon gap G13, batch 2, 12-15 - Bulbapedia's "Restricted Sparring", "Master Dojo",
"Workout Sea" and "In-game trade" pages).

- Restricted Sparring (the Battle Court, once Mustard's last battle is won): pick one of the eighteen types and three of
  your Pokemon of that type (no special Pokemon, no two of a species, no two holding the same item); Flat Rules (Lv 50);
  the students' teams aren't bound to a type. No healing between battles - twice a challenge you may ask for it. A win:
  3 BP, every fifth 20 BP, the first five-win streak in a type 30 BP more; all eighteen types done: the Masterly Mustard
  Casual Tee (a flag - there are no clothes but the uniforms). A loss (a draw too) ends the streak. The students' teams
  are the Battle Tower's trainers (ours: the page doesn't list them), harder as the streak runs on.
- The daily rematches: the rival once a day after their rare League Card (Klara / Avery, the Star Tournament's stronger
  team once it's won; Galarian Slowbro or Slowking Dynamaxes); Honey once a day once 1,000,000 Watts are donated (the
  Gigantamax Blastoise if you took Bulbasaur, else Venusaur - ours).
- Donating Watts to Honey (after the trials): Bulbapedia's table. Here: the vending machines (Fresh Water, Soda Pop,
  Lemonade at 30k / 40k / 50k; the vitamins at 200k / 300k / 400k, 1 for 10,000, 5 for 40,000, 10 for 70,000, 25 for
  125,000), Honey's battle at 1,000,000. The hair stylist, the Rotomi, the card art, the stroll: thanked for only (ours);
  the refrigerator (100,000): curry's ingredients, with G15.
- Regina (the Isle's wandering trader): a Galar-native Pokemon for its other regional form, Lv 15, as often as you like;
  she moves on after each trade (the Workout Sea, the Training Lowlands, the Soothing Wetlands).
Map event: {"world": "galar_dojo", "who": "spar" | "rival" | "honey" | "vending" | "regina"}.
"""
import datetime
import random

# ------------------------------------------------------------------ Restricted Sparring
SPAR = "gl_spar"             # {"best": {type: streak}, "five": [types], "run": None or the challenge}
TEE = "gl_spar_tee"
TYPES = ["NORMAL", "FIRE", "WATER", "GRASS", "ELECTRIC", "ICE", "FIGHTING", "POISON", "GROUND", "FLYING", "PSYCHIC", "BUG",
         "ROCK", "GHOST", "DRAGON", "DARK", "STEEL", "FAIRY"]
BANNED = {150, 151, 249, 250, 251, 382, 383, 384, 385, 483, 484, 487, 494, 643, 644, 646, 647, 649, 716, 717, 718, 719,
          721, 789, 790, 791, 792, 800, 801, 802, 807, 808, 809, 888, 889, 890, 893, 898}
LEVEL = 50
HEALS = 2
WIN_BP, FIFTH_BP, FIRST_FIVE_BP = 3, 20, 30
_LIVE = {}                   # (your whole team while the three battle)


def spar(story):
    rec = story.story_flags.setdefault(SPAR, {})
    rec.setdefault("best", {})
    rec.setdefault("five", [])
    rec.setdefault("run", None)
    return rec


def _base(p):
    from src.pokemon import evolution
    return evolution.base_id(p)


def able(story, t):
    """[(team index, Pokemon)] that may enter a challenge of type t."""
    return [(i, p) for i, p in enumerate(story.player_team) if p is not None and not getattr(p, "is_egg", False)
            and t in [str(x).upper() for x in (getattr(p, "types", None) or [])] and _base(p) not in BANNED]


def fits(story, chosen, i):
    """May team slot i join the ones chosen (no repeated species or held item)?"""
    p = story.player_team[i]
    for j in chosen:
        q = story.player_team[j]
        if _base(q) == _base(p) or (p.held_item and q.held_item == p.held_item):
            return False
    return True


def _snap(mons):
    return {"hp": [p.current_hp for p in mons], "status": [getattr(p, "status", None) for p in mons],
            "pp": [dict(getattr(p, "pp", None) or {}) for p in mons], "item": [p.held_item for p in mons]}


def _apply(mons, s):
    for k, p in enumerate(mons):
        p.current_hp, p.status, p.pp, p.held_item = s["hp"][k], s["status"][k], dict(s["pp"][k]), s["item"][k]


def start(story, t, idx):
    """A new challenge with these team slots: healed to begin."""
    mons = [story.player_team[i] for i in idx]
    for p in mons:
        p.heal_full()
    spar(story)["run"] = {"type": t, "idx": list(idx), "streak": 0, "heals": HEALS, "snap": _snap(mons)}
    return spar(story)["run"]


def heal(story):
    run = spar(story)["run"]
    if not run or run["heals"] <= 0:
        return False
    mons = [story.player_team[i] for i in run["idx"]]
    for p in mons:
        p.heal_full()
    run["heals"] -= 1
    run["snap"] = _snap(mons)
    return True


def _rank(streak):
    return 2 if streak < 5 else 5 if streak < 10 else 8 if streak < 15 else 10 if streak < 20 else 11


def end(story):
    """The challenge is over: its three healed, the record kept."""
    rec = spar(story)
    run = rec["run"]
    if not run:
        return 0
    for i in run["idx"]:
        if 0 <= i < len(story.player_team) and story.player_team[i] is not None:
            story.player_team[i].heal_full()
    rec["best"][run["type"]] = max(rec["best"].get(run["type"], 0), run["streak"])
    rec["run"] = None
    return run["streak"]


def _intact(story, run):
    return all(0 <= i < len(story.player_team) and story.player_team[i] is not None and
               run["type"] in [str(x).upper() for x in (story.player_team[i].types or [])] for i in run["idx"])


def battle(game):
    """The next student: only the three battle, as the last battle left them."""
    from src.states.overworld.common import _start_event_battle
    from src.world import galar_tower
    story = game.story_manager
    run = spar(story)["run"]
    mons = [story.player_team[i] for i in run["idx"]]
    _apply(mons, run["snap"])
    _LIVE["real"] = story.player_team
    story.player_team = mons
    info = galar_tower._plain_info(game, "singles", _rank(run["streak"]))
    info["name"] = "Dojo Student"
    info["levels"] = [LEVEL] * len(info["team"])
    info["battle_options"] = dict(info.get("battle_options") or {}, level_cap=LEVEL, no_xp=True, no_prize=True)
    intro = _start_event_battle(game, story.current_area_key, dict(info, _intro_lines=[
        "Restricted Sparring: %s type, battle %d!" % (run["type"].title(), run["streak"] + 1)]), None)
    b = getattr(intro, "next_state", None) or intro
    b.facility = {"world": "galar_dojo", "spar": True}
    game.change_state(intro)


def won(story):
    """A win's BP and lines (the run's streak moved on)."""
    from src.world import battle_points
    rec = spar(story)
    run = rec["run"]
    run["streak"] += 1
    n = run["streak"]
    bp = FIFTH_BP if n % 5 == 0 else WIN_BP
    lines = []
    if n == 5 and run["type"] not in rec["five"]:
        rec["five"].append(run["type"])
        bp += FIRST_FIVE_BP
        lines.append("Five wins with %s types - a first! A bonus 30 BP." % run["type"].title())
    got = battle_points.add_bp(story, bp)
    lines.insert(0, "You won! %d in a row. %d BP. (%d BP in all.)" % (n, got, battle_points.bp(story)))
    rec["best"][run["type"]] = max(rec["best"].get(run["type"], 0), n)
    if len(rec["five"]) >= len(TYPES) and not story.story_flags.get(TEE):
        story.story_flags[TEE] = True
        lines.append("Every type mastered! The students give you a Masterly Mustard Casual Tee!")
    return lines


def after_battle(game, facility, did_win):
    story = game.story_manager
    if facility.get("day"):   # (a daily rematch: won, that's today's)
        if did_win:
            story.story_flags[facility["day"]] = today()
        return []
    if not facility.get("spar"):
        return []
    three = story.player_team
    if _LIVE.get("real") is not None:
        story.player_team = _LIVE.pop("real")
    run = spar(story)["run"]
    if not run:
        return []
    run["snap"] = _snap(three)
    if not did_win:
        n = end(story)
        return ["The streak ends at %d. Your Pokemon are rested now. Come back for another bout!" % n]
    return won(story) + ["Talk to the student when you're ready for the next one."]


# ------------------------------------------------------------------ the daily rematches
_MV = {452: ["X-SCISSOR", "POISON-FANG", "CRUNCH", "ICE-FANG"], 2025: ["TOXIC", "HEAT-WAVE", "PROTECT", "STRANGE-STEAM"],
       545: ["SMART-STRIKE", "POISON-JAB", "MEGAHORN", "PROTECT"], 2023: ["SCALD", "SHELL-SIDE-ARM", "FOCUS-BLAST", "PSYCHIC"],
       2021: ["PSYCHIC", "MYSTICAL-FIRE", "QUICK-ATTACK", "DAZZLING-GLEAM"], 528: ["PSYCHIC", "AIR-SLASH", "ENERGY-BALL",
       "FUTURE-SIGHT"], 65: ["PSYCHIC", "SHADOW-BALL", "TRI-ATTACK", "REFLECT"], 2030: ["SCALD", "EERIE-SPELL", "POWER-GEM",
       "BLIZZARD"], 242: ["BLIZZARD", "LIGHT-SCREEN", "THUNDER", "FIRE-BLAST"], 2035: ["ICICLE-CRASH", "STONE-EDGE",
       "EARTHQUAKE", "ZEN-HEADBUTT"], 475: ["SWORDS-DANCE", "LEAF-BLADE", "PSYCHO-CUT", "THROAT-CHOP"],
       758: ["TOXIC", "PROTECT", "FLAMETHROWER", "DRAGON-PULSE"], 468: ["DAZZLING-GLEAM", "AIR-SLASH", "AURA-SPHERE",
       "HEAT-WAVE"], 9: ["FLASH-CANNON", "SURF", "ICE-BEAM", "IRON-DEFENSE"], 3: ["ENERGY-BALL", "EARTH-POWER", "SLUDGE-BOMB",
       "AMNESIA"]}
# (team, levels, the one that Dynamaxes): before / after the Star Tournament
RIVAL = {"SWORD": (([452, 2025, 545, 2023], [65, 66, 66, 67], 3), ([2030, 2025, 452, 545, 2023], [68, 68, 68, 69, 70], 4)),
         "SHIELD": (([2021, 528, 65, 2023], [65, 66, 66, 67], 3), ([2023, 2021, 528, 65, 2030], [68, 68, 68, 69, 70], 4))}
HONEY_TEAM = [242, 2035, 475, 758, 468]
HONEY_LEVELS = [75, 73, 74, 73, 75, 75]
RIVAL_DAY, HONEY_DAY = "gl_ioa_rival_re", "gl_ioa_honey_re"
TODAY = None   # (a check pins the day)


def today():
    return TODAY or datetime.date.today().isoformat()


def done_today(story, key):
    return story.story_flags.get(key) == today()


def rival_info(story):
    v = "SWORD" if str(story.story_flags.get("galar_version", "SHIELD")).upper() == "SWORD" else "SHIELD"
    team, lv, slot = RIVAL[v][1 if story.story_flags.get("gl_gst_won") else 0]
    name, sprite = ("Klara", "lass.png") if v == "SWORD" else ("Avery", "psychic_m.png")
    return {"name": name, "class": "DOJO_STUDENT", "sprite": sprite, "is_boss_battle": True, "team": list(team),
            "levels": list(lv), "movesets": {str(t): list(_MV[t]) for t in team}, "rewards": {"balls": 8},
            "battle_options": {"power_spot": True, "foe_dynamax": True, "foe_dynamax_slot": slot},
            "dialogue": {"player_won": ["%s: Again?! I'll get you tomorrow, just you wait!" % name if v == "SWORD" else
                                        "%s: Hmph. Tomorrow, then. My psychic power only grows." % name],
                         "player_lost": ["%s: Ha! Told you I'd win one day!" % name]}}


def honey_info(story):
    ace = 9 if story.story_flags.get("gl_ioa_gift") in (1, "1") else 3
    team = HONEY_TEAM + [ace]
    return {"name": "Honey", "class": "DOJO_MASTER", "sprite": None, "is_boss_battle": True, "team": team,
            "levels": list(HONEY_LEVELS), "movesets": {str(t): list(_MV[t]) for t in team}, "rewards": {"balls": 12},
            "battle_options": {"power_spot": True, "foe_dynamax": True, "foe_dynamax_slot": 5},
            "dialogue": {"player_won": ["Honey: My, my! You're even stronger than my dear Mustard says."],
                         "player_lost": ["Honey: Hee hee! The old girl's still got it, dear."]}}


def _fight(state_, info, key, lines):
    from src.states.overworld.common import _start_event_battle
    game = state_.game
    story = game.story_manager
    intro = _start_event_battle(game, story.current_area_key, dict(info, _intro_lines=list(lines)), None)
    b = getattr(intro, "next_state", None) or intro
    b.facility = {"world": "galar_dojo", "day": key}
    end = getattr(state_, "end_npc_interaction", None)
    if end and getattr(state_, "npc_active", False):
        end()
    game.change_state(intro)


# ------------------------------------------------------------------ donations and the vending machines
DONATED = "gl_dojo_watts"
TIERS = [(5000, "a hair stylist set up in the Dojo"), (10000, "a Rotomi terminal"), (20000, "the Rotomi working"),
         (30000, "a vending machine with Fresh Water"), (40000, "Soda Pop in the machine"), (50000, "Lemonade too"),
         (100000, "the kitchen's refrigerator stocked"), (200000, "a vitamin machine: Protein and Iron"),
         (300000, "Calcium and Zinc"), (400000, "HP Up and Carbos"), (500000, "the Dojo's League Card art"),
         (800000, "Honey's League Card"), (1000000, "a battle with Honey, once a day"),
         (3280000, "a stroll with Honey, and her rare League Card")]
DRINKS = [(30000, "FRESH_WATER", 100), (40000, "SODA_POP", 150), (50000, "LEMONADE", 200)]
VITAMINS = [(200000, ("PROTEIN", "IRON")), (300000, ("CALCIUM", "ZINC")), (400000, ("HP_UP", "CARBOS"))]
VITAMIN_PACKS = [(1, 10000), (5, 40000), (10, 70000), (25, 125000)]
HONEY_FIGHT = 1000000
GIFTS = (1000, 10000, 100000)


def donated(story):
    return int(story.story_flags.get(DONATED, 0) or 0)


def donate(story, n):
    """Watts to the Dojo: the upgrades this gift reached (lines)."""
    from src.world import galar_watts
    before = donated(story)
    if n <= 0 or not galar_watts.spend(story, n):
        return None
    story.story_flags[DONATED] = before + n
    return ["Honey: Oh, how kind! Now the Dojo can have %s!" % what for need, what in TIERS if before < need <= before + n]


def drinks(story):
    return [(k, p) for need, k, p in DRINKS if donated(story) >= need]


def vitamins(story):
    return [k for need, ks in VITAMINS if donated(story) >= need for k in ks]


# ------------------------------------------------------------------ Regina
REGINA_AT, REGINA_WANT = "gl_regina_at", "gl_regina_want"
# (wants, gives, versions: "" both, "SW" Sword only, "SH" Shield only)
REGINA = [(2019, 52, ""), (2020, 77, "SH"), (2024, 83, "SW"), (103, 2017, ""), (105, 2018, ""), (2025, 110, ""),
          (2026, 122, ""), (2031, 222, "SH"), (2032, 263, ""), (2034, 554, "SW"), (2038, 618, "")]
REGINA_LEVEL = 15


def regina_list(story):
    v = "SW" if str(story.story_flags.get("galar_version", "SHIELD")).upper() == "SWORD" else "SH"
    return [t for t in REGINA if t[2] in ("", v)]


def regina_ask(story, rng=random):
    """(wants, gives) she asks for now (a new ask after each trade)."""
    rows = regina_list(story)
    k = story.story_flags.get(REGINA_WANT)
    if not isinstance(k, int) or not 0 <= k < len(rows):
        k = story.story_flags[REGINA_WANT] = rng.randrange(len(rows))
    return rows[k][:2]


def regina_trade(game, rng=random):
    """Your first Pokemon she wants for hers; then she moves on. Returns (old, new) or None."""
    from src.pokemon.data import Pokemon, roll_size
    story = game.story_manager
    want, give = regina_ask(story, rng)
    i = next((i for i, p in enumerate(story.player_team) if p and int(p.id) == want and not getattr(p, "is_egg", False)), None)
    if i is None:
        return None
    old = story.player_team[i]
    new = Pokemon(game.loader.fetch_specific(give), game.assets, size_mult=2.5)
    new.level = REGINA_LEVEL
    new.current_hp = new.get_max_hp()
    new.caught_region = story.get_current_region()
    new.caught_area = story.current_area_key
    new.size = roll_size()
    new.traded = True
    story.player_team[i] = new
    game.data.mark_seen(new.id)
    game.data.add_pokemon(new)
    story.story_flags["gl_regina_met"] = True   # (the Journal's page: J14)
    story.story_flags[REGINA_AT] = (int(story.story_flags.get(REGINA_AT, 0) or 0) + 1) % 3
    story.story_flags["gl_regina_1"] = story.story_flags[REGINA_AT] == 1
    story.story_flags["gl_regina_2"] = story.story_flags[REGINA_AT] == 2
    story.story_flags.pop(REGINA_WANT, None)
    return old, new


def _name(game, pid):
    try:
        return game.loader.fetch_specific(pid).get("name") or str(pid)
    except Exception:
        return str(pid)


# ------------------------------------------------------------------ the map's people
def event(state_, ev, lines, show):
    from src.world import galar_jobs, galar_watts
    game = state_.game
    story = game.story_manager
    who = ev.get("who")
    say = lambda ls: galar_jobs._say(state_, ls)   # noqa: E731
    if who == "spar":
        rec = spar(story)
        run = rec["run"]
        if run and not _intact(story, run):
            end(story)
            run = None
            lines = list(lines or []) + ["Student: Your team's changed since the last bout - that challenge is over."]
        if run:
            rows = [("NEXT BATTLE (%d IN A ROW)" % run["streak"], "next"),
                    ("REST YOUR TEAM (%d LEFT)" % run["heals"], "heal"), ("QUIT", "quit")]

            def chose(v):
                if v == "next":
                    battle(game)
                elif v == "heal":
                    say(["Student: All patched up! (%d rests left.)" % run["heals"]] if heal(story) else
                        ["Student: No more rests this challenge, I'm afraid."])
                elif v == "quit":
                    say(["Student: A streak of %d with %s types. Well fought!" % (end(story), run["type"].title())])
            return galar_jobs._pick(state_, "RESTRICTED SPARRING: %s" % run["type"], rows, chose,
                                    list(lines or []) or ["Student: Ready for the next bout?"]) or True

        def pick_type(t):
            if t is None:
                return
            pool = able(story, t)
            if len([1 for i, _p in pool if fits(story, [], i)]) < 3:
                return say(["Student: You'll need three %s-type Pokemon for that - no specials, no two the same." % t.title()])
            chosen = []

            def pick_mon(i):
                if i is None:
                    return
                chosen.append(i)
                if len(chosen) == 3:
                    start(story, t, chosen)
                    return say(["Student: %s types it is! Talk to me when you're ready to begin." % t.title()])
                rows = [(p.display_name, j) for j, p in pool if j not in chosen and fits(story, chosen, j)]
                if not rows:
                    return say(["Student: No more that fit - no two of a species or holding the same item."])
                galar_jobs._pick(state_, "POKEMON %d OF 3" % (len(chosen) + 1), rows, pick_mon)
            galar_jobs._pick(state_, "POKEMON 1 OF 3", [(p.display_name, j) for j, p in pool], pick_mon)
        rows = [("%s%s" % (t, "  BEST %d" % rec["best"][t] if rec["best"].get(t) else ""), t) for t in TYPES]
        return galar_jobs._pick(state_, "RESTRICTED SPARRING", rows, pick_type, list(lines or []) or [
            "Student: Restricted Sparring! Three Pokemon of one type, Lv 50, five wins in a row. Which type?"]) or True
    if who == "rival":
        info = rival_info(story)
        if done_today(story, RIVAL_DAY):
            return show(["%s: Again? Tomorrow! I need to train first." % info["name"]])
        _fight(state_, info, RIVAL_DAY, ["%s: Rematch time! I've been training every day for this!" % info["name"]])
        return True
    if who == "honey":
        def chose(v):
            if v is None:
                return
            if v == "fight":
                if done_today(story, HONEY_DAY):
                    return say(["Honey: One battle a day, dear - these old bones need their rest!"])
                return _fight(state_, honey_info(story), HONEY_DAY, ["Honey: A battle with the Dojo's matron? Ho ho, let's!"])
            got = donate(story, v)
            say(["Honey: You've only %s W, dear." % format(galar_watts.watts(story), ",")] if got is None else
                ["Honey: Thank you, dear! That's %s W the Dojo has from you." % format(donated(story), ",")] + got)
        rows = [("DONATE %s W" % format(n, ","), n) for n in GIFTS]
        if donated(story) >= HONEY_FIGHT:
            rows.insert(0, ("BATTLE HONEY", "fight"))
        return galar_jobs._pick(state_, "WATTS: %s  GIVEN: %s" % (format(galar_watts.watts(story), ","),
                                                                  format(donated(story), ",")), rows + [("NOTHING", None)],
                                chose, list(lines or []) or ["Honey: Watts for the Dojo? Every little helps the students!"]) or True
    if who == "vending":
        from src.pokemon import forms
        rows = [("%s  $%d" % (forms.item_label(k).upper(), p), ("drink", k, p)) for k, p in drinks(story)]
        rows += [("%s" % forms.item_label(k).upper(), ("vit", k, 0)) for k in vitamins(story)]
        if not rows:
            return show(["Student: Honey wants vending machines in here, but they cost Watts. Donate some to her and we'll get them!"])

        def buy(k, n, price):
            if story.money < price:
                return say(["(Not enough money.)"])
            if not story.has_room(k):
                return say(["(Your Bag can't hold any more %s.)" % forms.item_label(k)])
            story.money -= price
            story.add_item(k, n)
            say(["(Clunk! %s x%d.)" % (forms.item_label(k), n)])

        def chose(v):
            if v is None:
                return
            kind, k, p = v
            if kind == "drink":
                return buy(k, 1, p)
            galar_jobs._pick(state_, forms.item_label(k).upper(),
                             [("x%d  $%s" % (n, format(c, ",")), (n, c)) for n, c in VITAMIN_PACKS],
                             lambda nc: nc and buy(k, nc[0], nc[1]))
        return galar_jobs._pick(state_, "VENDING MACHINE  $%s" % format(story.money, ","), rows, chose) or True
    if who == "regina":
        want, give = regina_ask(story)

        def chose(v):
            if v != "yes":
                return say(["Regina: Oh well. Maybe next time!"])
            r = regina_trade(game)
            say(["Regina: You don't have a %s with you? Come find me when you do!" % _name(game, want)] if r is None else
                ["%s was traded for %s!" % (r[0].display_name, r[1].display_name),
                 "Regina: Thanks! I'm off to find someone else to trade with. See you around the island!"])
        return galar_jobs._pick(state_, "TRADE?", [("YES", "yes"), ("NO", None)], chose, list(lines or []) or [
            "Regina: I collect Pokemon from far-off regions! Would you trade me a %s? I'll give you a %s for it." % (
                _name(game, want), _name(game, give))]) or True
    return False
