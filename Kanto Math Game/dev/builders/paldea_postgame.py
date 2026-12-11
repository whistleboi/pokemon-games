"""Paldea's post-game teams (Batch 11, paldea-2 12-09): assets/data/paldea_postgame.json for src/world/paldea_ace.py (the Academy
Ace Tournament) and the Gym Inspections' rematch events (src/world/story_events.py "paldea_insp_*"), every team from
Pokemon Scarlet's own trainer table (kanto_handoff/paldea_rom_tools/postgame_dump.py -> cache/postgame_teams.json).

Bulbapedia ("Academy Ace Tournament"): the first tournament is Arven, Jacq, Dendra, then Geeta; afterwards rounds 1-3 are
drawn from Arven, Penny, Jacq, Dendra, Saguaro, Salvatore, Tyme, Miriam and Raifort, the final from Nemona, Geeta, Hassel
and Clavell. Nemona's and Clavell's teams follow your first partner (the table's _hono / _kusa / _mizu: you chose Fuecoco /
Sprigatito / Quaxly). The table has no Tera types: each ace Terastallizes into its Bulbapedia type (TERA below; the
teachers' into their aces' first type - SKIPPED_TO_VERIFY).

    python -I dev/builders/paldea_postgame.py        (run postgame_dump.py first)
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
GAME = os.path.normpath(os.path.join(HERE, "..", ".."))
TOOLS = os.path.normpath(os.path.join(GAME, "..", "..", "kanto_handoff", "paldea_rom_tools"))
if not os.path.isdir(TOOLS):   # (a worktree: the handoff folder sits beside the main checkout)
    TOOLS = os.path.normpath(os.path.join(GAME, *[".."] * 5, "kanto_handoff", "paldea_rom_tools"))
OUT = os.path.join(GAME, "assets", "data", "paldea_postgame.json")
STARTER = {"hono": "909", "kusa": "906", "mizu": "912"}
# key -> (name, class, sprite, trainer ids (a starter suffix: one per first partner), the ace's Tera type (a starter: by it))
ACE = {
    "arven": ("Arven", "PKMN_TRAINER", "arven.png", "pepper_schoolwars", "DARK"),
    "penny": ("Penny", "PKMN_TRAINER", "penny.png", "botan_schoolwars", "FAIRY"),
    "jacq": ("Jacq", "TEACHER", "jacq.png", "zinia_02", "NORMAL"),
    "dendra": ("Dendra", "TEACHER", "dendra.png", "kihada_02", "FIGHTING"),
    "saguaro": ("Saguaro", "TEACHER", "saguaro.png", "sawaro_01", "PSYCHIC"),
    "salvatore": ("Salvatore", "TEACHER", "salvatore.png", "seizi_01", "ELECTRIC"),
    "tyme": ("Tyme", "TEACHER", "tyme.png", "taimu_01", "ROCK"),
    "miriam": ("Miriam", "TEACHER", "miriam.png", "mimoza_01", "POISON"),
    "raifort": ("Raifort", "TEACHER", "raifort.png", "rehoru_01", "GHOST"),
    "nemona": ("Champion Nemona", "CHAMPION", "nemona.png", "rival_schoolwars_%s", {"hono": "GRASS", "kusa": "WATER", "mizu": "FIRE"}),
    "geeta": ("Top Champion Geeta", "CHAMPION", "geeta.png", "chairperson_02", "ROCK"),
    "hassel": ("Hassel", "ELITE_FOUR", "hassel.png", "e4_dragon_02", "DRAGON"),
    "clavell": ("Director Clavell", "DIRECTOR", "clavell.png", "clavel_02_%s", {"hono": "WATER", "kusa": "FIRE", "mizu": "GRASS"}),
}
FIRST = ["arven", "jacq", "dendra", "geeta"]
EARLY = ["arven", "penny", "jacq", "dendra", "saguaro", "salvatore", "tyme", "miriam", "raifort"]
FINAL = ["nemona", "geeta", "hassel", "clavell"]
# the Gym Inspections (gym_<type>_leader_02): leader -> (type key in the table, Tera type, sprite)
GYMS = {"katy": ("mushi", "BUG", "katy.png"), "brassius": ("kusa", "GRASS", "brassius.png"),
        "iono": ("denki", "ELECTRIC", "iono.png"), "kofu": ("mizu", "WATER", "kofu.png"),
        "larry": ("normal", "NORMAL", "larry.png"), "ryme": ("ghost", "GHOST", "ryme.png"),
        "tulip": ("esper", "PSYCHIC", "tulip.png"), "grusha": ("koori", "ICE", "grusha.png")}


# (national, the table's form) -> our own form id: Dendra's Paldean Tauros (Combat / Blaze / Aqua), Tyme's Midnight Lycanroc (as
# Olivia's, alola_title_data). The table's other forms (Low Key Toxtricity, female Oinkologne, Sawsbuck, Three-Segment Dudunsparce) have no id of
# their own here - they keep the species'. (12-09: the encyclopedia found the forms lost)
sys.path.insert(0, TOOLS)
from form_ids import FORM_IDS  # noqa: E402  (F3b 12-10: every form our game has - Tauros, Lycanroc, regional forms...)


def _team(t, tera):
    return {"team": [FORM_IDS.get((p["national"], p.get("form", 0)), p["national"]) for p in t["team"]], "levels": [p["level"] for p in t["team"]],
            "tera": [None] * (len(t["team"]) - 1) + [tera]}


def main():
    src = json.load(open(os.path.join(TOOLS, "cache", "postgame_teams.json"), encoding="utf-8"))
    out = {"_note": "Paldea's post-game teams from Scarlet's trainer table (dev/builders/paldea_postgame.py); read by "
                    "src/world/paldea_ace.py and the Gym Inspection events.",
           "first": FIRST, "early": EARLY, "final": FINAL, "trainers": {}, "gyms": {}}
    for k, (name, cls, sprite, tid, tera) in ACE.items():
        e = {"name": name, "class": cls, "sprite": sprite}
        if "%s" in tid:
            e["by_starter"] = {STARTER[s]: _team(src[tid % s], tera[s]) for s in STARTER}
            e.update(e["by_starter"]["906"])
        else:
            e.update(_team(src[tid], tera))
        out["trainers"][k] = e
    for k, (ty, tera, sprite) in GYMS.items():
        out["gyms"][k] = dict(_team(src["gym_%s_leader_02" % ty], tera), name=src["gym_%s_leader_02" % ty]["name"],
                              sprite=sprite)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
        f.write("\n")
    print("wrote", OUT, len(out["trainers"]), "entrants,", len(out["gyms"]), "Gym rematches")


if __name__ == "__main__":
    main()
