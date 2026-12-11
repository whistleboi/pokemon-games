"""The Battle Tree's own Trainers and Pokemon sets -> assets/data/alola_tree.json (Alola batch 20, 12-10).

Reads kanto_handoff/alola_rom_tools/content/um_tree.json (smtree.py, from Jordan's Ultra Moon file: 999 sets, 210
Trainers) and writes what src/world/battle_tree.py draws from:
  "sets":     [[species id (our form ids), [4 moves], held item key]]   (index = the game's set number)
  "trainers": [{name, class, sprite, sets}]        the Tree's ordinary Trainers, weakest first (the file's order)
  "special":  {key: {name, class, sprite, sets}}   the Super courses' special Trainers (Bulbapedia: both versions')
  "lillie":   {name, class, sprite, sets}          her Multi partner sets (Ultra Sun / Ultra Moon, after Episode RR)
Left out: the Battle Legends' entries (frontier.py has their teams), and the file's Sophocles, Giovanni and Rainbow
Rocket Grunt (not on the Tree's lists in Bulbapedia).

    python dev/builders/import_alola_tree.py
"""
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC = os.environ.get("UM_TREE") or os.path.join(os.path.dirname(os.path.dirname(ROOT)), "kanto_handoff", "alola_rom_tools",
                                                  "content", "um_tree.json")
if not os.path.exists(SRC):   # (a worktree: kanto_handoff sits beside the main checkout)
    SRC = os.path.join("C:/Users/Dad/Games/Python Games/pokemon-games/kanto_handoff/alola_rom_tools/content/um_tree.json")
OUT = os.path.join(ROOT, "assets", "data", "alola_tree.json")

ALOLAN = {19: 2001, 20: 2002, 26: 2003, 27: 2004, 28: 2005, 37: 2006, 38: 2007, 50: 2008, 51: 2009, 52: 2010, 53: 2011,
          74: 2012, 75: 2013, 76: 2014, 88: 2015, 89: 2016, 103: 2017, 105: 2018}
FORMS = {(479, 1): 4003, (479, 2): 4004, (479, 3): 4005, (479, 4): 4006, (479, 5): 4007,   # Rotom (Sinnoh's FORM_MAP)
         (745, 1): 7044, (745, 2): 7007,                                                   # Lycanroc Midnight / Dusk
         (741, 1): 7041, (741, 2): 7042, (741, 3): 7043}                                   # Oricorio's styles
# The file's class number -> (our class, battle picture): the same pictures as Alola's route Trainers (smpools.POOLS).
CLASSES = {2: ("YOUNGSTER", "sm_youngster_gen7.png"), 3: ("LASS", "sm_lass_gen7.png"),
           4: ("ACE_TRAINER", "sm_acetrainerf_gen7.png"), 5: ("ACE_TRAINER", "sm_acetrainer_gen7.png"),
           6: ("PRESCHOOLER", "sm_preschoolerf.png"), 7: ("PRESCHOOLER", "sm_preschooler.png"),
           10: ("BLACK_BELT", "sm_blackbelt_gen7.png"), 11: ("SCIENTIST", "sm_scientist_gen7.png"),
           12: ("PUNK_GUY", "sm_punkguy.png"), 13: ("BACKPACKER", "sm_backpackerf.png"),
           14: ("PUNK_GIRL", "sm_skullgrunt.png"), 15: ("SIGHTSEER", "sm_backpackerf.png"),
           16: ("SIGHTSEER", "sm_backpacker.png"), 18: ("VETERAN", "sm_veteranf_gen7.png"),
           19: ("VETERAN", "sm_veteran_gen7.png"), 20: ("RISING_STAR", "sm_acetrainerf_gen7.png"),
           21: ("RISING_STAR", "sm_acetrainer_gen7.png"), 22: ("MADAME", "b2_socialite.png"),
           23: ("GENTLEMAN", "sm_gentleman_gen7.png"), 24: ("HIKER", "sm_hiker_gen7.png"),
           25: ("COLLECTOR", "sm_collector_gen7.png"), 26: ("POKEMON_BREEDER", "pt_breeder_m.png"),
           27: ("POKEMON_BREEDER", "pt_breeder_f.png"), 32: ("OFFICE_WORKER", "sm_officeworkerf.png"),
           33: ("YOUTH_ATHLETE", "triathlete_m.png"), 34: ("YOUTH_ATHLETE", "triathlete_f.png"),
           36: ("OFFICE_WORKER", "sm_gentleman_gen7.png"), 43: ("CAPTAIN", "sm_kiawe.png"), 45: ("CAPTAIN", "sm_mallow.png"),
           52: ("POLICEMAN", "sm_policeman_gen7.png"), 53: ("DANCER", "sm_dancer_gen7.png"),
           54: ("COOK", "sm_veteran_gen7.png"), 55: ("BELLHOP", "sm_gentleman_gen7.png"),
           56: ("FIREFIGHTER", "sm_janitor_gen7.png"), 57: ("JANITOR", "sm_janitor_gen7.png"),
           58: ("WORKER", "b2_worker.png"), 60: ("GOLFER", "sm_gentleman_gen7.png"), 61: ("GOLFER", "sm_backpackerf.png"),
           73: ("AETHER_FOUNDATION", "sm_scientist_gen7.png"), 74: ("AETHER_FOUNDATION", "sm_officeworkerf.png"),
           94: ("POKEMON_CENTER_LADY", "nurse.png")}
