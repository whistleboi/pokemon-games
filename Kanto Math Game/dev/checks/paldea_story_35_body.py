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

print("123b) the second book (F12 12-14, as in Scarlet): Briar's book to the Professor at Kitakami's Crystal Pool (12-17); Arven; the hall's shelf")
_bk = "VIOLET_BOOK" if flags.get("paldea_version") == "VIOLET" else "SCARLET_BOOK"
_had = story.inventory.get(_bk, 0)
story.inventory[_bk] = 0   # (the first copy went into the time machine)
check(story.inventory.get("BRIARS_BOOK", 0) == 1, f"Briar's book in your Bag {story.inventory.get('BRIARS_BOOK')}")
flags["pd_rift_met"] = True   # (the rift's own scene right after it: paldea_rift)
check(spot_of(town(UL, open_tile(UL)), "Professor") is None, "nobody by the Underdepths' pool any more")
said.clear(); st = town("INFERNAL_PASS", (193, 139)); settle(700)
flags.pop("pd_rift_met", None)
check(flags.get("pd_ud_book_swap") and story.inventory.get(_bk, 0) == 1 and not story.inventory.get("BRIARS_BOOK"),
      f"the Professor in the mist trades the {_bk} for Briar's book {said[:1]}")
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

# ---- G2 (12-14): the dex rewards - Jacq's milestones and Shiny Charm, the three diplomas, the Glimmering Charm (Bulbapedia's
#      Jacq, Diploma and Glimmering Charm pages), and the Kitakami and Blueberry Pokedexes as tabs of their own
from src.world import paldea_dex as _pdx, paldea_raids as _prd
from src.states.systems.pokedex import PokedexState as _PS
_tmj = json.load(open("assets/data/town_maps.json", encoding="utf-8"))


def _opts_of(m):
    for o in m.get("people") or []:
        for c in (o if isinstance(o, list) else [o]):
            if isinstance(c, dict):
                yield c
    for r in (m.get("rooms") or {}).values():
        yield from _opts_of(r)


_rw = {(c.get("event") or {}).get("rewards"): c["text"] for k in ("PALDEA_ACADEMY", "KITAKAMI_REVELERS_ROAD", PLAZA)
       for c in _opts_of(_tmj.get(k) or {}) if (c.get("event") or {}).get("world") == "paldea_dex"}
check(_rw == {"paldea": "Mr. Jacq", "kitakami": "Jacq", "blueberry": "Director Cyrano"},
      f"Jacq in the Homeroom, Jacq on Reveler's Road, Cyrano by Blueberry's doors {_rw}")
_dex0, _inv0 = dict(g.data.data.get("pokedex") or {}), dict(story.inventory)
_heard35 = []
_st35 = type("S", (), {"game": g})()


def _dexed(ids):
    g.data.data["pokedex"] = {str(i): {"id": i} for i in ids}


def _ask(which):
    _heard35.clear()
    _pdx.event(_st35, {"world": "paldea_dex", "rewards": which}, [], lambda l: _heard35.extend(l))
    return " ".join(_heard35)


for _k in ("TM057", "ULTRA_BALL", "QUICK_BALL", "SHINY_CHARM", "PALDEA_DIPLOMA", "KITAKAMI_DIPLOMA", "BLUEBERRY_DIPLOMA", "GLIMMERING_CHARM"):
    story.inventory.pop(_k, None)
for _f in ("pd_dex_30", "pd_dex_100", "pd_dex_200", "pd_dex_400", "pd_dex_kitakami", "pd_dex_blueberry"):
    flags.pop(_f, None)
_pd = _pdx.paldea_dex(story)
_dexed(_pd[:29])
check("29 of 400" in _ask("paldea") and "TM057" not in story.inventory, "Jacq: 29 Pokemon, nothing yet - he says how many")
_dexed(_pd[:150])
_ask("paldea")
check(story.inventory.get("TM057") == 1 and story.inventory.get("ULTRA_BALL", 0) >= 20 and "QUICK_BALL" not in story.inventory,
      "...at 150: TM057 (False Swipe) and 20 Ultra Balls, not yet the Quick Balls")
_dexed(_pd)
_ask("paldea")
check(story.inventory.get("QUICK_BALL") == 20 and story.inventory.get("SHINY_CHARM") and story.inventory.get("PALDEA_DIPLOMA"),
      "...all 400: 20 Quick Balls, the Shiny Charm and the Paldea diploma")
_dexed(_pdx.kitakami_dex(story)[:-1])
check("199 of 200" in _ask("kitakami") and "GLIMMERING_CHARM" not in story.inventory, "Kitakami: one short, no charm")
_dexed(_pdx.kitakami_dex(story))
_ask("kitakami")
check(story.inventory.get("KITAKAMI_DIPLOMA") and story.inventory.get("GLIMMERING_CHARM"), "...all 200: its diploma and the Glimmering Charm")
_dexed([p for p in _pdx.blueberry_dex(story) if p not in (1009, 1010, 1025)])
_ask("blueberry")
check(story.inventory.get("BLUEBERRY_DIPLOMA"), "Blueberry: all but Walking Wake, Iron Leaves and Pecharunt - Cyrano's diploma")
_boss = type("B", (), {"tera_row": {"star": 5, "fixed": None, "lottery": None}, "tera_type": "FIRE"})()
check(dict(((a, b), n) for a, b, n in _prd.rewards(g, _boss)).get(("item", "FIRE_TERA_SHARD")) == 10,
      "the Glimmering Charm: a 5-star raid's 10 extra Tera Shards of its type")
