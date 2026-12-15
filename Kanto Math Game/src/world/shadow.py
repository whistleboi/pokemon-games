"""Shadow Pokemon (Orre: Colosseum and XD; Jordan's answers 11-20, kanto_handoff/orre_check/DECISIONS.md 6-10).

A Shadow Pokemon is one of the "shadow" forms in Orre's FORM_MAP (an id like 9406 = Shadow Makuhita; Jordan's own
Shadow Pokemon are in there too and are kept as they are). This module holds their rules, XD's core:

- Snagging: with the SNAG_MACHINE, a Ball can be thrown at a trainer's Shadow Pokemon mid-battle (src/states/
  battle_shadow.py); at anything else the trainer blocks it.
- The Heart Gauge (mon.shadow = {"gauge", "max", "hidden", "seen"}): it opens (goes down) as the Pokemon battles,
  walks with you, stays at the Day Care, is calmed out of Hyper Mode, or is given a cologne. Five bars; the gauge's max
  comes from the disc's own Shadow data (SHADOW_DATA in orre_area_data.json) or, failing that, from its level.
- Moves: a snagged Pokemon knows its disc's Shadow moves (SHADOW_MOVES; SHADOW_DATA "moves") and its own moves are
  hidden ("????"); one is revealed for each bar the gauge drops, all by the last bar, four moves in all (XD).
- Hyper Mode (Colosseum's Shadows) and Reverse Mode (XD's), as Bulbapedia's two pages give them (Orre canon gaps G6, 12-13;
  the natures are Systems' game-wide ones):
  Hyper Mode: only when you order Shadow Rush, by its nature and the bars left (HYPER_ENTER); going in takes its turn. In it,
  Shadow Rush crits 90% of the time it wouldn't; any other order may be ignored, by nature (HYPER_ACTS: another of its moves,
  "attacks" a trainer, hits itself, does nothing, fumbles its item or its Ball - those two always fail here); it may come to
  its senses on its own (1/256 a turn).
  Reverse Mode: after any move, by species and how far its heart has opened (REVERSE_GROUPS: the closer to open, the likelier);
  costs no turn; it loses 1/16 of its HP (+-1) at each turn's end.
  Both: no items but Scents (HYPER_ITEM); CALL ends either (Hyper: its nature's share off the gauge, HYPER_CALL; Reverse:
  OPEN_CALL), so does a Scent, fainting, the Day Care, purifying. Both last after the battle (saved).
- At 0 the heart is open: it can be purified (the Relic Stone, the Purify Chamber: StoryManager.purify_shadow).
- The dark aura (the Aura Reader, Q10) shows only once Rui (or the Aura Reader) is with you: flag "aura_reader".
Stored Exp. (XD) is not used: Shadow Pokemon level as before, so Jordan's Shadow evolutions still happen (asked 11-20).
"""
import math
import random

SHADOW_RUSH = "SHADOW-RUSH"
# XD's eighteen Shadow moves (assets/data/moves.json; each Shadow's own set is SHADOW_DATA "moves" - Colosseum's Shadows
# know Shadow Rush only, as on that disc. Orre canon gaps G3, 12-13.)
SHADOW_MOVES = ("SHADOW-RUSH", "SHADOW-BLITZ", "SHADOW-BREAK", "SHADOW-END", "SHADOW-BLAST", "SHADOW-WAVE", "SHADOW-RAVE",
                "SHADOW-STORM", "SHADOW-FIRE", "SHADOW-BOLT", "SHADOW-CHILL", "SHADOW-HALF", "SHADOW-DOWN", "SHADOW-MIST",
                "SHADOW-PANIC", "SHADOW-HOLD", "SHADOW-SHED", "SHADOW-SKY")
BARS = 5
SNAG_MACHINE = "SNAG_MACHINE"
AURA_FLAG = "aura_reader"

# How much of the gauge each thing opens (shares of its max). XD varies these by nature; ours are one size.
OPEN_BATTLE = 0.05      # each battle it takes part in
OPEN_STEPS = (64, 0.01)  # every 64 steps in the party
OPEN_CALL = 0.03        # calmed out of Hyper Mode by a call
OPEN_DAYCARE = (100, 0.02)
COLOGNES = {"JOY_SCENT": 0.10, "EXCITE_SCENT": 0.15, "VIVID_SCENT": 0.25, "TIME_FLUTE": 1.0}
HYPER_CHANCE = 0.12      # (old; unused since G6)

