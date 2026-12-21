# The Decolore Islands, D5b (12-21): Capacia Island's story, played in order - two friends and a bitter fruit, the shy Dunsparce, Gemma,
# Jirachi and the lake, Malva at the Shrine of the Mountain, and the town the Beheeyem put to sleep - with the Journal at each step.
#   bash dev/checks/run.sh decolore_capacia_story
AREA = "CAPACIA_ISLAND"
FLAGS = ("visited_SCALCHOP_ISLAND", "visited_GRAND_SPECTRALA_ISLAND", "dc_sc_in", "dc_sc_beauty", "dc_sc_throw", "dc_sc_tiles", "dc_sc_fishy", "dc_sc_caught", "dc_sc_crew",
         "dc_sc_show", "dc_sc_king", "dc_sc_prize", "dc_sc_oshawott", "dc_tide_low", "dc_sp_giant1", "dc_sp_giant2", "dc_sp_caught", "dc_sp_crew", "dc_sp_joy",
         "dc_sp_zoroark", "dc_sp_tidy1", "dc_sp_tidy2", "dc_sp_tidy3", "dc_sp_done", "visited_TOROM_ISLAND", "dc_to_oak", "dc_to_plant", "dc_to_cable1", "dc_to_cable2",
         "dc_to_cable3", "dc_to_caught", "dc_to_crew", "dc_to_done", "visited_DECOLORE_PIRATE_ISLES",
         "dc_pi_in", "dc_pi_clue1", "dc_pi_clue2", "dc_pi_clue3", "dc_pi_cave", "dc_pi_met", "dc_pi_gang", "dc_pi_offer", "dc_pi_storm", "dc_pi_back1",
         "dc_pi_back2", "dc_pi_back3", "dc_pi_done", "visited_WAYFARER_ISLAND",
         "dc_wa_in", "dc_wa_berry1", "dc_wa_berry2", "dc_wa_berry3", "dc_wa_friend", "dc_wa_swing", "dc_wa_ursa_met", "dc_wa_ursa", "dc_wa_caught", "dc_wa_crew",
         "dc_wa_gone", "dc_wa_done")
exec(open("dev/checks/decolore_story_lib.py", encoding="utf-8").read())
I, H, P = "CAPACIA_ISLAND", "CAPACIA_HEIGHTS", "CAPACIA_PORT"


def pick(value):
    """Choose from the list that opens."""
    st = until(("PickListState",), 300)
    check(type(st).__name__ == "PickListState", "a list to choose from")
    if type(st).__name__ == "PickListState":
        st.pick(value)
        settle(150)

def nearest(area, text, flag, answer=None):
    """Walk up to the one by that name whose event sets that flag, and talk (and answer, when asked)."""
    m = TM[area]
    if area == "CAPACIA_HEIGHTS" and not flags.get("dc_ca_wish"):
        m = m["story_maps"][0]["map"]
    ps = [(x, y) for y, r in enumerate(m["art"]) for x, c in enumerate(r) if c == "N"]
    ev = lambda v: v.get("event") or {}
    x, y = next(q for q, o in zip(ps, m["people"]) for v in (o if isinstance(o, list) else [o])
                if v["text"] == text and flag in (ev(v).get("flag"), ev(v).get("win_flag"), ev(v).get("quiz_flag")))
    a = next((x + i, y + j) for i, j in ((0, 1), (1, 0), (-1, 0), (0, -1)) if m["art"][y + j][x + i] in '."s')
    st = walked(area, a)
    st.step(x - a[0], y - a[1])
    settle(80)
    if answer is not None:
        pick(answer)


print("1) a bitter fruit")
journal("decolore_m20", "Porter, to Capacia Island")
flags["visited_" + I] = True
journal("decolore_m20", "Cilan, by the fruit tree")
speak(I, "Cilan")
check(flags.get("dc_ca_in") and "BITTER" in heard(), "Cilan: Screech, and a bitter fruit")
for k, wrong, right, label in ((1, 0, 1, "A Dunsparce in the yellow flowers"), (2, 1, 0, "Dunsparce, further along"), (3, 0, 2, "Dunsparce, in the southern flowers")):
    journal("decolore_m20", label)
    if k == 1:
        nearest(I, "Dunsparce", "dc_ca_dun1", wrong)
        check(not flags.get("dc_ca_dun1") and "SCREEEEECH" in heard(), "running at it: Screech")
    nearest(I, "Dunsparce", "dc_ca_dun%d" % k, right)
    check(flags.get("dc_ca_dun%d" % k), "closer, the quiet way (%d)" % k)
