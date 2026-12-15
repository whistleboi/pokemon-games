"""League Points, Pokemon materials and the TM Machine (Paldea; F9, 12-12), as Scarlet has them.

- A wild Pokemon you knock out or catch in Paldea drops 1-3 of its family's material (Lechonk Hair...; each family's from the
  file). Materials aren't Bag items: the count is kept here. Let's Go
  (src/world/lets_go.py) brings them in every region, and every region's Marts buy them (Jordan 12-15), $1 for each LP.
- League Points come from Tera Raids, Cassiopeia (each Team Star base) and materials, traded at any TM Machine at half their
  price, the file's.
- The TM Machine (the green counter of every Pokemon Center) makes a TM for its own LP and materials, the file's recipe.
  Which recipes are open: Scarlet opens them TM by TM as you find them, and more with each Team Star boss. Ours open by the
  bosses beaten (OPEN_LP: the dearest recipe), The Teal Mask's TMs in Kitakami, The Indigo Disk's at Blueberry Academy. A TM
  given by a Feat stays the Feat's.
assets/data/paldea_systems.json: kanto_handoff/paldea_rom_tools/svsystems.py from the file."""
import datetime
import json
import os
import random

LP_FLAG, MATS_FLAG = "league_points", "pd_materials"
MAX_LP, MAX_MAT = 9_999_999, 999
BOSSES = ("pd_segin", "pd_schedar", "pd_navi", "pd_ruchbah", "pd_caph")   # (flag <base>_lp: Cassiopeia has paid you for it)
OPEN_LP = (800, 3000, 5000, 8000, 12000, 15000)   # the dearest recipe open with 0-5 Team Star bosses beaten
KITAKAMI, BLUEBERRY = (172, 201), (202, 229)      # TM numbers of each add-on
REGION = "PALDEA"
_DATA = {}


def data():
    """Scarlet's systems tables ({} if the file is missing)."""
    if not _DATA:
        path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "data", "paldea_systems.json")
        try:
            with open(path, encoding="utf-8") as f:
                _DATA.update(json.load(f))
        except (OSError, ValueError):
            _DATA["tm"] = {}
    return _DATA


# ------------------------------------------------------------------------------------------- League Points
def lp(story):
    return int(story.story_flags.get(LP_FLAG, 0) or 0)


def add_lp(story, n):
    before = lp(story)
    story.story_flags[LP_FLAG] = max(0, min(MAX_LP, before + int(n)))
    return lp(story) - before


PEACHY, PEACHY_FLAG, OFFERS = "MOSSUI_TOWN", "pd_peachy_lp", 3


def refused(story):
    """What the clerk says to League Points if this shop won't take them (None: it does). Every Paldea shop takes them, $1 = 1
    LP, but Peachy's in Mossui Town: from the day after you've offered them three times (Scarlet's; Jordan 12-15).
    story_flags["pd_peachy_lp"] = [offers, the day of the last one]."""
    if story.current_area_key != PEACHY:
        return None
    today = datetime.date.today().isoformat()
    n, day = story.story_flags.get(PEACHY_FLAG) or (0, today)
    if n >= OFFERS and day != today:
        return None
    if n < OFFERS:
        n += 1
        story.story_flags[PEACHY_FLAG] = [n, today]
    return (["League Points? I don't know what those are, dear. We only take money here."] if n == 1 else
            ["Those points again? They're good all over Paldea, you say? I'm not so sure..."] if n == 2 else
            ["You really want to pay with those League Points, don't you? Give me a day to look into it."])


# ------------------------------------------------------------------------------------------- materials
def materials(story):
    """{material: how many you hold}."""
    have = story.story_flags.get(MATS_FLAG)
    if not isinstance(have, dict):
        have = story.story_flags[MATS_FLAG] = {}
    return have


def add_material(story, name, n):
    have = materials(story)
    have[name] = max(0, min(MAX_MAT, int(have.get(name, 0)) + n))
    if not have[name]:
        del have[name]


def worth(name):
    """The LP one of a material trades for."""
    return int((data().get("materials") or {}).get(name, 0))


def family_of(name):
    """The first Pokemon (National number) whose family drops a material, for its picture; or None."""
    return min((int(p) for p, m in (data().get("drops") or {}).items() if m == name), default=None)


def trade(story, name, n=None):
    """Trade a material (all of it) for LP. Returns the LP."""
    n = min(materials(story).get(name, 0), n if n is not None else MAX_MAT)
    if n <= 0:
        return 0
    add_material(story, name, -n)
    return add_lp(story, worth(name) * n)


def drop_of(game, mon):
    """The material a Pokemon's family drops, or None."""
    pid = int(getattr(mon, "id", 0) or 0)
    if pid > 1025:
        form = (game.loader.area_data.get("FORM_MAP") or {}).get(str(pid)) or {}
        pid = int(form.get("id", pid) or pid)
    return (data().get("drops") or {}).get(str(pid))


def in_paldea(game):
    return game.story_manager.get_current_region() == REGION


