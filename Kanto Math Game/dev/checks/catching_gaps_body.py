# The catching gaps the encyclopedia found (12-17): Kalos's cracked rocks use X / Y's own Rock Smash slots, the incense babies and
# Phione hatch as in the games, the incenses have their canon spots, and Sinnoh's version Pokemon, Paldea's trade evolutions and
# Lumiose's Pokemon outside the Wild Zones have theirs.
#   bash dev/checks/run.sh catching_gaps
import json
import random

from src.pokemon import breeding, evolution
from src.pokemon.data import Pokemon
from src.states.overworld import CityState, PlayState   # noqa: F401 (unova_lib's town() / walked() use them)
from src.states.battle import WildBattleState
from src.world import wild_tables as wt, levels

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


g.live3d_headless = True; g.dungeon_routes = True; g.walk_towns = True
g.data.save = lambda *a, **k: None
said = []
exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())
flags = story.story_flags
_tm = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
_AD = g.loader.area_data
_SP = _AD["STORY_PROGRESSION"]


def opts(m):
    for o in m.get("people") or []:
        for c in (o if isinstance(o, list) else [o]):
            if isinstance(c, dict):
                yield c


def shot(name):
    g.current_state.draw()
    pygame.image.save(pygame.display.get_surface(), f"{S}/catching_gaps_{name}.png")


def stocks(o):
    if isinstance(o, dict):
        if isinstance(o.get("stock"), list):
            yield [str(x) for x in o["stock"]]
        for v in o.values():
            yield from stocks(v)
    elif isinstance(o, list):
        for v in o:
            yield from stocks(v)


print("1) Kalos's Rock Smash slots")
story.enter_region("KALOS")
for area in ("AZURE_BAY", "TERMINUS_CAVE", "KALOS_ROUTE_8", "KALOS_ROUTE_12", "KALOS_ROUTE_13", "KALOS_ROUTE_18"):
    sl = wt.slots(_SP[area], "rock_smash")
    story.current_area_key, story.last_area_key = area, None
    st = PlayState(g)
    got = [st._wild_for_pool(random.Random(i), "smash") for i in range(60)]
    ok = all(p and any(p.id == s[0] and s[3] <= p.level <= s[4] for s in sl) for p in got)
    check(sl and ok and len({p.id for p in got}) == len({s[0] for s in sl}),
          f"{area}: a broken rock hides its own slots' Pokemon at their levels ({sorted({(p.id, p.level) for p in got if p})[:4]})")
check("rock_smash" in wt.KINDS, "\"rock_smash\" is one of wild_tables' kinds")

print("2) the babies")


def mon(pid, sex=None, item=None):
    m = Pokemon(g.loader.fetch_specific(pid), g.assets)
    m.gender = sex
    m.held_item = item
    return m


for r in ("JOHTO", "HOENN", "SINNOH", "KALOS"):
    story.enter_region(r)
for root, (baby, incense) in sorted(breeding.INCENSE_BABIES.items()):
    f, d = mon(root, "F"), mon(132)
    plain = breeding.egg_species(g, f, d)
    f.held_item = incense
    mine = breeding.egg_species(g, f, d)
    f.held_item, d.held_item = None, incense
    theirs = breeding.egg_species(g, f, d)
    d.held_item = "LEFTOVERS"
    other = breeding.egg_species(g, f, d)
    check((plain, mine, theirs, other) == (root, baby, baby, root), f"{f.name}: {incense} on either parent hatches #{baby}, else #{root} ({plain}, {mine}, {theirs}, {other})")
f = mon(242, "F", "LUCK_INCENSE")
check(breeding.egg_species(g, f, mon(132)) == 440, "Blissey, too: Happiny")
check(breeding.egg_species(g, mon(490), mon(132)) == 489 and breeding.egg_species(g, mon(489), mon(132)) == 489, "Manaphy's Egg is Phione, and so is Phione's")
egg = breeding.make_egg(g, mon(143, "F", "FULL_INCENSE"), mon(143, "M"), random.Random(2))
check(egg.is_egg and egg.id == 446, f"the Egg itself: Munchlax ({egg.id})")
was = story.visited_regions
story.visited_regions = lambda: {"KANTO"}
story_region, story.get_current_region = story.get_current_region, lambda: "KANTO"
check(breeding.egg_species(g, mon(183, "F", "SEA_INCENSE"), mon(132)) == 183, "Kanto alone: no Azurill till a later region is played (the region rule)")
story.get_current_region = lambda: "PALDEA"
story.visited_regions = lambda: {"PALDEA"}
check(breeding.egg_species(g, mon(183, "F"), mon(132)) == 298, "Paldea: no incense needed, as in Scarlet and Violet")
story.visited_regions, story.get_current_region = was, story_region

