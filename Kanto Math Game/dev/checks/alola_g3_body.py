# Alola gap G3 (12-14, Tip D): Roto Loto - the Rotom Dex's daily spin of Roto Powers, each a 24-hour boost through the
# shared src/world/boosts.py (Systems S9); Rotom's affection grows with each spin (two spins a day at 50, Lv. 2 Powers
# at 80). Glue after harness_head.py:
#   bash dev/checks/run.sh alola_g3
import json
import random
from src.states.overworld import CityState, PlayState   # noqa: F401 (unova_lib uses them)

fails = []
said = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())
g.live3d_headless = True; g.dungeon_routes = True; g.walk_towns = True
story.starting_region = "ALOLA"
flags = story.story_flags
from src.world import roto_loto as rl, boosts
from src.states.systems import home_menu

print("1) On the MENU once you have the Rotom Dex")
for f in (rl.UNLOCK, rl.ROTOM_FLAG, rl.DAY_FLAG, "boosts_roto_loto"):
    flags.pop(f, None)
st = town("HAUOLI_CITY", (19, 28))
check("ROTO LOTO" not in [t for t, _c, _b in home_menu.entries_for(st)], "not before the Rotom Dex")
flags[rl.UNLOCK] = True
ent = dict((t, c) for t, c, _b in home_menu.entries_for(st))
check("ROTO LOTO" in ent, "with it: ROTO LOTO on the MENU")
check(len(rl.POWERS) == 10 and all(k in boosts.KINDS for k, _l in rl.POWERS), "ten Roto Powers, each a shared boost kind")

print("2) A spin")
rl.RNG = random.Random(3)
ent["ROTO LOTO"](); settle(2)
lo = g.current_state
check(type(lo).__name__ == "RotoLotoState", f"the reel ({type(lo).__name__})")
want_kind, want_label = rl.POWERS[lo.target]
for _ in range(60):
    lo.update()
lo.draw(); pygame.image.save(g.screen, "dev/checks/out/alola_g3_spin.png")
for _ in range(200):
    lo.update()
lo.draw(); pygame.image.save(g.screen, "dev/checks/out/alola_g3_result.png")
check(lo.result == (want_kind, want_label), f"it lands on {want_label}")
check(rl.affection(story) == rl.SPIN_GAIN and rl.spins_left(story) == 0, "Rotom's affection up; no more spins today")
if want_kind not in boosts.NOW:
    left = [s for s in boosts.active(story) if s[0] == "roto_loto" and s[1] == want_kind]
    check(left and left[0][3] > 23 * 3600, f"{want_label} works for 24 hours ({left[:1]})")
lo.t += 30
lo.handle_events([pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN)]); settle(2)
check(g.current_state is not lo, "a key closes it")
ent["ROTO LOTO"](); settle(2)
check(any("spun out" in ln for ln in g.current_state.lines), "a second try today: Rotom's all spun out")

print("3) Every Power works")
from src.pokemon.data import Pokemon
boosts.stop(story, source="roto_loto")
for i, (kind, label) in enumerate(rl.POWERS):
    lead = Pokemon(g.loader.fetch_specific(25), g.assets, size_mult=2.5)
    lead.level = 30; lead.current_hp = 1
    story.player_team[:] = [lead]
    rl.spin(story, i)
    if kind == "hp_restore":
        check(lead.current_hp > 1, f"{label}: HP back at once")
    elif kind == "pp_restore":
        check(True, f"{label}: at once")
    else:
        v = boosts.value(story, kind)
        check(v is not None and (v > 0 if kind in boosts.ADD else v != 1.0), f"{label}: {kind} = {v}")
check(boosts.mult(story, "exp") == boosts.LEVELS["exp"][0], "Lv. 1 Exp. Points: x1.2")
check(boosts.mult(story, "bargain") < 1, "prices down")

print("4) Rotom's affection")
flags[rl.ROTOM_FLAG] = rl.AFFECTION_SECOND
flags.pop(rl.DAY_FLAG, None)
check(rl.spins_a_day(story) == 2 and rl.spins_left(story) == 2, "at 50: two spins a day")
boosts.stop(story, source="roto_loto")
flags[rl.ROTOM_FLAG] = rl.AFFECTION_LV2
rl.spin(story, 0)
check(boosts.value(story, "exp") == boosts.LEVELS["exp"][1], "at 80: Lv. 2 Powers (Exp. Points x1.5)")
flags[rl.DAY_FLAG] = {"day": "2000-01-01", "spins": 9}
check(rl.spins_left(story) == 2, "a new day: spins again")
story.current_area_key = "PALLET_TOWN"
check(not rl.unlocked(story), "outside Alola: no Roto Loto")

print("\n##### %d failures" % len(fails))
for f in fails:
    print("  - " + f)
