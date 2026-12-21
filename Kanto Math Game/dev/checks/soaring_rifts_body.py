# Soaring's rifts in time (12-21, Jordan: "a distinct time [rift] near Jubilife ... soar into Hisui. In Hisui soar, the area outside
# of Hisui would not be soarable, they would need to go back through the time warp rift. Do the same above Black City/White Forest"):
# the painted world's two rifts, shut till Hisui (by Fly's rule) and the past (the Memory Link) are open; through them, Hisui's
# ground and Unova two years ago, each kept to itself, and home again by the rift.   bash dev/checks/run.sh soaring_rifts
import time
import pygame
from src.states.overworld import AreaTransitionState
from src.states.overworld.soaring3d import Soaring3DState
from src.states.battle import WildBattleState
from src.world import soaring3d as S3
from src.states.overworld import soaring3d as SS

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


def run_transition(frames=400):
    for _ in range(frames):
        st = g.current_state
        if not isinstance(st, AreaTransitionState):
            return st
        st.dialogue_box.is_finished = True
        st.update()
    return g.current_state


def shot(name):
    g.current_state.draw()
    pygame.image.save(g.screen, os.path.join(S, f"rift_{name}.png"))


def key(st, k, down=True):
    st.handle_events([pygame.event.Event(pygame.KEYDOWN if down else pygame.KEYUP, key=k, mod=0, unicode="")])


def tap(st, pos):
    st.handle_events([pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=pos)])
    st.handle_events([pygame.event.Event(pygame.MOUSEBUTTONUP, button=1, pos=pos)])


def place(st, x, z, heading=0.0, alt=1800.0):
    st.x, st.z, st.heading, st.alt = float(x), float(z), heading, alt
    st.skip.clear()
    st.wilds = []
    st.next_wild = 10 ** 6


g.dungeon_routes = True              # (the walked-routes option on, as in play)
flags = story.story_flags
flags["beat_hoenn_champion"] = True
HOENN_TOWNS = ("LITTLEROOT_TOWN", "OLDALE_TOWN", "PETALBURG_CITY", "RUSTBORO_CITY", "DEWFORD_TOWN", "SLATEPORT_CITY",
               "MAUVILLE_CITY", "VERDANTURF_TOWN", "FALLARBOR_TOWN", "LAVARIDGE_TOWN", "FORTREE_CITY", "LILYCOVE_CITY",
               "MOSSDEEP_CITY", "SOOTOPOLIS_CITY", "PACIFIDLOG_TOWN", "EVER_GRANDE_CITY")
for k in HOENN_TOWNS:                # (a Champion has been all over Hoenn: none of it under the clouds)
    flags[f"visited_{k}"] = True
story.current_area_key = "MOSSDEEP_CITY"

import json
from src.world import hisui_travel
from src.states.systems.rift_scene import RiftScene

print("1) Three grounds, the rifts on them")
metas = {n: S3.world_meta(g.assets.assets_dir, n) for n in ("painted", S3.HISUI, S3.PAST)}
check(all(metas.values()), f"today's world, Hisui and Unova two years ago are built {[n for n, m in metas.items() if not m]}")
pw = metas["painted"]
rifts = {r["to"]: r for r in pw["rifts"]}
check(set(rifts) == {S3.HISUI, S3.PAST}, f"today's world has two rifts in time {sorted(rifts)}")
seeds = {k: (x, y) for k, _r, x, y in pw["seeds"]}
near = lambda r, k, m: abs(r["at"][0] - seeds[k][0]) < 40 and 0 < seeds[k][1] - r["at"][1] < 40 and m
check(near(rifts[S3.HISUI], "JUBILIFE_CITY", True), f"Hisui's rift hangs just north of Jubilife City ({rifts[S3.HISUI]['at']}, {seeds['JUBILIFE_CITY']})")
check(near(rifts[S3.PAST], "BLACK_CITY", True), f"the past's rift above Black City / White Forest ({rifts[S3.PAST]['at']}, {seeds['BLACK_CITY']})")
check([r["to"] for r in metas[S3.HISUI]["rifts"]] == ["painted"] and [r["to"] for r in metas[S3.PAST]["rifts"]] == ["painted"],
      "Hisui and the past each have one rift: home")
