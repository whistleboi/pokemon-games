# A scripted story playthrough of Kanto (SWEEP_RULES.md Part 3, items 5, 6, 11): a NEW Kanto game, played on the walked
# maps from your bedroom in Pallet Town to the Champion, the way a child would: read the Journal's MAIN mission, walk to
# its gold marker, talk / go in / fight what's there, again. It only reports: it fixes nothing.
#   bash dev/checks/run.sh kanto_playthrough        (glued after harness_head.py; about 2 minutes; -v for every line)
# It FAILS on purpose: each FAIL line is a finding. Write-up: kanto_handoff/kanto_check/PLAYTHROUGH.md.
# Screenshots (one per mission change, each stuck point) and result.json: dev/checks/out/kanto_playthrough/.
#
# How it plays, in this order (each line is also a limit on what the run proves):
# 1. THE MARKER. The game's own (the map screen's _guide_spot). The script walks to it with real steps (state.step) over
#    tiles the game says are open (a breadth-first search with the game's own tests: ledges, Surf, spin tiles, currents,
#    warp pads), through trainers (their battle) and boulders (Strength's puzzle), and walks into / onto it.
#    A marker on a way out it can't walk straight to: through the gatehouse or cave in between (still "marker").
# 2. THE JOURNAL'S WORDS, when the marker is missing or did nothing new: the place the mission names (its target, the
#    town it must reach, its Gym's town). The script walks toward it over the maps' own ways out, trying each passage of a
#    cave once and backing out of dead ends ("words"). Written down as a Journal gap.
# 3. WANDERING there: what the Journal's words name first (the Gym, the Poke Mart), then people, doors, stairs, nearest
#    first ("wander"). Vermilion Gym's trash cans are searched one by one ("puzzle").
# 4. STUCK: nothing left, or 36 things tried with nothing in the story moving. Written down with a screenshot, then the
#    smallest SKIP: put the player at the mission's place; then beside its own step; as a last resort its own flag /
#    badge / item set by hand (the whole mission skipped). No story flag is ever set before the stuck point is recorded.
# - Battles are counted as won through the game's own end of battle (player_won + exit_battle, as kanto_maps_body does):
#   badges, HMs, flags and rewards are handed out by game code. Gym minigames, slide puzzles and quiz puzzles are counted
#   as solved the same way (their own "done" call). Wild Pokemon are taken off the map: nothing is caught.
# - Shops, the PC, the Day Care, the Game Corner's machines and tutors' lists are not used (a list: BACK).
# - A yes / no question is answered yes. A hover menu: the gold option, else each in turn.
# - If the game never comes back to the player (9000 frames) that is a HANG: recorded, then the screen is closed by the
#   script so the run can go on. One known cause, game.transitioning left True by a League battle, is cleared from then on.
# Env: KPT_TIME (seconds before it stops and reports, default 1230), KPT_WANDER (tries before stuck, default 36).
import glob, json, time, traceback, collections
from collections import deque
from src.states.overworld import PlayState, CityState, AreaTransitionState
from src.states.overworld.walk_town import WalkTownState as _WTS
from src.states.overworld.dungeon import DungeonState
from src.states.menus import StarterSelectionState as _SSS
from src.states.battle import TrainerIntroState, TrainerBattleState
from src.states.slide_puzzle import SlidePuzzleState as _SPS
from src.states.gym_puzzles import GymPuzzleState as _GPS
from src.minigames.base import Minigame as _MG
from src.states.systems.pick_list import PickListState as _PLS
from src.states.overworld.gym_lobby import GymLobbyState as _GLS
from src.dungeon import core, art as _art
from src.world import guide

T0 = time.time()
TIME_LIMIT = float(os.environ.get("KPT_TIME", "1230"))   # (run.sh stops a suite at 1500 s: the report must be out before)
OUT = os.path.join(S, "kanto_playthrough")
os.makedirs(OUT, exist_ok=True)
for _f in os.listdir(OUT):
    if _f.endswith(".png") or _f.endswith(".json"):
        os.remove(os.path.join(OUT, _f))
DIRS = ((0, -1), (1, 0), (0, 1), (-1, 0))
BORING = {"SHOP", "DAYCARE", "PRIZES", "BIKESHOP", "CENTER", "GAME_CORNER", "FISH", "HEADBUTT", "CATCH", "BATTLE"}
XBUDGET = int(os.environ.get("KPT_WANDER", "36"))   # (things tried by wandering, with nothing in the story moving, before it counts as stuck)
VERBOSE = os.environ.get("KPT_QUIET") is None

# ---------------------------------------------------------------- a new game, Kanto (not the harness's Hoenn test save)
g.dungeon_routes = True; g.walk_towns = True
g.start_new_game(); g.player_name, g.player_character = "ASH", "red"
story = g.story_manager
_rs = RegionSelectionState(g); _rs.selected_idx = _rs.regions.index("KANTO"); _rs.confirm_selection()
g.current_state.input_name = "GARY"; g.current_state.confirm_selection(); g.current_state.on_confirm()
AREAS = g.loader.area_data["STORY_PROGRESSION"]
MISSIONS = {m["id"]: m for m in g.loader.area_data.get("JOURNAL_MISSIONS", [])}

said = []         # every line the game showed, in order
ROWS = []         # one per thing done
FIND = []         # stuck points, gaps, crashes, harness notes
PER = collections.OrderedDict()   # mission id -> its row of the table
STATE = {"steps": 0, "battles": 0, "frames": 0, "shots": 0, "last_map": None, "forced": 0, "crashes": 0, "mission": None,
         "puzzles": 0, "seen_states": collections.Counter()}

# ---------------------------------------------------------------- save points: where the run starts, where it stops (11-23)
# (Jordan 11-23, from Sinnoh's run: a batch's check plays from a little before the batch and stops where the maps aren't
#  built yet; older places don't change while a new batch is built, so an earlier clean run's save stands in for them.
#  Sinnoh's: 23 minutes down to about 2.5.)
#  - Every MAIN mission's start is saved (the game's own save data, where you stand included) to SAVES/<mission>.json,
#    marked "clean" when nothing got stuck, crashed or hung before it in that run.
#  - FROM (PT_FROM to change it for one run): the run loads that clean save and plays on. No clean save there yet: it
#    starts from the beginning as before, making the saves on the way.
#  - STOP_AT (PT_STOP; "none" for no stop): the first MAIN mission not built yet. Reaching it, or any MAIN mission after it
#    in the Journal's list, ends the run as passed: "built so far".
#  - PT_FULL=1: the whole story from the start with no stop (the long run, for closing a batch or merging to main).
#  Each region sets its two ends here (its generator: make_jplaythrough / make_oplaythrough / make_splaythrough) and moves
#  them when a batch closes. Empty: from the start, to the end, as before.
FROM = ""
STOP_AT = ""
def _shared_saves():
    """(Checks 11-29, Jordan) one save folder for every session and checkout: kanto_handoff/playthrough_saves/<suite>
    (outside git), found above the game folder; PT_SAVES names another; no kanto_handoff: this checkout's scratch folder.
    Each save's file name carries its fingerprint, so two branches' saves sit side by side."""
    if os.environ.get("PT_SAVES"):
        return os.environ["PT_SAVES"]
    d = os.path.abspath(os.getcwd())
    for _ in range(8):
        if os.path.isdir(os.path.join(d, "kanto_handoff")):
            return os.path.join(d, "kanto_handoff", "playthrough_saves", os.path.basename(OUT))
        d = os.path.dirname(d)
    return OUT + "_saves"


SAVES = _shared_saves()
PT_FULL = os.environ.get("PT_FULL") == "1"
PT_FROM = "" if PT_FULL else os.environ.get("PT_FROM", FROM)
_pt_stop = "none" if PT_FULL else os.environ.get("PT_STOP", STOP_AT)
MAIN_ORDER = [m["id"] for m in g.loader.area_data.get("JOURNAL_MISSIONS", []) if str(m.get("type")).upper() == "MAIN"]
STOP_FROM = MAIN_ORDER.index(_pt_stop) if _pt_stop in MAIN_ORDER else None
# PT_PATCH=AREA[,AREA...] (run.sh patch:<region>:<AREA,...>, Checks 11-29, Jordan: "only check the batch and the
# areas next to it, to show the travel"): the run starts from the last save made before the run first went into one
# of those areas and stops two story steps after its first visit (or after the first mission aimed at one), so it
# walks in, through, and on out to the next place - never past the region's own STOP_AT (not built yet). The saves record where they had been ("areas"), from a full run.
PT_PATCH = [a.strip().upper() for a in os.environ.get("PT_PATCH", "").split(",") if a.strip()]
if PT_PATCH and not PT_FULL:
    _seen_at = {}
    for _p in glob.glob(os.path.join(SAVES, "*.json")):
        try:
            _m = os.path.basename(_p).split(".")[0]
            if _m in MAIN_ORDER and _m not in _seen_at:
                _seen_at[_m] = set(json.load(open(_p, encoding="utf-8")).get("areas") or ())
        except (OSError, ValueError):
            pass
    _idx = [i for i, m in enumerate(MAIN_ORDER) if m in _seen_at]
    _first = [min((i for i in _idx if a in _seen_at[MAIN_ORDER[i]]), default=None) for a in PT_PATCH]
    _aimed = [i for i, m in enumerate(MAIN_ORDER) for mm in g.loader.area_data.get("JOURNAL_MISSIONS", [])
              if mm.get("id") == m and str(mm.get("target") or "").upper() in PT_PATCH]
    if not _idx or (all(f is None for f in _first) and not _aimed):
        print(f"== PATCH {','.join(PT_PATCH)}: no save says when the run first went there (a full run makes them:"
              " PT_FULL=1) - the region's own FROM / STOP_AT are used", flush=True)
    else:
        _lo = min([f for f in _first if f is not None] + _aimed)   # (the save that first has it: the area came in the step before)
        _before = [i for i in _idx if i < _lo]
        PT_FROM = MAIN_ORDER[_before[-1]] if _before else ""
        _a1 = [min(i for i in _aimed if i >= _lo)] if any(i >= _lo for i in _aimed) else []   # (a later mission back to it is not this patch)
        _hi = max([f for f in _first if f is not None] + [a + 1 for a in _a1]) + 1
        if _hi < len(MAIN_ORDER) and (STOP_FROM is None or _hi < STOP_FROM):
            STOP_FROM = _hi
        print(f"== PATCH {','.join(PT_PATCH)}: from {PT_FROM or 'the start'} to "
              f"{MAIN_ORDER[STOP_FROM] if STOP_FROM is not None else 'the end'}", flush=True)
FROM_SAVE = None
try:
    import subprocess as _sp
    _COMMIT = _sp.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, timeout=20).stdout.strip()
except Exception:
    _COMMIT = "?"


def _fp_for(areas, mid):
    """What a save at mission mid depends on, as one short hash (Jordan 11-23: a save made before the region's story, maps
    or the shared story code changed is stale - trainers are kept by their place in an area's list, gates and flags move).
    Checks 11-29 (Jordan): only what the run had met by then - the areas it had been to (the save's "areas"), their walked
    maps (town_maps.json), the MAIN missions up to mid and the other missions aimed at those areas (or at none) - plus
    src/world/story.py and src/world/guide.py. A patch to a later place leaves the saves before it good."""
    import hashlib
    reg = str(story.starting_region or "KANTO").upper()
    mine = {reg, "SEVII"} if reg == "KANTO" else {reg}
    keys = sorted(set(areas or ()))
    try:
        _tmf = json.load(open(os.path.join("assets", "town_maps.json"), encoding="utf-8"))
        _tmf = _tmf.get("maps", _tmf)
    except (OSError, ValueError):
        _tmf = {}
    upto = set(MAIN_ORDER[:MAIN_ORDER.index(mid) + 1]) if mid in MAIN_ORDER else set(MAIN_ORDER)
    ms = [m for m in g.loader.area_data.get("JOURNAL_MISSIONS", [])
          if str(m.get("region") or (m.get("condition") or {}).get("required_region") or (m.get("condition") or {}).get("start_region") or "KANTO").upper() in mine
          and (m.get("id") in upto if str(m.get("type")).upper() == "MAIN" else (not m.get("target") or m.get("target") in keys))]
    h = hashlib.sha1()
    h.update(json.dumps([[k, AREAS.get(k), _tmf.get(k)] for k in keys], sort_keys=True, default=str).encode())
    h.update(json.dumps(ms, sort_keys=True, default=str).encode())
    for _src in ("src/world/story.py", "src/world/guide.py"):
        try:
            h.update(open(_src, "rb").read())
        except OSError:
            pass
    return h.hexdigest()[:12]


