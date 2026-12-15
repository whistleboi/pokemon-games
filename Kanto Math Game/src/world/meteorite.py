"""The Meteorite on display in Professor Cozmo's house, Fallarbor Town (Omega Ruby / Alpha Sapphire; Hoenn G13a, 12-14):
bring Deoxys and it changes its form, in the games' order Normal -> Attack -> Defense -> Speed -> Normal. Each form is
its own data (FORM_MAP 2200-2202 in hoenn_area_data.json: stats, pictures); moves and everything else stay.
Event {"world": "meteorite"}."""
from src.pokemon import forms as _forms

DEOXYS = 386
ORDER = ["normal", "attack", "defense", "speed"]
NAMES = {"normal": "Normal Forme", "attack": "Attack Forme", "defense": "Defense Forme", "speed": "Speed Forme"}


def change(game, slot, form):
    """Rebuild the Deoxys in party slot `slot` in `form`; returns the new Pokemon (or None if it's not a Deoxys)."""
    story = game.story_manager
    party = story.player_team
    p = party[slot] if 0 <= slot < len(party) else None
    if p is None or int(getattr(p, "id", 0) or 0) != DEOXYS:
        return None
    moves = list(getattr(p, "moves", None) or [])
    rec = story._pokemon_record(p)
    rec["form"] = form if form in ORDER else "normal"
    party[slot] = story._load_pokemon(rec, game.loader)
    if moves:
        party[slot].moves = moves
    _forms.form_extras(party[slot], rec["form"])
    return party[slot]


def event(state_, ev, lines, show):
    game = state_.game
    party = game.story_manager.player_team
    slot = next((i for i, p in enumerate(party) if p and not getattr(p, "is_egg", False)
                 and int(getattr(p, "id", 0) or 0) == DEOXYS), None)
    if slot is None:
        show(["A Meteorite that fell from space is on display.", "It gives off a faint, strange glow..."])
        return
    now = game.story_manager._pokemon_record(party[slot]).get("form") or "normal"
    to = ORDER[(ORDER.index(now) + 1) % len(ORDER)] if now in ORDER else "attack"
    p = change(game, slot, to)
    show(["The Meteorite began to glow!", f"{p.display_name} reacted to the Meteorite!",
          f"{p.display_name} changed to its {NAMES[to]}!"])
