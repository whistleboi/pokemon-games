# The Decolore Islands, D3 (12-20): Grand Spectrala Island and its Islet, joined by a sandbar: walked over it at low tide with no
# screen between them, shut off by the sea at high tide; every room, person, ball and sign within reach at either tide. The story
# is decolore_spectrala_story.
#   bash dev/checks/run.sh decolore_spectrala
AREAS = ("GRAND_SPECTRALA_ISLAND", "SPECTRALA_WOODS")
CHAIN = ["GRAND_SPECTRALA_ISLAND", "SPECTRALA_WOODS", "GRAND_SPECTRALA_ISLAND"]
DOCK = (41, 50)
FLAGS = ("dc_tide_low", "dc_sp_giant1", "dc_sp_giant2", "dc_sp_caught", "dc_sp_crew", "dc_sp_joy", "dc_sp_zoroark")
exec(open("dev/checks/decolore_maps_lib.py", encoding="utf-8").read())

print("high tide:")
from src.states.overworld import walk_town as _wt
story.story_flags.pop("dc_tide_low")
high, low = _wt.story_map(g, "GRAND_SPECTRALA_ISLAND"), TM["GRAND_SPECTRALA_ISLAND"]
check(high["roofs"]["_picture"]["f"].endswith("_HIGH.png") and _l3.scene_of(g, high["roofs"]["_picture"]["f"], (0, 0)) is not None, "before the meal: the sea over the sandbar, in its own scene")
check(not set("".join(high["art"][:9])) - {"c"} and set(high["exits"].values()) == {"DECOLORE_FERRY"}, "no way over to the Islet, on foot or by sea")
seen, todo = {(41, 50)}, [(41, 50)]
while todo:
    p = todo.pop()
    for q in ((p[0] + 1, p[1]), (p[0] - 1, p[1]), (p[0], p[1] + 1), (p[0], p[1] - 1)):
        if q not in seen and 0 <= q[1] < len(high["art"]) and 0 <= q[0] < len(high["art"][0]) and high["art"][q[1]][q[0]] in '."s':
            seen.add(q)
            todo.append(q)
want = [(x, y, c) for y, r in enumerate(high["art"]) for x, c in enumerate(r) if c in "N!D"]
far = [w for w in want if not any((w[0] + a, w[1] + b) in seen for a, b in ((0, 1), (0, -1), (1, 0), (-1, 0)))]
check(not far, "%d people, signs and doors, all still on dry land %s" % (len(want), far[:4]))
story.story_flags["dc_tide_low"] = True
check(_wt.story_map(g, "GRAND_SPECTRALA_ISLAND")["roofs"]["_picture"]["f"] == low["roofs"]["_picture"]["f"], "after it: low tide, the sandbar dry")
print("##### %d failures" % len(fails))
