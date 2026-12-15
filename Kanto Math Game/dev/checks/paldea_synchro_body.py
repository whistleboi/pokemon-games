# Sign-off 6 and 8 (12-15). Stellar for your own Pokemon: the chef's 50 Stellar Tera Shards, Tera Blast, the boost once a type
# (paldea_tera_chef.py, battle_moves.py). The Synchro Machine: as your lead you run, swim, glide and battle by LET'S GO in the
# Terarium (paldea_synchro.py, paldea_rides.has, hms, lets_go.py). SHOTS=<folder> saves pictures.
#   bash dev/checks/run.sh paldea_synchro
import os
import random
import pygame
from src.states.overworld import CityState, PlayState   # noqa: F401 (unova_lib uses them)
from src.states.battle import TrainerBattleState
from src.pokemon import zpower, items as itemlib
from src.world import hms, lets_go, paldea_rides as rides, paldea_synchro as syn, paldea_tera_chef as chef
from src.states.overworld import dungeon as dg
from src.dungeon import core
fails, said = [], []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m, flush=True)
    if not c:
        fails.append(m)


exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())
g.live3d_headless = g.walk_towns = g.dungeon_routes = True
random.seed(3)
story = g.story_manager
F = story.story_flags
for f in ("pd_tera_orb", "pd_ud_done", "pd_ceremony", "pd_ride_climb", "pd_ride_fly", "pd_bombirdier", "pd_klawf", "received_starter_paldea"):
    F[f] = True
F["paldea_version"] = "SCARLET"
story.inventory["TERA_ORB"] = 1


def mon(n, lv=60):
    p = mk(n)
    p.level = lv
    p.current_hp = p.get_max_hp()
    return p


def shot(n):
    if os.environ.get("SHOTS"):
        g.current_state.draw()
        pygame.image.save(g.screen, os.path.join(os.environ["SHOTS"], n + ".png"))


print("1) Stellar for your own")
story.current_area_key = "PALDEA_MEDALI"
p = mon(445)
story.player_team[:] = [p, mon(6)]
item = "STELLAR_TERA_SHARD"
story.inventory[item] = 49
few = chef.can_cook(story)
story.inventory[item] = 60
said1 = chef.cook(story, p, "STELLAR")
check(itemlib.describe(item) and "STELLAR" not in few and p.tera_type == "STELLAR" and story.inventory[item] == 10, f"the chef: 50 shards, {said1[-1]}")
og = mon(1017)
story.inventory[item] = 60
check("mask" in chef.cook(story, og, "STELLAR")[0] and story.inventory[item] == 60, "...but not Ogerpon's, and no shards lost")
p.moves = ["TERA-BLAST", "EARTHQUAKE", "FLAMETHROWER", "DRAGON-CLAW"]
p.__dict__.pop("pp", None)
b = TrainerBattleState(g, [mon(143, 70)], trainer_class="TRAINER", trainer_name="Rival")
g.change_state(b)
until(("X",), 400)
check(b.tera_option() and "Stellar" in " ".join(b.terastallize(p)) and set(p.types) == {"DRAGON", "GROUND"}, "the TERA button: Stellar, its own types kept")
b._use_move(p, b.opponent_pokemon, "TERA-BLAST", "A", "B", 500, 500)
st_ = b.stages(p)
check(st_.get("ATTACK") == -1 and st_.get("SPATK") == -1 and "STELLAR" in (p.__dict__.get("_stellar_used") or {}), f"Tera Blast, Stellar: both its attacking stats fall, its boost used ({dict(st_)})")
b.turn_count += 1
check(b.stab_mult(p, "STELLAR") == 1.0 and b.stab_mult(p, "FIRE") == 1.2, "...once; the other types' still to come")
q = mon(6)
b2 = TrainerBattleState(g, [mon(143, 70)], trainer_class="TRAINER", trainer_name="Rival")
story.player_team[:] = [q]
g.change_state(b2)
until(("X",), 400)
b2._use_move(q, b2.opponent_pokemon, "TERA-BLAST", "A", "B", 500, 500)
check(not any(b2.stages(q).values()), "Tera Blast, not Stellar: no stat falls")

print("2) Synced: what each can do")
A = "COASTAL_BIOME"
story.current_area_key = A
can = {}
for n, who in ((25, "Pikachu"), (131, "Lapras"), (18, "Pidgeot"), (94, "Gengar"), (93, "Haunter")):
    story.player_team[:] = [mon(n)]
    story.player_team[0].moves = ["TACKLE"]
    F[syn.FLAG] = True
    can[who] = "".join(k[0] for k in ("dash", "swim", "jump", "glide", "climb", "fly") if rides.has(story, k))
    can[who] += "/" + "".join("SC"[i] for i, h in enumerate(("HM_SURF", "HM_ROCK_CLIMB")) if hms.usable(story, h))