def wild_drop(game, mon, rng=random, anywhere=False):
    """A wild Pokemon knocked out or caught in Paldea (anywhere: Let's Go's, src/world/lets_go.py): its materials.
    Returns (name, n) or None."""
    if mon is None or not (anywhere or in_paldea(game)) or getattr(mon, "raid_stage", None):
        return None
    name = drop_of(game, mon)
    if not name:
        return None
    n = rng.randint(1, 3)
    from src.world import meals as _meals   # (a sandwich's Item Drop Power for its type: maybe one more - G9 12-15)
    if rng.random() < _meals.ITEM_LV.get(_meals.level_of(game, "item", mon), 0.0):
        n += 1
    if int(mon.id) == 999:   # (a Gimmighoul's chest: its coins - src/world/paldea_others.py)
        from src.world.paldea_others import CHEST_COINS
        n = CHEST_COINS
    add_material(game.story_manager, name, n)
    return name, n


def battle_over(battle):
    """A wild battle has ended: what the Pokemon knocked out (and not caught: those drop theirs as they're caught) left, to
    show on the map ("" for nothing)."""
    if getattr(battle, "_drops_done", False) or getattr(battle, "trainer_class", None) not in (None, "WILD"):
        return ""
    battle._drops_done = True
    if getattr(battle, "catch_phase", None) == "CAUGHT":
        return ""
    foes = [p for p in (getattr(battle, "opponent_team", None) or [getattr(battle, "opponent_pokemon", None)]) if p is not None]
    return won_over(battle.game, [p for p in foes if p.current_hp <= 0])


def won_over(game, mons):
    """Wild Pokemon beaten or caught: their materials, and the mass outbreak's count. The line to show ("" for none)."""
    from src.world import paldea_outbreaks
    if not in_paldea(game):
        return ""
    drops = [d for d in (wild_drop(game, p) for p in mons) if d]
    over = [s for s in (paldea_outbreaks.note(game, p) for p in mons if not getattr(p, "raid_stage", None)) if s]
    return " ".join((["Found " + ", ".join(f"{name} x{n}" for name, n in drops) + "!"] if drops else []) + over[-1:])


# ------------------------------------------------------------------------------------------- the TM Machine
def bosses(story):
    """How many Team Star bosses you've beaten."""
    f = story.story_flags
    return sum(1 for b in BOSSES if f.get(b + "_lp"))


def _feat_tms(game):
    cache = game.__dict__.setdefault("_tm_data", {})
    if "_paldea_feats" not in cache:
        try:
            with open(os.path.join(game.assets.assets_dir, "data", "quest_feats.json"), encoding="utf-8") as f:
                feats = json.load(f).get(REGION) or []
        except (OSError, ValueError, TypeError):
            feats = []
        cache["_paldea_feats"] = {t[1]["tm"] for feat in feats for t in feat.get("tiers") or [] if t[1].get("tm")}
    return cache["_paldea_feats"]


def recipes(game):
    """[(TM, its recipe {"lp", "mats"})] open to you, the ones you don't have."""
    from src.pokemon import tms
    story = game.story_manager
    flags, most = story.story_flags, OPEN_LP[bosses(story)]
    have, feats, out = tms.owned(story), _feat_tms(game), []
    for key, r in (data().get("tm") or {}).items():
        n = int(key[2:])
        if key in have or key in feats or r["lp"] > most:
            continue
        if KITAKAMI[0] <= n <= KITAKAMI[1] and not flags.get("pd_kt_arrived"):
            continue
        if BLUEBERRY[0] <= n <= BLUEBERRY[1] and not flags.get("pd_bb_flown"):
            continue
        out.append((key, r))
    return out


def lacking(story, recipe):
    """What you're short of for a recipe: ["200 LP", "2 Lechonk Hair"...] ([] = you can make it)."""
    have, out = materials(story), []
    if lp(story) < recipe["lp"]:
        out.append(f"{recipe['lp'] - lp(story):,} LP")
    return out + [f"{n - have.get(m, 0)} {m}" for m, n in recipe["mats"] if have.get(m, 0) < n]


def make(game, key):
    """Make a TM. Returns a line to show."""
    from src.pokemon import tms
    story = game.story_manager
    recipe, name = (data().get("tm") or {}).get(key), tms.label(game, key)
    if not recipe:
        return "The machine can't make that."
    if story.inventory.get(key, 0) > 0:
        return f"You already have {name}."
    short = lacking(story, recipe)
    if short:
        return f"{name}: you still need " + ", ".join(short) + "."
    if not story.add_item(key, 1):
        return f"Your Bag can't hold {name}."
    add_lp(story, -recipe["lp"])
    for m, n in recipe["mats"]:
        add_material(story, m, -n)
    return f"You made {name}! You have {lp(story):,} LP left."


def event(state, ev, lines, show):
    """A map person's {"world": "paldea_lp", "machine": true}: the TM Machine's screen."""
    from src.states.tm_machine import TMMachineState
    state.game.change_state(TMMachineState(state.game, state))
