"""Galar's Champion tournaments (12-07; the region checklist's Gym Leader and League rematches): assets/galar_cup.json for
src/world/galar_cup.py, every entrant's team from Pokemon Shield's own trainer file (kanto_handoff/galar_rom_tools/swcontent.py).

Shield's tournament trainers are its *_TN ids (Lv 56-65), and *_TN_2 the same people after the Galarian Star Tournament
(Lv 68-80), as Bulbapedia's Wyndon Stadium/Champion tournaments page splits them. Leon's and Hop's teams follow your first
partner (01/A Grookey, 02/B Scorbunny, 03/C Sobble - the starter that beats yours, Hop's the one it beats, as the story's);
Hop's legend by version (K Zamazenta on Sword, T Zacian on Shield); Milo, Bea / Allister and Gordie / Melony by version.

    python -I dev/builders/galar_cup.py        (needs the Shield cache swcontent reads)
    python -I dev/builders/galar_cup.py --pics the Challengers' battle pictures too (galar_rom_tools/swtrainerpic.py: each one's
                                               own battle model, drawn full-body at 80x80 -> assets/sprites/trainers/gc_<name>.png)
"""
import subprocess
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
GAME = os.path.normpath(os.path.join(HERE, "..", ".."))
TOOLS = os.path.normpath(os.path.join(GAME, "..", "..", "kanto_handoff", "galar_rom_tools"))
if not os.path.isdir(TOOLS):   # (a worktree: the handoff folder sits beside the main checkout)
    TOOLS = os.path.normpath(os.path.join(GAME, *[".."] * 5, "kanto_handoff", "galar_rom_tools"))
OUT = os.path.join(GAME, "assets", "galar_cup.json")
STARTERS = {"1": 810, "2": 813, "3": 816, "A": 810, "B": 813, "C": 816}

# name -> (class, sprite, [(trainer id, version or None, starter key or None)])
SPECIAL = {
    "Leon": ("PKMN_TRAINER", "leon.png", [("TRID_CHAMPION_TN0%s" % k, None, k) for k in "123"]),
    "Hop": ("PKMN_TRAINER", "hop.png", [("TRID_RIVAL_TN%s%s" % (k, v), "SWORD" if v == "K" else "SHIELD", k)
                                        for k in "ABC" for v in "KT"]),
    "Bede": ("GYM_LEADER", "bede.png", [("TRID_SENIOR_TN", None, None)]),
    "Milo": ("GYM_LEADER", "milo.png", [("TRID_GYM01L_TN", "SWORD", None), ("TRID_GYM01L_TNT", "SHIELD", None)]),
    "Nessa": ("GYM_LEADER", "nessa.png", [("TRID_GYM02L_TN", None, None)]),
    "Kabu": ("GYM_LEADER", "kabu.png", [("TRID_GYM03L_TN", None, None)]),
    "Bea": ("GYM_LEADER", "bea_fighting_allister_ghost.png", [("TRID_GYM04LA_TN", "SWORD", None)]),
    "Allister": ("GYM_LEADER", "bea_fighting_allister_ghost.png", [("TRID_GYM04LB_TN", "SHIELD", None)]),
    "Gordie": ("GYM_LEADER", "gordie_rock_melony_ice.png", [("TRID_GYM06LA_TN", "SWORD", None)]),
    "Melony": ("GYM_LEADER", "gordie_rock_melony_ice.png", [("TRID_GYM06LB_TN", "SHIELD", None)]),
    "Piers": ("PKMN_TRAINER", "piers.png", [("TRID_GYM07L_TN", None, None)]),
    "Raihan": ("GYM_LEADER", "raihan.png", [("TRID_GYM08L_TN", None, None)]),
    "Marnie": ("PKMN_TRAINER", "marnie.png", [("TRID_SISTER_TN", None, None)]),
}
# The 15 Gym Challengers (Shield's SEED_TN01-15, in order) and their battle models (trainer_type's model hash ->
# resident_chara_table: bin/archive/chara/data/tr/mdl/<model>.gfpak). Polaire is a man and Izar a woman in Shield's file.
CHALLENGERS = [("Yue", "tr0108_00_seedNormal1"), ("Polaire", "tr0110_00_seedInsect1"), ("Kent", "tr0112_00_seedSky1"),
               ("Vega", "tr0114_00_seedWater1"), ("Cher", "tr0116_00_seedRock1"), ("Deneb", "tr0118_00_seedCombat1"),
               ("Icla", "tr0120_00_seedPoison1"), ("Wei", "tr0122_00_seedGhost1"), ("Izar", "tr0124_00_seedIce1"),
               ("Dunne", "tr0126_00_seedGround1"), ("Pia", "tr0128_00_seedLeaves1"), ("Corvin", "tr0130_00_seedVolt1"),
               ("Terry", "tr0132_00_seedDragon1"), ("Theemin", "tr0134_00_seedSteel1"), ("Phoebus", "tr0136_00_seedFire1")]


