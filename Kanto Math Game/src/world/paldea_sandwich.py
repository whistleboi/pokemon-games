"""Paldea's sandwiches (gap G9, 12-15): made at a picnic (src/world/paldea_picnic.py) from the ingredients in your Bag,
bought at Sure Cans, Aquiesta Supermarket, Deli Cioso and the Artisan Bakery. Scarlet's own rules (Bulbapedia's Sandwich
page), with Bulbapedia's values for every ingredient (assets/data/paldea_sandwich.json):

  * at least one filling and one condiment; up to 6 fillings and 4 condiments (Herba Mystica is a condiment)
  * every piece's flavour, power and type values are summed (a filling lays down several pieces: its "pieces")
  * the two strongest flavours give +100 to one power (FLAVOR_BONUS; one flavour alone: its first row)
  * the three strongest powers and three strongest types make the three effects: power A with type A, B with C, C with B
    (two or more Herba Mystica: all three on type A, and Sparkling Power can come up)
  * levels: 2 from power 100 and type 180, 3 from power 2,000 and type 500 with a Herba Mystica (LEVELS); two
    Herba Mystica: all three Lv. 3
The sandwich's powers last meals.STEPS steps, as a meal's (src/world/meals.py does what each power does)."""
import json
import os
import re

STEPS = None   # (meals.STEPS: read when eaten)
MAX_FILLINGS, MAX_CONDIMENTS = 6, 4
FLAVORS = ("Sweet", "Salty", "Sour", "Bitter", "Hot")   # (tie order: sweet > salty > sour > bitter > hot)
TYPE_ORDER = ("Normal", "Fighting", "Flying", "Poison", "Ground", "Rock", "Bug", "Ghost", "Steel", "Fire", "Water", "Grass",
              "Electric", "Psychic", "Ice", "Dragon", "Dark", "Fairy")
POWER_ORDER = ("Egg", "Catching", "Exp", "Item Drop", "Raid", "Title", "Sparkling", "Humungo", "Teensy", "Encounter")
POWER_KEY = {"Egg": "egg", "Catching": "catch", "Exp": "exp", "Item Drop": "item", "Raid": "raid", "Title": "title",
             "Sparkling": "sparkling", "Humungo": "humungo", "Teensy": "teensy", "Encounter": "encounter"}
FLAVOR_BONUS = {("Sweet", "Salty"): "Egg", ("Sweet", "Sour"): "Catching", ("Sweet", "Bitter"): "Egg", ("Sweet", "Hot"): "Raid",
                ("Salty", "Sweet"): "Encounter", ("Salty", "Sour"): "Encounter", ("Salty", "Bitter"): "Exp",
                ("Salty", "Hot"): "Encounter", ("Sour", "Sweet"): "Catching", ("Sour", "Salty"): "Teensy",
                ("Sour", "Bitter"): "Teensy", ("Sour", "Hot"): "Teensy", ("Bitter", "Sweet"): "Item Drop",
                ("Bitter", "Salty"): "Exp", ("Bitter", "Sour"): "Item Drop", ("Bitter", "Hot"): "Item Drop",
                ("Hot", "Sweet"): "Raid", ("Hot", "Salty"): "Humungo", ("Hot", "Sour"): "Humungo", ("Hot", "Bitter"): "Humungo"}
ONE_FLAVOR = {"Sweet": "Egg", "Salty": "Encounter", "Sour": "Catching", "Bitter": "Item Drop", "Hot": "Raid"}   # (ours: the
#  first row of its flavour where there's no second)
LEVELS = ((3, 2000, 500), (2, 100, 180))   # (level, power value, type value)
HERBS = ("SWEET_HERBA_MYSTICA", "SALTY_HERBA_MYSTICA", "SOUR_HERBA_MYSTICA", "BITTER_HERBA_MYSTICA", "SPICY_HERBA_MYSTICA")
# The Titans' herbs (Bulbapedia's Herba Mystica page): each guards one flavour; Arven shares one with you after (ours -
# Jordan's pick: in Scarlet he uses them all)
TITAN_HERB = {"pd_klawf": "SWEET_HERBA_MYSTICA", "pd_bombirdier": "BITTER_HERBA_MYSTICA", "pd_orthworm": "SALTY_HERBA_MYSTICA",
              "pd_tusk": "SOUR_HERBA_MYSTICA", "pd_dondozo": "SPICY_HERBA_MYSTICA"}
SHOPS = ("Sure Cans", "Aquiesta Supermarket", "Deli Cioso", "Artisan Bakery", "Peachy's")

_DATA = {}


