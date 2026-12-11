# Kalos batch 7 (11-30): the rest of Lumiose - North Boulevard (65, 66), the plaza grid (67, 68: avenues, alleys and
# plazas traced from X's own model), Centrico Plaza (69) and Prism Tower: Clemont's quiz Gym (Bonnie's questions answered
# by battling the numbered Trainer), the gates to Routes 13 / 14 / 16, every building's people, Lysandre Cafe's King's Rock,
# the alleys' ten Trainers, the gifts (Expert Belt, Protein, TM82, TM49, Prism Scale, Star Piece, Revive), the Galette stand.
# Screenshots: dev/checks/out/kalos_b7_*.png. Glue after harness_head.py:
#   bash dev/checks/run.sh kalos_b7
import json
from src.states.overworld import CityState, PlayState   # noqa: F401 (unova_lib's town() / walked() use them)

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


def shot(name):
    g.current_state.draw()
    pygame.image.save(pygame.display.get_surface(), f"{S}/kalos_b7_{name}.png")


g.live3d_headless = True; g.dungeon_routes = True; g.walk_towns = True; g.player_character = "calem"
said = []
BATTLES = ("TrainerIntroState", "TrainerBattleState", "DoubleBattleState", "TagBattleState")
exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())
flags = story.story_flags
story.starting_region = "KALOS"; story.badges["KALOS"] = ["BUG", "CLIFF", "RUMBLE", "PLANT"]
flags.update({"received_starter_kalos": True, "xy_lab_done": True, "xy_cafe_soleil": True, "route7_boss_defeated": True,
              "kalos_version": "X", "xy_korrina_mega_battled": True, "xy_mega_ring_got": True, "xy_surf": True, "xy_fly": True})
_tm = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
AREAS = g.loader.area_data["STORY_PROGRESSION"]
PEOPLE = json.load(open("dev/builders/town_maps/kalos_lumiose_people.json", encoding="utf-8"))["rooms"]
B7 = ["LUMIOSE_NORTH", "LUMIOSE_NORTH_EAST", "LUMIOSE_PLAZAS", "LUMIOSE_PLAZAS_SOUTH", "LUMIOSE_CENTRICO",
      "LUMIOSE_GATE_R13", "LUMIOSE_GATE_R14", "LUMIOSE_GATE_R16"]


def opts_of(m):
    return [c for o in m["people"] for c in _opts(o) if isinstance(c, dict)]


print("1) the maps and how they join")
for k in B7:
    pic = json.dumps((_tm.get(k, {}).get("roofs") or {}).get("_picture") or {})
    check(k in _tm and "xy_ground/" in pic, f"{k}: walkable, drawn by X's own 3D scene")
ex = lambda k: set(_tm[k]["exits"].values())   # noqa: E731
check({"LUMIOSE_GATE_R13", "LUMIOSE_GATE_R14", "LUMIOSE_NORTH_EAST", "LUMIOSE_PLAZAS", "LUMIOSE_SOUTH_WEST"} <= ex("LUMIOSE_NORTH"),
      "North Boulevard (west): the Route 13 and 14 gates, the east half, the plazas, the ring on to South Boulevard")
check({"LUMIOSE_GATE_R16", "LUMIOSE_NORTH", "LUMIOSE_PLAZAS", "LUMIOSE_CITY"} <= ex("LUMIOSE_NORTH_EAST"),
      "North Boulevard (east): the Route 16 gate, the plazas, the ring on to South Boulevard")
check({"LUMIOSE_PLAZAS_SOUTH", "LUMIOSE_CENTRICO", "LUMIOSE_NORTH", "LUMIOSE_NORTH_EAST"} <= ex("LUMIOSE_PLAZAS")
      and {"LUMIOSE_PLAZAS", "LUMIOSE_CENTRICO", "LUMIOSE_CITY", "LUMIOSE_SOUTH_WEST"} <= ex("LUMIOSE_PLAZAS_SOUTH"),
      "the plaza grid's avenues join both boulevards and Centrico Plaza")
check({"LUMIOSE_PLAZAS", "LUMIOSE_PLAZAS_SOUTH"} <= ex("LUMIOSE_CENTRICO"), "Centrico Plaza: every avenue mouth")
check({"LUMIOSE_NORTH_EAST", "LUMIOSE_PLAZAS_SOUTH"} <= ex("LUMIOSE_CITY") and {"LUMIOSE_NORTH", "LUMIOSE_PLAZAS_SOUTH"} <= ex("LUMIOSE_SOUTH_WEST"),
      "South Boulevard's warps into the north and the plazas are open now")
