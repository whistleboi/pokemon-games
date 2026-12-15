# Hisui's canon checker (12-02, Region Checklist "items, trainers, teams"): every trainer battle on the walked Hisui maps
# against the game's own trainer file (kanto_handoff/hisui_rom_tools/content/trainers.json, Jordan's PLA): its team -
# species and levels - must be one of the file's teams (Hisuian forms by their base species, as the file stores them),
# unless it's on OURS below with the reason the file doesn't give it. Also: every Noble's level and balm as PLA's.
#   bash dev/checks/run.sh hisui_canon
import json
import os

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


A = g.loader.area_data
P = A["STORY_PROGRESSION"]
T = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
FORMS = A.get("FORM_MAP", {})
_here = os.path.abspath(".")
TR = None
for _up in range(8):
    _p = os.path.join(_here, *([".."] * _up), "kanto_handoff", "hisui_rom_tools", "content", "trainers.json")
    if os.path.isfile(_p):
        TR = json.load(open(_p, encoding="utf-8"))
        break
check(TR is not None, "the game's trainer file is here (kanto_handoff/hisui_rom_tools/content/trainers.json)")
TR = TR or {}


def base(pid):
    f = FORMS.get(str(pid))
    return int(f["id"]) if f else int(pid)


FILE = {tuple(sorted((int(m["species"]), int(m["level"])) for m in t["team"])) for t in TR.values()}
FILE_SP = {tuple(sorted(int(m["species"]) for m in t["team"])) for t in TR.values()}
# battles the file doesn't hold as such (ours, by agreement or for want of a source - each with its reason)
OURS = {
    "Coin": "Firespit / Mirelands levels: the walkthrough gives Mirelands 23 only, Firespit and the ambushes ours",
    "Charm": "Firespit / ambush levels ours (Bulbapedia's rematch sets for the ambushes)",
    "Clover": "Firespit / ambush levels ours (Bulbapedia's rematch sets for the ambushes)",
    "Volo": "the pilot's Togepi 5 and the Mirelands' Togepi + Gible 22 from Bulbapedia's walkthrough",
    "Survey Corps Senior": "batches 1-2: Bulbapedia's walkthrough levels",
    # (hisui-2, 12-02: request battles PLA scripts outside its trainer files - the text names the Pokemon, not a team)
    "Ren": "request #35: PLA's Ursaring is a scripted battle, not in the trainer files; Lv. 25 ours (the Mirelands' rank)",
    "Lucario's trainer": "request #88: a scripted battle, not in the trainer files; Lv. 55 ours (the Icelands' rank)",
}
# (to settle, 12-02: hisui-2's request battles whose team isn't one of the file's - check each against the request's own
#  data, then fix it or move it to OURS with the reason; the check fails if one listed here already matches)
REVIEW = set()   # (settled 12-02: the wild packs - Stunky, Sudowoodo, Chatot, Paras, Glalie - are wild meetings on the map now, not
#  trainer battles; Ren and Lucario's trainer are OURS above)


def battles():
    for key, m in T.items():
        if str((P.get(key) or {}).get("region", "")).upper() != "HISUI":
            continue
        for mm in [m] + list((m.get("rooms") or {}).values()):
            for o in mm.get("people", []):
                for c in (o if isinstance(o, list) else [o]):
                    b = ((c or {}).get("event") or {}).get("battle")
                    if b and b.get("team"):
                        yield key, b


print("1) trainer teams against the game's file")
seen, bad, ours, review = 0, [], 0, set()
for key, b in battles():
    seen += 1
    team = tuple(sorted(zip((base(s) for s in b["team"]), (int(l) for l in b.get("levels") or [0] * len(b["team"])))))
    if team in FILE:
        continue
    name = str(b.get("name", ""))
    if any(name.startswith(n) for n in OURS) or name in ("Akari", "Rei"):
        ours += 1
        continue
    if name in REVIEW:
        review.add(name)
        continue
    bad.append((key, name, team, "species match, levels differ" if tuple(sorted(s for s, _ in team)) in FILE_SP else "no such team"))
print("   (to settle: %s)" % sorted(review))
check(review == REVIEW, "the to-settle list up to date (settled ones taken out: %s)" % sorted(REVIEW - review))
check(seen > 40 and not bad, f"{seen} battles: every team the file's own, or ours with a reason ({ours}); off: {bad[:8]}")

print("2) the Nobles and the legends at PLA's levels")
want = {"GRANDTREE_ARENA": (900, 18, "FOREST_BALM"), "URSAS_RING": (901, 26, "MARSH_BALM"),
        "DIAMOND_SETTLEMENT": (2047, 30, "MARSH_BALM"), "FIRESPIT_ISLAND": (2040, 36, "VOLCANO_BALM"),
        "MOONVIEW_ARENA": (2042, 46, "MOUNTAIN_BALM"), "ICEPEAK_ARENA": (2053, 56, "SNOW_BALM")}
for key, (sid, lv, balm) in want.items():
    b = (P.get(key) or {}).get("area_boss") or {}
    check(b.get("id") == sid and b.get("level") == lv and (b.get("noble") or {}).get("balm") == balm,
          f"{key}: {b.get('name')} Lv. {b.get('level')} with {(b.get('noble') or {}).get('balm')}")
_hd = json.load(open("assets/data/hisui_area_data.json", encoding="utf-8"))   # (12-03, the encyclopedia's #2-#4)
_surf = {k: v for k, v in _hd.items() if k.endswith("_SURF_PERCENTAGES")}
check(not any(x in v for v in _surf.values() for x in ("425", "426", "627", "628")),
      "no flyer (Drifloon, Drifblim, Rufflet, Braviary) met by surfing - they hover over the water")
check(not [k for k in _surf if k.startswith(("SNOWPOINT_TEMPLE", "SEASIDE_HOLLOW"))], "no surf Pokemon inside Snowpoint Temple or Seaside Hollow")
_bur = [k for k, v in _hd.items() if k.endswith("_PERCENTAGES") and not k.endswith("SURF_PERCENTAGES") and isinstance(v, dict) and "412" in v]
check(any(k.startswith("HORSESHOE") for k in _bur) and any(k.startswith("GOLDEN_LOWLANDS") for k in _bur),
      f"Burmy in the grass (PLA's tree Pokemon): Fieldlands (Plant) and Mirelands (Sandy) - request #73 ({len(_bur)} maps)")
print(f"##### {len(fails)} failures")
