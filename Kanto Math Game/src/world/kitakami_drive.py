"""Kitakami's "We Love Loyalty Plaza" drive (F12 12-14, as in Scarlet - Bulbapedia's Caretaker page; the words our own).

Once Ogerpon is caught, the caretaker at Kitakami Hall collects money to rebuild the Loyal Three Monument. You give
$10,000 or $100,000 at a time and get one Pretty Feather (PRETTY_WING) for every $10,000. At $1,000,000 the monument
is rebuilt at once (flag pd_kt_monument_fixed): Loyalty Plaza's bar shows it whole again
(dev/builders/town_maps/paldea.py, "the Loyal Three Monument"), and the caretaker waits there to show you.

Map event: {"world": "kitakami_drive"}. The total so far is the story flag pd_kt_drive (a number).
"""
GOAL = 1000000
STEPS = (10000, 100000)
TOTAL = "pd_kt_drive"
DONE = "pd_kt_monument_fixed"


def _money(n):
    return "$" + format(int(n), ",")


def event(state, ev, lines, show):
    from src.states.overworld.common import _say_then
    from src.states.systems.pick_list import PickListState
    game = state.game
    story = game.story_manager
    flags = story.story_flags
    if flags.get(DONE):
        return show(["Caretaker: The monument's whole again - go and see it at Loyalty Plaza!"])
    total = int(flags.get(TOTAL) or 0)
    ask = list(lines or [])
    if not flags.get("pd_kt_drive_met"):
        flags["pd_kt_drive_met"] = True
        ask += ["Caretaker: The true story turned out a little different from the one we told... but that monument brought "
                "so many touri- I mean, so much comfort to the village.",
                "Caretaker: So I've started a fundraiser to rebuild it: the \"We Love Loyalty Plaza\" drive!",
                "Caretaker: We're after donations of %s at a time, and our goal is %s." % (_money(STEPS[0]), _money(GOAL))]
    ask.append("Caretaker: So far we've raised %s. Would you like to give?" % _money(total))

    def picked(n):
        if not n:
            return show(["Caretaker: We'll reach %s in due time - and I'll be right here until we do!" % _money(GOAL)])
        if int(getattr(story, "money", 0) or 0) < n:
            return show(["Caretaker: Oh dear - it seems you don't have enough money for that."])
        story.money -= n
        now = min(GOAL, total + n)
        flags[TOTAL] = now
        k = n // STEPS[0]
        story.inventory["PRETTY_WING"] = story.inventory.get("PRETTY_WING", 0) + k
        said = ["%s gave %s to the drive." % (getattr(game, "player_name", "You"), _money(n)),
                "Caretaker: I accept your kind support with gratitude! And here - a little something in return.",
                "%s received %d PRETTY FEATHER%s!" % (getattr(game, "player_name", "You"), k, "S" if k > 1 else "")]
        if now >= GOAL:
            flags[DONE] = True
            said += ["Caretaker: W-we've reached our goal of %s!" % _money(GOAL),
                     "Caretaker: Let me call our contractor at once... *beep* *boop*... They say it's already done!",
                     "Caretaker: Come on over to Loyalty Plaza and see the fruits of your labour!"]
        else:
            said.append("Caretaker: That makes %s so far, out of %s!" % (_money(now), _money(GOAL)))
        show(said)
    rows = [(_money(n), n) for n in STEPS]
    _say_then(state, ask, lambda: game.change_state(PickListState(game, state, "DONATE?", rows, picked)))
