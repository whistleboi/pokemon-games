"""Soft soil and Berry trees (Jordan, 11-12: "implement the berry patches and berry system").

Where: a map's "berry_soil" [[x, y, berry], ...] (Hoenn: Emerald's own Berry-tree spots, each with the Berry Emerald
starts it with: dev/builders/town_maps/emerald.py). Each patch starts ripe, as in the games.

How it works (Emerald / ORAS):
- a ripe tree: pick its Berries (into the Berries pocket) and the soil is empty again;
- empty soil: plant a Berry from your Bag (src/states/berry_patch.py: PlantBerryState);
- a planted Berry grows on real time through five stages (planted, sprout, taller, flowering, Berries); each kind
  takes its own hours a stage (Essentials' berry plant data, from Pokemon Journeys V18's PBS/berryplants.txt);
- with the Wailmer Pail (Route 104's Pretty Petal flower shop), water it once in each stage: each watering raises
  the harvest from the kind's least toward its most.
The Berry Pots (HGSS: Floria's gift on Route 36, Jordan 12-13): four portable pots, the same planting with HGSS's
extras - water with the Squirt Bottle; Mulch spread before planting (the Goldenrod Flower Shop's, Gen IV effects):
Growth (grows in 75% of the time), Damp (150% of the time, but stays damp: one watering lasts two stages), Stable
(ripe Berries hang on 150% as long), Gooey (the plant regrows 150% as many times). Left ripe, a pot's Berries drop
after as long again as they took to grow, and the plant regrows from them (Gen IV: up to 9 times) - then it's spent.
State: story_flags["berry_patches"] {"AREA:x,y": {"berry": key or None, "t": planted (seconds), "water": [stages]}};
a patch with no record is still its first, ripe tree."""
import time

# hours a stage, (Essentials' drying rate, unused), least and most Berries
GROWTH = {
    "CHERI_BERRY": (3, 15, 2, 5), "CHESTO_BERRY": (3, 15, 2, 5), "PECHA_BERRY": (3, 15, 2, 5), "RAWST_BERRY": (3, 15, 2, 5),
    "ASPEAR_BERRY": (3, 15, 2, 5), "LEPPA_BERRY": (4, 15, 2, 5), "ORAN_BERRY": (4, 15, 2, 5), "PERSIM_BERRY": (4, 15, 2, 5),
    "LUM_BERRY": (12, 8, 2, 5), "SITRUS_BERRY": (8, 7, 2, 5), "FIGY_BERRY": (5, 10, 1, 5), "WIKI_BERRY": (5, 10, 1, 5),
    "MAGO_BERRY": (5, 10, 1, 5), "AGUAV_BERRY": (5, 10, 1, 5), "IAPAPA_BERRY": (5, 10, 1, 5), "RAZZ_BERRY": (2, 35, 2, 10),
    "BLUK_BERRY": (2, 35, 2, 10), "NANAB_BERRY": (2, 35, 2, 10), "WEPEAR_BERRY": (2, 35, 2, 10), "PINAP_BERRY": (2, 35, 2, 10),
    "POMEG_BERRY": (8, 8, 1, 5), "KELPSY_BERRY": (8, 8, 1, 5), "QUALOT_BERRY": (8, 8, 1, 5), "HONDEW_BERRY": (8, 8, 1, 5),
    "GREPA_BERRY": (8, 8, 1, 5), "TAMATO_BERRY": (8, 8, 1, 5), "CORNN_BERRY": (6, 10, 2, 10), "MAGOST_BERRY": (6, 10, 2, 10),
    "RABUTA_BERRY": (6, 10, 2, 10), "NOMEL_BERRY": (6, 10, 2, 10), "SPELON_BERRY": (15, 8, 2, 15), "PAMTRE_BERRY": (15, 8, 3, 15),
    "WATMEL_BERRY": (15, 8, 2, 15), "DURIN_BERRY": (15, 8, 3, 15), "BELUE_BERRY": (15, 8, 2, 15),
}
STAGES = ("planted", "sprout", "taller", "flowering", "berries")
RIPE = 4
STAGE_WORDS = {0: "{a} was planted here.", 1: "{a} has sprouted.", 2: "The {b} plant is growing bigger.",
               3: "The {b} plant is in bloom!"}

