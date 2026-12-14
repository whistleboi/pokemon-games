"""python dev/builders/unova_key_modes.py : Black 2's Challenge Mode teams (12-13, Jordan: the Key System's modes for Unova).

In Black 2's Challenge Mode the Gym Leaders, the Elite Four and Iris use their own teams from the file - one more Pokemon,
other moves and items, IVs 30 - trainers 764-781 (Cheren 764 ... Marlon 771, the Four 772-775, Iris 776; the rematch Four
777-780 and Iris 781). This writes them to assets/data/b2_challenge_teams.json, by name, each with the file's (Normal Mode)
levels: src/world/key_mode.py raises them when the battle starts, as the game does."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import unova_trainers as UT   # noqa: E402
import g5map                  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.dirname(HERE)), "assets", "data", "b2_challenge_teams.json")

if __name__ == "__main__":
    r = g5map.Zones().r
    import utrainers
    out = {}
    for tid in range(764, 782):
        t = utrainers.team(r, tid)
        e = UT.entry(r, tid)
        e["ivs"] = 30
        out.setdefault(UT._clean(t["name"]), []).append(e)
    with open(OUT, "w", encoding="utf-8", newline="\r\n") as f:
        json.dump({"_note": "Black 2's Challenge Mode teams (trainers 764-781), the file's Normal-mode levels; "
                            "dev/builders/unova_key_modes.py writes this, src/world/key_mode.py uses it",
                   "teams": out}, f, indent=1, ensure_ascii=False, sort_keys=True)
    for k, v in out.items():
        print(k, [(e["team"], e["levels"]) for e in v])
