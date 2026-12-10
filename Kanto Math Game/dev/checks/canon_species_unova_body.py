# Every species in one playthrough, Unova (11-30, the roadmap's M7): all of Unova's own dex (494-649 and its extra) obtainable in
# one Black 2 / White 2 run - wild (both versions' slots merged), gifts, trades, Eggs, swarms, evolving and breeding - by the
# dex audit (dev/tools/dex_audit_body.py, UNOVA). Then the fossils, the last two families in: Lenora's choice in the Nacrene
# Museum, its front desk restoring them, and Join Avenue's Antique Shop (B2W2's own: unidentified Rocks the owner appraises -
# the Cover and Plume Fossils from owners of variation C or D, from shop rank 3).
#   bash dev/checks/run.sh canon_species_unova
import contextlib as _cl
import io as _io
import json as _json
import random as _rnd

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


print("1) the dex audit: every Unova species, one playthrough")
_scratch = os.path.join("dev", "checks", "out", "dex_unova")
os.makedirs(_scratch, exist_ok=True)
_argv = list(sys.argv)
sys.argv = [_argv[0], _scratch, "UNOVA"]
_out = _io.StringIO()
with _cl.redirect_stdout(_out):
    exec(open("dev/tools/dex_audit_body.py", encoding="utf-8").read())
sys.argv = _argv
_lines = [ln for ln in _out.getvalue().splitlines() if ln.startswith("=====") or ln.startswith("   #")]
for ln in _lines[:12]:
    print("     " + ln)
_head = next((ln for ln in _lines if ln.startswith("===== UNOVA")), "")
check(_head.endswith("MISSING 0") and "obtainable 157" in _head, f"all of Unova's dex obtainable ({_head[6:]})")

print("2) the fossils: Lenora's choice, the museum's desk, the Antique Shop")
_tm = _json.load(open("assets/data/town_maps.json", encoding="utf-8"))
_tm = _tm.get("maps", _tm)
_blob = _json.dumps(_tm["NACRENE_CITY"])
check('"fossil_choice"' in _blob and '"COVER_FOSSIL"' in _blob and '"PLUME_FOSSIL"' in _blob and '"nacrene_museum"' in _blob,
      "Nacrene Museum: Lenora's Cover-or-Plume choice and the restoration desk")
from src.states.overworld import town_kanto as _tk
_F = next(v for k, v in vars(_tk).items() if isinstance(v, type) and hasattr(v, "FOSSILS")).FOSSILS
check(_F.get("COVER_FOSSIL") == 564 and _F.get("PLUME_FOSSIL") == 566, "the desk restores them: Tirtouga, Archen")
from src.world import join_avenue as _ja
_low = {"kind": "antique", "owner": "Kirk", "pop": 0}
_r3 = {"kind": "antique", "owner": "Kirk", "pop": 2 * 30}
check(not any("Rock" in a[1] for a in _ja.antique_stock(_low)) and any(a[1] == "Jagged Rock" for a in _ja.antique_stock(_r3)),
      "the Antique Shop sells Rocks from shop rank 3 (the Jagged Rock), not before")
_cd = next(n for n in _ja.NAMES if _ja.variant({"owner": n}) == "C")
_ab = next(n for n in _ja.NAMES if _ja.variant({"owner": n}) == "A")
_rock = next(a for a in _ja.ANTIQUE if a[1] == "Jagged Rock")
_rng = _rnd.Random(7)
_got_cd = {_ja.appraise({"owner": _cd}, _rock, _rng) for _ in range(400)}
_got_ab = {_ja.appraise({"owner": _ab}, _rock, _rng) for _ in range(400)}
check({"COVER_FOSSIL", "PLUME_FOSSIL", "HARD_STONE"} <= _got_cd and not ({"COVER_FOSSIL", "PLUME_FOSSIL"} & _got_ab)
      and "HELIX_FOSSIL" in _got_ab,
      f"a Rock appraised: the Cover and Plume Fossils from a C / D owner ({_cd}), Kanto's from an A / B owner ({_ab})")

for f_ in fails:
    print("  -", f_)
print(f"##### {len(fails)} failures")
