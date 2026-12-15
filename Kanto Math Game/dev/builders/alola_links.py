"""Alola's walked places: the Journal's links match their maps (12-01, the Alola playthrough's first finding).

The Journal plans its way between areas from each area's menu links (travel_options, route_menu EXITs), kept where the
area's walked map has that way out too (guide.neighbours). Alola's menus are the menu era's: Route 1's had no way down to
Hau'oli Outskirts, so the marker sent you home round by Route 3, Route 2 and Hau'oli City. This adds, to each walked Alola
place, a menu link for every area its map (and its rooms) leads to that the menus don't already name: a travel option on
a town, an EXIT on the rest. Only what's missing is added (rerun after a batch adds ways); the map's own bars still say
when a way is open.
    python dev/builders/alola_links.py
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
GAME = os.path.normpath(os.path.join(HERE, "..", ".."))
AREA = os.path.join(GAME, "assets", "data", "alola_area_data.json")
MAPS = os.path.join(GAME, "assets", "data", "town_maps.json")


def ways(m):
    out = set()

    def take(part):
        for t in (part.get("exits") or {}).values():
            if isinstance(t, str) and not t.startswith(("OUT:", "ROOM:")):
                out.add(t)
        for r in (part.get("rooms") or {}).values():
            if isinstance(r, dict):
                take(r)
    take(m)
    return out


def named(area):
    got = {o.get("target_area") for o in area.get("travel_options") or []}
    got |= {o.get("target_area") for o in (area.get("explore_options") or []) + (area.get("route_menu") or [])}
    return {g for g in got if g}


def main():
    s = open(AREA, encoding="utf-8").read()
    sp = json.loads(s)["STORY_PROGRESSION"]
    tm = json.load(open(MAPS, encoding="utf-8"))
    added = []
    for key, area in sp.items():
        if area.get("region") != "ALOLA" or key not in tm:
            continue
        miss = sorted(t for t in ways(tm[key]) - named(area) - {key} if t in sp)
        if not miss:
            continue
        i = s.index('    "%s": {' % key)
        j = s.index("{", i)
        depth, k = 0, j
        for k in range(j, len(s)):
            depth += {"{": 1, "}": -1}.get(s[k], 0)
            if depth == 0:
                break
        block = s[j:k + 1]
        town = area.get("area_type") == "town"
        field = '"travel_options": [' if town else '"route_menu": ['
        items = [json.dumps({"text": sp[t].get("route_name", t), "target_area": t}) if town else
                 json.dumps({"text": sp[t].get("route_name", t), "action": "EXIT", "target_area": t, "condition": "can_exit",
                             "color": "RED"}) for t in miss]
        if field in block:
            block = block.replace(field, field + ", ".join(items) + ", ", 1)
        else:
            block = "{" + field.split(":")[0] + ": [" + ", ".join(items) + "], " + block[1:]
        s = s[:j] + block + s[k + 1:]
        added += [(key, t) for t in miss]
    json.loads(s)
    open(AREA, "w", encoding="utf-8", newline="").write(s)
    for a, t in added:
        print("  %s -> %s" % (a, t))
    print("%d links added" % len(added))


if __name__ == "__main__":
    main()
