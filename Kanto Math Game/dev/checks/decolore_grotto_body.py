# The Decolore Islands, D12 (12-21; BW135): the Whirlpool Grotto, played - Frond's boat keeper sails under the whirlpool once the voyage
# is over, the sea cave of tide pools (Ultra Moon's Seaward Cave, mirrored), its trainers and items, the wreck of the SEA LANTERN and its
# log, the Jellicent that kept the lamp lit, its wild Water and Ghost Pokemon, the boat back, and the Journal's page.
#   bash dev/checks/run.sh decolore_grotto
AREA, BEFORE = "FROND_ISLAND", 41
ALSO = ("paladin_tournament_won", "dc_ks_ask", "dc_ks_log", "dc_ks_sing", "decolore_meloetta", "dc_ks_stone", "dc_ks_done")
exec(open("dev/checks/decolore_d6_lib.py", encoding="utf-8").read())
import os
G = "DECOLORE_WHIRLPOOL_GROTTO"


def near(st, t):
    p = tuple(getattr(getattr(st, "run", None), "player", None) or (0, 0))
    return abs(p[0] - t[0]) + abs(p[1] - t[1]) <= 2


def at_floor():
    st = g.current_state
    return type(st).__name__, story.current_area_key, getattr(getattr(st, "run", None), "index", None), tuple(getattr(getattr(st, "run", None), "player", None) or (0, 0))


def side():
    story.current_area_key = "FROND_ISLAND"
    return [m["id"] for m in story.get_active_missions() if m["id"] == "decolore_s_grotto"]

print("1) not before the voyage is over")
flags["dc_pa_done"] = None
keeper = [v for o in TM["FROND_ISLAND"]["people"] for v in (o if isinstance(o, list) else [o]) if v["text"].startswith("Boat keeper")]
check(not any(G in json.dumps(v) for v in keeper if "dc_pa_done" not in v.get("condition", [])), "the boat keeper says nothing of the cave before the goodbye")
check(not side(), "and the Journal has no page for it yet")
flags["dc_pa_done"] = True
check(side() == ["decolore_s_grotto"], "after it: the Journal's side page, The Whirlpool Grotto")

print("2) under the whirlpool")
fm = look("FROND_ISLAND")
kx, ky = next(q for q, o in zip([(x, y) for y, r in enumerate(fm["art"]) for x, c in enumerate(r) if c == "N"], fm["people"])
              for v in (o if isinstance(o, list) else [o]) if v["text"] == "Boat keeper  ")
ka = next((kx + i, ky + j) for i, j in ((0, 1), (1, 0), (-1, 0), (0, -1)) if fm["art"][ky + j][kx + i] in '."s')
st = walked("FROND_ISLAND", ka)
st.step(kx - ka[0], ky - ka[1])
settle(80)
st = until(("PickListState",), 300)
labels = [l for l, _v in getattr(st, "choices", [])]
check(type(st).__name__ == "PickListState" and any("under the whirlpool" in str(l) for l in labels), "the boat keeper: the deserted island, or the cave under the whirlpool %s" % labels)
if type(st).__name__ == "PickListState":
    st.pick(next(v for l, v in st.choices if "under the whirlpool" in str(l)))
    settle(300)
until(("DungeonState",), 900)
settle(100)
check(story.current_area_key == G and flags.get("visited_" + G), "in the grotto: %s" % (at_floor(),))
check(os.path.exists("assets/3d/decolore/%s.npz" % G), "its own 3D scene")

print("3) what's in it")
A = D["STORY_PROGRESSION"][G]
pool = D[A["wild_pool_percentages"]]
from src.pokemon import data as _pd
types = {int(k): g.loader.fetch_specific(int(k)) for k in pool}
wet = [k for k, sp in types.items() if any(str(t).upper() in ("WATER", "GHOST") for t in (sp.get("types") if isinstance(sp, dict) else getattr(sp, "types", [])) or [])]
check(len(wet) >= len(pool) - 2 and max(int(k) for k in pool) <= 649, "wild Pokemon: Water and Ghost, Gen 5 or earlier (%d of %d)" % (len(wet), len(pool)))
m = TM[G]
check(len(m.get("trainer_spots", [])) == 3 and {t["name"] for t in A["trainer_pool"]} == set(m["trainer_spots"]), "three trainers: %s" % m.get("trainer_spots"))
balls = [v for o in m["people"] for v in (o if isinstance(o, list) else [o]) if v.get("text") == "Poke Ball"]
check(len(balls) == 4 and len(m.get("hidden", {})) == 2, "four items in balls (two Plates, the Deep Sea pair) and two hidden")
check(any((v.get("event") or {}).get("travel") == "FROND_ISLAND" for o in m["people"] for v in (o if isinstance(o, list) else [o])), "the boat keeper waits in the sea mouth, to row you back")

print("4) the SEA LANTERN")
nearest(G, "The wreck", "dc_wg_log")
settle(200)
check(flags.get("dc_wg_log") and story.inventory.get("PEARL_STRING") == 1 and "SEA LANTERN" in heard(), "the wreck's log, and a string of pearls")
check(not side(), "the Journal's page is done")
look(G)
mm = TM[G]
ps = [(x, y) for y, r in enumerate(mm["art"]) for x, c in enumerate(r) if c == "N"]
boss = next((v for q, o in zip(ps, mm["people"]) for v in (o if isinstance(o, list) else [o]) if v.get("action") == "BOSS"), None)
check(boss and boss["boss"]["id"] == 593 and "dc_wg_log" in boss["condition"], "then the Jellicent with the lamp rises (after the log)")
st = walked(G, (38, 12))
st.step(1, 0)
settle(120)
cur = until(BATTLES + ("WildBattleState", "BossBattleState"), 600)
t = team_of(cur)
check("Battle" in type(cur).__name__ and t and t[0][0] == 593, "Jellicent: %s (%s)" % (t, type(cur).__name__))
if "Battle" in type(cur).__name__:
    win(cur)
settle(200)
check(flags.get("decolore_jellicent"), "Jellicent's battle done (decolore_jellicent)")

print("5) back to Frond")
nearest(G, "Boat keeper", "FROND_ISLAND")
settle(300)
until(("DungeonState",), 900)
settle(100)
check(story.current_area_key == "FROND_ISLAND" and near(g.current_state, (71, 51)), "rowed back to his pier on Frond %s" % (at_floor(),))
quiet((G, "FROND_ISLAND"))
print("##### %d failures" % len(fails))
