# [REF-0090: Abilities]
"""Abilities (Jordan, 11-03): every Pokemon has one, as in the games, from Pokemon Journeys' PBS
data (Pokemon Essentials) and PokeAPI for the newer ones (dev/builders/import_species_data.py).

A Pokemon keeps an ability *slot* (Pokemon.ability_slot: 0 or 1 = its species' abilities, 2 = the
hidden one), so evolving or Mega Evolving gives it the new species' ability in the same slot.
Hidden abilities: about 5% of new Pokemon have theirs (HIDDEN_CHANCE); a parent passes its hidden
ability to an egg 60% of the time (the Daycare).

Data:
  assets/data/abilities.json     {KEY: {"name", "desc"}}
  assets/data/species_data.json  {id: {"abilities", "hidden", "gender", "egg_groups"}}
  assets/data/move_flags.json    {MOVE: ["contact", "punch", "bite", "sound", "pulse", "bomb", "powder", "dance", "slicing"]}
The battle effects are in src/states/battle_abilities.py.
"""
import json
import os
import random

HIDDEN_SLOT = 2
SPECIAL_SLOT = 3   # (species_data.json "special": an ability only a gift has - the Battle Bond Greninja, 12-12; never rolled)
HIDDEN_CHANCE = 0.05


def _load(game, name):
    cache = game.__dict__.setdefault("_ability_data", {})
    if name not in cache:
        try:
            with open(os.path.join(game.assets.assets_dir, "data", name), encoding="utf-8") as f:
                cache[name] = json.load(f)
        except (OSError, ValueError, TypeError):
            cache[name] = {}
    return cache[name]


def table(game):
    return _load(game, "abilities.json")


def species_table(game):
    return _load(game, "species_data.json")


def _form_entry_id(game, pid, form):
    """A form's own id in species_data.json, for a Pokemon kept as its base id + a form name (a Hisuian
    Typhlosion saved as 157 "hisuian" -> 2043, with Frisk): None when the form has no entry of its own."""
    if not form or str(form).lower() == "normal" or not getattr(game, "loader", None):
        return None
    ids = game.__dict__.get("_form_entry_ids")
    if ids is None:
        fm = game.loader.area_data.get("FORM_MAP", {}) or {}
        ids = {}
        for k, m in fm.items():
            ids.setdefault((str(m.get("id", "")), str(m.get("form", "")).lower()), k)
        if fm:
            game._form_entry_ids = ids
    f = str(form).lower()
    fid = ids.get((str(pid), f)) or ids.get((str(pid), f.split("_")[0]))   # ("paldean_aqua": a Paldean Tauros)
    return fid if fid and fid in species_table(game) else None


def species(game, pid, form=None):
    """The species (or form) entry: abilities, hidden, gender, egg groups ({} if unknown). A form name
    (form=mon.form) picks that form's own entry where it has one (12-15: regional forms' own abilities)."""
    data = species_table(game)
    entry = data.get(str(_form_entry_id(game, pid, form) or pid))
    if entry is None:
        form = game.loader.area_data.get("FORM_MAP", {}).get(str(pid)) if getattr(game, "loader", None) else None
        entry = data.get(str((form or {}).get("id", "")), {})
    return entry or {}


def roll_slot(rng=random):
    """A new Pokemon's slot: hidden about 1 time in 20, else either of the two."""
    return HIDDEN_SLOT if rng.random() < HIDDEN_CHANCE else rng.randint(0, 1)


def key_for(game, pid, slot, form=None):
    """The ability a Pokemon of this species/form has in this slot (the hidden slot falls back to
    a normal one when the species has no hidden ability)."""
    entry = species(game, pid, form)
    if slot == SPECIAL_SLOT and entry.get("special"):
        return entry["special"]
    normal = entry.get("abilities") or []
    if slot == HIDDEN_SLOT and entry.get("hidden"):
        return entry["hidden"]
    if not normal:
        return entry.get("hidden")
    return normal[int(slot or 0) % len(normal)]


def ability(game, mon):
    """The ability this Pokemon has now (its battle form's, e.g. a Mega's)."""
    if mon is None:
        return None
    override = getattr(mon, "ability_override", None)
    if override:
        return override
    slot = getattr(mon, "ability_slot", None)
    if slot is None:
        slot = mon.ability_slot = roll_slot()
    return key_for(game, mon.id, slot, getattr(mon, "form", None))


def name(game, key):
    if not key:
        return "None"
    return (table(game).get(key) or {}).get("name") or key.title()


def desc(game, key):
    return (table(game).get(key) or {}).get("desc") or ""


def is_hidden(game, mon):
    entry = species(game, mon.id, getattr(mon, "form", None))
    return getattr(mon, "ability_slot", 0) == HIDDEN_SLOT and bool(entry.get("hidden"))


def choices(game, pid, form=None):
    """(normal abilities, hidden) of a species (the Pokedex page)."""
    entry = species(game, pid, form)
    return list(entry.get("abilities") or []), entry.get("hidden")


def move_flags(game, move):
    return set(_load(game, "move_flags.json").get(str(move).upper(), ()))
