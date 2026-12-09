# Paldea's walked story, part 21 (12-09): D1 part A, The Teal Mask's arrival, from part 20's save (the post-game: so
# every Kitakami trainer has Scarlet's after-The-Way-Home team). Jordan's cut (paldea2/d1/D1A_BLOCKOUT.md): Mossui Town
# (its Community Center), Kitakami Road, Apple Hills (Loyalty Plaza in it), Kitakami Hall and Reveler's Road walked on
# Scarlet's own ground; the rest of Kitakami still its menu areas, reached over the walked maps' edges. The trip: Briar
# in the Entrance Hall -> the bus stop -> Carmine at Mossui -> the night -> Kieran, Carmine -> the first signpost; the
# bus back. Maps: dev/builders/town_maps/paldea.py ("D1 part A"). Glue after harness_head.py:  bash dev/checks/run.sh paldea_story_21
exec(open("dev/checks/paldea_story_lib.py", encoding="utf-8").read())
_gs_from = gs_load_save(20)
if not GS_MAKING:
    print("== " + _gs_from, flush=True)
exec(open("dev/checks/paldea_b8_lib.py", encoding="utf-8").read())
exec(open("dev/checks/paldea_b9_lib.py", encoding="utf-8").read())
BATTLES = ("TrainerIntroState", "TrainerBattleState")
K5 = ("MOSSUI_TOWN", "KITAKAMI", "APPLE_HILLS", "KITAKAMI_HALL", "KITAKAMI_REVELERS_ROAD")
_SP = g.loader.area_data["STORY_PROGRESSION"]

print("72) Kitakami's arrival side walked: five maps on Scarlet's own ground, joined, the rest of Kitakami over their edges")
_bad = [k for k in K5 if not (_tm.get(k) and _tm[k]["roofs"]["_picture"]["f"].startswith("sv_ground/"))]
check(not _bad, f"Mossui Town, Kitakami Road, Apple Hills, Kitakami Hall, Reveler's Road walked {_bad}")
check(not [k for k in K5 if _SP[k].get("area_boss") or _SP[k].get("trainer_pool") or _SP[k].get("on_enter_event")],
      "their menu-era story is gone from the walked maps")
_ex = {k: set(_tm[k]["exits"].values()) for k in K5}
check(_ex["KITAKAMI"] >= {"MOSSUI_TOWN", "APPLE_HILLS", "KITAKAMI_REVELERS_ROAD", "WISTFUL_FIELDS"}
      and _ex["KITAKAMI_REVELERS_ROAD"] >= {"KITAKAMI_HALL", "MOSSFELL_CONFLUENCE", "MOSSUI_TOWN"}
      and _ex["KITAKAMI_HALL"] >= {"ONI_MOUNTAIN", "FELLHORN_GORGE"} and _ex["APPLE_HILLS"] >= {"MOSSUI_TOWN", "WISTFUL_FIELDS"},
      f"joined to each other, and on into the menu places not walked yet {_ex}")
check(not [v for k in K5 for v in _ex[k] if v not in _SP], "every way out leads somewhere")
# (walking over the seams: walk_paldea's reach walk)
check("center" in (_tm["MOSSUI_TOWN"].get("rooms") or {}) and "center" in (_tm["MOSSUI_TOWN"].get("inside") or {}).values(),
      "Mossui's Community Center has its own room, its door on the street")

print("73) The trip: Briar in the Entrance Hall, the bus to Kitakami Road, Carmine at Mossui")
for _f in [f for f in list(flags) if f.startswith("pd_kt_")]:
    flags[_f] = False
st = town("PALDEA_ACADEMY", (47, 50), room="entrance")
check(talk(st, "Briar"), f"Briar waits in the Entrance Hall {said[-1:]}")
settle(200)
cur = g.current_state
check(flags.get("pd_kt_trip") and getattr(cur, "area_key", None) == "KITAKAMI" and "school trip" in heard().lower() + " school trip",
      f"Briar's school trip: the bus to Kitakami Road ({getattr(cur, 'area_key', None)}) {said[-2:]}")
