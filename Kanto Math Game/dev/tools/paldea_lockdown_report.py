"""paldea_lockdown_report.py - kanto_handoff/paldea_check/paldea_lockdown.md from paldea_lockdown.py's numbers and the ground sweep
(dev/checks/out/paldea_lockdown.json, sweep_sv.jsonl).   python -X utf8 dev/tools/paldea_lockdown_report.py OUT_DIR"""
import collections
import json
import os
import sys

O = sys.argv[1]
L = json.load(open("dev/checks/out/paldea_lockdown.json", encoding="utf-8"))
S, SE = L["scenes"], L["seams"]
sw = [json.loads(line) for line in open("dev/checks/out/sweep_sv.jsonl", encoding="utf-8")]
W = {"paldea": "Mainland and Area Zero", "kitakami": "Kitakami", "terarium": "Terarium"}
PLAN = os.path.join(os.path.dirname(os.path.abspath(__file__)), "paldea_lockdown_plan.md")


def c(n, k):
    return S[n].get("counts", {}).get(k, 0)


tot, G = collections.Counter(), collections.Counter()
for n in S:
    tot.update(S[n].get("counts", {}))
for r in sw:
    for k in ("buried", "sunk", "under", "float", "far", "nofloor"):
        G[k] += r.get("n_" + k, 0)
    G["hops"] += r.get("hops", 0)
pairs = [k for k in SE if "|" in k]
cross = [k for k in SE if ">" in k]
md = ["# Paldea lockdown - ground, water, cliffs, seams (12-17, Systems 2)\n",
      "Jordan 12-17: \"lock down the height leveling, water levels, cliffs, etc. for paldea maps so we have all that data before doing\" "
      "a seamless open world. Water, cliffs and seams: `dev/tools/paldea_lockdown.py`, on the game's own standing heights from the ground "
      "sweep (`SWEEP=sv_ DUMP=1 bash dev/checks/run.sh live3d_ground`: %d places, %.1f million tiles). Pictures: `paldea_check/lockdown/` "
      "(`dev/tools/paldea_lockdown_pics.py`: ground shaded by height, water blue, shut grey, the problem tiles marked). Metres; a tile is 2 m.\n"
      % (len(sw), sum(r["tiles"] for r in sw) / 1e6),
      "**Versions:** Scarlet and Violet share every Paldea, Kitakami and Terarium scene and its water (no scene or water file differs by "
      "version; only the Surf tables do, `paldea_surf.py`). One set of numbers covers both.\n",
      "**Held by** the suite `paldea_lockdown` (37 s, no 3D card): every count per scene and per seam, measured on the scenes' stored "
      "heights, is held in `dev/checks/paldea_lockdown_locked.json`; a rise fails; each fix batch lowers it (`LOCK=1`).\n",
      "## Totals\n", "| check | what it counts | tiles |\n|---|---|---:|"]
rows = [("1 ground", "buried: a solid floor 0.6-3.4 m over your feet (%d sunk in rock tops, %d under a roof or underside)" % (G["sunk"], G["under"]), G["buried"]),
        ("1 ground", "float: the nearest floor under your feet by over 0.8 m", G["float"]),
        ("1 ground", "far: the nearest floor over your feet by over 0.8 m", G["far"]),
        ("1 ground", "nofloor: nothing drawn under you", G["nofloor"]),
        ("1 ground", "hops: two walked tiles side by side 8 m+ apart", G["hops"]),
        ("2 water", "swum where no water is drawn", tot["swim_dry"]),
        ("2 water", "swum more than 0.6 m off the water drawn", tot["swim_off"]),
        ("2 water", "walked with water drawn over your head (1.6 m+)", tot["under_water"]),
        ("2 water", "walked in water 0.3-1.6 m deep (wading: shores just under the sea line)", tot["wade"]),
        ("3 cliffs", "two walked tiles side by side 4 m+ apart: you walk off a cliff", tot["cliff_walk"]),
        ("3 cliffs", "two walked tiles 2-4 m apart: steep, walkable (Koraidon runs up them)", tot["steep"]),
        ("3 cliffs", "the export's grid walks it, ours shuts it", tot["shut_by_us"]),
        ("3 cliffs", "ours walks it, the export's grid shuts it", tot["opened_by_us"])]
md += ["| %s | %s | %d |" % r for r in rows]
md.append("| 4 seams | map pairs meeting with a step over 2 m, a ground gap over 10 cm, or water at two heights | %d of %d pairs |"
          % (sum(1 for k in pairs if SE[k]["step"] or SE[k]["gap"] or SE[k]["water"]), len(pairs)))
