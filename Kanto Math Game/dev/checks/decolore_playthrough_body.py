# The Decolore Islands' scripted story playthrough (D9, 12-21): from a save of an Unova Champion back from two years ago, by the Journal's gold
# marker and real steps - the free tickets on Castelia's Prime Pier, the fake ferry, then every island in turn, the news crew, Malva under the
# comet, the Paladin Tournament and the goodbye. The runner is Unova's own (unova_playthrough_body.py, read up to its last leg), so what helps
# one helps the other; battles and minigames are counted as won through the game's own ending, quizzes are answered right.
#   bash dev/checks/run.sh -v decolore_playthrough            (the last islands, from the save before Comet Island: DPT_FROM)
#   DPT_FROM=start ... the whole voyage; DPT_FROM=decolore_m14 DPT_STOP=decolore_m20 ... one stretch, so stretches can run side by side
#   DPT_MADE=1 with it: no save needed, the story so far is set by hand and you stand where the chapter before ended (to look at one stretch while building)
# The saves (each chapter's start, by the runs themselves): kanto_handoff/playthrough_saves/decolore_playthrough.
import os
_MADE = os.environ.get("DPT_MADE") == "1"
_FROM, _STOP = os.environ.get("DPT_FROM", "decolore_m31"), os.environ.get("DPT_STOP", "none")
_src = open("dev/checks/unova_playthrough_body.py", encoding="utf-8").read()
_src = _src[:_src.index('PAST_ONLY = os.environ.get("UPT_PAST_ONLY")')]


def _swap(a, b):
    global _src
    assert _src.count(a) == 1, "the runner has changed: %s" % a[:60]
    _src = _src.replace(a, b)


_swap('OUT = os.path.join(S, "unova_playthrough")', 'OUT = os.path.join(S, "decolore_playthrough", _FROM)')
_swap('FROM = "b2_m17" ', 'FROM = "" if _FROM == "start" or _MADE else _FROM ')
_swap('STOP_AT = "b2_m25" ', 'STOP_AT = _STOP ')
if _MADE:
    _swap("    if mid is None or mid == FROM_SAVE or", "    if _MADE or mid is None or mid == FROM_SAVE or")   # (no saves from those)
_swap('"playthrough_saves", os.path.basename(OUT))', '"playthrough_saves", "decolore_playthrough")')
_swap('            if isinstance(st, _PLS):   # (a list to pick from', '            if isinstance(st, _PLS) and _dc_list(st):\n                continue\n            if isinstance(st, _PLS):   # (a list to pick from')
QUIZ = {}


def _quizzes(o):
    if isinstance(o, dict):
        if isinstance(o.get("quiz"), list):
            QUIZ.update({(q["q"], tuple(q["options"])): q["right"] for q in o["quiz"] if "right" in q})
        for v in o.values():
            _quizzes(v)
    elif isinstance(o, list):
        for v in o:
            _quizzes(v)


def _dc_list(st):
    """A quiz: its right answer. The ship's or a boat's stops: the one the Journal names (its way-point's words, else the place it's about)."""
    key = (st.title, tuple(c[0] for c in st.choices))   # (three towers ask the same question, their cables in a different order)
    if key in QUIZ:
        _say("[quiz: %s: %s]" % (st.title, st.choices[QUIZ[key]][0]))
        st.pick(QUIZ[key])
        return True
    m = mission() or {}
    m = MISSIONS.get(m.get("id"), m)
    s = next((s for s in m.get("steps") or [] if not guide._ok(story, s.get("done"))), {})
    to = str(s.get("done") or "")
    a = AREAS.get(to[8:] if to.startswith("visited_") else s.get("area") or m.get("target") or "", {})
    words = [str(s.get("label") or ""), str(a.get("route_name") or a.get("city_name") or a.get("name") or "")]
    for w in words:
        for label, v in st.choices:
            if str(label).lower() in w.lower() and str(label):
                _say("[list: %s: %s]" % (st.title, label))
                st.pick(v)
                return True
    if st.title in ("GO BACK?", "GO ABOARD?"):   # (one place to go)
        _say("[list: %s: %s]" % (st.title, st.choices[0][0]))
        st.pick(st.choices[0][1])
        return True
    LISTS.append((m.get("id"), st.title, [c[0] for c in st.choices]))
    return False


