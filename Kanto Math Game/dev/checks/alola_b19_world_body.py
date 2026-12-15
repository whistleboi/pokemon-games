# Alola batch 19, the world side (12-01): dev/builders/town_maps/alola_b19_world.py + src/world/alola_side.py's batch 19
# keys + walk_town's town "wild_patches". Glue after harness_head.py:
#   bash dev/checks/run.sh alola_b19_world
import json
from src.states.overworld import CityState, PlayState   # noqa: F401 (unova_lib uses them)

fails = []
said = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())
g.live3d_headless = True; g.dungeon_routes = True; g.walk_towns = True
story.starting_region = "ALOLA"
TM = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
GEO = json.load(open("dev/builders/town_maps/alola_geo.json", encoding="utf-8"))
from src.world import alola_side as _as
from src.states.systems.pick_list import PickListState
from src.states.battle import WildBattleState


def opts(m):
    return [c for o in m.get("people") or [] for c in (o if isinstance(o, list) else [o]) if isinstance(c, dict)]


def evs(m):
    return [c.get("event") or {} for c in opts(m)]


def flagged(m, f):
    return [c for c in opts(m) if (c.get("event") or {}).get("flag") == f]


def side(st, ev):
    """Run an alola_side event on a town state; what it says lands in `said`."""
    said.clear()
    _as.event(st, ev, list(ev.get("lines") or []), lambda lines: (said.extend(lines), st.show_message(lines)))
    settle(40)
    return g.current_state


def pick(value):
    cur = g.current_state
    if isinstance(cur, PickListState):
        cur.pick(value)
        settle(40)
        return True
    return False


print("1-2) Hau'oli's Shopping Mall")
mall = TM["HAUOLI_CITY"]["rooms"]["mall"]
trash = [c for c in opts(mall) if c.get("text") == "Trash"]
check(len(trash) == 4 and all("time:night" in c["condition"] for c in trash), f"four bits of trash, at night ({len(trash)})")
jan = flagged(mall, "al_mall_round")
check(len(jan) == 1 and jan[0]["event"]["gift_item"] == {"TM256": 1}
      and all("al_mall_trash_%d" % i in jan[0]["condition"] for i in range(1, 5)), "the Janitor's TM Round (TM256) once it's all picked up")
check(any(e.get("gift_item") == {"GREAT_BALL": 5} for e in evs(mall)), "the Ride Show's five Great Balls (by day)")
check(any(e.get("gift_item") == {"MAX_POTION": 1} and e.get("flag") == "al_mall_bewear" for e in evs(mall)), "the Bewear show's Max Potion")
_ant = [e for e in evs(mall) if "ADAMANT_ORB" in (e.get("stock") or [])]
check(len(_ant) == 1 and {"RED_ORB", "BLUE_ORB"} <= set(_ant[0]["stock"]), "Antiquities sells the Red and Blue Orbs too")

print("3) Paniola Town")
pan = TM["PANIOLA_TOWN"]
_milk = [c for c in opts(pan) if c.get("text") == "Miltank"]
check(len(_milk) == 1 and _milk[0]["event"].get("daily") and _milk[0]["event"]["gift_item"] == {"MOOMOO_MILK": 1},
      "the Miltank's Moomoo Milk, once a day")
_ns = sorted((y, x) for y, r in enumerate(pan["art"]) for x, c in enumerate(r) if c == "N")
_my, _mx = _ns[next(i for i, o in enumerate(pan["people"]) if any(isinstance(c, dict) and c.get("text") == "Miltank"
                                                                 for c in (o if isinstance(o, list) else [o])))]
_near = next((_mx + a, _my + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)) if pan["art"][_my + b][_mx + a] in '."s')
st = town("PANIOLA_TOWN", _near)
story.inventory["MOOMOO_MILK"] = 0
talk(st, "Miltank"); talk(st, "Miltank")
check(story.inventory.get("MOOMOO_MILK", 0) == 1, f"talked to twice: one bottle today ({story.inventory.get('MOOMOO_MILK')}; {heard()[-80:]})")
_buy = [c for c in opts(pan) if (c.get("event") or {}).get("buyer")]
check(len(_buy) == 1 and _buy[0]["condition"] == ["world:alola_side:buyer_here"] and _buy[0]["event"]["buyer"]["price"] == 5000,
      "the old man by the Center: one item a day for $5,000")
