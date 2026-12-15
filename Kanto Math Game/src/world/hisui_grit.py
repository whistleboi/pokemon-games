"""Hisui's Grit and Zisu's services (Legends: Arceus; Hisui canon gaps G3, Jordan 12-14 - "Grit raises EVs", Zisu's
tutor list).

Grit (src/pokemon/items.py GRIT, use_grit: one stat's effort level up one) comes from:
- wild Pokemon beaten in battle: the game's own battle drop table, bin/pokemon/data/poke_drop_item_battle.bin - seven
  tiers, each Grit with its own chance in % (TIERS below, as the file has them). The file doesn't say which Pokemon uses
  which tier; ours: by level, a tier every 10 levels (Lv. 60 up = the top one), an alpha two tiers up - PLA's alphas drop
  the most Grit. Hooked through the area data's "wild_world" (dungeon._battle_wild calls wild_battle(state, battle)).
- Zisu's exchange at the Training Grounds (PLA's rates: 10 Grit Dust = 1 Grit Gravel, 10 Gravel = 1 Pebble, 10 Pebble =
  1 Rock).
- prizes: request 5 (Grit Dust x3), Vessa's wisps, the Path of Solitude, the Reverie (their own modules).

Zisu's move tutor: the game's own list and prices (bin/appli/wazaremember/bin/wazashop_table.bin, 61 moves), opened by
star rank as PLA does (Bulbapedia, Move Tutor: 1st star = the first 20, 3rd star = the next 24, 6th star = the last 17).
Each price is one menu of the shared tutor (common.py's "tutor" {"choices", "price"}), so a move bought once is yours as
a TM, as every tutor in the game (Jordan 11-22).

Events {"world": "hisui_grit", ...}: "zisu": True (her menu: moves or Grit), "exchange": True (Zisu's Grit exchange),
"tutor": True (Zisu's moves).
"""
import random

from src.pokemon import items as itemlib

# poke_drop_item_battle.bin, row by row: (item, chance %) - the rows' "None" slots left out
TIERS = (
    (("GRIT_DUST", 15),),
    (("GRIT_DUST", 30), ("GRIT_GRAVEL", 20)),
    (("GRIT_DUST", 45), ("GRIT_GRAVEL", 30)),
    (("GRIT_DUST", 60), ("GRIT_GRAVEL", 50), ("GRIT_PEBBLE", 20)),
    (("GRIT_DUST", 75), ("GRIT_GRAVEL", 70), ("GRIT_PEBBLE", 30)),
    (("GRIT_DUST", 90), ("GRIT_GRAVEL", 100), ("GRIT_PEBBLE", 50), ("GRIT_ROCK", 20)),
    (("GRIT_DUST", 100), ("GRIT_GRAVEL", 100), ("GRIT_PEBBLE", 70), ("GRIT_ROCK", 30)),
)
ALPHA_UP = 2
EXCHANGE = (("GRIT_DUST", "GRIT_GRAVEL"), ("GRIT_GRAVEL", "GRIT_PEBBLE"), ("GRIT_PEBBLE", "GRIT_ROCK"))
EXCHANGE_COST = 10

# wazashop_table.bin: (move, price), in the file's order; RANK_OPENS: how many open at each star rank
TUTOR = (("FALSE-SWIPE", 200), ("FIRE-FANG", 500), ("THUNDER-FANG", 500), ("ICE-FANG", 500), ("ICE-BALL", 500),
         ("ROCK-SMASH", 500), ("SPIKES", 500), ("BULLDOZE", 500), ("AERIAL-ACE", 500), ("STEALTH-ROCK", 1000),
         ("SWIFT", 1000), ("TRI-ATTACK", 1000), ("MAGICAL-LEAF", 1000), ("OMINOUS-WIND", 1000), ("POWER-SHIFT", 1000),
         ("FOCUS-ENERGY", 1000), ("BULK-UP", 1500), ("CALM-MIND", 1500), ("REST", 1500), ("BABY-DOLL-EYES", 1500),
         ("FIRE-PUNCH", 2000), ("THUNDER-PUNCH", 2000), ("ICE-PUNCH", 2000), ("DRAIN-PUNCH", 2000), ("POISON-JAB", 2000),
         ("PSYCHO-CUT", 2000), ("ZEN-HEADBUTT", 2000), ("LEECH-LIFE", 2000), ("X-SCISSOR", 2000), ("ROCK-SLIDE", 2000),
         ("SHADOW-CLAW", 2000), ("IRON-HEAD", 2000), ("IRON-TAIL", 2000), ("MYSTICAL-FIRE", 2000), ("WATER-PULSE", 2000),
         ("CHARGE-BEAM", 2000), ("ENERGY-BALL", 2000), ("ICY-WIND", 2000), ("SLUDGE-BOMB", 2000), ("EARTH-POWER", 2000),
         ("SHADOW-BALL", 2000), ("SNARL", 2000), ("FLASH-CANNON", 2000), ("DAZZLING-GLEAM", 2000),
         ("GIGA-IMPACT", 4000), ("AQUA-TAIL", 3000), ("WILD-CHARGE", 3000), ("HIGH-HORSEPOWER", 3000), ("MEGAHORN", 3000),
         ("STONE-EDGE", 3000), ("OUTRAGE", 3000), ("PLAY-ROUGH", 3000), ("HYPER-BEAM", 4000), ("FLAMETHROWER", 3000),
         ("THUNDERBOLT", 3000), ("ICE-BEAM", 3000), ("PSYCHIC", 3000), ("DARK-PULSE", 3000), ("DRACO-METEOR", 3000),
         ("STEEL-BEAM", 4000), ("VOLT-TACKLE", 3000))
