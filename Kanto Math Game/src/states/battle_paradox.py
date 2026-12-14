"""Protosynthesis and Quark Drive, and Booster Energy (12-14, Systems 2 for Paldea's Paradox Pokemon; game-wide - the
Abilities work wherever a Paradox Pokemon battles, as any Ability does). Bulbapedia's rules ("Protosynthesis (Ability)",
"Quark Drive (Ability)", "Booster Energy"):

- Protosynthesis: in harsh sunlight (not with Cloud Nine / Air Lock on the field; a Utility Umbrella doesn't stop it), or
  with Booster Energy held. Quark Drive: on Electric Terrain, or with Booster Energy.
- The holder's highest stat (HP aside; stat stages counted, held items not) goes up by 30%, Speed by 50%. Ties go Attack,
  Defense, Sp. Atk, Sp. Def, Speed. The stat is fixed when it turns on.
- The sun / the terrain comes first: Booster Energy isn't used while they're up. Turned on by them, the boost ends when
  they do (then a held Booster Energy takes over, used up); turned on by Booster Energy, it lasts until the Pokemon leaves
  the field. Not passed on by Baton Pass (it's kept per Pokemon, and dropped as it leaves).

Checked when a Pokemon comes in, as each turn ends, and when a stat is read (so sun set mid-turn counts at once; its
line shows at the turn's end).
"""
ABILITIES = {"PROTOSYNTHESIS": "protosynthesis", "QUARKDRIVE": "quark"}
NAMES = {"PROTOSYNTHESIS": "Protosynthesis", "QUARKDRIVE": "Quark Drive"}
ORDER = ("ATTACK", "DEFENSE", "SPATK", "SPDEF", "SPEED")
LABEL = {"ATTACK": "Attack", "DEFENSE": "Defense", "SPATK": "Sp. Atk", "SPDEF": "Sp. Def", "SPEED": "Speed"}
STAGE_KEY = {"ATTACK": "ATTACK", "DEFENSE": "DEFENSE", "SPATK": "SPATK", "SPDEF": "SPDEF", "SPEED": "SPEED"}
BOOST, SPEED_BOOST = 5325 / 4096, 1.5
ITEM = "BOOSTER_ENERGY"


def _field_on(battle, a):
    if a == "PROTOSYNTHESIS":
        return battle.weather_now() in ("SUN", "HARSH_SUN")
    return battle.terrain() == "electric"


def highest(battle, mon):
    """The stat it boosts: the highest after stat stages (no items), ties by ORDER."""
    from src.states.battle_effects import stage_mult
    stages = battle.stages(mon)
    best, val = None, -1
    for key in ORDER:
        v = mon.stat_value(key) * stage_mult(stages.get(STAGE_KEY[key], 0))
        if v > val:
            best, val = key, v
    return best


def _state(battle, mon):
    return battle.vol(mon).get("paradox")


def update(battle, mon, quiet=False):
    """Turn it on or off for mon as things stand. Lines (none when quiet: they wait for the turn's end)."""
    if mon is None or battle._hp(mon) <= 0:
        return []
    a = battle.ab(mon)
    v = battle.vol(mon)
    st = v.get("paradox")
    if a not in ABILITIES or getattr(mon, "_transformed", None) or v.get("transformed"):
        if st:
            v.pop("paradox", None)
        return []
    name, label, lines = NAMES[a], battle._label(mon), []
    on_field = _field_on(battle, a)
    if st and st.get("by") == "field" and not on_field:
        v.pop("paradox", None)
        st = None
        lines.append(f"The effects of {label}'s {name} wore off!")
    if st is None:
        if on_field:
            stat = highest(battle, mon)
            st = v["paradox"] = {"stat": stat, "by": "field", "said": False}
            lines.append("The harsh sunlight activated " if a == "PROTOSYNTHESIS" else "The Electric Terrain activated ")
            lines[-1] += f"{label}'s {name}!"
        elif battle.held(mon) == ITEM:
            battle.consume_held(mon)
            stat = highest(battle, mon)
            st = v["paradox"] = {"stat": stat, "by": "item", "said": False}
            lines.append(f"{label} used its Booster Energy to activate its {name}!")
        else:
            return [] if quiet else lines
        lines.append(f"{label}'s {LABEL[st['stat']]} was heightened!")
    if quiet:
        v.setdefault("paradox_lines", []).extend(lines)
        return []
    held = v.pop("paradox_lines", [])
    return held + lines


def mult(battle, mon, stat):
    """The multiplier on mon's stat (ATTACK, DEFENSE, SPATK, SPDEF, SPEED): 1.3 / 1.5 on its boosted one."""
    if mon is None or battle.ab(mon) not in ABILITIES:
        return 1.0
    update(battle, mon, quiet=True)
    st = _state(battle, mon)
    if not st or st.get("stat") != stat:
        return 1.0
    return SPEED_BOOST if stat == "SPEED" else BOOST


def end_of_turn(battle, mons):
    out = []
    for mon in mons:
        if mon is not None and battle.ab(mon) in ABILITIES:
            out += update(battle, mon)
    return out


def left_field(battle, mon):
    battle.vol(mon).pop("paradox", None)
    battle.vol(mon).pop("paradox_lines", None)
