"""Hyper Training in the regions whose sessions have closed (12-14, Jordan via the hub: Bottle Caps work only traded to a
Hyper Training master). One trainer each in the region's post-game battle lobby, Lv. 100, training once you hold the
region's title (src/world/hyper_training.py; the map person's event {"world": "hyper_training", "region": ...}).

Bulbapedia ("Hyper Training"): Let's Go put Mr. Hyper at Route 5's Day Care (Kanto) and Brilliant Diamond / Shining Pearl a
Veteran at the Battle Park (Sinnoh); FireRed, HeartGold / SoulSilver, Black 2 / White 2, the Orange Islands and Orre had
none. So each stands in its battle lobby: Sevii's Trainer Tower, the Battle Frontiers' Battle Tower lobbies, the PWT,
Pummelo Stadium and the Pyrite Colosseum.

Run by dev/builders/build_town_maps.py at its end (a rebuild keeps them); run alone to patch the built files in place:
    python dev/builders/place_hyper_trainers.py
"""
import json
import os

# (map, room or None, floor or None, near (x, y), region, the region's title flag, sheet)
PLACES = [
    ("TRAINER_TOWER", None, 0, (16, 12), "KANTO", "beat_champion", "fr_54.png"),
    ("JOHTO_BATTLE_FRONTIER", "jtower", None, (4, 14), "JOHTO", "beat_johto_champion", "hg_gsfighter.png"),
    ("SINNOH_BATTLE_FRONTIER", "stower", None, (4, 14), "SINNOH", "beat_sinnoh_champion", "pt_man3.png"),
    ("PWT", "lobby", None, (25, 15), "UNOVA", "beat_unova_champion", "b2_c32.png"),
    ("PUMMELO_ISLAND", "stadium", None, (11, 12), "ORANGE", "beat_orange_champion", "oi_42.png"),
    ("PYRITE_TOWN", "arena", None, (3, 9), "ORRE", None, "orre_trainer_ace_trainer.png"),   # (no title wait: Orre keeps
    #  its title for the post-game lot only - orre_maps; the Lv. 100 rule is the gate)
    ("HOENN_BATTLE_FRONTIER", "maison", None, (12, 6), "HOENN", "beat_hoenn_champion", "g5_hoenn_expert_m.png"),   # (Hoenn G14, 12-14:
    #  ORAS had none - the Battle Maison lobby, by the right-hand wall)
    ("WYNDON", "battle_tower", None, (31, 9), "GALAR", "beat_galar_champion", "gl_league_staff.png"),   # (Systems 2, 12-14:
    #  Shield's own place - the Battle Tower's right-hand desk, a League Staff attendant (Bulbapedia, "Hyper Training"))
]
MARK = "_hyper_training"


def _who(region):
    import sys
    sys.path.insert(0, os.getcwd())
    from src.world import hyper_training
    return hyper_training.rule(region)["who"]


def _part(maps, key, room, floor):
    m = maps[key]
    if room:
        return m["rooms"][room]
    if floor is not None and m.get("floors"):
        return m["floors"][floor]
    return m


def _opts(o):
    return o if isinstance(o, list) else [o]


def _remove_old(part):
    """A rerun: the trainer placed before goes (its N back to floor)."""
    ns = sorted((y, x) for y, r in enumerate(part["art"]) for x, c in enumerate(r) if c == "N")
    keep, gone = [], []
    for (y, x), o in zip(ns, part["people"]):
        (gone if any(isinstance(c, dict) and c.get(MARK) for c in _opts(o)) else keep).append(((y, x), o))
    for (y, x), _o in gone:
        part["art"][y] = part["art"][y][:x] + "." + part["art"][y][x + 1:]
    if gone:
        part["people"] = [o for _t, o in keep] + part["people"][len(ns):]


def _open_near(part, x, y):
    return min(((a, b) for b, r in enumerate(part["art"]) for a, c in enumerate(r) if c == "."),
               key=lambda t: (abs(t[0] - x) + abs(t[1] - y), t[1], t[0]))


def _add(part, x, y, opt):
    ns = sorted((b, a) for b, r in enumerate(part["art"]) for a, c in enumerate(r) if c == "N")
    i = sum(1 for t in ns if t < (y, x))
    part["art"][y] = part["art"][y][:x] + "N" + part["art"][y][x + 1:]
    part["people"].insert(i, opt)


def apply(maps, figures=None):
    """Place the six (in maps, and their looks in figures: dungeon_sprites.json's "figures")."""
    for key, room, floor, (x, y), region, champ, sheet in PLACES:
        if key not in maps:
            continue
        part = _part(maps, key, room, floor)
        _remove_old(part)
        who = _who(region)
        tx, ty = _open_near(part, x, y)
        train = {"text": who, "action": "EVENT", MARK: True, "event": {"world": "hyper_training", "region": region}}
        if not champ:
            _add(part, tx, ty, train)
            continue
        _add(part, tx, ty, [
            dict(train, condition=[champ]),
            {"text": who, "action": "EVENT", "condition": ["not:" + champ], MARK: True,
             "event": {"lines": [f"{who}: Hyper Training is for Champions! Take the title, then bring me a Lv. 100 Pokemon and a Bottle Cap."]}}])
    if figures is not None:
        for key, _r, _f, _n, region, _c, sheet in PLACES:
            figures[f"{key}:{_who(region)}"] = {"sheet": sheet}
    return maps


def main():
    tm = os.path.join("assets", "data", "town_maps.json")
    ds = os.path.join("assets", "data", "dungeon_sprites.json")
    with open(tm, encoding="utf-8") as f:
        maps = json.load(f)
    with open(ds, encoding="utf-8") as f:
        sprites = json.load(f)
    apply(maps, sprites["figures"])
    with open(tm, "w", encoding="utf-8", newline="\r\n") as f:   # (each file's own layout kept)
        f.write(json.dumps(maps, ensure_ascii=False, indent=1) + "\n")
    with open(ds, "w", encoding="utf-8", newline="\r\n") as f:
        f.write(json.dumps(sprites, ensure_ascii=False, indent=2))
    for key, room, floor, _n, region, _c, _s in PLACES:
        print(f"  {key}{'/' + room if room else ''}{'' if floor is None else ' floor ' + str(floor)}: {_who(region)} ({region})")


if __name__ == "__main__":
    main()
