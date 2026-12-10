# Paldea's walked story, part 37 (12-10): D5 part B, the mochi spreads, from part 27's save - a side part like 28-36, it
# writes no save. Outside with Kieran: the orchard workers Aya and Shige (a double, Kieran beside you - his epilogue team);
# Kitakami Hall: the grandparents (a double); Peachy's: Pecharunt shows itself, Arven and Penny possessed (a double); the
# optional possessed villagers around Mossui (ours, Jordan 12-10); the Journal's Mochi Mayhem steps so far.
# Maps: dev/builders/town_maps/paldea.py ("D5 part B"). Glue after harness_head.py:  bash dev/checks/run.sh paldea_story_37
exec(open("dev/checks/paldea_story_lib.py", encoding="utf-8").read())
_gs_from = gs_load_save(27)
if not GS_MAKING:
    print("== " + _gs_from, flush=True)
exec(open("dev/checks/paldea_b8_lib.py", encoding="utf-8").read())
exec(open("dev/checks/paldea_b9_lib.py", encoding="utf-8").read())
import time as _tm37
_t0 = [_tm37.time()]


def lap(name):
    if not GS_MAKING:
        print(f"   ({name}: {_tm37.time() - _t0[0]:.0f} s)", flush=True)
    _t0[0] = _tm37.time()


MT, KH = "MOSSUI_TOWN", "KITAKAMI_HALL"
for _f in [f for f in list(flags) if f.startswith("pd_mochi_")]:
    flags.pop(_f, None)
for _f in ("pd_kt_done", "beat_paldea_champion", "bb_league_champion", "pd_ud_done", "pd_ace_won", "pd_kt_carmine2", "pd_kt_festival",
           "pd_mochi_berry", "pd_mochi_start", "pd_mochi_party", "pd_mochi_trip", "pd_mochi_arrived", "pd_mochi_meet",
           "pd_mochi_result", "pd_mochi_carmine", "pd_mochi_night", "pd_mochi_remote"):
    flags[_f] = True
_JM = {m["id"]: m for m in g.loader.area_data["JOURNAL_MISSIONS"]}
STEP = {s["done"]: s for s in _JM["indigo_m3"]["steps"]}
KIERAN_TEAM = [62, 149, 861, 474, 727, 1019]


def shown(st, name):
    return [k for k, o in st.people.items() for c in (o.get("any") or [o]) if isinstance(c, dict) and c.get("text") == name and st._shown(c)]


def won_lines(area, label):
    """The battle's player_won lines (said at the battle's end, which win() skips), from the built map."""
    for o in _tm[area]["people"]:
        for c in (o if isinstance(o, list) else (o.get("any") or [o])):
            if isinstance(c, dict) and c.get("text") == label and (c.get("event") or {}).get("battle"):
                return " ".join(c["event"]["battle"].get("dialogue", {}).get("player_won") or [])
    return ""


def tag(st, label, want_foes, what):
    """Talk to label: a tag double, Kieran's team beside you, these foes; won."""
    check(talk(st, label), f"{label}: {said[-1:]}")
    cur = until(BATTLES, 900)
    b = cur
    for _ in range(3):
        if type(b).__name__ == "TrainerIntroState" and getattr(b, "next_state", None) is not None:
            b = b.next_state
    foes = sorted(int(p.id) for p in (getattr(b, "opponent_team", None) or []) if p is not None)
    pt = [int(p.id) for p in (getattr(b, "partner_team", None) or []) if p is not None]
    check(type(b).__name__ == "DoubleBattleState" and getattr(b, "partner_name", "") == "Kieran" and pt == KIERAN_TEAM
          and foes == sorted(want_foes), f"{what}: a double with Kieran beside you ({type(b).__name__}, {pt}, foes {foes})")
    if type(cur).__name__ in BATTLES:
        win(cur)
    settle(100)


