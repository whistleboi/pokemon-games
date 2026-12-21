# The Decolore Islands, D7 (12-21): the Exploud island's story, played in order - twelve little cakes, a thread as yellow as butter, Emolga's new job,
# the crew packing quietly in the den, and then not quietly at all, and the cove - with the Journal at each step.
#   bash dev/checks/run.sh decolore_exploud_story
AREA, BEFORE = "EXPLOUD_ISLAND", 35
exec(open("dev/checks/decolore_d6_lib.py", encoding="utf-8").read())
E, X = AREA, "EXPLOUD_DEN"
print("1) twelve little cakes")
journal("decolore_m35", "Porter, to Exploud Island")
flags["visited_" + E] = True
journal("decolore_m35", "The picnic")
scene(E, (40, 71), (0, -1), "dc_ex_in", "Where are my CAKES?")
journal("decolore_m35", "The picnic basket")
nearest(E, "Picnic basket ", "dc_ex_clue", 0)
check(not flags.get("dc_ex_clue"), "it wasn't Emolga")
nearest(E, "Picnic basket ", "dc_ex_clue", 2)
settle(200)
check(flags.get("dc_ex_clue") and "Galvantula" in heard(), "sticky yellow threads")
journal("decolore_m35", "The cave's mouth")
scene(E, (31, 42), (1, 0), "dc_ex_star", "Emolga has signed a leaf")
walked(E, (41, 40))
for _ in range(5):
    if story.current_area_key == X:
        break
    go(0, -1, 1, 150)
check(story.current_area_key == X, "into the den")
flags["visited_" + X] = True

print("2) quietly, quietly")
AREA = X
journal("decolore_m36", "The crew's camp, in the den")
st = walked(X, (48, 53))
st.step(0, -1)
fight([676, 685, 689, 687], "dc_ex_crew", "the crew, whispering")
settle(500)
for _ in range(20):
    if flags.get("dc_ex_run"):
        break
    settle(100)
if not flags.get("dc_ex_run"):
    scene(X, (48, 53), (0, -1), "dc_ex_run", "the loudest den")
check(flags.get("dc_ex_run"), "EXPLOOOUUUD")
journal("decolore_m36", "The cove, out of the den's back door")
walked(X, (45, 13))
for _ in range(6):
    if story.current_area_key == E:
        break
    go(0, -1, 1, 150)
check(story.current_area_key == E, "out at the cove")
AREA = E
for _ in range(25):
    if flags.get("dc_ex_done"):
        break
    settle(100)
if not flags.get("dc_ex_done"):
    scene(E, (65, 28), (0, 1), "dc_ex_done", "Iris says sorry")
check(flags.get("dc_ex_done") and story.inventory.get("MAGNET", 0) >= 1, "that's fair")
journal("decolore_m37", "Porter, to Paladin Island")
quiet((E, X))
print("##### %d failures" % len(fails))