def key(name):
    return re.sub(r"[^A-Z0-9]+", "_", str(name).upper().replace("'", "").replace(".", "")).strip("_")


def data():
    if not _DATA:
        path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "data", "paldea_sandwich.json")
        try:
            with open(path, encoding="utf-8") as f:
                rows = json.load(f).get("ingredients") or []
        except (OSError, ValueError):
            rows = []
        _DATA.update({key(r["name"]): r for r in rows})
    return _DATA


def is_ingredient(k):
    return k in data()


def kind(k):
    return (data().get(k) or {}).get("kind")


def name(k):
    return (data().get(k) or {}).get("name") or str(k).replace("_", " ").title()


def stock(shop):
    """A shop's shelf: [(key, price)] - Bulbapedia's ingredients sold there (no Herba Mystica)."""
    return [(k, int(r["price"])) for k, r in data().items() if r.get("price") and shop in str(r.get("where") or "")]


def item_table():
    """{key: {"price", "text"}} for items.py: every ingredient, as a Bag item."""
    out = {}
    for k, r in data().items():
        if k in HERBS:
            text = "A rare, powerful %s herb: Herba Mystica fill a sandwich with strength (two bring out Sparkling Power)." % (
                r["name"].split()[0].lower())
        elif r["kind"] == "condiment":
            text = "%s, a sandwich condiment. Make sandwiches at a picnic." % r["name"]
        else:
            text = "%s, a sandwich filling. Make sandwiches at a picnic." % r["name"]
        out[k] = {"price": r.get("price"), "text": text}
    return out


# ------------------------------------------------------------------------------------------- the sum
def _order(d, order):
    return sorted((k for k in d if d[k] > 0), key=lambda k: (-d[k], order.index(k) if k in order else 99))


def compute(picks):
    """The sandwich from these ingredient keys (repeats allowed). -> {"ok", "why", "powers": [{"power", "level", "type"}],
    "flavors": [..], "herbs": n}."""
    rows = [data().get(k) for k in picks]
    if any(r is None for r in rows):
        return {"ok": False, "why": "That isn't a sandwich ingredient.", "powers": []}
    fills = [r for r in rows if r["kind"] == "filling"]
    conds = [r for r in rows if r["kind"] == "condiment"]
    if not fills or not conds:
        return {"ok": False, "why": "A sandwich needs at least one filling and one condiment.", "powers": []}
    if len(fills) > MAX_FILLINGS or len(conds) > MAX_CONDIMENTS:
        return {"ok": False, "why": "Up to %d fillings and %d condiments." % (MAX_FILLINGS, MAX_CONDIMENTS), "powers": []}
    fl, pw, ty = {}, {}, {}
    for r in rows:
        n = int(r.get("pieces") or 1)
        for src, dst in ((r["flavor"], fl), (r["power"], pw), (r["type"], ty)):
            for k, v in src.items():
                dst[k] = dst.get(k, 0) + v * n
    herbs = sum(1 for k in picks if k in HERBS)
    tops = sorted((f for f in FLAVORS if fl.get(f, 0) > 0), key=lambda f: (-fl[f], FLAVORS.index(f)))
    bonus = FLAVOR_BONUS.get(tuple(tops[:2])) if len(tops) >= 2 else (ONE_FLAVOR.get(tops[0]) if tops else None)
    if bonus:
        pw[bonus] = pw.get(bonus, 0) + 100
    if herbs < 2:
        pw.pop("Sparkling", None)
    ps = _order(pw, POWER_ORDER)[:3]
    ts = _order(ty, TYPE_ORDER)[:3] or ["Normal"]
    if herbs >= 2:
        ts = ts[:1]
    use = [ts[0], ts[2] if len(ts) > 2 else ts[-1], ts[1] if len(ts) > 1 else ts[0]]   # (A-A, B-C, C-B)
    out = []
    for i, p in enumerate(ps):
        t = use[i]
        lv = 3 if herbs >= 2 else 1   # (two Herba Mystica: every power Lv. 3, as Scarlet's shiny sandwiches)
        for level, pv, tv in (() if herbs >= 2 else LEVELS):
            if pw[p] >= pv and ty.get(t, 0) >= tv and (level < 3 or herbs >= 1):
                lv = level
                break
        out.append({"power": POWER_KEY[p], "level": lv, "type": None if p == "Egg" else t.upper()})
    return {"ok": bool(out), "why": "" if out else "That sandwich has no power.", "powers": out, "flavors": tops[:2], "herbs": herbs}


def describe(result):
    from src.world import meals
    return [meals.power_name(p["power"], p.get("type"), p.get("level")) for p in result.get("powers") or []]


