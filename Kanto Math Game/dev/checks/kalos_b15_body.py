# Kalos Batch 15 (12-01): X's parked features - Sky Battles (src/world/sky_battle.py: X's eligible Pokemon and banned moves,
# the fourteen Sky Trainers where X stands them, wingsuit pictures and sheets from Jordan) and Inverse Battles (Inver's
# house on Route 18: every matchup turned over, once a day, his reward by how you battled). Glue after harness_head.py:
#   bash dev/checks/run.sh kalos_b15
import datetime
import json
from src.states.overworld import CityState, PlayState   # noqa: F401 (unova_lib's town() / walked() use them)

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


g.live3d_headless = True; g.dungeon_routes = True; g.walk_towns = True; g.player_character = "calem"
said = []
BATTLES = ("TrainerIntroState", "TrainerBattleState", "DoubleBattleState")
exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())
from src.pokemon.mechanics import TypeAdvantage
from src.states.overworld.common import _run_story_event
from src.world import sky_battle, kalos_story
flags = story.story_flags
story.starting_region = "KALOS"
story.badges["KALOS"] = ["BUG", "CLIFF", "RUMBLE", "PLANT", "VOLTAGE", "FAIRY", "PSYCHIC"]
flags.update({"received_starter_kalos": True, "kalos_version": "X"})
_tm = json.load(open("assets/data/town_maps.json", encoding="utf-8"))


def opts(m):
    for o in m.get("people") or []:
        for c in (o if isinstance(o, list) else [o]):
            if isinstance(c, dict):
                yield c


def sky_opt(area, text):
    return next(c for c in opts(_tm[area]) if str(c.get("text", "")).rstrip() == text and (c.get("event") or {}).get("sky"))


def run(ev):
    said.clear()
    _run_story_event(g.current_state, ev, lambda c: True, lambda lines: said.extend(lines))
    settle(60)


def mon(pid, lv, moves=None):
    p = mk(pid)
    p.level = lv
    p.current_hp = p.get_max_hp()
    if moves:
        p.moves = list(moves)
    return p


def battle_of(cur):
    b = getattr(cur, "next_state", None) or cur
    if g.current_state is not b:
        g.change_state(b); settle(2)
    return b


print("1) Inverse Battles: the type chart turned over")
chart = TypeAdvantage(g.loader.area_data.get("TYPE_CHART", {}))
TypeAdvantage.inverse = True
inv = (chart.get_multiplier("WATER", ["FIRE"]), chart.get_multiplier("GROUND", ["FLYING"]),
       chart.get_multiplier("NORMAL", ["GHOST"]), chart.get_multiplier("FIRE", ["WATER"]), chart.get_multiplier("NORMAL", ["NORMAL"]))
TypeAdvantage.inverse = False
check(inv == (0.5, 2.0, 2.0, 2.0, 1.0), f"super effective now resisted, resisted and immune now super effective ({inv})")
check(chart.get_multiplier("WATER", ["FIRE"]) == 2.0, "and back to normal outside one")
check(kalos_story.inver_reward(0)[1] == "ORAN_BERRY" and kalos_story.inver_reward(2)[1] == "SITRUS_BERRY"
      and kalos_story.inver_reward(5)[1] in kalos_story.INVER_TYPE_BERRIES and kalos_story.inver_reward(8)[1] in kalos_story.INVER_STONES
      and kalos_story.inver_reward(12)[1] == "RARE_CANDY", "Inver's rewards by score, as X's")

print("2) Inver's house on Route 18")
story.player_team = [mon(658, 60), mon(6, 60)]
inver = next(c for c in opts(_tm["KALOS_ROUTE_18"]["rooms"]["inverse"]) if str(c.get("text", "")).startswith("Psychic Inver"))
walked("KALOS_ROUTE_18", (44, 21))
run(inver["event"])
cur = until(BATTLES, 800)
b = battle_of(cur)
check(b.battle_options.get("inverse") and len(b.opponent_team) == 3
      and all(p.id in [i for i, _x in kalos_story.INVER_POOL] for p in b.opponent_team),
      f"an Inverse Battle: three of Inver's pool ({team_of(b)})")