RANK_OPENS = ((1, 20), (3, 44), (6, 61))


# ------------------------------------------------------------------------------------------------ battle drops
def tier(p):
    t = min(len(TIERS) - 1, int(getattr(p, "level", 1) or 1) // 10)
    if getattr(p, "alpha", False):
        t = min(len(TIERS) - 1, t + ALPHA_UP)
    return t


def roll(p, rng=random):
    """The Grit a beaten wild Pokemon leaves: {item: 1} for each that comes up."""
    return {k: 1 for k, pct in TIERS[tier(p)] if rng.random() * 100 < pct}


def drops(game, mons, rng=random):
    """Beaten wild Pokemon: their Grit into the Bag; the line to show ("" for none)."""
    got = {}
    for p in mons:
        for k, n in roll(p, rng).items():
            got[k] = got.get(k, 0) + n
    for k, n in got.items():
        game.story_manager.add_item(k, n)
    return ("Found " + ", ".join("%s x%d" % (k.replace("_", " ").title(), n) for k, n in got.items()) + "!") if got else ""


def battle_over(battle):
    """A wild battle has ended: the Grit of the Pokemon knocked out (not caught, not run from)."""
    if getattr(battle, "_grit_done", False) or getattr(battle, "trainer_class", None) not in (None, "WILD"):
        return ""
    battle._grit_done = True
    if getattr(battle, "catch_phase", None) == "CAUGHT":
        return ""
    foes = [p for p in (getattr(battle, "opponent_team", None) or [getattr(battle, "opponent_pokemon", None)]) if p is not None]
    out = [p for p in foes if p.current_hp <= 0]
    said = drops(battle.game, out)
    from src.world import hisui_craft   # (and the materials it dropped - the file's own table: G4)
    mats = hisui_craft.drops(battle.game, out)
    if mats:
        more = ", ".join("%s x%d" % (hisui_craft.label(k).title(), n) for k, n in mats.items())
        said = (said[:-1] + ", " + more + "!") if said else "Found " + more + "!"
    return said


def wild(game, area_key, rng):
    """The "wild_world" hook's other half: no wild Pokemon of its own (the area's pool as always)."""
    return None


def wild_battle(state, battle):
    """The area data's "wild_world" hook: the sneak and flying throws (G5: catching.battle_hooks reads them), and after the
    battle, back on the map, the Grit it left."""
    from src.world import hisui_styles
    hisui_styles.prepare(battle)   # (Legends: Arceus's battles: styles, the action order, Frostbite / Drowsy - G8)
    mover = (getattr(state, "pending", None) or (None, None))[1] or getattr(state, "encounter", None)
    from src.world import hisui_spawns
    hisui_spawns.gone(state, mover)   # (its spawner waits before filling the place: G10a)
    from src.world import hisui_research   # (research tasks: its catch, the moves seen and foes knocked out - G11)
    hisui_research.watch(state, mover)
    hisui_research.attach(battle)
    if mover is not None:
        got = throw_hooks(state, mover)
        if got.get("sneak"):
            battle.battle_options["sneak"] = got["sneak"]
        if got.get("flying"):
            battle.battle_options["flying"] = True
    back = battle._back_to_map

    def _back():
        st = back()
        try:   # (an ordinary mass outbreak's Pokemon counts off: src/world/hisui_outbreaks.py)
            from src.world import hisui_outbreaks
            hisui_outbreaks.battle_over(battle)
        except Exception:
            pass
        said = battle_over(battle)
        if said and hasattr(st, "flash"):
            st.flash(said, 150)
        return st
    battle._back_to_map = _back


# ------------------------------------------------------------------------------------------------ Zisu
def tutor_moves(story):
    """The moves Zisu teaches at your rank: [(move, price)]."""
    from src.world import hisui_story
    r = hisui_story.rank(story)
    n = max([k for need, k in RANK_OPENS if r >= need] or [0])
    return list(TUTOR[:n])


def _exchange(state, game, story, out, show):
    from src.states.systems.pick_list import PickListState
    inv = story.inventory
    opts = [("%d %s -> 1 %s (you have %d)" % (EXCHANGE_COST, a.replace("_", " ").title(), b.replace("_", " ").title(),
                                              inv.get(a, 0)), (a, b)) for a, b in EXCHANGE]

    def chose(v):
        if v is None:
            return show(["Zisu: Any time. Grit's what makes a fighter!"])
        a, b = v
        if inv.get(a, 0) < EXCHANGE_COST:
            return show(["Zisu: That takes %d %s. Come back when you've gathered more!" % (EXCHANGE_COST, a.replace("_", " ").title())])
        inv[a] = inv[a] - EXCHANGE_COST
        if inv.get(a, 0) <= 0:
            inv.pop(a, None)
        story.add_item(b, 1)
        show(["%s handed over %d %s." % (game.player_name, EXCHANGE_COST, a.replace("_", " ").title()),
              "%s received 1 %s!" % (game.player_name, b.replace("_", " ").title())])
    game.change_state(PickListState(game, state, "GRIT EXCHANGE", opts, chose))


def _tutor(state, game, story, show):
    from src.states.overworld.common import _run_story_event
    from src.states.systems.pick_list import PickListState
    moves = tutor_moves(story)
    if not moves:
        return show(["Zisu: Earn your first star, then I'll teach your Pokemon a thing or two."])
    prices = sorted({p for _m, p in moves})
    opts = [("Moves for $%s (%d)" % (format(p, ","), sum(1 for _m, q in moves if q == p)), p) for p in prices]

    def chose(price):
        if price is None:
            return show(["Zisu: Come back when you want to learn something new!"])
        ev = {"tutor": {"choices": [m for m, q in moves if q == price], "price": price},
              "lines": ["Zisu: $%s a lesson. Which move?" % format(price, ",")]}
        _run_story_event(state, ev, lambda c: True, show)
    game.change_state(PickListState(game, state, "ZISU'S MOVES", opts, chose))


def event(state, ev, lines, show):
    game = state.game
    story = game.story_manager
    out = [s.replace("{player_name}", game.player_name) for s in (lines or [])]
    if ev.get("zisu"):
        from src.states.systems.pick_list import PickListState

        def chose(v):
            if v is None:
                return show(["Zisu: Come back any time!"])
            event(state, {v: True}, [], show)
        say = getattr(state, "show_message", None) or getattr(state, "show_dialogue", None)
        go = lambda: game.change_state(PickListState(game, state, "ZISU", [("Learn a move", "tutor"),
                                                                            ("Master a move", "seed"),
                                                                            ("Trade up Grit", "exchange")], chose))
        return say(out, callback=go) if (out and say) else go()
    if ev.get("exchange"):
        return _exchange(state, game, story, out, show)
    if ev.get("tutor"):
        return _tutor(state, game, story, show)
    if ev.get("seed"):   # (a Seed of Mastery on a move: G8)
        from src.world import hisui_styles
        return hisui_styles.seed_menu(state, game, story, show)
    show(out or ["..."])


def condition(story, arg):
    return False



# ------------------------------------------------------------------------------- sneaking up (canon gaps G5, 12-14)
# Legends: Arceus: a Pokemon that hasn't noticed you is easier to catch, from behind more so (Systems' S11 odds:
# catching.SNEAK "unseen" x1.5, "behind" x1.75, and the Heavy / Leaden / Gigaton Balls' "unseen" boost); the Feather /
# Wing / Jet Balls are better on a flying Pokemon (ours: a Flying type). On the walked map a wild Pokemon has noticed you
# once it's "alert" (it chases you: src/dungeon/core.py); watch() keeps the frame before you met it, as the meeting
# itself wakes it.
SNEAK_LINES = {"behind": "It hasn't noticed you - you crept up behind it!", "unseen": "It hasn't noticed you yet!"}


def watch(ds):
    """Each frame on the map (src/world/hisui_field.py): what every wild Pokemon knew of you, till you meet one."""
    enc = getattr(ds, "encounter", None)
    if enc is not None or getattr(ds, "mode", "MAP") != "MAP":
        if enc is not None and getattr(ds, "_hisui_met", None) is not enc:
            ds._hisui_met = enc
            sneak = throw_hooks(ds, enc).get("sneak")
            ds._choice_note = SNEAK_LINES[sneak] if sneak else None
        return
    ds._hisui_met = None
    ds._choice_note = None
    for m in ds.run.floor.movers:
        if m.kind == "wild":
            m._hi_alert = bool(m.alert)
            m._hi_back = tuple(getattr(ds, "facing", (0, 1))) == tuple(getattr(m, "facing", (0, 1)))   # (you, facing the way it faces: behind it)


def flies(mon):
    return "FLYING" in [str(t).upper() for t in (getattr(mon, "types", None) or [])]


def throw_hooks(state, mover):
    """catching's S11 throw hooks for this wild Pokemon: flying, noticed, sneak ("behind" / "unseen" / None)."""
    noticed = bool(getattr(mover, "_hi_alert", getattr(mover, "alert", False)))
    sneak = None if noticed else "behind" if getattr(mover, "_hi_back", False) else "unseen"
    return {"flying": flies(getattr(mover, "payload", None)), "noticed": noticed, "sneak": sneak}
