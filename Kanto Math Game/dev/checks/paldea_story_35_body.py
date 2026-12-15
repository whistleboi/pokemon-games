# Paldea's walked story, part 35 (12-10): D4 part D, The Indigo Disk's end, from part 27's save - a side part like 28-34, it
# writes no save. The crystal chamber: Kieran wakes Terapagos and catches it; his battle with it (twice its HP); Briar has
# him Terastallize it, it goes berserk in its Stellar Form and you and Carmine battle it (four times its HP, no heal between);
# you catch it. Back at Blueberry: your dorm, then Briar's book in Classroom 1-4 (and someone at the front gate - D5). The
# menu-era Terapagos and "Briar's Expedition" gone; the Journal's three Indigo Disk missions.
# Maps: dev/builders/town_maps/paldea.py ("D4 part D"). Glue after harness_head.py:  bash dev/checks/run.sh paldea_story_35
exec(open("dev/checks/paldea_story_lib.py", encoding="utf-8").read())
_gs_from = gs_load_save(27)
if not GS_MAKING:
    print("== " + _gs_from, flush=True)
exec(open("dev/checks/paldea_b8_lib.py", encoding="utf-8").read())
exec(open("dev/checks/paldea_b9_lib.py", encoding="utf-8").read())
import json
import time as _tm35
_t0 = [_tm35.time()]


def lap(name):
    if not GS_MAKING:
        print(f"   ({name}: {_tm35.time() - _t0[0]:.0f} s)", flush=True)
    _t0[0] = _tm35.time()


PLAZA, UL, UC, LAB = "TERARIUM_CENTRAL_PLAZA", "UNDERDEPTHS_LOWER", "UNDERDEPTHS_CHAMBER", "PALDEA_ZERO_LAB"
for _f in [f for f in list(flags) if f.startswith("pd_ud_")]:
    flags.pop(_f, None)
for _f in ("pd_kt_done", "beat_paldea_champion", "pd_bb_flown", "pd_bb_registered", "bb_league_champion", "pd_zero_lab_open",
           "pd_zero_lab_talk", "pd_ud_brief", "pd_ud_trip", "pd_ud_lab", "pd_ud_open", "pd_ud_notes", "pd_ud_gem_a", "pd_ud_gem_b",
           "pd_ud_gem_c", "pd_ud_gem_d", "pd_ud_gem_e"):
    flags[_f] = True
_JM = {m["id"]: m for m in g.loader.area_data["JOURNAL_MISSIONS"]}
STEP = {s["done"]: s for s in _JM["indigo_m2"]["steps"]}


def has_tp():
    return [p for p in list(story.player_team) + list(getattr(story, "pc_pokemon", []) or []) if p is not None and int(p.id) == 1024]


def foe_of(cur):
    b = cur
    for _ in range(3):
        if type(b).__name__ == "TrainerIntroState" and getattr(b, "next_state", None) is not None:
            b = b.next_state
    return b, [p for p in (getattr(b, "opponent_team", None) or []) if p is not None]


print("121) the crystal chamber: Kieran wakes Terapagos and catches it with his Master Ball")
check(not has_tp(), "no Terapagos yet")
_door = tuple(STEP["pd_ud_found"]["at"])
st = town(UC, _door); settle(500)
check(flags.get("pd_ud_found") and "Master Ball" in heard() and "Terapagos" in heard(), f"the chamber's scene {said[-2:]}")
lap("the chamber")

print("122) Kieran's Terapagos (twice its HP); Terastallized, it goes berserk: you and Carmine against its Stellar Form")
_k = tuple(STEP["pd_ud_kieran"]["at"])
st = town(UC, beside(town(UC, _k), _k)); settle(30)
check(talk(st, "Kieran"), f"Kieran: battle me {said[-1:]}")
cur = until(BATTLES, 900)
b, foes = foe_of(cur)
check(team_of(cur) == [(1024, 85)] and foes and foes[0].__dict__.get("_hp_mult") == 2,
      f"Kieran's Terapagos Lv 85 at twice its HP ({team_of(cur)} {foes and foes[0].__dict__.get('_hp_mult')})")
_hp = [p.current_hp for p in story.player_team if p]
if type(cur).__name__ in BATTLES:
    win(cur)
check(flags.get("pd_ud_kieran"), "Kieran beaten")
cur = until(BATTLES, 1500)   # (F8 12-12: straight on into it)
check("Stellar Form" in heard(), f"Briar: Terastallize it! - it goes berserk {said[-2:]}")
b, foes = foe_of(cur)
_pt = [int(p.id) for p in (getattr(b, "partner_team", None) or []) if p is not None]
check(type(b).__name__ == "DoubleBattleState" and _pt == [1013] and getattr(b, "partner_name", "") == "Carmine",
      f"a double with Carmine's Sinistcha ({type(b).__name__}, {getattr(b, 'partner_name', None)} {_pt})")
