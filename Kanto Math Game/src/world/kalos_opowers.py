"""Kalos's O-Powers (X; canon gap G5, Jordan 12-14): timed boosts you use on yourself from an energy gauge.

As X (Bulbapedia's O-Power page):
- You start with Capture Power and HP Restoring Power (once you have your first partner); Mr. Bonding gives the rest, one
  place at a time (BONDING: the Route 5 gate's Attack + Defense, then the hotels and Pokemon Centers along the story).
  Hatching Power last: in Cafe Introversion once you have all the others and a style of 190.
- The gauge: 10 circles, one back every 4 minutes (X also counts the 3DS's steps; we don't).
- Using one costs its level's energy (COST, the "self" costs). Timed ones last 3 minutes; HP / PP Restoring work at once.
  Encounter and Stealth cancel each other.
- Levels: 15 uses at Lv. 1 opens Lv. 2; 30 uses at Lv. 2 opens Lv. 3.
- The battle ones (Attack ... Accuracy) apply to your lead Pokemon in the next battle, one a turn: they need the shared
  battle hook (boosts.queue_stage); until it's there they're listed but can't be used.
The boosts themselves are src/world/boosts.py's, source "o_power" (one slot per kind; a Pass Power or another region's
boost stays alongside). The menu: the O-Powers key item in the Bag (items "world_item": "kalos_opowers" -> use_item).

State: story_flags["xy_opower"] = {"have": [keys], "energy": float, "at": time, "uses": {key: [lv1 uses, lv2 uses]}}.
"""
import time

from src.world import boosts

boosts.register("o_power", "boosts_o_power")

# key: (name, boost kind or ("stage", STAT), self costs Lv. 1-3, what it does)
POWERS = {
    "capture": ("Capture Power", "capture", (4, 5, 6), "catching wild Pokemon easier"),
    "hp": ("HP Restoring Power", "hp_restore", (2, 3, 4), "your lead Pokemon's HP back"),
    "attack": ("Attack Power", ("stage", "ATTACK"), (3, 5, 8), "your lead's Attack up in the next battle"),
    "defense": ("Defense Power", ("stage", "DEFENSE"), (3, 5, 8), "your lead's Defense up in the next battle"),
    "sp_atk": ("Sp. Atk. Power", ("stage", "SPATK"), (3, 5, 8), "your lead's Sp. Atk up in the next battle"),
    "sp_def": ("Sp. Def. Power", ("stage", "SPDEF"), (3, 5, 8), "your lead's Sp. Def up in the next battle"),
    "prize": ("Prize Money Power", "prize", (4, 5, 6), "more prize money from battles"),
    "speed": ("Speed Power", ("stage", "SPEED"), (3, 5, 8), "your lead's Speed up in the next battle"),
    "critical": ("Critical Power", ("stage", "CRIT"), (3, 5, 8), "your lead lands critical hits more in the next battle"),
    "befriending": ("Befriending Power", "befriending", (2, 3, 4), "Pokemon grow friendly faster"),
    "encounter": ("Encounter Power", "encounter", (2, 3, 4), "more wild Pokemon"),
    "bargain": ("Bargain Power", "bargain", (2, 3, 4), "a sale in the shops"),
    "accuracy": ("Accuracy Power", ("stage", "ACCURACY"), (3, 5, 8), "your lead's accuracy up in the next battle"),
    "exp": ("Exp. Point Power", "exp", (4, 5, 6), "more Exp. Points from battles"),
    "stealth": ("Stealth Power", "stealth", (2, 3, 4), "fewer wild Pokemon"),
    "pp": ("PP Restoring Power", "pp_restore", (2, 3, 4), "your lead Pokemon's PP back"),
    "hatching": ("Hatching Power", "hatching", (2, 3, 4), "Eggs hatch faster"),
}
# X's own values where they differ from boosts.LEVELS (Capture: 1.5x / 2x / 2.5x the catch rate)
VALUES = {"capture": (1.5, 2.0, 2.5)}
START = ("capture", "hp")
GAUGE_MAX = 10
MINUTES_PER = 4.0       # (one circle back every 4 minutes)
MINUTES = 3             # (a timed O-Power lasts 3 minutes)
LEVEL_UP = (15, 30)     # (uses at Lv. 1 to open Lv. 2; at Lv. 2 to open Lv. 3)
HATCHING_STYLE = 190
OPPOSITE = {"encounter": "stealth", "stealth": "encounter"}


def _now():
    return time.time()


def _state(story):
    st = story.story_flags.setdefault("xy_opower", {})
    st.setdefault("have", [])
    st.setdefault("uses", {})
    if "energy" not in st:
        st["energy"], st["at"] = float(GAUGE_MAX), _now()
    return st


def have(story):
    """The O-Powers you have, in X's order (the two you start with once you've a partner)."""
    st = _state(story)
    got = set(st["have"])
    if story.story_flags.get("received_starter_kalos") or story.story_flags.get("xy_lab_done"):
        got.update(START)
    return [k for k in POWERS if k in got]


def energy(story):
    """The gauge now (0-10, whole circles), refilled for the time since it was last looked at."""
    st = _state(story)
    now = _now()
    e = min(float(GAUGE_MAX), float(st["energy"]) + max(0.0, now - float(st["at"])) / (MINUTES_PER * 60))
    st["energy"], st["at"] = e, now
    return e


def level(story, key):
    """The highest level of this O-Power open to you (1-3)."""
    n1, n2 = (list(_state(story)["uses"].get(key) or []) + [0, 0])[:2]
    return 3 if n1 >= LEVEL_UP[0] and n2 >= LEVEL_UP[1] else 2 if n1 >= LEVEL_UP[0] else 1


