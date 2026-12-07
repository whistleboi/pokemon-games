# Galar's walked story in parts (Checks 12-06): the shared code is story_parts_lib.py (how the parts and saves work).
#   galar_story    part 1: the start to batch 3 (Postwick to Milo)
#   galar_story_2  part 2: batches 4-6 (Route 5 to Ballonlea and Opal's ride), from part 1's save
#   galar_story_3  part 3: batch 7 (Route 7 to Spikemuth), from part 2's save
#   galar_story_4  part 4: batch 8 (Raihan to Leon), from part 3's save
#   galar_story_5  part 5: batch 9, the post-game (Shield, then Sword), from part 4's save
#   galar_version  the Sword / Shield pick, from part 2's save
# A new part: its body, its name below, its suites.txt line with after=.
SP_PARTS = ["galar_story", "galar_story_2", "galar_story_3", "galar_story_4", "galar_story_5"]
SP_LIB = "dev/checks/galar_story_lib.py"
SP_CODE = ["src/world/galar_story.py"]
SP_RIVAL = ("Hop", "hop")
SP_SHOT = "galar"
exec(open("dev/checks/story_parts_lib.py", encoding="utf-8").read())


def talk_ev(st, key):   # (the person whose option is story_events[key], shown now; on a route, its figure)
    if not hasattr(st, "people"):
        m = next((m for m in st.run.floor.movers if m.kind == "figure" and isinstance(m.payload, dict)
                  and key in (m.payload.get("_from_event"), (m.payload.get("event") or {}).get("flag"))), None)
        if m is None:
            return False
        said.clear(); st._use_figure(m); settle(80)
        return True
    spot = next((k for k, o in st.people.items() for c in _opts(o)
                 if isinstance(c, dict) and key in (c.get("_from_event"), (c.get("event") or {}).get("flag")) and st._shown(c)), None)
    if spot is None:
        return False
    said.clear(); st._talk(spot); settle(80)
    return True


def fight(want=None, n=900):   # (the battle that's starting: its team's ids, then won)
    cur = until(BATTLES, n)
    got = [p for p, _l in team_of(cur)]
    kind = type(getattr(cur, "next_state", None) or cur).__name__
    if type(cur).__name__ in BATTLES:
        win(cur)
    settle(200)
    return got, kind