def _areas_now():
    """The areas this game has been to (the "been here" flags) and the one it stands in."""
    return sorted({k[len("visited_"):] for k, v in story.story_flags.items() if v and k.startswith("visited_")}
                  | {str(story.current_area_key or "")} - {""})


def _load_save(mid):
    """The save at mission mid: the newest clean one that still matches today's game, else the newest of any."""
    found = []
    for _p in glob.glob(os.path.join(SAVES, mid + ".*json")):
        try:
            found.append(json.load(open(_p, encoding="utf-8")))
        except (OSError, ValueError):
            pass
    found.sort(key=lambda s: str(s.get("when")), reverse=True)
    for s in found:
        if s.get("clean") and s.get("fp") == _fp_for(s.get("areas"), mid):
            return s
    return found[0] if found else None


if PT_FROM:
    _sv = _load_save(PT_FROM)
    if _sv and _sv.get("clean") and _sv.get("fp") != _fp_for(_sv.get("areas"), PT_FROM):   # (made before this region's story, maps or the story code changed)
        print(f"== STALE SAVE {PT_FROM} (saved {_sv.get('when')} at commit {_sv.get('commit')}): the region or the story code changed since"
              " - the run starts at the beginning and makes fresh saves", flush=True)
        _sv = dict(_sv, clean=False, stale=True)
    if _sv and _sv.get("clean"):
        g.data.data = _sv["data"]
        g.load_game_data()
        g.player_name, g.player_character = _sv["player"]
        story = g.story_manager
        FROM_SAVE = PT_FROM
        print(f"== FROM SAVE {PT_FROM} (saved {_sv.get('when')} at commit {_sv.get('commit')}): the run plays on from there", flush=True)
    elif not (_sv or {}).get("stale"):
        print(f"== no clean save at {PT_FROM} yet ({'not clean' if _sv else 'none'}): the run starts at the beginning and makes the saves", flush=True)
print(f"== STOP: {'none (the whole story)' if STOP_FROM is None else MAIN_ORDER[STOP_FROM] + ' (not built yet) and every MAIN mission after it'}", flush=True)


def _save_point(mid):
    """The game's own save data at this mission's start, for later runs to start from."""
    if mid is None or mid == FROM_SAVE or mid not in MAIN_ORDER:
        return
    try:
        g.update_save_data()
        clean = not any(f["kind"] in ("STUCK", "CRASH", "HANG") for f in FIND)
        os.makedirs(SAVES, exist_ok=True)
        _ar = _areas_now()
        _fp = _fp_for(_ar, mid)
        _p = os.path.join(SAVES, f"{mid}.{_fp}.json")
        with open(_p + ".tmp%d" % os.getpid(), "w", encoding="utf-8") as fh:   # (written whole, then put in place: another run may read it)
            json.dump({"data": g.data.data, "player": [g.player_name, g.player_character], "clean": clean, "when": time.strftime("%Y-%m-%d %H:%M"),
                       "commit": _COMMIT, "fp": _fp, "areas": _ar, "from": FROM_SAVE, "at": here()}, fh, default=str)
        os.replace(_p + ".tmp%d" % os.getpid(), _p)
        for _old in sorted(glob.glob(os.path.join(SAVES, mid + ".*.json")), key=os.path.getmtime)[:-4]:   # (the newest 4 a mission kept)
            try:
                os.remove(_old)
            except OSError:
                pass
    except Exception as e:
        print(f"   (no save point at {mid}: {type(e).__name__}: {e})", flush=True)


def _not_built(mid):
    return STOP_FROM is not None and mid in MAIN_ORDER and MAIN_ORDER.index(mid) >= STOP_FROM


def _before_save(mid):
    """A mission an earlier run played, before the save this run started from."""
    return bool(FROM_SAVE) and mid in MAIN_ORDER and FROM_SAVE in MAIN_ORDER and MAIN_ORDER.index(mid) < MAIN_ORDER.index(FROM_SAVE)


def out(s):
    if VERBOSE:
        print(s, flush=True)


def _say(line):
    line = str(line)
    if line and (not said or said[-1] != line):
        said.append(line)


def _note(st):
    box = getattr(st, "npc_dialogue", None) if getattr(st, "npc_active", False) else getattr(st, "dialogue_box", None)
    if box is not None and getattr(box, "visible", True):
        for line in getattr(box, "text_lines", []) or []:
            _say(line)


def is_town(st):
    return isinstance(st, _WTS)


def is_dun(st):
    return isinstance(st, DungeonState)


def is_map(st):
    return is_town(st) or is_dun(st)


def pos(st):
    return tuple(st.player) if is_town(st) else tuple(st.run.player)


def loc():
    """Where you are: (area, room or floor)."""
    st = g.current_state
    if is_town(st):
        return (st.area_key, "room:" + st.room if st.room else "outside")
    if is_dun(st):
        return (st.area_key, "floor:%d" % st.run.index)
    return (story.current_area_key, type(st).__name__)


def here():
    st = g.current_state
    L = loc()
    return f"{L[0]} {L[1]} {pos(st) if is_map(st) else ''}".strip()


def world():
    """What the story knows: flags (not the "been here" ones), what's in the Bag, badges, trainers beaten."""
    flags = frozenset(k for k, v in story.story_flags.items() if v and not k.startswith(("visited_", "gate_used_", "zone_", "ferry_from_")))
    return (flags, frozenset(k for k, v in story.inventory.items() if v), tuple(story.badges.get("KANTO", [])),
            sum(len(v) for v in story.defeated_trainers.values()), len(story.player_team))


def snap():
    return ({k for k, v in story.story_flags.items() if v}, dict((k, v) for k, v in story.inventory.items() if v),
            list(story.badges.get("KANTO", [])), [p.id for p in story.player_team])


def gained(a, b):
    bits = []
    fl = sorted(b[0] - a[0])
    if fl:
        bits.append("flags +" + ", ".join(fl))
    it = sorted(k if b[1][k] - a[1].get(k, 0) == 1 else f"{k} x{b[1][k] - a[1].get(k, 0)}" for k in b[1] if b[1][k] > a[1].get(k, 0))
    if it:
        bits.append("items +" + ", ".join(it))
    lost = sorted(k for k in a[1] if k not in b[1])
    if lost:
        bits.append("items -" + ", ".join(lost))
    bd = [x for x in b[2] if x not in a[2]]
    if bd:
        bits.append("BADGE +" + ", ".join(bd))
    if b[3] != a[3]:
        bits.append(f"party {a[3]} -> {b[3]}")
    return "; ".join(bits)


def shot(name):
    STATE["shots"] += 1
    fn = "%03d_%s.png" % (STATE["shots"], "".join(c if c.isalnum() or c in "-_" else "_" for c in name)[:60])
    try:
        g.current_state.draw()
        pygame.image.save(pygame.display.get_surface(), os.path.join(OUT, fn))
    except Exception as e:
        return f"(no screenshot: {type(e).__name__}: {e})"
    return fn


def mission():
    """The Journal's MAIN mission (the one it shows, and the one the marker follows)."""
    try:
        ms = [m for m in story.get_active_missions() if str(m.get("type")).upper() == "MAIN"]
    except Exception:
        crash("reading the Journal")
        return None
    return ms[0] if ms else None


def crash(doing):
    tb = traceback.format_exc()
    STATE["crashes"] += 1
    last = [x for x in tb.strip().splitlines() if x.strip()][-1]
    sig = (doing.split(" (")[0], last)
    if any(f["kind"] == "CRASH" and f.get("sig") == sig for f in FIND):
        return
    fn = shot("crash")
    FIND.append({"kind": "CRASH", "sig": sig, "mission": STATE["mission"], "where": here(), "what": f"{doing}: {last}",
                 "trace": tb, "shot": fn})
    print(f"FAIL CRASH while {doing} at {here()} (mission {STATE['mission']}): {last}", flush=True)
    print(tb.replace("Traceback", "Trace"), flush=True)


# ---------------------------------------------------------------- running the game till it waits for the player
def _click(st):
    st.handle_events([pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(640, 600))])


def _win(b):
    STATE["battles"] += 1
    name = getattr(b, "trainer_name", None) or getattr(b, "trainer_class", "?")
    _say(f"[battle won: {name}]")
    b.player_won = True
    b.exit_battle()
    if STATE.get("latch"):   # (the League's latch, once found: cleared after every battle so the run can go on; see the HANG it caused)
        g.transitioning = False


def _back_out(st, why):
    """A screen the script can't work (a shop, a puzzle of its own): back to the map it came from. A harness limit."""
    STATE["forced"] += 1
    name = type(st).__name__
    if not any(f["kind"] == "HARNESS" and f["what"].startswith(name) for f in FIND):
        FIND.append({"kind": "HARNESS", "mission": STATE["mission"], "where": here(), "what": f"{name}: {why}; the script went back to the map", "shot": shot("screen_" + name)})
    m = STATE["last_map"]
    if m is None:
        m = CityState(g)
    if is_dun(m):
        m.is_resuming = True
    g.change_state(m)


def _pick_hover(st):
    """Several things to do with someone (or at a door): the gold one (what the Journal needs), else each in turn."""
    btns = list(st.hover_buttons)
    if not btns:
        st.clear_hover_menu()
        return
    gold = [b for b in btns if str(b.text).startswith("> ")]
    key = (STATE["mission"], loc(), pos(st), tuple(str(b.text) for b in btns))   # (per mission: a later mission's gold button comes first again; Oak's National Dex, 11-17)
    n = HOVER.get(key, 0)
    HOVER[key] = n + 1
    b = gold[0] if gold and n == 0 else btns[n % len(btns)]
    _say(f"[chose: {b.text}]")
    st.clear_hover_menu()
    b.callback()


HOVER = {}


