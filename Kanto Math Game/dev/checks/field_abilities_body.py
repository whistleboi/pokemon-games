# Field abilities, all of them (12-13, Jordan: "all field abilities", every region): src/pokemon/field_abilities.py and its
# hooks - encounter rate, type pullers, Synchronize, Cute Charm, Hustle, Intimidate, Compound Eyes, Pickup, Honey Gather, Ball Fetch, fishing rolls
# with Suction Cups / Sticky Hold.
#   bash dev/checks/run.sh field_abilities
exec(open("dev/checks/dungeon_lib.py", encoding="utf-8").read())
import random
from types import SimpleNamespace
from src.pokemon import field_abilities as fa, natures, wild_items, variants
from src.world import levels


def lead_with(ab, pid=25, level=30):
    p = mk(pid); p.level = level; p.ability_override = ab
    story.player_team = [p, mk(1)]
    return p


print("1) the lead: first in the party that isn't an Egg")
egg = mk(25); egg.is_egg = True
first = mk(4)
story.player_team = [egg, first]
check(fa.lead(g) is first, "an Egg is skipped")
first.current_hp = 0
check(fa.lead(g) is first, "a fainted one still leads, as in the games")

print("2) encounter rate")
for ab, want in (("STENCH", 0.5), ("WHITESMOKE", 0.5), ("QUICKFEET", 0.5), ("INFILTRATOR", 0.5),
                 ("ARENATRAP", 2.0), ("ILLUMINATE", 2.0), ("NOGUARD", 2.0), ("OVERGROW", 1.0)):
    lead_with(ab)
    check(fa.rate_mult(g) == want, f"{ab}: x{want}")
from src.world import seasons
_aw = seasons.area_weather
seasons.area_weather = lambda game, key, date=None: "SAND"
lead_with("SANDVEIL")
check(fa.rate_mult(g, "X") == 0.5, "Sand Veil in a sandstorm: x0.5")
lead_with("SNOWCLOAK")
check(fa.rate_mult(g, "X") == 1.0, "Snow Cloak out of snow: x1")
seasons.area_weather = _aw
from src.states.overworld import walk_town as _wt
lead_with("STENCH")
check(_wt._pp_enc(SimpleNamespace(game=g, area_key=story.current_area_key)) == 0.5, "hooked: walked maps' grass and water")
check("_fab.rate_mult(self.game, self.area_key)" in open("src/states/overworld/dungeon.py", encoding="utf-8").read(),
      "hooked: walked routes and caves")

print("3) type pullers: half the time that type, when the place has one")
pool = {"25": 10, "16": 90}
lead_with("STATIC")
got = [fa.steer(g, pool, random.Random(i)) for i in range(200)]
only = sum(1 for p in got if p == {"25": 10})
check(70 <= only <= 130, f"Static: Electric only about half the time ({only} of 200)")
lead_with("MAGNETPULL")
check(fa.steer(g, pool, random.Random(1)) is pool, "Magnet Pull and no Steel here: the pool as it is")
lead_with("OVERGROW")
_w1, _w2 = mk(16), mk(16)
random.seed(9); want = random.random(); random.seed(9)
fa.steer(g, pool); fa.wild_traits(g, _w1); fa.top_level(g); fa.scared_off(g, _w2); fa.after_battle(g)
check(random.random() == want, "no ability at work: nothing drawn from random")

print("4) Synchronize and Cute Charm")
me = lead_with("SYNCHRONIZE"); natures.set_nature(me, "MODEST")
same = 0
for i in range(200):
    w = mk(16); natures.set_nature(w, "HARDY")
    fa.wild_traits(g, w, random.Random(i))
    same += natures.of(w) == "MODEST"
check(70 <= same <= 130, f"Synchronize: the lead's nature about half the time ({same} of 200)")
me = lead_with("CUTECHARM"); me.gender = "M"
other = 0
for i in range(300):
    w = mk(16); w.gender = "M"
    fa.wild_traits(g, w, random.Random(i))
    other += w.gender == "F"
check(160 <= other <= 240, f"Cute Charm: the other gender about 2 in 3 ({other} of 300)")
w = mk(128); w.gender = "M"   # (Tauros: only male)
fa.wild_traits(g, w, random.Random(0))
check(w.gender == "M", "never a gender the species hasn't")
check("field_abilities.wild_traits(game, mon, rng)" in open("src/pokemon/variants.py", encoding="utf-8").read(),
      "hooked: every new wild Pokemon")

print("5) Hustle / Pressure / Vital Spirit: the top of its levels")
area = story.current_area_key
def avg(ab, n=120):
    lead_with(ab); random.seed(3)
    tot = 0
    for _ in range(n):
        w = mk(16); levels.set_wild(g, w, area, kind="land"); tot += w.level
    return tot / n
plain, hustle = avg("OVERGROW"), avg("HUSTLE")
check(hustle >= plain, f"higher on average ({plain:.1f} -> {hustle:.1f})")