md.append("| 4 seams | ground open in two maps at once (layers: caves, Area Zero's rings) | %d tiles |" % sum(SE[k]["open_in_both"] for k in pairs))
md.append("| 4 seams | crossings landing 2 m+ higher or lower than you left | %d of %d |" % (sum(SE[k]["n_step"] for k in cross), sum(SE[k]["cross"] for k in cross)))
md.append("| 4 seams | crossings landing over 6 m from where you left | %d |" % sum(SE[k]["n_far"] for k in cross))
md.append("\nSea level: every mainland sea sheet at Scarlet's 27 m: %s.\n"
          % ("yes" if all(S[n].get("sea_level", True) for n in S) else "NO - " + ", ".join(n for n in S if not S[n].get("sea_level", True))))
md.append("Reading these: `buried` is mostly `sunk` - what the three rock-lift groups left on purpose (steep rock, shop tables). `float` is "
          "largest on steep hillsides' low side and swimming. `steep` is not counted wrong. `shut_by_us` / `opened_by_us` are hand changes to "
          "the export's grid (doors, people, story spots, the walls round towns), each to be confirmed, not all wrong. Area Zero's rings and "
          "Kitakami's caves share ground with the maps round them on purpose today (one map each per story stage); in one world each tile "
          "needs one owner.\n")
for wk, wn in W.items():
    md.append("## %s\n" % wn)
    md.append("| scene | walked | 1 buried | 1 float | 1 far | 1 nofloor | 1 hops | 2 dry swim | 2 off water | 2 over head | 2 wading | 3 cliff | "
              "3 steep | 3 shut / opened |\n|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|")
    for n in sorted((n for n in S if S[n].get("world") == wk), key=lambda n: -(c(n, "cliff_walk") + c(n, "under_water") + c(n, "swim_dry") + c(n, "swim_off"))):
        g = S[n].get("ground", {})
        md.append("| %s | %d | %d | %d | %d | %d | %d | %d | %d | %d | %d | %d | %d | %d / %d |"
                  % (n, S[n].get("open", 0), g.get("buried", 0), g.get("float", 0), g.get("far", 0), g.get("nofloor", 0), g.get("hops", 0),
                     c(n, "swim_dry"), c(n, "swim_off"), c(n, "under_water"), c(n, "wade"), c(n, "cliff_walk"), c(n, "steep"),
                     c(n, "shut_by_us"), c(n, "opened_by_us")))
    md.append("")
md.append("## Rooms and other walked places (ground sweep)\n")
geo_places = {S[n].get("place") for n in S}
md.append("| place | scene | walked | buried | float | far | nofloor |\n|---|---|---:|---:|---:|---:|---:|")
for r in sorted(sw, key=lambda r: -(r["n_float"] + r["n_far"] + r["n_nofloor"] + r["n_buried"])):
    if r["place"] not in geo_places and r["n_float"] + r["n_far"] + r["n_nofloor"] + r["n_buried"]:
        md.append("| %s | %s | %d | %d | %d | %d | %d |" % (r["place"], r["scene"][:-4], r["tiles"], r["n_buried"], r["n_float"], r["n_far"], r["n_nofloor"]))
md.append("\n## Seams (where two maps meet, in one world)\n")
md.append("step: walked tiles side by side across the seam over 2 m apart; gap: the two scenes' ground under one seam tile over 10 cm apart "
          "(worst, m); water: water across the seam at heights 20 cm+ apart; open in both: ground both maps walk.\n")
md.append("| maps | step | gap (worst m) | water | open in both |\n|---|---:|---|---:|---:|")
for k in sorted(pairs, key=lambda k: -(SE[k]["step"] + SE[k]["gap"] + SE[k]["water"])):
    v = SE[k]
    if v["step"] or v["gap"] or v["water"] or v["open_in_both"]:
        md.append("| %s | %d | %d (%.1f) | %d | %d |" % (k.replace("|", " / "), v["step"], v["gap"], v["worst_gap"] * 2, v["water"], v["open_in_both"]))
md.append("\nCrossings (an exit tile and the tile it lands on, placed in one world):\n")
md.append("| from > to | crossings | land 2 m+ off in height | land 6 m+ away |\n|---|---:|---:|---:|")
for k in sorted(cross, key=lambda k: -SE[k]["n_step"]):
    v = SE[k]
    if v["n_step"] or v["n_far"]:
        md.append("| %s | %d | %d | %d |" % (k.replace(">", " > "), v["cross"], v["n_step"], v["n_far"]))
md.append("\n## Pictures (the worst of each)\n")
md += ["- `lockdown/%s`" % f for f in sorted(os.listdir(os.path.join(O, "lockdown")))]
if os.path.exists(PLAN):
    md.append(open(PLAN, encoding="utf-8").read())
open(os.path.join(O, "paldea_lockdown.md"), "w", encoding="utf-8").write("\n".join(md))
print(dict(tot), dict(G))
