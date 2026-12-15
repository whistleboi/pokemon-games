# Paldea's Tera Raid rules (F9, 12-12): src/world/paldea_raids.py on Galar's raid battle. Each crystal's raid of the day, the
# boss's own moves and HP from Scarlet's table, the shield, the cheers, knockouts and time, the rewards, dark till tomorrow.
#   bash dev/checks/run.sh paldea_raids
fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m, flush=True)
    if not c:
        fails.append(m)


def settle(n):
    for _ in range(n):
        g.current_state.update()


g.live3d_headless = True; g.dungeon_routes = True; g.walk_towns = True
story.current_area_key = "PALDEA_AREA_TWO"
story.story_flags["received_starter_paldea"] = True
import json, random, datetime
from src.world import paldea_raids as R, paldea_lp as LP
from src.states.overworld.route import PlayState as _PS
F, T = story.story_flags, json.load(open("assets/data/town_maps.json", encoding="utf-8"))
F["pd_tera_orb"] = F["pd_kt_arrived"] = F["pd_bb_flown"] = True
MV = json.load(open("assets/data/moves.json", encoding="utf-8"))

print("1) the crystals")
cr = {k: [p for q in m.get("people") or [] for p in (q if isinstance(q, list) else [q]) if isinstance(p, dict) and p.get("action") == "MAX_RAID"]
      for k, m in T.items()}
cr = {k: v for k, v in cr.items() if any(p.get("crystal") for p in v)}
ids = [p["crystal"] for v in cr.values() for p in v]
check(len(cr) == 42 and len(ids) == len(set(ids)) and all("world:paldea_raids:" + p["crystal"] in p["condition"] for v in cr.values() for p in v),
      f"{len(ids)} crystals on {len(cr)} maps, each with its own name")
check(all(m in MV for s in "123456" for r in LP.data()["raids"][s] for m in r["moves"] + [a[3] for a in r["acts"] if a[1] == 3]), "every boss move is ours")


def route(area):
    story.current_area_key, story.last_area_key = area, "PALDEA_MESAGOZA"
    g.change_state(_PS(g)); settle(30)
    return g.current_state


st = route("PALDEA_AREA_TWO")
item = next(m.payload for m in st.run.floor.movers if isinstance(m.payload, dict) and m.payload.get("action") == "MAX_RAID")
one = st.roll_raid(item); st._raid_rolls = {}
check(one and st.roll_raid(item) == one, f"a crystal's raid is the same all day: {one}")
for area, part in (("APPLE_HILLS", "su1"), ("SAVANNA_BIOME", "su2")):
    story.current_area_key = area
    d = R.den(g, area, {})
    check(sorted(d) == list("123456") and {int(i) for i in d["3"]} <= {r["id"] for r in R.rows(3, part)}, f"{area}: its own tables ({len(d['3'])} of 3 stars)")
story.current_area_key = "PALDEA_AREA_TWO"
ev = {p["crystal"]: p for v in cr.values() for p in v if p.get("raid")}
check(len(ev) == 22 and all(st.roll_raid(p) == tuple(p["raid"]) for p in ev.values()), f"{len(ev)} in Area Zero with their own boss (the other version's)")
m = mk(1006); m.level = 75; R.dress(m, 5, "PALDEA_AREA_ZERO_DEPTHS", game=g)
check(m.moves and all(x in MV for x in m.moves) and R.hp_mult(m) >= 6, f"Iron Valiant: {m.moves}, HP x{R.hp_mult(m)}")