LISTS = []
exec(_src)
_TM = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
_quizzes([_TM[k] for k, a in AREAS.items() if isinstance(a, dict) and a.get("subregion") == "DECOLORE" and k in _TM])
if _FROM == "start" or _MADE:   # (Unova's own last save: only a Champion to begin with, so its places needn't be today's)
    _b = sorted(glob.glob(os.path.join(os.path.dirname(SAVES), "unova_playthrough", "w1_m14.*.json")), key=os.path.getmtime)
    _b = json.load(open(_b[-1], encoding="utf-8"))
    g.data.data = _b["data"]
    g.load_game_data()
    g.player_name, g.player_character = _b["player"]
    story = g.story_manager
    for f in ("beat_unova_champion", "past_hall_of_fame", "move_offer_unova", "visited_CASTELIA_CITY"):
        story.story_flags[f] = True
    if _MADE and _FROM != "start":
        _ms = {m: MISSIONS[m] for m in MAIN_ORDER if m.startswith("decolore_m")}
        _past = list(_ms)[:list(_ms).index(_FROM)]
        _late = json.dumps([[s_["done"] for s_ in v["steps"]] + [v.get("completed_flag")] for k, v in _ms.items() if k not in _past])
        for k in _past:
            for f in [s_["done"] for s_ in _ms[k]["steps"]] + [_ms[k].get("completed_flag")]:
                if f:
                    story.story_flags[f] = True
        for _r in range(4):   # (and the scenes seen on the way: whatever those chapters would have set by now)
            for a in [k for k, v in AREAS.items() if isinstance(v, dict) and v.get("subregion") == "DECOLORE" and k in _TM]:
                for m in [_TM[a]] + [s_["map"] for s_ in _TM[a].get("story_maps") or []]:
                    for r_ in [m] + list((m.get("rooms") or {}).values()):
                        for sc in r_.get("scenes") or []:
                            c = sc.get("condition") or []
                            c = [c] if isinstance(c, str) else c
                            on = [q for q in c if isinstance(q, str) and not q.startswith("not:")]
                            if sc.get("flag") and '"%s"' % sc["flag"] not in _late and all(story.story_flags.get(q) for q in on) and any(
                                    q.startswith("not:") and q != "not:" + sc["flag"] and story.story_flags.get(q[4:]) for q in c if isinstance(q, str)):
                                story.story_flags[sc["flag"]] = True
        story.inventory["DECOLORE_TICKET"] = 1
        put_at([s_["area"] for s_ in _ms[_past[-1]]["steps"]][-1])
    else:
        put_at("CASTELIA_CITY")
    print("== a Champion of Unova, back from two years ago, in Castelia City", flush=True)
GOAL, CHAMPION_FLAG = "dc_pa_done", "dc_pa_done"
ENDED = "crashed"
try:
    ENDED = play_through()
except Exception:
    crash("the playthrough loop itself")
shot("END")
print("==== mission by mission")
for p in PER.values():
    print(f"  {p['id']:<13} {str(p['title'])[:34]:<35} from {p['started']} | {p['steps']} steps, {p['acts']} things done, {p['wander']} not by the marker" + ("; SKIP: " + " || ".join(p["skips"]) if p["skips"] else ""))
for f in FIND:
    if f["kind"] in ("GAP", "HARNESS"):
        print(f"  {f['kind'].lower():<8} [{f['mission']}] {f['where']}: {f['what']}")
for q in LISTS:
    print("  list not known:", q)
_all_m = [m for m in MAIN_ORDER if m.startswith("decolore_m")]
_from = 0 if _FROM == "start" else _all_m.index(_FROM)
_to = _all_m.index(_STOP) if _STOP in _all_m else len(_all_m)
_miss = [m for m in _all_m[_from:_to] if m not in PER]
if _miss:
    print("FAIL chapters the Journal never showed:", _miss)
_ok = ENDED == "CHAMPION" if _STOP == "none" else ENDED.startswith("built so far")
print(("   ok  " if _ok else "FAIL ") + ("the voyage's end: the goodbye at Paladin's pier" if ENDED == "CHAMPION" else ENDED) + f" | {STATE['battles']} battles, {STATE['puzzles']} minigames, {round(time.time() - T0)} s, at {here()}")
print("##### %d failures" % (sum(f["kind"] in ("STUCK", "CRASH", "HANG") for f in FIND) + bool(_miss) + (not _ok)))
