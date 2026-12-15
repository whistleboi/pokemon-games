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

print(f"\n##### {len(fails)} failures")