def settle(limit=9000):
    """Run the game, tapping through what's said and winning what's fought, till it waits for you on a map."""
    calm = odd = 0
    for i in range(limit):
        st = g.current_state
        STATE["frames"] += 1
        try:
            if isinstance(st, TrainerIntroState) and isinstance(getattr(st, "next_state", None), TrainerBattleState):
                b = st.next_state
                g.change_state(b)
                _win(b)
                continue
            if isinstance(st, TrainerBattleState):
                _win(st)
                continue
            if type(st).__name__ in ("HallOfFameState", "IntroSpeechState"):   # (11-19: the Hall of Fame / the opening talk - tap on, as a player does)
                if not STATE.get("hof_seen") and type(st).__name__ == "HallOfFameState":
                    STATE["hof_seen"] = True
                    _say("[Hall of Fame: the team shown, Mom's call]")
                st.handle_events([pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(640, 600))])
                st.update(); st.draw()
                continue
            if isinstance(st, _SPS):
                STATE["puzzles"] += 1
                _say("[slide puzzle solved]")
                st._finish(True)
                continue
            if isinstance(st, _MG):   # (a Gym's game before its Leader: counted as won, as the battles are)
                STATE["puzzles"] += 1
                _say(f"[minigame won: {type(st).__name__}]")
                st.on_done(True)
                continue
            if isinstance(st, _GPS) and not st.finished:
                STATE["puzzles"] += 1
                _say(f"[puzzle solved: {st.kind}]")
                st._finish(True)
            if isinstance(st, _GLS):   # (the old Gym lobby screen: CHALLENGE, or EXIT GYM once it's cleared)
                STATE["seen_states"]["GymLobbyState"] += 1
                if st.is_cleared or STATE["seen_states"]["GymLobbyState"] > 40 or not st.next_opponent and not getattr(st, "challenge", None):
                    _say("[Gym lobby screen: EXIT GYM]")
                    st.exit_gym()
                else:
                    _say("[Gym lobby screen: CHALLENGE]")
                    st.challenge_gym()
                    if g.current_state is st:
                        st.exit_gym()
                continue
            _lp = getattr(getattr(st, "back", None), "_lift_plan", None)
            if isinstance(st, _PLS) and st.title == "WHICH FLOOR?" and _lp in [v for _l, v in st.choices]:   # (a lift's panel: the floor the marker
                _say(f"[lift: {st.title}: {next(l for l, v in st.choices if v == _lp)}]")                    #  says, 'Lift to <floor>'; 11-23)
                st.back._lift_plan = None
                st.pick(_lp)
                continue
            if isinstance(st, _PLS):   # (a list to pick from: a tutor's "who should learn it?": BACK, no thanks)
                _say(f"[list: {st.title}: BACK]")
                st.pick(None)
                continue
            if isinstance(st, _SSS):
                st.load_starters()
                st.selected_idx = [p.id for p in st.starters].index(7) if 7 in [p.id for p in st.starters] else 0
                st.complete_selection()
                _say("[starter chosen: Squirtle]")
                if st.dialogue_box.callback:
                    st.dialogue_box.callback()
                continue
            if is_town(st):
                STATE["last_map"] = st
                if st.toast_timer > 0 and st.toast:
                    _say("(" + st.toast + ")")
                if st.npc_active and getattr(st, "choice_active", False):   # (a yes / no question: yes)
                    _note(st)
                    _say("[yes]")
                    st.yes_btn.callback()
                    calm = 0
                elif st.npc_active:
                    _note(st); _click(st); calm = 0
                elif st.hover_menu_active:
                    _pick_hover(st); calm = 0
                elif st.anim > 0 or getattr(st, "_scene_lock", False):
                    calm = 0
                else:
                    calm += 1
            elif is_dun(st):
                STATE["last_map"] = st
                if hasattr(st, "run"):
                    f = st.run.floor
                    if any(m.kind == "wild" for m in f.movers) and st.mode == "MAP":
                        f.movers = [m for m in f.movers if m.kind != "wild"]   # (no wild Pokemon: the story only)
                if getattr(st, "toast_timer", 0) > 0 and st.toast:
                    _say("(" + st.toast + ")")
                if st.mode == "CHOICE":   # (a wild Pokemon after all: leave it)
                    m = st.encounter
                    st.encounter = None
                    st.mode = "MAP"
                    if m is not None:
                        st.run.remove(m)
                    calm = 0
                elif st.dialogue_box.visible:
                    _note(st)
                    yes = getattr(st, "btn_yes", None)
                    if yes is not None and getattr(yes, "visible", False) and yes.callback and st.mode != "CATCH":
                        _say("[yes]")
                        yes.callback()
                    else:
                        st.dialogue_box.advance()
                    calm = 0
                elif st.mode != "MAP" or getattr(st, "_walker", None) or st.anim > 0 or st.sliding or getattr(st, "_scene_lock", False):
                    calm = 0
                    odd += 1 if st.mode not in ("MAP", "SPOTTED", "APPROACH") else 0
                    if odd > 600:
                        _back_out(st, f"the map stayed in mode {st.mode}")
                        st.mode = "MAP"
                        odd = 0
                else:
                    calm += 1
            else:
                name = type(st).__name__
                STATE["seen_states"][name] += 1
                box = getattr(st, "dialogue_box", None)
                if box is not None and getattr(box, "visible", False):
                    _note(st)
                    box.advance()
                odd += 1
                if odd > (2500 if isinstance(st, AreaTransitionState) else 500):
                    _back_out(st, "nothing the script does moves it on")
                    odd = 0
                    continue
            st = g.current_state
            st.update()
            if i % 6 == 0:
                st.draw()
        except Exception:
            crash(f"running {type(st).__name__}")
            if not is_map(g.current_state) or STATE["crashes"] > 60:
                _back_out(g.current_state, "it crashed")
            calm = 0
            odd += 50
            if odd > 600:
                return g.current_state
        if calm >= 2:
            return g.current_state
    st = g.current_state
    what = f"the game never came back to the player ({type(st).__name__}" + (f", talking: {said[-1][:80]!r}" if getattr(st, "npc_active", False) and said else "")         + (", a scene still running" if getattr(st, "_scene_lock", False) else "") + f"; {limit} frames)"
    if not any(f["kind"] == "HANG" and f["where"] == here() for f in FIND):
        FIND.append({"kind": "HANG", "mission": STATE["mission"], "where": here(), "what": what, "shot": shot("hang"), "said": said[-6:]})
        print(f"FAIL HANG at {here()}: {what}", flush=True)
    if getattr(g, "transitioning", False):   # (game.transitioning, set by a Gym or League battle's start and cleared only by the
        g.transitioning = False               #  lobby screen / a minigame / a puzzle starting: the next Leader's "Let's battle" does nothing)
        for f in FIND:
            if f["kind"] == "HANG" and f["where"] == here():
                f["latch"] = True
                f["what"] += " | game.transitioning was still True from the battle before (the script cleared it to go on)"
        print(f"  .... game.transitioning was still True at {here()}: cleared by the script (a skip)", flush=True)
        STATE["latch"] = True
        MEM["retry_here"] = True
    try:   # (so the run can go on: close what was open)
        if is_town(st):
            st._scene_lock = False
            if st.npc_active:
                st.choice_active = False
                st.end_npc_interaction()
        elif is_dun(st):
            st._scene_lock = False
            st.dialogue_box.visible = False
            st.mode = "MAP"
            st._walker = None
    except Exception:
        crash("closing a screen that hung")
    return st


# ---------------------------------------------------------------- where a step takes you (the game's own tests)
def t_step(st, p, d, through=False):
    """A town map: the tile a step from p ends on, and whether it leaves the map there (a way out, a pad into a room)."""
    to = (p[0] + d[0], p[1] + d[1])
    if not (0 <= to[0] < st.w and 0 <= to[1] < st.h):
        return None
    grid = getattr(st, "grid", None)
    if grid and _art.LEDGES.get(grid[to[1]][to[0]]) == d:
        over = (to[0] + d[0], to[1] + d[1])
        if st._open(over) and over not in st.doors and over not in st.signs:
            to = over
    if grid and grid[to[1]][to[0]] in "207":
        return None
    if not st._open(to):
        return None
    pits = getattr(st, "pits", None)
    if pits and grid and grid[to[1]][to[0]] in pits.get("chars", "m"):
        return None
    if to in st.exits:
        return to, True
    links = getattr(st, "links", None) or {}
    if to in links:
        if to in (getattr(st, "room_links", None) or {}):
            return to, True
        return tuple(links[to]), False
    if grid and grid[to[1]][to[0]] in "3456":
        way = {"3": (-1, 0), "4": (1, 0), "5": (0, -1), "6": (0, 1)}
        dd, cur = way[grid[to[1]][to[0]]], to
        for _ in range(st.w * st.h):
            nxt = (cur[0] + dd[0], cur[1] + dd[1])
            if not st._open(nxt) or nxt in st.doors or nxt in st.signs:
                break
            cur = nxt
            if grid[cur[1]][cur[0]] in way:
                dd = way[grid[cur[1]][cur[0]]]
            elif cur in st.stops or cur in st.exits or cur in links:
                break
        return cur, cur in st.exits
    return to, False


def d_step(st, p, d, through=False):
    """A route or cave floor: the same. through: a trainer or a boulder (with Strength) counts as a way through (you
    walk into it: the battle, the push)."""
    f = st.run.floor
    to = (p[0] + d[0], p[1] + d[1])
    dec = str(f.decor.get(to, ""))
    if dec == "ledge:%d,%d" % d:
        over = (to[0] + d[0], to[1] + d[1])
        if not (f.walkable(*over) and f.mover_at(*over) is None):
            return None
        to = over
    elif not f.walkable(*to):
        if through and dec.startswith(("boulder:", "crate:")) and (dec.startswith("crate:") or story.inventory.get("HM_STRENGTH", 0) > 0):
            return to, False
        return None
    m = f.mover_at(*to)
    if m is not None and not (through and m.kind == "trainer"):
        return None
    if f.tile(*to) == core.SURF and f.tile(*p) != core.SURF and not st._can_surf():
        return None
    if to in f.exits:
        return to, True
    cur, dd, stops = to, d, st._stop_tiles()
    for _ in range(400):
        way = f.current.get(cur) or (dd if cur in f.ice else None)
        if not way or cur in stops:
            break
        nxt = (cur[0] + way[0], cur[1] + way[1])
        if not f.walkable(*nxt) or f.mover_at(*nxt) is not None:
            break
        cur, dd = nxt, way
        if cur in f.exits:
            return cur, True
    return cur, False


def flood(st, through=False, blocked=()):
    """{tile: (the tile before, the step)} for every tile you can get to on this map as it stands now."""
    fn = t_step if is_town(st) else d_step
    start = pos(st)
    prev, q = {start: None}, deque([start])
    while q:
        p = q.popleft()
        for d in DIRS:
            if (p, d) in blocked:
                continue
            r = fn(st, p, d, through)
            if r is None:
                continue
            t, end = r
            if t not in prev:
                prev[t] = (p, d)
                if not end:
                    q.append(t)
    return prev


# ---------------------------------------------------------------- parts of a place, learned as the run walks (11-23)
# A place can be split into parts that join only through other places (Orange: Route 56's south half reaches its north
# half, and Route 67, only across Fairchild Island; Route 72's north bay opens only on Pummelo). The planner below works
# area by area, so it can't tell those halves apart. A part = the tiles you can reach from where you stand (flood), named
# by its first tile; every move that takes you from one part to another is written down (PART_EDGE), so later the run
# can go round the way it already knows (part_way): used only where the area-by-area planner has no way on.
PART_EDGE = collections.defaultdict(dict)   # part -> {tile you went to: the part it took you to}
PART_TRIED = collections.Counter()           # (part, tile): times part_way sent the run that way (2 at most: a trainer or a
                                             #  story bar can split a part differently from the time it was walked)


def part_of(st):
    """(area, room / floor, first tile) of the part of this map you stand in, or None off a map."""
    if not is_map(st):
        return None
    try:
        reach = flood(st)
    except Exception:
        return None
    L = loc()
    tiles = [t for t in reach if isinstance(t, tuple) and len(t) == 2 and all(isinstance(v, int) for v in t)]
    return (L[0], L[1], min(tiles)) if tiles else None


def part_way(st, area):
    """The tile to head for, here, on a way the run has walked before from this part to `area` (None if none known)."""
    p0 = part_of(st)
    if p0 is None:
        return None
    prev, q = {p0: None}, deque([p0])
    while q:
        p = q.popleft()
        if p[0] == area and p != p0:
            while prev[p] is not None and prev[p][0] != p0:
                p = prev[p][0]
            if prev[p] is None:
                return None
            PART_TRIED[(p0, prev[p][1])] += 1
            return prev[p][1]
        for tile, nxt in PART_EDGE.get(p, {}).items():
            if nxt not in prev and (p != p0 or PART_TRIED[(p0, tile)] < 2):
                prev[nxt] = (p, tile)
                q.append(nxt)
    return None


def _counter(st, t):
    if is_town(st):
        return bool(getattr(st, "room", None)) and 0 <= t[1] < st.h and 0 <= t[0] < st.w and st.grid[t[1]][t[0]] == "m"
    return st.run._art_char(*t) == "m"


