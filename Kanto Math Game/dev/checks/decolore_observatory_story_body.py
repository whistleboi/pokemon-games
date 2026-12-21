# The Decolore Islands, D7 (12-21): the observatory island's story, played in order - Gogoat gallops off with Tony, his mother and Officer Jenny, the
# lookout, the Foongus by the broken bridge, a palm across the river, a birthday, a bird made of stars, Alexa's battle, and Gogoat's rides.
#   bash dev/checks/run.sh decolore_observatory_story
AREA, BEFORE = "OBSERVATORY_ISLAND", 33
exec(open("dev/checks/decolore_d6_lib.py", encoding="utf-8").read())
from src.world import seamless
O = AREA
print("1) a goat, a boy, and no bridge")
journal("decolore_m33", "Porter, to Observatory Island")
flags["visited_" + O] = True
journal("decolore_m33", "The Pokemon Center")
scene(O, (44, 91), (0, -1), "dc_ob_in", "Gogoat gallops off with a boy")
journal("decolore_m33", "Tony's mother, by the Center")
nearest(O, "Tony's mother", "dc_ob_ask")
settle(200)
journal("decolore_m33", "The lookout, to the right")
nearest(O, "Tony", "dc_ob_tony")
settle(250)
check(flags.get("dc_ob_tony") and "birthday" in heard(), "it's his dad's birthday")
journal("decolore_m33", "The broken bridge")
look(O)
st = walked(O, (57, 50))
st.step(-1, 0)
fight([590, 590, 591], "dc_ob_foongus", "they weren't Poke Balls")
settle(200)
journal("decolore_m33", "Gogoat, by the river")
check(seamless.scene_name(g, O) == "OBSERVATORY_ISLAND", "no way over yet")
nearest(O, "Gogoat by the river", "dc_ob_log")
settle(300)
check(flags.get("dc_ob_log") and "CRASH" in heard(), "Vine Whip: a bridge")
look(O)
st = walked(O, (49, 50))
check(seamless.scene_name(g, O) == "OBSERVATORY_ISLAND_LOG", "the palm lies across the river")
go(-1, 0, 6, 60)
check(g.current_state.run.player[0] <= 43, "and you can walk over it: %s" % (tuple(g.current_state.run.player),))

print("2) the bird made of stars")
journal("decolore_m34", "The observatory")
n = inside(O, "observatory", (10, 7))
floor_look(O, "Tony's father", n)
settle(300)
check(flags.get("dc_ob_gift") and "Braviary" in heard(), "happy birthday")
journal("decolore_m34", "The big telescope")
for answer, right in ((0, False), (1, True)):
    n = inside(O, "observatory", (10, 7))
    floor_look(O, "Big telescope ", n)
    pick(answer)
    settle(200)
    check(bool(flags.get("dc_ob_star")) == right, "two wide wings and a crest" if right else "that one's a frying pan")
journal("decolore_m34", "Alexa, by the observatory")
nearest(O, "Alexa", "decolore_alexa")
fight([695, 715, 673], "decolore_alexa", "Alexa")
settle(200)
had = story.inventory.get("MIRACLE_SEED", 0)
nearest(O, "Alexa ", "dc_ob_done")
settle(300)
check(flags.get("dc_ob_done") and "Keep looking" in heard() and story.inventory.get("MIRACLE_SEED", 0) == had + 1, "a letter that isn't signed")

print("3) Gogoat's rides")
m = look(O)
ps = [(x, y) for y, r in enumerate(m["art"]) for x, c in enumerate(r) if c == "N"]
stops = [(q, v) for q, o in zip(ps, m["people"]) for v in (o if isinstance(o, list) else [o]) if v["text"].startswith("Gogoat") and (v.get("event") or {}).get("travel_choices")]
check(len(stops) == 4, "four places to touch its horns")
for (x, y), v in stops:
    for i, c in enumerate(v["event"]["travel_choices"]):
        to = tuple(c["land_floor"][1:])
        check(m["art"][to[1]][to[0]] in '."so', "a clear spot to get down: %s %s" % (c["text"], to)) if (x, y) == stops[0][0] or i == 0 else None
(x, y), v = stops[0]
a = next((x + i, y + j) for i, j in ((0, 1), (1, 0), (-1, 0), (0, -1)) if m["art"][y + j][x + i] in '."s')
st = walked(O, a)
st.step(x - a[0], y - a[1])
settle(80)
pick("@" + v["event"]["travel_choices"][1]["text"])
settle(200)
want = tuple(v["event"]["travel_choices"][1]["land_floor"][1:])
check(story.current_area_key == O and tuple(g.current_state.run.player) == want, "carried to %s: %s" % (v["event"]["travel_choices"][1]["text"], tuple(g.current_state.run.player)))
journal("decolore_m35", "Porter, to Exploud Island")
quiet((O,))
print("##### %d failures" % len(fails))
