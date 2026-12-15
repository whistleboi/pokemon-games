"""Poke Jobs, offline (Galar canon gap G10, 12-15 - Bulbapedia's "Poke Job"; no online part). At the Rotomi in every
Galar Pokemon Center: {"world": "galar_jobs"}.

- The postings: Sword / Shield's 157 jobs (assets/data/galar_jobs.txt: company, summary, request, type wanted, tier,
  unlock). A job opens at its Galar badge count, or after a great job on the job it names; tiers I-IV stop being posted at
  4 / 4 / 5 / 6 badges and V / VI at 7 / 8, as Bulbapedia's tier table has it. The board changes once a day (up to eight
  open jobs, drawn by the date); Hammerlocke University's six seminars are always there once open (4 badges).
- Sending: up to the tier's number (3, 4 ... 10, 30 for IX and X) of your PC's Pokemon, for one of the seven lengths -
  a whole day (24 h), half a day (12), very long (8), long (4), short (3), very short (2), just a little (1). They leave
  the PC while they work (kept in story flag gl_jobs) and come back on the real clock, into the PC's first empty spaces.
  One job at a time (ours: the game's one-at-a-time too). Cancelled: they come straight back, no reward, the job gone.
- Coming back: completion, a good job or a great job - more Pokemon of the wanted type, and nearer the job's most, the
  better; all of them the wanted type and the most sent: always great. Each Pokemon gains Exp. (new moves as from a
  level-up) - the seminars give 4 effort points an hour in their stat instead; the player gets one of the tier's rewards
  for that result (Bulbapedia's table: money, or a set of items). The length changes the Exp., never the reward.
  Ours (Bulbapedia gives no figures): Exp. = EXP[tier] x LENGTH_SHARE[hours].
"""
import datetime
import os
import random
import time

FLAG = "gl_jobs"
NOW = time.time   # (a check may replace it)
HOURS = [(24, "Whole day"), (12, "Half day"), (8, "Very long"), (4, "Long"), (3, "Short"), (2, "Very short"),
         (1, "Just a little")]
