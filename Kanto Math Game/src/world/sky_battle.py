"""Sky Battles (Pokemon X and Y; Kalos Batch 15, 12-01): two Pokemon battling in the air. Only certain Flying types and
Levitate users may take part, some moves can't be used up there, and running out of eligible Pokemon while others can still
battle is no white-out - you're back where you stood. A trainer's battle gets {"battle_options": {"sky": True}}; the Sky
Trainers stand where X puts them (dev/builders/town_maps/kalos.py, "Sky Trainers").

Bulbapedia's Sky Battle page (read 12-01): the eligible list (national numbers; forms below), the prohibited moves."""

# Every eligible species (X and Y's own list). Duskull / Bronzor / Bronzong only with Levitate; Giratina only in its Origin
# Forme; Arceus only as Flying; every Rotom form; Tornadus / Thundurus / Landorus in both Formes.
ELIGIBLE = {
    6, 12, 17, 18, 22, 41, 42, 92, 93, 109, 110, 123, 130, 142, 144, 145, 146, 149, 164, 165, 166, 169, 176, 178, 187, 188,
    189, 193, 200, 201, 207, 226, 227, 249, 250, 267, 277, 278, 279, 284, 291, 329, 330, 333, 334, 337, 338, 343, 344, 355,
    357, 358, 373, 380, 381, 384, 397, 398, 414, 415, 416, 425, 426, 429, 430, 433, 436, 437, 455, 458, 468, 469, 472, 479,
    480, 481, 482, 487, 488, 493, 520, 521, 527, 528, 561, 567, 581, 587, 602, 603, 604, 615, 628, 630, 635, 641, 642, 645,
    662, 663, 666, 714, 715, 717,
}
LEVITATE_ONLY = {355, 436, 437}

# Moves that can't be used in a Sky Battle (the move names as the game keeps them).
BANNED = {
    "BODY-SLAM", "BULLDOZE", "DIG", "DIVE", "EARTH-POWER", "EARTHQUAKE", "ELECTRIC-TERRAIN", "FIRE-PLEDGE", "FISSURE",
    "FLYING-PRESS", "FRENZY-PLANT", "GEOMANCY", "GRASS-KNOT", "GRASS-PLEDGE", "GRASSY-TERRAIN", "GRAVITY", "HEAT-CRASH",
    "HEAVY-SLAM", "INGRAIN", "LANDS-WRATH", "MAGNITUDE", "MAT-BLOCK", "MISTY-TERRAIN", "MUD-SPORT", "MUDDY-WATER",
    "ROTOTILLER", "SEISMIC-TOSS", "SLAM", "SMACK-DOWN", "SPIKES", "STOMP", "SUBSTITUTE", "SURF", "THOUSAND-ARROWS",
    "THOUSAND-WAVES", "TOXIC-SPIKES", "WATER-PLEDGE", "WATER-SPORT", "PRECIPICE-BLADES", "PSYCHIC-TERRAIN",
}


def _key(name):
    return str(name or "").upper().replace(" ", "-").replace("'", "")


def banned(move):
    return _key(move) in BANNED


def eligible(game, mon):
    """True when this Pokemon may take part in a Sky Battle."""
    if mon is None:
        return False
    pid = int(getattr(mon, "id", 0) or 0)
    if pid not in ELIGIBLE:
        return False
    form = str(getattr(mon, "form", "") or "").lower()
    if pid == 487 and "origin" not in form:
        return False
    if pid == 493 and "flying" not in [str(t).lower() for t in (getattr(mon, "types", None) or [])]:
        return False
    if pid in LEVITATE_ONLY:
        from src.pokemon import abilities
        try:
            return str(abilities.ability(game, mon) or "").upper().replace(" ", "_") == "LEVITATE"
        except Exception:
            return False
    return True


def team(game):
    """Your Pokemon that may take part, in party order."""
    return [p for p in (game.story_manager.player_team or []) if eligible(game, p)]


def ready(game):
    """Your eligible Pokemon that can still battle."""
    return [p for p in team(game) if p.current_hp > 0]
