# Shared by every <region>_playthrough_body.py (Checks 12-03): how a run finds, checks and loads the save it starts from.
# Each body runs it in its own globals (exec) after SAVES, PT_FROM, MAIN_ORDER, AREAS, FROM_SAVE and _COMMIT are set:
#     exec(open("dev/checks/playthrough_saves_lib.py", encoding="utf-8").read())
# The rule (Jordan via the hub, 12-03; Hisui lost hours to a quiet fall-back): a run asked to start from a save (PT_FROM:
# the region's FROM, PT_FROM=..., or a patch run's pick) that can't load it - none there, not clean, stale, unreadable -
# STOPS within seconds and says why. It never plays from the start instead. Every run says which save it loaded.
# To play from the start on purpose: PT_FROM= (empty) for one run, or PT_FULL=1 (the long run that makes the saves).
# PT_DRY=1 (Hisui 12-03): load the save, say where it stands, stop (0 failures) - try it before a long leg.
import glob as _g_sv
import hashlib as _h_sv
import json as _j_sv
import os as _os_sv
import subprocess as _sp_sv


def _norm(b):
    """A file's bytes with line ends made LF: a checkout with CRLF files hashes the same as one with LF."""
    return b.replace(b"\r\n", b"\n")


def _fp_parts(areas, mid):
    """What a save's game state depends on (Jordan 11-23, Checks 11-29): only what the run had met by then - the areas
    it had been to (the save's "areas"), their walked maps (town_maps.json), the MAIN missions up to mid and the other
    missions aimed at those areas (or at none) - as JSON. A patch to a later place leaves the saves before it good."""
    reg = str(story.starting_region or "KANTO").upper()
    mine = {reg, "SEVII"} if reg == "KANTO" else {reg}
    keys = sorted(set(areas or ()))
    try:
        _tmf = _j_sv.load(open(_os_sv.path.join("assets", "data", "town_maps.json"), encoding="utf-8"))
        _tmf = _tmf.get("maps", _tmf)
    except (OSError, ValueError):
        _tmf = {}
    upto = set(MAIN_ORDER[:MAIN_ORDER.index(mid) + 1]) if mid in MAIN_ORDER else set(MAIN_ORDER)
    ms = [m for m in g.loader.area_data.get("JOURNAL_MISSIONS", [])
          if str(m.get("region") or (m.get("condition") or {}).get("required_region") or (m.get("condition") or {}).get("start_region") or "KANTO").upper() in mine
          and (m.get("id") in upto if str(m.get("type")).upper() == "MAIN" else (not m.get("target") or m.get("target") in keys))]
    return (_j_sv.dumps([[k, AREAS.get(k), _tmf.get(k)] for k in keys], sort_keys=True, default=str).encode(),
            _j_sv.dumps(ms, sort_keys=True, default=str).encode())


def _read(path):
    try:
        return open(path, "rb").read()
    except OSError:
        return b""


def _fp_for(areas, mid):
    """A save's fingerprint (12-03): _fp_parts + src/world/story.py (the story code that writes the flags), its line ends
    made LF. Not guide.py: the Journal's marker code changes often and a save's game state doesn't depend on it (Hisui 12-03)."""
    h = _h_sv.sha1()
    for p in _fp_parts(areas, mid):
        h.update(p)
    h.update(_norm(_read("src/world/story.py")))
    return h.hexdigest()[:12]


_OLD_GUIDE = {}


def _fp_old(s, mid):
    """Saves made before 12-03 hashed story.py and guide.py byte for byte (so a CRLF checkout made other hashes). One
    still matches if some line-end form of today's story.py and of guide.py (today's or its own commit's) gives its fp."""
    parts = _fp_parts(s.get("areas"), mid)
    st = _read("src/world/story.py")
    c = s.get("commit")
    if c and c not in _OLD_GUIDE:
        try:
            _OLD_GUIDE[c] = _sp_sv.run(["git", "show", f"{c}:./src/world/guide.py"], capture_output=True, timeout=30).stdout
        except Exception:
            _OLD_GUIDE[c] = b""
    guides = {_read("src/world/guide.py"), _OLD_GUIDE.get(c) or b""} - {b""}
    for gd in [None] + [f(x) for x in guides for f in (_norm, lambda b: _norm(b).replace(b"\n", b"\r\n"))]:
        for sx in (_norm(st), _norm(st).replace(b"\n", b"\r\n")):
            h = _h_sv.sha1()
            for p in parts:
                h.update(p)
            h.update(sx)
            if gd is not None:
                h.update(gd)
            if h.hexdigest()[:12] == s.get("fp"):
                return True
    return False