def stands(st, goal):
    """Where to stand to walk into goal (someone, a door, a sign): beside it, or across a counter from it."""
    out_ = []
    for d in DIRS:
        one = (goal[0] - d[0], goal[1] - d[1])
        out_.append((one, d))
        if _counter(st, one):
            two = (one[0] - d[0], one[1] - d[1])
            out_.append((two, d))
            if _counter(st, two):
                out_.append(((two[0] - d[0], two[1] - d[1]), d))
    return out_


def _len(prev, t):
    n = 0
    while prev[t] is not None:
        t = prev[t][0]
        n += 1
    return n


def route(st, goal, through=False, blocked=(), prev=None):
    """The steps to goal: [(step, the tile it should end on)], the last one (step, None) when goal is walked INTO.
    None: no way there now. []: you're standing on it."""
    prev = prev if prev is not None else flood(st, through, blocked)
    goal = tuple(goal)
    bump = None
    pad = is_town(st) and goal in (getattr(st, "links", None) or {}) and goal != pos(st)   # (a warp pad: it's stepped onto, wherever that takes you; 11-17: standing on it by coming back through its far pad isn't taking it)
    if goal in prev and not pad:
        end = goal
    else:
        c = [(s, d) for s, d in stands(st, goal) if s in prev and (s, d) not in blocked]
        if not c:
            return None
        end, bump = min(c, key=lambda sd: _len(prev, sd[0]))
    steps, t = [], end
    while prev[t] is not None:
        p, d = prev[t]
        steps.append((d, t))
        t = p
    steps.reverse()
    if bump:
        steps.append((bump, None))
    return steps


def go(goal, why=""):
    """Walk to goal with real steps and walk into / onto it. -> (how it ended, steps walked):
    "arrived" (stood on it or walked into it), "left" (the walk onto it took you somewhere else: a way out),
    "moved" (something on the way took you elsewhere), "nopath", "gaveup"."""
    L0, n, blocked, fails, replans = loc(), 0, set(), collections.Counter(), 0
    goal = tuple(goal)
    while True:
        st = settle()
        if not is_map(st) or loc() != L0:
            return "moved", n
        path = route(st, goal, False, blocked)
        if path is None:
            path = route(st, goal, True, blocked)
        if path is None:
            return "nopath", n
        if not path:
            return "arrived", n
        redo = False
        for k, (d, want) in enumerate(path):
            st = g.current_state
            if not is_map(st):
                st = settle()
            before, w0, s0 = pos(st), world(), len(said)
            try:
                st.facing = d
                st.step(*d)
            except Exception:
                crash(f"stepping {d} from {before} ({why})")
                fails[(before, d)] += 2
            st2 = settle()
            last = k == len(path) - 1
            if not is_map(st2) or loc() != L0:
                STATE["steps"] += 1
                return ("left" if last else "moved"), n + 1
            now = pos(st2)
            if now != before:
                n += 1
                STATE["steps"] += 1
            if want is None:   # (walked into it)
                if world() == w0 and len(said) == s0 and now == before and is_map(st2):   # (nothing: press the action key, as a player would)
                    try:
                        st2.facing = d
                        st2.handle_events([pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE, mod=0, unicode=" ")])
                    except Exception:
                        crash(f"pressing the action key at {now} ({why})")
                    settle()
                return "arrived", n
            if now != want:
                if last and now != before:   # (the walk onto it took you somewhere else on this map: a pad, a gate between two parts of one floor; 11-17)
                    return "left", n
                if now == before:
                    fails[(before, d)] += 1
                    if fails[(before, d)] >= 2 or (world() == w0 and len(said) == s0):
                        blocked.add((before, d))
                redo = True
                break
            if time.time() - T0 > TIME_LIMIT + 60:
                return "gaveup", n
        if not redo:
            return "arrived", n
        replans += 1
        if replans > 250:
            return "gaveup", n


# ---------------------------------------------------------------- the marker
def marker(st):
    """The Journal's gold marker on this map, as the game draws it: (tile, label) or None."""
    guide._CACHE.clear()   # (the game keeps the way for two seconds: a script runs faster than that)
    if is_town(st) and getattr(st, "_bar_list", None) and not st._busy():   # (and looks every third of a second at what a flag has opened: a quiz gate; 11-17)
        for _ in range(20):
            st._npc_tick()
    st._guide_key = None
    st._step_key = None
    try:
        return st._guide_spot()
    except Exception:
        crash("working out the Journal's marker")
        return None


# ---------------------------------------------------------------- wandering: what a child would try with no marker
def things(st):
    """(class, key, tiles, words, where it leads) for everything on this map you could try: 0 people, 1 doors / stairs /
    pads, 2 ways out to another area."""
    out_ = []
    area = st.area_key
    if is_town(st):
        mos = getattr(st, "motions", {})
        for home, opt in st.people.items():   # (by where they belong: people walk about)
            if not st._shown(opt) or (home in mos and mos[home].gone):
                continue
            spot = tuple(mos[home].pos) if home in mos else home
            now = next(o for o in opt["any"] if st._shown(o)) if "any" in opt else opt
            if str(now.get("action") or "").upper() in BORING:
                continue
            if isinstance(now.get("event"), dict) and now["event"].get("stock"):   # (a shop made as an event - a store counter, a vending machine, a stall: a
                continue                                # shop screen the run can't leave, like the SHOP clerks; Sinnoh 11-24)
            _ride = (now.get("event") or {}).get("travel")   # (a ride - a ship, a ferry, a train - only toward the mission's place: else a
            if _ride and _ride != (MISSIONS.get(STATE.get("mission")) or {}).get("target"):   # run sails off and is stranded; Unova 11-23)
                continue
            out_.append((0, ("P", home), [spot], f"talk to {now.get('text')}", None))
        for t, kind in st.doors.items():
            room = st._room_for(t)
            opts = [o for o in st._door_options(kind) if str(o.get("action") or "").upper() not in BORING]
            if room or opts:
                out_.append((1, ("D", t), [t], f"the {kind} door", (area, "room:" + room) if room else None))
        for t in set(getattr(st, "sign_events", None) or {}) | set(getattr(st, "sign_scenes", None) or {}):
            out_.append((1, ("S", t), [t], "a sign / machine", None))
        for t in (getattr(st, "links", None) or {}):
            out_.append((1, ("W", t), [t], "a warp pad", None))
        for (t, _way), (to, _xy) in (st._guide_cocoons(getattr(st, "room", None)) if hasattr(st, "_guide_cocoons") else {}).items():
            out_.append((1, ("C", t, _way), [t], "a cocoon (its thread carries you on)", (area, "room:" + to if to else "outside")))   # (Castelia Gym; Unova 11-24)
        for tg, tiles in _stretches(st.exits):
            if tg.startswith("OUT:"):
                out_.append((1, ("X", tg, tiles[0]), tiles, "the way out of the building", (area, "outside")))
            elif tg.startswith("ROOM:"):
                out_.append((1, ("X", tg, tiles[0]), tiles, f"the stairs / door to {tg[5:]}", (area, "outside" if tg[5:] == "MAIN" else "room:" + tg[5:])))
            else:
                opt = st._travel_option(tg)
                shut = opt is None or not st._shown(opt)
                out_.append((3 if shut else 2, ("X", tg, tiles[0]), tiles, f"the way out to {tg}" + (" (the game says it's shut)" if shut else ""), None if shut else (tg, None)))
    else:
        f = st.run.floor
        i = st.run.index
        for m in f.movers:
            if m.kind == "figure" and isinstance(m.payload, dict):
                if str(m.payload.get("action") or "").upper() in BORING:
                    continue
                if isinstance(m.payload.get("event"), dict) and m.payload["event"].get("stock"):   # (a shop made as an event, as above)
                    continue
                out_.append((0, ("F", (m.x, m.y), str(m.payload.get("text"))), [(m.x, m.y)], f"walk up to {m.payload.get('text')}", None))
        rest, ways = {}, {}
        for t, tg in f.exits.items():
            if tg == core.STAIRS:
                ways[t] = "FLOOR:%d" % (i + 1)
            elif tg == core.STAIRS_UP:
                ways[t] = "FLOOR:%d" % (i - 1)
            elif str(tg).startswith("WARP:"):
                j = int(str(tg).split(":")[1])
                if j == i:
                    out_.append((1, ("X", t), [t], f"a warp pad ({tg})", None))
                else:
                    ways[t] = "FLOOR:%d" % j
            else:
                rest[t] = tg
        for tg, tiles in _stretches(ways):
            j = int(tg[6:])
            name = st._floor_name(j) if 0 <= j < st.run.n_floors else tg
            out_.append((1, ("X", tg, tiles[0]), tiles, f"the stairs / door to {name}", (area, "floor:%d" % j)))
        for tg, tiles in _stretches(rest):
            out_.append((2, ("X", tg, tiles[0]), tiles, f"the way out to {tg}", (tg, None)))
        for mv in f.movers:
            if mv.kind == "trainer":
                out_.append((1, ("T", (mv.x, mv.y)), [(mv.x, mv.y)], "a trainer", None))
        for t, dec in f.decor.items():
            dec = str(dec)
            if dec.startswith("door:"):
                out_.append((1, ("D", t), [t], f"the door ({dec[5:]})", None))
            elif dec.startswith("boulder:") and story.inventory.get("HM_STRENGTH", 0) > 0:
                out_.append((1, ("B", t), [t], "a boulder (Strength)", None))
            elif dec == "statue" and (st._here_art() or {}).get("switch"):
                out_.append((1, ("Z", t), [t], "a statue's switch", None))
            elif dec == "secret" and "%d,%d" % tuple(t) in ((st._here_art() or {}).get("secret_switches") or {}):
                out_.append((1, ("Z", t), [t], "a secret switch", None))   # (batch 27: 5.7's island caves)
            elif dec and dec == str((st.recipe.get("gate") or {}).get("switch")):
                out_.append((1, ("Z", t), [t], f"the {dec} (something to check)", None))
            elif dec.startswith("barrier:") and (getattr(st, "_bars", {}).get(tuple(t)) or {}).get("boss"):
                out_.append((1, ("Z", t), [t], "something in the way that fights", None))
    return out_


def _stretches(exits):
    """A map's ways out as (target, [tiles]) for each separate stretch of tiles (Route 2 leaves Viridian Forest at both ends)."""
    left, out_ = dict(exits), []
    while left:
        t0, tg = next(iter(sorted(left.items())))
        todo, grp = [t0], []
        del left[t0]
        while todo:
            t = todo.pop()
            grp.append(t)
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    n = (t[0] + dx, t[1] + dy)
                    if n in left and left[n] == tg:
                        del left[n]
                        todo.append(n)
        out_.append((str(tg), sorted(grp)))
    return out_


TRIED = collections.Counter()   # (place, thing) -> times tried, with the story as it stands
DONE_PLACES = set()             # places with nothing left to try
MEM = {"world": None, "wander": 0, "skips": collections.Counter(), "stale": False, "looks": 0, "ask": {}}


def _nearest(st, tiles, prev):
    best = None
    for t in tiles:
        r = route(st, t, prev=prev)
        if r is not None and (best is None or len(r) < len(best[1])):
            best = (t, r)
    return best


def _words(m):
    return " " + guide._plain(" ".join(str(m.get(k) or "") for k in ("text", "desc", "title", "description"))) + " "


