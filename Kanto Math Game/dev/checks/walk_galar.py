
story.badges = {"GALAR": []}
story.inventory = {}
story.story_flags = {"visited_POSTWICK": True}
story.defeated_trainers = {}
story.starting_region = "GALAR"
R, S = "GALAR", "POSTWICK"
seen = report("start", S, set())
# (12-06: the walked opening - the Pokedex opens Route 2, the Dynamax Band the train to the Wild Area; batch 2 ends in
#  Motostoke after the opening ceremony)
story.story_flags.update({"gl_pokedex": True, "gl_dynamax_band": True})
seen = report("the train", S, seen)
story.story_flags.update({"gl_moto_in": True, "gl_ceremony": True})
seen = report("the ceremony", S, seen)
for b in ["GRASS", "WATER", "FIRE", "FIGHTING", "FAIRY", "ROCK", "DARK", "DRAGON"]:
    badge(R, b)
    seen = report(b, S, seen)

# ---- Galar small spots (areas_12_galar.patch)
story.badges = {"GALAR": []}
seen = report("galar spots: no badges", S, set())
print("   FAIL" if "MOTOSTOKE_OUTSKIRTS" in seen else "   OK", "Motostoke Outskirts needs the Grass badge")
badge(R, "GRASS")
# (12-06: the Meetup Spot is the Wild Area Station's terrace - Sonia and Hop, the shop, the healer - walked on WILD_AREA's own
#  map since batch 2, so not a place of its own any more)
expansion_check("galar small spots", ["MOTOSTOKE_OUTSKIRTS", "GALAR_MINE_NO_2"], S)
print("   OK" if "HULBURY" in links("GALAR_MINE_NO_2") and "GALAR_MINE_NO_2" in links("HULBURY") else "   FAIL", "Mine No. 2 <-> Hulbury")