F.pop(syn.FLAG)
ride = "".join(h[3] for h in ("HM_SURF", "HM_ROCK_CLIMB") if hms.usable(story, h))
check(can == {"Pikachu": "dj/", "Lapras": "dsj/S", "Pidgeot": "djgf/", "Gengar": "dj/", "Haunter": "djgf/"} and ride == "SR", f"{can}; yourself again, the ride's")

print("3) The Coastal Biome as your lead")
story.player_team[:] = [mon(131), mon(25)]
st = walked(A, (10, 10))
f = st.run.floor
wet = lambda t: f.tile(*t) == core.SURF
ok = lambda t: f.walkable(*t) and f.mover_at(*t) is None and t not in f.exits and not f.decor.get(t) and not f.occupied(*t)
MID = sorted(((x, y) for y in range(20, f.h - 20) for x in range(20, f.w - 20)), key=lambda t: abs(t[0] - f.w // 2) + abs(t[1] - f.h // 2))
shore = next((x, y) for x, y in MID
             if all(ok((x + i, y)) and not wet((x + i, y)) for i in range(-3, 1)) and all(ok((x + i, y)) and wet((x + i, y)) for i in range(1, 6)))


def put(at):
    f.movers[:] = [m for m in f.movers if m.kind == "figure"]
    st.run.player = st.anim_from = tuple(at)
    st.partner = st.partner_from = (at[0] - 1, at[1])
    st.anim, st.facing = 0, (1, 0)
    st.mode = "MAP"


def go(dx, dy):
    st.step(dx, dy)
    for _ in range(80):
        if st.anim <= 0:
            break
        st.anim = max(0, st.anim - 1)


put(shore)
print("     ", syn.toggle(story))
check(syn.on(st) and st.follower() is None and lets_go.can(st), "synced with Lapras: nobody behind you, LET'S GO still there")
check(dg._run_pace(st, True) == 3 and dg._run_pace(st, False) == 1, "Shift: as fast as the ride's Dash")
me = st._player_img()
go(1, 0); go(1, 0)
check(tuple(st.run.player) == (shore[0] + 2, shore[1]) and wet(st.run.player), "into the water you swim")
shot("swim")
g.current_state.draw()
check("ashore" in syn.toggle(story, True) and syn.on(st), "no taking the machine off out there")
put(shore)
syn.toggle(story)
story.player_team.reverse()
syn.toggle(story)
go(1, 0)
check(tuple(st.run.player) == tuple(shore), "Pikachu stays ashore")
print("     ", shore, "flash:", getattr(st, "flash_text", None))


def wild(at, pid, lv):
    m = core.Mover("wild", at[0], at[1], payload=mon(pid, lv))
    m.temper = "wander"
    f.movers.append(m)
    return m


inland = next((x, y) for x, y in MID if all(ok((x + i, y + j)) and not wet((x + i, y + j)) for i in range(-3, 6) for j in (-1, 0, 1)))
put(inland)
st.run.seen_all = True
st.run.reveal()
f.seen.update((inland[0] + i, inland[1] + j) for i in range(-12, 13) for j in range(-8, 9))
foe = wild((inland[0] + 4, inland[1]), 129, 5)
foe2 = wild((inland[0] + 4, inland[1] + 1), 129, 5)
xp0 = story.player_team[0].exp if hasattr(story.player_team[0], "exp") else None
lets_go.press(st)
out = getattr(st, "_lg", None)
blank = st._player_img()
check(bool(out) and out["synced"] == inland and blank.get_bounding_rect().w == 0 and me.get_bounding_rect().w > 0, "LET'S GO: you dash out (not standing there too)")
for i in range(900):
    lets_go.tick(st)
    if i == 14:
        shot("dash")
    if not getattr(st, "_lg", None):
        break
check(getattr(st, "_lg", None) is None and (foe in f.movers) + (foe2 in f.movers) == 1 and tuple(st.run.player) == inland, f"one round, one Magikarp down, and back where you were ({i} frames)")

story.player_team[:] = [mon(18)]
put(inland)
over = None
for y in range(20, f.h - 20):
    for x in range(20, f.w - 20):
        if ok((x, y)) and not wet((x, y)) and not f.walkable(x + 1, y) and (x + 1, y) not in f.exits:
            put((x, y))
            over = st._ride_fly()
            if over:
                break
    if over:
        break
far = over and over[0] - st.run.player[0]
at0 = tuple(st.run.player)
check(over and 2 <= far <= rides.OVER and not wet(over) and st._ride_land(over, "fly", 1, 0) and tuple(st.run.player) == tuple(over), f"Pidgeot glides over what's in the way: {at0} to {over}")
story.player_team[:] = [mon(25)]
put(at0)
check(st._ride_fly() is None, "...Pikachu can't")
syn.toggle(story)
check(not syn.on(st) and st.follower() is not None and st._ride_fly() is not None, "yourself again: your Pokemon behind you, your ride back")

print(f"\n##### {len(fails)} failures")