clock = time.time  # (the checks wind it on)

POT_AREA, POTS = "BERRY_POTS", 4
MULCHES = {"GROWTH_MULCH": "grows faster", "DAMP_MULCH": "stays damp, grows slower", "STABLE_MULCH": "Berries hang on longer",
           "GOOEY_MULCH": "regrows more often"}
REGROWS = 9
CANS = (("WAILMER_PAIL", "Wailmer Pail"), ("SPRAYDUCK", "Sprayduck"), ("SQUIRT_BOTTLE", "Squirt Bottle"))


def _stage_hours(rec):
    h = GROWTH.get(rec.get("berry"), (3, 0, 2, 5))[0]
    m = rec.get("mulch")
    return h * (0.75 if m == "GROWTH_MULCH" else 1.5 if m == "DAMP_MULCH" else 1)


def name(berry):
    return str(berry).replace("_BERRY", "").title() + " Berry"


def a(word):
    return ("an " if word[:1].upper() in "AEIOU" else "a ") + word


def plural(word, n):
    return word if n == 1 else (word[:-1] + "ies" if word.endswith("y") else word + "s")


def _all(story):
    return story.story_flags.setdefault("berry_patches", {})


def record(story, area, xy, first):
    """This patch now: {"berry", "t", "water"} (no record: its first tree, ripe with the Berry it starts with)."""
    rec = _all(story).get(f"{area}:{xy[0]},{xy[1]}")
    return rec if rec is not None else {"berry": first, "t": None, "water": []}