story.story_flags.pop("al_paniola_buyer", None)
_want = _as.buyer_wants("al_paniola_buyer", _buy[0]["event"]["buyer"]["items"])
story.inventory[_want] = 1
_m0 = story.money
side(st, _buy[0]["event"]); pick("yes")
check(story.money == _m0 + 5000 and story.inventory.get(_want) == 0 and not story.special_condition("world:alola_side:buyer_here"),
      f"sold him today's {_want}: $5,000, and he's gone till tomorrow ({story.money - _m0})")

print("4) Royal Avenue")
ra = TM["ROYAL_AVENUE"]
_mala = TM["ROYAL_AVENUE"]["rooms"]["house_143"]
check(any(e.get("take_item") == {"MOOMOO_MILK": 1} and e.get("gift_item") == {"BIG_MALASADA": 1} for e in evs(_mala))
      and any(e.get("stock") == ["BIG_MALASADA"] for e in evs(_mala)), "the Malasada Shop: Mala's swap, Big Malasadas for sale")
from src.pokemon import items as _items
check(_items.info("BIG_MALASADA").get("cure") == "all" and _items.price("BIG_MALASADA") == 350, "the Big Malasada: cures any status, $350")
check(any("lead_friend:255" in (c.get("condition") or []) for c in opts(TM["ROYAL_AVENUE"]["rooms"]["house_155"])),
      "the Pokemon Fan Club's chairman (USUM's, next door)")
_ken = flagged(ra, "al_ra_kenway")
check(len(_ken) == 1 and _ken[0]["event"]["battle"]["team"] == [745] and _ken[0]["event"]["battle"]["levels"] == [48]
      and _ken[0]["event"]["battle"]["rewards"].get("DAWN_STONE") == 1, "Youngster Kenway: Lycanroc Lv. 48, a Dawn Stone")
check(any(e.get("gift_item") == {"IRON": 1} for e in evs(ra)) and any(e.get("gift_item") == {"POWER_BELT": 1} for e in evs(ra))
      and any(e.get("take_item") == {"COBA_BERRY": 1} and e.get("gift_item") == {"TM064": 1} for e in evs(ra)),
      "the well's Iron, Tigrudo's Power Belt, Macho 'Mon's TM Bulk Up for a Coba Berry")
mm = TM["ROYAL_AVENUE"]["rooms"]["megamart"]
check(any((e.get("daily_berry") or {}).get("berries") for e in evs(mm)), "the Megamart's free Berry a day")
check(any(e.get("gift_item") == {"LEMONADE": 1} and "al_r6_grunt" in c.get("condition", []) for c in opts(mm) for e in [c.get("event") or {}]),
      "the Drifloon's Lemonade (after the Route 6 grunts)")
_kage = flagged(mm, "al_eevee_kagetora")
_ee = ["polly", "chad", "jane", "ishaan", "braiden", "rea", "linnea", "kira"]
check(len(_kage) == 1 and all("al_eevee_" + n in _kage[0]["condition"] for n in _ee)
      and _kage[0]["event"]["battle"]["team"] == [133] and _kage[0]["event"]["battle"]["rewards"].get("EEVIUM_Z") == 1,
      "Kagetora: after all eight Eevee Users, Eevee Lv. 57, the Eevium Z")
_where = {"polly": ("HAUOLI_OUTSKIRTS", "school"), "chad": ("HEAHEA_CITY", "hotel"), "jane": ("MALIE_CITY", "community"),
          "ishaan": ("BLUSH_MOUNTAIN", "plant"), "braiden": ("HAUOLI_CEMETERY", None), "rea": ("IKI_TOWN", None),
          "linnea": ("HANO_BEACH", None), "kira": ("SEAFOLK_VILLAGE", "steelix")}
_found = {n for n, (a, r) in _where.items() if flagged(TM[a]["rooms"][r] if r else TM[a], "al_eevee_" + n)
          and all("al_eevee_met" in c["condition"] for c in flagged(TM[a]["rooms"][r] if r else TM[a], "al_eevee_" + n))}
check(_found == set(_ee), f"the eight Eevee Users at their places, only after Kagetora ({sorted(set(_ee) - _found)} missing)")

print("5) Konikoni City and the Ditto Five")
ko = TM["KONIKONI_CITY"]
check(any(e.get("stock") == ["TM045", "TM027", "TM039", "TM239", "TM028"] for e in evs(ko)),
      "the TM stall: Venoshock, Aerial Ace, Low Sweep, Steel Wing, Bulldoze")
