"""Alola's wild Pokemon from the games' own tables (11-30, the pilot; ROADMAP_ALOLA checklist step 4 "Wild").

Reads the four files' exported tables (kanto_handoff/alola_rom_tools/content/<um|us|moon|sun>.json, smcontent.py
"json": every field set's EA pack, day and night tables of 10 slots with their rates) and writes each walked place's
pools into assets/alola_area_data.json, one line per pool (the file's own layout is kept):
    <KEY>_DAY_PERCENTAGES / <KEY>_NIGHT_PERCENTAGES   (routes: the area's day_ / night_pool_percentages)
    <KEY>_PERCENTAGES                                 (day + night together: a route's wild_pool_percentages, or a
                                                       town's grass_pool_percentages - towns have no day / night)
Each place names its field set and EA parts (PLACES). Ultra Sun and Ultra Moon are added slot by slot (rate x version), so both
sides' species are in one table - the engine has no per-version wild tables yet (Jordan 11-30
chose per side, questions/ALOLA.md 1: main card clean-main-alola-version-wild). Form 1 is the Alolan form (our id from
species_data.json's form_of).

    python dev/builders/alola_wild.py
"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
GAME = os.path.normpath(os.path.join(HERE, "..", ".."))
CONTENT = None
for _up in range(8):
    _d = os.path.join(GAME, *([".."] * _up), "kanto_handoff", "alola_rom_tools", "content")
    if os.path.isdir(_d):
        CONTENT = os.path.normpath(_d)
        break
VERSIONS = ("um", "us")   # (Sun / Moon number their EA parts differently: their places are added as their batches need them)
# key -> (field set, [EA parts]); parts read off the file and Bulbapedia's USUM walkthrough part 2 (11-30)
PLACES = {
    "ALOLA_ROUTE_1": (0, [1]),          # (the fields nearest Iki Town and the western path: Caterpie, Yungoos / Alolan Rattata, Buneary)
    "HAUOLI_OUTSKIRTS": (0, [0, 13]),   # (the fields east of your house and the one overlooking the bay)
}


def _ids():
    sd = json.load(open(os.path.join(GAME, "assets", "species_data.json"), encoding="utf-8"))
    out = {}
    for k, v in sorted(sd.items(), key=lambda kv: int(kv[0]) if kv[0].isdigit() else 0, reverse=True):
        if k.isdigit() and int(k) >= 2000 and isinstance(v, dict) and v.get("form_of"):
            out[int(v["form_of"])] = int(k)   # (the lowest id of a species' forms wins: 2001 Alolan Rattata, not a later form)
    return out


def pools():
    alolan = _ids()
    out = {}
    for key, (fset, parts) in PLACES.items():
        acc = {"day": {}, "night": {}}
        for ver in VERSIONS:
            path = os.path.join(CONTENT, ver + ".json")
            if not os.path.exists(path):
                continue
            wild = json.load(open(path, encoding="utf-8"))["wild"].get(str(fset)) or []
            for item in wild:
                if item["part"] not in parts:
                    continue
                for half in ("day", "night"):
                    t = item.get(half) or {}
                    for slot, rate in zip((t.get("rows") or {}).get("normal") or [], t.get("rates") or []):
                        if not slot or not rate:
                            continue
                        pid = alolan.get(slot["species"], slot["species"]) if slot["form"] == 1 else slot["species"]
                        acc[half][pid] = acc[half].get(pid, 0) + rate
        res = {}
        for half in ("day", "night"):
            tot = sum(acc[half].values()) or 1
            res[half] = {str(k): max(1, round(100 * v / tot)) for k, v in sorted(acc[half].items(), key=lambda kv: -kv[1])}
        both = {}
        for half in ("day", "night"):
            for k, v in res[half].items():
                both[k] = both.get(k, 0) + v
        tot = sum(both.values()) or 1
        res["all"] = {k: max(1, round(100 * v / tot)) for k, v in sorted(both.items(), key=lambda kv: -kv[1])}
        out[key] = res
    return out


def write(p):
    path = os.path.join(GAME, "assets", "alola_area_data.json")
    s = open(path, encoding="utf-8", newline="").read()
    nl = "\r\n" if "\r\n" in s else "\n"
    for key, res in p.items():
        for suffix, pool in (("_DAY_PERCENTAGES", res["day"]), ("_NIGHT_PERCENTAGES", res["night"]), ("_PERCENTAGES", res["all"])):
            name = key + suffix
            line = '  "%s": %s,' % (name, json.dumps(pool))
            pat = re.compile(r'^  "%s": \{[^\n]*\},?\r?$' % re.escape(name), re.M)
            if pat.search(s):
                s = pat.sub(line.replace("\\", "\\\\"), s, count=1)
            else:   # (a new pool: in front of the first pool line)
                at = re.search(r'^  "[A-Z0-9_]+_PERCENTAGES": \{', s, re.M).start()
                s = s[:at] + line + nl + s[at:]
    json.loads(s)
    open(path, "w", encoding="utf-8", newline="").write(s)


if __name__ == "__main__":
    p = pools()
    write(p)
    for k, v in p.items():
        print(k, "day", v["day"], "night", v["night"])
