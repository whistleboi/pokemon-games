# Unova's content against its game files (11-30, the roadmap's M7 "unova_canon"): on every walked place, zone by zone, each item
# ball, each hidden item (on its own tile, with a walkable tile beside it) and each standing trainer of Black 2 (today) and of
# Pokemon White (two years ago). The checker is kanto_handoff/unova_map_tools/ucanon.py, reading the files' content from its
# out/canon (made by "ucanon.py export" with the game file); agreed differences are in ucanon_decisions.json beside it.
# It only reads the game's data. Glue after harness_head.py:
#   bash dev/checks/run.sh unova_canon
import contextlib as _cl
from src.core.sprite_paths import char_sheet, char_at   # (a sheet wherever it is under characters/: ROADMAP_SPRITES 3a)
import importlib.util as _u
import io as _io
import json

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


def _handoff():
    """kanto_handoff sits beside the game's folders: found by walking up from here (the main folder or a worktree)."""
    d = os.getcwd()
    for _ in range(8):
        cand = os.path.join(d, "kanto_handoff")
        if os.path.isdir(cand):
            return cand
        d = os.path.dirname(d)
    return os.path.join(os.getcwd(), "..", "..", "kanto_handoff")


_tools = os.path.join(_handoff(), "unova_map_tools")
check(os.path.isfile(os.path.join(_tools, "ucanon.py")) and os.path.isfile(os.path.join(_tools, "out", "canon", "unova_b2.json"))
      and os.path.isfile(os.path.join(_tools, "out", "canon", "unova_w1.json")),
      f"the checker and both games' content are in the handoff folder ({_tools}; make out/canon with ucanon.py export [--white])")
_spec = _u.spec_from_file_location("ucanon", os.path.join(_tools, "ucanon.py"))
C = _u.module_from_spec(_spec)
_spec.loader.exec_module(C)

for tag, white in (("b2", False), ("w1", True)):
    print(("1) today, against Black 2" if not white else "2) two years ago, against Pokemon White"))
    C.WHITE, C.TAG = white, tag
    out = _io.StringIO()
    with _cl.redirect_stdout(out):
        n = C.audit()
    lines = [ln for ln in out.getvalue().splitlines() if ln[:6] in ("ITEMS ", "TRAIN ", "MOVED ", "SHUT  ")]
    for ln in lines[:20]:
        print("     " + ln)
    tail = [ln for ln in out.getvalue().splitlines() if ln.startswith("#####")]
    check(n == 0, f"every item ball, hidden item and trainer where the file has it ({tail[-1][6:] if tail else n})")


# 3) Each trainer in its own game's art (12-08, kanto_handoff/standin_sprites/unova.md): every battle's picture is a file we
# have, and every route trainer has Black 2's walking sheet (dungeon_sprites.json trainers_UNOVA), with nothing left to draw
# (the list's tables are empty since 12-08). A new battle pointed at a missing or other class's picture shows here.
print("3) trainers in their own game's art")
_TO_DRAW_PIC = set()   # (12-08: none left - every class and person is in Black 2 or White's own files)
_TO_DRAW_SHEET = set()


def _battles(o):
    if isinstance(o, dict):
        if isinstance(o.get("sprite"), str) and isinstance(o.get("team"), list):
            yield o
        for v in o.values():
            yield from _battles(v)
    elif isinstance(o, list):
        for v in o:
            yield from _battles(v)


with open(os.path.join("assets", "data", "unova_area_data.json"), encoding="utf-8") as f_:
    _sp = json.load(f_)["STORY_PROGRESSION"]
with open(os.path.join("assets", "data", "town_maps.json"), encoding="utf-8") as f_:
    _tm = json.load(f_)
with open(os.path.join("assets", "data", "dungeon_sprites.json"), encoding="utf-8") as f_:
    _own = json.load(f_)["trainers_UNOVA"]
_unova = [k for k in _sp]
_all = list(_battles([_sp[k] for k in _unova])) + list(_battles([_tm[k] for k in _tm if k.split("__")[0] in _sp]))
_gone = sorted({b["sprite"] for b in _all if b["sprite"] not in _TO_DRAW_PIC
                and not os.path.isfile(os.path.join("assets", "graphics", "sprites", "trainers", b["sprite"]))})
check(len(_all) > 800 and not _gone, f"every battle's picture is a file we have ({len(_all)} battles; missing: {_gone[:8]})")
_pool = [t for v in _sp.values() for t in v.get("trainer_pool") or []]
_shrunk = sorted({t["sprite"] for t in _pool if t["sprite"] not in _own and "name:" + t["name"] not in _own
                  and t["sprite"] not in _TO_DRAW_SHEET})
check(len(_pool) > 500 and not _shrunk, f"every route trainer walks as Black 2 draws them ({len(_pool)} trainers; shrunk portraits: {_shrunk[:8]})")
_sheets = sorted({v for v in _own.values() if not os.path.isfile(char_sheet("assets", v))})
check(not _sheets, f"every trainers_UNOVA sheet is a file we have (missing: {_sheets[:8]})")


def _pics(o):   # (every "sprite" named anywhere in a facility file: its trainers, bosses, Subway lines)
    if isinstance(o, dict):
        if isinstance(o.get("sprite"), str) and o["sprite"].endswith(".png"):
            yield o["sprite"]
        for v in o.values():
            yield from _pics(v)
    elif isinstance(o, list):
        for v in o:
            yield from _pics(v)


_fac = {}   # (12-09: the tower bosses named a "boss_trainer.png" nobody had; the facilities' own files built apart)
for f_ in ("b2_subway.json", "b2_sports.json", "unova_towers.json"):
    with open(os.path.join("assets", "data", f_), encoding="utf-8") as fh:
        _fac[f_] = list(_pics(json.load(fh)))
_fgone = sorted({p for v in _fac.values() for p in v if not os.path.isfile(os.path.join("assets", "graphics", "sprites", "trainers", p))})
check(all(len(v) > 1 for v in _fac.values()) and not _fgone,
      f"the Battle Subway, Big Stadium / Small Court and Black Tower / White Treehollow pictures are files we have "
      f"({ {k: len(v) for k, v in _fac.items()} }; missing: {_fgone[:8]})")

for f_ in fails:
    print("  -", f_)
print(f"##### {len(fails)} failures")