def stage(rec, now=None):
    """0-4 (STAGES), or None for empty soil."""
    if not rec.get("berry"):
        return None
    if rec.get("t") is None:
        return RIPE
    hours = _stage_hours(rec)
    return min(RIPE, int(((now if now is not None else clock()) - rec["t"]) // (hours * 3600)))


def harvest_size(rec):
    lo, hi = GROWTH.get(rec.get("berry"), (3, 0, 2, 5))[2:]
    if rec.get("t") is None:  # (the tree it starts with)
        return lo + 1
    wet = set(rec.get("water") or [])
    if rec.get("mulch") == "DAMP_MULCH":   # (one watering lasts into the next stage)
        wet |= {w + 1 for w in wet}
    return lo + round((hi - lo) * len(wet & {0, 1, 2, 3}) / 4)


def watered(rec, now=None):
    st = stage(rec, now)
    wet = set(rec.get("water") or [])
    if rec.get("mulch") == "DAMP_MULCH":
        wet |= {w + 1 for w in wet}
    return st is not None and st < RIPE and st in wet


def touch(story, area, xy, first):
    """Walk up to a patch: (lines, wants_planting). Picks ripe Berries, or waters (with the Wailmer Pail)."""
    key = f"{area}:{xy[0]},{xy[1]}"
    if area == POT_AREA:
        settle(story, xy[0])
    rec = dict(record(story, area, xy, first))
    st = stage(rec)
    inv = story.inventory
    if st is None:
        return ["It's soft, loamy soil."], True
    b = name(rec["berry"])
    if st == RIPE:
        n = harvest_size(rec)
        inv[rec["berry"]] = inv.get(rec["berry"], 0) + n
        _all(story)[key] = {"berry": None, "t": None, "water": []}
        from src.world import feats as _feats   # (a Feat: Berries picked - Sinnoh's Berry Picker counts walked soil too, J6 11-24)
        _feats.note(story, "berry_picks", n)
        extra = (mutation(story, area, xy, rec) if rec.get("t") is not None
                 and story.get_current_region() in MUTATION_REGIONS else None)
        return [f"It's {a(b)} tree!", f"You picked {n} {plural(b, n)}!"] + (
            [f"Something's different... You also found {a(name(extra))}!"] if extra else []) + [
                "The soil is soft and empty again."], False
    lines = [STAGE_WORDS[st].format(b=b, a=a(b).capitalize())]
    can = next((n for k, n in CANS if inv.get(k, 0) > 0), None)   # (Sinnoh's Sprayduck: Platinum's Floaroma flower shop, 11-24;
    if can:                                                          #  Johto's Squirt Bottle for the Berry Pots, 12-13)
        if watered(rec):
            lines.append("The soil is still damp.")
        else:
            rec["water"] = list(rec.get("water") or []) + [st]
            _all(story)[key] = rec
            lines.append(f"You watered the {b} with the {can}.")
    else:
        lines.append("It would grow better with some water.")
    return lines, False


MUTATION_REGIONS = {"HOENN"}   # (DPPt / Emerald have none; ORAS does)
MUTATION_CHANCE = 0.2   # (ORAS / X: two Berries planted side by side sometimes give a third kind at harvest, 12-13)


def mutation(story, area, xy, rec, rng=None):
    """A Berry you planted, picked beside another you planted (the 8 tiles round it): ORAS's mutation pairs
    (berry_farm.MUTATIONS, the same as X's) give one of the third kind into your Bag, one harvest in five. Its key or None."""
    import random
    from src.world.berry_farm import MUTATIONS
    me = str(rec.get("berry") or "").replace("_BERRY", "")
    for (k, other) in _all(story).items():
        a_, _, pos = k.rpartition(":")
        if a_ != area or not other.get("berry") or other.get("t") is None:
            continue
        x, y = (int(v) for v in pos.split(","))
        if (x, y) == tuple(xy) or abs(x - xy[0]) > 1 or abs(y - xy[1]) > 1:
            continue
        new = MUTATIONS.get(frozenset((me, str(other["berry"]).replace("_BERRY", ""))))
        if new and (rng or random).random() < MUTATION_CHANCE:
            item = new + "_BERRY"
            story.inventory[item] = story.inventory.get(item, 0) + 1
            return item
    return None


def plant(story, area, xy, berry, mulch=None):
    inv = story.inventory
    if inv.get(berry, 0) <= 0:
        return [f"You don't have {a(name(berry))}."]
    inv[berry] -= 1
    if inv[berry] <= 0:
        del inv[berry]
    rec = {"berry": berry, "t": clock(), "water": []}
    said = []
    if mulch and inv.get(mulch, 0) > 0:
        inv[mulch] -= 1
        if inv[mulch] <= 0:
            del inv[mulch]
        rec["mulch"] = mulch
        said.append(f"You spread the {mulch.replace('_', ' ').title()} on the soil.")
    if area == POT_AREA:
        rec["regrows"] = 0
    _all(story)[f"{area}:{xy[0]},{xy[1]}"] = rec
    from src.world import feats as _feats
    _feats.note(story, "berries")   # (a Feat: Berries planted)
    hours = round(_stage_hours(rec) * 4)
    return said + [f"You planted {a(name(berry))} in the {'pot' if area == POT_AREA else 'soft soil'}.",
                   f"It should bear Berries in about {hours} hours."]


# ---- the Berry Pots (HGSS) ---------------------------------------------------------------------------------------------

def settle(story, i, now=None):
    """A pot left ripe too long: its Berries drop and it regrows from them (Gen IV), till it's spent. The pot's record."""
    key = f"{POT_AREA}:{i},0"
    rec = _all(story).get(key)
    now = now if now is not None else clock()
    while rec and rec.get("berry") and rec.get("t") is not None:
        grow = _stage_hours(rec) * 3600 * RIPE
        hang = grow * (1.5 if rec.get("mulch") == "STABLE_MULCH" else 1)
        fall = rec["t"] + grow + hang
        if now < fall:
            break
        limit = int(REGROWS * (1.5 if rec.get("mulch") == "GOOEY_MULCH" else 1))
        if int(rec.get("regrows", 0)) >= limit:
            rec = {"berry": None, "t": None, "water": []}
        else:
            rec = dict(rec, t=fall, water=[], regrows=int(rec.get("regrows", 0)) + 1)
        _all(story)[key] = rec
    return rec


def pot_label(story, i):
    rec = settle(story, i) or {"berry": None}
    st = stage(rec)
    if st is None:
        return f"{i + 1}. EMPTY"
    words = ("PLANTED", "SPROUT", "GROWING", "BLOOM", "RIPE!")[st]
    wet = "" if st == RIPE else (", DAMP" if watered(rec) else ", DRY")
    return f"{i + 1}. {name(rec['berry']).upper()[:-6]}: {words}{wet}"


def plantable(story):
    """The Berries in your Bag that can be planted (the kinds with a tree)."""
    return [b for b in GROWTH if story.inventory.get(b, 0) > 0]