LENGTH_SHARE = {24: 1.0, 12: 0.8, 8: 0.65, 4: 0.5, 3: 0.4, 2: 0.3, 1: 0.2}
TIERS = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X"]
MOST = {1: 3, 2: 4, 3: 5, 4: 6, 5: 7, 6: 8, 7: 9, 8: 10, 9: 30, 10: 30}
EXP = {1: 300, 2: 800, 3: 1600, 4: 3000, 5: 5000, 6: 8000, 7: 12000, 8: 18000, 9: 25000, 10: 30000}
STOPS = {1: 4, 2: 4, 3: 5, 4: 6, 5: 7, 6: 8}   # (no longer posted once you hold this many badges)
SEMINARS = {78: "HP", 79: "ATTACK", 80: "DEFENSE", 81: "SPATK", 82: "SPDEF", 83: "SPEED"}
SEMINAR_EV = 4                                  # (an hour's effort points - ours)
BOARD = 8
_STONES1 = [{"FIRE_STONE": 1}, {"LEAF_STONE": 1}, {"WATER_STONE": 1}]
_STONES2 = [{"MOON_STONE": 1}, {"SUN_STONE": 1}, {"THUNDER_STONE": 1}]
_STONES3 = [{"DUSK_STONE": 1}, {"SHINY_STONE": 1}]
# Bulbapedia's tier table: {tier: (completion, good job, great job)}, each a list of rewards (money, or an item set).
REWARDS = {
    1: ([100, {"HEAL_BALL": 1, "FRESH_WATER": 1}], [200, {"HEAL_BALL": 2, "FRESH_WATER": 2}],
        [300, {"HEAL_BALL": 1, "SODA_POP": 1, "BREAD": 1}]),
    2: ([200, {"HEAL_BALL": 2, "FRESH_WATER": 2}], [400, {"HEAL_BALL": 1, "SODA_POP": 1, "BREAD": 1}],
        [600, {"HEAL_BALL": 2, "SODA_POP": 2, "BREAD": 2}]),
    3: ([300, {"HEAL_BALL": 1, "SODA_POP": 1, "BREAD": 1}], [600, {"HEAL_BALL": 2, "SODA_POP": 2, "BREAD": 2}],
        [900, {"NEST_BALL": 1, "LEMONADE": 1, "SAUSAGES": 1}] + _STONES1),
    4: ([500, {"HEAL_BALL": 2, "SODA_POP": 2, "BREAD": 2}], [1000, {"NEST_BALL": 1, "LEMONADE": 1, "SAUSAGES": 1}],
        [1500, {"NEST_BALL": 2, "LEMONADE": 2, "SAUSAGES": 2}] + _STONES1),
    5: ([1000, {"NEST_BALL": 1, "LEMONADE": 1, "SAUSAGES": 1}], [2000, {"NEST_BALL": 2, "LEMONADE": 2, "SAUSAGES": 2}],
        [3000, {"REPEAT_BALL": 1, "REVIVE": 1, "PACKAGED_CURRY": 1}] + _STONES2),
    6: ([2000, {"NEST_BALL": 2, "LEMONADE": 2, "SAUSAGES": 2}], [4000, {"REPEAT_BALL": 1, "REVIVE": 1, "PACKAGED_CURRY": 1}],
        [6000, {"REPEAT_BALL": 2, "REVIVE": 2, "PACKAGED_CURRY": 2}] + _STONES2),
    7: ([2500, {"REPEAT_BALL": 1, "REVIVE": 1, "PACKAGED_CURRY": 1}],
        [5000, {"REPEAT_BALL": 2, "REVIVE": 2, "PACKAGED_CURRY": 2}],
        [7500, {"QUICK_BALL": 2, "ETHER": 1, "REVIVE": 3, "MOOMOO_CHEESE": 1}] + _STONES3),
    8: ([4000, {"REPEAT_BALL": 2, "REVIVE": 2, "PACKAGED_CURRY": 2}],
        [8000, {"QUICK_BALL": 2, "ETHER": 2, "REVIVE": 3, "MOOMOO_CHEESE": 1}],
        [12000, {"QUICK_BALL": 2, "MAX_ETHER": 1, "MOOMOO_CHEESE": 2}] + _STONES3),
    9: ([6000, {"QUICK_BALL": 1, "ETHER": 1, "MOOMOO_CHEESE": 1}] + _STONES1,
        [12000, {"QUICK_BALL": 2, "MAX_ETHER": 1, "MOOMOO_CHEESE": 2}] + _STONES2,
        [18000, {"ELIXIR": 1, "MAX_REVIVE": 1, "PP_UP": 1, "RARE_CANDY": 1}]),
    10: ([{"EVERSTONE": 1}], [{"NUGGET": 5}, {"NUGGET": 6}, {"NUGGET": 8}],
         [{"BIG_NUGGET": 10}, {"BIG_NUGGET": 12}, {"BIG_NUGGET": 15}]),
}
RESULTS = ("Completion", "Good job", "Great job")
_JOBS = None


def jobs(game=None):
    """{number: {"company", "summary", "text", "type", "tier", "badges", "after"}} from assets/data/galar_jobs.txt."""
    global _JOBS
    if _JOBS is None:
        base = getattr(getattr(game, "assets", None), "assets_dir", None) or os.path.join(os.path.dirname(__file__), "..", "..", "assets")
        out = {}
        with open(os.path.join(base, "data", "galar_jobs.txt"), encoding="utf-8") as f:
            for line in f:
                if not line.strip() or line.startswith("#"):
                    continue
                n, company, summary, text, kind, tier, unlock = line.rstrip("\n").split("|")
                after = int(unlock.split("#")[1]) if unlock.startswith("Job #") else None
                badges = 0 if unlock == "Start" or after else int(unlock.split()[0])
                out[int(n)] = {"company": company, "summary": summary, "text": text,
                               "type": None if kind == "N/A" else kind.upper(), "tier": TIERS.index(tier) + 1,
                               "badges": badges, "after": after}
        _JOBS = out
    return _JOBS


def state(story):
    s = story.story_flags.get(FLAG)
    if not isinstance(s, dict):
        s = story.story_flags[FLAG] = {}
    s.setdefault("great", [])     # (job numbers with a great job: they open the jobs that name them)
    s.setdefault("gone", {})      # (cancelled today: {"date": [numbers]})
    s.setdefault("out", None)     # (the job now: {"job", "hours", "until", "mons": [records]})
    return s


def badges(story):
    return len(story.badges.get("GALAR", []) or [])