# Hyper Mode by nature (Bulbapedia "Hyper Mode", 12-13): six groups
_NG = {"A": "ADAMANT BASHFUL HARDY RELAXED", "B": "CALM LONELY MODEST TIMID", "C": "BOLD BRAVE LAX QUIRKY SASSY",
       "D": "HASTY IMPISH NAUGHTY RASH", "E": "CAREFUL DOCILE QUIET SERIOUS", "F": "GENTLE JOLLY MILD NAIVE"}
NATURE_GROUP = {n: g for g, ns in _NG.items() for n in ns.split()}
# % to go in when ordered Shadow Rush, by bars left 5, 4, 3, 2, 1, 0
HYPER_ENTER = {"A": (30, 70, 70, 70, 50, 25), "B": (30, 25, 20, 15, 10, 5), "C": (50, 40, 30, 20, 10, 5),
               "D": (50, 40, 40, 30, 25, 12), "E": (20, 20, 15, 15, 10, 5), "F": (50, 50, 50, 50, 50, 50)}
HYPER_ACT_KEYS = ("move", "trainer", "player", "self", "nothing", "item", "switch", "obey")
HYPER_ACTS = {"A": (20, 10, 10, 10, 10, 10, 20, 10), "B": (5, 10, 5, 20, 20, 5, 25, 10), "C": (20, 20, 20, 10, 5, 5, 10, 10),
              "D": (30, 10, 5, 5, 30, 5, 5, 10), "E": (12, 12, 12, 12, 12, 12, 12, 16), "F": (40, 5, 5, 5, 5, 25, 5, 10)}
HYPER_CALL = {"SASSY": 150, "BRAVE": 225, "ADAMANT": 225, "NAUGHTY": 225, "BOLD": 225, "RELAXED": 225, "LAX": 225, "MILD": 225,
              "QUIRKY": 225, "LONELY": 450, "TIMID": 450, "SERIOUS": 450, "DOCILE": 600}   # (the rest 300; heart points)
HYPER_RUSH_CRIT = 0.9
HYPER_CALM = 1 / 256
# Reverse Mode by species (Bulbapedia "Reverse Mode", 12-13): % by bars opened - none, 1st, 2nd, 3rd, 4th (and open)
REVERSE_GROUPS = (
    ((0, 2, 5, 10, 15), {70, 113, 167, 175, 179, 220, 316, 343, 363}),
    ((0, 5, 10, 15, 20), {12, 37, 49, 51, 83, 86, 108, 131, 177, 219, 228, 273, 285, 303, 315, 322, 361}),
    ((0, 10, 15, 20, 30), {20, 46, 52, 58, 78, 82, 88, 90, 105, 107, 112, 114, 115, 122, 149, 204, 277, 296, 299, 301, 310,
                           318, 334, 355}),
    ((0, 25, 25, 40, 40), {17, 21, 55, 62, 97, 100, 106, 121, 125, 126, 127, 165, 216, 261, 280, 302, 337, 338, 354}),
    ((0, 20, 35, 50, 50), {15, 24, 57, 85, 103, 123, 128, 143, 144, 145, 146, 249, 335, 373}))
REVERSE_DEFAULT = (0, 10, 15, 20, 30)   # (Jordan's own Shadows, evolved ones: the middle group)
HYPER_ITEM_OK = ("JOY_SCENT", "EXCITE_SCENT", "VIVID_SCENT")


def _form(game, mon_or_id):
    pid = getattr(mon_or_id, "id", mon_or_id)
    return (game.loader.area_data.get("FORM_MAP", {}).get(str(pid)) or {})


def is_shadow_id(game, pid):
    return _form(game, pid).get("form") == "shadow"


def is_shadow(game, mon):
    return mon is not None and is_shadow_id(game, mon.id)


def base_id(game, mon):
    """The ordinary species a Shadow form purifies into."""
    m = _form(game, mon)
    return int(m.get("id") or mon.id)


