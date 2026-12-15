"""Poke Pelago (Alola gap G10, 12-14 - Jordan: two islands, Aplenny and Avue, and Mohn's scene; not walkable - a screen in
the look of the game's own island view). Sun / Moon and Ultra Sun / Ultra Moon's islands for your PC Pokemon, reached from
the MENU once Mohn has told you about them on Route 7 after Kiawe's trial (USUM). Facts from Bulbapedia's "Poke Pelago";
the islands' own rules, in our words:

- Isle Abeens: the home island, there from the start. Its Poke Beanstalk drops Poke Beans (Plain, Patterned, Rainbow) -
  tap it, then tap the beans to pick them up (20 at most on the ground). Its wild visitors are left out (two islands).
- Mohn's Raft Hut: develop an island (each phase needs that many Pokemon in your PC, and Plain Beans to feed them while
  they build), swap Patterned / Rainbow Beans for Plain ones (3 / 7, not past 300 Plain), and send a Bean Bottle once a
  day (seven Plain Beans come back). Every island at phase 3: ten Rainbow Beans.
- Isle Aplenny: plant Berries from the Bag (6 / 12 / 18 by phase); they grow on the real clock, by each Berry's time, and
  give two / three times as many at phases 2 / 3.
- Isle Avue: hot springs (one / two / three baths of six by phase). Each "relaxation" (every 4 / 2 / 1 hours by phase)
  a Pokemon gains 5 friendship, an Egg a step toward hatching. Left in a day, a bath's Pokemon overheat and lose 5
  instead - tap the bath's sign to cool them down. A ready Egg hatches when you tap it.
- Each island's crate: Poke Beans in it make its clock run twice as fast (Plain 20 minutes, Patterned an hour, Rainbow
  two; 20 / 30 / 50 beans by phase).

State: story flag "al_pelago" (a dict); open once "al_pelago_open" is set (Mohn's Route 7 event: {"world": "pelago",
"open": true}). The screen: src/states/pelago.py. RNG and NOW are module globals a check can replace."""
import datetime
import random
import time

FLAG = "al_pelago"
OPEN = "al_pelago_open"
ISLES = ("abeens", "aplenny", "avue")
NAMES = {"abeens": "Isle Abeens", "aplenny": "Isle Aplenny", "avue": "Isle Avue"}
KINDS = ("plain", "patterned", "rainbow")
# island: {phase: (Pokemon in the PC, Plain Beans)}
DEVELOP = {"abeens": {2: (15, 30), 3: (30, 90)},
           "aplenny": {1: (15, 15), 2: (30, 60), 3: (45, 135)},
           "avue": {1: (60, 60), 2: (75, 150), 3: (90, 240)}}
PLOTS = {0: 0, 1: 6, 2: 12, 3: 18}
BATHS = {0: 0, 1: 1, 2: 2, 3: 3}
BATH_SIZE = 6
RELAX_HOURS = {1: 4, 2: 2, 3: 1}
OVERHEAT_HOURS = 24
FRIENDSHIP = 5
CRATE_MINUTES = {"plain": 20, "patterned": 60, "rainbow": 120}
CRATE_SIZE = {1: 20, 2: 30, 3: 50}
GROUND_MAX = 20
STALK = {1: 10, 2: 20, 3: 30}       # (beans the stalk holds at once, by phase - ours; Bulbapedia: it grows with the phase)
STALK_REFILL_HOURS = 3              # (it makes new beans "at random times through the day" - ours: a fresh load every 3 hours)
DROP_WEIGHTS = (85, 13, 2)          # (plain / patterned / rainbow - ours)
BOTTLE = 7
SWAP = {"patterned": 3, "rainbow": 7}
SWAP_CAP = 300
BEAN_CAP = 999
EGG_STEPS = 1                       # (an Egg's steps a relaxation: breeding.HATCH_TRAVELS to hatch)
RNG = random.Random()
NOW = time.time


# ---------------------------------------------------------------- state
def state(story):
    s = story.story_flags.get(FLAG)
    if not isinstance(s, dict):
        s = {}
    s.setdefault("beans", {k: 0 for k in KINDS})
    s.setdefault("phase", {"abeens": 1, "aplenny": 0, "avue": 0})
    s.setdefault("ground", [])
    s.setdefault("stalk", STALK[1])
    s.setdefault("stalk_at", NOW())
    s.setdefault("bottle", "")
    s.setdefault("crate", {})
    s.setdefault("plots", [])
    s.setdefault("baths", [])
    story.story_flags[FLAG] = s
    return s