check(_tm["KALOS_ROUTE_13"]["exits"].get("w") == "LUMIOSE_GATE_R13" and _tm["LUMIOSE_GATE_R13"]["exits"].get("^") == "KALOS_ROUTE_13",
      "Route 13 -> its Lumiose gate")
ne = _tm["LUMIOSE_PLAZAS"]["edge_to"]
check(len(ne) > 40, f"X's warp pairs: each way out comes out at its partner ({len(ne)} on the plazas' map)")
sb = _tm["LUMIOSE_CITY"].get("barred") or []
check(any(b.get("flag") == "kalos_power_plant_cleared" and len(b["tiles"]) >= 3 for b in sb)
      and any(b.get("flag") == "xy_lab_done" and len(b["tiles"]) == 3 for b in sb),
      "the blackout shuts the north and the plazas till the Power Plant; Vernal Avenue opens after the Lab")
pl = _tm["LUMIOSE_PLAZAS"]["rows"] if "rows" in _tm["LUMIOSE_PLAZAS"] else _tm["LUMIOSE_PLAZAS"]["art"]
check(sum(r.count(".") for r in pl) > 4000, "the plaza grid's streets: traced from X's model, not the rails' thin lines")
nrooms = sum(len(_tm[k].get("rooms") or {}) for k in B7)
check(nrooms >= 50, f"{nrooms} rooms: every building X has, its people in our words")

print("2) Shauna on North Boulevard, the tower lit")
flags["kalos_power_plant_cleared"] = True
st = town("LUMIOSE_NORTH", (66, 44))
settle(900)
check(flags.get("xy_shauna_north"), f"Shauna catches up: the power's back, they're lighting Prism Tower ({said[-2:]})")
shot("01_north")
cb = [b for b in (_tm["LUMIOSE_CENTRICO"].get("barred") or []) if b.get("flag") == "xy_tower_lit"]
check(cb and len(cb[0]["tiles"]) == 4, "Prism Tower's four doors stay shut till it's lit")
st = town("LUMIOSE_CENTRICO", (55, 82))
settle(1200)
check(flags.get("xy_tower_lit"), f"Clemont lights Prism Tower with Shauna and Bonnie watching ({said[-2:]})")
shot("02_centrico")

print("3) Clemont's quiz Gym")
cen = _tm["LUMIOSE_CENTRICO"]
order = ["tower", "2f", "3f", "4f", "5f", "roof"]
check(all(r in cen["rooms"] for r in order), "Prism Tower: 1F, the four quiz floors, the roof")
check(all(cen["rooms"][a]["exits"].get("g") == "ROOM:" + b for a, b in zip(order, order[1:])), "the lift rides up floor by floor")
for fl, ans in (("2f", 3), ("3f", 1), ("4f", 3), ("5f", 2)):
    rb = cen["rooms"][fl].get("barred") or []
    check(any(b.get("flag") == "xy_gym_floor_" + fl for b in rb), f"{fl}: the lift up waits for the right answer (X's: #{ans})")
st = town("LUMIOSE_CENTRICO", (16, 24), room="2f", face=(0, -1))
check(talk(st, "Bonnie") and flags.get("xy_gym_quiz_2f"), f"2F: Bonnie's quiz - Emolga, Dedenne or Pikachu? ({said[-2:]})")
st = g.current_state
ok = talk(st, "Schoolboy Finnian")
cur = until(BATTLES, 800)
t = team_of(cur)
check(ok and (702, 34) in t, f"answer 3: Schoolboy Finnian's Dedenne, Lv. 34 ({t})")
if type(cur).__name__ in BATTLES:
    win(cur)
check(flags.get("xy_gym_floor_2f"), "right! the lift up opens")
shot("03_quiz")
st = town("LUMIOSE_CENTRICO", (16, 24), room="3f", face=(0, -1))
talk(st, "Bonnie")
st = g.current_state
ok = talk(st, "Rising Star Nelly")
cur = until(BATTLES, 800)
if type(cur).__name__ in BATTLES:
    win(cur)