def eat(story, result):
    """Your sandwich's powers replace any meal's. -> the meal dict."""
    from src.world import meals
    story.meal = {"dish": "Sandwich", "powers": [dict(p) for p in result["powers"]], "steps": meals.STEPS}
    return story.meal


# ------------------------------------------------------------------------------------------- Herba Mystica
def herbs_owned(story):
    inv = getattr(story, "inventory", None) or {}
    return [k for k in HERBS if inv.get(k, 0) > 0]


def take_a_herb(story):
    """Takes one Herba Mystica (any flavour) for someone who asks for one (Saguaro's cup). -> its key or None."""
    got = herbs_owned(story)
    if not got:
        return None
    story.inventory[got[0]] -= 1
    if story.inventory[got[0]] <= 0:
        story.inventory.pop(got[0], None)
    return got[0]


def titan_herbs(story):
    """After each Titan: Arven shares that cave's Herba Mystica with you, once (ours - Jordan's pick: in Scarlet he uses
    them all). Called as you walk in Paldea. -> the line to show, or None."""
    out = None
    for flag, k in TITAN_HERB.items():
        have = "pd_herb_" + flag
        if story.story_flags.get(flag) and not story.story_flags.get(have):
            story.story_flags[have] = True
            story.inventory[k] = story.inventory.get(k, 0) + 1
            out = "Arven shared the %s with you - try it in a sandwich!" % name(k)
    return out


# ------------------------------------------------------------------------------------------- making one at the picnic
def make(state, back):
    """The sandwich table: fillings, then condiments, then make it. back(): the picnic's menu again."""
    from src.states.overworld.common import _say_then
    from src.states.systems.pick_list import PickListState
    game, story = state.game, state.game.story_manager
    picks = []

    def owned(kind_):
        inv = story.inventory
        return [(k, inv.get(k, 0) - picks.count(k)) for k in data() if data()[k]["kind"] == kind_ and inv.get(k, 0) - picks.count(k) > 0]

    def page(kind_):
        nf = sum(1 for k in picks if kind(k) == "filling")
        nc = len(picks) - nf
        limit = MAX_FILLINGS if kind_ == "filling" else MAX_CONDIMENTS
        have = owned(kind_)
        if not have and kind_ == "filling" and not picks:
            return _say_then(state, ["You don't have any sandwich fillings.", "(Sure Cans, Aquiesta Supermarket, Deli Cioso and the "
                                     "Artisan Bakery sell them.)"], back)
        title = ("FILLINGS %d/%d" % (nf, limit)) if kind_ == "filling" else ("CONDIMENTS %d/%d" % (nc, limit))
        rows = [("%s  x%d" % (name(k), n), k) for k, n in sorted(have, key=lambda kn: name(kn[0]))] if (nf if kind_ == "filling" else nc) < limit else []
        rows.append(("NEXT: CONDIMENTS" if kind_ == "filling" else "DONE", "_next"))
        if picks:
            rows.append(("START OVER", "_reset"))

        def chose(v):
            game.change_state(state)
            if v is None:
                return back()
            if v == "_reset":
                del picks[:]
                return page("filling")
            if v == "_next":
                return page("condiment") if kind_ == "filling" else finish()
            picks.append(v)
            return page(kind_)
        game.change_state(PickListState(game, state, title, rows, chose))

    def finish():
        res = compute(picks)
        if not res["ok"]:
            return _say_then(state, [res["why"]], lambda: page("filling" if not any(kind(k) == "filling" for k in picks) else "condiment"))
        rows = [("MAKE IT", "make"), ("START OVER", "reset")]

        def chose(v):
            game.change_state(state)
            if v == "make":
                for k in picks:
                    story.inventory[k] = story.inventory.get(k, 0) - 1
                    if story.inventory[k] <= 0:
                        story.inventory.pop(k, None)
                old = __import__("src.world.meals", fromlist=["active"]).active(story)
                eat(story, res)
                if getattr(state, "_picnic", None):
                    state._picnic["sandwich"] = True
                lines = ["You made a sandwich with %s!" % ", ".join(sorted({name(k) for k in picks})),
                         "You and your Pokemon shared it. Delicious!"] + describe(res) + [
                         "(For the next %d steps.)" % story.meal["steps"]]
                if old:
                    lines.insert(2, "(It replaced your %s's power.)" % old.get("dish", "meal"))
                return _say_then(state, lines, back)
            del picks[:]
            if v == "reset":
                return page("filling")
            back()
        _say_then(state, ["This sandwich would give you:"] + describe(res),
                  lambda: game.change_state(PickListState(game, state, "YOUR SANDWICH", rows, chose)))
    page("filling")
