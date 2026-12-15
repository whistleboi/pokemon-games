"""The Battle Chateau as X plays it (Kalos canon gap G4, Jordan 12-14; Bulbapedia's Battle Chateau page, X's own nobles
from its trainer table: assets/data/kalos_chateau.json, kanto_handoff/kalos_map_tools/xchateau.py).

- Your title: Baron / Baroness to start (Hennessy's welcome), then Viscount 5 points, Earl / Countess 30, Marquis /
  Marchioness 100, Duke / Duchess 300, Grand Duke / Grand Duchess 1000. A win is worth the noble's rank: 1, 2, 3, 4, 5, 10
  (a Gym Leader 5, or 6 for their stronger team; the Elite Four 8; Diantha 10). A new title is given as you next come
  through the front hall (X: by the Maid as you go to leave; Grand Duke by Hennessy himself).
- Who is in: 6 nobles to begin with (7, 8, 9, 10, 10 by your title), anyone of your title or lower; one new noble every 6
  minutes (3 with a Writ of Invitation, 1 with a Silver one), the oldest leaving. Each battles you once while they're in.
  Gym Leaders join once you've beaten them and are a Marquis; their stronger teams, the Elite Four and Hennessy's Duke
  rank once you're a Duke and the Champion; Diantha once you're Grand Duke.
- Writs from the lady by the door, until midnight: Invitation ($50,000), Silver Invitation ($100,000, Marquis), Gold
  Invitation (+50% prize money, $100,000, Earl), Challenge (+5 levels, $50,000, Viscount), Blue Challenge (-10, $10,000,
  Duke), Red Challenge (+10, $100,000, Duke), Black Challenge (+20, $300,000, Grand Duke).
- Now and then a noble leaves a prize: Pearl, Stardust, Big Pearl, Star Piece by rank; a Gym Leader a Nugget (a Pearl
  String for the stronger team); a Duke or Duchess a Nugget; the Elite Four and Hennessy a Big Nugget; Diantha a Comet Shard.
- Duchess Malva beaten here: battle_chateau_cleared (the Journal's side mission).
The map (kalos.py): 10 spots in the Chateau's rooms, each showing the noble in that slot by look
("world:kalos_chateau:slot:<i>:<look>"); talking to one battles them (event {"world": "kalos_chateau", "slot": i}).

State: story_flags["xy_chateau"] = {"points", "rank" (given), "present": [[noble id, battled], ...], "next" (time of the
next arrival), "news" (the latest arrival's id, not yet announced), "writs": {key: "YYYY-MM-DD"}}.
"""
import datetime
import json
import os
import random
import time

EVENT_HANDLES = ("flag",)
THRESHOLDS = (0, 5, 30, 100, 300, 1000)
COUNTS = (6, 7, 8, 9, 10, 10)
TITLES = (("Baron", "Baroness"), ("Viscount", "Viscountess"), ("Earl", "Countess"), ("Marquis", "Marchioness"),
          ("Duke", "Duchess"), ("Grand Duke", "Grand Duchess"))
POINTS = (1, 2, 3, 4, 5, 10)
ARRIVE_MIN = 6
SLOTS = 10
PRIZE_CHANCE = 1 / 3
RANK_PRIZE = ("PEARL", "STARDUST", "BIG_PEARL", "STAR_PIECE", "NUGGET", "COMET_SHARD")
LEADER_BADGE = {"viola": "BUG", "grant": "CLIFF", "korrina": "RUMBLE", "ramos": "PLANT", "clemont": "VOLTAGE",
                "valerie": "FAIRY", "olympia": "PSYCHIC", "wulfric": "ICEBERG"}