check(not flags.get("xy_gym_floor_3f"), "3F: answer 2 is wrong - Buzz! another battle, the lift stays shut")
st = town("LUMIOSE_CENTRICO", (16, 24), room="3f", face=(0, -1))
ok = talk(st, "Rising Star Estel")
cur = until(BATTLES, 800)
t = team_of(cur)
check(ok and (26, 35) in t, f"answer 1 (Fletchling): Rising Star Estel's Raichu ({t})")
if type(cur).__name__ in BATTLES:
    win(cur)
check(flags.get("xy_gym_floor_3f"), "right this time: the lift opens")
gl = AREAS["LUMIOSE_CENTRICO"]["gym"]["leader"]
check(gl["team"] == [587, 82, 695] and gl["levels"] == [35, 35, 37] and gl["badge_reward"] == "VOLTAGE"
      and gl["rewards"].get("TM126"), "Clemont: X's Emolga, Magneton, Heliolisk; the Voltage Badge; TM24 Thunderbolt (TM126 here)")
st = town("LUMIOSE_CENTRICO", (19, 24), room="roof", face=(0, -1))
check(st.gym_closed() is None, "with the tower lit, Clemont's Gym is open")
shot("04_roof")

print("4) Lysandre Cafe, gifts, the alleys")
story.badges["KALOS"].append("VOLTAGE")
st = town("LUMIOSE_PLAZAS", (6, 11), room="lysandre_cafe", face=(0, -1))
settle(1200)
check(story.inventory.get("KINGS_ROCK", 0) >= 1 and flags.get("xy_kings_rock"), f"Sycamore and Lysandre: the king's tale, a King's Rock ({said[-2:]})")
shot("05_cafe")
for area, room, z, n, item in (("LUMIOSE_NORTH", "office2_3f", 116, 2, "PROTEIN"), ("LUMIOSE_NORTH", "office2_3f", 116, 5, "EXPERT_BELT"),
                               ("LUMIOSE_NORTH_EAST", "museum", 104, 9, "TM044"), ("LUMIOSE_NORTH_EAST", "hotel_5f", 139, 18, "TM277"),
                               ("LUMIOSE_NORTH_EAST", "office3_4f", 113, 1, "PRISM_SCALE")):
    st = town(area, (5, 8), room=room)
    before = story.inventory.get(item, 0)
    talk(st, PEOPLE[str(z)][str(n)]["who"])
    check(story.inventory.get(item, 0) > before, f"{room}: {PEOPLE[str(z)][str(n)]['who']} gives {item}")
ev = [c.get("event") for c in opts_of(_tm["LUMIOSE_NORTH_EAST"]["rooms"]["office3"]) if c.get("event")]
check(any(e.get("show_ability") and e.get("gift") == "STAR_PIECE" for e in ev), "office 3: a Veil Ability shown -> a Star Piece")
tv = [c for c in opts_of(_tm["LUMIOSE_PLAZAS"]["rooms"]["trevor"]) if c.get("event")]
check(any("party_move:EERIE-IMPULSE" in c.get("condition", []) and c["event"].get("gift_item", {}).get("REVIVE") for c in tv),
      "Trevor's house: a Pokemon that knows Eerie Impulse -> a Revive")
for k, n in (("LUMIOSE_PLAZAS", 3), ("LUMIOSE_PLAZAS_SOUTH", 7)):
    spots = _tm[k].get("trainer_spots") or []
    pool = {t["name"]: t for t in AREAS[k]["trainer_pool"]}
    check(len(spots) == n and set(spots) <= set(pool), f"{k}: X's {n} alley Trainers stand where X has them")
bt = {t["name"]: t for k in ("LUMIOSE_PLAZAS", "LUMIOSE_PLAZAS_SOUTH") for t in AREAS[k]["trainer_pool"]}
check(bt["Beauty Aimee"]["rewards"].get("DESTINY_KNOT") and bt["Beauty Anais"]["rewards"].get("ELIXIR")
      and bt["Beauty Cassandra"]["rewards"].get("NUGGET"), "the three Beauties: Destiny Knot, Elixir, Nugget")
milk = story.inventory.get("MOOMOO_MILK", 0)
st = town("LUMIOSE_NORTH", (58, 40))
talk(st, "Galette stand")
check(story.inventory.get("MOOMOO_MILK", 0) == milk + 1, "the Galette stand: Lumiose Galettes, and today's free Moomoo Milk")
shot("06_galette")

