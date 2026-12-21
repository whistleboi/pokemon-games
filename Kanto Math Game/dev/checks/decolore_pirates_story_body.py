# The Decolore Islands, D4 (12-21): the Pirate Isles' story, played in order - Officer Jenny, three clues, the Ducklett on guard, the
# cove and its double battle, the TV crew inked, the storm rescue (by its own rules too), everything given back, the new Coast
# Guard and its boats - with the Journal at each step.
#   bash dev/checks/run.sh decolore_pirates_story
AREA = "DECOLORE_PIRATE_ISLES"
FLAGS = ("visited_SCALCHOP_ISLAND", "visited_GRAND_SPECTRALA_ISLAND", "dc_sc_in", "dc_sc_beauty", "dc_sc_throw", "dc_sc_tiles", "dc_sc_fishy", "dc_sc_caught", "dc_sc_crew",
         "dc_sc_show", "dc_sc_king", "dc_sc_prize", "dc_sc_oshawott", "dc_tide_low", "dc_sp_giant1", "dc_sp_giant2", "dc_sp_caught", "dc_sp_crew", "dc_sp_joy",
         "dc_sp_zoroark", "dc_sp_tidy1", "dc_sp_tidy2", "dc_sp_tidy3", "dc_sp_done", "visited_TOROM_ISLAND", "dc_to_oak", "dc_to_plant", "dc_to_cable1", "dc_to_cable2",
         "dc_to_cable3", "dc_to_caught", "dc_to_crew", "dc_to_done")
exec(open("dev/checks/decolore_story_lib.py", encoding="utf-8").read())


def pick(value):
    """Choose from the list that opens."""
    st = until(("PickListState",), 300)
    check(type(st).__name__ == "PickListState", "a list to choose from")
    if type(st).__name__ == "PickListState":
        st.pick(value)
        settle(150)


P = "DECOLORE_PIRATE_ISLES"
COVE = 1 + list(TM[P]["rooms"]).index("cove")
print("1) three clues")
journal("decolore_m14", "Porter, to the Pirate Isles")
flags["visited_" + P] = True
journal("decolore_m14", "Officer Jenny")
speak(P, "Fisherman")
check(not flags.get("dc_pi_clue1"), "the fisherman's only upset, till Officer Jenny sends you")
speak(P, "Officer Jenny")
check(flags.get("dc_pi_in") and "PIRATES" in heard(), "Officer Jenny")
speak(P, "Ducklett")
check(not flags.get("dc_pi_cave") and "looking very hard at the sky" in heard(), "a Ducklett in the way, with nothing to say")
for who, label, flag in (("Fisherman", "The fisherman", "dc_pi_clue1"), ("Snack seller", "The snack seller", "dc_pi_clue2"), ("Fruit farmer", "The fruit farmer", "dc_pi_clue3")):
    journal("decolore_m14", label)
    speak(P, who)
    check(flags.get(flag), "%s: a clue" % who)
journal("decolore_m14", "The hollow in the dark rocks")
speak(P, "Ducklett")
check(flags.get("dc_pi_cave") and "corn dog" in heard(), "the Ducklett gives itself away")

print("2) the cove")
journal("decolore_m15", "Croconaw, in the cove")
door = next(tuple(int(v) for v in k.split(",")) for k, r in TM[P]["inside"].items() if r == "cove")
st = walked(P, (door[0], door[1] + 1))
st.step(0, -1)
settle(60)
cur = until(BATTLES, 1500)
b = getattr(cur, "next_state", None) or cur
check((getattr(b, "battle_options", None) or {}).get("double"), "two against two")
fight([580, 224, 184, 159], "dc_pi_gang", "the four pirates")
settle(500)
check(flags.get("dc_pi_offer") and "INK" in heard(), "straight after, the TV crew's offer, answered in ink")
check(type(g.current_state).__name__ == "DungeonState" and g.current_state.run.index == COVE, "still in their cove")
journal("decolore_m15", "Croconaw, and the three Darumaka out at sea")
st = walked(P, (18, 9), COVE)
floor_look(P, "Croconaw", COVE)
st = until(("StormRescue",), 400)
check(type(st).__name__ == "StormRescue", "out into the storm")


