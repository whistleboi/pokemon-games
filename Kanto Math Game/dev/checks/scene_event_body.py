# A person's scene with its own words and then a story event that has words too (src/dungeon/npc.py Scenes): the event
# starts on the next frame, not from inside the closing of the scene's words, so its own words close and the scene ends
# (Sinnoh 11-25: Rowan's TM27 locked you in place; any region's scene could).
#   bash dev/checks/run.sh scene_event
from src.dungeon import npc as _npc

fails = 0


def check(c, m):
    global fails
    print(("   ok  " if c else "   FAIL ") + m)
    fails += 0 if c else 1


class Host:
    """A stand-in map: one message box at a time, as the game's (a new message opened while one closes is lost)."""
    def __init__(self):
        self.box, self.closing, self.lost, self.locked, self.events = None, False, 0, False, []

    def npc_say(self, lines, cb):
        if self.closing:   # (opened inside the closing of the last one: the game drops its callback)
            self.lost += 1
            return
        self.box = (list(lines), cb)

    def close(self):
        if self.box:
            _, cb = self.box
            self.box, self.closing = None, True
            try:
                cb() if cb else None
            finally:
                self.closing = False

    def npc_event(self, key, done):
        self.events.append(key)
        self.npc_say(["You got a TM!"], done)   # (an event with words of its own: a gift)

    def npc_lock(self, on): self.locked = on
    def npc_player(self): return (5, 5)
    def npc_face_player(self, pos): pass
    def npc_passable(self, t, m): return True
    def npc_flag(self, f): pass
    def npc_flagged(self, f): return False
    def npc_shown(self, s): return True
    def npc_open(self, t): return True
    def npc_person(self, who): return self.m


h = Host()
h.m = _npc.Motion((5, 4), {"m": "still"})
scene = {"who": "rowan", "trigger": "talk", "lines": ["Take this."], "then": "event:give_tm27", "after": "stay"}
sc = _npc.Scenes([scene], h)
check(sc.on_talk("rowan"), "talking to him starts his scene")
for _ in range(60):
    if not sc.busy():
        break
    sc.tick()
    h.close()
check(h.events == ["give_tm27"] and h.lost == 0, f"the gift's own words open after his, none lost ({h.events}, lost {h.lost})")
check(not sc.busy() and not h.locked, "the scene ends and you can move again")

# A zone scene that steps you back ("every" + "push": Oak's "don't run off yet!") when someone stands just behind you, so
# the step back can't go: it plays once and gives you back control, not again every frame (Kanto 11-29: Oak's Lab beside
# its Aide, the game never came back to the player). Once you walk out of the zone and back in, it stops you again.
class PushHost(Host):
    def __init__(self, me, blocked):
        super().__init__()
        self.me, self.blocked, self.said = me, blocked, 0

    def npc_player(self): return self.me

    def npc_say(self, lines, cb):
        self.said += 1
        super().npc_say(lines, cb)

    def npc_push(self, dx, dy):
        to = (self.me[0] + dx, self.me[1] + dy)
        if to not in self.blocked:
            self.me = to


def frames(sc, h, n=120):
    for _ in range(n):
        h.m.tick(lambda t: True)   # (the person's own frame: the "!" over them counts down, as on the map)
        sc.check()
        sc.tick()
        h.close()


ph = PushHost((11, 11), {(11, 10)})
ph.m = _npc.Motion((6, 3), {"m": "still"})
run_off = {"who": "oak", "trigger": {"zone": [1, 11, 11, 11]}, "every": True, "lines": ["Hey, don't run off yet!"],
           "push": [0, -1], "after": "stay"}
psc = _npc.Scenes([run_off], ph)
frames(psc, ph)
check(ph.said == 1 and not psc.busy() and not ph.locked,
      f"a step back blocked by someone behind you: the call plays once and you can move again (said {ph.said}x)")
ph.me = (10, 11)
frames(psc, ph)
check(ph.said == 1, "...it waits while you stay in its zone")
ph.me = (10, 10)
frames(psc, ph)
ph.me = (10, 11)
frames(psc, ph)
check(ph.said == 2 and ph.me == (10, 10), f"...out of the zone and back in: it stops you again and the step back goes ({ph.me})")
ph.me = (10, 11)
frames(psc, ph)
check(ph.said == 3, "...and again each time you step back in (it re-arms after a step back that went)")

print(f"##### {fails} failures")