_ol = TM["KONIKONI_CITY"]["rooms"]["olivia"]
check(any("FIRE_STONE" in (e.get("stock") or []) for e in evs(_ol)) and any(e.get("fossil_shop") for e in evs(_ol)),
      "Olivia's shop: the stones, and the Fossils (one each)")
_pol = TM["ALOLA_ROUTE_9"]["rooms"]["police"]
_dit = [e["wild_flag"] for m in (_pol, ko, TM["KONIKONI_CITY"]["rooms"]["restaurant"]) for e in evs(m) if e.get("wild_flag")]
check(sorted(d["flag"] for d in _dit) == ["al_ditto_%d" % n for n in range(1, 6)] and all(d["id"] == 132 and d["level"] == 29 for d in _dit),
      "the Ditto Five: five Ditto Lv. 29 (the station, then Konikoni)")
_pay = [e for e in evs(_pol) if str(e.get("flag", "")).endswith("_paid")]
check(sum(e["gift_item"]["money"] for e in _pay) == 100000 and sum(1 for e in _pay if e["gift_item"].get("FOCUS_BAND")) == 1,
      "the officer's rewards: $100,000 in all, and a Focus Band for all five")
st = town("PANIOLA_TOWN", _near)
story.story_flags.pop("al_ditto_1", None)
_d1 = next(e for e in evs(_pol) if (e.get("wild_flag") or {}).get("flag") == "al_ditto_1")
cur = side(st, _d1)
cur = getattr(cur, "next_state", None) or cur
check(isinstance(cur, WildBattleState) and cur.victory_flag == "al_ditto_1" and cur.opponent_pokemon.id == 132,
      f"the disguised officer: a wild Ditto battle whose win or catch counts ({type(cur).__name__})")

print("6) the Fossil Restoration Center and the Fossil seller")
_fc = TM["ALOLA_ROUTE_8"]["rooms"]["fossil"]
check(any(e.get("fossil_restore") for e in evs(_fc)), "Route 8's Breeder restores Fossils")
st = town("PANIOLA_TOWN", _near)
story.inventory["HELIX_FOSSIL"] = 1
_n0 = len([p for p in story.player_team if p]) + len([p for p in story.pc_pokemon if p])
side(st, {"world": "alola_side", "fossil_restore": {"level": 15}}); pick("HELIX_FOSSIL")
_all = [p for p in story.player_team if p] + [p for p in story.pc_pokemon if p]
check(story.inventory.get("HELIX_FOSSIL") == 0 and len(_all) == _n0 + 1 and any(p.id == 138 and p.level == 15 for p in _all),
      f"a Helix Fossil restored: Omanyte Lv. 15 ({heard()[-80:]})")
st = town("PANIOLA_TOWN", _near)
_shop = next(e for e in evs(_ol) if e.get("fossil_shop"))
story.money = 20000
for _k in [k for k in story.story_flags if k.startswith("al_konikoni_fossil_")]:
    story.story_flags.pop(_k)
side(st, _shop)
_rows = [v for _l, v in getattr(g.current_state, "choices", [])]
_side = "sun" if story.special_condition("world:alola_story:version_sun") else "moon"
check(_rows == _shop["fossil_shop"][_side], f"the side's five Fossils on offer ({_rows})")
pick(_rows[0])
check(story.money == 13000 and story.inventory.get(_rows[0]) == 1, f"one bought for $7,000 ({story.money})")
side(st, _shop)
check(_rows[0] not in [v for _l, v in getattr(g.current_state, "choices", [])], "one of each only")
pick(None)

print("7) Black Belt Greg")
_greg = flagged(TM["DIGLETTS_TUNNEL"], "al_tunnel_greg")
check(len(_greg) == 1 and "world:alola_side:cleared:DIGLETTS_TUNNEL" in _greg[0]["condition"]
      and _greg[0]["event"]["battle"]["team"] == [297] and _greg[0]["event"]["battle"]["rewards"].get("MAX_REVIVE") == 1,
      "Greg (Hariyama Lv. 23) after the tunnel's trainers: a Max Revive")
