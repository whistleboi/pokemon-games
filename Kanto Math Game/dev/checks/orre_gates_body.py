# Orre's story gates, both sides (R6, 11-29; kanto_handoff/ROADMAP_ORRE.md "Story gates, both sides, as a suite"). Every gate
# is read from the data as it stands - no hand list to go stale (orre_check/GATES.md's 60 were listed before the story
# rework): a map's barred tiles (towns, their rooms and the route/dungeon floors: "until", "flag"), the bike/door ways
# out of a town (travel_options / explore_options "condition") and a route's EXIT options. For each, with the game's own
# code (walk_town._bar_met / _shown, dungeon._until_met / _check_route_condition):
#   open  - every flag, badge and item it asks for given, none it forbids: the way opens
#   shut  - any one of them taken away (or a forbidden flag set): it stays shut
#   keyed - each flag it waits for is set by something in Orre (an event's flag, a battle's victory_flag, also_flags,
#           flag_values, the game's own code), so it can open at all
# Gates that wait on beaten trainers (Mt. Battle's areas) or a "world:" hook are listed, not toggled. The table of every
# gate is written to <out>/orre_gates.md (copied to kanto_handoff/orre_check/GATES.md when it changes).
# bash dev/checks/run.sh orre_gates
import json as _json
import os as _os
import re as _re
import glob as _glob
from src.states.overworld import CityState as _CS, PlayState
from src.states.overworld.walk_town import WalkTownState as _WTS
from src.dungeon import core

fails = []
g.dungeon_routes = True
g.walk_towns = True
said = []


exec(open("dev/checks/orre_lib.py", encoding="utf-8").read())   # (meet, _fight, route, step_into_zone, town, _note, frames, check, mine: shared, Checks C5)


def play(n=600):
    quiet = 0
    for _ in range(n):
        st = g.current_state
        if getattr(st, "npc_active", False):
            st.handle_events([pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(640, 600))]); quiet = 0
        elif getattr(st, "dialogue_box", None) is not None and getattr(st.dialogue_box, "visible", False):
            st.dialogue_box.advance(); quiet = 0
        else:
            quiet += 1
            if quiet > 10:
                return
        st.update(); st.draw()


SP = g.loader.area_data["STORY_PROGRESSION"]
TM = _json.load(open("assets/data/town_maps.json", encoding="utf-8"))
ORRE = sorted(k for k, v in SP.items() if isinstance(v, dict) and str(v.get("region", "")).upper() == "ORRE")

# ------------------------------------------------------------------ what sets a flag
SETS = set()


def _harvest(o):
    if isinstance(o, dict):
        for k in ("flag", "victory_flag", "set_flag", "completed_flag", "dynamic_flag"):
            if isinstance(o.get(k), str):
                SETS.add(o[k])
        for k in ("also_flags", "set_flags", "flags_set"):
            if isinstance(o.get(k), list):
                SETS.update(x for x in o[k] if isinstance(x, str))
        if isinstance(o.get("flag_values"), dict):
            SETS.update(o["flag_values"])
        for v in o.values():
            _harvest(v)
    elif isinstance(o, list):
        for v in o:
            _harvest(v)


_harvest(SP)
_harvest({a: TM[a] for a in ORRE if a in TM})
_harvest(g.loader.area_data.get("JOURNAL_MISSIONS"))
CODE = "\n".join(open(p, encoding="utf-8", errors="ignore").read() for p in _glob.glob("src/**/*.py", recursive=True))
COMPUTED = ("visited_", "has_", "got_battle_cd_", "snagged_shadow_", "beat_", "gym_progress_", "league_won_", "boxes_",
            "defeated_", "received_", "unlocked_")


def keyed(f):
    return f in SETS or f.startswith(COMPUTED) or f'"{f}"' in CODE or f"'{f}'" in CODE


# ------------------------------------------------------------------ a gate's needs
BADGE_RE = _re.compile(r"^has_([a-z_]+)_badge$")