def _named(m, st, key, words):
    """Does the Journal's own text name this door or person (the Gym, the Poke Mart, the Captain)?"""
    text = _words(m)
    badge = "badges_less" in (m.get("condition") or {}) and not m.get("completed_flag")   # (a badge to win: the Gym, the Leader)
    if badge and key[0] == "D" and is_town(st) and st.doors.get(key[1]) == "gym":
        return True
    if badge and key[0] == "P" and is_town(st):
        opt = st.people.get(key[1]) or {}
        if any(str(o.get("action")).upper() == "GYM" for o in (opt.get("any") or [opt])):
            return True
    if key[0] == "D" and is_town(st):
        kind = str(st.doors.get(key[1], "")).lower()
        return len(kind) >= 3 and kind not in ("house", "home") and kind in text
    if key[0] == "X" and len(key) > 2 and key[1] in AREAS:
        name = guide._plain(AREAS[key[1]].get("route_name") or "")
        return len(name) >= 4 and (" " + name + " ") in text.replace(",", " ").replace(".", " ")
    if key[0] in "PF":
        who = guide._plain(words.replace("talk to ", "").replace("walk up to ", "")).strip()
        for w in ("talk to ", "visit ", "challenge ", "take "):
            who = who[len(w):] if who.startswith(w) else who
        clean = text
        for ch in ".,!:;":
            clean = clean.replace(ch, " ")
        clean = clean.replace("\u2019s ", " ").replace("'s ", " ")
        return len(who) >= 4 and (" " + who + " ") in clean
    return False


def _came_in(st):
    """The way you came in by counts as tried (you'd not turn straight round): the passage or way out beside you that
    leads back where you were."""
    L, was = loc(), MEM.get("was")
    MEM["was"] = L
    if was is None or was == L:
        return
    p = pos(st)
    for cls, key, tiles, words, dest in things(st):
        if dest is None or not (dest == was or (dest[1] is None and dest[0] == was[0] and was[0] != L[0])):
            continue
        if min(abs(t[0] - p[0]) + abs(t[1] - p[1]) for t in tiles) <= 2:
            if not TRIED[(L, key)]:
                TRIED[(L, key)] = 1
            BACK.add((L, key))
            if was[0] != L[0]:
                TRAIL.clear()
            elif cls == 1 and not MEM.pop("backing", False):   # (the way back, for when this part of the place has nothing left)
                TRAIL.append((L, key, min(tiles, key=lambda t: abs(t[0] - p[0]) + abs(t[1] - p[1]))))
            break


BACK = set()   # (place, thing): the ways you came in by
TRAIL = []     # the passages you came through inside this place, last one last: the way back out of a dead end


def search_cans(st):
    """A Gym's trash cans (FireRed's Vermilion Gym: two switches under them, the second beside the first): walk into them
    one after another, as the Gym Guide tells you to, till the Leader's door opens. -> what was done, or None."""
    tc = (((st.town_map or {}).get("rooms") or {}).get(st.room) or {}).get("trashcans") if is_town(st) and st.room else None
    fl = story.story_flags
    if not tc or fl.get(tc["open"]):
        return None
    cans, cols = [tuple(c) for c in tc["cans"]], int(tc.get("cols", 5))
    row, n0 = None, MEM.get("cans", 0)
    for n in range(400):
        st = g.current_state
        if not is_town(st) or fl.get(tc["open"]):
            break
        if fl.get(tc["first"]):   # (one lock open: the switch is in a can beside that one)
            i = MEM.get("can_first", 0)
            r, c = divmod(i, cols)
            near = [rr * cols + cc for rr, cc in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)) if 0 <= cc < cols and 0 <= rr and rr * cols + cc < len(cans)]
            j = near[MEM.get("can_near", 0) % len(near)]
            MEM["can_near"] = MEM.get("can_near", 0) + 1
        else:
            j = MEM.get("can_scan", 0) % len(cans)
            MEM["can_scan"] = MEM.get("can_scan", 0) + 1
        was = bool(fl.get(tc["first"]))
        row = do("puzzle", cans[j], f"search trash can {j + 1} of {len(cans)}")
        MEM["cans"] = MEM.get("cans", 0) + 1
        if row["how"] == "nopath":
            continue
        if not was and fl.get(tc["first"]):
            MEM["can_first"] = j
    STATE["puzzles"] += 1
    return row


def wander(st, m, stay=True):
    """Try the nearest thing here not tried yet: what the Journal's words name first, then people, then doors and stairs
    (stay: not the ways out to other areas). Nothing new: on to a part of this place that still has something.
    -> what was done, or None."""
    row = search_cans(st)
    if row is not None:
        return row
    L = loc()
    prev = flood(st)
    prev2 = None
    best = None
    every = things(st)
    for cls, key, tiles, words, dest in every:
        named = _named(m, st, key, words)
        if TRIED[(L, key)] >= 1 or (stay and cls >= 2 and not named and key[1] != "BOSS"):
            continue
        hit = _nearest(st, tiles, prev)
        if hit is None and cls < 2:   # (behind a trainer or a boulder)
            prev2 = prev2 if prev2 is not None else flood(st, True)
            hit = _nearest(st, tiles, prev2)
        if hit is None:
            continue
        score = (0 if named else 1, cls, len(hit[1]))
        if best is None or score < best[0]:
            best = (score, key, hit[0], words)
    if best is None:   # nothing new here: on to somewhere in this place that still has something
        DONE_PLACES.add(L)
        for cls, key, tiles, words, dest in every:
            if dest is None or dest == L or dest in DONE_PLACES or (stay and dest[0] != L[0]) \
                    or (dest[1] is None and not stay and any(q[0] == dest[0] for q in DONE_PLACES)):
                continue
            hit = _nearest(st, tiles, prev)
            if hit is not None and (best is None or len(hit[1]) < best[0][2]):
                best = ((9, 9, len(hit[1])), key, hit[0], words + " (nothing left to try here)")
        if best is None:
            return None
    _, key, tile, words = best
    s0 = len(said)
    row = do("wander", tile, words)
    if MEM.pop("retry_here", False):   # (it hung, and the script freed it: the same thing once more)
        return row
    TRIED[(L, key)] += 1 if (len(said) > s0 or key[0] not in "PF" or row["how"] != "arrived") else 0.5   # (someone who walked off before you got there: once more)
    return row


# ---------------------------------------------------------------- going by the Journal's words: the way to a named place
_TM = json.load(open("assets/town_maps.json", encoding="utf-8"))


def _map_graph():
    """Area -> the areas its walked map leads to (its own ways out, its rooms' and floors'; a door that is a way to
    another area: the harbour's ship, the Game Corner)."""
    gr = collections.defaultdict(set)
    for k, m in _TM.items():
        if k not in AREAS or not isinstance(m, dict):
            continue
        parts = [m] + list((m.get("rooms") or {}).values()) + list(m.get("floors") or [])
        for part in parts:
            if not isinstance(part, dict):
                continue
            for tg in (part.get("exits") or {}).values():
                if isinstance(tg, str) and tg in AREAS and tg != k:
                    gr[k].add(tg)
            for room in (part.get("rooms") or {}).values():
                for tg in ((room or {}).get("exits") or {}).values():
                    if isinstance(tg, str) and tg in AREAS and tg != k:
                        gr[k].add(tg)
    for k, a in AREAS.items():
        if not isinstance(a, dict):
            continue
        for o in (a.get("travel_options") or []) + (a.get("explore_options") or []) + (a.get("route_menu") or []):
            tg = (o.get("target_area") if o.get("door") else None) or (guide.leads_to(g, k, o) if o.get("action") == "GAMECORNER" or o.get("door") else None)
            if tg and tg in AREAS and tg != k:
                gr[k].add(tg)
    return gr


MAPG = _map_graph()
SHUT = collections.Counter()   # (area, next area): times the game refused that way out, with the story as it stands


def map_path(a, b):
    """The areas from a to b over the walked maps' own ways out (not the ones the game has just refused)."""
    prev, q = {a: None}, deque([a])
    while q:
        cur = q.popleft()
        if cur == b:
            out_ = [cur]
            while prev[out_[-1]] is not None:
                out_.append(prev[out_[-1]])
            return out_[::-1]
        for n in sorted(MAPG.get(cur, ())):
            if n not in prev and SHUT[(cur, n)] < 2:
                prev[n] = cur
                q.append(n)
    return None


def _door_to(st, t):
    """The other area a town's door leads to (the harbour's ship, the Game Corner), if any."""
    for o in st._door_options(st.doors[t]):
        tg = guide.leads_to(g, st.area_key, o) or (o.get("target_area") if o.get("door") else None)
        if tg:
            return tg
    return None


def place_dist(st, nxt):
    """{room or floor: how many passages from it to one with a way out to nxt} (the game's own map data), so the nearest
    passage toward the way out is tried first (off the S.S. Anne: the gangway, not every cabin)."""
    adj, goal = collections.defaultdict(set), set()
    if is_town(st):
        tm = st.town_map or {}
        parts = {"outside": tm}
        parts.update({"room:" + n: r for n, r in (tm.get("rooms") or {}).items()})
        for name, part in parts.items():
            for tg in (part.get("exits") or {}).values():
                tg = str(tg)
                if tg.startswith("OUT:"):
                    adj[name].add("outside")
                elif tg.startswith("ROOM:"):
                    adj[name].add("outside" if tg[5:] == "MAIN" else "room:" + tg[5:])
                elif tg == nxt:
                    goal.add(name)
        for door, room in (tm.get("inside") or {}).items():
            adj["outside"].add("room:" + room)
    else:
        run = st.run
        for i in range(run.n_floors):
            f, name = run.made(i), "floor:%d" % i
            for tg in f.exits.values():
                if tg == core.STAIRS:
                    adj[name].add("floor:%d" % (i + 1))
                elif tg == core.STAIRS_UP:
                    adj[name].add("floor:%d" % (i - 1))
                elif str(tg).startswith("WARP:"):
                    adj[name].add("floor:" + str(tg).split(":")[1])
                elif tg == nxt:
                    goal.add(name)
    dist, q = {x: 0 for x in goal}, deque(goal)
    while q:
        cur = q.popleft()
        for a_, outs in adj.items():
            if cur in outs and a_ not in dist:
                dist[a_] = dist[cur] + 1
                q.append(a_)
    return dist


def _back_doors(st):
    """A town's buildings you can walk through (two ways out to different spots: Cerulean's burgled house)."""
    tm = st.town_map or {}
    return {n for n, r in (tm.get("rooms") or {}).items() if len({str(v) for v in (r.get("exits") or {}).values() if str(v).startswith("OUT:")}) > 1}