def unlocked(story):
    return str(story.get_current_region() or "").upper() == "ALOLA" and bool(story.story_flags.get(OPEN))


def phase(story, isle):
    return int(state(story)["phase"].get(isle, 0) or 0)


def beans(story, kind="plain"):
    return int(state(story)["beans"].get(kind, 0) or 0)


def add_beans(story, kind, n):
    b = state(story)["beans"]
    b[kind] = max(0, min(BEAN_CAP, int(b.get(kind, 0) or 0) + n))


def pc_count(story):
    return sum(1 for p in story.pc_pokemon if p is not None)


# ---------------------------------------------------------------- the crates: the clock twice as fast
def crate_until(story, isle):
    return float((state(story)["crate"].get(isle) or [0, 0])[1])


def fill_crate(story, isle, kind, n):
    """n beans of a kind into an island's crate: (ok, line)."""
    s = state(story)
    if crate_until(story, isle) > NOW():
        return False, "The crate still has beans in it. Add more once they're gone."
    n = min(n, beans(story, kind), CRATE_SIZE.get(max(1, phase(story, isle)), 20))
    if n <= 0:
        return False, "You don't have any of those beans."
    add_beans(story, kind, -n)
    now = NOW()
    s["crate"][isle] = [now, now + n * CRATE_MINUTES[kind] * 60]
    return True, "The Pokemon dig in! Time runs twice as fast on %s for a while." % NAMES[isle]


def elapsed(story, isle, since, now=None):
    """Seconds an island's clock has run since `since`: the crate's time counts twice."""
    now = NOW() if now is None else now
    base = max(0.0, now - since)
    a, b = state(story)["crate"].get(isle) or [0, 0]
    extra = max(0.0, min(now, b) - max(since, a))
    return base + extra


# ---------------------------------------------------------------- Isle Abeens: the beanstalk
def refill_stalk(story):
    s = state(story)
    cap = STALK.get(phase(story, "abeens"), 10)
    gone = elapsed(story, "abeens", float(s["stalk_at"]))
    if gone >= STALK_REFILL_HOURS * 3600:
        s["stalk"] = cap
        s["stalk_at"] = NOW()


def shake(story, n=None):
    """The beanstalk shaken (a tap, or arriving): beans fall to the ground. Returns how many fell."""
    s = state(story)
    refill_stalk(story)
    room = GROUND_MAX - len(s["ground"])
    n = RNG.randint(1, 3) if n is None else n
    n = max(0, min(n, room, int(s["stalk"])))
    for _ in range(n):
        s["ground"].append(RNG.choices(KINDS, weights=DROP_WEIGHTS)[0])
    s["stalk"] = int(s["stalk"]) - n
    return n


def pick_up(story, i):
    """The i-th bean on the ground picked up: its kind (None if there isn't one)."""
    g = state(story)["ground"]
    if not 0 <= i < len(g):
        return None
    kind = g.pop(i)
    add_beans(story, kind, 1)
    return kind


# ---------------------------------------------------------------- Mohn's Raft Hut
def can_develop(story, isle):
    """(next phase, PC Pokemon needed, Plain Beans needed) or None if it's done."""
    nxt = phase(story, isle) + 1
    need = DEVELOP[isle].get(nxt)
    return (nxt,) + need if need else None


def develop(story, isle):
    """(ok, lines)."""
    nd = can_develop(story, isle)
    if not nd:
        return False, ["Mohn: %s is as grand as it gets!" % NAMES[isle]]
    nxt, mons, cost = nd
    if pc_count(story) < mons:
        return False, ["Mohn: To build that, I'll need %d Pokemon in your Boxes to help. You have %d." % (mons, pc_count(story))]
    if beans(story) < cost:
        return False, ["Mohn: The workers will need %d Plain Beans to keep going. You have %d." % (cost, beans(story))]
    add_beans(story, "plain", -cost)
    s = state(story)
    s["phase"][isle] = nxt
    lines = ["Mohn: Your Pokemon got right to it! %s is now at phase %d." % (NAMES[isle], nxt)]
    if all(phase(story, i) >= 3 for i in ISLES) and not s.get("all_done"):
        s["all_done"] = True
        add_beans(story, "rainbow", 10)
        lines.append("Mohn: Every island, all built! Take these ten Rainbow Beans - you earned them.")
    return True, lines


