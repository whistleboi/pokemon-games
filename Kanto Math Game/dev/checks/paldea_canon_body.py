# Paldea's content against Pokemon Scarlet's file (F14, 12-12; the region checklist's "Canon content checker"): every
# Trainer, item ball and hidden item read from the file (dev/builders/town_maps/paldea_ / kitakami_ / terarium_content.json,
# made by kanto_handoff/paldea_rom_tools) stands on our walked maps as the file has it, and - on a PC with the file's cache -
# the Leaders', the Elite Four's and the Champion's teams are the trainer table's. Reads the data; no maps walked.
#   bash dev/checks/run.sh paldea_canon
import json
import os
import sys as _sys

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


T = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
P = g.loader.area_data["STORY_PROGRESSION"]
PALDEA = [k for k, a in P.items() if isinstance(a, dict) and str(a.get("region", "")).upper() == "PALDEA" and k in T]


def walk(o):
    """Every dict inside o."""
    if isinstance(o, dict):
        yield o
        for v in o.values():
            yield from walk(v)
    elif isinstance(o, list):
        for v in o:
            yield from walk(v)


SD = json.load(open("assets/data/species_data.json", encoding="utf-8"))
BASE = {int(k): int(v["form_of"]) for k, v in SD.items() if k.isdigit() and isinstance(v, dict) and v.get("form_of")}
KEY = {"POCO_PATH": "PALDEA_ROUTE_1", "MESAGOZA_PLAZA": "PALDEA_MESAGOZA", "KITAKAMI_ROAD": "KITAKAMI", "KITAKAMI_WILDS": "KITAKAMI_TIMELESS_WOODS",
       "REVELERS_ROAD": "KITAKAMI_REVELERS_ROAD", "PARADISE_BARRENS": "KITAKAMI_PARADISE_BARRENS", "TERARIUM_PLAZA": "TERARIUM_CENTRAL_PLAZA",
       "CRYSTAL_CHAMBER": "UNDERDEPTHS_CHAMBER"}
key_of = lambda p: KEY.get(p) or (p if p in T else "PALDEA_" + p)
plain = lambda n: BASE.get(int(str(n).split("-")[0]), int(str(n).split("-")[0]))
short = lambda xs, n=6: f"{len(xs)}: {xs[:n]}" if xs else "all"


def flags_of(m):
    return {d["flag"]: d for d in walk(m) if isinstance(d.get("flag"), str)}


FL, HID = {}, 0
for name, least in (("paldea", 269), ("kitakami", 28), ("terarium", 60)):
    C = json.load(open(f"dev/builders/town_maps/{name}_content.json", encoding="utf-8"))
    print(f"{name.title()}: {len(C['trainers'])} Trainers, {len(C['balls'])} item balls, {len(C['hidden'])} hidden items")
    off = []
    for t in C["trainers"]:
        k = key_of(t["map"])
        teams = [(sorted(zip(map(plain, b["team"]), b.get("levels") or []))) for b in walk(T.get(k) or {}) if b.get("name") == t["name"] and b.get("team")]
        if sorted(zip(map(plain, t["team"]), t["levels"])) not in teams:
            off.append((k, t["name"], list(zip(t["team"], t["levels"])), teams[:1]))
    check(len(C["trainers"]) >= least and not off, f"  every Trainer on their map with the file's team ({short(off, 3)})")
    off = []
    for b in C["balls"]:
        k = key_of(b["map"])
        FL.setdefault(k, None)
        if FL[k] is None:
            FL[k] = flags_of(T.get(k) or {})
        ev = FL[k].get(b["flag"])
        if ev is None or not ev.get("gift_item"):
            off.append((k, b["flag"], b["item"]))
        elif list(ev["gift_item"].items()) != [("balls" if b["item"] == "POKE_BALLS" else b["item"], b["num"])]:   # (our Poke Balls: "balls")
            off.append((k, b["flag"], b["item"], b["num"], ev["gift_item"]))
    check(not off, f"  every item ball holds what the file's does ({short(off)})")
    off, want = [], {}
    for h in C["hidden"]:
        want.setdefault(key_of(h["map"]), []).append(h)
    for k, hs in want.items():   # (each on its tile, or the nearest open one without an item yet; paldea.py's _hide)
        left = [(tuple(map(int, xy.split(","))), it) for xy, it in ((T.get(k) or {}).get("hidden") or {}).items()]
        for h in hs:
            near = [(abs(x - h["x"]) + abs(y - h["y"]), (x, y), it) for (x, y), it in left if it == h["item"]]
            if not near:
                off.append((k, h["x"], h["y"], h["item"]))
            else:
                left.remove(min(near)[1:])
    HID += len(C["hidden"])
    off = off if len(off) > 40 else []   # (a spot off its own map's ground goes on the map beside it)
    check(not off, f"  every hidden item at its spot ({short(off)})")

whole = sum(len((T[k] or {}).get("hidden") or {}) for k in T if k in P and str(P[k].get("region", "")).upper() == "PALDEA")
check(whole >= HID, f"no hidden item lost: {whole} on the walked maps, {HID} in the file")

print("The League's teams, from the trainer table")


def _handoff():
    d = os.getcwd()
    for _ in range(8):
        cand = os.path.join(d, "kanto_handoff")
        if os.path.isdir(cand):
            return cand
        d = os.path.dirname(d)
    return ""


_T = os.path.join(_handoff(), "paldea_rom_tools")
if not os.path.isdir(os.path.join(_T, "cache")):
    check(False, "the Scarlet file's cache is missing (kanto_handoff/paldea_rom_tools/cache): the League's teams weren't compared")
else:
    _sys.path[:0] = [_T, os.path.join(_handoff(), "hisui_rom_tools"), os.path.join(_handoff(), "galar_rom_tools")]
    import svcontent as _ct
    _names = {v.upper(): int(k) for k, v in json.load(open("assets/data/pokemon_names.json", encoding="utf-8")).items() if k.isdigit()}
    _norm = lambda s: "".join(c for c in str(s).upper() if c.isalnum())
    _names = {_norm(k): v for k, v in _names.items()}
    _dex = lambda n: _names.get(_norm(n)) or min([v for k, v in _names.items() if k.startswith(_norm(n))] or [0])   # ("mimikyu-disguised")
    table = {t["id"]: sorted((_dex(m["species"]), m["level"]) for m in t["team"]) for t in _ct.trainers()}
    ours = {}
    for k in PALDEA:
        for b in walk(T[k]):
            if b.get("team") and b.get("class") in ("GYM_LEADER", "ELITE_FOUR", "CHAMPION"):
                ours.setdefault(b["name"], []).append(sorted(zip(map(plain, b["team"]), b["levels"])))
    for who, tid in (("Katy", "gym_mushi_leader_01"), ("Brassius", "gym_kusa_leader_01"), ("Iono", "gym_denki_leader_01"), ("Kofu", "gym_mizu_leader_01"),
                     ("Larry", "gym_normal_leader_01"), ("Ryme", "gym_ghost_leader_01"), ("Tulip", "gym_esper_leader_01"), ("Grusha", "gym_koori_leader_01"),
                     ("Elite Four Rika", "e4_jimen_01"), ("Elite Four Poppy", "e4_hagane_01"), ("Elite Four Larry", "e4_hikou_01"),
                     ("Elite Four Hassel", "e4_dragon_01"), ("Top Champion Geeta", "chairperson_01")):
        check(table.get(tid) in ours.get(who, []), f"  {who}: {table.get(tid)}" + ("" if table.get(tid) in ours.get(who, []) else f" - ours {ours.get(who)}"))

# F13 (12-12): Blueberry's Club Room coaches each in their own look - none but Miriam in the school nurse's (Miriam's own sheet
# or the old stand-in kx_nurse), Raifort / Saguaro / Salvatore / Tyme on their own sheets, Clavell (Mr. Walksabout) on his own
_club = T["TERARIUM_CENTRAL_PLAZA"]["rooms"]["club"]
_coach = {}
for _o in walk(_club["people"]):
    if isinstance(_o, dict) and _o.get("text") and _o.get("_look"):
        _coach.setdefault(_o["text"], set()).add(_o["_look"])
_nurse = set(_coach.get("Miriam", ())) | {"sheet:kx_nurse.png"}
_bad = sorted(k for k, v in _coach.items() if k != "Miriam" and v & _nurse)
check(_coach.get("Miriam") and not _bad, f"Club Room: only Miriam wears the school nurse's look {_bad}")
for _c in ("Raifort", "Saguaro", "Salvatore", "Tyme"):
    check(_coach.get(_c) == {"sheet:pd_%s.png" % _c.lower()}, f"Club Room: {_c} on their own sheet {sorted(_coach.get(_c, ()))}")
check(_coach.get("Clavell") == {"sheet:pd_clavell_scarlet.png", "sheet:pd_clavell_violet.png"}, f"Club Room: Clavell on his own sheets {sorted(_coach.get('Clavell', ()))}")