check(TypeAdvantage.inverse, "the chart is turned over while it's on")
b.inverse_score = 8
win(b)
check(not TypeAdvantage.inverse, "and back once it's over")
due = flags.get(kalos_story.INVER_DUE) or {}
check(due.get("item") in kalos_story.INVER_STONES and due.get("n") == 3, f"a score of 8, none fainted: three evolution stones due ({due})")
walked("KALOS_ROUTE_18", (44, 21))
before = sum(story.inventory.get(s, 0) for s in kalos_story.INVER_STONES)
run(inver["event"])
check(sum(story.inventory.get(s, 0) for s in kalos_story.INVER_STONES) == before + 3 and "perfectly" in heard(), f"his reward ({said[:2]})")
run(inver["event"])
check("tomorrow" in heard() and type(g.current_state).__name__ not in BATTLES, "once a day: come back tomorrow")
flags[kalos_story.INVER_DAY] = (datetime.date.today() - datetime.timedelta(days=1)).isoformat()
run(inver["event"])
cur = until(BATTLES, 800)
check(type(cur).__name__ in BATTLES, "the next day, another")
lb = battle_of(cur)
lb.player_won = False
lb.exit_battle(lost=True); settle(200)
check(flags.get(kalos_story.INVER_DAY) != datetime.date.today().isoformat(), "lost: the day isn't used up")
walked("KALOS_ROUTE_18", (44, 21))
run(inver["event"])
cur = until(BATTLES, 800)
check(type(cur).__name__ in BATTLES, "so try again the same day")
win(battle_of(cur))
check(flags.get(kalos_story.INVER_DAY) == datetime.date.today().isoformat(), "a win uses it up")
flags.pop(kalos_story.INVER_DUE, None)

print("3) Sky Battles: who can fly")
check(all(sky_battle.eligible(g, mk(p)) for p in (18, 663, 6, 93, 666)) and not any(sky_battle.eligible(g, mk(p)) for p in (16, 94, 701, 661, 25)),
      "Pidgeot, Talonflame, Charizard, Haunter, Vivillon fly; Pidgey, Gengar, Hawlucha, Fletchling, Pikachu don't (X's list)")
check(sky_battle.banned("Earthquake") and sky_battle.banned("SURF") and sky_battle.banned("body slam") and not sky_battle.banned("FLY"),
      "the moves that can't be used up there")
sky = [c for m in _tm.values() for c in opts(m) if (c.get("event") or {}).get("sky")]
check(len(sky) == 14 and all(c["_look"].startswith("sheet:kx_sky_trainer_") and c["event"]["sky"]["sprite"].startswith("sky_trainer_") for c in sky),
      f"all fourteen Sky Trainers stand where X has them, in their wingsuits ({len(sky)})")

print("4) A Sky Battle on Route 9")
orion = sky_opt("KALOS_ROUTE_9", "Sky Trainer Orion")
story.player_team = [mon(4, 30), mon(25, 30)]
walked("KALOS_ROUTE_9", (20, 20))
run(orion["event"])
check(type(g.current_state).__name__ not in BATTLES and "fly or float" in heard(), f"none of yours can fly: Orion says so ({said[:1]})")
p18 = mon(18, 30, ["GUST", "SURF", "QUICK-ATTACK"])
story.player_team = [mon(4, 30), p18, mon(25, 30)]
run(orion["event"])
cur = until(BATTLES, 800)
b = battle_of(cur)
check(b.battle_options.get("sky") and (166, 21) in team_of(b), f"a Sky Battle with X's Ledian ({team_of(b)})")
check(story.player_team == [p18], "only your Pokemon that can fly take part")
mv = b._battle_moves(b.player_pokemon)
check("SURF" not in mv and "GUST" in mv, f"Surf can't be used up there ({mv})")
win(b)
check(flags.get("xy_sky_orion") and len(story.player_team) == 3, "Orion beaten; your whole team back after")