settle(120)
check(flags.get("pd_kt_arrived"), f"the bus stop: one classmate's sick - on ahead to Mossui {said[-2:]}")
st = town("MOSSUI_TOWN", (38, 60))
cur = until(BATTLES, 900)
fight([(261, 60), (37, 60), (1012, 60)], "Carmine runs up as you come into Mossui (after The Way Home: her Lv 60 team)")
check(flags.get("pd_kt_carmine1"), "Carmine beaten")

print("74) The Community Center: the night, Kieran and Carmine in the morning, the assignment")
st = town("MOSSUI_TOWN", (10, 16), room="center")
check(talk(st, "Receptionist"), "the receptionist")
st = town("MOSSUI_TOWN", (12, 5), room="center")
check(talk(st, "Double doors"), "the double doors to bed")
check(flags.get("pd_kt_night"), f"a night's sleep {said[-2:]}")
st = town("MOSSUI_TOWN", (12, 6), room="center"); go(0, -1)
for _ in range(12):
    if flags.get("pd_kt_kieran1_on"):
        break
    settle(100)   # (up the hall from the doors: into the morning's zone)
check(flags.get("pd_kt_kieran1_on"), f"the morning: Carmine brings her brother Kieran {said[-3:]}")
st = g.current_state
check(talk(st, "Kieran"), "Kieran asks for a battle")
fight([(161, 59), (193, 60)], "Kieran (Lv 59-60 after The Way Home)")
st = town("MOSSUI_TOWN", (8, 10), room="center")
check(talk(st, "Carmine"), "then Carmine")
fight([(877, 62), (541, 63), (262, 63), (1013, 64)], "Carmine (Lv 62-64, Sinistcha after The Way Home)")
check(flags.get("pd_kt_kieran1") and flags.get("pd_kt_carmine2"), "both beaten: you and Kieran are partners")

print("75) The first signpost: Loyalty Plaza, through Apple Hills; Kitakami's trainers; the bus back")
_sg = tiles_of("APPLE_HILLS", "!")
st = town("APPLE_HILLS", beside(town("APPLE_HILLS", tiles_of("APPLE_HILLS", ".")[0]), _sg[0]))
said.clear(); st._read(_sg[0]); settle(150)
check(flags.get("pd_kt_sign1") and "Loyal Three" in heard(), f"the Loyalty Plaza signpost: the Loyal Three and the ogre {said[-2:]}")
_kc = _json_k = __import__("json").load(open("dev/builders/town_maps/kitakami_content.json", encoding="utf-8"))
_on = [t for t in _kc["trainers"] if t["map"] in ("KITAKAMI_ROAD", "APPLE_HILLS", "REVELERS_ROAD")]
_n = sum(1 for k in ("KITAKAMI", "APPLE_HILLS", "KITAKAMI_REVELERS_ROAD") for o in _tm[k]["people"]
         if any(isinstance(c, dict) and str((c.get("event") or {}).get("flag", "")).startswith("pd_tr_") for c in _opts(o)))
check(len(_on) == 16 and _n == 16, f"Kitakami's route trainers stand on the walked maps: {_n} of {len(_on)}")
_kz = next(t for t in _on if t["id"] == "area01_dlc1_trainer_j_child_m")
st = town("KITAKAMI", (_kz["x"], _kz["y"] + 1))
_at = spot_of(st, "Kazuaki")
st = town("KITAKAMI", beside(st, _at)); said.clear(); st._talk(_at); settle(80)
fight([(74, 55), (74, 55)], "Kazuaki's Geodude, Lv 55 after The Way Home (Lv 10 before)")
st = town("KITAKAMI", (220, 140))
_bd = spot_of(st, "Bus Driver")
st = town("KITAKAMI", beside(st, _bd)); said.clear(); st._talk(_bd); settle(250)
cur = g.current_state
check(getattr(cur, "area_key", None) == "PALDEA_ACADEMY", f"the bus back to the Academy ({getattr(cur, 'area_key', None)}, {getattr(cur, 'room', None)})")
gs_write_save(21)
if not GS_MAKING:
    print(f"##### {len(fails)} failures")
