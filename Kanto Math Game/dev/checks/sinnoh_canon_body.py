# Sinnoh's content against Platinum (11-29, the Region Checklist's canon row): item balls, hidden items, trainers and
# teams, gifts, wild species and townspeople, area by area. The checker is kanto_handoff/sinnoh_map_tools/scanon.py
# (Platinum's own data in its out/canon + Bulbapedia's pages in sources/sinnoh); its agreed differences and known
# leftovers are in scanon_decisions.json beside it. Before a rule is needed this suite looks for the gap in the game
# under our own names: a TM by our number (scontent.item_key), a gift a module hands out (sinnoh_gifts, walk_partners,
# vs_seeker), townspeople in a room drawn from that Platinum zone with at least as many people. What's left: a FAIL.
# It only reads the game's data. Glue after harness_head.py:
#   bash dev/checks/run.sh sinnoh_canon
import importlib.util as _u, io as _io, contextlib as _cl, json as _json, re as _re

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


_tools = os.path.join(_handoff(), "sinnoh_map_tools")
check(os.path.exists(os.path.join(_tools, "scanon.py")) and os.path.isdir(os.path.join(_tools, "out", "canon")),
      f"the checker and Platinum's content are in the handoff folder ({_tools}; make out/canon with scanon_rom.py)")
sys.path[:0] = [_tools]
_spec = _u.spec_from_file_location("scanon", os.path.join(_tools, "scanon.py"))
S = _u.module_from_spec(_spec); _spec.loader.exec_module(S)   # (it sets the console to utf-8 itself: loaded before the quiet part)
import scontent as _SC
_Z = S.zones()   # (its helpers set the console to utf-8 themselves, so nothing here is captured)
res = [S.audit(k, _Z.get(k, [])) for k in sorted(_Z) if k in S.A]
D = _json.load(open(os.path.join(_tools, "scanon_decisions.json"), encoding="utf-8"))
_mods = " ".join(open(p, encoding="utf-8").read() for p in D["modules"])
_M = S.M.get("maps", S.M)


def _blob(key):
    return _json.dumps(_M.get(key) or {}, ensure_ascii=False) + _json.dumps(S.A.get(key) or {}, ensure_ascii=False)


def _pictures(key):
    """Platinum zone -> people in our room drawn from it (the room's picture is named after the zone)."""
    out = {}
    for rm in ((_M.get(key) or {}).get("rooms") or {}).values():
        f = ((rm.get("roofs") or {}).get("_picture") or {}).get("f", "")
        out[os.path.splitext(os.path.basename(f))[0]] = len(rm.get("people") or [])
    return out


def _in_game(key, kind, what):
    """Is this gap really there under our own names? Returns how, or None."""
    if kind == "gift":
        name = what.split(":")[0].strip()
        m = _re.match(r"(?:TM|HM)\d+", name)
        ours = D["alias"].get(name) or _SC.item_key(m.group(0) if m else name)[0]
        if name.endswith(" Ribbon"):   # (ribbons are kept on the Pokemon by their first word: sinnoh_gifts' "ALERT", "EFFORT")
            rb = name[:-7].upper()
            if f'"{rb}"' in _mods:
                return f"as the {rb} ribbon"
        if ours and (ours in _blob(key) or _re.search(r"\b" + _re.escape(ours) + r"\b", _mods)):
            return f"as {ours}"
    if kind == "item ball":
        ours = _SC.item_key(what.split(" x")[0])[0]
        if ours and f'"{ours}"' in _blob(key) and not _re.match(r"TM|HM", ours):
            return f"as {ours} (a person's or a room's)"
    if kind == "people":
        want = {}
        for z in _re.findall(r"'([A-Z0-9]+) s\d+", what):
            want[z] = want.get(z, 0) + 1
        have = _pictures(key)
        short = {z: (n, have.get(z, 0)) for z, n in want.items() if have.get(z, 0) < n}
        if not short:
            return f"rooms {sorted(want)} have at least Platinum's people"
    return None


def _rule(key, kind, what):
    for r in D["rules"]:
        if r["area"] in ("*", key) and r["kind"] == kind and any(what.startswith(w) for w in r["what"]):
            return r
    return None


kept = left = found = 0
_left_lines = []
for r in res:
    bad = []
    for kind, what in r["gaps"]:
        how = _in_game(r["key"], kind, what)
        if how:
            found += 1
            continue
        rule = _rule(r["key"], kind, what)
        if rule and rule.get("left"):
            left += 1
            _left_lines.append(f"{r['key']}: [{kind}] {what[:140]} - {rule['why']}")
        elif rule:
            kept += 1
        else:
            bad.append((kind, what))
    for kind, what in bad:
        check(False, f"{r['key']}: [{kind}] {what[:300]}")
    if not bad:
        print(f"   ok  {r['key']}: as Platinum" + (f" ({len(r['gaps'])} gaps sorted)" if r["gaps"] else ""))
for ln in _left_lines:
    print("   LEFT " + ln)
check(len(res) >= 80, f"scanon read {len(res)} Sinnoh areas")
print(f"   ..  scanon: {sum(len(r['gaps']) for r in res)} gaps in {len(res)} areas - {found} in the game by our own names, "
      f"{kept} agreed differences, {left} known leftovers, {len(fails)} unsorted")

print(f"##### {len(fails)} failures")