check(foes and int(foes[0].id) == 1024 and foes[0].level == 85 and foes[0].__dict__.get("_hp_mult") == 4
      and str(getattr(foes[0], "tera_type", "")).upper() == "STELLAR",
      f"Stellar Form Terapagos, four times its HP ({foes and (foes[0].id, foes[0].level, foes[0].__dict__.get('_hp_mult'))})")
check([p.current_hp for p in story.player_team if p] == _hp or not any(_hp), "no heal between the two battles")
if type(cur).__name__ in BATTLES:
    win(cur)
settle(600)
check(flags.get("pd_ud_stellar") and flags.get("pd_ud_terapagos") and has_tp(), f"Terapagos caught {said[-3:]}")
_tp = has_tp()[0] if has_tp() else None
check(_tp is not None and _tp.level == 85 and not getattr(_tp, "shiny", False), "Lv 85, never Shiny")
lap("the battles")

print("123) home to Blueberry: your dorm, then Briar's book in Classroom 1-4")
settle(300)
cur = g.current_state
check(flags.get("pd_ud_rested") and getattr(cur, "room", None) == "dorm_1", f"your dorm room ({getattr(cur, 'area_key', None)}, {getattr(cur, 'room', None)}) {said[-1:]}")
st = town(PLAZA, tuple(_tm[PLAZA]["rooms"]["class_1"]["landings"][0]), room="class_1"); settle(500)
check(flags.get("pd_ud_done") and "book" in heard() and "front gate" in heard(), f"Briar's book; Stellar Pokemon in the Terarium; a man at the front gate {said[-2:]}")
lap("Blueberry")

print("123b) the second book (F12 12-14, as in Scarlet): Briar's book to the Professor by the pool; Arven; the hall's shelf")
_bk = "VIOLET_BOOK" if flags.get("paldea_version") == "VIOLET" else "SCARLET_BOOK"
_had = story.inventory.get(_bk, 0)
story.inventory[_bk] = 0   # (the first copy went into the time machine)
check(story.inventory.get("BRIARS_BOOK", 0) == 1, f"Briar's book in your Bag {story.inventory.get('BRIARS_BOOK')}")
st = town(UL, open_tile(UL)); settle(10)
_pk = spot_of(st, "Professor")
if _pk:
    st = town(UL, beside(st, _pk)); settle(30); said.clear(); st._talk(_pk); settle(150)
check(_pk and flags.get("pd_ud_book_swap") and story.inventory.get(_bk, 0) == 1 and not story.inventory.get("BRIARS_BOOK"),
      f"the Professor by the pool trades the {_bk} for Briar's book {said[:1]}")
_cafe = tiles_of("PALDEA_ACADEMY", ".", "cafeteria")[0]
st = town("PALDEA_ACADEMY", _cafe, room="cafeteria"); settle(10)
_ak = spot_of(st, "Arven")
if _ak:
    st = town("PALDEA_ACADEMY", beside(st, _ak), room="cafeteria"); settle(30); said.clear(); st._talk(_ak); settle(150)
check(flags.get("pd_ud_book_arven") and "sandwiches" in heard().lower(), f"Arven in the Cafeteria sees the book {said[-1:]}")
st = town("PALDEA_ACADEMY", (50, 54), room="entrance"); settle(20)
said.clear(); st._talk((50, 55)) if (50, 55) in st.people else None; settle(200)
check("titans" in heard().lower() and "crystal" in heard().lower(), f"the Entrance Hall's copy on the shelf by the doors {said[:1]}")
story.inventory[_bk] = _had
lap("the second book")

print("124) the menu-era Terapagos and expedition gone; the Journal's Indigo Disk missions")
_deep = _tm[LAB]["rooms"]["deep"]
check(not any(c.get("text") == "Terapagos" for o in _deep["people"] for c in _opts(o) if isinstance(c, dict)), "no Terapagos in the lab's deep room")
_bb = g.loader.area_data["STORY_PROGRESSION"].get("BLUEBERRY_ACADEMY") or {}
check(not any(o.get("text") == "Briar's Expedition" for o in _bb.get("explore_options") or []), "no 'Briar's Expedition' menu button")
check([_JM[k]["completed_flag"] for k in ("indigo_m0", "indigo_m1", "indigo_m2")] == ["bb_league_champion", "pd_ud_gem_d", "pd_ud_done"]
      and _JM["indigo_m1"]["condition"]["flag"] == "bb_league_champion" and _JM["indigo_m2"]["condition"]["flag"] == "pd_ud_gem_d",
      "the three missions follow on: Blueberry Academy, The Hidden Treasure, Terapagos")
check(all(flags.get(s["done"]) for s in _JM["indigo_m2"]["steps"]), "every Terapagos step done")
lap("the menus")
if not GS_MAKING:
    print(f"##### {len(fails)} failures")
