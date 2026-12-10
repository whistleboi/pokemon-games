# Galar's content against Pokemon Shield's file (12-07, Region Checklist "Canon content checker"): every standing trainer
# the file puts on a walked Galar map (team and levels; the file's doubles are our pairs, "Interviewers Gillian and Cam"),
# and every hidden item, tile by tile (ours should be the likeliest of the file's table). Shield's content is
# kanto_handoff/galar_rom_tools/out/canon/galar_shield.json ("python -I swcanon.py export"); where the file stands each
# trainer and hides each item is dev/builders/town_maps/galar_geo.json. Item balls hold what their scripts give (not in
# the placement): not compared. Places the file has but our maps name differently (the DLC's seas, built on their own)
# are listed, not compared. Agreed differences: swcanon_decisions.json beside the exporter.
#   bash dev/checks/run.sh galar_canon
import json, re, ast, unicodedata

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


def _handoff():
    """kanto_handoff sits beside the game's folders: found by walking up from here (the main folder or a worktree)."""
    d = os.getcwd()
    for _ in range(8):
        cand = os.path.join(d, "kanto_handoff")
        if os.path.isdir(cand):
            return cand
        d = os.path.dirname(d)
    return os.path.join(os.getcwd(), "..", "..", "kanto_handoff")


_tools = os.path.join(_handoff(), "galar_rom_tools")
_canon = os.path.join(_tools, "out", "canon", "galar_shield.json")
check(os.path.isfile(_canon), f"Shield's content is in the handoff folder" + ("" if os.path.isfile(_canon) else
      f" - not found: {_canon} (make it with python -I swcanon.py export)"))
SH = json.load(open(_canon, encoding="utf-8")) if os.path.isfile(_canon) else {"trainers": {}, "items": {}}
_dp = os.path.join(_tools, "swcanon_decisions.json")
AGREED = json.load(open(_dp, encoding="utf-8")) if os.path.isfile(_dp) else {}
GEO = json.load(open("dev/builders/town_maps/galar_geo.json", encoding="utf-8"))
T = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
P = g.loader.area_data["STORY_PROGRESSION"]
SD = json.load(open("assets/data/species_data.json", encoding="utf-8"))
BASE = {int(k): int(v["form_of"]) for k, v in SD.items() if k.isdigit() and isinstance(v, dict) and v.get("form_of")}
_src = open("dev/builders/town_maps/galar.py", encoding="utf-8").read()
KEYS = ast.literal_eval(re.search(r"\nKEYS = (\{.*?\})", _src, re.S).group(1))   # (geo place -> our map key)
KEYS.update({"ISLE_OF_ARMOR_SOUTH": "ISLE_OF_ARMOR", "CROWN_TUNDRA_NORTH": "CROWN_TUNDRA"})   # (galar.py's MAPS: the DLC's)
# Known differences from Shield, waiting on Galar's decision (12-07): printed as a report, not failed; a new one fails.
# Drop each as it is fixed (or agreed in swcanon_decisions.json). Hidden items: map -> (wrong item, missing) counts.
KNOWN_TRAINERS = {}   # (12-07: Samuel's Gossifleur fixed)
KNOWN_HIDDEN = {}     # (12-07: every map's hidden items from Shield's own, galar.py _canon_hidden)
REPORT = []
AGREED_N = [0]   # (differences agreed on purpose: swcanon_decisions.json)


def differs(known, m):
    """A difference from Shield: a known one goes in the report; a new one fails."""
    if known:
        REPORT.append(m)
    else:
        check(False, m + " (new: not in KNOWN_TRAINERS / KNOWN_HIDDEN)")


ALIAS = {"PRETTY_FEATHER": "PRETTY_WING", "LARGE_LEEK": "STICK"}   # (Gen 8's names -> ours)

print("1) Shield's content the checker reads")
_tr = SH.get("trainers") or {}
check(len(_tr) >= 400 and len(SH.get("items") or {}) >= 1500, f"Shield's trainers ({len(_tr)}) and item names ({len(SH.get('items') or {})})")


def _name(s):
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().upper()
    s = re.sub(r"[^A-Z0-9]+", "_", s).strip("_")
    return ALIAS.get(s, s)


def _plain(x):
    n = int(str(x).split("-")[0])
    return BASE.get(n, n)


OURS = []   # (map key, {"name", "team", "levels"}): area data's trainer pools and the walked maps' battle events
_gal = [k for k, v in P.items() if isinstance(v, dict) and str(v.get("region", "")).upper() == "GALAR"]


def _walk(o, where):
    if isinstance(o, dict):
        if isinstance(o.get("name"), str) and isinstance(o.get("team"), list):
            OURS.append((where, o))
        for v in o.values():
            _walk(v, where)
    elif isinstance(o, list):
        for v in o:
            _walk(v, where)