def raid(star, pid, lead=6, lv=100):
    story.current_area_key = "PALDEA_AREA_TWO"
    story.player_team = [mk(lead), mk(9)]
    for p in story.player_team:
        p.level = lv; p.current_hp = p.get_max_hp()
    boss = mk(pid)
    boss.raid_stage, boss.raid_star, boss.raid_kind, boss.tera_type, boss._story_tera = 2, star, "tera", "WATER", True
    boss.level = {1: 12, 2: 20, 3: 35, 4: 45, 5: 75, 6: 90}[star]
    boss.tera_crystal = item["crystal"]
    R.dress(boss, star, "PALDEA_AREA_TWO")
    boss.current_hp = boss.get_max_hp()
    b = WildBattleState(g, boss, "PALDEA_AREA_TWO", is_boss_battle=True)
    b.no_switch = "One each"
    b.raid_allies = st.raid_allies(boss.level)
    g.change_state(b); settle(5); b = getattr(g.current_state, "next_state", None) or b; g.current_state = b
    drive(b)
    return b


def turn(b, right=True):
    b.phase = "MENU"
    b.resolve_turn(right)
    return " ".join(drive(b, 3000))


print("2) the boss")
five = next(r for r in R.rows(5) if r["shield_hp"] and any(a[1] == 3 for a in r["acts"]) and r["id"] < 1000)
b = raid(5, five["id"])
row = b.opponent_pokemon.tera_row
check(b.opponent_pokemon.moves == row["moves"] and b.opp_max_hp == b.opponent_pokemon.get_max_hp() * R.hp_mult(b.opponent_pokemon) and b.opp_hp_mult == 7,
      f"{b.opponent_pokemon.display_name}: its own moves {row['moves']}, HP x{b.opp_hp_mult}")
check(R.hp_mult(raid(1, R.rows(1)[0]["id"]).opponent_pokemon) == 2, "a 1-star boss: HP x2")

print("3) the shield")
b = raid(5, five["id"])
S = R.state(b)
S["acts"] = []
b.opponent_hp = b.opponent_pokemon.current_hp = int(b.opp_max_hp * row["shield_hp"] / 100) - 1
R.turn_end(b)
check(S["shield"] == int(b.opp_max_hp * R.SHIELD), f"up at {row['shield_hp']}% HP")
mon, ln = b.player_pokemon, []
fire, full = {"type": "FIRE"}, 100
check(R.hit(b, mon, fire, full, ln) == five["through"], f"{five['through']}% of a hit gets through")
mon._tera_types, mon.tera_type = ["FIRE"], "FIRE"
check(R.hit(b, mon, fire, full, ln) == row["through_tera"] and R.hit(b, mon, {"type": "FLYING"}, full, ln) == row["through_other"],
      f"Terastallized: {row['through_other']}%, {row['through_tera']}% of its own type")
S["shield"] = 500
check(R.blocks(b, dict(MV["THUNDER-WAVE"])) and not R.blocks(b, dict(MV["SWORDS-DANCE"])), "status moves don't reach it; yours on yourself do")
del mon._tera_types
S["shield"] = 5
check(R.hit(b, mon, fire, full, ln) == 20 and "shattered" in ln[-1] and R.hit(b, mon, fire, full, ln) == 100, "it shatters, and full hits land again")

print("4) turns as they're played")
b = raid(5, five["id"], lv=80); S = R.state(b); t0 = S["time"]; h0 = b.opponent_hp
b.chosen_move = next(m for m in b.player_pokemon.moves if MV[m]["power"])
said = turn(b)
check(S["time"] <= t0 - 1 and b.opponent_hp < h0 and b.phase == "MENU", f"a turn: time {t0} -> {S['time']}, the boss {h0} -> {b.opponent_hp} HP ({b.phase})")
S["acts"] = [[2, 3, 100, row["moves"][0]]]
b.player_pokemon.current_hp = b.player_hp = b.player_max_hp
said = turn(b)
check("moving again" in said and said.upper().count("FOE " + b.opponent_pokemon.display_name.upper() + " USED") >= 2 or "FAINTED" in said.upper(), f"its extra move: {said[-200:]}")
S["acts"] = []; t0 = S["time"]
b.player_hp = b.player_pokemon.current_hp = 1
msgs = []
check(b._raid_ko_back(b.player_pokemon, msgs) and b.player_hp == b.player_pokemon.get_max_hp() and S["time"] == t0 - R.KO_TIME, f"knocked out: {msgs}")
b.draw(); pygame.image.save(g.screen, "dev/checks/out/paldea_raid.png")