check(metas[S3.HISUI]["regions"] == ["HISUI"] and metas[S3.PAST]["regions"] == ["UNOVA"], "each of them is its own land only")
check(len(pw["regions"]) == 13 and "HISUI" not in pw["regions"], f"today's world has every region but Hisui ({len(pw['regions'])})")

flags = story.story_flags
g.dungeon_routes = True
for k in ("MOSSDEEP_CITY", "JUBILIFE_CITY", "BLACK_CITY", "HISUI_JUBILIFE", "PAST_NUVEMA_TOWN", "PAST_ACCUMULA_TOWN"):
    flags[f"visited_{k}"] = True
for k in list(flags):
    if k.startswith("visited_PAST_") and k not in ("visited_PAST_NUVEMA_TOWN", "visited_PAST_ACCUMULA_TOWN"):
        flags.pop(k)


def fly_up(came):
    g.soaring3d_state = None
    g.soar_ground = None
    story.current_area_key = came
    g.change_state(AreaTransitionState(g, S3.AREA))
    return run_transition()


print("2) Shut, then open")
real_open = hisui_travel.open_
hisui_travel.open_ = lambda game: False
seen = flags.pop("visited_PAST_NUVEMA_TOWN"), flags.pop("visited_PAST_ACCUMULA_TOWN")
st = fly_up("JUBILIFE_CITY")
check(isinstance(st, Soaring3DState) and st.ground == "painted", f"up from Jubilife: today's world ({getattr(st, 'ground', None)})")
check(not [s for s in st.skyspots if s["look"] in S3.RIFT_LOOKS], "no rift before Hisui and the past are open")
hisui_travel.open_ = lambda game: True
flags["visited_PAST_NUVEMA_TOWN"] = flags["visited_PAST_ACCUMULA_TOWN"] = True
st = fly_up("JUBILIFE_CITY")
looks = sorted(s["look"] for s in st.skyspots if s["look"] in S3.RIFT_LOOKS)
check(looks == ["hisui_rift", "past_rift"], f"Hisui open by Fly's rule and the past been to: both rifts are out {looks}")
r = next(s for s in st.skyspots if s["look"] == "hisui_rift")
place(st, r["at"][0], r["at"][1] + 2600, heading=0, alt=r["alt"])
shot("hisui_ahead")
st.mode = "FLY"
for _ in range(60):
    st.update()
    if st.mode == "ASK":
        break
check(st.mode == "ASK" and "Hisui" in st.ask_line, f"flying into it: through to Hisui? ({st.ask_line if st.mode == 'ASK' else st.mode})")
shot("hisui_ask")
st.ask[1][0][3]()
check(isinstance(g.current_state, RiftScene), f"the rift scene plays ({type(g.current_state).__name__})")
for _ in range(200):
    if not isinstance(g.current_state, RiftScene):
        break
    g.current_state.update()
st = run_transition()

print("3) Hisui: only Hisui, home by the rift")
check(isinstance(st, Soaring3DState) and st.ground == S3.HISUI, f"over Hisui ({type(st).__name__}, {getattr(st, 'ground', None)})")
home = next((s for s in st.skyspots if s["look"] in S3.RIFT_LOOKS), None)
check(home is not None and home["to"] == "painted" and abs(st.z - home["at"][1] - 1500) < 300,
      f"you come out by Hisui's rift, near Jubilife Village ({st.x:.0f}, {st.z:.0f})")