print("5) Lumiose's systems (7c): cabs, the Loto-ID, juice, the hotel's jobs, restaurants, style")
cab = [c for c in opts_of(_tm["LUMIOSE_NORTH_EAST"]) if c.get("text") == "Lumi Cab"]
check(cab and len(cab[0]["event"]["cab"]) == 12 and "kalos_power_plant_cleared" in cab[0].get("condition", []),
      "a Lumi Cab on each boulevard (after the blackout): 12 stops across the city")
from src.world import kalos_story as ks
story.money = 50000
st = town("LUMIOSE_NORTH_EAST", (12, 26))
talk(st, "Lumi Cab")
pk = g.current_state
check(type(pk).__name__ == "PickListState", f"the cab asks where to ({type(pk).__name__})")
if type(pk).__name__ == "PickListState":
    pk.pick(7)   # (Prism Tower)
    settle(200)
check(story.current_area_key == "LUMIOSE_CENTRICO" and story.money == 50000 - 200, f"the cab sets you down by Prism Tower for $200 ({story.current_area_key}, ${story.money})")
st = town("LUMIOSE_PLAZAS", (5, 11), room="loto")
flags.pop("xy_loto_day", None)
talk(st, "Loto-ID clerk")
check(flags.get("xy_loto_day") and any("Today's number" in s for s in said), f"the Loto-ID: one draw a day against your ID No. ({said[-2:]})")
mon = story.player_team[0]
f0 = int(getattr(mon, "friendship", 0) or 0)
st = town("LUMIOSE_PLAZAS", (5, 11), room="juice")
talk(st, "Drink seller")
for v in (0, 0):
    if type(g.current_state).__name__ == "PickListState":
        g.current_state.pick(v); settle(60)
check(int(getattr(mon, "friendship", 0) or 0) == min(255, f0 + 20) and flags.get("xy_juice_day"), "the Juice Shoppe: a Colorful Shake, once a day")
st = town("LUMIOSE_NORTH_EAST", (18, 20), room="hotel")
talk(st, "Hotel staff")
check(type(g.current_state).__name__ == "PickListState" and len(g.current_state.choices) == 3, "Hotel Richissime: three part-time jobs a day")
rest = [c for o in _tm["LUMIOSE_PLAZAS"]["rooms"]["le_yeah"]["people"] for c in _opts(o) if isinstance(c, dict) and c.get("text") == "Host"]
_seat = next((c["event"]["restaurant"] for c in rest if c.get("event", {}).get("restaurant")), {})
check(_seat.get("fee") == 15000 and _seat.get("styles") == ["triple", "rotation"]
      and sum(1 for c in rest if c.get("event", {}).get("battle", {}).get("triple")) == 3
      and sum(1 for c in rest if c.get("event", {}).get("battle", {}).get("rotation")) == 3
      and any(c.get("event", {}).get("gift_item", {}).get("BIG_MUSHROOM") for c in rest),
      "Restaurant Le Yeah: $15,000, three Triple or Rotation Battle courses (12-11, as X), Big Mushrooms")
wow = [c for o in _tm["LUMIOSE_PLAZAS"]["rooms"]["le_wow"]["people"] for c in _opts(o) if isinstance(c, dict)]
check(all("beat_kalos_champion" in c.get("condition", []) for c in wow if c.get("event", {}).get("pay") or c.get("event", {}).get("restaurant"))
      and any(c.get("event", {}).get("restaurant") for c in wow), "Le Wow seats only Champions")
flags["xy_style"] = 0
check(not ks.condition(story, "style:100"), "style starts at nothing...")
ks.add_style(story, 150)
check(ks.condition(story, "style:140"), "...and rises as you do things in Lumiose (cabs half price from 140)")

print("6) X's music")
mj = json.load(open("assets/audio/music/kalos/music.json", encoding="utf-8"))
check(all(mj["areas"].get(k) == "c_02" for k in B7[:5]) and mj["rooms"].get("LUMIOSE_CENTRICO:2f") == "gym"
      and mj["rooms"].get("LUMIOSE_NORTH_EAST:hotel") == "hotel" and mj["rooms"].get("LUMIOSE_PLAZAS:sushi") == "sushi",
      "Lumiose's own theme everywhere outdoors; the Gym, Hotel Richissime and Sushi High Roller play X's own tracks")

print(f"##### {len(fails)} failures")