print("3) the incenses' spots")
nine = {i for _b, i in breeding.INCENSE_BABIES.values()}
stall = next((s for s in stocks(_tm["COUMARINE_CITY"]) if any(x.startswith("SEA_INCENSE") for x in s)), [])
check({x.split("$")[0] for x in stall} == nine and all(x.endswith("$9600") for x in stall), f"Coumarine's stall sells all nine, $9600 each ({len(stall)})")
from src.pokemon import items as itemlib
check(all(itemlib.price(i) for i in nine), "every incense has a price")
for area, item in (("KANTO_ROUTE_15", "ROSE_INCENSE"), ("CERULEAN_CAVE", "SEA_INCENSE"), ("CERULEAN_CAVE", "ODD_INCENSE"), ("DIGGLETT_CAVE", "ROCK_INCENSE")):
    o = next((o for o in _SP[area]["route_menu"] if item in str(o.get("event"))), None)
    fl = _tm[area].get("floors") or [_tm[area]]
    there = [i for i, m in enumerate(fl) if o and o["text"] in (m.get("people") or [])]
    counts = all(sum(r.count("N") for r in m["art"]) == len(m.get("people") or []) for m in fl)
    check(o and len(there) == 1 and counts, f"{area}: {item} on its floor ({there})")
    if len(there) == 1:
        story.enter_region("KANTO")
        story.current_area_key = area
        st = PlayState(g)
        check(any(str(x.get("text")) == o["text"] for x in st.area_data["route_menu"]), "...and the route knows it")
_v = town("VERMILLION_CITY", (12, 20), face=(0, -1))
shot("vermilion")
luck = next((c for c in opts(_tm["VERMILLION_CITY"]) if "LUCK_INCENSE" in str(c.get("event"))), None)
check(luck and "LUCK_INCENSE" in luck["event"]["gift_item"], "Vermilion: Luck Incense")

print("4) Sinnoh's version Pokemon")
for area, part, pid in (("ETERNA_FOREST", "night", 200), ("ETERNA_FOREST", "night", 198), ("LOST_TOWER", "night", 200), ("LOST_TOWER", "night", 198),
                        ("SINNOH_ROUTE_218", "wild", 431), ("SINNOH_ROUTE_222", "wild", 431), ("SINNOH_ROUTE_206", "wild", 434),
                        ("SINNOH_ROUTE_214", "wild", 434), ("SINNOH_ROUTE_221", "wild", 434)):
    pools = [_AD[_SP[area][k + "_pool_percentages"]] for k in (("night",) if part == "night" else ("wild", "morning", "day", "night")) if _SP[area].get(k + "_pool_percentages")]
    check(pools and all(str(pid) in q and abs(sum(q.values()) - 100) < 1 for q in pools), f"{area}: #{pid} ({part}; {len(pools)} tables)")

print("5) Paldea's trade evolutions")
cords = [s for k, m in _tm.items() if k.startswith("PALDEA") for s in stocks(m) if any(x.startswith("LINKING_CORD") for x in s)]
check(len(cords) == 5, f"the five Delibird Presents sell the Linking Cord ({len(cords)})")
story.enter_region("PALDEA"); story.current_area_key = "PALDEA_MESAGOZA"
from src.states.systems.mart import PokeMartState
story.badges["PALDEA"] = ["a", "b", "c"]
shelf = PokeMartState(g, g.current_state, stock=cords[0])._shop_items() if cords else []
check("LINKING_CORD" in shelf, f"on the shelf from three badges ({story.get_current_region()}, {story.badges.get('PALDEA')}, {shelf[:12]})")

print("6) Lumiose outside the Wild Zones")
story.enter_region("KALOS")
wilds = {}
for k, m in _tm.items():
    for rn, mm in [(None, m)] + list((m.get("rooms") or {}).items()):
        for c in opts(mm):
            ev = c.get("event") if isinstance(c.get("event"), dict) else {}
            if (ev.get("wz_alpha") or [None])[0] == 0:
                wilds[ev["wz_alpha"][1]] = (k, rn, c)