flags["pd_kt_arrived"] = flags["pd_bb_flown"] = True
_ps = _PS.__new__(_PS); _ps.game = g
_vw = _ps.dex_views()
check(_vw.index("KITAKAMI") == _vw.index("PALDEA") + 1 and _vw.index("BLUEBERRY") == _vw.index("PALDEA") + 2,
      f"the Pokedex: Kitakami's and Blueberry's tabs after Paldea's {_vw}")
_ps.dex_view = "BLUEBERRY"
check(len(_ps.normal_dex_ids({}, [])) == len(_pdx.blueberry_dex(story)) and _ps.view_title("KITAKAMI") == "Kitakami Pok\u00e9dex",
      "...each its own list and name")
g.data.data["pokedex"] = _dex0
story.inventory.clear(); story.inventory.update(_inv0)
lap("the dex rewards")

# G5 (12-14): Porto Marinada's daily auction, walked: talk to venue 1's auctioneer and keep raising till the lot is yours;
# the venue's sold for the day after. The Blueberry Cafeteria's menu in BP.
from src.world import paldea_auction as _au
PM5 = "PALDEA_PORTO_MARINADA"
flags["pd_kofu_test"] = True
flags.pop("pd_auction_1", None)
story.money = 10 ** 7
st = town(PM5, open_tile(PM5)); settle(10)
_ak = next((k for k, o in st.people.items() for c in _opts(o) if isinstance(c, dict)
            and (c.get("event") or {}).get("world") == "paldea_auction" and c["event"].get("venue") == 1), None)
_lot = _au.lot(1)
_inv_before = story.inventory.get(_lot["item"], 0) if _lot["item"] != "POKE_BALLS" else getattr(story, "balls_left", 0)
_m_before = story.money
if _ak:
    st = town(PM5, beside(st, _ak)); settle(30); said.clear(); st._talk(_ak); settle(150)
_rounds = 0
for _ in range(60):
    for _w in range(300):
        if type(g.current_state).__name__ == "PickListState" or flags.get("pd_auction_1"):
            break
        settle(1)
    if flags.get("pd_auction_1"):
        break
    _ch = [v for _l, v in g.current_state.choices if isinstance(v, int)]
    g.current_state.pick(max(_ch)); settle(80); _rounds += 1
settle(200)
_got = (story.inventory.get(_lot["item"], 0) if _lot["item"] != "POKE_BALLS" else getattr(story, "balls_left", 0)) - _inv_before
check(_ak and flags.get("pd_auction_1") == _au.today() and _got == _lot["qty"] and story.money < _m_before,
      f"the auction: {_lot['item']} x{_lot['qty']} won after {_rounds} bids for ${_m_before - story.money:,} {said[-2:]}")
said.clear(); st._talk(_ak); settle(150)
check("sold" in heard().lower(), f"...and that venue's sold for today {said[-1:]}")
_cafe5 = tiles_of(PLAZA, ".", "cafe")[0]
st = town(PLAZA, _cafe5, room="cafe"); settle(10)
_ck = spot_of(st, "Cafeteria Cook")
flags["battle_points"] = 200
if _ck:
    st = town(PLAZA, beside(st, _ck), room="cafe"); settle(30); said.clear(); st._talk(_ck); settle(150)
_rows5 = [l for l, _v in getattr(g.current_state, "choices", [])]
picks(2); settle(100)
picks(True); settle(100)   # (its powers shown first: yes, that one - the menus of 12-15)
check(len(_rows5) == 4 and "BP" in _rows5[0] and flags.get("battle_points") == 150 and (story.meal or {}).get("dish") == "Academy Fries",
      f"the Blueberry Cafeteria's cook: Academy Fries for 50 BP {_rows5[2:3]}")
lap("the auction and the cafeteria")

# G11 (12-15): Synclaire's Synchro Machine - you walk the Terarium as your lead Pokemon
from src.world import paldea_synchro as _syn
st = town(PLAZA, open_tile(PLAZA)); settle(10)
_sk = spot_of(st, "Synclaire")
if _sk:
    st = town(PLAZA, beside(st, _sk)); settle(30); said.clear(); st._talk(_sk); settle(150)
check(_sk and story.inventory.get("SYNCHRO_MACHINE") == 1 and "Synchro Machine" in heard(), f"Synclaire's trial: the Synchro Machine {said[-1:]}")
_me0 = st._player_img()
_line = _syn.toggle(story); settle(10)
_me1 = st._player_img()
check(_syn.on(st) and st.follower() is None and _me1 is not None and _me1.get_size() != getattr(_me0, "get_size", lambda: None)(),
      f"synced: you're your lead, nobody behind you ({_line})")
_syn.toggle(story)
check(not _syn.on(st) and st.follower() is not None, "and back to yourself")
lap("the Synchro Machine")
if not GS_MAKING:
    print(f"##### {len(fails)} failures")
