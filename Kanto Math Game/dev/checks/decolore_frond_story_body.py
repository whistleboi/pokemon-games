# The Decolore Islands, D6 (12-21): Frond Island's story, played in order - the pirate museum, the other half of the map in the tall red
# flowers, the joined chart, and the boat into the whirlpool - with the Journal at each step.
#   bash dev/checks/run.sh decolore_frond_story
AREA, BEFORE = "FROND_ISLAND", 25
exec(open("dev/checks/decolore_d6_lib.py", encoding="utf-8").read())
F = AREA
print("1) the other half")
journal("decolore_m25", "Alexa, by the Harvest Tree's hill")
flags["dc_ha_frond"] = True
journal("decolore_m25", "Porter, to Frond Island")
flags["visited_" + F] = True
journal("decolore_m25", "Alexa, by the pirate museum")
speak(F, "Alexa")
check(flags.get("dc_fr_in") and "suitcase" in heard(), "Alexa: three people with a camera want the map")
journal("decolore_m25", "The professor in the museum")
n = inside(F, "museum", (9, 6))
floor_look(F, "Professor", n)
settle(200)
check(flags.get("dc_fr_prof") and "flowers grow tall" in heard(), "the captain's story, to the end")
journal("decolore_m25", "The tall red flowers, on the hill")
nearest(F, "Tall red flowers ", "dc_fr_chart")
settle(200)
check(flags.get("dc_fr_chart") and "Litter" in heard(), "a bottle under the crew's noses")
n = inside(F, "museum", (9, 6))
had = story.inventory.get("ESCAPE_ROPE", 0)
floor_look(F, "Professor", n)
settle(200)
check(flags.get("dc_fr_map") and "three by three" in heard() and story.inventory.get("ESCAPE_ROPE", 0) == had + 2, "the chart, joined")
print("2) into the whirlpool")
journal("decolore_m26", "Alexa, at the east pier")
nearest(F, "Alexa ", "DESERTED_ISLAND")
for _ in range(12):
    if story.current_area_key == "DESERTED_ISLAND":
        break
    settle(120)
check(story.current_area_key == "DESERTED_ISLAND", "an island on no map")
me = tuple(g.current_state.run.player)
check(me == (45, 90), "set down on its beach: %s" % (me,))
print("3) afterwards")
flags["dc_fr_done"] = True
n = inside(F, "museum", (9, 6))
floor_look(F, "Professor", n)
settle(200)
check(flags.get("dc_fr_thanks") and "five friends" in heard(), "a new card in the museum's case")
nearest(F, "Coconut stall", None)
st = until(("ShopState", "MartState"), 200)
check("Shop" in type(st).__name__ or "Mart" in type(st).__name__, "the coconut stall sells (%s)" % type(st).__name__)
quiet()
print("##### %d failures" % len(fails))