def swim(m):
    """Swim well: to the raft if its lane's clear, else out of the way of the next wave."""
    near = {t[1] for t in m.things if t[0] == "wave" and m.ME - .05 < t[2] < m.ME + .28}
    raft = next((t[1] for t in m.things if t[0] == "raft" and t[2] > m.ME - .03), None)
    want = raft if raft is not None and raft not in near else m.lane if m.lane not in near else min((l for l in range(m.LANES) if l not in near), key=lambda l: abs(l - m.lane), default=m.lane)
    if want != m.lane:
        m._swim(1 if want > m.lane else -1)


from src.minigames.storm_rescue import StormRescue
won = []
for seed in range(6):
    m = StormRescue(g, lambda w: None, level=2, partner=159, team=[159, 554], seed=seed)
    m._play()
    for _ in range(9000):
        if m.phase != "PLAY":
            break
        swim(m)
        m.update()
    m.draw()
    won.append(m.phase)
check(won.count("WON") >= 5, "the rescue, played well: %s" % won)
m = StormRescue(g, lambda w: None, level=2, partner=159, team=[159, 554], seed=1)
m._play()
for _ in range(9000):
    if m.phase != "PLAY":
        break
    m.update()
check(m.phase == "LOST", "and lost by floating about: %s" % m.phase)
if type(st).__name__ == "StormRescue":
    st._play()
    st.score = st.RESCUES
    st.check_goal()
    st.on_done(True)
    settle(200)
check(flags.get("dc_pi_storm") and "Darumaka" in heard(), "three Darumaka, safe on the sand")

print("3) sorry, and thank you")
speak(P, "Officer Jenny")
check(not flags.get("dc_pi_done"), "Officer Jenny: give it all back first")
for who, label, flag in (("Fisherman", "The fisherman", "dc_pi_back1"), ("Snack seller", "The snack seller", "dc_pi_back2"), ("Fruit farmer", "The fruit farmer", "dc_pi_back3")):
    journal("decolore_m16", label)
    speak(P, who)
    check(flags.get(flag), "%s: everything back" % who)
journal("decolore_m16", "Officer Jenny")
speak(P, "Officer Jenny")
check(flags.get("dc_pi_done") and story.inventory.get("SHELL_BELL", 0) >= 1, "the Decolore Coast Guard")
check(not any(m["id"].startswith("decolore_m") and m["type"] == "MAIN" for m in story.get_active_missions()), "the Journal: the Pirate Isles done")
speak(P, "Officer Jenny")
fight([580, 224, 184, 159], "decolore_officer_jenny", "Officer Jenny's sea team")

print("4) the Coast Guard's boats")
for a in ("HONEY_ISLAND", "SCALCHOP_ISLAND", "GRAND_SPECTRALA_ISLAND", "TOROM_ISLAND"):
    st = town(a, beside(a, "Coast Guard boat"))
    check(talk(st, "Coast Guard boat"), "%s: a boat at the dock" % a)
    pick("@Pirate Isles")
    st = until(("DungeonState",), 900)
    settle(40)
    check(story.current_area_key == P and tuple(st.run.player) == (23, 89), "%s to the Pirate Isles' dock %s" % (a, tuple(st.run.player) if hasattr(st, "run") else ""))
speak(P, "Coast Guard boat")
pick("TOROM_ISLAND")
until(("CityState", "WalkTownState"), 900)
settle(40)
check(story.current_area_key == "TOROM_ISLAND" and tuple(g.current_state.player) == (46, 49), "and back to Torom's dock %s" % (tuple(getattr(g.current_state, "player", ())),))
for p in story.player_team:
    if p:
        p.current_hp = 1
walked(P, (7, 13), 1 + list(TM[P]["rooms"]).index("center"))
floor_look(P, "Nurse Joy", 1 + list(TM[P]["rooms"]).index("center"))
settle(150)
check(all(p.current_hp > 1 for p in story.player_team if p), "the resort's Nurse Joy heals your team")
words = json.dumps(TM[P])
check("flare" not in words.lower(), "who the crew really are is never said")
print("##### %d failures" % len(fails))