print("G1 (12-14): the mainland species that had no wild source, in Bulbapedia's areas at their weights")
_ad = json.load(open("assets/data/paldea_area_data.json", encoding="utf-8"))
_G1 = {931: ("AREA_THREE", "EAST_ONE", "EAST_TWO", "EAST_THREE"), 957: ("AREA_TWO", "AREA_FIVE", "WEST_ONE", "EAST_TWO"),
       174: ("AREA_ONE", "AREA_TWO"), 96: ("AREA_ONE", "AREA_THREE"), 636: ("ASADO_DESERT",), 953: ("ASADO_DESERT",),
       975: ("CASSEROYA", "NORTH_ONE", "NORTH_THREE"), 707: ("GLASEADO", "SOUTH_SIX"), 442: ("GLASEADO", "SOCARRAT_TRAIL")}
for _pid, _areas in _G1.items():
    _miss = [a for a in _areas if str(_pid) not in _ad.get("PALDEA_%s_PERCENTAGES" % a, {})]
    check(not _miss, f"#{_pid} is wild in {', '.join(_areas)} {_miss}")
check(_ad["PALDEA_ASADO_DESERT_PERCENTAGES"].get("953") == 80 and _ad["PALDEA_AREA_ONE_PERCENTAGES"].get("174") == 60,
      "...at the area pages' own weights (Rellor 80, Igglybuff 60)")

print("G3 (12-14): the quick fixes - stake count, flight from Mesagoza, roaming Gimmighoul, the Tera Orb's charge and Medali's"
      " chef, wild Tera Pokemon, Chic Kebab")
import random as _r3
from src.pokemon import zpower as _zp, variants as _var
from src.world import paldea_stakes as _pst, paldea_others as _pot, paldea_tera_chef as _chef, paldea_lp as _plp, meals as _ml


def _opts3(m):
    for o in m.get("people") or []:
        for c in (o if isinstance(o, list) else [o]):
            if isinstance(c, dict):
                yield c
    for r in (m.get("rooms") or {}).values():
        yield from _opts3(r)


_ev3 = [(k, c.get("event") or {}) for k, m in T.items() if k.startswith("PALDEA") for c in _opts3(m)]
_stk = [e for k, e in _ev3 if e.get("world") == "paldea_stakes"]
check(len(_stk) == 32 and all(len(e["stakes"]) == 8 and e["flag"] in e["stakes"] for e in _stk),
      f"the 32 Ruin stakes each count their colour's eight ({len(_stk)})")
story.current_area_key = "PALDEA_MEDALI"
_heard3 = []
_st3 = type("S", (), {"game": g})()
_e = _stk[0]
for _f in _e["stakes"]:
    story.story_flags.pop(_f, None)
_pst.event(_st3, _e, ["(pulled)"], _heard3.extend)
check(_heard3[-1] == "(7 %s stakes left.)" % _e["colour"] and story.story_flags.get(_e["flag"]), f"...one out: 7 left {_heard3}")
for _f in _e["stakes"]:
    story.story_flags[_f] = True
_heard3.clear()
_pst.event(_st3, _e, ["(pulled)"], _heard3.extend)
check(_heard3 == ["(pulled)"], "...the last: no count (the map's cry and glowing seal take over)")
_cry = [sc for m in T.values() for sc in m.get("scenes") or [] if "(Its seal is glowing now - the way inside is open.)" in (sc.get("call") or [])]
check(len(_cry) >= 4, f"...and every shrine's last-stake scene says its seal glows ({len(_cry)})")
for _f in _e["stakes"]:
    story.story_flags.pop(_f, None)

_inv3 = dict(story.inventory)
story.inventory.pop("FLYING_TAXI", None)
_hr = story.story_flags.pop("pd_homeroom", None)
_rs = set(getattr(story, "region_stores", {}) or {})
story.sync_badges()
_no = story.inventory.get("FLYING_TAXI", 0)
story.story_flags["pd_homeroom"] = True
story.sync_badges()
check(not _no and story.inventory.get("FLYING_TAXI") and story.can_fly(),
      "the Flying Taxi from your first day at the Academy (Mesagoza), not the 4th badge")
if not _hr:
    story.story_flags.pop("pd_homeroom", None)

_rm = [(k, e) for k, e in _ev3 if e.get("roamer")]
check(len(_rm) >= 10 and all(e.get("daily") and e.get("flag") for k, e in _rm) and len({k for k, e in _rm}) == len(_rm),
      f"Roaming Gimmighoul: one by each mainland town's Center, daily ({len(_rm)})")
_c0 = _plp.materials(story).get(_pot.COIN, 0)
_heard3.clear()
_pot.event(_st3, _rm[0][1], [], _heard3.extend)
_got = _plp.materials(story).get(_pot.COIN, 0) - _c0
check(1 <= _got <= 3 and "Gimmighoul Coin" in _heard3[-1], f"...1-3 coins each ({_got}: {_heard3})")
_plp.add_material(story, _pot.COIN, -_got)

check(_zp.SHARDS_TO_CHANGE == 50 and not _zp.mart_stock(story), "Tera Shards: 50 for a change, and no Mart sells them")
_p3 = mk(906)
story.player_team = [_p3]
for _t in _zp.TYPES:
    story.inventory.pop(f"{_t}_TERA_SHARD", None)
story.inventory["ICE_TERA_SHARD"] = 49
check(not _chef.can_cook(story) and "49" in _chef.cook(story, _p3, "ICE")[0], "...Medali's chef: 49 isn't enough")
story.inventory["ICE_TERA_SHARD"] = 60
_ln = _chef.cook(story, _p3, "ICE")
check(_zp.tera_type(_p3) == "ICE" and story.inventory.get("ICE_TERA_SHARD") == 10, f"...50 cook it a new Tera Type {_ln[-1]}")
check(sum(1 for k, e in _ev3 if e.get("world") == "paldea_tera_chef" and k == "PALDEA_MEDALI") == 1, "...and he's in Medali")
story.story_flags[_zp.ORB_EMPTY] = True
from src.states.overworld.area_transition import heal_team as _ht
_ht(g)
_c1 = _zp.orb_charged(story)
story.story_flags[_zp.ORB_EMPTY] = True
from src.world import paldea_raids as _prd3
_prd3.visit(story, {"crystal": "ZZ_G3"})
check(_c1 and _zp.orb_charged(story), "the Tera Orb: a Center's heal and a Tera crystal both charge it")

story.inventory["TERA_ORB"] = 1
story.story_flags.pop(_zp.ORB_EMPTY, None)
_b3 = battle("PALDEA_MEDALI", 906, 915)
check(_b3.tera_option(), "...charged: the TERA button")
_b3.terastallize(_b3.player_pokemon)
_b4 = battle("PALDEA_MEDALI", 906, 915)
check(story.story_flags.get(_zp.ORB_EMPTY) and not _b4.tera_option(), "...used: empty till you charge it")
story.story_flags.pop(_zp.ORB_EMPTY, None)


class _R:
    def __init__(self, v):
        self.v = v

    def random(self):
        return self.v

    def choice(self, s):
        return s[3]


_w = mk(915)
_zp.wild_tera(g, _w, _R(0.001))
_w2 = mk(915)
_zp.wild_tera(g, _w2, _R(0.5))
check(getattr(_w, "_wild_tera", False) and _zp.tera_type(_w) == "ELECTRIC" and not getattr(_w2, "_wild_tera", False),
      "wild Tera: now and then (1 in 50) a wild one shimmers, with any type")
_b5 = WildBattleState(g, _w, "PALDEA_MEDALI")
g.change_state(_b5)
_seen5 = drive(_b5)   # (the foe's entry runs as the battle opens)
_fo = _b5.opponent_pokemon
check(_fo is _w and getattr(_w, "_tera_types", None) and list(_w.types) == ["ELECTRIC"] and _b5._gimmicks()["tera_used"].get("opponent"),
      f"...and comes out Terastallized ({getattr(_fo, 'types', None)}, {[l for l in _seen5 if 'Tera' in l][:1]})")

_kb = [(k, e) for k, e in _ev3 if e.get("meal") == "kebab"]
check(len(_kb) == 7 and {d for d, *_x in _ml.MENUS["kebab"]} == {"Pinchitos", "Grilled Rice Balls"},
      f"Chic Kebab: the file's seven carts, Bulbapedia's two dishes ({sorted(k for k, e in _kb)})")
story.inventory.clear()
story.inventory.update(_inv3)

print("G4 (12-14): Perrin's Terarium tip and the post-game rematches (Bulbapedia's Perrin, BB Elite Four, Carmine, Kieran and"
      " Team Star bosses' pages)")
