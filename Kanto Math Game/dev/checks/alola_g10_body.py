# Alola gap G10 (12-14, Tip F): Poke Pelago - Isle Abeens' beanstalk, Mohn's Raft Hut, Isle Aplenny's Berries, Isle Avue's
# hot springs (src/world/pelago.py), the island view (src/states/pelago.py), Mohn on Route 7 and at Aether Paradise.
# The clock is pelago.NOW, moved by hand. Glue after harness_head.py:
#   bash dev/checks/run.sh alola_g10
import json
import os
import random

fails = []
SHOTS = os.path.join(S, "alola_g10")
os.makedirs(SHOTS, exist_ok=True)


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


def tap(st, pos):
    st.handle_events([pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(int(pos[0]), int(pos[1])))])


def shot(name):
    g.current_state.draw()
    pygame.image.save(g.screen, os.path.join(SHOTS, name))


from src.world import pelago as pl
from src.states.pelago import PelagoState
story.starting_region = "ALOLA"
story.enter_region("ALOLA")
story.current_area_key = "ALOLA_ROUTE_7"
CLOCK = [1_800_000_000.0]
pl.NOW = lambda: CLOCK[0]
pl.RNG = random.Random(4)
HOUR = 3600
TM = json.load(open("assets/data/town_maps.json", encoding="utf-8"))


def ev_of(m, name):
    out = []

    def w(x):
        if isinstance(x, dict):
            if x.get("text") == name and isinstance(x.get("event"), dict):
                out.append(x)
            [w(v) for v in x.values()]
        elif isinstance(x, list):
            [w(v) for v in x]
    w(m)
    return out


print("1) Mohn on Route 7 opens Poke Pelago")
m7 = [o for o in ev_of(TM["ALOLA_ROUTE_7"], "Mohn") if o["event"].get("world")]
check(len(m7) == 1 and m7[0]["condition"] == ["al_kiawe_trial", "not:al_pelago_open"] and m7[0]["event"].get("world") == "pelago",
      "after Kiawe's trial, Mohn on Route 7 (USUM)")
check(not pl.unlocked(story), "closed till then")
said = []


class _St:
    game = g


pl.event(_St(), m7[0]["event"], m7[0]["event"]["lines"], lambda l: said.extend(l))
check(pl.unlocked(story) and pl.beans(story) == 10 and any("MENU" in l for l in said), f"open, with 10 Plain Beans ({pl.beans(story)})")
from src.states.systems import home_menu
_src = open("src/states/systems/home_menu.py", encoding="utf-8").read()
check('("PELAGO", pelago' in _src and "pelago\", fromlist=[\"unlocked\"]).unlocked" in _src, "the MENU's PELAGO, shown once it's open")

print("2) Isle Abeens: the beanstalk")
st = PelagoState(g, g.current_state)
g.change_state(st)
ground0 = len(pl.state(story)["ground"])
check(ground0 >= 1, f"beans dropped while you were away ({ground0})")
tap(st, st.stalk_rect().center)
check(len(pl.state(story)["ground"]) > ground0, "tap the beanstalk: more fall")
shot("01_abeens.png")
b0 = sum(pl.beans(story, k) for k in pl.KINDS)
tap(st, st.bean_spots()[0])
check(sum(pl.beans(story, k) for k in pl.KINDS) == b0 + 1, "tap a bean: picked up")
pl.state(story)["stalk"] = 0
pl.state(story)["ground"] = []
check(pl.shake(story) == 0, "an empty stalk drops nothing")
CLOCK[0] += pl.STALK_REFILL_HOURS * HOUR
check(pl.shake(story, 3) == 3, "three hours on: it has beans again")

print("3) Mohn's Raft Hut")
story.pc_pokemon[:] = [None] * len(story.pc_pokemon)
ok, lines = pl.develop(story, "aplenny")
check(not ok and "Boxes" in lines[0], f"too few Pokemon in the Boxes: {lines[0]}")
for i in range(90):
    story.pc_pokemon[i] = mk(19 + (i % 5) * 2)
pl.state(story)["beans"]["plain"] = 5
ok, lines = pl.develop(story, "aplenny")
check(not ok and "Plain Beans" in lines[0], "too few beans")
pl.state(story)["beans"]["plain"] = 200
ok, lines = pl.develop(story, "aplenny")
check(ok and pl.phase(story, "aplenny") == 1 and pl.beans(story) == 185, f"Aplenny built: phase 1, 15 beans fed ({pl.beans(story)})")
ok, line = pl.bottle(story)
ok2, line2 = pl.bottle(story)
check(ok and not ok2 and pl.beans(story) == 192, "a Bean Bottle once a day: 7 Plain Beans")
CLOCK[0] += 24 * HOUR
check(pl.bottle(story)[0], "the next day, another")
pl.state(story)["beans"]["rainbow"] = 1
check(pl.swap(story, "rainbow")[0] and pl.beans(story) == 206, "a Rainbow Bean for 7 Plain")
pl.state(story)["beans"]["plain"] = 300
pl.state(story)["beans"]["patterned"] = 2
check(not pl.swap(story, "patterned")[0], "not past 300 Plain")