print("5) Out of flyers is no white-out")
anila = sky_opt("KALOS_ROUTE_17", "Sky Trainer Anila")
walked("KALOS_ROUTE_17", (20, 20))
run(anila["event"])
cur = until(BATTLES, 800)
b = battle_of(cur)
p18.current_hp = 0
check(b._sky_soft_loss(), "your flyers down, others still able")
b.trigger_outro(False)
check("whited out" not in " ".join(b.dialogue_box.text_lines), "no white-out")
b.exit_battle(lost=True)
check(len(story.player_team) == 3 and not flags.get("xy_sky_anila"), "your team back, Anila still to beat")

print("6) Friseur Furfrou: the nine trims")
import os
from src.world import friend_safari
fm = g.loader.area_data.get("FORM_MAP", {})
trims = [k for k, _n, _s in kalos_story.TRIMS]
ids = {fm[k]["form"]: int(k) for k in fm if fm[k].get("id") == 676}
art = all(os.path.exists(f"assets/graphics/sprites/pokemon/{d}{ids[t]}.png") for t in trims for d in ("", "back/", "shiny/", "back/shiny/"))
fol = all(os.path.exists(f"assets/graphics/dungeon/followers/{d}676_{t}.png") for t in trims for d in ("", "shiny/"))
check(set(trims) <= set(ids) and art and fol, f"all nine trims in battle (front and back, shiny too) and on the map ({len(ids)})")
furf = mon(676, 30)
story.player_team = [furf]
story.money = 2000
flags["xy_style"] = 0
from src.states.systems.pick_list import PickListState
walked("KALOS_ROUTE_9", (20, 20))
fr = next(c for c in opts(_tm["LUMIOSE_PLAZAS_SOUTH"]["rooms"]["friseur"]) if (c.get("event") or {}).get("groom"))
run(fr["event"])
pl = until(("PickListState",), 300)
labels = [l for l, _v in getattr(pl, "choices", [])]
check(type(pl).__name__ == "PickListState" and labels == ["HEART TRIM", "STAR TRIM", "DIAMOND TRIM", "NATURAL LOOK"],
      f"style 0: Heart, Star, Diamond (and its natural look) ({labels})")
pl.pick("heart"); settle(40)
fu = story.player_team[0]
check(fu.form == "heart" and story.money == 1500 and fu.counters.get("trim_until", 0) > datetime.date.today().toordinal(),
      f"a Heart Trim for $500, for five days ({fu.form}, ${story.money})")
flags["xy_style"] = 60
run(fr["event"])
pl = until(("PickListState",), 300)
check(len(getattr(pl, "choices", [])) == 10, "at 50 style, all nine")
pl.pick(None); settle(20)
rec = story._pokemon_record(story.player_team[0])
rec["counters"] = dict(rec["counters"], trim_until=datetime.date.today().toordinal() - 1)
check(story._load_pokemon(rec, g.loader).form == "normal", "five days on, it grows back")

print("7) The Friend Safari: three friends a day")
sf = friend_safari.today()
check(len(sf) == 3 and len({s["type"] for s in sf}) == 3 and sf == friend_safari.today()
      and all(len(s["mons"]) == 3 for s in sf), f"three friends' Safaris today, the same all day ({[s['type'] for s in sf]})")