want = {568, 702, 511, 513, 515, 280, 684, 147, 704, 607, 374, 375}
check(want <= {c["event"]["wild"][0][0] for _k, _r, c in wilds.values()}, f"all the missing ones stand somewhere ({len(wilds)} spots)")
check(sorted(wilds) == list(range(len(wilds))), "every spot its own number")
import re
SET = set(re.findall(r'"flag": "(za_[a-z0-9_]+)"', open("assets/data/town_maps.json", encoding="utf-8").read()))
check(all(c["condition"][1] in SET for _k, _r, c in wilds.values()), "each waits on a flag the story sets")
story.starting_region = "LUMIOSE"
flags.update({"lumiose_active": True, "za_started": True})
flags.update({c["condition"][1]: True for _k, _r, c in wilds.values()})
from src.world import kalos_wild_zones as wz
for n, (k, rn, c) in sorted(wilds.items()):
    m = _tm[k]["rooms"][rn] if rn else _tm[k]
    ns = [(x, y) for y, r in enumerate(m["art"]) for x, ch in enumerate(r) if ch == "N"]
    x, y = next(t for t, o in zip(ns, m["people"]) if any(q is c for q in (o if isinstance(o, list) else [o])))
    side = next(((a, b) for a, b in ((x, y + 1), (x - 1, y), (x + 1, y), (x, y - 1)) if m["art"][b][a] == "."), None)
    t = town(k, side, room=rn)
    pid, _o, lo, hi = c["event"]["wild"][0]
    seen = t._shown(c)
    if n in (0, 4, 7, 10, 17):
        shot("spot%d" % n)
    t.facing = (x - side[0], y - side[1])
    talk(t, c["text"])
    until(("WildBattleState",))
    b = g.current_state
    ok = isinstance(b, WildBattleState) and b.opponent_pokemon.id == pid and lo <= b.opponent_pokemon.level <= hi
    check(seen and ok and flags.get(wz.alpha_flag(0, n)) and not t._shown(c), f"{c['text']} ({k}{'/' + rn if rn else ''}): a battle, then gone till tomorrow")
check([702, 53, 54] in wz.ZONES[20]["mons"], "Dedenne in Wild Zone 20")

print("7) Rock Smash on a map walked as a town")
story.enter_region("JOHTO")
story.inventory["HM_ROCK_SMASH"] = 1
story.badges["JOHTO"] = ["Zephyr", "Hive", "Plain", "Fog", "Storm", "Mineral", "Glacier", "Rising"]
story.current_area_key, story.last_area_key = "CIANWOOD_CITY", None
g.walk_town_pos = g.walk_town_room = None
t = CityState(g)
t.town_map["wild_tables"] = {"ALL": {"rock_smash": [[557, 0, 100, 41, 43]]}}
was, type(t).SMASH_WILD = type(t).SMASH_WILD, 1.0
rock = next((x, y) for y, r in enumerate(t.grid) for x, ch in enumerate(r) if ch == "0")
t._town_smash(rock)
b = g.current_state
check(isinstance(b, WildBattleState) and b.opponent_pokemon.id == 557 and 41 <= b.opponent_pokemon.level <= 43, "the map's own slots come first, level and all")
type(t).SMASH_WILD = was
print("Luck Incense: twice the prize money, once its holder has fought; not four times with the Amulet Coin")
from src.states.battle import TrainerBattleState
_lead = next(p for p in story.player_team if p is not None and p.current_hp > 0)
_coin, _held = story.inventory.pop("AMULET_COIN", 0), getattr(_lead, "held_item", None)


def _prize(held, coin):
    _lead.held_item = held
    story.inventory["AMULET_COIN"] = coin
    tb = TrainerBattleState(g, [Pokemon(g.loader.fetch_specific(19), g.assets)], trainer_class="YOUNGSTER", trainer_name="Ingo")
    tb._note_participant()
    return tb._double_prize()


check([_prize(None, 0), _prize("LUCK_INCENSE", 0), _prize(None, 1), _prize("LUCK_INCENSE", 1)] == [False, True, True, True], "held, it doubles; nothing held, it doesn't")
_lead.held_item = _held; story.inventory["AMULET_COIN"] = _coin
print(f"##### {len(fails)} failures")
