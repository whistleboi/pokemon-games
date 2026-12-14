# Paldea's walked story in parts (Checks 12-06): the shared code is story_parts_lib.py (how the parts and saves work).
#   paldea_story    part 1: the pilot (Cabo Poco to Los Platos)
#   paldea_story_2  part 2: batch 1 (Area One North, Mesagoza, the Academy, to the Treasure Hunt)
#   paldea_story_3  part 3: batch 2 (Cortondo: Katy's Gym Test, the olive roll, and Katy)
#   paldea_story_4  part 4: batch 3 (Artazon's Sunflora and Brassius, the Segin base, Bombirdier)
# A new part: its body, its name below, its suites.txt line with after=.
SP_PARTS = ["paldea_story", "paldea_story_2", "paldea_story_3", "paldea_story_4", "paldea_story_5",
            "paldea_story_6", "paldea_story_7", "paldea_story_8", "paldea_story_9",
            "paldea_story_10", "paldea_story_11", "paldea_story_12", "paldea_story_13", "paldea_story_14",
            "paldea_story_15", "paldea_story_16", "paldea_story_17", "paldea_story_18", "paldea_story_19", "paldea_story_20",
            "paldea_story_21", "paldea_story_22", "paldea_story_23", "paldea_story_24", "paldea_story_25", "paldea_story_26", "paldea_story_27"]
SP_LIB = "dev/checks/paldea_story_lib.py"
SP_CODE = ["src/world/paldea_story.py", "src/world/paldea_version.py"]
SP_RIVAL = ("Nemona", "nemona")
SP_SHOT = "paldea"
exec(open("dev/checks/story_parts_lib.py", encoding="utf-8").read())
_sp_settle = settle


def settle(n=60):   # (F12 12-13: the story-scene screens, src/states/story_scene.py - a flashback tapped through line by line,
    _sp_settle(n)   #  its words kept in said; the credits skipped to their end - then the rest of the event settles as before)
    for _ in range(600):
        st = g.current_state
        nm = type(st).__name__
        if nm == "FlashbackState":
            if st.stage == "talk":
                ln = st._line()
                if not said or said[-1] != ln:
                    said.append(ln)
                st.line_t = -10 ** 7
            elif st.stage == "out":
                st.stage_t = -10 ** 7
            if _ % 7 == 0:
                st.draw()
            st._tap(); st.update()
        elif nm == "CreditsState":
            st.draw(); st.skip += 10 ** 7; st.update()
        else:
            break
    else:
        return
    if _:
        _sp_settle(n)
