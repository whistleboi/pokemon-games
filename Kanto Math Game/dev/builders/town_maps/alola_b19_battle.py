# Alola batch 19, the battle side (12-01): its map people and changes, run at the end of alola.py in alola.py's namespace
# (its helpers and MAPS). The rules live in src: species Z-Moves (src/pokemon/zpower.py SPECIES_Z), Lycanroc's forms
# (src/pokemon/evolution.py), the ribbons (src/world/alola_ribbons.py), the Tree's Super courses and Rada
# (src/world/frontier.py SUPER, src/world/battle_tree.py).


def _b19_opts(m):
    """Every option of every person on a map (a person is one option or a list of them)."""
    return [c for o in m["people"] for c in (o if isinstance(o, list) else [o]) if isinstance(c, dict)]


def _b19_free(m, x, y, ok='."s'):
    """The nearest open tile of a built map's art to (x, y) - not a person already there."""
    rows = m["art"]
    return min(((a, b) for b, r in enumerate(rows) for a, c in enumerate(r) if c in ok),
               key=lambda t: (abs(t[0] - x) + abs(t[1] - y), t[1], t[0]))


# ---- the Footprint Ribbon: the Hano Grand Resort's Pokemon Breeder (lobby) - a lead Pokemon 30 levels past where you met
_b19_breeder = [c for c in _b19_opts(HANO_GRAND_RESORT["rooms"]["lobby"]) if c.get("text") == "Pokemon Breeder"]
for _c in _b19_breeder:
    _c["event"] = {"lines": ["Breeder: Let me see your lead Pokemon... has it grown thirty levels since you met it?"],
                   "world": "alola_ribbons", "breeder": True}

# ---- the Best Friends Ribbon: the girl in Malie City's community center (USUM: its sitting area), for a lead Pokemon
# that loves you as much as it can (the most affection, or friendship)
_b19_cc = MALIE_CITY["rooms"]["community"]
_add_person(_b19_cc, *_b19_free(_b19_cc, 16, 11), {
    "text": "Girl", "action": "EVENT", "_look": "sheet:hg_girl2.png",
    "event": {"lines": ["Girl: I can tell how close a Pokemon is to its Trainer. Let me see your lead Pokemon!"],
              "world": "alola_ribbons", "best_friends": True}})

# ---- Olivia's Lycanroc is Midnight Form (Ultra Moon's trainers 90 and 153: form 1), her grand trial and the Elite Four
_b19_done = set()


def _b19_midnight(o):
    if isinstance(o, dict):
        if id(o) in _b19_done:
            return
        _b19_done.add(id(o))
        if "Olivia" in str(o.get("name") or "") and isinstance(o.get("team"), list) and 745 in o["team"]:
            o["team"] = [7044 if s == 745 else s for s in o["team"]]
            mv = o.get("movesets") or {}
            if "745" in mv:
                mv["7044"] = mv.pop("745")
        for v in list(o.values()):
            _b19_midnight(v)
    elif isinstance(o, list):
        for v in o:
            _b19_midnight(v)


_b19_midnight(MAPS)

# ---- Pokemon Breeder Rada, the Battle Tree's Multi Battle partner, beside the Multi counter (the counter's pick list
# names her first: src/world/battle_tree.py RADA)
_add_person(BATTLE_TREE, *_b19_free(BATTLE_TREE, 18, 12), [
    _say("Pokemon Breeder Rada", "Rada: I'm Rada, the Tree's own Multi Battle partner. Pick me at the counter - my Barbaracle and "
         "Hawlucha are raring to go!", _look="sheet:kx_breeder_f.png", condition=["al_tree_met"])])