for _k in _gal:
    _walk(P[_k], _k)
    _walk(T.get(_k, {}), _k)


def _team(o):
    lv = o.get("levels") or [None] * len(o["team"])
    return sorted((_plain(x), l) for x, l in zip(o["team"], lv))


print("2) every standing trainer the file puts on a walked map: team and levels")
_n = {"ok": 0}
for place, e in GEO.items():
    key = KEYS.get(place, place)
    for t in e.get("trainers", []):
        trid = t["trainer"]
        s = _tr.get(trid)
        if not s:
            continue
        if trid in AGREED.get("trainers", {}):
            AGREED_N[0] += 1
            continue
        full = f'{s["class"]} {s["name"]}'.replace("é", "e")
        want = sorted((m["no"], m["level"]) for m in s["team"])
        exact = [(w, o) for w, o in OURS if o["name"].replace("é", "e") == full]
        if any(_team(o) == want for _w, o in exact):
            _n["ok"] += 1
            continue
        pair = [(w, o) for w, o in OURS if " and " in o["name"] and s["name"] in o["name"].replace(" and ", " ").split()]
        pair.sort(key=lambda wo: wo[0] != key)   # (the pair on the same map first)
        if pair:
            w, o = pair[0]
            names = o["name"].replace(" and ", " ").split()
            mates = [_tr[x["trainer"]] for x in e["trainers"] if x["trainer"] in _tr and _tr[x["trainer"]]["name"] in names]
            both = sorted((m["no"], m["level"]) for p in mates for m in p["team"])
            if any(_team(o2) == both for w2, o2 in pair):
                _n["ok"] += 1
                continue
            differs(trid in KNOWN_TRAINERS, f"{key}: {full} ({trid}), a double as our \"{o['name']}\": the file's pair {both}, ours {[_team(o2) for w2, o2 in pair]}")
            continue
        if exact:
            differs(trid in KNOWN_TRAINERS, f"{key}: {full} ({trid}): the file's {want}, ours {[_team(o) for _w, o in exact]} (on {[w for w, _o in exact]})")
        else:
            differs(trid in KNOWN_TRAINERS, f"{key}: {full} ({trid}) is not on our maps (the file's {want})")
check(_n["ok"] >= 91, f"{_n['ok']} of the file's standing trainers on walked maps match ours (all 91 at 12-07)")

print("3) every hidden item on a walked map, tile by tile")
_hid = AGREED.get("hidden", {})
_ok, _off = 0, []
for place, e in GEO.items():
    hid = [i for i in e.get("items", []) if i.get("hidden")]
    key = KEYS.get(place, place)
    if not hid:
        continue
    if key not in T:
        _off.append(f"{place} ({len(hid)})")
        continue
    ours = T[key].get("hidden") or {}
    used = set()   # (our spots already matched: two of the file's on one tile sit side by side on ours)
    wrong, missing = [], []
    for i in hid:
        tab = i["items"]
        best = max(tab, key=lambda r: r[1])[0] if tab and isinstance(tab[0], list) else tab[0]
        want = _name(SH["items"].get(best, best))
        xy = f'{i["x"]},{i["y"]}'
        got = ours.get(xy)
        if f"{key} {xy}" in _hid or want in (AGREED.get("hidden_items") or {}):
            AGREED_N[0] += 1
            continue
        near = [f"{i['x'] + dx},{i['y'] + dy}" for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1))]
        hit = next((n for n in near if n not in used and str(ours.get(n, "")).upper().rstrip("S") == want.rstrip("S")), None)
        if hit:
            used.add(hit)
            _ok += 1
        elif got is None:
            missing.append(f"{xy} {want}")
        else:
            wrong.append(f"{xy} {want} (ours {got})")
    kw, km = KNOWN_HIDDEN.get(key, (0, 0))
    if wrong:
        differs(len(wrong) <= kw, f"{key}: {len(wrong)} hidden item(s) not the file's: {wrong}")
    if missing:
        differs(len(missing) <= km, f"{key}: {len(missing)} of the file's hidden items not on our map: {missing}")
check(_ok >= 853, f"{_ok} of the file's hidden items on walked maps match ours, tile by tile (853 at 12-07: every one on the maps compared)")
print(f"   (not compared, our maps name them differently: {', '.join(_off)})")

print("4) differences from Shield, sorted")
for m in REPORT:
    print("   LEFT " + m)
print(f"   ..  galar_canon: {AGREED_N[0]} agreed differences, {len(REPORT)} known leftovers (waiting on Galar's decision), "
      f"{len(fails)} unsorted")

for f_ in fails:
    print("  -", f_)
print(f"##### {len(fails)} failures")