print("6) Intimidate / Keen Eye: weak ones run off half the time")
lead_with("INTIMIDATE", level=40)
low = mk(16); low.level = 30
gone = sum(fa.scared_off(g, low, random.Random(i)) for i in range(200))
check(70 <= gone <= 130, f"5+ levels under: about half ({gone} of 200)")
near = mk(16); near.level = 37
check(not any(fa.scared_off(g, near, random.Random(i)) for i in range(50)), "closer in level: never")
src = open("src/states/overworld/walk_town.py", encoding="utf-8").read()
check(src.count("_fab.scared_off(self.game, mon)") == 2, "hooked: walked maps' grass and water")
check("_fab.scared_off(self.game, mon, rng)" in open("src/states/overworld/dungeon.py", encoding="utf-8").read(),
      "hooked: fewer weak ones about on walked routes and caves")

print("7) Compound Eyes / Super Luck: wild items more often")
_t = wild_items.table
wild_items.table = lambda game, mon: {"common": "ORAN_BERRY", "uncommon": "SITRUS_BERRY", "rare": "LUM_BERRY"}
def held(boost):
    out = {}
    for i in range(400):
        w = mk(16); w.ivs = {"HP": i % 32, "ATTACK": i // 32}
        it = wild_items.roll(g, w, boost=boost)
        out[it] = out.get(it, 0) + 1
    return out
a, b = held(False), held(True)
check(b.get("SITRUS_BERRY", 0) > a.get("SITRUS_BERRY", 0) and sum(v for k, v in b.items() if k) > sum(v for k, v in a.items() if k),
      f"more held, uncommon much more ({a} -> {b})")
lead_with("COMPOUNDEYES")
check(fa.item_boost(g), "the lead's Compound Eyes")
wild_items.table = _t

print("8) Pickup and Honey Gather")
check(fa.pickup_item(5, random.Random(0)) in fa.COMMON[:9] + fa.RARE[:2], "a level-5 find from the first band")
finds = {fa.pickup_item(95, random.Random(i)) for i in range(300)}
check("MAX_ELIXIR" in finds and "POTION" not in finds, "a level-95 find from the top band")
check(fa.honey_chance(5) == 0.05 and abs(fa.honey_chance(95) - 0.5) < 1e-9, "Honey Gather: 5% to 50% by level")
p = lead_with("PICKUP"); p.held_item = None
class _Always(random.Random):
    def random(self):
        return 0.0
fa.after_battle(g, _Always(1))
check(p.held_item in fa.COMMON + fa.RARE, f"Pickup: it's holding what it found ({p.held_item})")
keep = p.held_item
fa.after_battle(g, _Always(1))
check(p.held_item == keep, "holding something: nothing more")
h = lead_with("HONEYGATHER"); h.held_item = None
fa.after_battle(g, _Always(1))
check(h.held_item == "HONEY", "Honey Gather: Honey")
check("after_battle(self.game)" in open("src/states/battle.py", encoding="utf-8").read(), "hooked: every battle's end")

print("9) Ball Fetch: the first ball that doesn't hold comes back")
from src.pokemon import catching
dog = mk(835); dog.ability_override = "BALLFETCH"; dog.held_item = None
story.balls_left = 3
bt = SimpleNamespace(game=g, player_pokemon=dog, _thrown_ball=catching.POKE)
line = fa.ball_fetch(bt)
check(line and story.balls_left == 4, f"a Poke Ball back ({line!r})")
check(fa.ball_fetch(bt) is None and story.balls_left == 4, "once a battle")
story.inventory["GREAT_BALL"] = 0
bt2 = SimpleNamespace(game=g, player_pokemon=dog, _thrown_ball="GREAT_BALL")
fa.ball_fetch(bt2)
check(story.inventory.get("GREAT_BALL") == 1, "a Great Ball back to the Bag")
dog.held_item = "ORAN_BERRY"
check(fa.ball_fetch(SimpleNamespace(game=g, player_pokemon=dog, _thrown_ball=catching.POKE)) is None, "holding something: no")
check("ball_fetch(self)" in open("src/states/battle.py", encoding="utf-8").read(), "hooked: a ball that breaks free")

print("10) fishing: a cast can come up empty; Suction Cups / Sticky Hold hook more")
story.inventory.pop("SUPER_ROD", None); story.inventory.pop("GOOD_ROD", None)
check(getattr(g, "always_bite", False) and fa.bites(g, "OLD_ROD", random.Random(0)), "the other checks: every cast bites")
g.always_bite = False
lead_with("OVERGROW")
check(fa.bite_chance(g) == 0.25, "Old Rod: 25 in 100")
check(fa.bite_chance(g, "GOOD_ROD") == 0.5 and fa.bite_chance(g, "SUPER_ROD") == 0.75, "Good 50, Super 75")
n = sum(fa.bites(g, "GOOD_ROD", random.Random(i)) for i in range(400))
check(160 <= n <= 240, f"Good Rod: about half bite ({n} of 400)")
lead_with("SUCTIONCUPS")
check(fa.bite_chance(g) == 0.5 and fa.bite_chance(g, "SUPER_ROD") == 1.0, "Suction Cups: doubled, at most every cast")
lead_with("STICKYHOLD")
check(fa.bite_chance(g, "GOOD_ROD") == 1.0, "Sticky Hold too")
check("_fab.bites(self.game)" in open("src/states/overworld/route_actions.py", encoding="utf-8").read(),
      "hooked: every cast (routes, walked maps, swarms)")
g.always_bite = True

print(f"##### {fails} failures")
