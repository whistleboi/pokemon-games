# The Decolore Islands, D7 (12-21): the comet island's story, played in order - Alexa and the Comet Dance, a statue knocked over, Conley's three ghosts,
# the woman with the crown, the statue put back, the lift, Malva under the comet, and the dance - with the Journal at each step.
#   bash dev/checks/run.sh decolore_comet_story
AREA, BEFORE = "COMET_ISLAND", 31
exec(open("dev/checks/decolore_d6_lib.py", encoding="utf-8").read())
from src.world import seamless
C, H = AREA, "CONLEY_HALL"
print("1) ghosts with teeth")
journal("decolore_m31", "Porter, to Comet Island")
flags["visited_" + C] = True
journal("decolore_m31", "The path up from the pier")
scene(C, (42, 92), (0, -1), "dc_co_in", "Alexa: once in ten years")
journal("decolore_m31", "The castle's great door")
scene(C, (42, 54), (0, -1), "dc_co_yard", "the crew come running out")
check(not any(s in heard() for s in ("Malva: ",)), "Malva's up on the summit already")
walked(C, (42, 47))
for _ in range(8):
    if story.current_area_key == H:
        break
    go(0, -1, 1, 150)
check(story.current_area_key == H, "in at the great door")
AREA = H
journal("decolore_m31", "The great hall")
check(H and seamless.scene_name(g, C) == "COMET_ISLAND", "the comet's night")
look(H)
st = walked(H, (15, 17))
st.step(0, -1)
fight([354, 477, 94], "dc_co_ghosts", "three old friends")
settle(200)
journal("decolore_m31", "A woman with a crown")
nearest(H, "Woman with a crown", "dc_co_medal")
settle(250)
check(flags.get("dc_co_medal") and "never had a day off" in heard(), "Conley's medal")
journal("decolore_m31", "The fallen statue")
check(look(H)["art"][2][15] in "cN", "the lift doesn't move yet")
ask(H, "Fallen statue ", "dc_co_calm", 0, 1, "lifted, all four together")
check("Conley's on his feet again" in heard(), "BOOM: he stands")

print("2) under the comet")
AREA = C
journal("decolore_m32", "The ring of stones on the summit (by the lift in Conley's Hall)")
look(H)
walked(H, (15, 4))
for _ in range(3):
    if story.current_area_key == H:
        g.current_state.step(0, -1)
        settle(12)
for _ in range(400):   # (the lift comes up inside the ring: Malva's waiting there, so her scene begins at once)
    if story.current_area_key == C and getattr(g.current_state, "run", None):
        break
    settle(1)
check(story.current_area_key == C and g.current_state.run.player[1] < 36, "the lift, up to the summit")
fight([324, 663, 609, 229, 668], "decolore_malva_finale", "Malva, under the comet")
settle(300)
journal("decolore_m32", "The ring of stones")
had = story.inventory.get("COMET_SHARD", 0)
scene(C, (42, 29), (0, 1), "dc_co_done", "the Comet Dance")
check(story.inventory.get("COMET_SHARD", 0) == had + 2, "two pieces of the comet's tail")
look(C)
walked(C, (42, 27))
check(seamless.scene_name(g, C) == "COMET_ISLAND_AFTER", "the morning after: no dish, no jars, no comet")
journal("decolore_m33", "Porter, to Observatory Island")
quiet((C, H))
print("##### %d failures" % len(fails))