print("4) Isle Aplenny: Berries")
story.inventory["ORAN_BERRY"] = 2
check(len(pl.plots(story)) == 6, "phase 1: six plots")
check(pl.plant(story, 0, "ORAN_BERRY") and story.inventory["ORAN_BERRY"] == 1, "an Oran Berry planted")
hours, least = pl._berry_info("ORAN_BERRY")
CLOCK[0] += hours * HOUR / 2
check(0.45 < pl.growth(story, 0) < 0.55 and pl.harvest(story, 0) is None, "half grown: not yet")
ok, line = pl.fill_crate(story, "aplenny", "plain", 30)
CLOCK[0] += hours * HOUR / 4 + 60
check(pl.growth(story, 0) >= 1.0, "a crate of beans: the clock runs twice as fast")
got = pl.harvest(story, 0)
check(got == ("ORAN_BERRY", least) and story.inventory["ORAN_BERRY"] == 1 + least, f"picked: {got}")
pl.state(story)["beans"]["plain"] = 300
pl.develop(story, "aplenny")
pl.plant(story, 7, "ORAN_BERRY")
CLOCK[0] += hours * HOUR + 60
check(len(pl.plots(story)) == 12 and pl.harvest(story, 7) == ("ORAN_BERRY", least * 2), "phase 2: twelve plots, twice the Berries")
st = PelagoState(g, g.current_state)
g.change_state(st)
st.turn(1)
story.inventory["PECHA_BERRY"] = 1
pl.plant(story, 1, "PECHA_BERRY")
pl.plant(story, 2, "ORAN_BERRY") if story.inventory.get("ORAN_BERRY") else None
CLOCK[0] += 30 * HOUR
shot("02_aplenny.png")
tap(st, st.plot_spots()[1])
check(story.inventory.get("PECHA_BERRY", 0) >= 2, f"tap a ripe plant: picked ({story.inventory.get('PECHA_BERRY')})")

print("5) Isle Avue: the hot springs")
pl.state(story)["beans"]["plain"] = 999
for _ in range(3):
    pl.develop(story, "avue")
check(pl.phase(story, "avue") == 3 and len(pl.baths(story)) == 3, "built to phase 3: three baths")
mon = story.pc_pokemon[3]
mon.friendship = 100
check(pl.add_to_bath(story, 0, 3) and not pl.add_to_bath(story, 1, 3), "into a bath (and only one)")
CLOCK[0] += 3 * HOUR + 60
pl.settle(story)
check(mon.friendship == 115, f"phase 3: +5 an hour ({mon.friendship})")
CLOCK[0] += 23 * HOUR
pl.settle(story)
f1 = mon.friendship
check(pl.overheated(story, 0) and f1 < 115 + 5 * 23, f"left a day: overheated, losing friendship ({f1})")
check(pl.cool(story, 0) and not pl.overheated(story, 0), "the sign tapped: cooled down")
from src.pokemon import breeding
egg = mk(25)
breeding.make_unhatched(g, egg, steps=breeding.HATCH_TRAVELS - 2)
story.pc_pokemon[80] = egg
pl.add_to_bath(story, 1, 80)
CLOCK[0] += 2 * HOUR + 60
pl.settle(story)
check(pl.egg_ready(egg) and "ready to hatch" in pl.mood(egg), "an Egg warmed till it's ready")
st = PelagoState(g, g.current_state)
g.change_state(st)
st.turn(-1)
shot("03_avue.png")
spot = st.bath_spots(1, 1)[0]
tap(st, spot)
check(type(g.current_state).__name__ == "EvolutionState" and g.current_state.context == "pc", "tap it: it hatches")
pl.remove_from_bath(story, 0, 3)
check(3 not in pl.bathing(story), "taken out again")

print("6) Every island built: ten Rainbow Beans")
pl.state(story)["beans"]["plain"] = 999
pl.develop(story, "abeens"); pl.develop(story, "abeens")
r0 = pl.beans(story, "rainbow")
while pl.can_develop(story, "aplenny"):
    pl.develop(story, "aplenny")
check(pl.beans(story, "rainbow") == r0 + 10 and pl.state(story).get("all_done"), "Mohn's reward")

st = PelagoState(g, g.current_state)
g.change_state(st)
shot("04_abeens_phase3.png")

print("7) Mohn at Aether Paradise")
ma = [o for o in ev_of(TM["AETHER_PARADISE"], "Mohn") if o["event"].get("flag") == "al_mohn_aether"]
check(len(ma) == 1 and ma[0]["condition"] == ["al_title_won_1", "not:al_mohn_aether"] and any("Lusamine" in l for l in ma[0]["event"]["lines"]),
      "after you beat Gladion in a title defense, Mohn meets Lusamine")

print("\n##### %d failures" % len(fails))
for f in fails:
    print("  - " + f)