CHAMPION = "beat_kalos_champion"
# key: (name, cost, rank first sold, what it does)
WRITS = {"invite": ("Writ of Invitation", 50000, 0, "a new noble every 3 minutes"),
         "silver": ("Silver Writ of Invitation", 100000, 3, "a new noble every minute"),
         "gold": ("Gold Writ of Invitation", 100000, 2, "50% more prize money"),
         "challenge": ("Writ of Challenge", 50000, 1, "the nobles' Pokemon 5 levels higher"),
         "blue": ("Blue Writ of Challenge", 10000, 4, "the nobles' Pokemon 10 levels lower"),
         "red": ("Red Writ of Challenge", 100000, 4, "the nobles' Pokemon 10 levels higher"),
         "black": ("Black Writ of Challenge", 300000, 5, "the nobles' Pokemon 20 levels higher")}
LEVEL_WRITS = {"challenge": 5, "blue": -10, "red": 10, "black": 20}
# a look: (overworld sheet, battle sprite) - the Elite Four's, the Leaders' and Diantha's are their own
LOOKS = {"rich_boy": ("kx_gentleman.png", "exdy_richboy.png"), "butler": ("kx_butler.png", "exdy_butler.png"),
         "monsieur": ("kx_gentleman.png", "sd_gentleman-gen6xy.png"), "lady": ("kx_lady.png", "exdy_lady.png"),
         "maid": ("kx_woman.png", "exdy_maid.png"), "madame": ("kx_lady.png", "sd_madame-gen6.png"),
         "furisode": ("kx_furisode_1.png", "exdy_furisodegirl.png")}
PEOPLE = ("viola", "grant", "korrina", "ramos", "clemont", "valerie", "olympia", "wulfric", "malva", "siebold", "wikstrom",
          "drasna", "diantha")
MEGA = {"korrina": 448, "diantha": 282}

_NOBLES = None


def nobles():
    global _NOBLES
    if _NOBLES is None:
        here = os.path.dirname(os.path.abspath(__file__))
        with open(os.path.join(here, "..", "..", "assets", "data", "kalos_chateau.json"), encoding="utf-8") as f:
            _NOBLES = {n["id"]: n for n in json.load(f)["nobles"]}
    return _NOBLES


def look_key(n):
    return n["who"] if n.get("who") else n["look"]


def all_looks():
    return list(LOOKS) + list(PEOPLE)


def _now():
    return time.time()


def _today():
    return datetime.date.fromtimestamp(_now()).isoformat()


def female(story):
    from src.world import kalos_story
    return kalos_story.female(story)


