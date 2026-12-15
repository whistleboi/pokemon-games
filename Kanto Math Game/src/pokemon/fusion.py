"""Fusing two party Pokemon with a key item, and splitting them again (Alola batch 19, Ultra Sun / Ultra Moon: Colress's
N-Solarizer and N-Lunarizer, given in Mount Lanakila's crater once Necrozma is caught).

Used from the Bag on the base Pokemon: with its partner in the party, the two fuse - the base turns into the fused form
(its own record, with "fused_with": {"mon": the partner's record, "move": the move it gave up} - saved with it) and the partner leaves the party.
Used again on the fused form, they split: the base goes back to its own form and the partner rejoins the party (there
must be room, as in the games). The fused form learns its signature move in place of its last one (Sunsteel Strike /
Moongeist Beam - what Solganium Z / Lunalium Z power up); splitting puts the old move back.
"""

# item: (base species, partner species, fused form id, signature move, partner's name)
FUSERS = {"N_SOLARIZER": (800, 791, 7001, "SUNSTEEL-STRIKE", "Solgaleo"),
          "N_LUNARIZER": (800, 792, 7002, "MOONGEIST-BEAM", "Lunala"),
          # (Galar G5 12-14, The Crown Tundra: the Reins of Unity - Calyrex with Glastrier or Spectrier, one item, two pairs.
          #  The Rider caught at the Crown Shrine came fused: split, its steed comes out fresh at its level - FRESH)
          "REINS_OF_UNITY": [(898, 896, 8006, "GLACIAL-LANCE", "Glastrier"), (898, 897, 8007, "ASTRAL-BARRAGE", "Spectrier")]}
FRESH = {"REINS_OF_UNITY"}
ITEM_TEXT = {"N_SOLARIZER": "Colress's machine: it fuses Necrozma with Solgaleo into Dusk Mane Necrozma - and splits them again.",
             "N_LUNARIZER": "Colress's machine: it fuses Necrozma with Lunala into Dawn Wings Necrozma - and splits them again."}


def _sid(p):
    return int(getattr(p, "id", 0) or 0)


def _rows(item):
    row = FUSERS.get(item)
    return [] if not row else row if isinstance(row, list) else [row]


def _row_for(item, p, party):
    """The pair this item would act on for p: its fused form's, else the first partner in the party."""
    rows = _rows(item)
    for row in rows:
        if p is not None and _sid(p) == row[2]:
            return row
    for row in rows:
        if p is not None and _sid(p) == row[0] and any(q is not None and _sid(q) == row[1] for q in party):
            return row
    return rows[0] if rows else None


def works(item, p, party):
    """Would this item do something used on p? (a base with its partner along, or its own fused form with room to split)"""
    row = _row_for(item, p, party)
    if not row or p is None:
        return False
    base, partner, fused = row[0], row[1], row[2]
    if _sid(p) == base:
        return any(q is not None and _sid(q) == partner for q in party)
    return (_sid(p) == fused and (bool((getattr(p, "fused_with", None) or {}).get("mon")) or item in FRESH)
            and len([q for q in party if q is not None]) < 6)


def use(game, item, slot):
    """Fuse or split the party Pokemon in `slot`. Returns the lines to show."""
    story = game.story_manager
    party = story.player_team
    row = _row_for(item, party[slot] if slot < len(party) else None, party)
    if not row or slot >= len(party) or party[slot] is None:
        return ["It won't have any effect."]
    base, partner, fused, sig, partner_name = row
    p = party[slot]
    fm = game.loader.area_data.get("FORM_MAP") or {}
    if _sid(p) == base:
        j = next((i for i, q in enumerate(party) if q is not None and _sid(q) == partner), None)
        if j is None:
            return [f"There's no {partner_name} in your party to fuse with."]
        mate = party[j]
        rec = story._pokemon_record(p)
        rec["id"] = fused
        rec["form"] = (fm.get(str(fused)) or {}).get("form", "normal")
        moves = list(rec.get("moves") or [])
        rec["fused_with"] = {"mon": story._pokemon_record(mate), "move": None}
        if sig not in moves:
            rec["fused_with"]["move"] = moves[-1] if len(moves) >= 4 else None
            moves = (moves[:3] if len(moves) >= 4 else moves) + [sig]
            rec["moves"] = moves
            pool = list(rec.get("move_pool") or [])
            if sig not in pool:
                rec["move_pool"] = pool + [sig]
        new = story._load_pokemon(rec, game.loader)
        party[slot] = new
        party.pop(j)
        game.data.add_pokemon(new)
        return [f"{p.display_name} fused with {mate.display_name}!",
                f"It became {(fm.get(str(fused)) or {}).get('name', 'its fused form').replace(' - ', ' ')}!"]
    if _sid(p) == fused:
        held = getattr(p, "fused_with", None) or {}
        mate_rec = held.get("mon")
        if not mate_rec and item not in FRESH:
            return ["It won't have any effect."]
        if len([q for q in party if q is not None]) >= 6:
            return [f"There's no room in your party for {partner_name}."]
        rec = story._pokemon_record(p)
        rec["id"] = base
        rec["form"] = "normal"
        rec["fused_with"] = None
        old = held.get("move")
        moves = [m for m in (rec.get("moves") or []) if m != sig]
        if old and old not in moves:
            moves.append(old)
        rec["moves"] = moves or ["CONFUSION"]
        party[slot] = back = story._load_pokemon(rec, game.loader)
        if mate_rec:
            mate = story._load_pokemon(mate_rec, game.loader)
        else:   # (caught already fused: its steed comes out at its level)
            from src.pokemon.data import Pokemon
            mate = Pokemon(game.loader.fetch_specific(partner), game.assets, size_mult=2.5)
            mate.level = p.level
            mate.caught_region = getattr(p, "caught_region", None)
            mate.current_hp = mate.get_max_hp()
            game.data.add_pokemon(mate)
        party.append(mate)
        return [f"{back.display_name} and {mate.display_name} split apart!", f"{mate.display_name} rejoined your party!"]
    return ["It won't have any effect."]