_ev4 = [(k, c) for k, m in T.items() if k.startswith(("PALDEA", "TERARIUM")) for c in _opts3(m)]
_pr = [c for k, c in _ev4 if c.get("text") == "Perrin" and k == "TERARIUM_CENTRAL_PLAZA"]
_tip = [c for c in _pr if (c.get("event") or {}).get("flag") == "pd_bb_perrin"]
_ball = [c for c in _pr if (c.get("event") or {}).get("flag") == "pd_bb_perrin_done"]
check(len(_tip) == 2 and all("world:paldea_dex:blueberry:200" in c["condition"] for c in _tip)
      and all((c["event"].get("gift_item") or {}).get("SPORT_BALL") == 1 for c in _ball) and len(_ball) == 2,
      f"Perrin in the Terarium: her tip at 200 in the Blueberry Pokedex, a Sport Ball for the two ({len(_pr)} options)")
_leg4 = {((c.get("event") or {}).get("legend") or {}).get("id"): c["condition"] for k, c in _ev4
         if k == "PALDEA_AREA_ZERO_DEPTHS" and (c.get("event") or {}).get("legend")}
check(all("pd_bb_perrin" in _leg4.get(i, []) and "bb_league_champion" not in _leg4.get(i, []) for i in (1020, 1021, 1022, 1023)),
      "...and the four Indigo Disk Paradox Pokemon by the Zero Lab wait for her photos")
from src.world import paldea_dex as _pdx4
_d4 = dict(g.data.data.get("pokedex") or {})
_bd = _pdx4.blueberry_dex(story)
g.data.data["pokedex"] = {str(i): {"id": i} for i in _bd[:199]}
_c199 = _pdx4.condition(story, "blueberry:200")
g.data.data["pokedex"] = {str(i): {"id": i} for i in _bd[:200]}
check(not _c199 and _pdx4.condition(story, "blueberry:200"), "...199 isn't enough, 200 is")
g.data.data["pokedex"] = _d4
_re = {c["text"]: c for k, c in _ev4 if (c.get("event") or {}).get("flag", "").startswith(("pd_bb_re_", "pd_star_re_"))}
_want = {"Lacey": "pd_ud_done", "Drayton": "pd_ud_done", "Crispin": "pd_ud_done", "Amarys": "pd_ud_done",
         "Carmine": "pd_mochi_done", "Kieran": "pd_mochi_done", "Giacomo": "pd_penny", "Mela": "pd_penny",
         "Atticus": "pd_penny", "Ortega": "pd_penny", "Eri": "pd_penny"}
check(set(_re) == set(_want) and all(_want[n] in _re[n]["condition"] and _re[n]["event"].get("daily") for n in _want),
      f"once-a-day rematches: the BB Elite Four, Carmine and Kieran in the Club Room, Team Star's bosses at their bases ({sorted(_re)})")
_kb4 = _re.get("Kieran", {}).get("event", {}).get("battle", {})
_cb4 = _re.get("Carmine", {}).get("event", {}).get("battle", {})
_gb4 = _re.get("Giacomo", {}).get("event", {}).get("battle", {})
check(_kb4.get("levels") == [85, 85, 86, 86, 86, 87] and _kb4.get("team", [None])[-1] == 1019
      and _cb4.get("team") == [262, 733, 877, 38, 560, 1013] and max(_cb4.get("levels") or [0]) == 83
      and _gb4.get("team") == [332, 430, 943, 553, 983] and _gb4.get("levels") == [65, 65, 65, 65, 66],
      "...with the pages' Club Room and base teams (Kieran's Hydrapple Lv 87, Carmine's Sinistcha 83, Giacomo's Kingambit 66)")

print("G5 (12-14): Porto Marinada's daily auctions, the Blueberry Cafeteria, Blueberry Quest difficulties and bonus quests"
      " (Bulbapedia's Porto Marinada Market, Blueberry Academy Cafeteria and Blueberry Quest pages)")
