"""A form change mid-battle at set HP points (12-14, Jordan's Kalos picks via the hub: Zygarde 10% -> 50% -> Complete;
general, for any region's boss).

The battle option "hp_forms": a list of steps, in order, each once:
    {"below": 0.5,                 # its HP share at or under which it changes (at the turn's end, as Power Construct)
     "id": 6002,                   # the form to become: a Pokemon number the loader knows (a form's own smart number)...
     "form": {...},                # ...or a form as forms.apply_form takes it (form, name, types, stats, sprite[, ability])
     "stats": {...}, "types": [..], "name": "..", "ability": "..",   # with an "id": its own, over the loader's (a form
                                   #  number may carry only its name and picture - Zygarde's 10% / Complete share 718's)
     "hp": "gain",                 # its HP after: "gain" (max HP up, the rise added - Power Construct; the default),
                                   #  "share" (the same share of the new max), "full", or "keep"
     "lines": ["..."],             # what the battle says (default: "<FOE> transformed into <NAME>!")
     "who": 718}                   # optional: only this species / number (default: the foe that opened the battle)
Stats, types, Ability, name and picture change in place; the HP bar follows. The first step keeps what the foe was
(forms.revert_form puts it back as the battle ends, as a Mega's); later steps change again on top.

The battle option "loss_ok" (see battle.py): losing doesn't white out - the team is healed (unless {"heal": false}) and the
story goes on, the battle's after_battle(battle, won=False) told as with any battle.
"""
from src.pokemon import forms


def _steps(battle):
    return battle.battle_options.get("hp_forms") or []


def _form_of(battle, step):
    """The form dict a step names (built from the loader for an "id")."""
    if step.get("form"):
        return dict(step["form"]), None
    from src.pokemon.data import Pokemon
    raw = battle.game.loader.fetch_specific(int(step["id"]))
    other = Pokemon(raw, battle.game.assets)
    return {"form": getattr(other, "form", None) or str(step["id"]), "name": step.get("name") or other.display_name,
            "types": list(step.get("types") or other.types), "stats": dict(step.get("stats") or other.base_stats),
            "ability": step.get("ability")}, other


def _matches(battle, mon, step):
    who = step.get("who")
    if who is None:
        first = battle.__dict__.get("_hpf_who")
        if first is None:
            first = battle._hpf_who = id(battle.opponent_team[0]) if getattr(battle, "opponent_team", None) else id(mon)
        return id(mon) == first
    return int(who) in (int(getattr(mon, "id", 0) or 0), int(getattr(mon, "meta_id", 0) or 0))


def _bars(battle, mon):
    """The battle's own HP fields for mon: ("opponent_hp", "opp_max_hp", its HP multiplier) / the player's / None."""
    if mon is getattr(battle, "opponent_pokemon", None) and "opponent_hp" in battle.__dict__:
        return "opponent_hp", "opp_max_hp", getattr(battle, "opp_hp_mult", 1) or 1
    if mon is getattr(battle, "player_pokemon", None) and "player_hp" in battle.__dict__:
        return "player_hp", "player_max_hp", 1
    return None


def change(battle, mon, step):
    """mon into the step's form now: its lines."""
    old_name = mon.display_name.upper()
    hp, was_max = battle._hp(mon), max(1, battle._max_hp(mon))
    form, other = _form_of(battle, step)
    form = dict(form, sprite=form.get("sprite") or "_none_.png")   # (no picture of its own here: the loader's, below)
    if not forms.is_changed(mon):
        forms.apply_form(battle.game.assets, mon, form)
    else:   # (a later step: changes again on top, what it was at the start still kept for the battle's end)
        keep = mon._form_state
        del mon._form_state
        forms.apply_form(battle.game.assets, mon, form)
        mon._form_state = keep
    if other is not None:   # (the loader's own picture of that form, sized as the one it replaces)
        import pygame
        for attr in ("image", "back_image", "sidebar_image"):
            cur, new = getattr(mon, attr, None), getattr(other, attr, None)
            if cur is not None and new is not None:
                setattr(mon, attr, pygame.transform.scale(new, cur.get_size()))
    bars = _bars(battle, mon)
    mult = bars[2] if bars else 1
    now_max = mon.get_max_hp() * mult
    how = step.get("hp", "gain")
    new = {"full": now_max, "keep": min(hp, now_max), "share": round(hp * now_max / was_max)}.get(
        how, min(now_max, hp + max(0, now_max - was_max)))
    new = max(1, int(new))
    if bars:
        setattr(battle, bars[1], now_max)
        setattr(battle, bars[0], new)
    mon.current_hp = max(1, round(new / mult))
    battle.vol(mon).pop("ability", None)
    lines = list(step.get("lines") or [f"{old_name} transformed into {mon.display_name.upper()}!"])
    return [ln.replace("{name}", mon.display_name.upper()).replace("{was}", old_name) for ln in lines]


def end_of_turn(battle, mons=None):
    """At the turn's end: each foe on the field at or under its next step's share changes (its lines)."""
    steps = _steps(battle)
    if not steps:
        return []
    done = battle.__dict__.setdefault("_hpf_done", {})
    out = []
    for mon in (mons if mons is not None else [getattr(battle, "opponent_pokemon", None)]):
        if mon is None or battle._hp(mon) <= 0:
            continue
        i = done.get(id(mon), 0)
        while i < len(steps) and _matches(battle, mon, steps[i]):
            share = battle._hp(mon) / max(1, battle._max_hp(mon))
            if share > float(steps[i].get("below", 0.5)):
                break
            out += change(battle, mon, steps[i])
            i += 1
            done[id(mon)] = i
            break   # (one change a turn, as the games)
    return out
