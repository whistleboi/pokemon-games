# The Decolore Islands, D7 (12-21): the observatory island, its bridge down and then a palm across the river: ground, reach (nobody can cross before
# the palm falls), and the rooms.
#   bash dev/checks/run.sh decolore_observatory
AREAS = ("OBSERVATORY_ISLAND",)
CHAIN = ["OBSERVATORY_ISLAND"]
DOCK = (44, 104)
all_fails = []
FLAGS = ("dc_ob_in", "dc_ob_ask", "dc_ob_tony", "dc_ob_pop", "dc_ob_foongus", "dc_ob_log")
exec(open("dev/checks/decolore_maps_lib.py", encoding="utf-8").read())
check(seamless.scene_name(g, "OBSERVATORY_ISLAND") == "OBSERVATORY_ISLAND_LOG", "a palm lies across the river")
all_fails += fails


def _reach(m, at):
    """Every tile you can walk to from there."""
    seen, todo = {at}, [at]
    while todo:
        x, y = todo.pop()
        for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if q not in seen and 0 <= q[1] < len(m["art"]) and 0 <= q[0] < len(m["art"][0]) and m["art"][q[1]][q[0]] in '."so<>^vnwu':
                seen.add(q)
                todo.append(q)
    return seen


print("the bridge down, and the palm across:")
raw = json.load(open("assets/data/town_maps.json", encoding="utf-8"))["OBSERVATORY_ISLAND"]
fails.clear()
before, after = _reach(raw["story_maps"][0]["map"], (44, 98)), _reach(raw, (44, 98))
check((52, 50) in before and (66, 48) in before, "the river bank and the lookout, on foot from the pier")
check((47, 28) not in before, "no way over the river before the palm falls")
check((47, 28) in after, "and a way over it once it has")
all_fails += fails
print("##### %d failures" % len(all_fails))