def step_to_next(st, m, here_a, nxt, area, kind="words", label=None):
    """One move toward the next area: its way out if you can get to it, else a passage of this place (the one that leads
    toward that way out first), else whoever / whatever stands in the way. -> what was done, or None."""
    L = loc()
    prev = flood(st)
    prev2 = flood(st, True)
    dist = place_dist(st, nxt)
    through = _back_doors(st) if is_town(st) and not st.room else set()
    outs, inner, block, other, last = [], [], [], [], []
    for cls, key, tiles, words, dest in things(st):
        to_nxt = (key[0] == "X" and len(key) > 2 and key[1] == nxt) or (key[0] == "D" and is_town(st) and _door_to(st, key[1]) == nxt)
        hit = _nearest(st, tiles, prev) or _nearest(st, tiles, prev2)
        if hit is None:
            continue
        if to_nxt and (L, key) in BACK and here_a != area and is_dun(st) and st.run.n_floors > 1:   # (a cave's way in, the one you came by: last of all)
            last.append((TRIED[(L, key)], len(hit[1]), key, hit[0], words))
        elif to_nxt:
            outs.append(((L, key) in BACK, TRIED[(L, key)], len(hit[1]), key, hit[0], words))
        elif cls == 2 and key[1] in AREAS and TRIED[(L, key)] < 1 and (L, key) not in BACK:
            other.append((len(hit[1]), key, hit[0], words))
        elif key[0] == "X" and len(key) > 2 and key[1] == "BOSS" and TRIED[(L, key)] < 1:
            block.append((0, len(hit[1]), key, hit[0], "whatever is asleep in the way"))
        elif cls == 1 and key[0] not in "TSZ" and TRIED[(L, key)] < 1 and (dest is None or dest[0] == here_a):
            d = dist.get(dest[1], 50) if dest else 60
            if dest and dest[1].startswith("room:") and dest[1][5:] in through:
                d = -1
            inner.append((d, len(hit[1]), key, hit[0], words))
        elif cls == 0 and TRIED[(L, key)] < 1:
            block.append((1, len(hit[1]), key, hit[0], words + " (in the way?)"))
        elif key[0] in "BZ" and TRIED[(L, key)] < 1:
            block.append((2, len(hit[1]), key, hit[0], words))
    tag = f"toward {area}" if kind == "words" else f"the marker's way out ({nxt})"
    if outs and SHUT[(here_a, nxt)] < 2:
        _, _, _, key, tile, words = min(outs)
        row = do(kind, tile, f"{tag}: {words}", label)
        TRIED[(L, key)] += 1
        st2 = g.current_state
        if is_map(st2) and loc() == L and row["how"] in ("nopath", "arrived", "gaveup"):   # (the game didn't let you through)
            why = next((x for x in reversed(row["said"]) if x and not x.startswith("[")), "")
            left = [mv for mv in st2.run.floor.movers if mv.kind == "trainer"] if is_dun(st2) else []
            hit = _nearest(st2, [(mv.x, mv.y) for mv in left], flood(st2)) if left else None
            if hit and "trainer" in why.lower():   # (it said so: beat the trainers here first)
                return do(kind, hit[0], f"{tag}: battle a trainer still standing here (the way out wouldn't open)", label)
            SHUT[(here_a, nxt)] += 1
            GATES.append({"mission": m.get("id"), "where": here(), "from": here_a, "to": nxt, "said": why, "kind": kind,
                          "badges": len(story.badges.get("KANTO", []))})
            out(f"  .... the way from {here_a} to {nxt} is shut: {why[:140]}")
        return row
    if inner:
        _, _, key, tile, words = min(inner)
        row = do(kind, tile, f"{tag} (looking for the way to {nxt}): {words}", label)
        TRIED[(L, key)] += 1
        return row
    block = [b_ for b_ in block if b_[0] != 1 or MEM["ask"].get(L, 0) < 6]   # (asking round: the six nearest people at most)
    if block and not outs:
        _, _, key, tile, words = min(block)
        s0, w0 = len(said), world()
        row = do(kind, tile, f"{tag} (no way on from here): {words}", label)
        TRIED[(L, key)] += 1 if (len(said) > s0 or row["how"] != "arrived") else 0.5
        if key[0] in "PF":
            MEM["ask"][L] = MEM["ask"].get(L, 0) + 1
        if key[1] == "BOSS" and world() == w0 and is_map(g.current_state) and loc() == L:   # (it won't budge: this way is shut for now)
            why = next((x for x in reversed(row["said"]) if x and not x.startswith("[")), "")
            SHUT[(here_a, nxt)] += 2
            TRIED[(L, key)] = 1
            GATES.append({"mission": m.get("id"), "where": here(), "from": here_a, "to": nxt, "said": why, "kind": kind,
                          "badges": len(story.badges.get("KANTO", []))})
            out(f"  .... the way from {here_a} to {nxt} is shut: {why[:140]}")
        return row
    if other and not outs and not (last and not is_dun(st)):   # (no way to that way out from this part of the place: round by another area)
        known = part_way(st, area) or part_way(st, nxt)   # (to the place itself, else on to the next place on the way)
        if known is not None and (_nearest(st, [known], prev) or _nearest(st, [known], prev2)):   # (a way round walked before)
            return do(kind, known, f"{tag} (no way to {nxt} from this side: round by the way walked before)", label)
        _, key, tile, words = min(other)
        row = do(kind, tile, f"{tag} (no way to {nxt} from this side: round by) {words}", label)
        TRIED[(L, key)] += 1
        return row
    if last and SHUT[(here_a, nxt)] < 2:
        _, _, key, tile, words = min(last)
        row = do(kind, tile, f"{tag}: back out by {words}", label)
        TRIED[(L, key)] += 1
        if is_map(g.current_state) and loc() == L:
            SHUT[(here_a, nxt)] += 1
        return row
    # every passage here tried: a dead end; back the way you came
    while TRAIL and TRAIL[-1][0] != L:
        TRAIL.pop()
    while TRAIL and TRAIL[-1][0] == L:
        _, key, tile = TRAIL.pop()
        if route(st, tile, prev=prev) is not None or route(st, tile, prev=prev2) is not None:
            MEM["backing"] = True
            return do(kind, tile, f"{tag} (a dead end: back the way you came)", label)
    again = []   # (no trail left: a passage of this place used before, the least used first)
    for cls, key, tiles, words, dest in things(st):
        if cls == 1 and dest is not None and dest[0] == here_a and dest != L and TRIED[(L, key)] < 4:
            hit = _nearest(st, tiles, prev) or _nearest(st, tiles, prev2)
            if hit:
                again.append((TRIED[(L, key)], dist.get(dest[1], 50), len(hit[1]), key, hit[0], words))
    if again:
        _, _, _, key, tile, words = min(again)
        TRIED[(L, key)] += 1
        MEM["backing"] = True
        return do(kind, tile, f"{tag} (nothing new here: back by) {words}", label)
    return None


def head_for(st, m, area):
    """One move toward a named area the marker isn't leading to (see step_to_next). None: no way known over the maps, or
    everything tried."""
    here_a = st.area_key
    for _ in range(6):
        path = map_path(here_a, area)
        if not path or len(path) < 2:
            known = part_way(st, area)   # (no way over the maps' areas: a way the run walked before, part to part)
            return do("words", known, f"toward {area}: the way walked before") if known is not None else None
        row = step_to_next(st, m, here_a, path[1], area)
        if row is not None:
            return row
        SHUT[(here_a, path[1])] += 2   # (no way to that way out from here: another way round, if the maps have one)
    return None


GATES = []   # ways out the game refused while the script was heading somewhere by the Journal's words


# ---------------------------------------------------------------- one thing done, written down
def do(kind, tile, words, label=None):
    m = STATE["mission"]
    a, s0, at0 = snap(), len(said), here()
    p0 = part_of(g.current_state)
    how, n = go(tile, words)
    b = snap()
    p1 = part_of(g.current_state)
    if p0 and p1 and p0[:2] != p1[:2]:   # (a move into another place or room: written down for part_way)
        PART_EDGE[p0][tuple(tile)] = p1
        st1 = g.current_state   # (and the way back: the way out beside where you arrived that leads back there)
        ex = st1.exits if is_town(st1) else st1.run.floor.exits
        at = pos(st1)
        back = [t for t, tg in ex.items() if str(tg) == p0[0] and abs(t[0] - at[0]) + abs(t[1] - at[1]) <= 1]
        if back and back[0] not in PART_EDGE[p1]:
            PART_EDGE[p1][back[0]] = p0
    got = gained(a, b)
    heard = [x for x in said[s0:] if not x.startswith("(")][:3]
    row = {"n": len(ROWS) + 1, "mission": m, "kind": kind, "from": at0, "to": list(tile), "label": label, "what": words, "how": how,
           "steps": n, "now": here(), "gained": got, "said": said[s0:][:8]}
    ROWS.append(row)
    if m in PER:
        PER[m]["steps"] += n
        PER[m]["acts"] += 1
        PER[m]["wander"] += kind != "marker"
        if got:
            PER[m]["gained"].append(got)
    out(f"  {row['n']:4d} [{m}] {kind}: {words}{' <' + label + '>' if label else ''} @ {at0} -> {tuple(tile)}: {how}, {n} steps, now {row['now']}"
        + (f" | {got}" if got else "") + (f" | \"{' / '.join(heard)[:150]}\"" if heard else ""))
    return row


def gap(what, extra=None):
    """A Journal gap that didn't stop the run (the script wandered on)."""
    key = (STATE["mission"], loc(), what)
    if any(f.get("key") == key for f in FIND):
        return
    FIND.append({"kind": "GAP", "key": key, "mission": STATE["mission"], "where": here(), "what": what, "extra": extra})
    out(f"  .... gap [{STATE['mission']}] at {here()}: {what}")


# ---------------------------------------------------------------- stuck: write it down, then the smallest skip
BADGE_ORDER = [("PEWTER_CITY", "BOULDER"), ("CERULEAN_CITY", "CASCADE"), ("VERMILLION_CITY", "THUNDER"), ("CELADON_CITY", "RAINBOW"),
               ("FUCHSIA_CITY", "SOUL"), ("SAFFRON_CITY", "MARSH"), ("CINNABAR_ISLAND", "VOLCANO"), ("VIRIDIAN_CITY", "EARTH")]


def objective(m):
    """Where a mission is really done, from the game's data (what a walkthrough would tell you): an area."""
    c = m.get("condition") or {}
    if c.get("visited_not"):
        return c["visited_not"]
    if m.get("targets"):
        return guide.mission_target(g, m)
    for s in m.get("steps") or []:
        if not guide._ok(story, s.get("done")):
            return s.get("area") or guide.mission_target(g, m)
    t = guide.mission_target(g, m)
    if t:
        return t
    if "badges_less" in c:
        return BADGE_ORDER[min(len(story.badges.get("KANTO", [])), 7)][0]
    if m.get("id") == "m16":
        return "INDIGO_PLATEAU"
    return None


def put_at(area):
    """A skip: stand the player at an area's way in (as walking in from the nearest area on the way there)."""
    came = None
    try:
        p = guide.path_to(g, story.current_area_key, area)
        came = p[-2] if p and len(p) > 1 else None
    except Exception:
        pass
    if came is None:
        came = next(iter(guide.neighbours(g, area, False)), story.current_area_key)
    story.last_area_key = story.current_area_key
    story.current_area_key, story.last_area_key = area, came
    g.walk_town_pos = None
    g.walk_town_room = None
    g.walk_town_exit = None
    st = CityState(g) if AREAS[area].get("area_type") == "town" else None
    if st is None or not isinstance(st, _WTS):
        st = PlayState(g); g.states["play"] = st
    g.change_state(st)
    settle()
    return came


def force(m):
    """The last resort: the mission's own end, set by hand (written down as the whole mission skipped)."""
    c = m.get("condition") or {}
    done = []
    for f in story.mission_flags(m):
        if not story.story_flags.get(f):
            story.story_flags[f] = True
            done.append("flag " + f)
    if not done and c.get("visited_not"):
        story.story_flags["visited_" + c["visited_not"]] = True
        done.append("flag visited_" + c["visited_not"])
    if not done and "badges_less" in c:
        town, badge = BADGE_ORDER[min(len(story.badges.get("KANTO", [])), 7)]
        story.badges.setdefault("KANTO", []).append(badge)
        from src.world import hms
        hms.give_for_badges(story)
        done.append(f"badge {badge} (with its HM, if any)")
    if not done and c.get("item_not"):
        its = c["item_not"] if isinstance(c["item_not"], list) else [c["item_not"]]
        story.inventory[its[0]] = 1
        done.append("item " + its[0])
    if not done and c.get("flag_not"):
        fl = c["flag_not"] if isinstance(c["flag_not"], list) else [c["flag_not"]]
        story.story_flags[fl[0]] = True
        done.append("flag " + fl[0])
    return done


def obstacles(st):
    """What stands on this map that needs a move or an item, and which of those you hold (for a stuck point's write-up)."""
    try:
        if is_dun(st):
            c = collections.Counter(str(v).split(":")[0] for v in st.run.floor.decor.values())
            c = {k: n for k, n in c.items() if k in ("boulder", "cut", "crack", "falls", "barrier", "rubble", "whirl", "slope", "stones", "climb", "crate", "hole", "pressed")}
            f = st.run.floor
            if any(f.tile(x, y) == core.SURF for y in range(f.h) for x in range(f.w)):
                c["sea"] = 1
        elif is_town(st):
            g_ = "".join(getattr(st, "grid", []) or [])
            c = {k: g_.count(ch) for k, ch in (("cut tree", "2"), ("cracked rock", "0"), ("muddy slope", "7")) if g_.count(ch)}
            if getattr(st, "barred", None):
                c["someone / something barring a tile"] = len(st.barred)
        else:
            c = {}
    except Exception:
        c = {}
    held = sorted(k for k, v in story.inventory.items() if v and (k.startswith("HM_") or k in ("BICYCLE", "POKE_FLUTE", "SILPH_SCOPE", "TEA", "CARD_KEY", "LIFT_KEY", "SECRET_KEY", "SS_TICKET")))
    return f"on this map: {c or 'nothing that needs a move'}; held: {held or 'no HM or key item'}"


