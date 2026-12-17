# Scarlet's real water over Paldea's mainland (12-15: the sea at 27 m, the rivers, lakes and falls; kanto_handoff/
# paldea_rom_tools/sea_level.py): nobody stands under water or is cut off, the story is walked before the swimming ride,
# a save on ground that is water now wakes ashore, the rivers are swum from map to map, and their wild Pokemon.
#   bash dev/checks/run.sh paldea_sea
import json
from collections import deque
import numpy as np
from src.states.overworld import CityState, PlayState   # noqa: F401 (unova_lib uses them)
fails, said = [], []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())
g.dungeon_routes = g.walk_towns = g.live3d_headless = True
story = g.story_manager
T = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
AD = g.loader.area_data
SP = AD["STORY_PROGRESSION"]
OUT = {k: m for k, m in T.items() if (k.startswith("PALDEA_") or k in ("CABO_POCO", "LOS_PLATOS", "INLET_GROTTO")) and "edge_to" in m}
SEAS = [k for k in OUT if "_SEA_" in k]


def _vp_name(k):
    from src.world import version_pools
    return version_pools.pool_name(story, SP[k], SP[k]["surf_pool_percentages"])


LAND = set('.",s_()$027?\'')


def spread(start, swim=False, climb=False):
    """Every tile reached from the first door of `start`, over every map's edges; and who and what stands beside them."""
    seen, by, todo = {k: set() for k in OUT}, {k: set() for k in OUT}, deque()

    def push(k, t):
        if t not in seen[k]:
            seen[k].add(t)
            todo.append((k, t))
    a = OUT[start]["art"]
    push(start, next((r.index("D"), y) for y, r in enumerate(a) if "D" in r))
    while todo:
        k, (x, y) = todo.popleft()
        m = OUT[k]
        art, ways, sea = m["art"], m.get("exits", {}), set(m.get("surf_exits") or ())
        e = m["edge_to"].get("%d,%d" % (x, y))
        if e and ways.get(art[y][x]) in OUT:
            push(ways[art[y][x]], tuple(e))
        for a, b in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if 0 <= b < len(art) and 0 <= a < len(art[0]):
                c = art[b][a]
                if c in "ND":
                    by[k].add((a, b))
                if c in LAND or climb and c == "/" or c in ways and (swim or c not in sea) or swim and c == "o":
                    push(k, (a, b))
    return seen, by


print("the story on foot, before the ride swims:")
seen, by = spread("CABO_POCO")
shut = {k for k in OUT if not seen[k]}
check(shut <= set(SEAS) | {"PALDEA_LEAGUE_ROOF"} | {k for k in OUT if "ZERO" in k or "UNDERDEPTHS" in k}, "every map of the mainland is walked to (not %s)" % sorted(shut))
doors = {(k, w) for k, m in OUT.items() for w in (m.get("inside") or {}) if k not in shut and tuple(map(int, w.split(","))) not in by[k]}
check({k for k, _w in doors} <= {"PALDEA_CASSEROYA", "PALDEA_ACADEMY"}, "and to every door on it (but the Titan's den on its island, and the Academy's, past whoever stands on its steps for the story: %s)" % sorted(doors))
need = []   # (whoever holds a story flag: anyone with a battle of class LEADER / a Titan / a Star boss, by their event)
for k in set(OUT) - shut:
    m = OUT[k]
    ns = [(x, y) for y, r in enumerate(m["art"]) for x, c in enumerate(r) if c == "N"]
    for t, p in zip(ns, m["people"]):
        o = p[0] if isinstance(p, list) else p
        if isinstance(o, dict) and t not in by[k] and ((o.get("event") or {}).get("battle") or {}).get("class") in ("GYM_LEADER", "TITAN", "STAR_BOSS", "CHAMPION", "ELITE_FOUR"):
            need.append((k, o.get("text")))
check(not need, "and every Leader, Titan and Star boss on them (%s)" % need)