def swap(story, kind):
    """One Patterned / Rainbow Bean for Plain ones: (ok, line)."""
    if beans(story) >= SWAP_CAP:
        return False, "Mohn: You've got plenty of Plain Beans already!"
    if beans(story, kind) <= 0:
        return False, "Mohn: You don't have any of those."
    add_beans(story, kind, -1)
    add_beans(story, "plain", SWAP[kind])
    return True, "Mohn: One %s Bean for %d Plain Beans. Here you go!" % (kind.title(), SWAP[kind])


def bottle(story):
    """The day's Bean Bottle: (ok, line)."""
    s = state(story)
    today = datetime.date.fromtimestamp(NOW()).isoformat()
    if s.get("bottle") == today:
        return False, "Mohn: You've sent one today. The sea needs time to bring it back!"
    s["bottle"] = today
    add_beans(story, "plain", BOTTLE)
    return True, "Off it floats... and back it comes with %d Plain Beans inside!" % BOTTLE


# ---------------------------------------------------------------- Isle Aplenny: Berries
def _berry_info(name):
    from src.world import berry_farm
    key = str(name).upper().replace("_BERRY", "")
    hours, least, _most = berry_farm.BERRIES.get(key, (24, 2, 5))[:3]
    return hours, max(1, least)


def plots(story):
    """The plots in use, at least as many as the phase allows (None: empty)."""
    s = state(story)
    n = PLOTS.get(phase(story, "aplenny"), 0)
    while len(s["plots"]) < n:
        s["plots"].append(None)
    return s["plots"][:n]


def plant(story, i, berry):
    s = state(story)
    plots(story)
    if story.inventory.get(berry, 0) <= 0 or not (0 <= i < PLOTS.get(phase(story, "aplenny"), 0)) or s["plots"][i]:
        return False
    story.inventory[berry] = story.inventory.get(berry, 0) - 1
    s["plots"][i] = {"berry": berry, "at": NOW()}
    return True


def growth(story, i):
    """A plot's growth, 0..1 (1: ready to pick)."""
    p = plots(story)[i]
    if not p:
        return 0.0
    hours, _ = _berry_info(p["berry"])
    return min(1.0, elapsed(story, "aplenny", float(p["at"])) / (hours * 3600))


def harvest(story, i):
    """A ripe plot picked: (berry, count) into the Bag, or None."""
    if growth(story, i) < 1.0:
        return None
    p = state(story)["plots"][i]
    _h, least = _berry_info(p["berry"])
    n = least * max(1, phase(story, "aplenny"))
    story.inventory[p["berry"]] = story.inventory.get(p["berry"], 0) + n
    state(story)["plots"][i] = None
    return p["berry"], n


# ---------------------------------------------------------------- Isle Avue: the hot springs
def baths(story):
    s = state(story)
    n = BATHS.get(phase(story, "avue"), 0)
    while len(s["baths"]) < n:
        s["baths"].append({"mons": [], "since": NOW(), "applied": 0, "hot_after": NOW() + OVERHEAT_HOURS * 3600})
    return s["baths"][:n]


def bath_mons(story, b):
    """[(pc index, Pokemon)] in bath b - a slot whose Pokemon moved is let go."""
    area = baths(story)[b]
    out, keep = [], []
    for idx, sid in area["mons"]:
        p = story.pc_pokemon[idx] if 0 <= idx < len(story.pc_pokemon) else None
        if p is not None and int(getattr(p, "id", 0)) == sid:
            out.append((idx, p))
            keep.append([idx, sid])
    area["mons"] = keep
    return out


def bathing(story):
    return {idx for b in range(len(baths(story))) for idx, _p in bath_mons(story, b)}


def _restart(area):
    area["since"] = NOW()
    area["applied"] = 0
    area["hot_after"] = NOW() + OVERHEAT_HOURS * 3600