def data_for(game, mon):
    """The disc's Shadow data for this form (heart gauge, catch rate, its Shadow moves), or {}."""
    return (game.loader.area_data.get("SHADOW_DATA") or {}).get(str(getattr(mon, "id", mon))) or {}


def shadow_moves(game, mon):
    """The disc's Shadow moves for this form ([] for anything that isn't a Shadow Pokemon; Shadow Rush if it has none)."""
    if not is_shadow(game, mon):
        return []
    return [m for m in (data_for(game, mon).get("moves") or []) if m in SHADOW_MOVES][:4] or [SHADOW_RUSH]


def can_snag(game, mon):
    story = game.story_manager
    return is_shadow(game, mon) and story.inventory.get(SNAG_MACHINE, 0) > 0


def aura_visible(game):
    """Shadow Pokemon are marked (their dark aura) once Rui or the Aura Reader is with you (Q10)."""
    flags = game.story_manager.story_flags
    return (bool(flags.get(AURA_FLAG) or flags.get("orre_rui_joined") or flags.get("got_snag_machine"))   # (older saves: met Rui the old way)
            or game.story_manager.get_current_region() != "ORRE")


def snag_flag(game, mon):
    """The story flag a snag sets: the shadow_pool entry for this form, else snagged_<name>."""
    prog = game.loader.area_data.get("STORY_PROGRESSION", {})
    for a in prog.values():
        for s in (a.get("shadow_pool") or []) if isinstance(a, dict) else []:
            if int(s.get("id", 0)) == int(mon.id):
                return s.get("flag")
    name = (_form(game, mon).get("name") or str(mon.id)).lower().replace(" ", "_").replace(".", "")
    return f"snagged_{name}"


# ------------------------------------------------------------------ the heart gauge
def make_shadow(game, mon):
    """A Shadow Pokemon just snagged: its gauge full, its moves hidden behind SHADOW-RUSH."""
    if getattr(mon, "shadow", None):
        return mon
    d = data_for(game, mon)
    full = int(d.get("heart") or max(1000, 120 * int(mon.level)))
    if not getattr(mon, "moves", None):   # (a Pokemon made for a battle gets its moves when it first fights)
        from src.pokemon import moves as movelib
        movelib.ensure_moves(game, mon)
    moves = [m for m in (getattr(mon, "moves", None) or []) if m not in SHADOW_MOVES]
    if len(moves) < 4:   # (its Shadow moves took slots in battle: its own four come back when purified, as in XD)
        from src.pokemon import moves as movelib
        moves += [m for m in reversed(movelib.default_moves(game, mon)) if m not in moves and m not in SHADOW_MOVES
                  and m != movelib.FALLBACK][:4 - len(moves)]
    mon.shadow = {"gauge": full, "max": full, "hidden": moves[:4], "hyper": False, "smoves": shadow_moves(game, mon)}
    _refresh_moves(mon)
    return mon


def bars(mon):
    s = getattr(mon, "shadow", None)
    if not s:
        return 0
    return int(math.ceil(BARS * max(0, s["gauge"]) / max(1, s["max"])))


def is_open(mon):
    s = getattr(mon, "shadow", None)
    return bool(s) and s["gauge"] <= 0


def _refresh_moves(mon):
    """Its Shadow moves plus the hidden moves this gauge has revealed (one per bar gone, all at the last bar), four at most."""
    s = mon.shadow
    sm = list(s.get("smoves") or [SHADOW_RUSH])
    shown = max(0, min(len(s["hidden"]), BARS - bars(mon) if bars(mon) > 1 else len(s["hidden"])))
    mon.moves = sm + s["hidden"][:shown][:max(0, 4 - len(sm))]


def open_heart(game, mon, share, why=""):
    """Opens the gauge by a share of its max. Returns lines to show (a move remembered, the heart opened)."""
    s = getattr(mon, "shadow", None)
    if not s or s["gauge"] <= 0:
        return []
    before, shown = bars(mon), len(mon.moves)
    s["gauge"] = max(0, s["gauge"] - max(1, int(s["max"] * share)))
    lines = []
    if bars(mon) != before:
        _refresh_moves(mon)
        if len(mon.moves) > shown:
            lines.append(f"{mon.display_name.upper()} remembered {mon.moves[-1].replace('-', ' ')}!")
    if s["gauge"] <= 0:
        lines.append(f"{mon.display_name.upper()}'s heart is open! It can be purified now.")
    return lines