check(friend_safari.today(datetime.date.today() + datetime.timedelta(days=1)) != sf, "others tomorrow")
lobby = _tm["KILOUDE_CITY"]["rooms"].get("safari")
rc = next(c for c in opts(lobby) if (c.get("event") or {}).get("safari"))
walked("KALOS_ROUTE_9", (20, 20))
run(rc["event"])
pl = until(("PickListState",), 300)
check([l for l, _v in pl.choices] == [s["label"] for s in sf], "the receptionist offers today's three")
pl.pick(1)
st = until(("PlayState", "DungeonState"), 900); settle(60)
check(story.current_area_key == "FRIEND_SAFARI", f"into the Safari's field ({story.current_area_key})")
import random as _rnd
got = [g.current_state._from_wild_tables(_rnd.Random(i)) for i in range(12)]
got = [p for p in got if p is not None]
check(got and all(p.id in sf[1]["mons"] and p.level == 30 for p in got)
      and all(sum(1 for v in p.ivs.values() if v == 31) >= 2 for p in got),
      f"its three, all Lv. 30, two perfect IVs ({sorted({p.id for p in got})} of {sf[1]['mons']})")

print("8) Ribbons and the IV Judge")
from src.world import sinnoh_gifts
wd = datetime.date.today().weekday()
town = {0: "AMBRETTE_TOWN", 1: "CAMPHRIER_TOWN", 2: "GEOSENGE_TOWN", 3: "COUMARINE_CITY", 4: "COURIWAY_TOWN", 5: "CYLLAGE_CITY", 6: "COUMARINE_CITY"}
tour = [c for d, k in town.items() for c in opts(_tm[k]["rooms"]["hotel_2f"]) if (c.get("event") or {}).get("ribbon") == d]
check(len(tour) == 7 and all(c["condition"] == ["world:kalos_story:weekday:%d" % c["event"]["ribbon"]] for c in tour),
      "a Tourist in each town's hotel on her own day (seven)")
check(kalos_story.condition(story, "weekday:%d" % wd) and not kalos_story.condition(story, "weekday:%d" % ((wd + 1) % 7)), "only on her day")
lead = mon(25, 40)
story.player_team = [lead]
today_t = next(c for c in tour if c["event"]["ribbon"] == wd)
run(today_t["event"])
check(sinnoh_gifts.WEEKDAY[wd] in lead.ribbons, f"today's {sinnoh_gifts.WEEKDAY[wd].title()} Ribbon for your lead ({lead.ribbons})")
eff = next(c for c in opts(_tm["LAVERRE_CITY"]["rooms"]["fan_club"]) if (c.get("event") or {}).get("ribbon") == "effort")
run(eff["event"])
check("EFFORT" not in lead.ribbons, "no Effort Ribbon before its effort points are full")
lead.evs = {"HP": 252, "ATTACK": 252, "SPEED": 6}
run(eff["event"])
check("EFFORT" in lead.ribbons, "the Effort Ribbon at 510")
fp = next(c for c in opts(_tm["SHALOUR_CITY"]["rooms"]["house_far"]) if (c.get("event") or {}).get("ribbon") == "footprint")
lead.caught_level = 5
run(fp["event"])
check("FOOTPRINT" in lead.ribbons, "the Footprint Ribbon: 35 levels since you met it")
jd = next(c for c in opts(_tm["KILOUDE_CITY"]["rooms"]["center"]) if c.get("text") == "The Judge")
lead.ivs = {"HP": 31, "ATTACK": 20, "DEFENSE": 20, "SPATK": 20, "SPDEF": 20, "SPEED": 20}
run(jd["event"])
check("relatively superior" in heard() and "HP" in heard() and "can't be beat" in heard(), f"the Judge rates its IVs ({said[-2:]})")

print("9) The Mountain Dex, the Mega Ring, the Berry stall")
dex = story.get_region_start("KALOS")["dex_list"]
mtn = dex[kalos_story.MOUNTAIN_FROM:]
check(len(mtn) == 151 and mtn[0] != 146, f"the Mountain Kalos Pokedex: X's 151 ({len(mtn)})")
mons_opt = next(c for o in _tm["DENDEMILLE_TOWN"]["rooms"]["house_dex"]["people"] for c in (o if isinstance(o, list) else [o])
                if isinstance(c, dict) and (c.get("event") or {}).get("gift_item", {}).get("SHELL_BELL"))