print("nobody under the water:")
bad = []
for k, m in OUT.items():
    wet = {tuple(t) for t in m.get("wet") or []}
    art = m["art"]
    for y, r in enumerate(art):
        for x, c in enumerate(r):
            if c in "ND" and (x, y) not in wet:
                near = [art[b][a] for a, b in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)) if 0 <= b < len(art) and 0 <= a < len(r)]
                if near and all(q in "o" for q in near):
                    bad.append((k, x, y, c))
check(len(bad) <= 6, "nobody stands with water on all four sides but by the file's own word (%s)" % bad[:8])
swum, sby = spread("CABO_POCO", swim=True, climb=True)
check(all(swum[k] for k in SEAS), "all twelve seas are swum to")
lost = [(k, t) for k, m in OUT.items() if swum[k] for t in [tuple(w) for w in m.get("wet") or []] if t not in sby[k]]
check(not lost, "whoever waits out on the water is swum to: %d of them (%s)" % (sum(len(m.get("wet") or []) for m in OUT.values()), lost))
check(any(t == [94, 29] for t in OUT["PALDEA_NORTH_SEA_1"].get("wet") or []), "Lugia at the file's own spot off the north coast")

print("the levels:")
for k, name, spot, up in (("CABO_POCO", "P_CABO_POCO", None, 13.5), ("PALDEA_CASSEROYA", "P_CASSEROYA", (400, 300), 24.615), ("PALDEA_LEVINCIA", "P_LEVINCIA", None, 13.5)):
    h = np.load("assets/3d/paldea/%s.npz" % name)["pre_wh"]
    if spot is None:
        spot = next((x, y) for y, r in enumerate(T[k]["art"]) for x, c in enumerate(r) if c == "o")
    check(abs(float(h[spot[1], spot[0]]) - up) < 0.06, "%s's water stands at Scarlet's %.1f m (%.2f)" % (k, up * 2, float(h[spot[1], spot[0]]) * 2))

print("its wild Pokemon:")
no = [k for k, m in OUT.items() if sum(r.count("o") for r in m["art"]) >= 200 and "ZERO" not in k and "UNDERDEPTHS" not in k
      and "MESAGOZA" not in k and k not in ("PALDEA_LEAGUE", "PALDEA_CAPH_BASE") and not AD.get((SP.get(k) or {}).get("surf_pool_percentages") or "")]
check(not no, "every map with a river, a lake or a coast has its own Surf table (%s)" % no)
check({"147", "977", "978"} <= set(AD["PALDEA_CASSEROYA_SURF_PERCENTAGES"]), "Dratini, Dondozo and Tatsugiri swim in Casseroya Lake")

print("by version, as the seas:")
from src.world import trading, paldea_raids
OWNS = {"SCARLET": {690, 691}, "VIOLET": {692, 693}}   # (Skrelp and Dragalge; Clauncher and Clawitzer)
OWN_ALL = {"SCARLET": {246, 247, 425, 426, 434, 435, 633, 634, 690, 691, 765, 874}, "VIOLET": {200, 316, 317, 371, 372, 429, 692, 693, 766, 875, 885, 886}}
fl = story.story_flags
story.current_region = "PALDEA"
fl["received_starter_paldea"] = fl["pd_treasure_hunt"] = True
for k in OUT:
    fl["visited_" + k] = True