def atoms(cond, neg=False):
    """[(kind, name, negated)] the condition needs, all of them: kind flag / badge / item / any (name: a list of atom lists) /
    other (left alone: world hooks, trainers beaten, computed tests)."""
    out = []
    if not cond:
        return out
    if isinstance(cond, (list, tuple)):
        for c in cond:
            out += atoms(c, neg)
        return out
    if isinstance(cond, dict):
        if "any" in cond:
            return [("any", [atoms(c, neg) for c in cond["any"]], neg)]
        for k in ("flag_condition", "condition", "item_condition"):
            if cond.get(k):
                if k == "flag_condition":
                    p = str(cond[k]).split()
                    out.append(("flag", p[-1], neg != (len(p) == 2 and p[0] == "not")))
                elif k == "item_condition":
                    out.append(("item", cond[k], neg))
                else:
                    out += atoms(cond[k], neg)
        for k in ("trainers_beaten", "area_cleared"):
            if cond.get(k):
                out.append(("other", f"{k}:{cond[k]}", neg))
        return out
    c = str(cond)
    if c.startswith("not:"):
        return atoms(c[4:], not neg)
    m = BADGE_RE.match(c)
    if m and m.group(1).upper() in {b for a in ORRE for b in [((SP[a].get("gym") or {}).get("leader") or {}).get("badge_reward")] if b}:
        return [("badge", m.group(1).upper(), neg)]
    if c.startswith("has_badge:"):
        return [("badge", c[10:], neg)]
    if c.startswith("has_item:"):
        return [("item", c[9:], neg)]
    if c.startswith(("world:", "has_8", "has_all", "party_has", "caught_", "can_", "badges_less")) or c in ("has_balls", "has_trainers", "no_trainers"):
        return [("other", c, neg)]
    return [("flag", c, neg)]


GATES = []   # {area, where, kind, what, cond, test(state)->bool open, part}
for a in ORRE:
    m = TM.get(a)
    if m:
        parts = [("outside", None, m)] + [("room", k, r) for k, r in (m.get("rooms") or {}).items()] + \
                [("floor", i, f) for i, f in enumerate(m.get("floors") or [])]
        for kind, key, part in parts:
            if kind == "outside" and m.get("floors"):
                continue
            for b in part.get("barred") or []:
                cond = b.get("until") or ({"flag_condition": b["flag"]} if b.get("flag") else {"item_condition": b["item"]} if b.get("item") else None)
                GATES.append({"area": a, "where": f"{kind} {key}" if key is not None else kind, "type": "floor" if m.get("floors") else "town",
                              "kind": "barred", "what": "; ".join(b.get("lines") or [])[:70], "tiles": b.get("tiles"), "bar": b, "cond": cond})
    v = SP[a]
    for key in ("travel_options", "explore_options"):
        for o in v.get(key) or []:
            if isinstance(o, dict) and o.get("condition") and o.get("target_area"):
                GATES.append({"area": a, "where": key.split("_")[0], "type": "town", "kind": "way", "what": f"to {o['target_area']}",
                              "opt": o, "cond": o["condition"]})
    for o in v.get("route_menu") or []:
        if isinstance(o, dict) and o.get("action") == "EXIT" and o.get("condition"):
            GATES.append({"area": a, "where": "exit", "type": "floor", "kind": "exit", "what": f"to {o.get('target_area') or o.get('target')}",
                          "opt": o, "cond": o["condition"]})

print(f"{len(GATES)} gates in {len(ORRE)} Orre areas")
check(len(GATES) >= 100, f"the gates are read from the data ({len(GATES)})")

# ------------------------------------------------------------------ the game's own code, one town and one route screen
story.story_flags = {"orre_opening_seen": True, "received_starter_orre": True}
story.badges = {"ORRE": []}
T = town("OUTSKIRT_STAND", "OUTSKIRT_STAND")
check(type(T).__name__ == "WalkTownState", "a walked town to read the gates with")
P = route("PYRITE_CAVE", "PYRITE_TOWN")
check(hasattr(P, "_until_met"), "a walked route to read the gates with")
BASE = dict(story.story_flags)