def _state(story):
    f = story.story_flags
    st = f.get("xy_chateau")
    if not isinstance(st, dict):
        # (a save from before 12-14: the old ladder's titles - two wins a title - carried over as points)
        old = max([n for n in range(1, 11) if f.get("xy_chateau_%d" % n)] + [10 if f.get("battle_chateau_cleared") else 0])
        rank = min(4, old // 2)
        st = f["xy_chateau"] = {"points": THRESHOLDS[rank], "rank": rank, "present": [], "next": 0, "news": None, "writs": {}}
    st.setdefault("writs", {})
    return st


def points(story):
    return int(_state(story)["points"])


def rank(story):
    """The title you've been given (0 Baron .. 5 Grand Duke)."""
    return int(_state(story)["rank"])


def earned(story):
    """The title your points are worth."""
    p = points(story)
    return max(i for i, t in enumerate(THRESHOLDS) if p >= t)


def title(story, r=None):
    r = rank(story) if r is None else r
    return TITLES[r][1 if female(story) else 0]


def writ_on(story, key):
    return _state(story)["writs"].get(key) == _today()


def _beaten_leader(story, who):
    return LEADER_BADGE[who] in ((getattr(story, "badges", None) or {}).get("KALOS") or [])


def eligible(story):
    """The nobles who may come in now, by your title (X's rules for the Leaders, the Elite Four and Diantha)."""
    r = rank(story)
    champ = bool(story.story_flags.get(CHAMPION))
    out = []
    for n in nobles().values():
        if n["rank"] > r:
            continue
        if n["look"] == "leader":
            strong = max(n["levels"]) >= 50
            if not _beaten_leader(story, n["who"]):
                continue
            if strong != (r >= 4 and champ):   # (their stronger team replaces the first once you're a Duke and the Champion)
                continue
        elif n["look"] in ("elite", "champion") and not champ:
            continue
        elif n["name"].endswith("Hennessy") and not (r >= 4 and champ):
            continue
        out.append(n["id"])
    return out


def _interval(story):
    return 60 if writ_on(story, "silver") else 180 if writ_on(story, "invite") else ARRIVE_MIN * 60


def refresh(story):
    """Bring the room up to date: the first six, then one in every few minutes (the oldest out)."""
    st = _state(story)
    pool = eligible(story)
    if not pool:
        return st["present"]
    want = COUNTS[rank(story)]
    now = _now()
    if not st["present"]:
        st["present"] = [[i, False] for i in random.sample(pool, min(want, len(pool)))]
        st["next"] = now + _interval(story)
        return st["present"]
    n = 0
    while now >= float(st["next"]) and n < SLOTS:
        here = {p[0] for p in st["present"]}
        new = [i for i in pool if i not in here] or pool
        pick = random.choice(new)
        st["present"].append([pick, False])
        st["news"] = pick
        while len(st["present"]) > want:
            st["present"].pop(0)
        st["next"] = float(st["next"]) + _interval(story)
        n += 1
    if n >= SLOTS:
        st["next"] = now + _interval(story)
    while len(st["present"]) < min(want, len(pool)):   # (a new title: more room)
        here = {p[0] for p in st["present"]}
        new = [i for i in pool if i not in here]
        if not new:
            break
        st["present"].append([random.choice(new), False])
    return st["present"]


def in_slot(story, i):
    """The noble in spot i now, or None (entry [id, battled])."""
    pres = refresh(story)
    return pres[i] if 0 <= i < len(pres) else None


def condition(story, arg):
    """slot:<i>:<look> - spot i holds a noble of that look; rank_up - a new title waits; news - someone new came in."""
    if arg.startswith("slot:"):
        _s, i, look = arg.split(":", 2)
        e = in_slot(story, int(i))
        return bool(e) and look_key(nobles()[e[0]]) == look
    if arg == "rank_up":
        return earned(story) > rank(story)
    if arg == "news":
        refresh(story)
        return _state(story).get("news") is not None
    if arg.startswith("rank:"):
        return rank(story) >= int(arg[5:])
    return False


def _level_shift(story):
    return sum(v for k, v in LEVEL_WRITS.items() if writ_on(story, k))


def battle_info(story, n):
    shift = _level_shift(story)
    who = n.get("who")
    spr = "%s.png" % who if who else LOOKS[n["look"]][1]
    info = {"name": n["name"], "class": "NOBILITY", "sprite": spr, "team": list(n["team"]),
            "levels": [max(1, min(100, lv + shift)) for lv in n["levels"]], "rewards": {"balls": 3 if n["rank"] < 3 else 5},
            "dialogue": {"player_won": ["%s: Splendid! You battle with true nobility." % n["name"]]}}
    if who in MEGA and MEGA[who] in n["team"]:
        info["mega"] = MEGA[who]
    return info


def worth(n):
    if n["look"] == "leader":
        return 6 if max(n["levels"]) >= 50 else 5
    if n["look"] == "elite":
        return 8
    return POINTS[n["rank"]]


def prize(n):
    if n["look"] == "leader":
        return "PEARL_STRING" if max(n["levels"]) >= 50 else "NUGGET"
    if n["look"] in ("elite",) or n["name"].endswith("Hennessy"):
        return "BIG_NUGGET"
    return RANK_PRIZE[n["rank"]]


def event(state, ev, lines, show):
    story = state.game.story_manager
    if "slot" in ev:
        return _talk(state, story, int(ev["slot"]), show)
    if ev.get("writ"):
        return _writs(state, story, show)
    if ev.get("rank_up"):
        return _rank_up(story, show)
    if ev.get("news"):
        st = _state(story)
        nid, st["news"] = st.get("news"), None
        show(["(A new arrival at the Chateau: %s!)" % nobles()[nid]["name"]] if nid in nobles() else ["..."])
        return True
    if ev.get("host"):
        r, p = rank(story), points(story)
        nxt = ("%d more points to %s." % (THRESHOLDS[r + 1] - p, title(story, r + 1))) if r < 5 else "There's no higher title."
        show(["Hennessy: Welcome back, %s {player_name}! You hold %d noble points. %s" % (title(story), p, nxt)])
        return True
    show(list(lines or ["..."]))
    return True


def _talk(state, story, i, show):
    e = in_slot(story, i)
    if not e:
        show(["..."])
        return True
    n = nobles()[e[0]]
    if e[1]:
        show(["%s: What a battle that was! Let us have another when next we meet." % n["name"]])
        return True
    from src.states.overworld.common import _start_event_battle, _say_then
    game = state.game

    def go():
        intro = _start_event_battle(game, story.current_area_key, battle_info(story, n), None)
        battle = getattr(intro, "next_state", None) or intro
        battle.facility = {"world": "kalos_chateau", "slot": i, "id": n["id"]}
        game.change_state(intro)
    _say_then(state, ["%s: %s {player_name}, is it? Shall we?" % (n["name"], title(story))], go)
    return True


def after_battle(game, info, won):
    story = game.story_manager
    n = nobles().get(info.get("id"))
    if n is None:
        return []
    if not won:
        return ["%s: A fine effort. Do challenge me again." % n["name"]]
    st = _state(story)
    for e in st["present"]:
        if e[0] == n["id"]:
            e[1] = True
    gain = worth(n)
    st["points"] = min(4095, int(st["points"]) + gain)
    out = ["You earned %d noble point%s! (%d in all)" % (gain, "" if gain == 1 else "s", st["points"])]
    if writ_on(story, "gold"):
        extra = int(20 * max(n["levels"]) * 0.5)
        story.money = getattr(story, "money", 0) + extra
        out.append("The Gold Writ: $%d more!" % extra)
    if random.random() < PRIZE_CHANCE:
        item = prize(n)
        story.inventory[item] = story.inventory.get(item, 0) + 1
        out.append("%s left you a gift: %s!" % (n["name"], item.replace("_", " ").title()))
    if n["name"].endswith("Malva"):
        story.story_flags["battle_chateau_cleared"] = True
    if earned(story) > rank(story):
        out.append("(Your new title will be announced as you pass through the front hall.)")
    return out


def _rank_up(story, show):
    st = _state(story)
    r = earned(story)
    if r <= rank(story):
        show(["..."])
        return True
    st["rank"] = r
    t = title(story, r)
    if r == 5:
        show(["(The hall falls quiet. The nobles step aside, and Duke Hennessy comes forward.)",
              "Hennessy: {player_name}, no one in the Chateau stands above you now.",
              "Hennessy: I hereby bestow upon you the title of %s!" % t, "(Hennessy bows deeply and walks away.)"])
    else:
        show(["Maid: Pardon me! For your many victories, you are now %s {player_name}! Congratulations!" % t])
    return True


def _writs(state, story, show):
    from src.states.overworld.common import _say_then
    from src.states.systems.pick_list import PickListState
    game = state.game
    r = rank(story)
    rows = [("%s - $%s%s" % (name, format(cost, ","), " (on today)" if writ_on(story, k) else ""), k)
            for k, (name, cost, need, _what) in WRITS.items() if r >= need]

    def picked(k):
        if k is None:
            return show(["Maid: Very well. Enjoy the Chateau!"])
        name, cost, _need, what = WRITS[k]
        if writ_on(story, k):
            return show(["Maid: Your %s is already in effect until midnight." % name])
        if getattr(story, "money", 0) < cost:
            return show(["Maid: I'm afraid a %s is $%s." % (name, format(cost, ","))])
        story.money -= cost
        _state(story)["writs"][k] = _today()
        show(["Maid: Your %s is issued - %s, until midnight." % (name, what)])
    _say_then(state, ["Maid: Writs of the Chateau, issued until midnight. Which would you like?"],
              lambda: game.change_state(PickListState(game, state, "WRITS", rows, picked)))
    return True