def after_battle(game, team, fought):
    """Every Shadow Pokemon that took part in a battle opens a little."""
    lines = []
    for mon in team:
        if mon is not None and getattr(mon, "shadow", None) and id(mon) in {id(m) for m in fought}:
            lines += open_heart(game, mon, OPEN_BATTLE)   # (G6: Hyper / Reverse Mode last after the battle, as both games)
    return lines


def walked(game, steps=1):
    """Steps with Shadow Pokemon in the party (called from the maps' step counter)."""
    story = game.story_manager
    n = story.story_flags.get("_shadow_steps", 0) + steps
    every, share = OPEN_STEPS
    lines = []
    while n >= every:
        n -= every
        for mon in story.player_team:
            if mon is not None and getattr(mon, "shadow", None):
                lines += open_heart(game, mon, share)
    story.story_flags["_shadow_steps"] = n
    from src.pokemon import breeding   # (11-24: a Shadow Pokemon left at the Day Care opens too, as in XD - OPEN_DAYCARE; quietly,
    kept = [m for m in breeding.daycare(story).get("mons") or [] if m is not None and getattr(m, "shadow", None)]   # it isn't with you)
    if kept:
        d = story.story_flags.get("_shadow_dc_steps", 0) + steps
        every, share = OPEN_DAYCARE
        while d >= every:
            d -= every
            for mon in kept:
                mon.shadow["hyper"] = False   # (the Day Care brings it out of Hyper / Reverse Mode)
                open_heart(game, mon, share)
        story.story_flags["_shadow_dc_steps"] = d
    return lines


def cologne(game, mon, item):
    if item not in COLOGNES or not getattr(mon, "shadow", None):
        return []
    out = [f"{mon.display_name.upper()} enjoyed the scent!"]
    if mon.shadow.get("hyper"):
        mon.shadow["hyper"] = False
        out.append(f"{mon.display_name.upper()} came to its senses!")
    return out + open_heart(game, mon, COLOGNES[item])


# ------------------------------------------------------------------ Hyper Mode / Reverse Mode (in battle; G6)
def mode_of(game, mon):
    """"hyper" (Colosseum's Shadows, and any not from XD) or "reverse" (XD's)."""
    return "reverse" if (data_for(game, mon) or {}).get("game") == "xd" else "hyper"


def in_mode(mon):
    s = getattr(mon, "shadow", None)
    return bool(s and s.get("hyper"))


def mode_name(game, mon):
    return "REVERSE MODE" if mode_of(game, mon) == "reverse" else "HYPER MODE"


def _nature(mon):
    from src.pokemon import natures
    return natures.of(mon)


def hyper_enter_chance(mon):
    left = max(0, min(BARS, bars(mon)))
    return HYPER_ENTER[NATURE_GROUP.get(_nature(mon), "C")][BARS - left] / 100


def reverse_chance(game, mon):
    row = next((r for r, ids in REVERSE_GROUPS if base_id(game, mon) in ids), REVERSE_DEFAULT)
    opened = max(0, min(4, BARS - bars(mon)))
    return row[opened] / 100


def hyper_act(mon, rng=random):
    """In Hyper Mode, ordered anything but Shadow Rush: what it does (one of HYPER_ACT_KEYS)."""
    w = HYPER_ACTS[NATURE_GROUP.get(_nature(mon), "C")]
    r = rng.random() * sum(w)
    for k, x in zip(HYPER_ACT_KEYS, w):
        r -= x
        if r < 0:
            return k
    return "obey"


