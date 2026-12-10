# The Teal Mask's own games (Jordan 12-09): Ogerpon as one continuous fight in its four masks (battle.phases, src/states/battle.py;
# src/world/ogerpon_fight.py), and Ogre Oustin' played (src/states/ogre_oustin.py, src/world/ogre_oustin.py, the fields baked by
# dev/builders/build_ogre_oustin_fields.py), with its prizes (the Mochi, the Fairy Feather, the Exp. Charm: src/pokemon/items.py).
#   bash dev/checks/run.sh kitakami_games
import math, random

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


story.enter_region("PALDEA")
story.story_flags["paldea_version"] = "SCARLET"
story.current_area_key = "DREADED_DEN"

print("1) Ogerpon: one battle, four masks")
from src.world import ogerpon_fight as OF
me = mk(6); me.level = 100; me.current_hp = me.get_max_hp()
story.player_team = [me]; story.balls_left = 10
b = OF.build(g, 70, "DREADED_DEN")
b._obey_level = lambda: 200
g.change_state(b)
said = drive(b, 600)
foe = b.opponent_pokemon
check(int(foe.id) == 1017 and foe.level == 70 and len(b.phases) == 4, f"a wild battle with Ogerpon Lv 70, four phases ({foe.id}, {foe.level})")
check(foe.types == ["FIRE"] and foe.held_item == "HEARTHFLAME_MASK" and b.stages(foe)["ATTACK"] == 1,
      f"it opens in the Hearthflame Mask, Tera Fire, Embody Aspect's Attack ({foe.types}, {said[-4:]})")
foe.current_hp = b.opponent_hp = 1
b.chosen_move = "FLAMETHROWER"
b.player_attack()
said = drive(b, 800)
check(b._phase_i == 1 and foe.types == ["WATER"] and foe.held_item == "WELLSPRING_MASK" and b.opponent_hp == foe.get_max_hp(),
      f"knocked out by an attack: straight back in the Wellspring Mask, Tera Water, full HP ({foe.types} {b.opponent_hp})")
check(b.stages(foe)["ATTACK"] == 0 and b.stages(foe)["SPDEF"] == 1 and me.current_hp > 0, "its old boost gone, Sp. Def up; your Pokemon as it was")
for mask, tera, stat in (("CORNERSTONE_MASK", "ROCK", "DEFENSE"), (None, "GRASS", "SPEED")):
    foe.current_hp = b.opponent_hp = 0
    check(b._start_pending_faint() and foe.types == [tera] and foe.held_item == mask and b.stages(foe)[stat] == 1 and b.opponent_hp > 0,
          f"knocked out by anything else (poison, recoil): back as {mask or 'the Teal Mask'}, Tera {tera}")
    drive(b, 200)
for f in OF.MASK_FLAGS:
    story.story_flags.pop(f, None)
foe.current_hp = b.opponent_hp = 0
check(not b._phase_next([]) and all(story.story_flags.get(f) for f in OF.MASK_FLAGS), "the Teal Mask knocked out: the end, every mask beaten")
check(b.catch_offer_ready(), "then it can be caught, as any legend")

print("2) Ogre Oustin's prizes as items")
from src.pokemon import items as IT
from src.world import meals
check(all(IT.VITAMINS.get(k, {}).get("cap") == 252 for k in ("HEALTH_MOCHI", "MUSCLE_MOCHI", "RESIST_MOCHI", "GENIUS_MOCHI", "CLEVER_MOCHI", "SWIFT_MOCHI")),
      "the six Mochi: ten effort points, up to 252")
ff = mk(35); ff.held_item = "FAIRY_FEATHER"
check(IT.HELD_BOOSTS.get("FAIRY_FEATHER") == "FAIRY" and "FAIRY_FEATHER" in IT.HELD, "the Fairy Feather: Fairy moves stronger")
story.inventory.pop("EXP_CHARM", None)
x0 = meals.exp_mult(g)
story.inventory["EXP_CHARM"] = 1
check(abs(meals.exp_mult(g) - 1.5 * x0) < 1e-9, "the Exp. Charm: half again the XP")
story.inventory.pop("EXP_CHARM", None)

