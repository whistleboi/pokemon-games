# The Decolore Islands, D9 (12-21, found by the playthrough): nobody has two things to say at once. At each step of the Journal's story, from
# the ticket to the goodbye and the tournament played again, every person's lines are read with the flags as they'd stand: two that both show
# would open a menu with the same name twice (Nurse Joy, the Center tidied; the tournament's host).
#   bash dev/checks/run.sh decolore_voices
import json
import os
D = json.load(open("assets/data/decolore_area_data.json", encoding="utf-8"))
T = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
ms = sorted((m for m in D["JOURNAL_MISSIONS"] if m["id"].startswith("decolore_m") and m["type"] == "MAIN"), key=lambda m: 37.5 if m["id"] == "decolore_m4" else int(m["id"][10:]))   # (the tournament after m37; the Key Stone after it, 12-21)
ORDER = list(dict.fromkeys(f for m in ms for f in [s["done"] for s in m["steps"]] + [m.get("completed_flag")] if f))
ORDER += ["dc_cup", "dc_cup_1", "dc_cup_2", "dc_cup_3", "dc_cup_4"]
at = {f: i for i, f in enumerate(ORDER)}
bad, read = {}, 0


def conds(o):
    c = o.get("condition") or []
    return [c] if isinstance(c, (str, dict)) else list(c)


UNTIL = {}   # (and the step that can't be done without it: "not" that flag is over then)
SINCE = {}   # (a flag the Journal doesn't name: the first step after which something can set it)


def sets(o):
    """(flag, what must hold first) for each thing in the maps that sets one."""
    if isinstance(o, dict):
        ev = o.get("event") if isinstance(o.get("event"), dict) else {}
        for f in (o.get("flag") if "trigger" in o else None, ev.get("flag"), ev.get("win_flag"), ev.get("quiz_flag")):
            if isinstance(f, str):
                yield f, conds(o)
        if isinstance(o.get("boss"), dict) and o["boss"].get("victory_flag"):
            yield o["boss"]["victory_flag"], conds(o)
        for v in o.values():
            yield from sets(v)
    elif isinstance(o, list):
        for v in o:
            yield from sets(v)


def lists(o, where):
    """Every person, sign or thing with several lines of their own, in a map, its rooms and its later looks."""
    if isinstance(o, dict):
        for k, v in o.items():
            if k == "people" and isinstance(v, list):
                for p in v:
                    if isinstance(p, list) and all(isinstance(q, dict) for q in p):
                        yield where, p
            yield from lists(v, where + ("/" + k if k not in ("map", "rooms", "story_maps") else ""))
    elif isinstance(o, list):
        for v in o:
            yield from lists(v, where)


def shut(c, k):
    """That condition can't hold with the first k story flags set (a flag the Journal doesn't name may be either way)."""
    if isinstance(c, dict):
        return bool(c.get("any")) and all(shut(q, k) for q in c["any"])
    f = c[4:] if c.startswith("not:") else c
    if f in at:
        return (at[f] < k) == c.startswith("not:")
    return k > UNTIL.get(f, 999) if c.startswith("not:") else k < SINCE.get(f, 0)


def needs(cs):
    """Those conditions and what had to be true for them (one step back): the second kindness to Druddigon comes after the first."""
    out = list(cs)
    for c in cs:
        ways = [{q for q in w if isinstance(q, str) and not q.startswith("not:")} for f, w in ALL if f == c] if isinstance(c, str) else []
        out += list(set.intersection(*ways)) if ways else []
    return out


def against(c, other):
    """c can never hold together with the other's conditions."""
    if isinstance(c, dict):
        return bool(c.get("any")) and all(against(q, other) for q in c["any"])
    return ("not:" + c) in other or (c.startswith("not:") and c[4:] in other)


def first(cs):
    return next((k for k in range(len(ORDER) + 1) if not any(shut(c, k) for c in cs)), len(ORDER) + 1)


SET = ALL = [(f, c) for area in D["STORY_PROGRESSION"] for f, c in sets(T.get(area) or {})]
for g_ in at:
    ways = [{q for q in c if isinstance(q, str)} for f, c in SET if f == g_]
    for f in set.intersection(*ways) if ways else ():
        if not f.startswith("not:") and f not in at:
            UNTIL[f] = min(UNTIL.get(f, 999), at[g_])
SET = [(f, c) for f, c in SET if f not in at]
for _ in range(6):
    now = {}
    for f, c in SET:
        now[f] = min(now.get(f, 999), first(c))
    SINCE = now


for area in D["STORY_PROGRESSION"]:
    for where, p in lists(T.get(area) or {}, area):
        read += 1
        for i, a in enumerate(p):
            for b in p[i + 1:]:
                ca, cb = needs(conds(a)), needs(conds(b))
                if any(against(c, cb) for c in ca) or any(against(c, ca) for c in cb):
                    continue
                k = first(ca + cb)
                if k <= len(ORDER):
                    bad.setdefault((where, a["text"].strip(), b["text"].strip(), str(ca), str(cb)), ORDER[k - 1] if k else "the start")
for (w, a, b, ca, cb), k in bad.items():
    print("   FAIL %s: %s / %s both speak from %s: %s | %s" % (w, a, b, k, ca, cb))
_mus = json.load(open("assets/audio/music/unova/music.json", encoding="utf-8"))
_quiet = [a for a in D["STORY_PROGRESSION"] if not os.path.isfile("assets/audio/music/unova/%s.ogg" % _mus["areas"].get(a))]
print(("   FAIL no music of their own: %s" % _quiet) if _quiet else "   ok  every place has a track")
print("   ok  %d people with several lines, read at %d steps" % (read, len(ORDER) + 1))
print("##### %d failures" % (len(bad) + bool(_quiet)))