_saved = dict(story.defeated_trainers)
story.defeated_trainers["DIGLETTS_TUNNEL"] = set()
_c0 = story.special_condition("world:alola_side:cleared:DIGLETTS_TUNNEL")
story.defeated_trainers["DIGLETTS_TUNNEL"] = {0, 1, 2}
check(not _c0 and story.special_condition("world:alola_side:cleared:DIGLETTS_TUNNEL"), "cleared: only once every trainer's beaten")
story.defeated_trainers.clear(); story.defeated_trainers.update(_saved)

print("8) Nanu's last briefing")
_sf = TM["SEAFOLK_VILLAGE"]["rooms"]["restaurant"]
_m13 = TM["ALOLA_ROUTE_13"]["rooms"]["motel_249"]
check(len(flagged(_sf, "al_ub5")) == 2 and not flagged(_m13, "al_ub5")
      and all(e["battle"]["name"] == "Island Kahuna Nanu" for e in (c["event"] for c in flagged(_sf, "al_ub5"))),
      "Nanu's battle and the UB-05 brief at Seafolk's restaurant, not the motel")
check(len(flagged(_m13, "al_ub4")) == 2 and any("Seafolk" in " ".join((c.get("event") or {}).get("lines") or []) for c in opts(_m13)),
      "the motel keeps UB-04 and Nanu's story, sending you on to Seafolk")

print("9) water: the sea opened, the swimmers out on it")
for _k in ("ALOLA_ROUTE_7", "ALOLA_ROUTE_8", "HANO_BEACH", "KALAE_BAY"):
    _o = sum(r.count("o") for r in TM[_k]["art"])
    check(_o > "".join(GEO[_k]["rows"]).count("o"), f"{_k}: its sea is surf water now ({_o} tiles)")
_hb = TM["HANO_BEACH"]
_xs = [(x, y) for y, r in enumerate(_hb["art"]) for x, c in enumerate(r) if c == "X"]
check(len(_xs) == 6 and all(sum(_hb["art"][y + b][x + a] == "o" for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))
                                if 0 <= y + b < len(_hb["art"]) and 0 <= x + a < len(_hb["art"][0])) >= 2 for (x, y), n in zip(_xs, _hb["trainer_spots"]) if n.startswith("Swimmer ")),
      f"Hano Beach's six trainers, the five Swimmers out on the water ({_xs})")
check(all(c[0] > 4 for c in _xs) and all(r[:5].count("o") == 0 for r in _hb["art"]), "the resort's side of the seam still shut")
_r7 = [c for c in opts(TM["ALOLA_ROUTE_7"]) if str(c.get("text", "")).startswith("Swimmer") and (c.get("event") or {}).get("battle")]
check(len(_r7) == 4, f"Route 7's four swimmers ({[c['text'] for c in _r7]})")
_kf = flagged(TM["ALOLA_ROUTE_8"], "al_r8_karate")
check(len(_kf) == 1 and _kf[0]["event"]["battle"].get("double") and _kf[0]["event"]["battle"]["team"] == [66, 66],
      "Route 8's Karate Family: a double battle out in the south-west water")
check(any((c.get("event") or {}).get("gift_item") == {"PRISM_SCALE": 1} for c in opts(TM["KALAE_BAY"])), "Kala'e Bay's Prism Scale")

print("10) the Hau'oli Outskirts' beach grass")
_ho = TM["HAUOLI_OUTSKIRTS"]
_wp = _ho.get("wild_patches") or []
check(len(_wp) == 1 and len(_wp[0]["tiles"]) > 50 and _wp[0]["pool"] == {"278": 50, "686": 30, "79": 20},
      f"one patch: the beach grass's Wingull / Inkay / Slowpoke ({len(_wp[0]['tiles']) if _wp else 0} tiles)")
_t = tuple(_wp[0]["tiles"][0])
st = town("HAUOLI_OUTSKIRTS", _t)
st.GRASS_RATE = 1.0
story.repel_routes = 0
_ids = set()
for _ in range(12):
    st.anim_from = None
    if st._grass_wild(_t):
        b = g.current_state
        _ids.add((b.opponent_pokemon.id, 4 <= b.opponent_pokemon.level <= 7))
        st = town("HAUOLI_OUTSKIRTS", _t); st.GRASS_RATE = 1.0
