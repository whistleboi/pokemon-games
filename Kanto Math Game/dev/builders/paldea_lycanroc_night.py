"""Paldea's Lycanroc by the time of day (sign-off 12-15), as Bulbapedia's saved area pages have it: the Midday Form (745) in
the morning and day, the Midnight Form (7044) at night. Each area gets a night table (its pool without the Midday Form, and
the Midnight Form in its place where the page lists it), read through "night_pool_percentages" (src/world/game_clock.py).
Fellhorn Gorge has only the Midnight Form, Wistful Fields only the Midday Form. Re-run safe.
    python -I -X utf8 dev/builders/paldea_lycanroc_night.py
"""
import json
import os
import re

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "data", "paldea_area_data.json")
MIDDAY, MIDNIGHT = "745", "7044"
AREAS = {   # area: (pool, the forms its page lists)
    "FELLHORN_GORGE": ("FELLHORN_GORGE", (MIDNIGHT,)), "WISTFUL_FIELDS": ("WISTFUL_FIELDS", (MIDDAY,)),
    "PALDEA_GLASEADO": ("PALDEA_GLASEADO", (MIDDAY, MIDNIGHT)), "PALDEA_SOUTH_SIX": ("PALDEA_SOUTH_SIX", (MIDDAY, MIDNIGHT)),
    "PALDEA_NORTH_ONE": ("PALDEA_NORTH_ONE", (MIDDAY, MIDNIGHT)),
}


def main():
    with open(DATA, encoding="utf-8", newline="") as f:
        raw = f.read()
    nl = "\r\n" if "\r\n" in raw else "\n"
    data = json.loads(raw)
    for area, (base, forms) in AREAS.items():
        for ver in ("", "_SCARLET", "_VIOLET"):
            key, night = "%s%s_PERCENTAGES" % (base, ver), "%s%s_NIGHT_PERCENTAGES" % (base, ver)
            if key not in data:
                continue
            pool = dict(data[key])
            w = max(pool.get(MIDDAY, 0), pool.get(MIDNIGHT, 0), (data.get(night) or {}).get(MIDNIGHT, 0))
            rest = {k: v for k, v in pool.items() if k not in (MIDDAY, MIDNIGHT)}
            day, dark = dict(rest), dict(rest)
            if MIDDAY in forms:
                day[MIDDAY] = w
            if MIDNIGHT in forms:
                dark[MIDNIGHT] = w
            m = re.search(r'  "%s": \{[^{}]*\}' % re.escape(key), raw)
            new = '  "%s": %s' % (key, json.dumps(day))
            if night in data:
                raw = re.sub(r'  "%s": \{[^{}]*\}' % re.escape(night), lambda _m: '  "%s": %s' % (night, json.dumps(dark)), raw)
                m = re.search(r'  "%s": \{[^{}]*\}' % re.escape(key), raw)
                raw = raw[:m.start()] + new + raw[m.end():]
            else:
                raw = raw[:m.start()] + new + "," + nl + '  "%s": %s' % (night, json.dumps(dark)) + raw[m.end():]
        a, night = data["STORY_PROGRESSION"][area], base + "_NIGHT_PERCENTAGES"
        if a.get("night_pool_percentages") != night:
            at = raw.index('"%s": {' % area, raw.index('"STORY_PROGRESSION"'))
            want = '"wild_pool_percentages": "%s_PERCENTAGES",' % base
            i = raw.index(want, at)
            raw = raw[:i] + '"night_pool_percentages": "%s", ' % night + raw[i:]
            for ver in ("SCARLET", "VIOLET"):
                if ver in (a.get("version_pools") or {}):
                    v = '"%s_PERCENTAGES": "%s_%s_PERCENTAGES"' % (base, base, ver)
                    i = raw.index(v, at)
                    raw = raw[:i] + '"%s": "%s_%s_NIGHT_PERCENTAGES", ' % (night, base, ver) + raw[i:]
    data = json.loads(raw)
    for area in AREAS:
        a = data["STORY_PROGRESSION"][area]
        print(area, a["night_pool_percentages"], a.get("version_pools"))
    with open(DATA, "w", encoding="utf-8", newline="") as f:
        f.write(raw)


if __name__ == "__main__":
    main()
