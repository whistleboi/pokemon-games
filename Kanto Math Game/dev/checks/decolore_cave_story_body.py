# The Decolore Islands, D6 (12-21): Cave Island's story, played in order - two Dragonite blamed for a truck, the truck shoved out of the cave mouth, three
# loudspeakers, a frightened Druddigon in rare colours, Clair's battle, and Alexa's address - with the Journal at each step.
#   bash dev/checks/run.sh decolore_cave_story
AREA, BEFORE = "CAVE_ISLAND", 28
exec(open("dev/checks/decolore_d6_lib.py", encoding="utf-8").read())
from src.world import seamless
C, G = AREA, "DECOLORE_GREAT_CAVE"
print("1) two angry Dragonite")
journal("decolore_m28", "Porter, to Cave Island")
flags["visited_" + C] = True
journal("decolore_m28", "The flower meadow")
scene(C, (62, 72), (0, -1), "dc_cv_in", "Iris, Clair and two Dragonite")
ask(C, "Flat flowers ", "dc_cv_track", 0, 2, "wheels, not tails")
journal("decolore_m28", "The great cave's mouth")
check(seamless.scene_name(g, C) == "CAVE_ISLAND", "the truck jams the cave")
scene(C, (43, 57), (0, -1), "dc_cv_flee", "every Pokemon in the cave runs from the noise")
journal("decolore_m28", "Clair, in the meadow")
nearest(C, "Clair", "dc_cv_tell")
settle(200)
check(flags.get("dc_cv_tell"), "a truck? Oh dear")
scene(C, (43, 57), (0, -1), "dc_cv_open", "two Dragonite, side by side: heave")
look(C)
walked(C, (43, 47))
check(seamless.scene_name(g, C) == "CAVE_ISLAND_OPEN", "the cave stands open")
go(0, -1, 2, 200)
for _ in range(6):
    if story.current_area_key == G:
        break
    go(0, -1, 1, 150)
check(story.current_area_key == G, "into the great cave")
flags["visited_" + G] = True

print("2) the cave that hummed")
AREA = G
journal("decolore_m29", "The first loudspeaker")
speak(G, "Druddigon") if False else None
ask(G, "Loudspeaker ", "dc_cv_s1", 0, 2, "the first loudspeaker, off")
ask(G, "Loudspeaker ", "dc_cv_s2", 1, 0, "the second one, unplugged")
journal("decolore_m29", "The TV assistant, up above")
nearest(G, "Show assistant", "dc_cv_crew")
fight([715, 695, 707, 681], "dc_cv_crew", "the crew and their silence")
settle(200)
journal("decolore_m29", "The biggest loudspeaker")
nearest(G, "Loudspeaker ", "dc_cv_s3")
settle(200)
check(flags.get("dc_cv_s3") and "coming home" in heard(), "quiet at last")
journal("decolore_m29", "An angry voice, by the way out")
ask(G, "Druddigon", "dc_cv_calm1", 0, 1, "Poke Balls on the ground")
ask(G, "Druddigon ", "dc_cv_calm2", 0, 1, "sit down and wait")
ask(G, "Druddigon  ", "dc_cv_drud", 0, 1, "an open hand")
check("cape" in heard(), "Clair has a new friend")
import os
check(os.path.exists("assets/graphics/dungeon/followers/621_shiny.png"), "in its rare colours")

print("3) the spirit of a dragon")
AREA = C
walked(G, (17, 19))
for _ in range(4):
    if story.current_area_key == C:
        break
    go(-1, 0, 1, 150)
check(story.current_area_key == C and g.current_state.run.player[1] < 43, "out on the ledge behind the cave: %s" % (tuple(g.current_state.run.player),))
journal("decolore_m30", "Clair, on the ledge behind the cave")
nearest(C, "Clair ", "decolore_clair")
fight([149, 621, 230], "decolore_clair", "Clair")
settle(200)
journal("decolore_m30", "Alexa, by the pier")
had = story.inventory.get("DRAGON_FANG", 0)
nearest(C, "Alexa", "dc_cv_done")
settle(300)
check(flags.get("dc_cv_done") and "Lumiose City" in heard() and story.inventory.get("DRAGON_FANG", 0) == had + 1, "Alexa: a laboratory with no name")
check(not any(m["id"].startswith("decolore_m") and m["type"] == "MAIN" for m in story.get_active_missions()), "the Journal: Cave Island done")
quiet()
print("##### %d failures" % len(fails))
