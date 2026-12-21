# The Decolore Islands, D5b (12-21): Harvest Island's story, played in order - Alexa's lost camera, two missing pies, the last Harvest
# Tree, three bouts of Pokemon Sumo (by its own rules too), and a Berry broken in two - with the Journal at each step.
#   bash dev/checks/run.sh decolore_harvest_story
AREA = "HARVEST_ISLAND"
FLAGS = ("visited_SCALCHOP_ISLAND", "visited_GRAND_SPECTRALA_ISLAND", "dc_sc_in", "dc_sc_beauty", "dc_sc_throw", "dc_sc_tiles", "dc_sc_fishy", "dc_sc_caught", "dc_sc_crew",
         "dc_sc_show", "dc_sc_king", "dc_sc_prize", "dc_sc_oshawott", "dc_tide_low", "dc_sp_giant1", "dc_sp_giant2", "dc_sp_caught", "dc_sp_crew", "dc_sp_joy",
         "dc_sp_zoroark", "dc_sp_tidy1", "dc_sp_tidy2", "dc_sp_tidy3", "dc_sp_done", "visited_TOROM_ISLAND", "dc_to_oak", "dc_to_plant", "dc_to_cable1", "dc_to_cable2",
         "dc_to_cable3", "dc_to_caught", "dc_to_crew", "dc_to_done", "visited_DECOLORE_PIRATE_ISLES",
         "dc_pi_in", "dc_pi_clue1", "dc_pi_clue2", "dc_pi_clue3", "dc_pi_cave", "dc_pi_met", "dc_pi_gang", "dc_pi_offer", "dc_pi_storm", "dc_pi_back1",
         "dc_pi_back2", "dc_pi_back3", "dc_pi_done", "visited_WAYFARER_ISLAND",
         "dc_wa_in", "dc_wa_berry1", "dc_wa_berry2", "dc_wa_berry3", "dc_wa_friend", "dc_wa_swing", "dc_wa_ursa_met", "dc_wa_ursa", "dc_wa_caught", "dc_wa_crew",
         "dc_wa_gone", "dc_wa_done", "visited_CAPACIA_ISLAND", "visited_CAPACIA_HEIGHTS", "visited_CAPACIA_PORT",
         "dc_ca_in", "dc_ca_dun1", "dc_ca_dun2", "dc_ca_dun3", "dc_ca_iris", "dc_ca_fruit", "dc_ca_sorry", "dc_ca_gemma", "dc_ca_stone", "dc_ca_wake", "dc_ca_met",
         "dc_ca_malva", "dc_ca_wish", "dc_ca_port", "dc_ca_ship", "dc_ca_part", "dc_ca_fly", "dc_ca_done")
exec(open("dev/checks/decolore_story_lib.py", encoding="utf-8").read())
F = "HARVEST_ISLAND"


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


from src.minigames.pokemon_sumo import PokemonSumo


def bout(level, seed, well=True):
    """A bout by its own rules: well = push when it's open, step aside as it comes; else push without looking."""
    m = PokemonSumo(g, lambda w: None, rival={"id": 614, "name": "Beartic", "level": level}, partner=500, seed=seed)
    m._play()
    for _ in range(12000):
        if m.phase != "PLAY":
            break
        if not well or m.state == "open":
            m.push()
        elif m.state == "charge" and m.clock < 12:
            m.sidestep()
        m.update()
    m.draw()
    return m


def ring(flag, mon, label):
    """Climb into the ring, and win the bout."""
    journal("decolore_m24", label)
    who = {"dc_ha_round1": "Round Golem", "dc_ha_round2": "Morgan ", "dc_ha_round3": "Rodney "}[flag]
    nearest(F, who, flag)
    st = until(("PokemonSumo",), 400)
    check(type(st).__name__ == "PokemonSumo" and st.rival["id"] == mon, "%s: into the ring" % label)
    if type(st).__name__ == "PokemonSumo":
        st._play()
        for _ in range(12000):
            if st.phase != "PLAY":
                break
            if st.state == "open":
                st.push()
            elif st.state == "charge" and st.clock < 12:
                st.sidestep()
            st.update()
        check(st.phase == "WON", "and out of it: %s after %d seconds" % (st.phase, st.seconds()))
        st.on_done(st.phase == "WON")
        settle(250)
    check(flags.get(flag), "bout won (%s)" % flag)


