# The Decolore Islands, D8 (12-21, Jordan: "We need to also make the tournament replayable at some point"): the Paladin Tournament played
# again, twice over - say no, sign up, the same four guests six levels up, the prize, and the ring open once more - with the news crew, Malva
# and Alexa in their own colours, and what Kalos says to somebody who sailed the islands.
#   bash dev/checks/run.sh decolore_cup
AREA, BEFORE = "PALADIN_ISLAND", 37
exec(open("dev/checks/decolore_d6_lib.py", encoding="utf-8").read())
from src.world import story_events as SE
P = AREA
CUP = ["dc_cup", "dc_cup_1", "dc_cup_2", "dc_cup_3", "dc_cup_4"]
ROUNDS = (("Lenora", [505, 573, 508], "dc_pa_r1"), ("Burgh", [589, 617, 542], "dc_pa_r2"), ("Elesa", [587, 523, 604], "dc_pa_r3"),
          ("Alder", [617, 626, 621, 584, 589, 637], "paladin_tournament_won"))
STORY = ["visited_PALADIN_ISLAND", "dc_pa_meet", "dc_pa_snow", "dc_pa_in", "decolore_morana", "dc_pa_light", "dc_pa_sign", "dc_pa_r1", "dc_pa_r2", "dc_pa_r3", "paladin_tournament_won"]
for f in STORY:
    flags[f] = True


def host():
    """What the host would do now: the event, or None for a plain word."""
    ps = [v for o in TM[P]["people"] for v in (o if isinstance(o, list) else [o]) if v["text"].strip() == "Tournament host"]
    ok = lambda c: (not flags.get(c[4:])) if c.startswith("not:") else bool(flags.get(c))
    c = lambda v: [v["condition"]] if isinstance(v.get("condition"), str) else v.get("condition") or []
    return [v for v in ps if all(ok(q) for q in c(v))]


print("1) not before the goodbye")
now = host()
check(len(now) == 1 and "winner" in json.dumps(now[0]), "won, not yet said goodbye: the host has only a word")
flags["dc_pa_done"] = True

print("2) the tournament, again and again")
for turn in (1, 2):
    if turn == 1:
        nearest(P, "Tournament host", "dc_cup", 1)
        settle(120)
        check(not flags.get("dc_cup"), "not just now: nothing starts")
    nearest(P, "Tournament host", "dc_cup", 0)
    settle(200)
    check(flags.get("dc_cup"), "turn %d: signed up" % turn)
    for i, (name, team, first) in enumerate(ROUNDS, 1):
        check(len(host()) == 1 and name.lower() in json.dumps(host()[0]).lower(), "the host calls %s" % name)
        nearest(P, name, CUP[i])
        fight(team, CUP[i], "round %d: %s" % (i, name))
        settle(200)
        a, b = SE.EVENTS[CUP[i]]["battle"]["levels"], SE.EVENTS[first]["battle"]["levels"]
        check([q - 6 for q in a] == b and max(a) <= 74, "%s's levels %s: six up on the first time, whoever you are" % (name, a))
    now = host()
    check(len(now) == 1 and (now[0].get("event") or {}).get("clear") == CUP, "the host has the prize")
    candy = story.inventory.get("RARE_CANDY", 0)   # (the rounds have given their own)
    st = town(P, beside(P, "Tournament host"))
    talk(st, "Tournament host")
    settle(200)
    check(story.inventory.get("RARE_CANDY", 0) == candy + 3 and not any(flags.get(f) for f in CUP), "turn %d: the prize, and the ring is open again" % turn)
check(all(flags.get(f) for f in STORY + ["dc_pa_done"]), "the story's own flags are left alone")
check(not any(m["id"].startswith("decolore_m") and m["type"] == "MAIN" and m["id"] != "decolore_m38" for m in story.get_active_missions()),
      "the Journal isn't sent back to the tournament (only on to the Key Stone search)")

print("3) their own colours")
import os
used = json.dumps([TM[a] for a in TM if D["STORY_PROGRESSION"].get(a)]) + json.dumps({k: v for k, v in SE.EVENTS.items() if k.startswith(("dc_", "decolore_"))})
for n in ("dc_malva", "dc_alexa", "dc_crew", "dc_camera"):
    check(n + ".png" in used and os.path.exists("assets/graphics/dungeon/characters/%s.png" % n), n)
for n in ("dc_alexa", "dc_interviewers", "malva"):
    check('"sprite": "%s.png"' % n in used and os.path.exists("assets/graphics/sprites/trainers/%s.png" % n), n + " in battle")
check("g5_rita" not in used and "pt_interviewers" not in used, "no stand-ins left")

print("4) and then, in Kalos")
met = TM["KALOS_POKEMON_LEAGUE"]["rooms"]["malva"]["people"][0]
check("decolore_malva_finale" in met[0]["condition"] and "islands" in met[0]["event"]["lines"][0] and met[0]["event"]["battle"] == met[1]["event"]["battle"], "Malva knows you, and battles as ever")
check("decolore_malva_finale" not in met[1]["condition"], "Malva, to everybody else")
al = next(o for o in TM["LUMIOSE_PLAZAS"]["rooms"]["press"]["people"] if isinstance(o, list) and o[0]["text"] == "Alexa")
check("dc_pa_done" in al[0]["condition"] and all(v["event"].get("cab") for v in al[1:]), "Alexa at the Lumiose Press, then her cab as ever")
print("##### %d failures" % len(fails))