def stuck(why, m, spot):
    mid = m.get("id") if m else None
    fn = shot(f"STUCK_{mid}")
    level = MEM["skips"][mid]
    MEM["skips"][mid] += 1
    rec = {"kind": "STUCK", "mission": mid, "title": (m or {}).get("text"), "journal": (m or {}).get("desc"), "where": here(),
           "marker": f"{spot[1]} at {tuple(spot[0])}" if spot else "none", "why": why, "shot": fn, "here": obstacles(g.current_state),
           "badges": len(story.badges.get("KANTO", [])), "gates": [x for x in GATES if x["mission"] == mid][-6:],
           "tried": [f"{r['kind']}: {r['what']} -> {r['how']}" for r in ROWS[-10:] if r["mission"] == mid]}
    area = objective(m) if m else None
    skip = None
    if m is None and level == 0 and len(story.badges.get("KANTO", [])) < 8:
        town = BADGE_ORDER[len(story.badges.get("KANTO", []))][0]
        came = put_at(town)
        skip = f"put the player at {town}, the next Gym's town (as if walked in from {came})"
    elif m is None:
        skip = "none possible: the Journal shows no MAIN mission; the run ends here"
    elif level == 0 and area and area in AREAS and area != story.current_area_key:
        came = put_at(area)
        skip = f"put the player at {area} (as if walked in from {came})"
    elif level <= 1 and area and area in AREAS and (m.get("steps") or level == 0):
        s = next((s for s in m.get("steps") or [] if not guide._ok(story, s.get("done")) and (s.get("area") or area) == area), None)
        came = put_at(area)
        skip = f"put the player at {area} again (as if walked in from {came})"
        st = g.current_state
        if s and is_dun(st) and s.get("floor") is not None and 0 <= s["floor"] < st.run.n_floors:
            f = st.run.made(s["floor"])
            spot2 = next(((s["at"][0] + dx, s["at"][1] + dy) for dx, dy in DIRS if f.walkable(s["at"][0] + dx, s["at"][1] + dy)
                          and f.mover_at(s["at"][0] + dx, s["at"][1] + dy) is None), None)
            if spot2:
                st._warp(s["floor"], *spot2, land=True)
                st.run.player = spot2
                skip = f"put the player on {area} floor {s['floor']} beside the step's own spot {tuple(s['at'])} ({s.get('label')})"
                settle()
    else:
        done = force(m)
        skip = ("set by hand: " + ", ".join(done) + " (the whole mission skipped)") if done else "none found"
    rec["skip"] = skip
    FIND.append(rec)
    if mid in PER:
        PER[mid]["stuck"] += 1
        PER[mid]["skips"].append(skip)
    print(f"FAIL STUCK [{mid} {(m or {}).get('text')}] at {rec['where']}: {why} | marker: {rec['marker']} | skip: {skip} | {fn}", flush=True)
    TRIED.clear(); DONE_PLACES.clear(); BACK.clear(); SHUT.clear(); TRAIL.clear(); MEM["wander"] = 0; MEM["stale"] = False; MEM["was"] = None
    return skip


# ---------------------------------------------------------------- the playthrough
SEVII_TOO = os.environ.get("KPT_SEVII", "1") != "0"   # (11-17, Jordan: Sevii's story is MAIN: the first trip before Giovanni, the Sapphire after the title)


def _the_end():
    """The run's goal: the Champion, and (SEVII_TOO) Sevii's post-League trip finished too (Celio's Network Machine works)."""
    if not story.story_flags.get("beat_champion"):
        return None
    if not SEVII_TOO or story.story_flags.get("network_machine_fixed"):
        return "CHAMPION"
    STATE.setdefault("champion_at", round(time.time() - T0))
    return None


def play_through():
    last_id = "?"
    ticks = 0
    ended = "ran out of turns"
    while True:
        ticks += 1
        if _the_end():
            ended = "CHAMPION"
            break
        if time.time() - T0 > TIME_LIMIT:
            ended = "ran out of time"
            break
        if ticks > 6000:
            break
        st = settle()
        if _the_end():
            ended = "CHAMPION"
            break
        if not is_map(st):
            _back_out(st, "not a map after settling")
            continue
        m = mission()
        mid = m.get("id") if m else None
        if mid != last_id:
            if _not_built(mid):   # (the batches not built yet start here: the run ends, passed - save points, above)
                if last_id in PER:
                    PER[last_id]["ended"] = here()
                    PER[last_id]["done"] = True
                ended = f"built so far: reached {mid}, not built yet"
                print(f"== STOP {mid}: {(m or {}).get('title') or (m or {}).get('text')} is in a batch not built yet | at {here()} | {round(time.time() - T0)} s", flush=True)
                break
            _save_point(mid)
            STATE["mission"] = mid
            if mid is not None and mid not in PER:
                PER[mid] = {"id": mid, "title": m.get("text"), "desc": m.get("desc"), "target": guide.mission_target(g, m), "started": here(),
                            "steps": 0, "acts": 0, "wander": 0, "stuck": 0, "skips": [], "gained": [], "markers": [], "order": len(PER) + 1,
                            "badges": len(story.badges.get("KANTO", [])), "t": round(time.time() - T0)}
            fn = shot(f"{mid}")
            if mid in PER:
                PER[mid].setdefault("shots", []).append(fn)
            if last_id in PER:
                PER[last_id]["ended"] = here()
                PER[last_id]["done"] = True
            print(f"== MISSION {mid}: {(m or {}).get('text')} | at {here()} | badges {len(story.badges.get('KANTO', []))} | {round(time.time() - T0)} s | {fn}", flush=True)
            if m:
                out(f"   Journal: {str(m.get('desc'))[:300]}")
            last_id = mid
            TRIED.clear(); DONE_PLACES.clear(); BACK.clear(); SHUT.clear(); MEM["wander"] = 0; MEM["stale"] = False; MEM["looks"] = 0; MEM["ask"] = {}
        w = world()
        if w != MEM["world"]:   # (the story moved: the marker counts again, and what was tried may be worth a second look)
            MEM["world"] = w
            for k in [k for k in TRIED if k[1][0] == "M"]:
                del TRIED[k]
            DONE_PLACES.clear(); MEM["wander"] = 0; MEM["stale"] = True; MEM["mk"] = 0
            SHUT.clear()
        if m is None:
            if stuck("the Journal shows no MAIN mission", None, None).startswith("none"):
                ended = "no MAIN mission"
                break
            continue
        L = loc()
        _came_in(st)
        spot = marker(st)
        if spot:
            tile, label = tuple(spot[0]), spot[1]
            desc = f"{L[0]} {L[1]} {tile} '{label}'"
            if desc not in PER[mid]["markers"]:
                PER[mid]["markers"].append(desc)
            ex = (st.exits if is_town(st) else st.run.floor.exits).get(tile)
            to_area = ex if isinstance(ex, str) and ex in AREAS else None
            key = (L, ("M", to_area or tile, label))   # (with its words: the same tile can ask for something new - Icefall's cracked ice, 11-17)
            if TRIED[key] < 1:
                if to_area and SHUT[(L[0], to_area)] >= 2:
                    TRIED[key] += 1
                    gap(f"the marker ('{label}') leads to {to_area}, and that way is shut from here")
                    continue
                if to_area and route(st, tile) is None and route(st, tile, True) is None:
                    # (its tile can't be walked to from here: another tile of that way out, or through the gatehouse / cave between)
                    row = step_to_next(st, m, L[0], to_area, to_area, kind="marker", label=label)
                    if row is None:
                        TRIED[key] += 1
                        gap(f"the marker ('{label}' at {tile}) is on a way out that can't be reached from {here()}")
                    else:
                        MEM["mk"] = MEM.get("mk", 0) + 1
                        if MEM["mk"] > 3 * XBUDGET:
                            TRIED[key] += 1
                    continue
                row = do("marker", tile, "follow the marker", label)
                TRIED[key] += 1 if row["how"] in ("arrived", "left", "nopath", "gaveup") else 0.34
                if row["how"] == "nopath":
                    gap(f"the marker ('{label}' at {tile}) is on a tile that can't be walked to from {row['from']}")
                continue
            gap(f"the marker ('{label}' at {tile}) was followed and nothing in the story changed")
        else:
            gap("no marker on this map" + (" (inside a building)" if L[1].startswith("room:") else ""))
        # the marker didn't help: go by the Journal's words (the place it names), then look round there
        MEM["wander"] += 1
        if MEM["wander"] > XBUDGET:
            stuck(f"{XBUDGET} things tried without the marker and nothing in the story moved", m, spot)
            continue
        area = objective(m)
        row = None
        if area and area in AREAS and area != L[0]:
            row = head_for(st, m, area)
            if row is None and L[1].startswith("room:"):   # (in a building: out of it first)
                row = wander(st, m, stay=True)
            if row is not None:
                PER[mid]["words"] = PER[mid].get("words", 0) + 1
                continue
            stuck(f"no way found to {area} (the place the Journal's words name) over the maps as they stand", m, spot)
            continue
        row = wander(st, m, stay=True)
        if row is None:
            if MEM["stale"] and MEM["looks"] < 2:   # (things changed since these were tried: once more round)
                MEM["stale"] = False; MEM["looks"] += 1
                TRIED.clear(); DONE_PLACES.clear(); BACK.clear()
                continue
            stuck("nothing left to try here that can be reached", m, spot)
    return ended


ENDED = "crashed"
try:
    ENDED = play_through()
except Exception:
    crash("the playthrough loop itself")
if last := PER.get(STATE["mission"]):
    last["ended"] = here()
    last["done"] = ENDED == "CHAMPION"
    last["done"] = last["done"] or ENDED.startswith("built so far")
shot("END_" + ENDED.replace(" ", "_"))

# ---------------------------------------------------------------- the tour: the paths the story never walks (11-19, ROADMAP_KANTO)
# After the title, with what the run has collected: each leg walked over the maps by the same rules (head_for: the maps'
# own ways out, real steps, trainers fought, boulders pushed). A leg that doesn't get there is a finding (TOUR).
TOUR_LEGS = [("FUCHSIA_CITY", "SEAFOAM_ISLANDS", "Fuchsia by sea to the Seafoam Islands"),
             ("SEAFOAM_ISLANDS", "CINNABAR_ISLAND", "through the Seafoam Islands on to Cinnabar"),
             ("CELADON_CITY", "KANTO_ROUTE_18", "Celadon down the Cycling Road to Route 18"),
             ("CERULEAN_CITY", "POWER_PLANT", "Cerulean by Route 10's water to the Power Plant"),
             ("CERULEAN_CITY", "CERULEAN_CAVE", "Route 24's river south down Cerulean's west water to Cerulean Cave", (17, 1))]
