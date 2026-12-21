# The Decolore Islands, D4 (12-21): Torom Island's story, played in order - Professor Oak and the lunchtime blackouts, the power
# plant, three cables to pull (a wrong one stays put), the TV crew's "lighting rig" on the summit, the Rotom home on their plates
# (each changes a Rotom's form), Oak's shock, and the Rotom that comes along - with the Journal at each step.
#   bash dev/checks/run.sh decolore_torom_story
AREA = "TOROM_ISLAND"
FLAGS = ("visited_SCALCHOP_ISLAND", "visited_GRAND_SPECTRALA_ISLAND", "dc_sc_in", "dc_sc_beauty", "dc_sc_throw", "dc_sc_tiles", "dc_sc_fishy", "dc_sc_caught", "dc_sc_crew",
         "dc_sc_show", "dc_sc_king", "dc_sc_prize", "dc_sc_oshawott", "dc_tide_low", "dc_sp_giant1", "dc_sp_giant2", "dc_sp_caught", "dc_sp_crew", "dc_sp_joy",
         "dc_sp_zoroark", "dc_sp_tidy1", "dc_sp_tidy2", "dc_sp_tidy3", "dc_sp_done")
exec(open("dev/checks/decolore_story_lib.py", encoding="utf-8").read())


def pick(value):
    """Choose from the list that opens."""
    st = until(("PickListState",), 300)
    check(type(st).__name__ == "PickListState", "a list to choose from")
    if type(st).__name__ == "PickListState":
        st.pick(value)
        settle(150)


def cable(area, flag, answer):
    """Walk up to one of the crew's cables and pull one."""
    m = TM[area]
    ps = [(x, y) for y, r in enumerate(m["art"]) for x, c in enumerate(r) if c == "N"]
    x, y = next(q for q, o in zip(ps, m["people"]) if isinstance(o, list) and any((w.get("event") or {}).get("quiz_flag") == flag for w in o))
    a = next((x + i, y + j) for i, j in ((0, 1), (1, 0), (-1, 0), (0, -1)) if m["art"][y + j][x + i] in '."s')
    if area == "TOROM_ISLAND":
        st = town(area, a)
        st._talk((x, y))
        settle(80)
    else:
        st = walked(area, a)
        st.step(x - a[0], y - a[1])
        settle(80)
    pick(answer)


print("1) lights out")
journal("decolore_m11", "Porter, to Torom Island")
flags["visited_TOROM_ISLAND"] = True
journal("decolore_m11", "Professor Oak")
speak("TOROM_ISLAND", "Plant chief", "plant")
check(not flags.get("dc_to_plant"), "the chief has no time for you yet")
speak("TOROM_ISLAND", "Professor Oak")
check(flags.get("dc_to_oak") and "Rotom" in heard(), "Professor Oak, here for the Rotom")
journal("decolore_m11", "The power plant's chief")
speak("TOROM_ISLAND", "Plant chief", "plant")
check(flags.get("dc_to_plant") and "gloves" in heard(), "the chief: three strange cables, and rubber gloves")

print("2) three cables")
journal("decolore_m12", "The tower by the playground")
cable("TOROM_ISLAND", "dc_to_cable1", 0)
check(not flags.get("dc_to_cable1") and "stay just where it is" in heard(), "the town's own cable stays where it is")
cable("TOROM_ISLAND", "dc_to_cable1", 2)
check(flags.get("dc_to_cable1"), "the tower by the playground: unclipped")
journal("decolore_m12", "The west tower")
st = walked("TOROM_PEAK", (38, 29))
go(0, -1, 1)
settle(200)
check(not flags.get("dc_to_caught"), "nobody shows at the summit while the power's on")
cable("TOROM_PEAK", "dc_to_cable2", 0)
journal("decolore_m12", "The east tower")
cable("TOROM_PEAK", "dc_to_cable3", 1)
check(flags.get("dc_to_cable2") and flags.get("dc_to_cable3"), "both towers on the peak: unclipped")

print("3) the lighting rig")
journal("decolore_m12", "The big mast at the top")
st = walked("TOROM_PEAK", (38, 29))
go(0, -1, 1)
fight([694, 678, 680, 695], "dc_to_crew", "the crew at the big mast")
check("REALLY old" in heard() or flags.get("dc_to_caught"), "their machine wanted something old woken up")

print("4) the playground")
journal("decolore_m13", "Professor Oak, at the playground")
speak("TOROM_ISLAND", "Professor Oak")
check(flags.get("dc_to_done") and story.inventory.get("MAGNET", 0) >= 1 and "ZZZAP" in heard(), "Professor Oak asks for a shock, and gets one")
st = town("TOROM_ISLAND", (65, 15))
shown = {o["text"]: o for k, w in st.people.items() for o in _opts(w) if isinstance(o, dict) and st._shown(o)}
check(all((shown.get(n) or {}).get("_look") == "mon:479:" + f for n, f in (("Microwave", "heat"), ("Electric fan", "fan"), ("Lawn mower", "mow"),
                                                                        ("Refrigerator", "frost"), ("Washing machine", "wash"))), "five Rotom in five appliances, each on its plate")
check(talk(st, "Rotom") and flags.get("dc_to_rotom") and "ROTOM" in heard().upper(), "a Rotom comes along")
box = [p for p in story.player_team if p] + [p for b in (getattr(story, "pc_boxes", None) or []) for p in (b if isinstance(b, list) else []) if p]
mine = next((p for p in box if getattr(p, "pokedex_id", getattr(p, "id", None)) == 479), None)
check(mine is not None, "and it's yours: %s" % (mine and mine.name))
st = town("TOROM_ISLAND", (65, 15))
if mine is not None:
    if mine not in story.player_team:
        story.player_team[0] = mine
    talk(st, "Microwave")
    for _ in range(4):   # (its list, if it asks which Rotom)
        settle(60)
        cur = g.current_state
        if type(cur).__name__ == "PickListState":
            cur.pick(cur.choices[0][1])
    check(story._pokemon_record(next(p for p in story.player_team if p and p.id == 479)).get("form") == "heat", "the microwave: a Heat Rotom")
words = json.dumps([TM[a] for a in ("TOROM_ISLAND", "TOROM_PEAK")]) + json.dumps(D["JOURNAL_MISSIONS"])
from src.world import story_events
words += json.dumps([v for k, v in story_events.EVENTS.items() if k.startswith("dc_")])
check("flare" not in words.lower().replace("flareon", ""), "who the crew really are is never said")
print("##### %d failures" % len(fails))