check(mons_opt["condition"] == ["world:kalos_story:mountain_seen:70"], "Dendemille's Monsieur: a Shell Bell at 70 seen")
seen0 = list(g.data.data.get("seen_pokemon", []) or [])
have = set(kalos_story.mountain_seen(story))   # (what the save has already seen or caught)
more = [p for p in mtn if p not in have]
g.data.data["seen_pokemon"] = seen0 + more[:69 - len(have)]
c69 = kalos_story.condition(story, "mountain_seen:70")
g.data.data["seen_pokemon"] = seen0 + more[:70 - len(have)]
check(not c69 and kalos_story.condition(story, "mountain_seen:70"), "69 seen: not yet; 70: yes")
g.data.data["seen_pokemon"] = seen0
syc = next(c for c in opts(_tm["ANISTAR_CITY"]["rooms"]["sundial"]) if (c.get("event") or {}).get("flag") == "xy_mega_ring_power")
gl = []
def _walk(o):
    if isinstance(o, list):
        [_walk(v) for v in o]
    elif isinstance(o, dict):
        if o.get("text") == "Something sparkling" and "xy_mega_ring_power" in (o.get("condition") or []):
            gl.append(o)
        [_walk(v) for v in o.values() if isinstance(v, (dict, list))]
_walk(_tm)
check(syc["condition"] == ["beat_kalos_champion"] and len(gl) >= 8,
      f"after the League Sycamore powers up your Mega Ring at the sundial; the post-game Mega Stones wait for it ({len(gl)})")
stall = next(c for c in opts(_tm["COUMARINE_CITY"]) if (c.get("event") or {}).get("daily_gift", {}).get("key") == "xy_berry_stall")
before = sum(story.inventory.get(b, 0) for b in stall["event"]["daily_gift"]["items"])
run(stall["event"])
run(stall["event"])
check(sum(story.inventory.get(b, 0) for b in stall["event"]["daily_gift"]["items"]) == before + 1 and "empty" in heard(),
      "Coumarine's stall: one Berry a day")

print("10) The Battle Test")
from src.world import battle_test, battle_points
flags["beat_kalos_champion"] = True
story.player_team = [mon(6, 70), mon(9, 70), mon(3, 70)]
bt = next(c for o in _tm["LUMIOSE_NORTH_EAST"]["rooms"]["institute"]["people"] for c in (o if isinstance(o, list) else [o])
          if isinstance(c, dict) and (c.get("event") or {}).get("battle_test"))
check(bt["condition"] in (["beat_kalos_champion"], ["beat_kalos_champion", "not:world:kalos_story:za_mode"]),
      "the receptionist's Battle Test after the League (not while Z-A is played)")
bp0 = battle_points.bp(story)
walked("KALOS_ROUTE_9", (20, 20))
run(bt["event"])
pl = until(("PickListState",), 300)
pl.pick("single")
rounds = []
for r in range(5):
    cur = until(BATTLES, 800)
    b = battle_of(cur)
    rounds.append((b.facility or {}).get("round"))
    check(b.battle_options.get("level_cap") == 50 and all(p.level == 50 for p in b.opponent_team), f"battle {r + 1}: everyone at Lv. 50") if r == 0 else None
    win(b)
settle(100)
check(rounds == [0, 1, 2, 3, 4], f"five battles in a row ({rounds})")
best = (flags.get(battle_test.FLAG) or {}).get("single", 0)
check(best >= 5000 and battle_points.bp(story) > bp0 and battle_test.rank(best)[1] in ("Elite", "Master"),
      f"scored, ranked, BP and an item ({best} points, {battle_test.rank(best)[1]}, +{battle_points.bp(story) - bp0} BP)")