for side, other in (("SCARLET", "VIOLET"), ("VIOLET", "SCARLET")):
    fl["paldea_version"] = side
    met, wrong, states = set(), [], []
    for k in ("PALDEA_SOUTH_SIX", "PALDEA_NORTH_TWO", "PALDEA_EAST_THREE", "PALDEA_WEST_SEA_1", "PALDEA_LEVINCIA", "PALDEA_PORTO_MARINADA"):
        if SP[k].get("area_type") == "town":   # (a town's water: walk_town's own way to it)
            spot = next((x, y) for y, r in enumerate(T[k]["art"]) for x, c in enumerate(r) if c == ".")
            got = town(k, spot)._surf_table()[0]
        else:
            story.current_area_key = k
            st = PlayState(g, classic=True)
            got = st._get_wild_pool(dict(SP[k], wild_pool_percentages=SP[k]["surf_pool_percentages"], day_pool_percentages=None, night_pool_percentages=None, morning_pool_percentages=None))
        met |= {int(s) for s in got}
        wrong += [(k, s) for s in got if int(s) in OWN_ALL[other]]
    check(OWNS[side] <= met and not wrong, "%s's water: its own two met, none of the other's (%s)" % (side.title(), wrong))
    every = [(k, s) for k in OUT if SP.get(k, {}).get("surf_pool_percentages")
             for s in AD[_vp_name(k)] if int(s) in OWN_ALL[other]]
    check(not every, "nor on any other map's Surf table (%s)" % every[:4])
    den = dict(AD["MAX_RAID"]["dens"], **AD["MAX_RAID"]["version_dens"][side])
    raids = {int(s) for t in paldea_raids.den(g, "PALDEA_AREA_TWO", den).values() for s in t}
    check(OWNS[other] <= raids, "but in %s's Tera Raids (%s)" % (side.title(), sorted(OWNS[other] & raids)))
    ex = trading.exclusives(g, "PALDEA", other)
    check(OWNS[other] <= set(ex), "and the Version Trade offers them: %d of the other version's" % len(ex))

print("from map to map by water:")
rivers = [(k, v) for k, m in OUT.items() if k not in SEAS for c, v in m["exits"].items() if c in (m.get("surf_exits") or ()) and v not in SEAS]
check(all((b, a) in rivers for a, b in rivers) and len(rivers) >= 10, "%d river crossings between land maps, each both ways" % len(rivers))

SHOPS = {o["shop"]["name"] for m in OUT.values() for o in (m.get("rooms") or {}).values() if o.get("shop")}
check(len(T["PALDEA_LEVINCIA"]["inside"]) >= 21 and "Aquiesta Supermarket" in SHOPS, "Levincia's buildings stand: its %d doors" % len(T["PALDEA_LEVINCIA"]["inside"]))
check("PALDEA_WEST_TWO" in T["PALDEA_CASCARRAFA"]["exits"].values(), "out of the stream under Cascarrafa's wall onto its bank")

print("a save on ground that is water now:")
fl = story.story_flags
fl.update({"paldea_version": "SCARLET", "received_starter_paldea": True, "pd_treasure_hunt": True})
story.current_region = "PALDEA"
story.player_team = [mk(906)]


def woken():
    """The save goes on: where you stand."""
    town = AD["STORY_PROGRESSION"][story.current_area_key].get("area_type") == "town"   # (as game.load_game_data)
    g.change_state(CityState(g) if town else PlayState(g))
    st = until(("WalkTownState", "DungeonState"), 900)
    settle(10)
    print("   ", type(st).__name__)
    return tuple(st.run.player if hasattr(st, "run") else st.player)


SEA_AT = {"PALDEA_AREA_ONE_EAST": "map", "CABO_POCO": "town"}
for k, kind in SEA_AT.items():
    art = T[k]["art"]
    # water, with ground 3 to 12 tiles off
    x, y = next((x, y) for y, r in enumerate(art) for x, c in enumerate(r) if c == "o" and 12 < x < len(r) - 12 and 12 < y < len(art) - 12
                and sum(q in LAND for b in range(y - 6, y + 7) for q in art[b][x - 6:x + 7]) > 20
                and not any(q in LAND for b in range(y - 2, y + 3) for q in art[b][x - 2:x + 3]))
    story.current_area_key, story.last_area_key = k, None
    g._restore_spot({"area": k, "kind": kind, "x": x, "y": y, "face": [0, 1], "floor": 0}, k)
    at = woken()
    check(art[at[1]][at[0]] in LAND and abs(at[0] - x) + abs(at[1] - y) <= 14, "%s: saved at %s, now sea: ashore at %s" % (k, (x, y), at))