def add_to_bath(story, b, idx):
    area = baths(story)[b]
    p = story.pc_pokemon[idx]
    if p is None or idx in bathing(story) or len(bath_mons(story, b)) >= BATH_SIZE:
        return False
    settle(story)
    area["mons"].append([idx, int(p.id)])
    _restart(area)
    return True


def remove_from_bath(story, b, idx):
    settle(story)
    area = baths(story)[b]
    area["mons"] = [m for m in area["mons"] if m[0] != idx]
    if area["mons"]:
        _restart(area)


def overheated(story, b):
    area = baths(story)[b]
    return bool(bath_mons(story, b)) and NOW() >= float(area["hot_after"])


def cool(story, b):
    """The sign tapped: an overheated bath's Pokemon perk up (not again for 25 hours)."""
    if overheated(story, b):
        settle(story)
        baths(story)[b]["hot_after"] = NOW() + (OVERHEAT_HOURS + 1) * 3600
        return True
    return False


def settle(story):
    """Every bath's relaxations since last time: friendship up (down once overheated), Eggs a step nearer hatching."""
    period = RELAX_HOURS.get(phase(story, "avue"), 4) * 3600
    from src.pokemon import breeding
    for b, area in enumerate(baths(story)):
        mons = bath_mons(story, b)
        if not mons:
            continue
        ticks = int(elapsed(story, "avue", float(area["since"])) // period)
        for k in range(int(area["applied"]) + 1, ticks + 1):
            at = float(area["since"]) + k * period
            hot = at > float(area["hot_after"])
            for _idx, p in mons:
                if getattr(p, "is_egg", False):
                    p.egg_steps = min(breeding.HATCH_TRAVELS, int(getattr(p, "egg_steps", 0) or 0) + EGG_STEPS)
                else:
                    f = int(getattr(p, "friendship", 0) or 0) + (-FRIENDSHIP if hot else FRIENDSHIP)
                    p.friendship = max(0, min(255, f))
        area["applied"] = max(int(area["applied"]), ticks)


def egg_ready(p):
    from src.pokemon import breeding
    return getattr(p, "is_egg", False) and int(getattr(p, "egg_steps", 0) or 0) >= breeding.HATCH_TRAVELS


def mood(p, hot=False):
    """Mohn's word on a bathing Pokemon (Bulbapedia's bands, in our words)."""
    if getattr(p, "is_egg", False):
        return "Mohn: That Egg is ready to hatch! Give it a tap." if egg_ready(p) else "Mohn: That Egg is nice and warm in there."
    if hot:
        return "Mohn: It's had all the heat it can take! But seeing you perked it right up."
    f = int(getattr(p, "friendship", 0) or 0)
    if f >= 255:
        return "Mohn: %s couldn't be any more relaxed if it tried!" % p.display_name
    if f >= 200:
        return "Mohn: %s looks mighty relaxed!" % p.display_name
    if f >= 100:
        return "Mohn: %s seems pretty relaxed." % p.display_name
    return "Mohn: %s is taking a liking to Isle Avue." % p.display_name


# ---------------------------------------------------------------- the PC Pokemon seen about the islands
def visitors(story, isle, n):
    """Up to n of your PC Pokemon (not Eggs, not bathing) out on an island, the same ones all day."""
    pool = [(i, p) for i, p in enumerate(story.pc_pokemon) if p is not None and not getattr(p, "is_egg", False)]
    skip = bathing(story)
    pool = [x for x in pool if x[0] not in skip]
    day = datetime.date.fromtimestamp(NOW()).toordinal()
    r = random.Random(hash((isle, day)) & 0xFFFFFFFF)
    r.shuffle(pool)
    return pool[:n]


# ---------------------------------------------------------------- events
def event(state_, ev, lines, show):
    """{"world": "pelago", "open": true} - Mohn tells you about the islands: Poke Pelago opens (the MENU's POKE PELAGO)."""
    story = state_.game.story_manager
    if ev.get("open"):
        first = not story.story_flags.get(OPEN)
        story.story_flags[OPEN] = True
        state(story)
        if first:
            add_beans(story, "plain", 10)
        said = list(lines or [])
        if first:
            said.append("(POKE PELAGO is now in the MENU. Mohn gave you 10 Plain Beans!)")
        return show(said or ["..."])
    return show(list(lines or ["..."]))
