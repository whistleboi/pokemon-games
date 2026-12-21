# The Decolore Islands, D3 (12-20): Grand Spectrala's story, played in order - high tide, the meal that waits it out, the giants
# in the mist of the Islet, the TV crew and their meter, the old Pokemon Center's nurse who isn't there, the Zoroark behind it
# all, tidying up, the Center open again (it heals and sells), and the Zorua that comes along - with the Journal at each step.
#   bash dev/checks/run.sh decolore_spectrala_story
AREA = "GRAND_SPECTRALA_ISLAND"
FLAGS = ("visited_SCALCHOP_ISLAND", "dc_sc_in", "dc_sc_beauty", "dc_sc_throw", "dc_sc_tiles", "dc_sc_fishy", "dc_sc_caught", "dc_sc_crew", "dc_sc_show", "dc_sc_king",
         "dc_sc_prize", "dc_sc_oshawott")
exec(open("dev/checks/decolore_story_lib.py", encoding="utf-8").read())

print("1) high tide, and a meal")
journal("decolore_m8", "Porter, to Grand Spectrala Island")
flags["visited_GRAND_SPECTRALA_ISLAND"] = True
journal("decolore_m8", "The restaurant, till the tide goes out")
st = town("GRAND_SPECTRALA_ISLAND", (31, 14))
check(all(st.grid[y][x] == "c" for y in range(9) for x in range(76)), "the sandbar is under the sea")
speak("GRAND_SPECTRALA_ISLAND", "Restaurant owner", "restaurant")
check(flags.get("dc_tide_low") and "CUSTOMER" in heard(), "fed till the tide went out")
st = town("GRAND_SPECTRALA_ISLAND", (31, 14))
check(st.grid[4][31] == "s" and "^" in "".join(st.grid[0]), "low tide: the sandbar is dry, and leads to the Islet")

print("2) the giants")
journal("decolore_m8", "Over the sandbar to the Islet")
st = walked("SPECTRALA_WOODS", (25, 45))
go(0, -1, 1)
settle(300)
check(flags.get("dc_sp_giant1") and "Heatmor" in heard() and "nothing there" in heard(), "a Heatmor as tall as a house, and then nothing but fog")
st = walked("SPECTRALA_WOODS", (18, 34))
go(0, -1, 1)
settle(300)
check(flags.get("dc_sp_giant2") and "no shadow" in heard(), "a Golurk with no shadow")
journal("decolore_m8", "The high path")
st = walked("SPECTRALA_WOODS", (19, 28))
go(0, -1, 1)
fight([711, 678, 668], "dc_sp_crew", "the crew and their meter")

print("3) the old Pokemon Center")
journal("decolore_m9", "The old Pokemon Center")
door = next(tuple(int(v) for v in k.split(",")) for k in TM["SPECTRALA_WOODS"]["inside"])
st = walked("SPECTRALA_WOODS", (door[0], door[1] + 1))
st.step(0, -1)
settle(120)
check(type(g.current_state).__name__ in BATTLES or g.current_state.run.index == 1, "in at the door")
fight([571], "dc_sp_zoroark", "the Zoroark")
check(flags.get("dc_sp_joy") and "isn't there" in heard(), "the nurse who isn't there, and the one who is")

print("4) tidying up")
for text, label, flag in (("Leaves on the floor", "Leaves on the floor", "dc_sp_tidy1"), ("Dusty window", "The dusty window", "dc_sp_tidy2"), ("Old beds", "The old beds", "dc_sp_tidy3")):
    journal("decolore_m10", label)
    walked("SPECTRALA_WOODS", (16, 20), 1)
    if flag == "dc_sp_tidy1":
        floor_look("SPECTRALA_WOODS", "Nurse Joy ")
        check(not flags.get("dc_sp_done"), "Nurse Joy: three jobs first")
    floor_look("SPECTRALA_WOODS", text)
    check(flags.get(flag), "%s: done" % text)
journal("decolore_m10", "Nurse Joy")
walked("SPECTRALA_WOODS", (16, 20), 1)
floor_look("SPECTRALA_WOODS", "Nurse Joy ")
settle(300)
check(flags.get("dc_sp_done") and story.inventory.get("FULL_RESTORE", 0) >= 3, "the Islet's Pokemon Center is open again")
st = g.current_state
check(type(st).__name__ == "DungeonState" and st.run.index == 1 and tuple(st.run.player) == (7, 13), "and there you stand, in a Center that is clean: %s" % type(st).__name__)
from src.states.overworld import walk_town as _wt
new = _wt.story_map(g, "SPECTRALA_WOODS")
check(new["fog3d"]["far"] > TM["SPECTRALA_WOODS"]["fog3d"]["far"], "and the mist over the wood lifts")
TM["SPECTRALA_WOODS"] = new
for p in story.player_team:
    if p:
        p.current_hp = 1
walked("SPECTRALA_WOODS", (7, 14), 1)
g.current_state.run.player = (7, 12)
g.current_state.step(0, -1)   # (over the counter)
settle(200)
check(all(p.current_hp > 1 for p in story.player_team if p), "Nurse Joy at the desk heals your team")
walked("SPECTRALA_WOODS", (7, 14), 1)
floor_look("SPECTRALA_WOODS", "Zorua")
settle(100)
check(flags.get("dc_sp_zorua") and "ZORUA" in heard().upper(), "Zorua comes along")
check(not any(m["id"].startswith("decolore_m") and m["type"] == "MAIN" for m in story.get_active_missions()), "the Journal: Grand Spectrala done")
words = json.dumps([TM[a] for a in ("GRAND_SPECTRALA_ISLAND", "SPECTRALA_WOODS")]) + json.dumps(D["JOURNAL_MISSIONS"])
from src.world import story_events
words += json.dumps([v for k, v in story_events.EVENTS.items() if k.startswith("dc_")])
check("flare" not in words.lower(), "who the crew really are is never said")
print("##### %d failures" % len(fails))