def _fp_ok(s, mid):
    """A save still matches today's game: by today's fingerprint, or (made before 12-03) by the old one."""
    return s.get("fp") == _fp_for(s.get("areas"), mid) or _fp_old(s, mid)


def _areas_now():
    """The areas this game has been to (the "been here" flags) and the one it stands in."""
    return sorted({k[len("visited_"):] for k, v in story.story_flags.items() if v and k.startswith("visited_")}
                  | {str(story.current_area_key or "")} - {""})


def _load_save(mid):
    """(the save, its file, why the others were turned down): the newest clean save at mission mid that still matches
    today's game, else (None, None, reasons)."""
    found, why = [], []
    for p in _g_sv.glob(_os_sv.path.join(SAVES, mid + ".*json")):
        try:
            found.append((_j_sv.load(open(p, encoding="utf-8")), p))
        except (OSError, ValueError) as e:
            why.append(f"{_os_sv.path.basename(p)}: can't be read ({type(e).__name__})")
    found.sort(key=lambda sp: str(sp[0].get("when")), reverse=True)
    for s, p in found:
        if not s.get("clean"):
            why.append(f"{_os_sv.path.basename(p)} ({s.get('when')}, commit {s.get('commit')}): not clean (the run that made it got stuck before it)")
        elif not _fp_ok(s, mid):
            why.append(f"{_os_sv.path.basename(p)} ({s.get('when')}, commit {s.get('commit')}): stale - fp {s.get('fp')}, today's "
                       f"{_fp_for(s.get('areas'), mid)} (the areas it had met, their maps or missions, or story.py changed since)")
        else:
            return s, p, why
    return None, None, why


def _no_save(mid, why):
    """Stop now: asked to start from a save that can't be used (12-03: never play from the start instead)."""
    print(f"== NO SAVE: this run was asked to start from {mid} (PT_FROM / the region's FROM / a patch's pick) and can't:", flush=True)
    print(f"   saves folder: {SAVES}", flush=True)
    for w in why or ["no file " + mid + ".*.json there"]:
        print("   " + w, flush=True)
    print("   to make the saves: PT_FULL=1 (the whole story); to play from the start on purpose: PT_FROM= (empty)", flush=True)
    print(f"   FAIL the run's start save {mid} is missing or turned down (above) - stopped, not played from the start", flush=True)
    print("##### 1 failures", flush=True)
    _os_sv._exit(1)


if PT_FROM:
    _sv, _svp, _why = _load_save(PT_FROM)
    if _sv is None:
        _no_save(PT_FROM, _why)
    try:
        g.data.data = _sv["data"]
        g.load_game_data()
        g.player_name, g.player_character = _sv["player"]
    except Exception as _e:
        _no_save(PT_FROM, _why + [f"{_os_sv.path.basename(_svp)}: the game couldn't load it ({type(_e).__name__}: {_e})"])
    story = g.story_manager
    FROM_SAVE = PT_FROM
    print(f"== FROM SAVE {PT_FROM}: {_svp} (fp {_sv.get('fp')}, saved {_sv.get('when')} at commit {_sv.get('commit')}): the run plays on from there", flush=True)
else:
    print("== FROM THE START (no PT_FROM): the run plays the story from a new game and makes the saves", flush=True)
if _os_sv.environ.get("PT_DRY") == "1":   # (a dry run: nothing is played)
    print(f"== DRY RUN: {PT_FROM + ' loads, at ' + str(story.current_area_key) if PT_FROM else 'no PT_FROM - a run would start from a new game'}. Stopping.", flush=True)
    print("##### 0 failures (dry run)", flush=True)
    _os_sv._exit(0)