def try_hyper(game, mon, move, rng=random):
    """Ordered a move: a Colosseum Shadow may go into Hyper Mode (only for Shadow Rush). Lines if it did (its turn is spent)."""
    s = getattr(mon, "shadow", None)
    if not s or s.get("hyper") or mode_of(game, mon) != "hyper" or move != SHADOW_RUSH:
        return []
    if rng.random() < hyper_enter_chance(mon):
        s["hyper"] = True
        n = mon.display_name.upper()
        return [f"{n}'s emotions rose to a fever pitch!", "It entered HYPER MODE!"]
    return []


def try_reverse(game, mon, rng=random):
    """It used a move: an XD Shadow may go into Reverse Mode (no turn spent). Lines."""
    s = getattr(mon, "shadow", None)
    if not s or s.get("hyper") or mode_of(game, mon) != "reverse":
        return []
    if rng.random() < reverse_chance(game, mon):
        s["hyper"] = True
        return [f"{mon.display_name.upper()} went into REVERSE MODE!"]
    return []


def reverse_chip(mon, max_hp, rng=random):
    """Reverse Mode's end-of-turn damage: a sixteenth of its max HP, one more or less at random."""
    return max(1, max_hp // 16 + rng.choice((-1, 0, 1)))


def call(game, mon):
    """CALL: brings a Pokemon out of Hyper / Reverse Mode (and opens its heart); else it just perks up."""
    name = mon.display_name.upper()
    s = getattr(mon, "shadow", None)
    if s and s["hyper"]:
        s["hyper"] = False
        out = [f"{game.player_name} called out to {name}!", f"{name} came to its senses from the trainer's call!"]
        if mode_of(game, mon) == "hyper":
            amt = HYPER_CALL.get(_nature(mon), 300)
            return out + open_heart(game, mon, amt / max(1, s["max"]))
        return out + open_heart(game, mon, OPEN_CALL)
    return [f"{game.player_name} called out to {name}!", f"{name} is paying attention!"]


def item_blocked(game, mon, item):
    """No items for a Pokemon in Hyper / Reverse Mode, but Scents: the line, or None."""
    if in_mode(mon) and item not in HYPER_ITEM_OK:
        return f"{mon.display_name.upper()} is in {mode_name(game, mon)}! It won't accept an item!"
    return None


def damage_mult(game, attacker, defender, move_type):
    """Shadow moves (XD): twice as strong on ordinary Pokemon, half on Shadow ones."""
    if move_type != "SHADOW":
        return 1.0
    return 0.5 if is_shadow(game, defender) else 2.0


# ------------------------------------------------------------------ saving
def to_record(mon):
    s = getattr(mon, "shadow", None)
    return dict(s) if s else None


def from_record(mon, rec):
    if rec:
        mon.shadow = {"gauge": int(rec.get("gauge", 0)), "max": int(rec.get("max", 1)),
                      "hidden": list(rec.get("hidden") or []), "hyper": bool(rec.get("hyper")),   # (G6: kept)
                      "smoves": list(rec.get("smoves") or [SHADOW_RUSH])}   # (older saves: Shadow Rush, as they had)


def purified(mon):
    """Purified: the Shadow record goes, its own moves come back."""
    s = getattr(mon, "shadow", None)
    if s:
        mon.moves = list(s["hidden"]) or [m for m in mon.moves if m not in SHADOW_MOVES]
        mon.shadow = None
    return mon


def receive_snagged(game, mon):
    """A snagged Pokemon joins you (party, or the PC when it's full). Returns the lines."""
    story = game.story_manager
    make_shadow(game, mon)
    mon.current_hp = max(1, mon.current_hp)
    mon.caught_region = story.get_current_region()
    mon.caught_level = mon.level
    mon.caught_ball = getattr(story, "selected_ball", None) or "POKE_BALL"
    flag = snag_flag(game, mon)
    if flag:
        story.story_flags[flag] = True
    story.catch_counts[str(mon.id)] = story.catch_counts.get(str(mon.id), 0) + 1
    name = mon.display_name.upper()
    lines = [f"Gotcha! {name} was snagged!"]
    if len([p for p in story.player_team if p]) < 6:
        story.player_team.append(mon)
    else:
        story.deposit_to_pc(mon)
        lines.append(f"{name} was sent to the PC.")
    try:
        game.data.add_pokemon(mon)
        game.update_save_data()
    except Exception:
        pass
    return lines