TOUR = []
if ENDED == "CHAMPION" and os.environ.get("KPT_TOUR", "1") != "0":
    story.inventory.setdefault("BICYCLE", 1)
    story.story_flags[f"move_offer_kanto"] = True   # (the title's "where next?" already asked)
    for _a, _b, _what, *_at in TOUR_LEGS:
        STATE["mission"] = "tour"
        try:
            put_at(_a)
            if _at:   # (coming in another way: Cerulean from Route 24's river, on the water - FireRed's way to the cave)
                g.walk_town_pos = (_a, tuple(_at[0]), (0, 1))
                g.change_state(CityState(g))
                settle()
            _m, _ok, _n = {"id": "tour", "type": "SIDE", "text": _what, "target": _b}, False, 0
            for _n in range(90):
                if loc()[0] == _b:
                    _ok = True
                    break
                _row = head_for(g.current_state, _m, _b)
                if _row is None:
                    break
            _ok = _ok or loc()[0] == _b
        except Exception:
            crash("tour: " + _what)
            _ok = False
        TOUR.append({"leg": _what, "from": _a, "to": _b, "ok": _ok, "moves": _n, "ended": here()})
        if not _ok:
            FIND.append({"kind": "TOUR", "mission": "tour", "where": here(), "what": f"{_what}: didn't get there", "extra": None})
            shot("TOUR_" + _b)
        out(f"  tour: {_what}: {'there' if _ok else 'NOT REACHED'} ({_n} moves, at {here()})")

# ---------------------------------------------------------------- the report
print()
print(f"==== KANTO PLAYTHROUGH: ended: {ENDED} | badges {story.badges.get('KANTO', [])} | at {here()} | mission {STATE['mission']}")
print(f"==== steps walked {STATE['steps']}, things done {len(ROWS)}, battles won {STATE['battles']}, slide puzzles {STATE['puzzles']}, "
      f"frames {STATE['frames']}, {round(time.time() - T0)} s")
print("==== per mission (in the order the Journal showed them)")
print(f"  {'#':>2} {'id':<11} {'title':<36} {'badges':>6} {'acts':>5} {'wander':>6} {'steps':>6} {'stuck':>5}  markers / skips")
for p in PER.values():
    print(f"  {p['order']:>2} {p['id']:<11} {str(p['title'])[:36]:<36} {p['badges']:>6} {p['acts']:>5} {p['wander']:>6} {p['steps']:>6} {p['stuck']:>5}  "
          f"{len(p['markers'])} markers" + ("; SKIP: " + " || ".join(p["skips"]) if p["skips"] else "") + ("" if p.get("done") else "  (not finished)"))
_alone = [p["id"] for p in PER.values() if not p["wander"] and not p.get("words") and not p["skips"] and not p["stuck"] and p.get("done")]
_not = [f"{p['id']} ({p['wander']} not by the marker)" for p in PER.values() if p["id"] not in _alone]
print(f"==== BY THE MARKER ALONE: {len(_alone)} of {len(PER)} missions | stuck points {sum(p['stuck'] for p in PER.values())} | skips {sum(len(p['skips']) for p in PER.values())}"
      f" | things done not by the marker {sum(p['wander'] for p in PER.values())}")
print("==== not by the marker alone: " + (", ".join(_not) or "none"))
never = [m for m in MISSIONS.values() if str(m.get("type")).upper() == "MAIN" and m["id"] not in PER
         and (m.get("region") or (m.get("condition") or {}).get("required_region") or (m.get("condition") or {}).get("start_region") or "KANTO") == "KANTO"
         and not str(m["id"]).startswith(("j", "h", "sn", "u", "ka", "al", "g", "p", "o"))]
never = [m for m in never if not _not_built(m["id"]) and not _before_save(m["id"])]   # (not built yet; played by an earlier run)
print("==== MAIN missions the Journal never showed:", [(m["id"], m.get("title") or m.get("text")) for m in never])
kinds = collections.Counter(f["kind"] for f in FIND)
print(f"==== findings: {dict(kinds)}")
for f in FIND:
    if f["kind"] == "GAP":
        print(f"  gap   [{f['mission']}] {f['where']}: {f['what']}")
for f in FIND:
    if f["kind"] == "HARNESS":
        print(f"  note  [{f['mission']}] {f['where']}: {f['what']}")
for f in FIND:
    if f["kind"] == "STUCK":   # (each was printed as a FAIL line when it happened; here once more, in story order, with what was in the way)
        print(f"  stuck [{f['mission']} {f.get('title')}] at {f['where']}: {f['why']} | marker: {f['marker']} | {f.get('here')} | skip: {f['skip']}")
    elif f["kind"] in ("CRASH", "HANG"):
        print(f"  {f['kind'].lower()} [{f['mission']}] at {f['where']}: {f['what']}")
if ENDED.startswith("built so far"):
    print(f"   ok  the run reached the end of what's built: {ENDED} (from {'the save at ' + FROM_SAVE if FROM_SAVE else 'the start'})")
elif ENDED != "CHAMPION":
    print(f"FAIL the run did not reach the Champion{' and the end of Sevii (Celio: network_machine_fixed)' if SEVII_TOO else ''}: {ENDED} (mission {STATE['mission']}, {here()}; champion {'at ' + str(STATE.get('champion_at')) + ' s' if STATE.get('champion_at') else 'not yet'})")
print("==== ways out the game refused on the way (what it said):")
_seen = set()
for x in GATES:
    k = (x["from"], x["to"], x["said"])
    if k not in _seen:
        _seen.add(k)
        print(f"  [{x['mission']}, {x['badges']} badges] {x['from']} -> {x['to']}: {x['said'] or '(a toast, not caught)'}")

# ---------------------------------------------------------------- second pass: FireRed's story things the Journal never names
# (the saved walkthrough: C:/Users/Dad/Games/Python Games/pokemon-games/sources/FRLG/Walkthrough_Pokemon FireRed and LeafGreen_Part N; reference only, nothing copied)
import glob, re as _re
THINGS = [   # (what, words to look for in a mission's text, how the run shows it was got: an item or a flag)
    ("Oak's Parcel -> Pokedex", ["parcel", "pokedex"], "flag:received_pokedex_kanto"),
    ("Boulder Badge gate (Pewter's east road)", ["brock"], "flag:visited_KANTO_ROUTE_3"),
    ("Rival on Route 22 (first)", ["route 22"], "flag:defeated_rival_route22_early"),
    ("Rival on Nugget Bridge (Route 24)", ["nugget bridge"], "flag:nugget_bridge_cleared"),
    ("S.S. Ticket from Bill", ["ticket", "bill"], "flag:got_ss_ticket_bill"),
    ("HM01 Cut from the S.S. Anne's Captain", ["cut"], "item:HM_CUT"),
    ("Bike Voucher (Fan Club) -> Bicycle", ["bicycle", "bike voucher", "voucher"], "item:BICYCLE"),
    ("HM05 Flash (Oak's aide, Route 2)", ["flash"], "item:HM_FLASH"),
    ("Rock Tunnel to Lavender", ["rock tunnel"], "flag:visited_ROCK_TUNNEL"),
    ("Game Corner poster -> Rocket Hideout", ["poster"], "flag:game_corner_poster"),
    ("Lift Key", ["lift key"], "item:LIFT_KEY"),
    ("Silph Scope (Giovanni, Hideout B4F)", ["silph scope"], "item:SILPH_SCOPE"),
    ("Pokemon Tower ghost -> Mr. Fuji -> Poke Flute", ["flute", "fuji"], "item:POKE_FLUTE"),
    ("Snorlax (Routes 12 / 16): wake it with the Flute", ["snorlax", "sleeping"], "flag:KANTO_ROUTE_12_boss_defeated"),
    ("HM02 Fly (house on Route 16)", ["fly"], "item:HM_FLY"),
    ("Tea for Saffron's guards", ["tea"], "item:TEA"),
    ("Safari Zone: Gold Teeth -> the Warden's HM04 Strength", ["strength", "gold teeth", "warden"], "item:HM_STRENGTH"),
    ("HM03 Surf (Safari Zone's Secret House in FireRed)", ["surf"], "item:HM_SURF"),
    ("Silph Co.: Card Key, the rival, Giovanni", ["card key"], "flag:silph_co_cleared"),
    ("Secret Key (Pokemon Mansion) for Cinnabar Gym", ["secret key", "its key"], "item:SECRET_KEY"),
    ("Seafoam Islands on the way to Cinnabar", ["seafoam"], "flag:visited_SEAFOAM_ISLANDS"),
    ("Viridian Gym: Giovanni (8th badge)", ["viridian"], "badge:EARTH"),
    ("Rival on Route 22 (before the League)", ["route 22"], "flag:defeated_rival_route22_late"),
    ("Victory Road (Strength puzzles)", ["victory road"], "flag:visited_VICTORY_ROAD"),
    ("Elite Four and the Champion", ["elite four", "champion"], "flag:beat_champion"),
]
_wk = sorted(glob.glob(os.path.join(r"C:\Users\Dad\Games\Python Games\pokemon-games\sources", "FRLG", "Walkthrough_*Part *html")))
_wtext = ""
for _f in _wk:
    try:
        _wtext += _re.sub(r"<[^>]+>", " ", open(_f, encoding="utf-8", errors="replace").read()).lower()
    except OSError:
        pass
_all = [m for m in MISSIONS.values() if (m.get("region") or (m.get("condition") or {}).get("required_region") or "KANTO") == "KANTO"
        and not _re.match(r"^(j|h|sn|sv|u|ka|al|g|p|o|sevii)\d*_", str(m["id"]))]
_shown = set(PER)
print(f"==== second pass: FireRed's story steps against the Journal ({len(_wk)} saved walkthrough parts read)")
print(f"  {'FireRed story step':<52} {'walkthrough':>11}  {'MAIN mission naming it':<40} {'SIDE only':<26} got in run")
SECOND = []
for what, words, how in THINGS:
    def names(m):
        t = guide._plain(" ".join(str(m.get(k) or "") for k in ("title", "text", "description", "desc")))
        return any(_re.search(r"\b" + _re.escape(w) + r"\b", t) for w in words)
    mains = [m["id"] for m in _all if str(m.get("type")).upper() == "MAIN" and names(m)]
    sides = [m["id"] for m in _all if str(m.get("type")).upper() != "MAIN" and names(m)]
    kind, key = how.split(":", 1)
    got = (story.inventory.get(key, 0) > 0) if kind == "item" else (key in story.badges.get("KANTO", [])) if kind == "badge" else bool(story.story_flags.get(key))
    inw = sum(len(_re.findall(r"\b" + _re.escape(w) + r"\b", _wtext)) for w in words) if _wtext else None
    SECOND.append({"what": what, "walkthrough_hits": inw, "main": mains, "main_shown": [i for i in mains if i in _shown], "side": sides, "got": bool(got), "how": how})
    note = "" if mains else ("  <- no MAIN mission names it" + (" (a SIDE one does)" if sides else " (no mission at all)"))
    print(f"  {what:<52} {str(inw) if inw is not None else '-':>11}  {(', '.join(i + ('' if i in _shown else '(not shown)') for i in mains) or '-'):<40} {(', '.join(sides) or '-'):<26} {'yes' if got else 'NO'}{note}")

print("==== the tour (the paths the story never walks):")
for _t in TOUR:
    print(f"  {'ok ' if _t['ok'] else 'NO '} {_t['leg']} ({_t['moves']} moves; ended at {_t['ended']})")
nf = sum(1 for f in FIND if f["kind"] in ("STUCK", "CRASH", "HANG", "TOUR")) + (ENDED != "CHAMPION")
nf -= int(ENDED.startswith("built so far"))   # (stopped at what isn't built yet: passed)
json.dump({"ended": ENDED, "badges": story.badges.get("KANTO", []), "state": {k: (dict(v) if isinstance(v, collections.Counter) else v) for k, v in STATE.items() if k != "last_map"},
           "per": list(PER.values()), "find": [{k: v for k, v in f.items() if k not in ("key", "sig")} for f in FIND], "rows": ROWS,
           "never": [(m["id"], m.get("title") or m.get("text")) for m in never], "flags": sorted(k for k, v in story.story_flags.items() if v),
           "gates": GATES, "second": SECOND, "tour": TOUR, "when": time.strftime("%Y-%m-%d %H:%M"),
           "inventory": dict(story.inventory), "seconds": round(time.time() - T0)},
          open(os.path.join(OUT, "result.json"), "w", encoding="utf-8"), indent=1, default=str)
print(f"##### {nf} failures (stuck points, crashes, and not reaching the Champion: these are the findings)")