journal("decolore_m20", "Iris, in the meadow")
speak(I, "Iris")
check(flags.get("dc_ca_iris") and "FIRST" in heard(), "Iris, with a Dunsparce in her lap")
journal("decolore_m20", "The fruit tree")
nearest(I, "Fruit tree ", "dc_ca_fruit", 0)
check(not flags.get("dc_ca_fruit") and "BITTER" in heard(), "a fruit from the shade: bitter")
nearest(I, "Fruit tree ", "dc_ca_fruit", 1)
check(flags.get("dc_ca_fruit"), "a fruit from the sun: sweet")
journal("decolore_m20", "Cilan, with the sweet fruit")
speak(I, "Cilan")
check(flags.get("dc_ca_sorry") and "I'm sorry I" in heard(), "both of them sorry at the same moment")

print("2) the wish")
flags["visited_" + H] = True
journal("decolore_m21", "Gemma, by the dry lake")
speak(H, "Gemma")
check(flags.get("dc_ca_gemma") and "Jirachi" in heard(), "Gemma: two years without rain")
journal("decolore_m21", "The star stone")
nearest(H, "Star stone ", "dc_ca_stone", 0)
check(not flags.get("dc_ca_stone"), "one touch isn't enough")
nearest(H, "Star stone ", "dc_ca_stone", 1)
check(flags.get("dc_ca_stone"), "seven touches, one for every day")
journal("decolore_m21", "The one on the step")
speak(H, "Jirachi")
check(flags.get("dc_ca_wake"), "Jirachi wakes")
journal("decolore_m21", "The Shrine of the Mountain")
st = walked(H, (35, 17))
go(0, -1, 1)
fight([324, 229, 663, 668], "dc_ca_malva", "Malva, all smiles")
settle(200)
check(flags.get("dc_ca_met") and "WILL-O-WISP" not in heard(), "the Shrine of the Mountain")
journal("decolore_m21", "Gemma, at the top")
speak(H, "Gemma ")
settle(120)
check(flags.get("dc_ca_wish") and "RAINING" in heard(), "it's raining!")
st = walked(H, (34, 16))
from src.world import seamless
check(seamless.scene_name(g, H) == "CAPACIA_HEIGHTS_GREEN", "and the heights are green")
speak(H, "Gemma ")
check("a sky in it" in heard(), "Gemma, looking at her lake")
opt = next(v for o in TM[H]["people"] for v in (o if isinstance(o, list) else [o]) if v.get("action") == "BOSS")
check(opt["boss"]["id"] == 385 and opt["boss"]["victory_flag"] == "decolore_jirachi" and "dc_ca_wish" in opt["condition"], "Jirachi stays to play: %s, Lv. %d" % (opt["boss"]["name"], opt["boss"]["level"]))

print("3) the town that beeped")
flags["visited_" + P] = True
journal("decolore_m22", "Porter, in Capacia Port")
speak(P, "Jogger")
check("beep" in heard() or "bwoooop" in heard(), "nobody says good morning")
speak(P, "Porter")
check(flags.get("dc_ca_port") and "light fell" in heard(), "Porter, awake: a light fell in the west field")
journal("decolore_m22", "The west field")
speak(P, "Beheeyem")
check(flags.get("dc_ca_ship") and "find?" in heard(), "the Beheeyem: something round and gold is missing")
journal("decolore_m22", "The TV assistant, by the pier")
speak(P, "Show assistant")
fight([687, 678, 700, 695], "dc_ca_part", "the crew and their lucky coin")
settle(200)
journal("decolore_m22", "The ship in the west field")
had = story.inventory.get("AMULET_COIN", 0)
st = town(P, (35, 42))
st.step(-1, 0)
for _ in range(20):
    if flags.get("dc_ca_done") and flags.get("dc_ca_fly"):   # (the flight is marked a few frames after its prize)
        break
    settle(120)
check(flags.get("dc_ca_fly") and "one more star" in heard(), "the ship flies home")
settle(200)
check(flags.get("dc_ca_done") and story.inventory.get("AMULET_COIN", 0) == had + 1, "everybody wakes up, and a real Amulet Coin")
speak(P, "Jogger")
check("walked round this square" in heard(), "good morning at last")
journal("decolore_m23", "Porter, to Harvest Island")
speak(P, "Ship's officer")
st = until(("PickListState",), 300)
check(type(st).__name__ == "PickListState", "the officer rows you to the Decolore Queen")
words = json.dumps([TM[a] for a in (I, H, P)]) + json.dumps(D["JOURNAL_MISSIONS"])
check("flare" not in words.lower().replace("flareon", ""), "who the crew really are is never said")
print("##### %d failures" % len(fails))
