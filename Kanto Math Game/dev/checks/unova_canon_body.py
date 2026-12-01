# Unova's content against its game files (11-30, the roadmap's M7 "unova_canon"): on every walked place, zone by zone, each item
# ball, each hidden item (on its own tile, with a walkable tile beside it) and each standing trainer of Black 2 (today) and of
# Pokemon White (two years ago). The checker is kanto_handoff/unova_map_tools/ucanon.py, reading the files' content from its
# out/canon (made by "ucanon.py export" with the game file); agreed differences are in ucanon_decisions.json beside it.
# It only reads the game's data. Glue after harness_head.py:
#   bash dev/checks/run.sh unova_canon
import contextlib as _cl
import importlib.util as _u
import io as _io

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

for f_ in fails:
    print("  -", f_)
print(f"##### {len(fails)} failures")
