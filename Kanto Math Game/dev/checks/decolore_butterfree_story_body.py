# The Decolore Islands, D13 (12-21; BW130): Butterfree Isle, played - the Queen's stop once the voyage is over, the watcher from Wayfarer
# at the roost, your old Caterpie (a Butterfree now) who won't get off your shoulder, the Berry farmer and his soil, the wild Pokemon,
# and the Journal's page.
#   bash dev/checks/run.sh decolore_butterfree_story
AREA, BEFORE = "BUTTERFREE_ISLE", 41
ALSO = ("paladin_tournament_won", "dc_ks_ask", "dc_ks_log", "dc_ks_sing", "decolore_meloetta", "dc_ks_stone", "dc_ks_done")
exec(open("dev/checks/decolore_d6_lib.py", encoding="utf-8").read())
B = "BUTTERFREE_ISLE"


def side():
    story.current_area_key = B
    return [m["id"] for m in story.get_active_missions() if m["id"] == "decolore_s_butterfree"]


print("1) the Queen's stop")
q = next(o for o in TM["DECOLORE_FERRY"]["people"] for o in (o if isinstance(o, list) else [o]) if o.get("text") == "Porter")
stop = next((c for c in q["event"]["travel_choices"] if c["to"] == B), None)
check(stop and stop["requires"] == ["dc_pa_done"], "the Queen's Porter sails there once the voyage is over")
flags["dc_pa_done"] = None
check(not side(), "no Journal page before that")
flags["dc_pa_done"] = True
check(side() == ["decolore_s_butterfree"], "after it: the side page, Butterfree Isle")

print("2) the roost")
nearest(B, "Migration watcher", "dc_bf_in")
settle(150)
check(flags.get("dc_bf_in") and "next boat after them" in heard(), "the watcher from Wayfarer followed the flock here")
check(not side(), "the Journal's page is done")
before = len(story.player_team)
nearest(B, "Butterfree ", "dc_bf_friend")
settle(250)
got = [p for p in story.player_team[before:]] or [p for p in getattr(story, "pc_boxes_flat", lambda: [])()]
check(flags.get("dc_bf_friend") and "Caterpie from Wayfarer" in heard(), "your Caterpie from Wayfarer, a Butterfree now, finds you")
check(len(story.player_team) > before and int(story.player_team[-1].id) == 12, "and comes along (Butterfree joins the team)")
look(B)
m = TM[B]
ps = [(x, y) for y, r in enumerate(m["art"]) for x, c in enumerate(r) if c == "N"]
free = {q for q, o in zip(ps, m["people"]) for v in (o if isinstance(o, list) else [o]) if v.get("_look") == "mon:12" and v["text"].startswith("Butterfree  ")}
st = walked(B, (39, 25))
seen = {(v.x, v.y) for v in st.run.floor.movers if str(v.payload).startswith("{'text': 'Butterfree")}
check(len(free) == 6 and free <= seen, "the flock resting at the roost, each on its own perch (%d of %d)" % (len(free & seen), len(free)))

print("3) the farm")
nearest(B, "Berry farmer", "dc_bf_farm")
settle(150)
check(flags.get("dc_bf_farm") and story.inventory.get("PECHA_BERRY", 0) >= 3, "the Berry farmer: a few Berries to start you off")
nearest(B, "Sitrus tree", "dc_bf_berry_6")
settle(150)
check(flags.get("dc_bf_berry_6") and story.inventory.get("SITRUS_BERRY", 0) >= 4, "and a ripe Sitrus off his rows")
trees = [v for o in m["people"] for v in (o if isinstance(o, list) else [o]) if v.get("text", "").endswith(" tree") and v.get("_look") == "sheet:obj_berry_ripe.png"]
check(len({t["text"] for t in trees}) == 6 and len({(v.x, v.y) for v in walked(B, (16, 54)).run.floor.movers if " tree" in str(v.payload)[:30]}) == 6, "six Berry trees in the farmer's rows, X's own pictures")
check("cabin" in m.get("rooms", {}), "the farmer's cabin")

print("4) what lives here")
A = D["STORY_PROGRESSION"][B]
pool = D[A["wild_pool_percentages"]]
check(sum(pool.values()) == 100 and "12" in pool and "666" in pool and max(int(k) for k in pool if k != "666" and k != "669") <= 649,
      "wild: Butterfree and the flower Pokemon, Gen 5 or earlier, with Kalos's Vivillon and Flabebe (%d kinds)" % len(pool))
check(len(m.get("trainer_spots", [])) == 2 and {t["name"] for t in A["trainer_pool"]} == set(m["trainer_spots"]), "two trainers: %s" % m.get("trainer_spots"))
balls = [v for o in m["people"] for v in (o if isinstance(o, list) else [o]) if v.get("text") == "Poke Ball"]
check(len(balls) == 3 and len(m.get("hidden", {})) == 2, "three items in balls, two hidden")
quiet((B,))
print("##### %d failures" % len(fails))