check(not st.land and not S3.SKY_SPOTS, "no Mirage places or legends of Hoenn's here")
check(set(S3.TOWNS) == set(rm_pts := json.load(open(os.path.join("assets", "data", "map_points.json"), encoding="utf-8"))["region_maps"]["HISUI"]["points"]),
      "Hisui's own places are the only ones")
shot("hisui")
x0, z0, x1, z1 = st.bounds
kept_clouds, st.clouds = st.clouds, None   # (all of Hisui seen: only the edge to stop you)
place(st, x1 - 1300, (z0 + z1) / 2, heading=90, alt=2000)
st.mode = "FLY"
for _ in range(30):
    st.update()
shot("hisui_edge")
st.clouds = kept_clouds
check("Time holds you" in st.flash_text and st.x < x1 - 1100, f"flying out of Hisui turns you back ({st.flash_text})")
st.flash_t = 0
place(st, *S3.TOWNS["HISUI_JUBILIFE"])
st.mode = "FLY"
st._ask_land()
check(st.mode == "ASK" and "Jubilife" in st.ask_line, f"LAND: Jubilife Village ({getattr(st, 'ask_line', '')})")
st._fly_on()
shot("hisui_land")
place(st, home["at"][0], home["at"][1] + 2600, heading=0, alt=home["alt"])
st.mode = "FLY"
for _ in range(60):
    st.update()
    if st.mode == "ASK":
        break
check(st.mode == "ASK" and "home" in st.ask_line, f"Hisui's rift leads home ({st.ask_line if st.mode == 'ASK' else st.mode})")
st.ask[1][0][3]()
for _ in range(200):
    if not isinstance(g.current_state, RiftScene):
        break
    g.current_state.update()
st = run_transition()
jx, jz = S3.TOWNS["JUBILIFE_CITY"]
check(isinstance(st, Soaring3DState) and st.ground == "painted" and abs(st.x - jx) < 3000 and abs(st.z - jz) < 3000,
      f"home: today's world, over Jubilife City ({getattr(st, 'ground', None)}, {st.x:.0f}, {st.z:.0f})")

print("4) Unova two years ago")
r = next(s for s in st.skyspots if s["look"] == "past_rift")
place(st, r["at"][0], r["at"][1] + 2600, heading=0, alt=r["alt"])
shot("past_ahead")
st._reach(r)
check("two years ago" in st.ask_line, f"above Black City / White Forest: to the past? ({st.ask_line})")
st.ask[1][0][3]()
for _ in range(200):
    if not isinstance(g.current_state, RiftScene):
        break
    g.current_state.update()
st = run_transition()
check(isinstance(st, Soaring3DState) and st.ground == S3.PAST and all(k.startswith("PAST_") for k in S3.TOWNS),
      f"over Unova two years ago, its places of that time ({getattr(st, 'ground', None)})")
shot("past")
place(st, *S3.TOWNS["PAST_ACCUMULA_TOWN"])
st._ask_land()
check(st.mode == "ASK" and "Accumula" in st.ask_line, f"LAND: a town of that time ({st.ask_line})")
st.ask[1][0][3]()
run_transition()
check(story.current_area_key == "PAST_ACCUMULA_TOWN" and not getattr(g, "soar_ground", None), f"landed two years ago ({story.current_area_key})")

print("5) The flute plays where you are in time")
st = fly_up("PAST_ACCUMULA_TOWN")
check(st.ground == S3.PAST, f"up from the past: the past's sky ({st.ground})")
st = fly_up("HISUI_JUBILIFE")
check(st.ground == S3.HISUI, f"up from Hisui: Hisui's sky ({st.ground})")
hisui_travel.open_ = lambda game: False
story.current_area_key = "HISUI_JUBILIFE"
check(S3.flute_block(story) is not None, f"before Hisui is open both ways, the flute won't play there ({S3.flute_block(story)})")
hisui_travel.open_ = real_open
g.soaring3d_state = None

print(f"##### {len(fails)} failures")
