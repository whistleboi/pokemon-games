# The Decolore Islands, D5a (12-21): Wayfarer Island's story, played in order - the last Caterpie, three Oran Berries, the String Swing
# (by its own rules too), the Ursaring it wakes, the TV crew's net, and the goodbye when the flock leaves - with the Journal at each step.
#   bash dev/checks/run.sh decolore_wayfarer_story
AREA = "WAYFARER_ISLAND"
FLAGS = ("visited_SCALCHOP_ISLAND", "visited_GRAND_SPECTRALA_ISLAND", "dc_sc_in", "dc_sc_beauty", "dc_sc_throw", "dc_sc_tiles", "dc_sc_fishy", "dc_sc_caught", "dc_sc_crew",
         "dc_sc_show", "dc_sc_king", "dc_sc_prize", "dc_sc_oshawott", "dc_tide_low", "dc_sp_giant1", "dc_sp_giant2", "dc_sp_caught", "dc_sp_crew", "dc_sp_joy",
         "dc_sp_zoroark", "dc_sp_tidy1", "dc_sp_tidy2", "dc_sp_tidy3", "dc_sp_done", "visited_TOROM_ISLAND", "dc_to_oak", "dc_to_plant", "dc_to_cable1", "dc_to_cable2",
         "dc_to_cable3", "dc_to_caught", "dc_to_crew", "dc_to_done", "visited_DECOLORE_PIRATE_ISLES",
         "dc_pi_in", "dc_pi_clue1", "dc_pi_clue2", "dc_pi_clue3", "dc_pi_cave", "dc_pi_met", "dc_pi_gang", "dc_pi_offer", "dc_pi_storm", "dc_pi_back1",
         "dc_pi_back2", "dc_pi_back3", "dc_pi_done")
exec(open("dev/checks/decolore_story_lib.py", encoding="utf-8").read())
W = "WAYFARER_ISLAND"


def nearest(text, flag):
    """Walk up to the one by that name whose event sets that flag, and talk."""
    m = TM[W]
    ps = [(x, y) for y, r in enumerate(m["art"]) for x, c in enumerate(r) if c == "N"]
    x, y = next(q for q, o in zip(ps, m["people"]) for v in (o if isinstance(o, list) else [o])
                if v["text"] == text and flag in ((v.get("event") or {}).get("flag"), (v.get("event") or {}).get("win_flag")))
    a = next((x + i, y + j) for i, j in ((0, 1), (1, 0), (-1, 0), (0, -1)) if m["art"][y + j][x + i] in '."s')
    st = walked(W, a)
    st.step(x - a[0], y - a[1])
    settle(80)


print("1) the last Caterpie")
journal("decolore_m17", "Porter, to Wayfarer Island")
flags["visited_" + W] = True
journal("decolore_m17", "The migration watcher")
nearest("Caterpie", "dc_wa_friend")
check(not flags.get("dc_wa_friend") and "tummy" in heard(), "a shy Caterpie, and a hungry one")
speak(W, "Migration watcher")
check(flags.get("dc_wa_in") and "Three ought to do it" in heard(), "the watcher: three Oran Berries")
for k, label in ((1, "An Oran tree in the grove"), (2, "A second Oran tree"), (3, "A third Oran tree")):
    journal("decolore_m17", label)
    nearest("Oran tree ", "dc_wa_berry%d" % k)
    check(flags.get("dc_wa_berry%d" % k), "Oran Berry %d" % k)
journal("decolore_m17", "Caterpie, by the flowers")
nearest("Caterpie", "dc_wa_friend")
check(flags.get("dc_wa_friend") and "munch" in heard(), "friends")

print("2) growing up fast")
journal("decolore_m18", "Caterpie, in the wood")
nearest("Caterpie", "dc_wa_swing")
st = until(("StringSwing",), 400)
check(type(st).__name__ == "StringSwing", "the String Swing")
from src.minigames.string_swing import StringSwing
won = []
for seed in range(4):
    m = StringSwing(g, lambda w: None, level=2, partner=10, team=[10], seed=seed)
    m._play()
    for _ in range(9000):
        if m.phase != "PLAY":
            break
        if abs(m.angle() - m.mid) < m.half * .7:
            m.on_tap((0, 0))
        m.update()
    m.draw()
    won.append(m.phase)
check(won == ["WON"] * 4, "trained well: %s in %d seconds" % (won, m.seconds()))
m = StringSwing(g, lambda w: None, level=2, partner=10, team=[10], seed=1)
m._play()
for _ in range(9000):
    if m.phase != "PLAY":
        break
    if abs(m.angle() - m.mid) > m.half * 1.5:
        m.on_tap((0, 0))
    m.update()
check(m.phase == "LOST", "and lost by letting go anywhere: %s" % m.phase)
if type(st).__name__ == "StringSwing":
    st._play()
    st.score = st.SWINGS
    st.check_goal()
    st.on_done(True)
    settle(200)
check(flags.get("dc_wa_swing") and "takes a bow" in heard(), "Caterpie takes a bow")
journal("decolore_m18", "The end of the wood path")
st = walked(W, (26, 29))
for d in ((0, -1),) * 3:
    if not flags.get("dc_wa_ursa_met"):
        go(*d, 1)
fight([217], "dc_wa_ursa", "the Ursaring it woke")
settle(200)

print("3) the net")
journal("decolore_m19", "The lookout")
st = walked(W, (57, 28))
go(0, -1, 1)
fight([666, 668, 671, 678], "dc_wa_crew", "the crew and their net")
settle(200)
journal("decolore_m19", "The edge of the lookout")
had = story.inventory.get("SILVER_POWDER", 0)
st = walked(W, (58, 22))
go(0, -1, 1)
for _ in range(20):
    if flags.get("dc_wa_done"):
        break
    settle(120)
check(flags.get("dc_wa_gone") and "hundreds of wings" in heard(), "the wind turns, and they leave")
settle(200)
check(flags.get("dc_wa_done") and story.inventory.get("SILVER_POWDER", 0) == had + 1, "and a heap of silver dust on the grass")
check(not any(m["id"].startswith("decolore_m") and m["type"] == "MAIN" for m in story.get_active_missions()), "the Journal: Wayfarer Island done")
speak(W, "Ursaring")
check("tiny bites" in heard(), "Ursaring, no hard feelings")

print("4) by the Coast Guard's boat")
speak(W, "Coast Guard boat")
st = until(("PickListState",), 300)
check(type(st).__name__ == "PickListState" and len(st.choices) == 5, "a ride to the other five islands")
words = json.dumps(TM[W]) + json.dumps(D["JOURNAL_MISSIONS"])
check("flare" not in words.lower(), "who the crew really are is never said")
print("##### %d failures" % len(fails))