SPECIAL = {"Grimsley": "grimsley.png", "Anabel": "em_tp_82.png", "Wally": "wally.png", "Colress": "sm_colress_gen7.png",
           "Cynthia": "cynthia.png", "Plumeria": "sm_plumeria.png", "Guzma": "sm_guzma.png", "Kiawe": "sm_kiawe.png",
           "Mallow": "sm_mallow.png", "Sina": "sm_sina.png", "Dexio": "sm_dexio.png", "Kukui": "sm_kukui.png"}
SKIP = {"Red", "Blue", "Sophocles", "Giovanni", "Grunt", "Lillie"}


def key(name):
    return re.sub(r"[^A-Z0-9]+", "_", name.upper().replace("\u2019", "").replace("'", "").replace("\ufffd", "")).strip("_")


def move(name):
    return re.sub(r"[^A-Z0-9]+", "-", name.upper()).strip("-")


def species(s):
    sp, form = s["species"], s["form"]
    if form == 1 and sp in ALOLAN:
        return ALOLAN[sp]
    return FORMS.get((sp, form), sp)


def main():
    with open(SRC, encoding="utf-8") as f:
        d = json.load(f)
    sets = [[species(s), [move(m) for m in s["moves"]], key(s["item"]) if s["item"] else None] for s in d["sets"]]
    trainers, special, lillie = [], {}, None
    for t in d["trainers"]:
        name = t["name"]
        if t["class_id"] in CLASSES:
            cls, pic = CLASSES[t["class_id"]]
            label = t["class"].replace("\ufffd", "e").replace("\u00e9", "e")
            if t["class_id"] in (43, 45):   # (Kiawe and Mallow: the Super courses' special Trainers)
                special[name] = {"name": f"Captain {name}", "class": cls, "sprite": pic, "sets": t["sets"]}
                continue
            trainers.append({"name": f"{label} {name}", "class": cls, "sprite": pic, "sets": t["sets"]})
        elif name in SPECIAL:
            special[name] = {"name": f"Pokemon Trainer {name}", "class": "PKMN_TRAINER", "sprite": SPECIAL[name], "sets": t["sets"]}
        elif name == "Lillie":
            lillie = {"name": "Pokemon Trainer Lillie", "class": "PKMN_TRAINER", "sprite": "sm_lillie.png", "sets": t["sets"]}
        elif name not in SKIP:
            raise SystemExit(f"no class for Tree trainer {t}")
    out = {"sets": sets, "trainers": trainers, "special": special, "lillie": lillie}
    with open(OUT, "w", encoding="utf-8") as f:
        f.write("{\n")
        f.write('"sets": [\n' + ",\n".join(json.dumps(s, separators=(",", ":")) for s in sets) + "],\n")
        f.write('"trainers": [\n' + ",\n".join(json.dumps(t, separators=(",", ":")) for t in trainers) + "],\n")
        f.write('"special": ' + json.dumps(special, indent=0, separators=(",", ":")) + ",\n")
        f.write('"lillie": ' + json.dumps(lillie, separators=(",", ":")) + "\n}\n")
    print(len(sets), "sets,", len(trainers), "trainers,", len(special), "special ->", OUT)


if __name__ == "__main__":
    main()
