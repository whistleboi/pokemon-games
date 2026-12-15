# Alola batch 19, the zone scripts (12-01): Ultra Moon's townsfolk say their own lines (our words), on the file's spots.
# Glue after harness_head.py:   bash dev/checks/run.sh alola_b19_scripts
# The lines: dev/builders/town_maps/alola_townsfolk.json (decoded by kanto_handoff/alola_rom_tools/smscripts.py), put on the
# maps by dev/builders/town_maps/alola_b19_scripts.py.
import json
from src.states.overworld import CityState, PlayState   # noqa: F401 (unova_lib uses them)

fails = []
said = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())
g.live3d_headless = True; g.dungeon_routes = True; g.walk_towns = True
story.starting_region = "ALOLA"

_tf = json.load(open("dev/builders/town_maps/alola_townsfolk.json", encoding="utf-8"))
_geo = json.load(open("dev/builders/town_maps/alola_geo.json", encoding="utf-8"))
_tm = json.load(open("assets/data/town_maps.json", encoding="utf-8"))


def _all_maps(m, key):
    yield key, m
    for rk, r in (m.get("rooms") or {}).items():
        if isinstance(r, dict):
            yield from _all_maps(r, key + "/" + rk)


_placed = {}   # (geo key -> {file person n: (map key, option)})
for _k, _m in _tm.items():
    for _mk, _a in _all_maps(_m, _k):
        for _o in _a.get("people") or []:
            for _c in (_o if isinstance(_o, list) else [_o]):
                if isinstance(_c, dict) and _c.get("_file_person"):
                    _placed.setdefault(_c["_file_person"][0], {})[_c["_file_person"][1]] = (_mk, _c, _a)

print("1) the decoded lines")
_people = _tf["people"]
_listed = sum(len(v) for v in _people.values())
_lines = [l for v in _people.values() for p in v.values() for l in p["lines"]]
check(_listed >= 300 and all(p["msgs"] and p["text_file"] for v in _people.values() for p in v.values()),
      f"{_listed} townsfolk decoded, each with the message ids their script shows and the zone's text file")
check(all(l.isascii() and 0 < len(l) <= 140 for l in _lines), f"{len(_lines)} lines, short and plain (our own words)")
_given = sum(len(v) for v in _placed.values())
check(_given >= 300 and _given >= 0.9 * _listed, f"lines given on the maps: {_given} of {_listed} (in {len(_placed)} places)")
_spot_ok = all(_geo[k]["people"] and any(p["n"] == n and _a["art"][p["y"]][p["x"]] == "N" for p in _geo[k]["people"])
               for k, v in _placed.items() for n, (_mk, _c, _a) in v.items())
check(_spot_ok, "each stands on the file's own spot for that person")
check(all(any(f"{_c['text']}: " in l for l in _c["event"]["lines"]) and _c["_look"].startswith("sheet:")
          for v in _placed.values() for _mk, _c, _a in v.values()), "each has a look (a walking sheet) and says their line")
# (12-10: any sheet - since 12-08 the townsfolk walk in Black 2's class sheets or Alola's own Gen 5 ones, not Kalos's kx_)

print("2) route trainers")
_moved = len(_tf["trainers"])
check(_moved == 0 and all(p["trainer"] is None for v in _people.values() for p in v.values()),
      f"trainers moved: {_moved} (the zone scripts hold no trainer battle ids: the walkthrough's spots stay)")

print("3) every walked town has its townsfolk")
_towns = ["IKI_TOWN", "HAUOLI_CITY", "HEAHEA_CITY", "PANIOLA_TOWN", "ROYAL_AVENUE", "KONIKONI_CITY", "MALIE_CITY",
          "TAPU_VILLAGE", "SEAFOLK_VILLAGE", "HANO_GRAND_RESORT", "MOUNT_HOKULANI"]
_short = [t for t in _towns if len(_placed.get(t, {})) < max(1, len(_people.get(t, {})) - 1)]
check(not _short, f"{len(_towns)} towns: their townsfolk all out ({[(t, len(_placed.get(t, {}))) for t in _towns]})")
_rooms = [k for k in _placed if not _geo[k]["outdoor"]]
check(len(_rooms) >= 60, f"and indoors: {len(_rooms)} rooms (houses, shops, Centers, the library...)")

print("4) a sample town walked: Iki Town")
_iki = _placed.get("IKI_TOWN", {})
_n = min(_iki) if _iki else None
if _n is not None:
    _mk, _c, _a = _iki[_n]
    _gp = next(p for p in _geo["IKI_TOWN"]["people"] if p["n"] == _n)
    _at = next((_gp["x"] + dx, _gp["y"] + dy) for dx, dy in ((0, 1), (0, -1), (1, 0), (-1, 0))
               if _a["art"][_gp["y"] + dy][_gp["x"] + dx] in '."s')
    st = town("IKI_TOWN", _at)
    _spot = next((k for k, o in st.people.items() for c in _opts(o) if isinstance(c, dict) and c.get("_file_person") == ["IKI_TOWN", _n]),
                 None)
    check(type(st).__name__ == "WalkTownState" and _spot is not None, f"Iki Town walked: person {_n} stands at {_spot}")
    if _spot is not None:
        said.clear(); st._talk(_spot); settle(120)
        _want = _people["IKI_TOWN"][str(_n)]["lines"][0]
        check(_want[:30] in heard(), f"talked to: '{_want[:50]}...' ({heard()[:90]})")
else:
    check(False, "Iki Town has file townsfolk to walk to")

print(f"\n##### {len(fails)} failures")