# ... and one standing where the ground is shut now
k = "PALDEA_AREA_ONE_EAST"
art = T[k]["art"]
x, y = next((x, y) for y, r in enumerate(art) for x, c in enumerate(r) if c == "c" and 20 < x < len(r) - 20 and 20 < y < len(art) - 20
            and sum(q in LAND for b in range(y - 4, y + 5) for q in art[b][x - 4:x + 5]) > 20)
story.current_area_key, story.last_area_key = k, None
g._restore_spot({"area": k, "kind": "map", "x": x, "y": y, "floor": 0}, k)
at = woken()
check(art[at[1]][at[0]] in LAND and abs(at[0] - x) + abs(at[1] - y) <= 8, "saved on a rock %s: beside it at %s" % ((x, y), at))

print("the land behind each map (12-16: far-off coasts whole, the sea out to the horizon; kanto_handoff/paldea_rom_tools/far_land.py):")
import os
from src.dungeon import live3d
GEO = json.load(open("dev/builders/town_maps/paldea_geo.json", encoding="utf-8"))
none = [n for n in GEO if n in OUT or "PALDEA_" + n in OUT if not os.path.exists("assets/3d/paldea/far/%s.npz" % GEO[n]["scene"])]
check(all("ZERO" in n or "UNDERDEPTHS" in n or n in ("DALIZAPA", "ALFORNADA_CAVERN") for n in none), "every map of the mainland has its far file, but the caves and the crater (%s)" % none)


def holes(name, x, y, yaw, back):
    """Pixels under the horizon where nothing at all is drawn."""
    path = "assets/3d/paldea/P_%s.npz" % name
    sc = scenes.setdefault(name, None) or live3d.Scene(path)
    scenes[name] = sc
    h = float(np.nan_to_num(np.load(path)["pre_wh"][y, x], nan=13.5))
    cam = live3d.play_cam(x + 0.5, h, y + 0.5, sc=sc, yaw=yaw)
    if back:
        cam = dict(live3d.follow(x + 0.5, h + 1.3, y + 0.5, 32.0, back, yaw, 55.0), clip=cam["clip"])
    cam.pop("sky", None)
    sc.sky_pic = None
    pic = np.moveaxis(pygame.surfarray.array3d(sc.render((480, 270), cam, sky=(255, 0, 255))), 0, 1).astype(int)
    e, t = (np.array(cam[q], float) for q in ("eye", "target"))
    d = (t - e) * (1, 0, 1)
    c = live3d._mvp((480, 270), cam) @ np.append((e + d / np.linalg.norm(d) * 2400) * (1, 0, 1) + (0, 13.4, 0), 1.0)      # (the sea, nearly at the far cut)
    row = int(np.clip((1 - c[1] / c[3]) / 2 * 270, 0, 270)) + 1
    low = pic[row:]
    return int(((low[..., 0] > 240) & (low[..., 1] < 20) & (low[..., 2] > 240)).sum())


scenes = {}
VIEWS = (("EAST_SEA_1", 189, 317), ("SOUTH_SEA_1", 402, 289), ("NORTH_SEA_3", 520, 159), ("EAST_ONE", 674, 462), ("WEST_SEA_1", 125, 284))
torn = {v[:3] + (yaw, back): holes(*v, yaw, back) for v in VIEWS for yaw in (0, 90, 180, 270) for back in (0, 26.0)}
check(not any(torn.values()), "no hole in the sea or a far coast, at the player's camera or from 26 tiles back (%s)" % {k: n for k, n in torn.items() if n})
check(all(s.far and s.far["tris"] > 1000 for s in scenes.values()) and len({id(s.far["land"]) for s in scenes.values()}) == 1, "one far land on the card, shared by every map")

print("##### %d failures" % len(fails))
