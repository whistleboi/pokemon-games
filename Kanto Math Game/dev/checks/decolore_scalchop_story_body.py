# The Decolore Islands, D3 (12-20): Scalchop Island's festival, played in order - signing up, the beauty show's questions, the
# target throw, the tile break, the masked contestant's buzzing scalchops, the TV crew on the coast, the Aqua Jet show, Cadbury on
# the pontoons, the Golden Scalchop and the borrowed Oshawott - with the Journal pointing at each step; and the three played
# events themselves, won and lost by their own rules.   The maps: decolore_scalchop.
#   bash dev/checks/run.sh decolore_scalchop_story
AREA, FLAGS = "SCALCHOP_ISLAND", ()
exec(open("dev/checks/decolore_story_lib.py", encoding="utf-8").read())


def pick(value):
    cur = until(("PickListState",), 400)
    check(type(cur).__name__ == "PickListState", "asked: %s" % getattr(cur, "title", type(cur).__name__))
    if type(cur).__name__ == "PickListState":
        cur.pick(value)
        settle(40)


def event(text, game, flag):
    """A festival event: talk, play it, and lose it first: nothing is won by leaving."""
    for won in (False, True):
        speak("SCALCHOP_ISLAND", text)
        cur = until((game,), 600)
        check(type(cur).__name__ == game, "%s: %s" % (text, type(cur).__name__))
        if type(cur).__name__ != game:
            return
        cur.draw()
        cur.on_done(won)
        settle(80)
        check(bool(flags.get(flag)) == won, "%s: %s" % (cur.title, "won" if won else "left, so not won"))


print("1) signing up, and the beauty show")
journal("decolore_m5", "Porter, to Scalchop Island")
flags["visited_SCALCHOP_ISLAND"] = True
speak("SCALCHOP_ISLAND", "Judge Joy")
check("Freddy first" in heard(), "no event before you sign up")
journal("decolore_m5", "Freddy the Scoop")
speak("SCALCHOP_ISLAND", "Freddy the Scoop")
check(flags.get("dc_sc_in") and "lends one" in heard(), "signed up, with an Oshawott to borrow")
journal("decolore_m5", "The beauty show")
speak("SCALCHOP_ISLAND", "Judge Joy")
for v in (0, 0, 2):
    pick(v)
check(not flags.get("dc_sc_beauty"), "scrubbed with a rock: try again")
speak("SCALCHOP_ISLAND", "Judge Joy")
for v in (1, 0, 2):
    pick(v)
settle(60)
check(flags.get("dc_sc_beauty"), "polished, cheered on, held up to the sun: full marks")

print("2) the target throw and the tile break")
journal("decolore_m5", "The target throw")
event("Don George", "ScalchopThrow", "dc_sc_throw")
journal("decolore_m5", "The tile break")
event("Tile stacker", "ScalchopBreak", "dc_sc_tiles")

print("3) the masked contestant")
st = town("SCALCHOP_ISLAND", (42, 29))
check(not flags.get("dc_sc_fishy"), "outside the plaza: nothing yet")
go(0, -1, 1)
settle(500)
check(flags.get("dc_sc_fishy") and "buzz" in heard(), "scalchops that fly by themselves")
journal("decolore_m6", "The lookout rock")
speak("SCALCHOP_ISLAND", "Bandleader")
check("can't play now" in heard() and not flags.get("dc_sc_show"), "the festival waits")
st = walked("SCALCHOP_COAST", (42, 42))
go(0, -1, 1)
fight([689, 678, 680], "dc_sc_crew", "the crew by the lookout rock")

print("4) the Aqua Jet show, and Cadbury")
journal("decolore_m7", "The Aqua Jet show")
event("Bandleader", "AquaJetShow", "dc_sc_show")
journal("decolore_m7", "Cadbury, out on the pontoons")
speak("SCALCHOP_ISLAND", "Cadbury ")
fight([184, 419, 502], "dc_sc_king", "Cadbury and Caesar")
journal("decolore_m7", "Freddy the Scoop")
speak("SCALCHOP_ISLAND", "Freddy the Scoop")
check(flags.get("dc_sc_prize") and story.inventory.get("GOLDEN_SCALCHOP") == 1, "the Golden Scalchop")
had = [p.id for p in list(story.player_team) + list(getattr(story, "pc_storage", []) or []) if p]
speak("SCALCHOP_ISLAND", "Osharina")
now = json.dumps([p.id for p in story.player_team if p]) + heard()
check(flags.get("dc_sc_oshawott") and ("501" in now or "OSHAWOTT" in now.upper()), "the borrowed Oshawott stays with you")
journal("decolore_m8", "Porter, to Grand Spectrala Island")

print("5) the played events, by their own rules")
from src.minigames import scalchop as sg


def play(cls, move, n=9000):
    m = cls(g, lambda won: None, level=2, partner=501, team=[501, 502], seed=4)
    m._play()
    for _ in range(n):
        if m.phase != "PLAY":
            break
        move(m)
        m.update()
    m.draw()
    return m


def throw(m):
    if m.targets and m.targets[0][2] < 40:
        m.on_tap((m.targets[0][0], m.targets[0][1]))


def strike(m):
    if abs(m.at() - m.mid) < m.half * .6:
        m.on_tap((0, 0))


def beat(m):
    for n in list(m.notes):
        if abs(n[1] - m.line_y) < 20:
            m._hit(n[0])


idle = lambda m: None
for cls, how in ((sg.ScalchopThrow, throw), (sg.ScalchopBreak, strike), (sg.AquaJetShow, beat)):
    a = play(cls, how)
    b = play(cls, idle if cls is not sg.ScalchopBreak else (lambda m: m.on_tap((0, 0)) if abs(m.at() - m.mid) > m.half else None))
    check(a.phase == "WON" and b.phase == "LOST", "%s: won by playing well in %d seconds, lost by playing badly" % (a.title, a.seconds()))
    check(cls.key not in __import__("src.minigames", fromlist=["GAMES"]).GAMES, "%s: only at the festival" % a.title)
words = json.dumps([TM[a] for a in ("SCALCHOP_ISLAND", "SCALCHOP_COAST")])
check("flare" not in words.lower().replace("flareon", ""), "who the crew really are is never said")
print("##### %d failures" % len(fails))