def pictures():
    for name, model in CHALLENGERS:
        out = os.path.join(GAME, "assets", "sprites", "trainers", "gc_%s.png" % name.lower())
        subprocess.run([sys.executable, "-I", os.path.join(TOOLS, "swtrainerpic.py"), model, out, "80", "full"], check=True)


def move_key(name):
    return re.sub(r"[^A-Z0-9-]", "", str(name).upper().replace(" ", "-").replace("'", ""))


def main():
    sys.path.insert(0, TOOLS)
    sys.path.insert(0, os.path.join(os.path.dirname(TOOLS), "hisui_rom_tools"))
    import swcontent
    moves = json.load(open(os.path.join(GAME, "assets", "moves.json"), encoding="utf-8"))
    forms = json.load(open(os.path.join(GAME, "assets", "pokemon_area_data.json"), encoding="utf-8")).get("FORM_MAP", {})
    galarian = {}
    for sid, m in sorted(forms.items(), key=lambda kv: int(kv[0])):
        if m.get("form") == "galarian":
            galarian.setdefault(int(m["id"]), int(sid))   # (the plain Galarian form: Darmanitan's standard mode, not Zen)
    missing = set()

    def team(trid):
        out = []
        for p in swcontent.trainer(trid)["team"]:
            pid = galarian.get(p["no"], p["no"]) if p["form"] and p["no"] in galarian else p["no"]
            mv = [move_key(m) for m in p["moves"]]
            missing.update(m for m in mv if m not in moves)
            out.append({"id": pid, "level": p["level"], "moves": [m for m in mv if m in moves],
                        "item": move_key(p["item"]).replace("-", "_") if p["item"] else None,
                        "gmax": bool(p.get("gmax"))})   # (Shield marks the one its Trainer Gigantamaxes)
        return out

    trainers = []
    for name, (cls, sprite, ids) in SPECIAL.items():
        for trid, version, sk in ids:
            for late in (False, True):
                trainers.append({"name": name, "class": cls, "sprite": sprite, "special": True, "version": version,
                                 "starter": STARTERS.get(sk), "late": late, "team": team(trid + ("_2" if late else ""))})
    for i, (name, _model) in enumerate(CHALLENGERS, 1):
        for late in (False, True):
            trainers.append({"name": name, "class": "GYM_CHALLENGER", "sprite": "gc_%s.png" % name.lower(), "special": False,
                             "version": None, "starter": None, "late": late,
                             "team": team("TRID_SEED_TN%02d%s" % (i, "_2" if late else ""))})
    data = {"_about": "Galar's Champion tournaments: Pokemon Shield's own tournament teams (*_TN, *_TN_2 after the Galarian"
                      " Star Tournament); dev/builders/galar_cup.py, read by src/world/galar_cup.py.",
            "trainers": trainers}
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, indent=1)
        f.write("\n")
    print(len(trainers), "teams;", "moves not in moves.json:", sorted(missing))


if __name__ == "__main__":
    if "--pics" in sys.argv:
        pictures()
    main()