def is_open(story, n, game=None):
    j = jobs(game)[n]
    have = badges(story)
    if j["after"]:
        return j["after"] in state(story)["great"]
    return have >= j["badges"] and not (n not in SEMINARS and j["tier"] in STOPS and have >= STOPS[j["tier"]])


def today():
    return datetime.date.fromtimestamp(NOW()).isoformat()


def board(story, game=None):
    """Today's postings: up to eight of the open jobs (drawn by the date), and the seminars."""
    s = state(story)
    gone = set(s["gone"].get(today(), []))
    s["gone"] = {today(): sorted(gone)}
    open_ = [n for n in jobs(game) if n not in SEMINARS and n not in gone and is_open(story, n, game)]
    rng = random.Random("galar_jobs:" + today())
    picked = sorted(rng.sample(open_, min(BOARD, len(open_))))
    return picked + [n for n in SEMINARS if n not in gone and is_open(story, n, game)]


def label(n, game=None):
    j = jobs(game)[n]
    return "%s: %s" % (j["company"], j["summary"])


def _fit(text, most=31):
    return text if len(text) <= most else text[:most - 3].rstrip() + "..."


def can_send(p):
    return p is not None and not getattr(p, "is_egg", False) and getattr(p, "coop_lent", None) is None


def send(story, n, hours, idxs, game=None):
    """The chosen PC Pokemon leave for job n."""
    s = state(story)
    if s["out"] or not idxs or len(idxs) > MOST[jobs(game)[n]["tier"]]:
        return False
    mons = [story.pc_pokemon[i] for i in idxs]
    if not all(can_send(p) for p in mons):
        return False
    s["out"] = {"job": n, "hours": int(hours), "start": NOW(), "until": NOW() + int(hours) * 3600,
                "mons": [story._pokemon_record(p) for p in mons]}
    for i in idxs:
        story.pc_pokemon[i] = None
    return True


def done(story):
    out = state(story)["out"]
    return bool(out) and NOW() >= float(out["until"])


def result(game, n, mons, rng=None):
    """0 completion, 1 good, 2 great: all the wanted type and the most sent is always great."""
    rng = rng or random
    j = jobs(game)[n]
    most = MOST[j["tier"]]
    want = j["type"]
    match = sum(1 for p in mons if want is None or want in [str(t).upper() for t in (getattr(p, "types", None) or [])])
    share = (match / most + len(mons) / most) / 2
    if match == most:
        return 2
    roll = rng.random()
    return 2 if roll < share * 0.6 else 1 if roll < share else 0


def _welcome_back(game, mons):
    story = game.story_manager
    for p in mons:
        story.deposit_to_pc(p)


def finish(game, cancel=False, rng=None):
    """The Pokemon come back (a finished job: Exp. or effort points, and the reward). Returns the lines to show."""
    rng = rng or random
    story = game.story_manager
    s = state(story)
    out = s["out"]
    if not out:
        return []
    n = int(out["job"])
    mons = [story._load_pokemon(r, game.loader) for r in out["mons"]]
    s["out"] = None
    _welcome_back(game, mons)
    j = jobs(game)[n]
    if cancel:
        gone = s["gone"].setdefault(today(), [])
        gone.append(n)
        return ["The job was cancelled. Your Pokemon came straight back to the PC, with nothing to show for it."]
    how = result(game, n, mons, rng)
    if how == 2 and n not in s["great"]:
        s["great"].append(n)
    lines = ["%s from %s!" % (RESULTS[how], j["company"]), "Your Pokemon are back in the PC."]
    hours = int(out["hours"])
    if n in SEMINARS:
        from src.pokemon import items as itemlib
        stat = SEMINARS[n]
        for p in mons:
            evs = p.__dict__.setdefault("evs", {})
            room = min(itemlib.EV_STAT_CAP - int(evs.get(stat, 0)), itemlib.EV_TOTAL - sum(evs.values()))
            add = max(0, min(SEMINAR_EV * hours, room))
            evs[stat] = int(evs.get(stat, 0)) + add
        lines.append("Each one's %s grew from the seminar!" % stat.replace("SPATK", "Sp. Atk").replace("SPDEF", "Sp. Def").title())
    else:
        from src.pokemon import moves as movelib
        exp = int(EXP[j["tier"]] * LENGTH_SHARE.get(hours, 0.2))
        for p in mons:
            old = p.level
            p.gain_xp(exp)
            movelib.learn_new_moves(game, p, old)
        lines.append("Each Pokemon gained %s Exp. Points!" % format(exp, ","))
    prize = rng.choice(REWARDS[j["tier"]][how])
    if isinstance(prize, int):
        story.money = getattr(story, "money", 0) + prize
        lines.append("You received $%s!" % format(prize, ","))
    else:
        from src.pokemon import forms
        for k, q in prize.items():
            story.add_item(k, q)
            lines.append("You received %s%s!" % (forms.item_label(k), " x%d" % q if q > 1 else ""))
    return lines


