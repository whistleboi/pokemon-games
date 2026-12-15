"""The Cram-o-matic (Galar canon gap G13, batch 1, 12-15 - Bulbapedia's "Cram-o-matic").

Hyde's robot in the Master Dojo: give him 500 W once to get it working, then feed it four items from the Bag
(Treasures, Berries, Other Items - here: anything in its table, src/world/galar_cram_data.py) for one new item:
- four Apricorns: a Poke Ball by their colours (1% of the time, five of it);
- the same item 1st, 3rd and 4th (any 2nd) of a special recipe: its fixed output (three Bottle Caps: a Gold Bottle Cap
  - Jordan 12-14 kept the Bottle Cap recipes);
- else the first item's type and the four values' total pick the output from the table.
A TR out of it is our TM for that move (tutors sell their TMs, 11-19); the six TR moves with no TM here, and the Cracked
Pot (not in the game), give a Star Piece instead (ours). Map event: {"world": "galar_cram"} (the Cram-o-matic, by Hyde).
"""
import random

from src.world import galar_cram_data as data

ON_FLAG = "gl_cram_on"
FIX_PRICE = 500   # (W)
FALLBACK = "STAR_PIECE"
_APRICORN = {"Black": "BLK", "Blue": "BLU", "Green": "GRN", "Pink": "PNK", "Red": "RED", "White": "WHT", "Yellow": "YLW"}
_ALIAS = {"Leek": "STICK", "Poke Ball": "POKE_BALLS", "Poké Ball": "POKE_BALLS"}


def key(name):
    """The game's item name -> our item key."""
    if name in _ALIAS:
        return _ALIAS[name]
    if name.endswith(" Apricorn"):
        return _APRICORN[name.split()[0]] + "_APRICORN"
    if name.endswith(" Feather"):   # (our Wings)
        return name.split()[0].upper() + "_WING"
    return name.upper().replace("'", "").replace(".", "").replace("-", "_").replace(" ", "_")


INPUT_KEYS = {key(n): (t, v, n) for n, (t, v) in data.INPUTS.items()}


def usable(story):
    """[(item key, how many)] of the Bag's items the machine takes."""
    inv = story.inventory
    return sorted(((k, int(inv.get(k, 0) or 0)) for k in INPUT_KEYS if int(inv.get(k, 0) or 0) > 0),
                  key=lambda kv: INPUT_KEYS[kv[0]][2])


def column(total):
    return 0 if total <= 20 else min(14, (total - 21) // 10 + 1)


def _out(game, cell, rng):
    from src.pokemon import items as itemlib
    if isinstance(cell, list):   # (the Sweets: Strawberry the most common)
        cell = rng.choices(cell, weights=[3] + [1] * (len(cell) - 1))[0]
    if cell.startswith("TR") and cell[2:].isdigit():
        from src.world import galar_watts
        got = galar_watts.tr(game, int(cell[2:]))
        return got[0] if got else FALLBACK
    k = key(cell)
    return k if itemlib.known(k) or k in INPUT_KEYS else FALLBACK


def result(game, four, rng=random):
    """(item key, count) for four item keys, in the order fed in."""
    names = [INPUT_KEYS[k][2] for k in four]
    if all(n.endswith(" Apricorn") for n in names):
        row = []
        for n in names:   # (each Apricorn: a quarter of the odds)
            third, fourth, rare = data.APRICORN_BALLS[n.split()[0]]
            row += [("Poke Ball", 24.7), ("Great Ball", 24.7), (third, 24.7), (fourth, 24.7), (rare, 1.0),
                    ("Safari Ball", 0.1), ("Sport Ball", 0.1)]
        ball = rng.choices([b for b, _w in row], weights=[w for _b, w in row])[0]
        return key(ball), (5 if rng.random() < 0.01 else 1)
    if names[0] == names[2] == names[3] and names[0] in data.SPECIAL:
        return key(data.SPECIAL[names[0]]), 1
    kind = INPUT_KEYS[four[0]][0]
    total = sum(INPUT_KEYS[k][1] for k in four)
    return _out(game, data.OUTPUTS[kind][column(total)], rng), 1


def cram(game, four, rng=random):
    """Feed four items: they leave the Bag, the output goes in. Returns (item, count)."""
    inv = game.story_manager.inventory
    for k in four:
        inv[k] = int(inv.get(k, 0)) - 1
        if inv[k] <= 0:
            inv.pop(k, None)
    out, n = result(game, four, rng)
    game.story_manager.add_item(out, n)
    return out, n


def _name(k):
    from src.world import hms
    return hms.item_name(k)


def event(state_, ev, lines, show):
    from src.world import galar_jobs, galar_watts
    game = state_.game
    story = game.story_manager
    if not story.story_flags.get(ON_FLAG):
        def fix(v):
            if v != "pay":
                return
            if not galar_watts.spend(story, FIX_PRICE):
                galar_jobs._say(state_, ["Hyde: 500 W. You have %s W. The maths doesn't work." % format(galar_watts.watts(story), ",")])
                return
            story.story_flags[ON_FLAG] = True
            galar_jobs._say(state_, ["Hyde: ...Charging... Done. The Cram-o-matic works. Feed it four items and see."])
        galar_jobs._pick(state_, "CRAM-O-MATIC", [("GIVE HYDE 500 W", "pay"), ("NOT NOW", None)], fix,
                         ["Hyde: That's my Cram-o-matic. It needs power. 500 Watts' worth, to be exact."])
        return True
    _feed(state_, [])
    return True


def _feed(state_, chosen):
    from src.world import galar_jobs
    game = state_.game
    story = game.story_manager
    left = {}
    for k, n in usable(story):
        left[k] = n - chosen.count(k)
    rows = [("%s  x%d" % (_name(k).upper(), n), k) for k, n in left.items() if n > 0][:250]
    if len(chosen) < 4 and not rows:
        galar_jobs._say(state_, ["(The Cram-o-matic needs four items you can feed it.)"])
        return
    title = "CRAM-O-MATIC %d/4" % len(chosen)

    def chose(v):
        if v is None:
            return
        got = chosen + [v]
        if len(got) < 4:
            _feed(state_, got)
            return
        out, n = cram(game, got)
        galar_jobs._say(state_, ["(In go the %s...)" % ", ".join(_name(k) for k in got),
                                 "Cram-o-matic: Cram! Cram-o! The Cram-o-matic made %s%s!" % (
                                     "%d " % n if n > 1 else "", _name(out))])
    galar_jobs._pick(state_, title, rows, chose,
                     [] if chosen else ["Cram-o-matic: Bwaak! Feed me four items! The first one counts most!"])