def battle_ready():
    return hasattr(boosts, "queue_stage")


def give(story, keys):
    """Mr. Bonding hands over O-Powers. The ones that are new."""
    st = _state(story)
    new = [k for k in keys if k in POWERS and k not in st["have"] and k not in START]
    st["have"] += new
    return new


def use(story, key, lv):
    """Use an O-Power on yourself at level lv. The lines to show."""
    if key not in have(story):
        return ["You don't have that O-Power yet."]
    name, kind, costs, _what = POWERS[key]
    lv = max(1, min(int(lv), level(story, key)))
    cost = costs[lv - 1]
    if isinstance(kind, tuple) and not battle_ready():
        return [f"{name} works in battle - it isn't ready in this game yet."]
    if energy(story) < cost:
        return [f"Not enough O-Power energy: {name} Lv. {lv} needs {cost}."]
    st = _state(story)
    st["energy"] -= cost
    uses = (list(st["uses"].get(key) or []) + [0, 0])[:2]
    if lv <= 2:
        uses[lv - 1] += 1
    st["uses"][key] = uses
    label = f"{name} Lv. {lv}"
    if isinstance(kind, tuple):
        boosts.queue_stage(story, kind[1], lv, label, source="o_power")
        lines = [f"{label}! Your lead Pokemon will feel it in the next battle."]
    else:
        if key in OPPOSITE:
            boosts.stop(story, OPPOSITE[key], source="o_power")
        val = VALUES[key][lv - 1] if key in VALUES else None
        lines = boosts.start(story, kind, level=lv, minutes=MINUTES, value=val, label=label, source="o_power")
    after = level(story, key)
    if after > lv and uses[lv - 1] == LEVEL_UP[lv - 1]:
        lines.append(f"{name} can now be used at Lv. {after}!")
    return lines


def menu_rows(story):
    """(label, key) rows for the menu."""
    out = []
    for k in have(story):
        name, kind, costs, what = POWERS[k]
        lv = level(story, k)
        tag = " (in battle: not ready)" if isinstance(kind, tuple) and not battle_ready() else ""
        out.append((f"{name}  Lv.{lv}  cost {costs[0]}" + ("-%d" % costs[lv - 1] if lv > 1 else "") + tag, k))
    return out


def use_item(bag, back_to_bag):
    """The O-Powers key item, from the Bag: the gauge, pick a power, then its level."""
    from src.states.systems.pick_list import PickListState
    game = bag.game
    story = game.story_manager
    rows = menu_rows(story)
    if not rows:
        back_to_bag(["No O-Powers yet."])
        return
    e = int(energy(story))

    def picked(key):
        if key is None:
            back_to_bag(["You put the O-Powers away."])
            return
        name, _kind, costs, what = POWERS[key]
        top = level(story, key)
        if top == 1:
            back_to_bag(use(story, key, 1))
            return
        lvls = [(f"Lv. {n}  (cost {costs[n - 1]})", n) for n in range(1, top + 1)]
        game.change_state(PickListState(game, bag, name.upper(), lvls,
                                        lambda n: back_to_bag(["You put the O-Powers away."] if n is None else use(story, key, n))))
    game.change_state(PickListState(game, bag, f"O-POWERS   energy {e}/{GAUGE_MAX}", rows, picked))


# ----------------------------------------------------------------------------- Mr. Bonding, place by place (X)
# (map key, room or None): the O-Powers he gives there.
BONDING = {
    ("LUMIOSE_GATE_WEST", None): ["attack", "defense"],
    ("CAMPHRIER_TOWN", "hotel_2f"): ["sp_atk"],
    ("AMBRETTE_TOWN", "hotel_2f"): ["sp_def"],
    ("CYLLAGE_CITY", "hotel_2f"): ["prize"],
    ("GEOSENGE_TOWN", "hotel_2f"): ["speed"],
    ("SHALOUR_CITY", "center"): ["critical"],
    ("COUMARINE_CITY", "center"): ["befriending"],
    ("LAVERRE_CITY", "center"): ["encounter"],
    ("LUMIOSE_NORTH_EAST", "hotel"): ["bargain"],
    ("DENDEMILLE_TOWN", "center"): ["accuracy"],
    ("ANISTAR_CITY", "center"): ["exp"],
    ("COURIWAY_TOWN", "hotel_2f"): ["stealth"],
    ("SNOWBELLE_CITY", "center"): ["pp"],
    ("LUMIOSE_CITY", "cafe_introversion"): ["hatching"],
}


def all_but_hatching(story):
    return all(k in have(story) for k in POWERS if k != "hatching")


def event(state, ev, lines, show):
    """{"world": "kalos_opowers", "bonding": [keys]}: Mr. Bonding gives O-Powers (Hatching: only once you have all the
    others and a style of 190)."""
    story = state.game.story_manager
    keys = list(ev.get("bonding") or [])
    if "hatching" in keys:
        from src.world import kalos_story
        if not all_but_hatching(story) or kalos_story.style(story) < HATCHING_STYLE:
            show(["Mr. Bonding: Ah, friend! Gather every other O-Power - and polish that style of yours. Then come see me here!"])
            return True
    new = give(story, keys)
    if not new:
        show(list(ev.get("again") or ["Mr. Bonding: Use your O-Powers well, friend! Bonds make you stronger."]))
        return True
    got = [f"You received {POWERS[k][0]}!" for k in new]
    show(list(lines or []) + got + ["Mr. Bonding: Use it from your O-Powers, any time the gauge allows!"])
    return True