def _say(state_, lines):
    say = getattr(state_, "show_message", None) or getattr(state_, "show_dialogue", None)
    say(list(lines))


def _pick(state_, title, rows, chose, lines=()):
    from src.states.systems.pick_list import PickListState
    game = state_.game
    def go():
        end = getattr(state_, "end_npc_interaction", None)   # (the talk's over: the list takes it from here)
        if end and getattr(state_, "npc_active", False):
            end()
        game.change_state(PickListState(game, state_, title, rows, chose))
    say = getattr(state_, "show_message", None) or getattr(state_, "show_dialogue", None)
    if lines and say:
        say(list(lines), callback=go)
    else:
        go()


def _choose_mons(state_, n, hours, chosen=()):
    """Pick the PC's Pokemon one by one (DONE sends them)."""
    game = state_.game
    story = game.story_manager
    most = MOST[jobs(game)[n]["tier"]]
    rows = [("SEND (%d)" % len(chosen), "send")] if chosen else []
    if len(chosen) < most:
        rows += [("%s Lv%d" % (p.display_name, p.level), i) for i, p in enumerate(story.pc_pokemon)
                 if can_send(p) and i not in chosen][:200]

    def chose(v):
        if v is None:
            return
        if v == "send":
            send(story, n, hours, list(chosen), game)
            h = dict(HOURS)[hours]
            _say(state_, ["Your Pokemon set off for %s! (%s: back in %d hour%s.)"
                                  % (jobs(game)[n]["company"], h, hours, "" if hours == 1 else "s")])
            return
        _choose_mons(state_, n, hours, tuple(chosen) + (v,))

    if not rows:
        _say(state_, ["There are no Pokemon in your PC to send."])
        return
    _pick(state_, "SEND %d/%d" % (len(chosen), most), rows, chose)


def _job(state_, n):
    game = state_.game
    j = jobs(game)[n]
    want = "any type" if j["type"] is None else "%s type" % j["type"].title()
    lines = ["%s - %s" % (j["company"], j["summary"]), j["text"],
             "(Tier %s: up to %d Pokemon, %s.)" % (TIERS[j["tier"] - 1], MOST[j["tier"]], want)]
    _pick(state_, "HOW LONG?", [(name.upper() + " (%dH)" % h, h) for h, name in HOURS],
          lambda h: h and _choose_mons(state_, n, h), lines)


def event(state_, ev, lines, show):
    """The Rotomi: a finished job comes home; one still out can be cancelled; else today's board (+ the Card Maker)."""
    from src.world import galar_card
    game = state_.game
    story = game.story_manager
    s = state(story)
    if s["out"]:
        if done(story):
            return show(finish(game))
        left = int(max(0, float(s["out"]["until"]) - NOW()))
        n = int(s["out"]["job"])

        def chose(v):
            if v == "cancel":
                _say(state_, finish(game, cancel=True))
            else:
                galar_card.rotomi_pick(state_, v)
        _pick(state_, "POKE JOB", [("CANCEL THE JOB", "cancel"), ("KEEP WORKING", None)] + galar_card.rotomi_rows(), chose,
              ["Rotomi: Your Pokemon are working for %s. Back in %d h %02d min." % (jobs(game)[n]["company"],
                                                                                    left // 3600, left % 3600 // 60)])
        return True
    rows = [(_fit(label(n, game)), n) for n in board(story, game)]
    hello = ["Rotomi: Here are today's Poke Jobs!"] if rows else ["Rotomi: No Poke Jobs today. Check back tomorrow!"]
    # (the League Card's Card Maker lives here too: G9 12-15, src/world/galar_card.py)
    _pick(state_, "POKE JOBS", rows + galar_card.rotomi_rows(),
          lambda n: galar_card.rotomi_pick(state_, n) or (isinstance(n, int) and n and _job(state_, n)), hello)
    return True