print("5) cheers")
check(any("CHEER" in x[0] for x in R.menu_buttons(b)), "the CHEER button")
b.phase = "MENU"; R.open_cheers(b); b.draw(); pygame.image.save(g.screen, "dev/checks/out/paldea_raid_cheers.png")
check(len(b.move_buttons) == 4, "three cheers and BACK")
R._pick(b, "atk"); check(b.phase == "BATTLE", "a question first, as for a move")
said = turn(b)
check("Go all out" in said and S["cheers"] == 2 and S["atk"] == R.CHEER_TURNS, f"attack for {S['atk']} more turns")
S["shield"] = None
check(R.hit(b, b.player_pokemon, fire, 100, []) == 150, "hits land half as hard again")
b.opponent_hp = b.opponent_pokemon.current_hp = b.opp_max_hp
b._tera_cheer = "def"; turn(b); check(S["def"] == 3 and R.guard(b, 90) == 60, f"defence the same ({S['def']}, {R.guard(b, 90)})")
b.player_hp = b.player_pokemon.current_hp = 5; R.cheer(b, "heal", True); check(b.player_hp > 5 and S["cheers"] == 0 and not R.menu_buttons(b), f"healed to {b.player_hp}; none left")

from src.coop import raid as CO
S["shield"], S["atk"], h0 = 10 ** 6, 0, b.opponent_hp
ln = CO.human_attack(b, "Misty", mk(6), {"move": "FLAMETHROWER", "right": True}); d1 = h0 - b.opponent_hp
S["shield"] = None; CO.human_attack(b, "Misty", mk(6), {"move": "FLAMETHROWER", "right": True}); d2 = h0 - d1 - b.opponent_hp
check(0 < d1 < d2, f"a friend's hit in co-op meets the shield too: {d1}, then {d2} without it")

print("6) time's up")
b = raid(3, R.rows(3)[0]["id"], lv=20); S = R.state(b); S["time"] = 1; lost = dict(story.inventory); F.pop(R.FLAG, None)
S["acts"] = []; b.chosen_move = b.player_pokemon.moves[0]; b.opponent_hp = b.opp_max_hp
b.phase = "MENU"; b.resolve_turn(False)
for _ in range(3000):
    if g.current_state is not b: break
    if b.dialogue_box.visible: b.dialogue_box.is_finished = True
    if b.phase == "MESSAGE" and b.dialogue_box.callback:
        cb = b.dialogue_box.callback; b.dialogue_box.callback = None; cb()
    b.feedback_timer = 0; b.update()
check(S["over"] and g.current_state is not b and R.condition(story, item["crystal"]), "blown out, back on the map; the crystal still shines")

print("7) won")
b = raid(5, five["id"]); S = R.state(b)
story.inventory, F[LP.MATS_FLAG] = {}, {}
b.opponent_hp = b.opponent_pokemon.current_hp = 0
back = []
check(R.pay(b, lambda: back.append(1)), "the rewards come first"); check(not R.pay(b, lambda: None), "once")
shards = {k: n for k, n in story.inventory.items() if k.endswith("_TERA_SHARD")}
check(set(shards) == {"WATER_TERA_SHARD"} and LP.materials(story), f"{dict(story.inventory)}; {LP.materials(story)}")
check(not R.condition(story, item["crystal"]), "the crystal is dark")
F[R.FLAG]["day"] = "2026-01-01"; check(R.condition(story, item["crystal"]), "and lit again the next day")
c = b._raid_catch_to_party_pokemon(b.opponent_pokemon)
check(c.level == 75 and c.tera_type == "WATER" and c.moves == row["moves"], f"caught: Lv {c.level}, Tera {c.tera_type}, {c.moves}")
F.pop(R.FLAG, None)
check(R.visit(story, item) and not R.visit(story, item), "League Points the first time you touch a crystal each day")
print(f"##### {len(fails)} failures")