def is_open(gt):
    story.current_area_key = gt["area"]
    if gt["kind"] == "barred":
        if gt["type"] == "town":
            return bool(T._bar_met(gt["bar"]))
        b = gt["bar"]
        if b.get("until"):
            return bool(P._until_met(b["until"]))
        return bool(story.story_flags.get(b.get("flag"))) if b.get("flag") else bool(story.inventory.get(b.get("item"), 0))
    if gt["kind"] == "way":
        return bool(T._shown(gt["opt"]))
    return bool(P._check_route_condition(gt["cond"], False, gt["opt"]))


def give(ats, on=True):
    """Set the world so each atom holds (on) - an 'any' by its first choice."""
    for kind, name, neg in ats:
        want = on != neg
        if kind == "flag":
            if want:
                story.story_flags[name] = True
            else:
                story.story_flags.pop(name, None)
        elif kind == "badge":
            bs = story.badges.setdefault("ORRE", [])
            if want and name not in bs:
                bs.append(name)
            if not want and name in bs:
                bs.remove(name)
        elif kind == "item":
            if want:
                story.inventory[name] = max(1, story.inventory.get(name, 0))
            else:
                story.inventory.pop(name, None)
        elif kind == "any":
            give(name[0], on) if on else [give(alt, False) for alt in name]


def fresh():
    story.story_flags = dict(BASE)
    story.badges = {"ORRE": []}
    story.inventory = {"SNAG_MACHINE": 1}


rows, n_open, n_shut, n_keyed, skipped = [], 0, 0, 0, 0
for gt in GATES:
    ats = atoms(gt["cond"])
    toggles = [x for x in ats if x[0] != "other"]
    note = []
    if not toggles or len(toggles) < len(ats):
        skipped += 1
        note.append("waits on " + ", ".join(str(x[1]) for x in ats if x[0] == "other"))
    label = f"{gt['area']} {gt['where']}: {gt['kind']} {gt['what']}"
    ok_open = ok_shut = True
    if toggles:
        fresh(); give(toggles, True)
        ok_open = is_open(gt) if len(toggles) == len(ats) else True
        n_open += ok_open
        if len(toggles) == len(ats):
            check(ok_open, f"open with what it asks for: {label}")
        for i, x in enumerate(toggles):   # (each need taken away on its own: shut)
            fresh(); give(toggles, True); give([x], False)
            shut = not is_open(gt)
            ok_shut = ok_shut and shut
            check(shut, f"shut without {'not ' if x[2] else ''}{x[1]}: {label}")
        n_shut += ok_shut
    keys = [x[1] for x in toggles if x[0] == "flag" and not x[2]]
    for x in toggles:
        if x[0] == "any":
            keys += [y[1] for alt in x[1] for y in alt if y[0] == "flag" and not y[2]][:1]
    oneway = [f for f in keys if f.endswith("_never")]   # (a door shut for good from this side: a one-way door, on purpose)
    if oneway:
        note.append("one-way: never opens from this side")
    dead = [f for f in keys if not keyed(f) and f not in oneway]
    check(not dead, f"something in Orre sets {dead or keys}: {label}")
    n_keyed += not dead
    rows.append((gt["area"], gt["where"], gt["kind"], gt["what"], _json.dumps(gt["cond"])[:90],
                 "yes" if ok_open and ok_shut and not dead else "NO", "; ".join(note)))

print(f"   {n_open} open as asked, {n_shut} shut without, {n_keyed} keyed, {skipped} wait on trainers or hooks too")
with open(_os.path.join(S, "orre_gates.md"), "w", encoding="utf-8", newline="\n") as fh:
    fh.write("# Orre story gates (generated by the orre_gates suite from the data as it stands)\n\n")
    fh.write(f"{len(GATES)} gates in {len(ORRE)} areas. 'Both sides' = opens with what it asks for, stays shut with any one taken away, "
             "and every flag it waits for is set somewhere in Orre.\n\n")
    fh.write("| Area | Where | Kind | Gate | Opens with | Both sides | Note |\n|---|---|---|---|---|---|---|\n")
    for r in rows:
        fh.write("| " + " | ".join(str(c).replace("|", "/") for c in r) + " |\n")

print(f"##### {len(fails)} failures")
for f in fails:
    print("  ", f)
