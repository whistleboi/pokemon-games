# The Decolore Islands, D6 (12-21): the deserted island, played in order - the ship's book, the Code Door (by its own rules too), the captain's five
# Pokemon, the star that fills with water, the treasure, Malva and the Houndoominite, and a camera emptied - with the Journal at each step.
#   bash dev/checks/run.sh decolore_deserted_story
AREA, BEFORE = "DESERTED_ISLAND", 26
exec(open("dev/checks/decolore_d6_lib.py", encoding="utf-8").read())
I = AREA
from src.world import seamless
from src.minigames.code_door import CodeDoor

print("1) the stone door")
flags["visited_" + I] = True
scene(I, (45, 91), (0, -1), "dc_de_land", "the bay: a ship on the sand")
journal("decolore_m26", "The old ship")
check(seamless.scene_name(g, I) == "DESERTED_ISLAND", "the ship lies on the sand")
nearest(I, "Old ship", "dc_de_log")
settle(200)
check(flags.get("dc_de_log") and "feet warm" in heard(), "the ship's book")
journal("decolore_m26", "The stone door")
nearest(I, "Stone door", "dc_de_door")
st = until(("CodeDoor",), 400)
check(type(st).__name__ == "CodeDoor", "nine squares (%s)" % type(st).__name__)
if type(st).__name__ == "CodeDoor":
    st._play()
    check(all(t in (1, 2, 3) for t in st.turned), "every square starts turned the wrong way")
    first = st.turned[0]
    st.on_tap(st.rect(0).center)
    check(st.turned[0] == (first - 1) % 4, "a tap turns a square")
    st.at = 4
    was = st.turned[4]
    st.on_key(pygame.K_SPACE)
    check(st.turned[4] == (was - 1) % 4, "Space turns the chosen one")
    for i in range(9):
        while st.turned[i]:
            st.turn(i)
        st.update()
        st.draw()
    for _ in range(30):
        st.update()
        st.draw()
    check(st.phase == "WON", "all nine right: %s" % st.phase)
    st.on_done(st.phase == "WON")
    settle(250)
check(flags.get("dc_de_door") and "roses and old rope" in heard(), "the door slides open")

print("2) the captain's crew")
journal("decolore_m26", "The tunnel behind the door")
look(I)
n = inside(I, "tunnel", (15, 9))
floor_look(I, "Mismagius", n)
pick(0)
check(not flags.get("dc_de_mis"), "the Mismagius: not Honchkrow")
n = inside(I, "tunnel", (15, 9))
floor_look(I, "Mismagius", n)
pick(2)
settle(120)
check(flags.get("dc_de_mis"), "the Mismagius: Vulpix")
st = g.current_state
st.run.player = (29, 12)
go(0, 1, 1, 200)
st = g.current_state
check(story.current_area_key == I and st.run.index == 0 and abs(st.run.player[0] - 25) + abs(st.run.player[1] - 56) <= 1, "the tunnel's far end comes out in the wood: %s" % (tuple(st.run.player),))
scene(I, (35, 58), (1, 0), "dc_de_chase", "three Eevee and an angry Nidoking")
journal("decolore_m26", "The wood on the cliffs")
nearest(I, "Nidoking", "dc_de_nido")
fight([34], "dc_de_nido", "Nidoking")
settle(200)
ask(I, "Shiftry", "dc_de_shif", 0, 1, "past the Shiftry, as they breathe in")
scene(I, (46, 43), (0, -1), "dc_de_top", "Honchkrow's whistle on the mountain top")
journal("decolore_m26", "The mountain top")
nearest(I, "Ninetales", "dc_de_nine")
fight([38], "dc_de_nine", "Ninetales")
settle(200)
journal("decolore_m26", "Ninetales, by the empty stone")
nearest(I, "Ninetales ", "dc_de_star")
settle(400)
check(flags.get("dc_de_star") and "it floats" in heard(), "one paw on the smallest stone")

print("3) the treasure")
look(I)
walked(I, (46, 28))
check(seamless.scene_name(g, I) == "DESERTED_ISLAND_STAR", "the star is full, and the ship's afloat")
journal("decolore_m27", "The hidden stairs")
st = g.current_state
st.run.player = (46, 26)
go(0, -1, 1, 200)
check(g.current_state.run.index == list(TM[I]["rooms"]).index("vault") + 1, "down the hidden stairs")
n = inside(I, "vault", (9, 6))
floor_look(I, "Captain's chest", n)
fight([687, 668, 701, 693], "dc_de_crew", "the crew, one more time")
settle(300)
n = inside(I, "vault", (9, 6))
had = {k: story.inventory.get(k, 0) for k in ("HOUNDOOMINITE", "FIRE_STONE", "WATER_STONE", "THUNDER_STONE", "MOON_STONE")}
floor_look(I, "Captain's chest ", n)
settle(200)
check(flags.get("dc_de_chest") and all(story.inventory.get(k, 0) == v + 1 for k, v in had.items()), "a sock, a spyglass, four stones and one more")
journal("decolore_m27", "Three Eevee, in the treasure cave")
n = inside(I, "vault", (9, 6))
floor_look(I, "Three Eevee", n)
settle(300)
check(flags.get("decolore_eevee_trio") and "Flareon" in heard(), "Vaporeon, Jolteon, Flareon")
journal("decolore_m27", "Malva, in the treasure cave")
n = inside(I, "vault", (9, 6))
floor_look(I, "Malva", n)
settle(300)
check(flags.get("dc_de_malva") and "It might even be me" in heard(), "Malva knows what the stone is")
journal("decolore_m27", "Alexa, on the beach")
nearest(I, "Alexa ", "dc_fr_done")
settle(300)
check(flags.get("dc_fr_done") and "off the map" in heard(), "Alexa empties her camera")
journal("decolore_m28", "Porter, to Cave Island")
nearest(I, "Helioptile", None)
pick("FROND_ISLAND") if False else None
st = until(("PickListState",), 300)
check(type(st).__name__ == "PickListState" and len(st.choices) == 1, "the boat goes back to Frond Island")

print("4) the door's own rules")
m = CodeDoor(g, lambda w: None, partner=25, team=[37], seed=3)
m._play()
check(m.progress()[0] == 0 and m.goal_text(), "nothing right at the start")
quiet()
print("##### %d failures" % len(fails))