print("3) Ogre Oustin's fields: Kitakami's own maps, baked from Scarlet's ground")
from src.states import ogre_oustin as OO
from src.world import ogre_oustin as W
baked = OO.baked_fields(g)
check(sorted(baked) == sorted(n for _k, n, _h in OO.ARENAS), f"all six fields baked ({sorted(baked)})")
arenas = []
for key, name, half in OO.ARENAS:
    a = OO.Arena(g, key, name, half)
    arenas.append(a)
    pic = a._baked_picture()
    ok = pic is not None and pic.get_size() == (a.w * OO.S, a.h * OO.S) and tuple(baked[name]["origin"]) == a.origin and len(a.reach) >= 300
    far = max(a.steps, key=a.steps.get)
    x, y = far[0] + 0.5, far[1] + 0.5
    for _ in range(400):   # (from the farthest ground, a Pokemon finds its way to the tables)
        x, y = a.next_step(x, y)
        if math.hypot(x - a.base[0], y - a.base[1]) < 1:
            break
    check(ok and math.hypot(x - a.base[0], y - a.base[1]) < 1, f"{name}: its window {a.origin}, picture, {len(a.reach)} tiles to ride, the way to the tables")

import os as _os
_pics = [pygame.image.load(_os.path.join("assets", OO.FIELDS_DIR, f"balloon_{i}.png")) for i in sorted(set(OO.BALLOON_ART))]
check(len(_pics) == 4 and all(p.get_height() == 256 for p in _pics), "Scarlet's four ogre balloons (its model ob1010, each mask's texture)")
print("4) Playing: balloons, the pouch, the tables, the invaders")
st = OO.OgreOustinState(g, None, mode="EASY", arena=arenas[3], rng=random.Random(4))
_rows = sum(1 for i in range(1, len(st.balloons)) if st.balloons[i]["c"] == st.balloons[i - 1]["c"])
check(_rows >= len(st.balloons) // 2, f"balloons in rows of one colour ({_rows} of {len(st.balloons)} beside one like it)")
check(st.phase == "READY" and 0 < len(st.balloons) <= OO.BALLOON_COUNT and all((int(b["x"]), int(b["y"])) in st.arena.reach for b in st.balloons),
      "balloons out, all where you can ride to")
bl = st.balloons[0]
near = [b for b in st.balloons if math.hypot(b["x"] - bl["x"], b["y"] - bl["y"]) <= OO.TOUCH]
n = sum(b["n"] for b in near)
st.pos = [bl["x"], bl["y"]]; st.tick(move=(0, 0))
check(st.carry == n and bl not in st.balloons and all(b["n"] == 1 for b in near) and sum(st.carry_c) == n,
      f"ride into a row of balloons: each in reach pops, a Berry from each into the pouch ({n}, by colour {st.carry_c})")
st.carry = OO.POUCH; bl = st.balloons[0]; st.pos = [bl["x"], bl["y"]]; st.tick(move=(0, 0))
check(st.carry == OO.POUCH, "a full pouch takes no more")
st.to_base()
check(st.carry == 0 and st.pos == list(st.arena.base), "BASE: back at the tables, what you carried thrown away")
for _ in range(60 * 30):
    st.tick(move=(0, 0))
check(len(st.balloons) <= OO.BALLOON_COUNT, f"balloons never past {OO.BALLOON_COUNT} ({len(st.balloons)})")
st.phase, st.timer = "PLAY", 100
st.carry = 12; st.tick(move=(0, 0))
check(st.table == 12 and st.carry == 0, "at the tables: the Berries go on them")
st.spawn_t = 0; st.tick(move=(0, 0))
v = st.invaders[-1] if st.invaders else None
check(v is not None and v["id"] in OO.INVADERS, "Berries on the tables: a wild Pokemon comes for them")
if v:
    v["x"], v["y"] = st.tables[0]; t0 = st.table
    for _ in range(60 * 5):
        st.tick(move=(0, 0))
        st.spawn_t = 99
    check(st.table < t0, f"at the table it eats them ({t0} -> {st.table})")
    v["x"], v["y"] = st.pos[0] + 1, st.pos[1]; v["flee"] = 0
    st.scare_cd = 0
    check(st.scare() >= 1 and v["flee"] > 0, "SCARE: off it runs")
check(OO.invaders_for("EASY", 3) == [819, 446, 820] and 143 not in OO.invaders_for("EASY", 3) and 143 in OO.invaders_for("HARD", 10),
      "Skwovet and Munchlax, Greedent later, Snorlax only past Easy")
st.table, st.timer = OO.need(1), 0.0; st.tick(move=(0, 0))
check(st.phase == "READY" and st.stage == 2 and st.table == 0 and st.cleared == 1, "stage 1 cleared: the next stage's tables start empty")
st.phase, st.timer, st.table = "PLAY", 0.0, OO.need(2) - 1; st.tick(move=(0, 0))
check(st.phase == "END" and st.result["cleared"] == 1 and not st.result["all_clear"], "short of the tables' need: the game ends")

print("5) A whole Easy game, the festival's first round, and its prizes")
story.story_flags.pop(W.FLAG_CHARM, None); story.inventory.pop("EXP_CHARM", None)
done = []
st = OO.OgreOustinState(g, done.append, story_round=True, arena=arenas[3], rng=random.Random(2))
f = 0
while st.phase in ("READY", "PLAY") and f < 60 * 60 * 8:
    f += 1
    if any(math.hypot(v["x"] - st.pos[0], v["y"] - st.pos[1]) < 3 for v in st.invaders):
        st.scare()
    if st.carry >= 10 or (st.phase == "PLAY" and st.timer < 10 and st.carry):
        tx, ty = st.arena.base
    elif st.balloons:
        bl = min(st.balloons, key=lambda b: math.hypot(b["x"] - st.pos[0], b["y"] - st.pos[1])); tx, ty = bl["x"], bl["y"]
    else:
        tx, ty = st.arena.base
    st.tick(move=(tx - st.pos[0], ty - st.pos[1]))
check(st.mode == "EASY" and st.result and st.result["all_clear"] and st.result["score"] >= W.MIN_SCORE,
      f"Easy played through: {st.result and (st.result['cleared'], st.result['berries'], st.result['score'])}")
st.draw()
st.leave()
check(done and story.inventory.get("EXP_CHARM") == 1 and "You received the EXP. CHARM!" in done[0]["lines"], f"the story's round: the Exp. Charm {done and done[0]['lines'][:3]}")
check(not story.story_flags.get(W.first_flag("EASY")) and W.unlocked(story) == ["EASY"], "...but no first-clear gift, and Normal still shut")
_had = story.inventory.get("NUGGET", 0)
lines = W.reward(g, {"mode": "EASY", "cleared": 3, "all_clear": True, "score": 700})
check(story.inventory.get("NUGGET", 0) == _had + 3 and story.inventory.get("AIR_BALLOON", 0) >= 1 and W.unlocked(story) == ["EASY", "NORMAL"]
      and any("MOCHI" in l for l in lines), f"Easy cleared at the stall: Air Balloon, 3 Nuggets, Mochi, Normal open {lines[:4]}")
lines = W.reward(g, {"mode": "EASY", "cleared": 3, "all_clear": True, "score": 700})
check(not any("First clear" in l for l in lines), "the first-clear gift only once")
n0 = len([p for p in story.player_team if p]) + len([p for p in story.pc_pokemon if p])
W.reward(g, {"mode": "HARD", "cleared": 10, "all_clear": True, "score": 2000})
mun = [p for p in list(story.player_team) + list(story.pc_pokemon) if p is not None and int(p.id) == 446]
check(mun and mun[-1].is_shiny, "Hard cleared: a Shiny Munchlax")

print("6) The stall's event: the game, then back to the map")


class _Map:
    def __init__(self):
        self.game, self.said, self.is_resuming = g, [], False

    def start(self): pass
    def handle_events(self, events): pass
    def update(self): pass
    def draw(self): pass

    def say(self, lines, then=None):
        self.said += list(lines)
        if then:
            then()


m = _Map()
import src.states.overworld.common as _common
_was = _common._say_then
_common._say_then = lambda state, lines, then: then()
try:
    _w = g.current_state
    W.event(m, {"world": "ogre_oustin", "story": True, "flag": "pd_kt_oustin", "after": ["Kieran: That was fun!"]}, [], m.say)
    gm_ = g.current_state
    check(isinstance(gm_, OO.OgreOustinState) and gm_.story_round and gm_.mode == "EASY", "Kieran's round: the game opens, Easy")
    gm_._finish(False); gm_.leave()
    check(g.current_state is m and story.story_flags.get("pd_kt_oustin") and m.said[-1] == "Kieran: That was fun!", f"back on the map, the story goes on {m.said[-2:]}")
    W.event(m, {"world": "ogre_oustin"}, [], m.say)
    check(isinstance(g.current_state, OO.OgreOustinState) and g.current_state.phase == "MENU" and g.current_state.allowed == W.unlocked(story),
          "the stall: pick a difficulty (the ones you've opened)")
finally:
    _common._say_then = _was
print(f"##### {len(fails)} failures")