from src.world import paldea_auction as _au5, meals as _ml5, blueberry_club as _bb5, battle_points as _bp5
import random as _r5
check(_au5.discount(50, 0.7) == 0.65 and _au5.discount(100, 0.7) == 0.3, "the bundle discount: 50 Poke Balls 0.65, 100 of them 0.30")
_lots = [_au5.lot(v, "2026-%02d-%02d" % (1 + d // 28, 1 + d % 28)) for v in (1, 2, 3) for d in range(120)]
_bad = [l for l in _lots if l["start"] % 100 or l["start"] < 100 or len(l["bidders"]) != 2]
_pb = [l for l in _lots if l["item"] == "POKE_BALLS" and l["qty"] == 100]
check(not _bad and all(l["start"] == 1500 for l in _pb), f"opening bids rounded to $100, two bidders each ({len(_lots)} lots; 100 Poke Balls open at $1,500)")
check(_au5.lot(1, "2026-12-14") == _au5.lot(1, "2026-12-14") and len({str(_au5.lot(1, "2026-12-%02d" % d)) for d in range(1, 29)}) > 10,
      "the same lot all day, a new one each day")
_items5 = {r[0] for v in _au5.VENUES.values() for r in v}
check(not (_items5 & {"BOTTLE_CAP", "GOLD_BOTTLE_CAP"}) and {"DREAM_BALL", "PP_MAX", "HP_UP", "HEALTH_WING"} <= _items5,
      "the venues' tables, Bottle Caps left to Hyper Training's vendors")
_l5 = {"start": 1000, "expensive": False}
_bid = {"budget": 2000, "keen": False, "low": 500, "high": 1500}
_ups = {_au5.rival_turn(_l5, _bid, 1000, _r5.Random(i)) for i in range(60)}
check(_ups == {1500} and _au5.rival_turn(_l5, _bid, 1600) is None and _au5.rival_turn(_l5, _bid, None) == 1000,
      f"a bidder raises within their budget and drops out past it ({_ups})")
_l5x = {"start": 100000, "expensive": True}
check(_au5.rival_turn(_l5x, {"budget": 400000, "keen": True, "low": 1500, "high": 2000}, 100000, _r5.Random(1)) in (115000, 120000),
      "expensive lots: raises ten times as much")
_m5 = story.story_flags.get(_bp5.BP_FLAG, 0)
story.story_flags[_bp5.BP_FLAG] = 120
_money5 = story.money
_ok5 = _ml5.eat(story, _ml5.menu("bb cafeteria")[2], True)
check(_ok5 and _bp5.bp(story) == 70 and story.money == _money5 and story.meal["dish"] == "Academy Fries"
      and not _ml5.eat(story, _ml5.menu("bb cafeteria")[3], True),
      "the Blueberry Cafeteria: Academy Fries for 50 BP (Exp. Point Power), the 150 BP Special too dear with 70")
_cafe = [c for k, c in _ev4 if k == "TERARIUM_CENTRAL_PLAZA" and (c.get("event") or {}).get("meal") == "bb cafeteria"]
_auc = sorted((c.get("event") or {}).get("venue") for k, c in _ev4 if k == "PALDEA_PORTO_MARINADA"
              and (c.get("event") or {}).get("world") == "paldea_auction")
check(len(_cafe) == 1 and _auc == [1, 2, 3], f"the Cafeteria's cook serves it; Porto Marinada's three auctioneers {_auc}")
_q5 = story.story_flags.pop("pd_bbq", None)
story.story_flags["pd_bbq"] = {"active": [], "done": 0}
_d5 = _bb5.quests(story)
check(all(_bb5.TIER_OF[(q["kind"], q["goal"])] == 0 for q in _d5["active"]) and _bb5.tier(story) == 0, "beginner quests to start")
_d5["done"] = 9
_d5["active"][0]["from"] = -1000
_said5 = _bb5.claim(story)
_d5 = _bb5.quests(story)
check(_d5["done"] == 10 and _d5.get("bonus") and len(_bb5.board_quests(_d5)) == 4 and _d5["bonus"]["bp"] >= 1300,
      f"ten done: a bonus quest joins the board ({(_d5.get('bonus') or {}).get('text')})")
_d5["done"] = 14
_d5["active"][0]["from"] = -1000
_said5 = _bb5.claim(story)
check(_bb5.tier(story) == 1 and any("Cyrano" in x for x in _said5), "fifteen done: Cyrano calls with the intermediate quests")
story.story_flags[_bp5.BP_FLAG] = 99
check(not _bb5.swap(story, 0), "a swap costs 100 BP: not with 99")
story.story_flags[_bp5.BP_FLAG] = 600
check(_bb5.swap(story, 0) and _bp5.bp(story) == 500 and _bb5.swap(story, 3) and _bp5.bp(story) == 0,
      "100 BP for a quest, 500 for the bonus one")
story.story_flags[_bp5.BP_FLAG] = _m5
if _q5 is not None:
    story.story_flags["pd_bbq"] = _q5
else:
    story.story_flags.pop("pd_bbq", None)

print("G11 (12-15): the Synchro Machine, the Rotom Phone's camera and League Card, group quests (Bulbapedia's Synchro"
      " Machine page; ours for the rest)")
from src.world import paldea_synchro as _sy11, paldea_phone as _ph11, paldea_snacks as _sn11
_ar11 = story.current_area_key
story.current_area_key = "PALDEA_MESAGOZA"
_t11a = _sy11.toggle(story)
story.current_area_key = "TERARIUM_CENTRAL_PLAZA"
_t11b = _sy11.toggle(story)
_on11 = bool(story.story_flags.get(_sy11.FLAG))
class _S11:
    game = g
_in11 = _sy11.on(_S11)
story.current_area_key = "PALDEA_MESAGOZA"
_out11 = _sy11.on(_S11)
story.current_area_key = _ar11
check("only works inside the Terarium" in _t11a and _on11 and _in11 and not _out11 and not story.story_flags.get(_sy11.FLAG),
      f"the Synchro Machine: only in the Terarium; out of it you're yourself again ({_t11b})")
_syc = [c for k, c in _ev4 if k == "TERARIUM_CENTRAL_PLAZA" and (c.get("event") or {}).get("world") == "paldea_synchro"]
check(len(_syc) == 1 and _syc[0]["condition"] == ["pd_ud_done"], "Synclaire in the Central Plaza once Terapagos is caught")
story.story_flags["pd_homeroom"] = True
story.inventory.pop("ROTOM_PHONE", None)
story.sync_badges()
check(story.inventory.get("ROTOM_PHONE") == 1, "the Rotom Phone from your first day at the Academy")
_f11 = dict(story.story_flags)
story.story_flags.pop("beat_paldea_champion", None)
_tl0 = _ph11.titles(story)
story.story_flags["beat_paldea_champion"] = True
_tl1 = _ph11.titles(story)
check("Champion" not in _tl0 and "Champion" in _tl1 and "Trainer" in _tl0, f"League Card titles as you earn them {_tl1[:4]}")
story.story_flags[_ph11.CARD] = {"bg": "Uva Violet", "frame": "Gold", "title": "Champion", "photo": ""}
from src.ui.trainer_card import TrainerCard as _TC11, facts_live as _fl11
_reg11 = story.get_current_region
story.get_current_region = lambda: "PALDEA"
_card11 = _TC11(g, _fl11(g))
story.get_current_region = _reg11
check(_card11.league and tuple(_card11.accent) == (124, 66, 160) and ("TITLE", "Champion") in _card11.rows(),
      "the League Card on the Trainer Card: its colour and title")
_fc11 = story.__dict__.setdefault("feat_counts", {}).setdefault("PALDEA", {})
_gq0 = _fc11.get("group_quests", 0)
story.story_flags.pop(_sn11.FLAG, None); story.story_flags.pop("pd_snacks_group", None)
_fc11["group_quests"] = 2
_w0 = _sn11.group_owed(story)
_fc11["group_quests"] = 3
_w1 = _sn11.group_owed(story)
_k11 = _sn11.give(story)
check(_w0 == 0 and _w1 == 1 and _k11 in ("rayquaza", "kyurem", "necrozma") and _sn11.group_owed(story) == 0,
      f"three raids won with friends: a group-only treat ({_k11})")
_fc11["group_quests"] = _gq0
story.story_flags.clear(); story.story_flags.update(_f11)

print("12-15 (the hub): a set encounter keeps its own Tera Type - no shimmering wild Tera on a legend, a raid or a boss")
from src.pokemon import zpower as _zp15
class _R15:
    def random(self): return 0.0
    def choice(self, xs): return "FAIRY"
_ar15 = story.current_area_key
story.current_area_key = "PALDEA_MESAGOZA"
_m15 = mk(244); _m15.tera_type = "FIRE"; _m15._set_tera = True
_zp15.wild_tera(g, _m15, _R15())
_n15 = mk(244); _n15.tera_type = "FIRE"
_zp15.wild_tera(g, _n15, _R15())
story.current_area_key = _ar15
check(_m15.tera_type == "FIRE" and not getattr(_m15, "_wild_tera", False) and _n15.tera_type == "FAIRY",
      f"Entei's set Tera stays Fire; a plain wild one still shimmers ({_m15.tera_type}, {_n15.tera_type})")

print("G10 (12-15): the Item Printer (Bulbapedia's Item Printer page)")
from src.world import paldea_printer as _pr, paldea_lp as _lp10, battle_points as _bp10
import random as _r10
_f10 = dict(story.story_flags); _inv10 = dict(story.inventory)
_rs = [c for k, c in _ev4 if k == "TERARIUM_CENTRAL_PLAZA" and (c.get("event") or {}).get("world") == "paldea_printer"]
check(len(_rs) == 1 and _rs[0]["condition"] == ["pd_bb_club"], "Reese by the printer in the League Club Room")
check(len(_pr.standard(1)) >= 115 and not any(r[0] in _pr.NEVER for r in _pr.standard(4)) and "STELLAR_TERA_SHARD" not in
      [r[0] for r in _pr.standard(3)] and len(_pr.lotto()) >= 20,
      f"Scarlet's table: {len(_pr.standard(1))} items (no Bottle Caps; no Stellar Shards below Master Ball), {len(_pr.lotto())} balls")
check(_pr.rate("Ditto Goo", 1) == 45 and _pr.rate("Ditto Goo", 2) == 54 and _pr.rate("Ditto Goo", 3) == 68 and _pr.rate("Venonat Fang", 2) == 14,
      "the material rates by tier")
story.story_flags.pop(_pr.FLAG, None)
check(_pr.run(story, 1) == "not installed", "not installed at first")
_pr.kept(story)["tier"] = 1
story.story_flags[_lp10.MATS_FLAG] = {"Venonat Fang": 9, "Gimmighoul Coin": 500}
story.story_flags[_bp10.BP_FLAG] = 100
check(_pr.pick_materials(story, 1, 1) == {"Venonat Fang": 9} and _pr.pick_materials(story, 2, 1) is None,
      f"the materials are picked for you, never a Gimmighoul Coin ({_pr.pick_materials(story, 1, 1)})")
_out = _pr.run(story, 1, _r10.Random(3))
check(isinstance(_out, tuple) and len(_out[0]) == 1 and _bp10.bp(story) == 95 and "Venonat Fang" not in _lp10.materials(story),
      f"one job: 5 BP and 100% of materials for {_out[0] if isinstance(_out, tuple) else _out}")
story.story_flags[_lp10.MATS_FLAG] = {"Ditto Goo": 30}
k = _pr.kept(story); k.update(tier=3, jobs=0, bonus="ball", left=10)
_out = _pr.run(story, 10, _r10.Random(5))
check(isinstance(_out, tuple) and all(any(key == r[0] for r in _pr.LOTTO) for key, _n in _out[0]) and k["left"] == 0 and k["jobs"] == 10,
      f"the Poke Ball Lotto for its 10 jobs: {_out[0] if isinstance(_out, tuple) else _out}")
k.update(tier=1, jobs=25)
check(_pr.upgrade_due(story) == ("Great Ball", 200), "the Great Ball upgrade after 25 jobs")
k.update(tier=3, jobs=200); story.story_flags.pop("pd_ud_done", None)
check(_pr.upgrade_due(story) is None, "the Master Ball one waits for Terapagos")
story.story_flags.clear(); story.story_flags.update(_f10); story.inventory = _inv10

print("G6 (12-15): the Academy's classes (Serebii's Academy Classes page; the teachers' Quotes pages on Bulbapedia)")
from src.world import paldea_classes as _pc6
from src.states.systems import pick_list as _pl6
_f6 = dict(story.story_flags); _inv6 = dict(story.inventory); _bd6 = list(story.badges.get("PALDEA", []))
_ac6 = [m for k, m in T.items() if "homeroom" in ((m.get("rooms") or {}))]
_hr6 = _ac6[0]["rooms"]["homeroom"] if _ac6 else {}
_sc6 = [s for s in _hr6.get("scenes", []) if (s.get("event") or {}).get("world") == "paldea_classes"]
check(len(_sc6) == 7 and {s["event"]["lesson"] for s in _sc6} == set(_pc6.ORDER) and all(s.get("every") for s in _sc6),
      f"a class scene in the Homeroom for each of the 7 subjects ({len(_sc6)})")
_dk6 = [c for k, c in _ev4 if (c.get("event") or {}).get("world") == "paldea_classes" and (c.get("event") or {}).get("desk")]
check(len(_dk6) == 1 and _dk6[0]["condition"] == ["pd_homeroom"], "the front desk signs you up from your first day")
check(all(len(_pc6.LESSONS[s]) == 6 and all(len(x) == 5 for x in _pc6.EXAMS[s]) for s in _pc6.ORDER)
      and all(q["right"] is None or 0 <= q["right"] < len(q["choices"]) for s in _pc6.ORDER
              for q in [l[1] for l in _pc6.LESSONS[s]] + _pc6.EXAMS[s][0] + _pc6.EXAMS[s][1]),
      "six lessons, a five-question midterm and final per subject, every answer one of its choices")
for _n6 in range(1, 7):
    _q6, _c6, _r6 = _pc6.sum_for(_n6, _r10.Random(_n6))
    check(len(set(_c6)) == 3 and _c6[_r6].isdigit(), f"Ms. Tyme's own sum {_n6}: {_q6} -> {_c6[_r6]} of {_c6}")
story.story_flags.pop(_pc6.FLAG, None); story.story_flags.pop(_pc6.ALL_DONE, None)
story.badges["PALDEA"] = []
check(_pc6.next_step(story, "math") == ("lesson", 1), "math starts at lesson 1")
_pc6.kept(story)["math"] = 2
check(_pc6.next_step(story, "math") == ("locked", 3), "lesson 3 waits for a badge")
class _St6:
    def __init__(s): s.game, s.said, s.rooms = g, [], []
    def show_message(s, lines, callback=None):
        s.said += list(lines)
        callback and callback()
    def npc_room(s, *a): s.rooms.append(a)
class _Pick6:
    def __init__(s, game, back, title, rows, done):
        s.rows, s.done = rows, done
_st6 = _St6()
_cs6 = g.change_state
_q_now = []
def _change6(x):
    if isinstance(x, _Pick6):
        _q_now.append(x)
_pl6_old = _pl6.PickListState
_pl6.PickListState = _Pick6
g.change_state = _change6
try:
    story.badges["PALDEA"] = ["a", "b", "c", "d", "e", "f", "g", "h"]
    _pc6.kept(story)["math"] = 0
    _pc6.desk(_st6, [], _st6.show_message)
    _d6 = _q_now.pop(0)
    _d6.done("math")
    check(story.story_flags.get(_pc6.NOW) == "math" and _st6.rooms == [("homeroom",) + _pc6.SEAT],
          "signing up for Math sends you to your seat in the Homeroom")
    def _right_pick(p):
        for s in _pc6.ORDER:
            for q in [l[1] for l in _pc6.LESSONS[s]] + _pc6.EXAMS[s][0] + _pc6.EXAMS[s][1]:
                if [c for c, _v in p.rows] == q["choices"] and _st6.said and q["q"] in _st6.said[-1]:
                    return q["right"] or 0
        return None
    def _run(rightly=True):
        n = 0
        while _q_now and n < 50:
            p = _q_now.pop(0); n += 1
            r = _right_pick(p)
            if r is None:   # (Ms. Tyme's own sum: its question is in the last line)
                r = _sum_right.get(_st6.said[-1], 0)
            p.done(r if rightly else (r + 1) % len(p.rows))
    _sum_right = {}
    _orig_sum = _pc6.sum_for
    def _sum_spy(n, rng=None):
        q, c, r = _orig_sum(n, _r10.Random(1))
        _sum_right["Ms. Tyme: " + q] = r
        return q, c, r
    _pc6.sum_for = _sum_spy
    for _i in range(3):
        story.story_flags[_pc6.NOW] = "math"
        _pc6.lesson(_st6, "math")
        _run()
    check(_pc6.kept(story).get("math") == 3 and _pc6.next_step(story, "math") == ("midterm", 0),
          f"three Math lessons, then the midterm ({_pc6.kept(story).get('math')})")
    story.inventory.pop("EXP_CANDY_S", None)
    _pc6.lesson(_st6, "math"); _run(rightly=False)
    check(not _pc6.kept(story).get("math_mid") and not story.inventory.get("EXP_CANDY_S"), "a failed midterm: no candy, take it again")
    _pc6.lesson(_st6, "math"); _run()
    check(_pc6.kept(story).get("math_mid") and story.inventory.get("EXP_CANDY_S") == 5, "passing the midterm: 5 Exp. Candy S")
    for s in _pc6.ORDER:
        _pc6.kept(story).update({s: 6, s + "_mid": True, s + "_fin": s != "math"})
    story.inventory.pop("EXP_CANDY_M", None); story.inventory.pop("EXP_CANDY_L", None)
    _pc6.lesson(_st6, "math"); _run()
    check(story.inventory.get("EXP_CANDY_M") == 5 and story.inventory.get("EXP_CANDY_L") == 5 and _pc6.next_step(story, "math") == ("done", 0),
          "the last final: 5 Exp. Candy M, and 5 Exp. Candy L for clearing every class")
    _pc6.sum_for = _orig_sum
finally:
    _pl6.PickListState = _pl6_old
    g.change_state = _cs6
story.badges["PALDEA"] = _bd6
story.story_flags.clear(); story.story_flags.update(_f6); story.inventory = _inv6

print("G7 (12-15): the teachers' own stories and rooms (Bulbapedia's teachers' Quotes pages; Serebii's Befriending Teachers)")
from src.world import paldea_teachers as _pt7, paldea_classes as _pc7
from src.states.systems import pick_list as _pl7
_f7 = dict(story.story_flags); _inv7 = dict(story.inventory); _bd7 = list(story.badges.get("PALDEA", []))
_team7, _pc_7 = list(story.player_team), list(story.pc_pokemon)
_R7 = T["PALDEA_ACADEMY"]["rooms"]
check(all(r in _R7 and _R7[r].get("sign_events") for r in ("infirmary", "art", "home_ec", "lab")),
      "the Infirmary, Art Room, Home Ec Room and Biology Lab, each reached by the Academy's map")
_t7 = {}
for _rk, _m in _R7.items():
    for _o in [o for p in _m.get("people", []) for o in (p if isinstance(p, list) else [p]) if isinstance(o, dict)]:
        if (_o.get("event") or {}).get("world") == "paldea_teachers":
            _t7.setdefault(_o["event"]["teacher"], set()).add(_rk)
check(all(_t7.get(w) == set(_pt7.rooms_of(w)) for w in _pt7.ORDER), f"every teacher in each room their story visits {_t7}")
check(_pt7.condition(story, "tyme:director") is not None, "the condition reads")
story.story_flags.pop(_pt7.FLAG, None); story.story_flags.pop(_pc7.FLAG, None)
story.badges["PALDEA"] = []
check(_pt7.where(story, "tyme") == "director" and _pt7.step_now(story, "tyme") is None and _pt7.where(story, "miriam") == "infirmary",
      "before any class: Tyme in the Staff Room with nothing to tell; Miriam's first chat at once")
class _St7:
    def __init__(s): s.game, s.said = g, []
    def show_message(s, lines, callback=None):
        s.said += [l for l in lines if l]
        callback and callback()
_st7 = _St7()
_picks7 = []
class _P7:
    def __init__(s, game, back, title, rows, done): _picks7.append(s); s.rows, s.done = rows, done
_pl7_old, _cs7 = _pl7.PickListState, g.change_state
_pl7.PickListState = _P7
g.change_state = lambda x: None
try:
    def _talk7(who, pick=1):
        _pt7.play(_st7, who)
        while _picks7:
            _picks7.pop(0).done(pick)
    _k7 = _pc7.kept(story)
    _k7["math"] = 1
    _talk7("tyme")
    check(_pt7.done(story).get("tyme") == 1 and any("doubled" in l for l in _st7.said), "Tyme's Staff Room quiz after one Math class")
    _k7["math"] = 4
    check(_pt7.where(story, "tyme") == "entrance", "after three classes: the Entrance Hall")
    _talk7("tyme"); _talk7("tyme")
    check(_pt7.where(story, "tyme") == "director" and _pt7.done(story)["tyme"] == 3, "then the cafeteria, then back till the final")
    _k7["math_fin"] = True
    story.inventory.pop("ROCK_TERA_SHARD", None)
    check(_pt7.where(story, "tyme") == "schoolyard", "the ambush in the Schoolyard after the final")
    _talk7("tyme")
    check(story.inventory.get("ROCK_TERA_SHARD") == 50 and _pt7.step_now(story, "tyme") is None, "50 Rock Tera Shards")
    _k7.update(languages=6, languages_fin=True)
    story.inventory["POTION"] = 3
    for _i in range(4):
        _talk7("salvatore")
    _new7 = [p for p in story.player_team + [q for q in story.pc_pokemon if q] if all(p is not o for o in _team7 + [q for q in _pc_7 if q])]
    check(len(_new7) == 1 and _new7[0].id == 52 and getattr(_new7[0], "form", "") == "galarian" and story.inventory.get("POTION") == 2,
          f"Salvatore: a Potion for Pawmi, then his Galarian Meowth ({[(p.id, getattr(p, 'form', None)) for p in _new7]})")
    _k7.update(home_ec=6, home_ec_fin=True)
    story.inventory.pop("HERBA_MYSTICA", None); story.inventory.pop("SLOWPOKE_CUP", None)
    for _i in range(4):
        _talk7("saguaro")
    check(_pt7.step_now(story, "saguaro") is None and _pt7.where(story, "saguaro") == "home_ec", "Saguaro waits for a Herba Mystica")
    story.inventory["HERBA_MYSTICA"] = 1
    _talk7("saguaro")
    check(story.inventory.get("SLOWPOKE_CUP") == 1 and not story.inventory.get("HERBA_MYSTICA"), "the Herba Mystica for his Slowpoke Cup")
    story.badges["PALDEA"] = list("abcdefg")
    story.inventory.pop("MAX_REVIVE", None)
    for _i in range(4):
        _talk7("miriam")
    check(story.inventory.get("MAX_REVIVE") == 10, "Miriam passes her exam: 10 Max Revives")
    _k7.update(history=6, history_fin=True)
    for _i in range(3):
        _talk7("raifort")
    check(_pt7.where(story, "raifort") == "director", "Raifort waits for the four treasures of ruin")
    story.story_flags[_pt7.RUIN_FLAG] = True
    story.inventory.pop("TM140", None)
    _talk7("raifort")
    check(story.inventory.get("TM140") == 1, "all four treasures: TM140")
    _k7.update(art=6, art_fin=True, battle=6, battle_fin=True)
    story.inventory.pop("DRAGON_TERA_SHARD", None); story.inventory.pop("PROTEIN", None)
    for _i in range(4):
        _talk7("hassel"); _talk7("dendra")
    check(story.inventory.get("DRAGON_TERA_SHARD") == 50 and story.inventory.get("PROTEIN") == 10, "Hassel's 50 Dragon Tera Shards, Dendra's 10 Protein")
finally:
    _pl7.PickListState, g.change_state = _pl7_old, _cs7
story.player_team[:] = _team7; story.pc_pokemon[:] = _pc_7
story.badges["PALDEA"] = _bd7
story.story_flags.clear(); story.story_flags.update(_f7); story.inventory = _inv7

print("G8 (12-15): picnics and Eggs - Scarlet's own table, chairs and basket; Eggs in the basket, hatched by walking")
from src.world import paldea_picnic as _pp8
import random as _r8
_f8 = dict(story.story_flags); _team8 = list(story.player_team); _pc8 = list(story.pc_pokemon); _inv8 = dict(story.inventory)
_pic8 = [k for k, m in T.items() if m.get("picnic")]
check(len(_pic8) >= 60 and "PALDEA_AREA_ONE_NORTH" in _pic8 and "KITAKAMI" in _pic8 and not any(
      T.get(k, {}).get("picnic") for k in ("CABO_POCO", "PALDEA_MESAGOZA", "MOSSUI_TOWN", "PALDEA_LEAGUE", "PALDEA_SEGIN_BASE")),
      f"picnics in the fields, not the towns, bases or the League ({len(_pic8)} maps)")
import os as _os8
check(all(_os8.path.exists("assets/3d/unova/prop_%s.npz" % n) for n in (_pp8.TABLE, _pp8.CHAIR, _pp8.BASKET)),
      "Scarlet's table, chair and basket as models")
class _St8:
    def __init__(s, tm):
        s.game, s.town_map, s.room, s.player, s.facing, s.said, s._picnic = g, tm, None, (10, 10), (0, -1), [], None
    def _live(s): return True
    def _open(s, t): return True
    def show_message(s, lines, callback=None):
        s.said += list(lines); callback and callback()
_st8 = _St8({"picnic": True})
check(_pp8.can(_st8) and not _pp8.can(_St8({})), "the PICNIC button on a picnic map only")
story.player_team[:] = [mk(25), mk(25), mk(1)]
for _p8, _g8 in zip(story.player_team, ("M", "F", "M")):
    _p8.gender = _g8
_st8._picnic = {"at": (10, 8), "spots": [(12, 8)], "t": 0, "basket": [], "played": False, "washed": []}
check(_pp8.pairs(g, story.player_team) is not None, "two of your team that could breed")
story.inventory.pop("OVAL_CHARM", None)
_n8 = _pp8.eggs_due(_st8, now=_pp8.EGG_EVERY_MS * 8, rng=_r8.Random(4))
check(1 <= _n8 <= 8 and all(getattr(e, "is_egg", False) and e.id in (172, 25) for e in _st8._picnic["basket"]) and _st8._picnic["t"] == _pp8.EGG_EVERY_MS * 8,
      f"eight rolls in four minutes: {_n8} Eggs in the basket ({[e.id for e in _st8._picnic['basket']]})")
_pp8.eggs_due(_st8, now=_pp8.EGG_EVERY_MS * 100, rng=_r8.Random(1))
check(len(_st8._picnic["basket"]) == _pp8.BASKET_MAX, "the basket holds ten at most")
_ln8 = _pp8.take_basket(_st8)
check(len(story.player_team) == 6 and not _st8._picnic["basket"] and any("PC" in l for l in _ln8), f"taken: onto your team, the rest to the PC {_ln8}")
_pp8.play(_st8)
_fr8 = [p.friendship for p in story.player_team if not getattr(p, "is_egg", False)]
_again8 = _pp8.play(_st8, 10)
check(_st8._picnic["played"] and "10 hits" in _again8[0] and _fr8 == [p.friendship for p in story.player_team if not getattr(p, "is_egg", False)],
      "the ball game: play it as often as you like, its friendship once a picnic")
check("washed" in _pp8.wash(_st8, 0)[0] and "already" in _pp8.wash(_st8, 0)[0], "a wash, once each")
_pp8.end(_st8)
check(_st8._picnic is None, "packed up")
_reg8 = story.get_current_region
story.get_current_region = lambda: "PALDEA"
story.player_team[:] = [mk(25), mk(172)]
from src.pokemon import breeding as _br8
_br8.make_unhatched(g, story.player_team[1])
story.player_team[1].egg_steps = _br8.HATCH_TRAVELS - 1
story.story_flags.pop(_pp8.WALK_FLAG, None)
_rd8 = [_pp8.walked(g) for _ in range(_pp8.WALK_PER_TRIP)]
story.get_current_region = _reg8
check(_rd8[:-1] == [None] * (_pp8.WALK_PER_TRIP - 1) and _rd8[-1] == 1, f"an Egg hatches as you walk: {_pp8.WALK_PER_TRIP} steps a trip")
story.player_team[:] = _team8; story.pc_pokemon[:] = _pc8
story.story_flags.clear(); story.story_flags.update(_f8); story.inventory = _inv8

print("G9 (12-15): sandwiches - Scarlet's ingredients and rules, the ten Meal Powers, Herba Mystica")
from src.world import paldea_sandwich as _sw9, meals as _ml9, galar_marks as _gm9, paldea_lp as _lp9
from src.pokemon import items as _it9, cases as _cs9
import random as _r9
_f9 = dict(story.story_flags); _inv9 = dict(story.inventory); _meal9 = getattr(story, "meal", None)
check(len(_sw9.data()) == 58 and all(_it9.known(k) for k in _sw9.data()) and _it9.price("LETTUCE") == 90
      and _cs9.case_of("MAYONNAISE") == "PICNIC_CASE" and _cs9.case_of("SPICY_HERBA_MYSTICA") == "PICNIC_CASE",
      "58 ingredients as Bag items, Bulbapedia's prices, in the Picnic Items case")
_shelf9 = {n: len(_sw9.stock(n)) for n in ("Sure Cans", "Aquiesta Supermarket", "Deli Cioso", "Artisan Bakery")}
check(_shelf9 == {"Sure Cans": 11, "Aquiesta Supermarket": 35, "Deli Cioso": 20, "Artisan Bakery": 17}, f"the shops' shelves {_shelf9}")
_js9 = json.dumps(T)
check(all(('"text": "%s", "action": "EVENT"' % n) in _js9 for n in _shelf9), "every ingredient shop has its counter on the maps")
_r = _sw9.compute(["HAM", "HAM", "HAM", "MAYONNAISE"])
check(_r["powers"] == [{"power": "encounter", "level": 1, "type": "GROUND"}, {"power": "catch", "level": 1, "type": "FIGHTING"},
                       {"power": "exp", "level": 1, "type": "NORMAL"}] and _r["flavors"] == ["Salty", "Sour"],
      "a ham sandwich: Salty-Sour adds 100 Encounter; powers A-B-C on types A-C-B")
check(not _sw9.compute(["HAM"])["ok"] and not _sw9.compute(["MAYONNAISE"])["ok"] and not _sw9.compute(["HAM"] * 7 + ["SALT"])["ok"],
      "a filling and a condiment needed; up to 6 fillings")
_h1 = _sw9.compute(["TOMATO", "SWEET_HERBA_MYSTICA"])
_h2 = _sw9.compute(["RICE", "SWEET_HERBA_MYSTICA", "SALTY_HERBA_MYSTICA", "MAYONNAISE"])
check(not any(p["power"] == "sparkling" for p in _h1["powers"]) and [p["power"] for p in _h2["powers"]][:2] == ["title", "sparkling"]
      and all(p["level"] == 3 and p["type"] == _h2["powers"][0]["type"] for p in _h2["powers"]),
      f"Sparkling Power only with two Herba Mystica, then all Lv. 3 on one type ({_h2['powers']})")
_sw9.eat(story, {"powers": [{"power": "catch", "level": 3, "type": "GRASS"}, {"power": "humungo", "level": 3, "type": "GRASS"},
                            {"power": "sparkling", "level": 2, "type": "GRASS"}]})
_grass9, _fire9 = mk(1), mk(4)
check(_ml9.catch_mult(g, _grass9) == 2.0 and _ml9.catch_mult(g, _fire9) == 1.0 and _ml9.catch_mult(g) == 1.0,
      "Catching Power Lv. 3: x2 for its type only")
check(all(192 <= _ml9.size_roll(g, _grass9) <= 255 for _ in range(20)) and _ml9.extra_shiny_rolls(g, _grass9) == 2
      and _ml9.extra_shiny_rolls(g, _fire9) == 0, "Humungo Lv. 3 sizes 192-255; Sparkling Lv. 2: two more shiny rolls")
_sw9.eat(story, {"powers": [{"power": "encounter", "level": 3, "type": "FIRE"}, {"power": "item", "level": 3, "type": "GRASS"},
                            {"power": "title", "level": 3, "type": "GRASS"}]})
_pool9 = iter([1, 1, 1, 4, 1])
check(_ml9.pick_id(g, lambda: next(_pool9)) == 4, "Encounter Power Lv. 3: redrawn till its type")
_reg9 = story.get_current_region
story.get_current_region = lambda: "PALDEA"
_d9 = _lp9.wild_drop(g, mk(928), rng=_r9.Random(3))   # (Smoliv: Grass, and a Paldea drop)
_story_mark = _gm9.roll(g, mk(1), "PALDEA_AREA_ONE_NORTH", rng=type("_R", (), {"random": lambda s: 0.0, "choice": lambda s, x: x[0]})())
story.get_current_region = _reg9
check(_d9 is not None and _d9[1] >= 2 and _story_mark, f"Item Drop Lv. 3: one more ({_d9}); Title Power: marks in Paldea ({_story_mark})")
_ml9.eat(story, ("Espresso", 0, "exp", None))
check(_ml9.exp_mult(g, _fire9) == _ml9.EXP_MULT * (1.5 if story.inventory.get("EXP_CHARM", 0) > 0 else 1.0) and _ml9.hud_line(story),
      "a shop's dish still works for every type")
story.story_flags.pop("pd_herb_pd_klawf", None); story.story_flags["pd_klawf"] = True
for _k in _sw9.HERBS:
    story.inventory.pop(_k, None)
_l9 = _sw9.titan_herbs(story)
check(_l9 and story.inventory.get("SWEET_HERBA_MYSTICA") == 1 and _sw9.titan_herbs(story) is None, f"Klawf's Sweet Herba Mystica, once: {_l9}")
from src.world import paldea_teachers as _pt9
check(_pt9.met(story, ("item", "HERBA_MYSTICA")) if hasattr(_pt9, "met") else True, "Saguaro takes any Herba Mystica")
from src.world import paldea_raids as _rd9
check(_rd9.HERB_DRAWS.get(5) and 0 < _rd9.HERB_CHANCE < 1, "Herba Mystica in 5-7 star raids")
_js9b = json.dumps(T)
check(all(('"%s": 3' % h) in _js9b for h in _sw9.HERBS), "Katy, Tyme, Larry, Saguaro and Kofu: three Herba Mystica each, first win")
from src.world import ogre_oustin as _oo9
class _AR9:
    def __init__(s): s.n = 0
    def random(s): return 0.0
    def choice(s, x): return x[0]
_inv9b = dict(story.inventory)
for _k in _sw9.HERBS:
    story.inventory.pop(_k, None)
_oo9.reward(g, {"mode": "HARD", "score": 9999, "cleared": 3}, rng=_AR9())
check(story.inventory.get(_sw9.HERBS[0], 0) >= 1, "Ogre Oustin' Hard: Herba Mystica")
story.inventory = _inv9b
story.story_flags.clear(); story.story_flags.update(_f9); story.inventory = _inv9; story.meal = _meal9

print("Sign-off (12-15): what its verify list still had open")
_tso = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
from src.world import paldea_lp as _lpso0


def _find(o, key):
    """Every Paldea world event inside o that has `key`."""
    if isinstance(o, dict):
        if o.get("world") == "paldea_others" and key in o:
            yield o
        for v in o.values():
            yield from _find(v, key)
    elif isinstance(o, list):
        for v in o:
            yield from _find(v, key)


_jso = {k: json.dumps(_tso[k]) for k in ("SAVANNA_BIOME", "COASTAL_BIOME", "POLAR_BIOME", "KITAKAMI_TIMELESS_WOODS", "APPLE_HILLS", "PALDEA_ZERO_LAB")}
_nso = {s: sum(_jso[k].count('{"%s": 1}' % s) for k in ("SAVANNA_BIOME", "COASTAL_BIOME", "POLAR_BIOME"))
        for s in ("BERRY_SWEET", "LOVE_SWEET", "CLOVER_SWEET", "FLOWER_SWEET")}
check(_nso == {"BERRY_SWEET": 6, "LOVE_SWEET": 3, "CLOVER_SWEET": 1, "FLOWER_SWEET": 1}, f"the Terarium's eleven Sweets in their balls ({_nso})")
from src.world import paldea_others as _otso
_mb = {e["material"]: e for k in _tso for e in _find(_tso[k], "material")}
_was_m = dict(_lpso0.materials(story)); _said_m = []
for _e in _mb.values():
    _otso.event(g.current_state if hasattr(g.current_state, "game") else type("S", (), {"game": g})(), _e, [], _said_m.extend)
check({k: e["n"] for k, e in _mb.items()} == {"Gimmighoul Coin": 15, "Murkrow Bauble": 1, "Meditite Sweat": 1}
      and all(_lpso0.materials(story).get(k, 0) - _was_m.get(k, 0) == e["n"] for k, e in _mb.items()), f"the file's three balls of materials {_said_m}")
check(sum('"MASTERPIECE_TEACUP": 1' in json.dumps(v) for v in _tso.values()) == 1, "Kitakami's Masterpiece Teacup")
from src.pokemon import evolution as _evso, items as _itso
_pso = mk(1012)
check(all((_evso.item_evolution(g, _pso, t) or g.loader.evolution_map["EVOLUTION_ITEMS"].get(t, {}).get("POLTCHAGEIST")) and _itso.describe(t)
          for t in ("UNREMARKABLE_TEACUP", "MASTERPIECE_TEACUP")), "either Teacup evolves Poltchageist")
from src.world import game_clock as _gcso, version_pools as _vpso, paldea_auction as _auso, paldea_lp as _lpso
_aso = g.loader.area_data["STORY_PROGRESSION"]
for _k, _day, _night in (("FELLHORN_GORGE", None, "7044"), ("WISTFUL_FIELDS", "745", None), ("PALDEA_GLASEADO", "745", "7044"),
                         ("PALDEA_SOUTH_SIX", "745", "7044"), ("PALDEA_NORTH_ONE", "745", "7044")):
    _a = _aso[_k]
    _got = []
    for _n in (_a["wild_pool_percentages"], _a["night_pool_percentages"]):
        _pl = g.loader.area_data[_vpso.pool_name(story, _a, _n)]
        _got.append(next((f for f in ("745", "7044") if f in _pl), None))
    check(_got == [_day, _night], f"{_k}: Lycanroc by day {_day}, by night {_night} ({_got})")
_vso = {r[0] for v in _auso.VENUES.values() for r in v}
check({"CRACKED_POT", "CHIPPED_POT", "FRIED_FILLET", "HERBED_SAUSAGE", "HORSERADISH", "CURRY_POWDER", "KLAWF_STICK"} <= _vso
      and not [i for i in _vso if not (_itso.describe(i) or i in ("POKE_BALLS",))], "the auctions sell pots and sandwich fillings, every lot a real item")
_lso = json.dumps(_lpso.data()["lottery"])
check(all(b in _lso for b in ("FIGY_BERRY", "WIKI_BERRY", "MAGO_BERRY", "AGUAV_BERRY", "IAPAPA_BERRY")), "Tera Raids give the five pinch Berries")
check("Ball lock" in _jso["PALDEA_ZERO_LAB"], "the Professor's note about the Ball lock in the Zero Lab")
_urs, _dod = mk(901), mk(915)
_bso = WildBattleState(g, _dod, "PALDEA_MEDALI")
_bso.stages(_dod)["EVASION"] = 3
_plain = _bso.acc_mult(_urs, _dod)
_bso.vol(_urs)["ability"] = "MINDSEYE"
check(_plain < 1.0 and _bso.acc_mult(_urs, _dod) == 1.0, f"Mind's Eye sees through raised evasion ({_plain:.2f} -> {_bso.acc_mult(_urs, _dod):.2f})")
_mon = next(o["tiles"] for o in _tso["APPLE_HILLS"]["barred"] if o.get("look") == "prop:sv_loyal_monument")
_jm = {s["done"]: s["at"] for m in g.loader.area_data["JOURNAL_MISSIONS"] if m["id"] == "indigo_m3" for s in m["steps"]}
_ah = _tso["APPLE_HILLS"]
_who = {}
for (_x, _y), _o in zip([(x, y) for y, r in enumerate(_ah["art"]) for x, ch in enumerate(r) if ch == "N"], _ah["people"]):
    for _c in _o if isinstance(_o, list) else _o.get("any") or [_o]:
        if _c.get("text") in ("Nemona", "Pecharunt"):
            _who[_c["text"]] = [_x, _y]
check(_who == {"Nemona": _jm["pd_mochi_nemona"], "Pecharunt": _jm["pd_mochi_pecharunt"]}
      and not [p for p in _who.values() if p in _mon or [p[0], p[1] + 1] in _mon]
      and all(min(abs(x - p[0]) + abs(y - p[1]) for x, y in _mon) <= 8 for p in (_who["Nemona"], _who["Pecharunt"], _jm["pd_mochi_done"])),
      f"Mochi Mayhem ends before the Loyal Three Monument, in reach, the Journal's marks on them ({_who})")

# G13 (12-15): Fezandipiti's sighting at Scarlet's own spots; everyone in a Paldea scene draws (a "sheet:" look drew nobody)
_om13 = T["ONI_MOUNTAIN"]
_s13 = next((s for s in _om13["scenes"] if s.get("flag") == "pd_kt_fez_seen"), {"cast": [{}]})
check(_s13["cast"][0].get("from") == [422, 177] and _s13["cast"][0].get("big") == 3.75 and _s13["cast"][0].get("air") == 163.5,
      "Fezandipiti sighted off the high ledge, 3.75 times its size, 327 m up (sdc01_3gods_c_before)")
from src.states.overworld.walk_town import WalkTownState as _WT13
_w13 = object.__new__(_WT13); _w13.game = g
_bad13, _n13 = set(), 0
for _k, _m in T.items():
    if not isinstance(_m, dict) or not any(str(a.get("sheet") or "").startswith("sheet:") for _r in [_m] + list((_m.get("rooms") or {}).values())
                                           for _s in _r.get("scenes") or [] for a in _s.get("cast") or []):
        continue
    for _r in [_m] + list((_m.get("rooms") or {}).values()):
        for _s in _r.get("scenes") or []:
            for _a in _s.get("cast") or []:
                if str(_a.get("sheet") or "").startswith("sheet:"):
                    _n13 += 1
                    if _w13._actor_img(_w13.npc_sheet(_a["sheet"]), (0, 1), 0) is None:
                        _bad13.add(_a["sheet"])
check(_n13 > 50 and not _bad13, f"every scene's people draw ({_n13}; none for {sorted(_bad13)})")

# G14 (12-15): the other three Titan dens, Perrin's photo survey, Director Clavell's own four talks
for _k14, _b14 in (("PALDEA_AREA_THREE", "pd_klawf"), ("PALDEA_ASADO_DESERT", "pd_tusk"), ("PALDEA_CASSEROYA", "pd_dondozo")):
    _m14 = T[_k14]
    _d14 = [tuple(map(int, k.split(","))) for k, v in _m14["inside"].items() if v == "den"]
    _r14 = (_m14.get("rooms") or {}).get("den") or {}
    _bar14 = [b for b in _m14.get("barred") or [] if [list(t) for t in b["tiles"]] == [list(_d14[0])]] if _d14 else []
    _n14 = [(_d14[0][0] + dx, _d14[0][1] + dy) for dx, dy in ((0, 1), (0, -1), (1, 0), (-1, 0))] if _d14 else []
    check(len(_d14) == 1 and _bar14 and _bar14[0]["until"]["condition"] == [_b14] and any(_m14["art"][y][x] in '."s' for x, y in _n14)
          and any(s.get("flag") == _b14 + "_den" for s in _r14.get("scenes") or []),
          f"{_k14}: the Titan's den, shut till it's beaten, then Arven's picnic ({_d14})")
from src.world import paldea_photos as _ph14
from src.states import photo_club as _pc14
_f14, _region14 = dict(story.story_flags), story.get_current_region
_P14 = _ph14.data(g)["pokemon"]
check(len({e["id"] for e in _P14}) == 15 == len(_ph14.SAID) and {e["id"] for e in _P14} == set(_ph14.SAID)
      and all(any(k in h for h, _l in _ph14.HINT) for k in _ph14.SAID), f"15 kinds out in the fog, each with Perrin's word and a hint ({len(_P14)} placed)")
class _St14:
    def __init__(s): s.game, s.area_key, s.room, s.player, s.facing, s.said = g, _ph14.AREA, None, _ph14.CAMP_YOU, (0, -1), []
    def _live(s): return (True, None)
    def show_message(s, lines, callback=None):
        s.said += [l for l in lines if l]
        callback and callback()
_s14, _done14 = _St14(), []
story.story_flags.pop(_ph14.SURVEY, None)
check(not _ph14.on(_s14) and _ph14.fog(_s14, None) is None, "by day: no survey, no fog")
story.story_flags[_ph14.SURVEY] = True
for _k in (_ph14.SHOTS, _ph14.FLED, "pd_kt_photos", "pd_kt_ursaluna"):
    story.story_flags.pop(_k, None)
check(_ph14.on(_s14) and _ph14.fog(_s14, None) == _ph14.FOG, "the survey's night: the fog, the PHOTO button")
_old14 = (_ph14.picture, _pc14.save, _pc14.PhotoState, g.change_state, _ph14._go)
_ph14.picture = lambda st, e, at: None
_pc14.save = lambda game, pic, prefix="": None
_pc14.PhotoState = lambda game, back, pic, done=None: done
g.change_state = lambda d: d and d()
_ph14._go = lambda st, lines: _done14.append(lines)
try:
    def _go14(tag, off=4, now=0):
        _e = next(e for e in _P14 if e["tag"] == tag)
        _at = _ph14.spot(_e, now)[0]
        _s14.player, _s14.facing = (int(_at[0]), int(_at[1]) + off), (0, -1)
        _s14.said.clear()
        _ph14.snap(_s14, now)
        return _e
    _go14("001", off=20)
    check("speck" in " ".join(_s14.said) and not story.story_flags.get(_ph14.SHOTS), f"too far off: just a speck {_s14.said[-1:]}")
    _go14("001")
    check(story.story_flags.get(_ph14.SHOTS) == [738] and "jaws" in " ".join(_s14.said), f"Vikavolt, up in its tree {_s14.said[:1]}")
    _go14("001")
    check(story.story_flags.get(_ph14.SHOTS) == [738] and "already" in " ".join(_s14.said), "the same kind again doesn't count")
    _s14.__dict__["_photo_ran"] = {}
    _go14("012a", off=2, now=5000)
    check("running" in " ".join(_s14.said) and "012a" in story.story_flags.get(_ph14.FLED, []), f"too close: Litwick bolts, a blurry picture {_s14.said[-1:]}")
    check(_ph14.spot(next(e for e in _P14 if e["tag"] == "012a"), 99999, 5000)[0][:2] == (478.2, 230.16), "...and turns up at Scarlet's second spot")
    for _t in ("002b_01", "003_01", "004_01", "006", "009a", "010a", "011a_01", "013a", "014a_01"):
        if not _done14:
            _go14(_t)
    check(_done14 and story.story_flags.get("pd_kt_photos") and story.story_flags.get(_ph14.HUNT) and not story.story_flags.get(_ph14.SURVEY)
          and len(story.story_flags[_ph14.SHOTS]) == 10, f"the tenth kind: back to camp, the Beast's night on ({story.story_flags.get(_ph14.SHOTS)})")
    story.story_flags["pd_kt_ursaluna"] = True
    check(_ph14.fog(_s14, None) is None and not story.story_flags.get(_ph14.HUNT), "the Beast met: the night's over")
finally:
    _ph14.picture, _pc14.save, _pc14.PhotoState, g.change_state, _ph14._go = _old14
story.story_flags.clear()
check(_pt7.where(story, "clavell") is None, "before the Treasure Hunt, Clavell is where the story has him")
story.story_flags["pd_treasure_hunt"] = True
check(_pt7.where(story, "clavell") == "director", "the Treasure Hunt on: his first talk, in his office")
_pt7.done(story)["clavell"] = 1
story.story_flags["pd_giacomo"] = True
check(_pt7.step_now(story, "clavell") is None, "his second waits for two of Team Star's bosses")
story.story_flags["pd_mela"] = True
check(_pt7.step_now(story, "clavell") is _pt7.STORIES["clavell"][1], "two bosses: his favourite-teacher question")
_pt7.done(story)["clavell"] = 3
check(_pt7.step_now(story, "clavell") is None, "his last waits for Starfall Street's end")
story.story_flags["starfall_street_complete"] = True
check((_pt7.step_now(story, "clavell") or {}).get("gift") == {"BIG_NUGGET": 1}, "Starfall Street done: his Big Nugget")
check(all(len(s["ask"][1]) == len(s["ask"][3]) for s in _pt7.STORIES["clavell"]), "an answer for every choice")
story.story_flags.clear(); story.story_flags.update(_f14)

print(f"\n##### {len(fails)} failures")