print("132) outside with Kieran: the orchard workers - a double, Kieran beside you; he patches you up")
_w = tuple(STEP["pd_mochi_workers"]["at"])
st = town(MT, beside(town(MT, _w), _w)); settle(400)
check(flags.get("pd_mochi_out"), f"Kieran: those two from the orchard {said[-1:]}")
st = town(MT, beside(town(MT, _w), _w)); settle(30)
tag(st, "Aya", [758, 71, 168, 164], "Aya and Shige")
check(flags.get("pd_mochi_workers") and "Kitakami Hall" in won_lines(MT, "Aya") and "patch your team up" in won_lines(MT, "Aya"),
      "the workers asleep; Kieran patches you up; Nemona went towards Kitakami Hall")
_kh = [k for k, o in town(MT, open_tile(MT)).people.items() for c in (o.get("any") or [o])
       if isinstance(c, dict) and c.get("text") == "Kieran" and (c.get("event") or {}).get("heal") and g.current_state._shown(c)]
check(len(_kh) == 1, "Kieran heals your team")
lap("the workers")

print("133) Kitakami Hall: Grandma's mochi - a double against the grandparents")
_g = tuple(STEP["pd_mochi_grand"]["at"])
st = town(KH, beside(town(KH, _g), _g)); settle(500)
check(flags.get("pd_mochi_grand_on") and "Grandpa" in heard() and "purple" in heard(), f"Grandpa eats the mochi {said[-2:]}")
st = town(KH, beside(town(KH, _g), _g)); settle(30)
tag(st, "Grandma", [609, 473, 24, 110], "Hideko and Yukito")
check(flags.get("pd_mochi_grand") and "Peachy" in won_lines(KH, "Grandma"), "Arven's call: back to Peachy's")
lap("the Hall")

print("134) Peachy's: Pecharunt; Arven and Penny eat the mochi - a double against them")
_a = tuple(STEP["pd_mochi_friends"]["at"])
st = town(MT, beside(town(MT, _a), _a)); settle(500)
check(flags.get("pd_mochi_peach") and "Pecharunt" in heard(), f"Pecharunt over the stand {said[-2:]}")
st = town(MT, beside(town(MT, _a), _a)); settle(30)
tag(st, "Arven", [820, 91, 943, 197, 470, 700], "Arven and Penny")
check(flags.get("pd_mochi_friends") and "Loyalty Plaza" in won_lines(MT, "Arven"), "Pecharunt fled towards Loyalty Plaza")
lap("Peachy's")

print("135) the possessed villagers around Mossui (ours): out only that night; one battled")
st = town(MT, open_tile(MT)); settle(10)
_vs = [n for n in ("Farmer Masao", "Villager Chiyo", "Villager Genta", "Villager Hana", "Villager Tetsu") if shown(st, n)]
check(len(_vs) == 5, f"five of them out tonight ({_vs})")
_tmc = _tm[MT]
_ns = [(x, y) for y, r in enumerate(_tmc["art"]) for x, c in enumerate(r) if c == "N"]
_at = next(t for t, o in zip(_ns, _tmc["people"]) if any(isinstance(c, dict) and c.get("text") == "Villager Chiyo" for c in (o if isinstance(o, list) else (o.get("any") or [o]))))
st = town(MT, beside(st, _at)); settle(30)
check(talk(st, "Villager Chiyo"), "Villager Chiyo: mochi...")
cur = until(BATTLES, 900)
check(team_of(cur) == [(24, 76), (262, 76), (38, 77)], f"her team ({team_of(cur)})")
if type(cur).__name__ in BATTLES:
    win(cur)
check(flags.get("pd_mochi_v_chiyo"), "Chiyo beaten")
lap("the villagers")

print("136) the Journal: Mochi Mayhem, D5-A and D5-B's steps")
_ab = _JM["indigo_m3"]["steps"][:9]   # (D5-A's six and D5-B's three; D5-C adds the rest)
check([s["done"] for s in _ab][6:] == ["pd_mochi_workers", "pd_mochi_grand", "pd_mochi_friends"] and all(flags.get(s["done"]) for s in _ab),
      f"the first nine steps, all done ({[s['done'] for s in _ab if not flags.get(s['done'])]})")
if not GS_MAKING:
    print(f"##### {len(fails)} failures")