check(_ids and {i for i, _l in _ids} <= {278, 686, 79} and all(l for _i, l in _ids), f"the beach grass: its own Pokemon, Lv. 4-7 ({sorted(_ids)})")
_t2 = next((x, y) for y, r in enumerate(_ho["art"]) for x, c in enumerate(r) if c == '"' and [x, y] not in _wp[0]["tiles"])
st = town("HAUOLI_OUTSKIRTS", _t2); st.GRASS_RATE = 1.0
_ids2 = set()
for _ in range(12):
    st.anim_from = None
    if st._grass_wild(_t2):
        _ids2.add(g.current_state.opponent_pokemon.id)
        st = town("HAUOLI_OUTSKIRTS", _t2); st.GRASS_RATE = 1.0
check(_ids2 and not (_ids2 & {278, 686, 79}), f"the other grass keeps the outskirts' own table ({sorted(_ids2)})")

print("11) Poni Wilds' Berry piles: the Coba Berry")
_pw = TM["PONI_WILDS"]
_piles = [c for c in opts(_pw) if (c.get("event") or {}).get("berry_pile")]
check(len(_piles) == 3 and sum("COBA_BERRY" in c["event"]["berry_pile"]["berries"] for c in _piles) == 1
      and all(c["event"]["berry_pile"]["crab"] == [739, 41, 44] for c in _piles),
      "three piles under its Berry trees, the north-east one's list with the Coba Berry, a Crabrawler Lv. 41-44 in each")
_ne = next(c for c in _piles if "COBA_BERRY" in c["event"]["berry_pile"]["berries"])
_r3 = [c for c in opts(TM["ALOLA_ROUTE_3"]) if (c.get("event") or {}).get("berry_pile")]
check(len(_r3) == 1 and "berries" not in _r3[0]["event"]["berry_pile"], "(Route 3's pile keeps its own Berries)")
_ns = sorted((y, x) for y, r in enumerate(_pw["art"]) for x, c in enumerate(r) if c == "N")
_py, _px = _ns[next(i for i, o in enumerate(_pw["people"]) if any(c == _ne for c in (o if isinstance(o, list) else [o])))]
_near = next((_px + a, _py + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)) if _pw["art"][_py + b][_px + a] in '."s')
_k = _ne["event"]["berry_pile"]["key"]
story.story_flags.pop(_k, None); story.story_flags.pop(_k + "_ever", None)
story.inventory["LIECHI_BERRY"] = story.inventory["COBA_BERRY"] = 0
cur = side(town("PONI_WILDS", _near), _ne["event"])
from src.states.battle_many import SosBattleState as _Sos   # (gap G9: a wild one in Alola may call for help)
check(story.inventory.get("LIECHI_BERRY") == 1 and isinstance(cur, (WildBattleState, _Sos)) and cur.opponent_pokemon.id == 739
      and 41 <= cur.opponent_pokemon.level <= 44, f"the first pick: the big pile's Liechi Berry, and a Crabrawler leaps out ({said[-2:]})")
import random as _rnd
_choice = _rnd.choice
_rnd.choice = lambda seq: "COBA_BERRY" if "COBA_BERRY" in seq else _choice(seq)
story.story_flags[_k] = "2000-01-01"
side(town("PONI_WILDS", _near), _ne["event"])
_rnd.choice = _choice
check(story.inventory.get("COBA_BERRY") == 1, "another day: a Berry from the tree's own list - a Coba Berry for Macho 'Mon's Black Belt")

print("12) after UB-05: the Route 13 motel, Seafolk, Looker's rest")
_m13 = TM["ALOLA_ROUTE_13"]["rooms"]["motel_249"]
check(not any("note on the table" in json.dumps(c) for c in opts(_m13))
      and all(("not:al_ub5" in (c.get("condition") or []) or "not:al_ub4" in (c.get("condition") or [])) for c in opts(_m13)
              if c.get("text") in ("Looker", "Nanu", "Anabel")),
      "the motel: no note, and nobody left in it once the Task Force has gone on to Seafolk")
_saved_f = dict(story.story_flags)
story.player_team = [mk(724)]
st = town("PONI_WILDS", _near)   # (any walked map: its _shown reads the story's flags)
story.story_flags.update(beat_alola_champion=True, al_ub1=True, al_ub2=True, al_ub3=True, al_ub4=True, al_ub5=True)
_shown = [c.get("text") for c in opts(_m13) if c.get("text") in ("Looker", "Nanu", "Anabel") and st._shown(c)]
check(not _shown, f"after UB-05's brief, nobody from the Task Force is there ({_shown})")
_sfr = TM["SEAFOLK_VILLAGE"]["rooms"]["restaurant"]
check(any(c.get("text") == "Anabel" and "not:al_ub_done" in c.get("condition", []) for c in opts(_sfr)),
      "Guzzlord caught: Anabel's back with Looker at the restaurant")