print("1) the shy photographer")
journal("decolore_m23", "Porter, to Harvest Island")
flags["visited_" + F] = True
journal("decolore_m23", "Alexa, in the township")
speak(F, "Alexa")
check(flags.get("dc_ha_in") and "Helioptile" in heard(), "Alexa: a camera with legs")
journal("decolore_m23", "The wheat field by the farm")
nearest(F, "Rustling wheat ", "dc_ha_camera", 0)
check(not flags.get("dc_ha_camera"), "grabbing the camera: it runs")
nearest(F, "Rustling wheat ", "dc_ha_camera", 1)
check(flags.get("dc_ha_camera"), "out of its light: it comes")
journal("decolore_m23", "Alexa, waiting for her camera")
speak(F, "Alexa")
check(flags.get("dc_ha_back") and "NO crew" in heard(), "Alexa: there's no such crew out here")

print("2) the last Harvest Berry")
journal("decolore_m24", "Rodney, on the festival green")
speak(F, "Rodney")
check(flags.get("dc_ha_pie"), "two pies are missing")
journal("decolore_m24", "A trail of crumbs")
speak(F, "Crumbs")
check(flags.get("dc_ha_pie2") and "Munch" in heard(), "a Munchlax with a pie dish on its head")
journal("decolore_m24", "The Elder, by the Harvest Tree")
speak(F, "Elder")
check(flags.get("dc_ha_tree") and "gave them half each" in heard(), "the Elder's story, to the end")
ring("dc_ha_round1", 76, "The sumo ring: a very round Golem")
check("zip" in heard() or "Click!" in heard(), "it wasn't a Golem")
ring("dc_ha_round2", 614, "The sumo ring: Morgan")
ring("dc_ha_round3", 623, "The sumo ring: Rodney")
journal("decolore_m24", "The Harvest Tree")
nearest(F, "Harvest Tree ", "dc_ha_split", 1)
check(not flags.get("dc_ha_split"), "not all for yourself")
nearest(F, "Harvest Tree ", "dc_ha_split", 0)
check(flags.get("dc_ha_split") and "For ME?" in heard(), "half for Rodney")
journal("decolore_m24", "The Elder, by the Harvest Tree")
had = story.inventory.get("FOCUS_BAND", 0)
speak(F, "Elder")
settle(120)
check(flags.get("dc_ha_done") and story.inventory.get("FOCUS_BAND", 0) == had + 1, "the champion's Focus Band")
check(not any(m["id"].startswith("decolore_m") and m["type"] == "MAIN" for m in story.get_active_missions()), "the Journal: Harvest Island done")
speak(F, "Alexa ")
check(flags.get("dc_ha_frond") and "Lumiose City" in heard(), "Alexa: a label in a costume")
for who, flag, team in (("Rodney  ", "decolore_rodney", [623, 248, 306]), ("Morgan  ", "decolore_morgan", [614, 289, 473])):
    nearest(F, who, flag)
    fight(team, flag, "%s, with moves this time" % who.strip())
    settle(200)

print("3) the sumo's own rules")
got = [bout(lv, sd).phase for lv in (1, 2, 3) for sd in range(3)]
check(got == ["WON"] * 9, "played well, every bout is won")
lost = [bout(lv, sd, False).phase for lv in (1, 3) for sd in range(3)]
check(lost.count("LOST") >= 5, "pushing without looking loses: %s" % lost)
check(bout(0, 1).seconds() < 6, "and the round Golem falls over at once")

print("4) by the Coast Guard's boat")
speak(F, "Coast Guard boat")
st = until(("PickListState",), 300)
check(type(st).__name__ == "PickListState" and len(st.choices) == 7, "a ride to the other seven islands")
words = json.dumps(TM[F]) + json.dumps(D["JOURNAL_MISSIONS"])
check("flare" not in words.lower(), "who the crew really are is never said")
print("##### %d failures" % len(fails))