print("11) Berries: planting and blending")
import time as _time
import random as _rand
from src.world import berry_farm as bf
bfr = _tm["KALOS_ROUTE_7"]["rooms"]["berry_fields"]
plot_opts = [o for o in bfr["people"] if isinstance(o, list) and any(isinstance(c, dict) and c.get("text") == "Berry plot" for c in o)]
check(len(plot_opts) == 36 and all(len(o) == 4 for o in plot_opts), f"36 plots on the fields' beds, each showing its stage ({len(plot_opts)})")
plot0 = plot_opts[0][-1]["event"]
story.inventory["ORAN_BERRY"] = 3
run(plot0)
pl = until(("PickListState",), 300)
pl.pick("ORAN_BERRY"); settle(30)
check(bf.stage(story, 0) == "sprout" and story.inventory["ORAN_BERRY"] == 2 and kalos_story.condition(story, "plot:0:sprout"),
      "plant an Oran Berry: a sprout")
pp = bf.plots(story)["0"]
pp["planted"] -= 10 * 3600; pp["tick"] = pp["planted"]
pp["weeds"] = True; pp["pest"] = False
story.inventory["SPRINKLOTAD"] = 1   # (watering needs the Sprinklotad, the fields' owner's gift: 12-01)
_rnd = bf.random   # (12-01: the 10 hours ticked can roll a bug onto the plot at random, which turned this step into
bf.random = type("NoRoll", (), {"random": staticmethod(lambda: 0.99)})   #  a bug battle once other suites' merge changed
run(plot0)   #  the draws - no rolls for this step; the pest has its own check)
bf.random = _rnd
check(pp["care"] == 2 and not pp["weeds"] and "watered" in heard(), f"weeds pulled and watered ({pp['care']} care)")
pp["planted"] -= 15 * 3600
before = story.inventory.get("ORAN_BERRY", 0)
run(plot0)
got = story.inventory.get("ORAN_BERRY", 0) - before
check(bf.stage(story, 0) == "empty" and 4 <= got <= 15 and "picked" in heard(), f"a day on, ripe: {got} Oran Berries picked")
story.inventory.update({"ORAN_BERRY": 2, "PECHA_BERRY": 2})
now = _time.time()
bf.plant(story, 1, "ORAN_BERRY", now=now - 30 * 3600); bf.plant(story, 2, "PECHA_BERRY", now=now - 30 * 3600)
class _R:
    def random(self):
        return 0.0
hv = bf.harvest(story, 1, now=now, rng=_R())
check(hv and ("QUALOT_BERRY", 1) in hv, f"Oran beside Pecha: a Qualot Berry (X's mutation) ({hv})")
story.inventory.update({"CHERI_BERRY": 3})
check(bf.compost(story, ["CHERI_BERRY"] * 3) == "SURPRISE_MULCH" and story.inventory.get("SURPRISE_MULCH") == 3, "three of a colour: Surprise Mulch")
check(bf.blend("ORAN", "ORAN") == ("Blue Juice", "ev:SPATK", 4) and bf.blend("CHERI", "LEPPA") == ("Red Juice", "ev:ATTACK", 8)
      and bf.blend("CHERI", "ORAN") == ("Colorful Shake", "friend", 12) and bf.blend("LANSAT", "STARF")[1:] == ("level", 3),
      "X's blends: EV juices, a Colorful Shake, a Rare Soda")
bl = next(c for o in _tm["LUMIOSE_PLAZAS"]["rooms"]["juice"]["people"] for c in (o if isinstance(o, list) else [o])
          if isinstance(c, dict) and (c.get("event") or {}).get("blend"))
sp = mon(25, 30)
sp.evs = {}
story.player_team = [sp]
story.inventory.update({"PECHA_BERRY": 2})
flags.pop("xy_blend_day", None)
run(bl["event"])
for pick in ("PECHA_BERRY", "PECHA_BERRY", 0):
    pl = until(("PickListState",), 300)
    pl.pick(pick); settle(20)
check(sp.evs.get("SPEED") == 4 and flags.get("xy_blend_day"), f"the Juice Shoppe blends two Pecha: Pink Juice, +4 Speed ({sp.evs})")

print(f"##### {len(fails)} failures")
