# Hisui's Journal (12-02, the hub's card; Legends: Arceus on the walked maps): the story missions in order, each
# step's way-point the one the Journal shows, and every step reachable from the one before over the ways open then
# (the maps' own exits, the gate guards', wardens' and Volo's lifts - guide.PEOPLE_LINKS). Also the book and Feats.
#   bash dev/checks/run.sh journal_hisui
from collections import deque

exec(open("dev/checks/quest_book_lib.py", encoding="utf-8").read())
g.live3d_headless = True; g.dungeon_routes = True; g.walk_towns = True   # (the walked maps, as Hisui's own suites)

hm = [m for m in g.loader.area_data["JOURNAL_MISSIONS"] if (m.get("condition") or {}).get("required_region") == "HISUI"]
main = [m for m in hm if str(m.get("type")).upper() == "MAIN"]
print("Hisui: the missions")
check(len(main) >= 30 and len(hm) - len(main) >= 50, f"Hisui has its story and side pages ({len(main)} MAIN, {len(hm) - len(main)} SIDE)")
check("HISUI" in guide.WALKED_REGIONS and "HISUI" in guide.PEOPLE_LINKS, "Hisui is on the walked marker, its lifts count as ways")
tm = json.load(open("assets/town_maps.json", encoding="utf-8"))
bad = [(m["id"], s["area"], s["at"]) for m in hm for s in m.get("steps") or []
       if s["area"] not in tm or not s.get("at") or len(s["at"]) != 2]
check(not bad, f"every step is on a walked map, at a tile ({bad[:4]})")
chs = {c["mission"] for a in book["HISUI"] for c in a["chapters"]}
check({m["id"] for m in main} <= chs, "every story mission is a Quest Book chapter")
check(any(f["id"] == "variants" for f in ft["HISUI"]), "Hisui has its Hisuian Variants Feat")


def open_path(a, b):
    if a == b:
        return [a]
    prev, q = {a: None}, deque([a])
    while q:
        cur = q.popleft()
        for n in guide.neighbours(g, cur, True):
            if n not in prev:
                prev[n] = cur
                if n == b:
                    out = [b]
                    while prev[out[-1]] is not None:
                        out.append(prev[out[-1]])
                    return out[::-1]
                q.append(n)
    return None


def set_flag(f):
    if isinstance(f, dict):
        f = (f.get("any") or [None])[0]
    if not f:
        return
    flags[f] = True
    if f.startswith("hi_rank"):
        story.badges["HISUI"] = ["STAR_%d" % i for i in range(1, int(f[7:]) + 1)]


def lift(s):
    """Where a step's person takes you, if they do (their event's "travel")."""
    for part in [tm[s["area"]]] + list((tm[s["area"]].get("rooms") or {}).values()):
        for p in part.get("people") or []:
            for c in (p if isinstance(p, list) else [p]):
                ev = (c or {}).get("event") or {} if isinstance(c, dict) else {}
                if ev.get("travel") and isinstance(s["done"], str) and s["done"] in [ev.get("flag")] + list(ev.get("also_flags") or []):
                    return ev["travel"]
    return None


# (way gaps in Hisui's own maps, sent to the Hisui session 12-02; take each out when its fix is on main)
_UP = "after the credits the Temple of Sinnoh has no way up to the stairway (Kamado's lift ends at hi_credits)"
_DOWN = "the sky temple has no way out but the credits' lift"
KNOWN = {("hisui_m26", "Volo"): _UP, ("hisui_m27", "Professor Laventon"): _DOWN, ("hisui_m27", "Arceus"): _UP,
         ("hisui_db1", "Warden Mai"): _DOWN}

print("Hisui: the story, step by step")
for k in [k for k in flags if str(k).startswith(("hi_", "beat_hisui", "received_starter_hisui", "received_pokedex_hisui"))]:
    flags.pop(k, None)
story.badges["HISUI"] = []
story.starting_region = "HISUI"
story.current_area_key = here = "PRELUDE_BEACH"
flags["male_player"] = True
stuck = []
for m in main:
    for f in ([m["condition"].get("flag")] if isinstance(m["condition"].get("flag"), str) else m["condition"].get("flag") or []):
        set_flag(f)
    story.current_area_key = here
    t = (guide.tracked_mission(g) or {}).get("id")
    if t != m["id"]:
        stuck.append((m["id"], "tracked " + str(t)))
    for s in m.get("steps") or []:
        cur = guide.current_step(g, m)
        if not cur or (cur.get("area"), cur.get("at")) != (s["area"], s["at"]):
            stuck.append((m["id"], s["label"], "shown", cur and (cur.get("area"), cur.get("at"))))
        if open_path(here, s["area"]) is None:
            stuck.append((m["id"], s["label"], "no way", here, "->", s["area"]))
        here = lift(s) or s["area"]   # (a step whose person takes you somewhere - Volo's hideout, the summit lift)
        story.current_area_key = here
        set_flag(s["done"])
    set_flag(m["completed_flag"])
open_now = [x for x in stuck if x[:2] not in KNOWN]
for x in stuck:
    print("   open " if x[:2] in KNOWN else "   stuck", x)
check(not open_now, f"the Journal leads through Hisui's story, Prelude Beach to Daybreak ({len(open_now)} stuck)")
for k, why in sorted(KNOWN.items()):
    print(f"   open  {k[0]} {k[1]}: {why}")

print(f"##### {fails} failures")
