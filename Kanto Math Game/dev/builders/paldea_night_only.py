"""Paldea's night-only Pokemon (12-15): Drifloon and Misdreavus come out at night only, as in Scarlet / Violet. Every area
whose table has either gets a day table without them ("day_pool_percentages", src/world/game_clock.py wild_pool_keys) for
each version; its plain table keeps them - the night's, and what the Pokedex's habitat reads. By day both are still met in
2-star Tera Raids and in outbreaks. Run after paldea_version_split.py (it writes the version tables anew). Re-run safe.
    python -I -X utf8 dev/builders/paldea_night_only.py
"""
import json
import os
import re

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "data", "paldea_area_data.json")
NIGHT_ONLY = ("425", "200")   # Drifloon, Misdreavus


def main():
    with open(DATA, encoding="utf-8", newline="") as f:
        raw = f.read()
    nl = "\r\n" if "\r\n" in raw else "\n"
    data = json.loads(raw)
    done = []
    for area, a in data["STORY_PROGRESSION"].items():
        base = isinstance(a, dict) and a.get("wild_pool_percentages")
        if not base or not area.startswith("PALDEA_"):
            continue
        sides = {"": base, **{s: t.get(base) for s, t in (a.get("version_pools") or {}).items()}}
        hit = {s: n for s, n in sides.items() if n and set(NIGHT_ONLY) & set(data.get(n) or {})}
        if not hit:
            continue
        day = {s: n.replace("_PERCENTAGES", "_DAY_PERCENTAGES") for s, n in sides.items() if n}
        for s, n in sides.items():
            if not n or (s == "" and s not in hit):   # (no side picked and neither in it: the plain table stands)
                continue
            line = '  "%s": %s' % (day[s], json.dumps({k: v for k, v in data[n].items() if k not in NIGHT_ONLY}))
            old = re.search(r'  "%s": \{[^{}]*\}' % re.escape(day[s]), raw)
            if old:
                raw = raw[:old.start()] + line + raw[old.end():]
            else:
                at = re.search(r'  "%s": \{[^{}]*\}' % re.escape(n), raw).end()
                raw = raw[:at] + "," + nl + line + raw[at:]
        at = raw.index('"%s": {' % area, raw.index('"STORY_PROGRESSION"'))
        end = raw.index(nl, at)
        line = raw[at:end]
        if a.get("day_pool_percentages") != day[""]:
            line = line.replace('"wild_pool_percentages": ', '"day_pool_percentages": "%s", "wild_pool_percentages": ' % day[""], 1)
        for s in ("SCARLET", "VIOLET"):
            pair = '"%s": "%s"' % (day[""], day.get(s))
            if s in day and pair not in line:
                want = '"%s": "%s"' % (base, sides[s])
                assert line.count(want) == 1, (area, want)
                line = line.replace(want, pair + ", " + want)
        raw = raw[:at] + line + raw[end:]
        done.append(area)
    json.loads(raw)
    with open(DATA, "w", encoding="utf-8", newline="") as f:
        f.write(raw)
    print(len(done), "areas:", ", ".join(done))


if __name__ == "__main__":
    main()
