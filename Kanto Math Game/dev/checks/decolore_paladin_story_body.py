# The Decolore Islands, D7 (12-21): Paladin Island's story, played in order - two brothers and a letter, Morana, the light in the snow, the Paladin
# Tournament's four rounds, and the goodbye at the pier - with the Journal at each step.
#   bash dev/checks/run.sh decolore_paladin_story
AREA, BEFORE = "PALADIN_ISLAND", 37
exec(open("dev/checks/decolore_d6_lib.py", encoding="utf-8").read())
P = AREA
print("1) three brothers and a blizzard")
flags["visited_" + P] = None
journal("decolore_m37", "Porter, to Paladin Island")
flags["visited_" + P] = True
journal("decolore_m37", "Paladin Island's pier")
scene(P, (46, 87), (0, -1), "dc_pa_in", "Chili, Cress and a letter")
journal("decolore_m37", "The foot of the lighthouse hill")
st = town(P, (33, 60))
st.step(-1, 0)
fight([362, 473, 460], "decolore_morana", "Morana")
settle(200)
journal("decolore_m37", "The lighthouse")
scene(P, (27, 46), (0, -1), "dc_pa_light", "a light in the snow")
check("Keep your Gym" in heard(), "three brothers, one Gym")

print("2) the Paladin Tournament")
journal("decolore_m4", "The tournament's host, by the ring")
nearest(P, "Tournament host", "dc_pa_sign")
settle(200)
check(flags.get("dc_pa_sign"), "signed up")
for name, flag, team, step in (("Lenora", "dc_pa_r1", [505, 573, 508], "Round one: Lenora"), ("Burgh", "dc_pa_r2", [589, 617, 542], "Round two: Burgh"),
                               ("Elesa", "dc_pa_r3", [587, 523, 604], "Round three: Elesa"), ("Alder", "paladin_tournament_won", [617, 626, 621, 584, 589, 637], "The final: Alder")):
    journal("decolore_m4", step)
    nearest(P, name, flag)
    fight(team, flag, name)
    settle(200)
journal("decolore_m4", "The pier, to say goodbye")
scene(P, (46, 81), (0, 1), "dc_pa_done", "all aboard")
check([m["id"] for m in story.get_active_missions() if m["id"].startswith("decolore_m") and m["type"] == "MAIN"] == ["decolore_m38"],
      "the Journal: after the goodbye, only Alexa's question about the stone (the Key Stone search, decolore_keystone)")
quiet((P, "PALADIN_FIELDS"))
print("##### %d failures" % len(fails))