_m2 = TM["ALOLA_ROUTE_2"]["rooms"]["motel_2f"]
check(any(c.get("text") == "Looker" and c.get("condition") == ["al_ub_done"] and "Lanakila" in " ".join(c["event"]["lines"]) for c in opts(_m2))
      and all("not:al_ub3" in c.get("condition", []) for c in opts(_m2) if c.get("text") == "Anabel" and not (c.get("event") or {}).get("flag")
              and "al_ub2" in c.get("condition", [])),
      "the mission done: Looker rests in the Route 2 motel (the shining thing over Lanakila); Anabel's old word there ends")
story.story_flags.clear(); story.story_flags.update(_saved_f)

print("13) Secluded Shore and the old Ultra Space menu: gone (Ula'ula Beach and the Ultra Warp Ride's worlds are walked)")
_sp = g.loader.area_data["STORY_PROGRESSION"]
check("SECLUDED_SHORE" not in _sp and "ULTRA_SPACE" not in _sp and "ULAULA_BEACH" in _sp and "ULTRA_SPACE_CLIFF" in _sp,
      "STORY_PROGRESSION: no SECLUDED_SHORE (Sun and Moon's name for Ula'ula Beach) or ULTRA_SPACE (a menu-era hub)")
check(not any(k.startswith("SECLUDED_SHORE") or k == "ALOLA_ULTRA_SPACE_PERCENTAGES" for k in g.loader.area_data),
      "their wild tables went with them")
check(not any(t in ("SECLUDED_SHORE", "ULTRA_SPACE") for a in _sp.values() if isinstance(a, dict)
              for t in [a.get("next_area")] + [o.get("target_area") for o in a.get("route_menu") or [] if isinstance(o, dict)]),
      "nothing leads to them")



# (12-06, Checks' review: folded in from alola_open, the after-close cards' suite, now gone - each place's checks
#  in the suite that owns it)
def _fold_a5_finder():
    import json
    import pygame
    T = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
    FIG = json.load(open("assets/data/dungeon_sprites.json", encoding="utf-8"))["figures"]


    def opts(m):
        for o in m.get("people") or []:
            for c in (o if isinstance(o, list) else [o]):
                if isinstance(c, dict):
                    yield c


    def gifts(m):
        return [k for o in opts(m) for k in ((o.get("event") or {}).get("gift_item") or {})]
    print("A5) the Poke Finder")
    _spots = [(k, o) for k, m in T.items() for o in opts(m) if (o.get("event") or {}).get("minigame") == "poke_finder"]
    check(len(_spots) == 20, f"USUM's photo spots on the walked maps ({len(_spots)} of 21: the Megamart's is Acerola's trial)")
    from src.minigames import poke_finder as pf
    _fr = pygame.Rect(100, 100, 360, 240)
    check(pf.photo_score([{"x": 280, "y": 220}], _fr, 1.0) > pf.photo_score([{"x": 120, "y": 110}], _fr, 1.0) > 0
          and pf.photo_score([{"x": 900, "y": 900}], _fr, 1.0) == 0, "a photo scores by how near the middle (none outside the frame)")
    check(pf.version(0) == 1 and pf.version(1500) == 2 and pf.version(10000) == 3 and pf.version(100000) == 4,
          "Ver. 2 / 3 / 4 at 1,500 / 10,000 / 100,000 Thumbs-ups")
    _game_pf = pf.PokeFinder(g, lambda w: None, spot="t_spot", mons=[25, 54])
    _game_pf._play()
    for _ in range(pf.SHOTS):
        _game_pf.flash = 0
        _game_pf.aim = [_game_pf.mons[0]["x"], _game_pf.mons[0]["y"]]
        _game_pf.snap()
    check(_game_pf.phase == "WON" and story.story_flags.get(pf.TOTAL_FLAG, 0) >= _game_pf.likes > 0, f"six photos, Thumbs-ups added ({_game_pf.likes})")
    story.story_flags.pop(pf.TOTAL_FLAG, None); story.story_flags.pop(pf.BEST_FLAG % "t_spot", None)
    check(any(o.get("text") == "Trailer" for o in opts(T["PIKACHU_VALLEY"])), "Pikachu Valley's trailer")


_fold_a5_finder()

print(f"\n##### {len(fails)} failures")
