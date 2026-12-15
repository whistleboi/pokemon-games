# Hisui batch 9 (12-02, hisui-2): PLA's side requests the earlier batches didn't take - Vessa's wisps (request #22),
# the Unown search, and the rest from the game file's own text.
# Glue after harness_head.py:  bash dev/checks/run.sh hisui_b9
import json
from src.core.sprite_paths import char_sheet, char_at   # (a sheet wherever it is under characters/: ROADMAP_SPRITES 3a)
from src.states.overworld import CityState, PlayState   # noqa: F401 (unova_lib uses them)

fails = []
said = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())
g.live3d_headless = True; g.dungeon_routes = True; g.walk_towns = True
_tm = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
flags = story.story_flags
J = _tm["HISUI_JUBILIFE"]


def opts(m, text=None):
    return [c for o in m.get("people", []) for c in (o if isinstance(o, list) else [o])
            if isinstance(c, dict) and (text is None or c.get("text") == text)]


def every(pred):
    out = []
    for k, m in _tm.items():
        if not isinstance(m, dict):
            continue
        for mm in [m] + list((m.get("rooms") or {}).values()):
            out += [(k, c) for c in opts(mm) if isinstance(c.get("event"), dict) and pred(c["event"])]
    return out


def ev(m, flag):
    return next((c for c in opts(m) if (c.get("event") or {}).get("flag") == flag), None)


def _holds(x):
    neg = x.startswith("not:")
    k = x[4:] if neg else x
    v = story.special_condition(k)
    v = bool(flags.get(k)) if v is None else bool(v)
    return v != neg


def live(c):
    return c is not None and all(_holds(x) for x in c.get("condition") or [])


class _St:
    game = g


for _f in ("received_starter_hisui", "hi_credits", "beat_hisui_champion", "move_offer_hisui"):
    flags[_f] = True
story.badges["HISUI"] = ["STAR_%d" % i for i in range(1, 11)]
from src.world import hisui_collect as HC

print("1) Vessa's wisps (request #22)")
CO = g.loader.area_data.get("HISUI_COLLECT", {})
wisps = every(lambda e: e.get("world") == "hisui_collect" and e.get("wisp"))
check(len(CO.get("wisps", [])) == 108 and len({c["event"]["wisp"] for _k, c in wisps}) == 107,
      f"the file's 107 wisps on the maps, and the last one (MKRG_ID_LAST) ({len(wisps)})")
vs = [c for c in opts(J, "Vessa")]
check(len(vs) == 2 and "time:night" in vs[0]["condition"] and vs[0]["event"].get("gift_item") == {"ODD_KEYSTONE": 1},
      "Vessa in Jubilife at night: the Odd Keystone")
for k in [k for k in flags if k.startswith(("hi_wisp", "hi_vessa", "hi_unown", "hi_spiritomb", "hi_odd"))]:
    del flags[k]
check(not HC.condition(story, "wisp:1"), "no wisps seen without the Odd Keystone")
flags["hi_odd_keystone"] = True
check(HC.condition(story, "wisp:1"), "with it, they show")
heard = []
for n in range(1, 41):
    HC.event(_St(), {"world": "hisui_collect", "wisp": n}, [], heard.append)
check(HC.found(story) == 40 and "(40 of 107)" in heard[-1][-1], "each wisp drawn in, counted")
s0 = {k: story.inventory.get(k, 0) for k in ("OVAL_STONE", "RARE_CANDY", "SEED_OF_MASTERY", "DUSK_STONE", "EXP_CANDY_L")}
HC.event(_St(), {"world": "hisui_collect", "vessa": True}, [], heard.append)
check(all(story.inventory.get(k, 0) == s0[k] + 1 for k in s0) and flags.get("hi_vessa_prizes") == 5,
      "Vessa's prizes at 40 wisps: PLA's five (Oval Stone, Rare Candy, Seed of Mastery, Dusk Stone, Exp. Candy L)")
for n in range(41, 108):
    HC.event(_St(), {"world": "hisui_collect", "wisp": n}, [], heard.append)
HC.event(_St(), {"world": "hisui_collect", "vessa": True}, [], heard.append)
check(flags.get("hi_wisps_all") and "Shrouded Ruins" in " ".join(heard[-1]), "all 107: Vessa sends you to the Shrouded Ruins")
last = [(k, c) for k, c in every(lambda e: e.get("seal") or e.get("spiritomb"))]
check(len(last) == 2 and last[0][0] == last[1][0], f"the last wisp's spot: Vessa, then the strange presence ({last and last[0][0]})")
HC.event(_St(), {"world": "hisui_collect", "seal": True}, [], heard.append)
check(flags.get("hi_wisps_sealed") and "strange Pokemon" in heard[-1][-1], "the seal: the Odd Keystone gone, something stirs")

print("2) the Unown search")
un = every(lambda e: e.get("world") == "hisui_collect" and e.get("unown"))
letters = sorted(c["event"]["unown"] for _k, c in un)
check(len(un) == 28 and set(letters) == set("abcdefghijklmnopqrstuvwxyz!?"), "the file's 28 Unown spots, A-Z, ! and ?")
lav = ev(J, "hi_unown_prize")
check(lav is not None and not live(lav), "Laventon's Unown prize waits on all 28")

print("3) in the game: a wisp, an Unown, Spiritomb")
k, c = next((k, c) for k, c in un if c["event"]["unown"] == "q")
x, y = c["event"]["at"]
st = walked(k, (x, y + 1)) if _tm[k].get("art") and k != "HISUI_JUBILIFE" else None
if st is not None:
    HC.event(st, c["event"], [], lambda ls: said.extend(ls))
    enc = getattr(st, "encounter", None)
    _pl = getattr(enc, "payload", None)
    check(enc is not None and int(_pl.id) == 201 and (str(getattr(_pl, "form", "")).lower() == "q"
                                                     or str(getattr(_pl, "name", "")).upper().startswith("Q "))
          and flags.get("hi_unown_q"), f"walking up to the Q spot on {k}: a Q Unown ({_pl and (_pl.name, _pl.form)})")
k, c = last[1]
x, y = c["event"]["at"]
st = walked(k, (x, y + 1))
HC.event(st, c["event"], [], lambda ls: said.extend(ls))
enc = getattr(st, "encounter", None)
check(enc is not None and int(enc.payload.id) == 442 and enc.payload.level == HC.SPIRITOMB_LV and flags.get("hi_spiritomb_met"),
      f"Spiritomb at the Shrouded Ruins, Lv. {HC.SPIRITOMB_LV}")
for n in range(1, 29):
    flags["hi_unown_" + "abcdefghijklmnopqrstuvwxyz!?"[n - 1]] = True
check(live(lav), "all 28 Unown: Laventon's prize")

print("4) the side requests (the game's shown numbers; src/world/hisui_requests.py)")
import re as _re
from src.world import hisui_requests as HR
asks = {int(_re.findall(r"\d+", c["event"]["flag"])[0]): (k, c) for k, c in every(
    lambda e: str(e.get("flag", "")).startswith("hi_rq") and str(e.get("flag", "")).endswith("_task"))}
WAIT = set()   # (all built: Jordan 12-02's picks)
BUILT = {15, 22, 47, 79, 92, 93}   # (earlier: the balloon races, the wisps, Shaymin, Darkrai)
check(set(asks) | BUILT | WAIT == set(range(1, 95)), f"requests 1-94: {len(asks)} here, the rest built before or waiting"
      f" ({sorted(set(range(1, 95)) - set(asks) - BUILT - WAIT)})")
done = {int(_re.findall(r"\d+", c["event"]["flag"])[0]) for k, c in every(
    lambda e: str(e.get("flag", "")).startswith("hi_rq") and str(e.get("flag", "")).endswith("_done"))}
check(set(asks) <= done, f"every request has its finish ({sorted(set(asks) - done)})")
k, c = asks[3]
check(k == "HISUI_JUBILIFE" and f"{W_}rank:1" in c["condition"] if (W_ := "world:hisui_story:") else False,
      "#3 Toshi in Jubilife, from one star")
team0 = list(story.player_team)
from src.pokemon.data import Pokemon
def _mon(sid, lv=20):
    p = Pokemon(g.loader.fetch_specific(sid), g.assets, size_mult=3.125); p.level = lv; return p
story.player_team[:] = [_mon(25), _mon(265)]
flags["hi_rq1_task"] = True
heardq = []
HR.event(_St(), {"world": "hisui_requests", "give": 265, "flag": "hi_rq1_done", "gift": {"STAR_PIECE": 1},
                 "lines": ["Beauregard: A Wurmple!"]}, [], heardq.append)
check(flags.get("hi_rq1_done") and [p.id for p in story.player_team] == [25], "#1: the Wurmple handed over (never the last one)")
story.player_team[:] = [_mon(265)]
flags.pop("hi_rq1_done", None)
HR.event(_St(), {"world": "hisui_requests", "give": 265, "flag": "hi_rq1_done"}, [], heardq.append)
check(not flags.get("hi_rq1_done") and len(story.player_team) == 1, "...but not your only Pokemon")
story.balls_left = 7
HR.event(_St(), {"world": "hisui_requests", "take": {"POKE_BALLS": 5}, "flag": "hi_rq5_done", "gift": {"STARDUST": 1}},
         [], heardq.append)
check(story.balls_left == 2 and flags.get("hi_rq5_done") and HR.condition(story, "item:POKE_BALLS:2"),
      "#5: five Poke Balls from the ball count")
k, c = asks[35]
bt = [o for o in opts(_tm[k]) if (o.get("event") or {}).get("battle") and o["event"].get("flag") == "hi_rq35_won"]
check(bt and "party_only:417" in bt[0]["condition"], "#35: Ren's Ursaring, only with a lone Pachirisu")
fl = [o for o in opts(_tm[asks[83][0]]) if (o.get("event") or {}).get("flag") == "hi_rq83_done"]
check(fl and fl[0]["event"].get("gift_pokemon") == 2006, "#83: Keaka's Alolan Vulpix")
cg = [o for o in opts(_tm["ANCIENT_RETREAT"]) if (o.get("event") or {}).get("flag") == "hi_rq94_done"]
check(cg and cg[0]["event"].get("gift_item") == {"REVEAL_GLASS": 1}, "#94: Cogita's Reveal Glass for the four Forces")
sp = [(k2, o) for k2, o in every(lambda e: e.get("meet") == 77)]
k2, o = sp[0]
x, y = o["event"]["at"]
story.player_team[:] = team0
st = walked(k2, (x, y + 1))
HR.event(st, o["event"], [], lambda ls: said.extend(ls))
enc = getattr(st, "encounter", None)
check(enc is not None and int(enc.payload.id) == 77 and flags.get("hi_rq19_met"), f"#19: the peculiar Ponyta on {k2}")
k, c = asks[23]
ch = [o for o in opts(_tm[k]) if (o.get("event") or {}).get("flag") == "hi_rq23_done"]
check(ch and ch[0]["event"].get("take") == {"GRAIN_CAKE": 3} and "hi_store_wares_1" in ch[0]["event"].get("also_flags", []),
      "#23: three Grain Cakes (the Hisui session's shop goods) -> Choy's new wares (hi_store_wares_1)")

print("5) world events: a module that takes a flag or gift applies it itself (common.py hands world events straight on)")
HANDLED = {"hisui_requests": {"give", "take", "meet", "horde"}}
bad = []
for k, c in every(lambda e: e.get("world") in ("hisui_outbreaks", "hisui_training", "hisui_reverie", "hisui_collect",
                                              "hisui_requests")):
    e = c["event"]
    if e.get("gift_item") or (e.get("flag") and not (HANDLED.get(e["world"], set()) & set(e))):
        bad.append((k, c.get("text")))
check(not bad, f"no world event of hisui-2's leans on common.py's flag / gift_item ({bad[:3]})")
story.player_team[:] = [_mon(25), _mon(548)]
flags["hi_rq29_task"] = True
HR.event(_St(), {"world": "hisui_requests", "give": 548, "flag": "hi_rq29_done", "gift": {"STAR_PIECE": 1}}, [], heardq.append)
check(flags.get("hi_rq29_done") and "Star Piece" in " ".join(heardq[-1]), "a world event's flag and gift: set and given by the module")
story.player_team[:] = team0

print("6) Jordan's 12-02 picks: #62 is Turtwig; three Phione at once")
k, c = asks[62]
d62 = [o for o in opts(_tm[k]) if (o.get("event") or {}).get("flag") == "hi_rq62_done"]
check(d62 and "party_has:387" in d62[0]["condition"], "#62: Dagero's river photo - a Turtwig")
ph = every(lambda e: e.get("horde") == [489, 489, 489])
k, c = ph[0]
x, y = next((xx, yy) for yy, r in enumerate(_tm[k]["art"]) for xx, ch in enumerate(r) if ch == ".")
st = walked(k, (x, y))
heard3 = []
story.player_team[:] = [_mon(418, 50), _mon(458, 50), _mon(904, 50)]
flags["beat_hoenn_champion"] = True
HR.event(st, c["event"], [], heard3.append)
settle(60)
cur = g.current_state
foes = getattr(cur, "next_state", None) or cur
opp = [int(p.id) for p in (getattr(foes, "horde", None) or getattr(foes, "opponent_team", None) or [])]
check(type(foes).__name__ == "HordeBattleState" or "HordeBattleState" in type(cur).__name__ or opp.count(489) == 3,
      f"Seaside Hollow: three Phione at once - a horde battle ({type(cur).__name__}, {opp})")
story.player_team[:] = team0
fires = every(lambda e: e.get("douse"))
for k2 in [k2 for k2 in flags if k2.startswith("hi_fire_")] + ["hi_heatran_doused"]:
    flags.pop(k2, None)
heardf = []
for _k, c in fires:
    HR.event(_St(), c["event"], [], heardf.append)
story.current_area_key = "LAVA_DOME_SANCTUM"
hb = story.get_current_area_data().get("area_boss") or {}
check(len(fires) == 4 and all(k2 == "LAVA_DOME_SANCTUM" for k2, _c in fires) and flags.get("hi_heatran_doused")
      and hb.get("condition") == "hi_heatran_doused" and "last fire" in heardf[-1][-1],
      "Heatran's fire barrier: four fires put out with mud, then Heatran (Jordan 12-02)")
m = _mon(449); m.gender = "M"
f2 = _mon(449); f2.gender = "F"
story.player_team[:] = [m]
g1 = HR.condition(story, "gender:449:M") and not HR.condition(story, "gender:449:F")
story.player_team[:] = [m, f2]
k, c = asks[24]
d24 = [o for o in opts(_tm[k]) if (o.get("event") or {}).get("flag") == "hi_rq24_done"]
check(g1 and d24 and live(dict(d24[0], condition=[x for x in d24[0]["condition"] if "gender" in x])),
      "#24: a male AND a female Hippopotas (Jordan 12-02)")
w = _mon(422); e = _mon(422); e.form = "east"
story.player_team[:] = [w, e]
k, c = asks[45]
d45 = [o for o in opts(_tm[k]) if (o.get("event") or {}).get("flag") == "hi_rq45_done"]
check(d45 and live(dict(d45[0], condition=[x for x in d45[0]["condition"] if "form:" in x]))
      and (g.loader.area_data["STORY_PROGRESSION"]["GINKGO_LANDING"].get("alt_forms") or {}).get("weights", {}).get("422_east") == 1.0,
      "#45: West and East Sea Shellos; East Sea Shellos in the Coastlands (Jordan 12-02)")
story.player_team[:] = team0

print("7) the close-out's species gaps: space-time distortions, Cherubi, White-Striped Basculin (12-02)")
from src.world import hisui_distortions as HD
import datetime as _dt
DD = g.loader.area_data.get("HISUI_DISTORTIONS", {})
check(sorted(DD) == ["ha_area01", "ha_area02", "ha_area03", "ha_area04", "ha_area05"]
      and {"137", "81", "408", "410", "215"} <= {k for v in DD.values() for k in v["mons"]},
      "the file's distortions in every area: Porygon, Magnemite, Cranidos, Shieldon, Sneasel among them")
import random as _r9, time as _t9
flags.pop(HD.STATE, None)
t = HD.form(g, "ha_area01", _r9.Random(3), now=_t9.time() - 60)   # (12-14: timed as PLA's - formed a minute ago, open now)
n = t["spot"]
dk, dc = next((k2, c2) for k2, c2 in every(lambda e: e.get("world") == "hisui_distortions" and e.get("spot") == ["ha_area01", n]))
check(live(dc), f"a distortion opens at one of the Fieldlands' spots ({dk}, spot {n})")
x, y = dc["event"]["at"]
st = walked(dk, (x, y + 1))
HD.event(st, dc["event"], [], lambda ls: said.extend(ls))
enc = getattr(st, "encounter", None)
check(enc is not None and str(int(enc.payload.id)) in DD["ha_area01"]["mons"] and HD.is_open(g, "ha_area01", n),
      f"walking in: one of its Pokemon meets you ({getattr(getattr(enc, 'payload', None), 'name', None)})")
import os as _os9
from src.world import hisui_distortion_fx as _HFX   # (12-09: drawn from Legends: Arceus's own effect art, dev/builders/hisui_warp_fx.py)
_parts = ("shell_a", "shell_b", "fade", "sheen_a", "sheen_b", "ramp", "line", "mote", "grain", "glow", "inside", "spark")
check(all(_os9.path.exists("assets/graphics/hisui_fx/warp_%s.png" % p_) for p_ in _parts),
      "the distortion's parts are the game's own effect textures (assets/graphics/hisui_fx: %d)" % len(_parts))
_sc = pygame.Surface((640, 360)); _sc.fill((40, 120, 40))
_t0 = pygame.time.get_ticks()
_HFX._draw(st, _sc, lambda tx, ty: pygame.Rect(320 + (tx - x) * 20, 180 + (ty - y) * 20, 20, 20))
_px = pygame.surfarray.array3d(_sc)
check(_HFX._TEX.get("ramp") is not None and _HFX._TEX.get("inside") is not None and (_px != (40, 120, 40)).any(axis=2).mean() > 0.5,
      "standing in it: the game's shell over the view, the dome and its motes drawn (%.0f%% of the view, %d ms)"
      % (100 * (_px != (40, 120, 40)).any(axis=2).mean(), pygame.time.get_ticks() - _t0))
ch = every(lambda e: e.get("meet") == 420)
check(ch and "world:hisui_requests:fresh:hi_tree_cherubi" in ch[0][1]["condition"] and ch[0][1]["event"].get("daily"),
      f"Cherubi's tree where the file's spawner stands, once a day ({ch and ch[0][0]})")
from src.pokemon import evolution as _evo
wb = _mon(2059, 40)
story.visited_region_set.add("HISUI")   # (in play you're in Hisui, so it's visited)
opts_wb = [o[1] for o in _evo.evolution_options(g, wb)]
check(902 in opts_wb and int(wb.id) == 2059, f"White-Striped Basculin (2059) evolves into Basculegion (Jordan 12-02) ({opts_wb})")
import os as _os
check(_os.path.exists("assets/graphics/sprites/pokemon/2059.png") and _os.path.exists("assets/graphics/dungeon/followers/2059.png")
      and _os.path.exists("assets/graphics/dungeon/followers/shiny/2059.png"), "its battle sprite (Jordan's) and walking sheets (the Red-Striped's, white)")

print("8) Origin Formes and Burmy's cloaks (Jordan 12-02: Revival's sprites)")
for sid in (483, 484, 487):
    ro, rb = g.loader.fetch_specific(sid, "origin"), g.loader.fetch_specific(sid)
    check("ORIGIN" in str(ro.get("display_name") or ro.get("name")).upper() and ro.get("stats") and ro.get("stats") != rb.get("stats"),
          f"{sid}: its Origin Forme - its own name and stats ({ro.get('display_name')}, {ro.get('stats')})")
for f in ("altform/483_origin.png", "altform/484_origin.png", "back/483-origin.png", "shiny/484-origin.png",
          "altform/412_sandy.png", "altform/412_trash.png"):
    check(_os.path.exists("assets/graphics/sprites/pokemon/" + f), "sprite " + f)
check(all(_os.path.exists("assets/graphics/dungeon/followers/%s.png" % n) for n in ("483_origin", "484_origin", "412_sandy", "412_trash")),
      "their walking sheets")
SP = g.loader.area_data["STORY_PROGRESSION"]
flags.pop("hi_azure_flute", None); flags.pop("hi_giratina1", None); flags.pop("hi_volo7_battled", None); flags.pop("hi_ally_irida", None)
story.current_area_key = "TEMPLE_OF_SINNOH_SKY"
b0 = story.get_current_area_data().get("area_boss") or {}
flags["hi_azure_flute"] = True
b1 = story.get_current_area_data().get("area_boss") or {}
flags.pop("hi_azure_flute", None)
check(b0.get("form") == "origin" and b1.get("id") == 493 and b1.get("form") == "normal",
      f"the temple: Origin Palkia in its Origin Forme; Arceus (a variant) in its own ({b0.get('form')}, {b1.get('form')})")
check(SP["GAPEJAW_BOG"].get("alt_forms", {}).get("weights", {}).get("412_sandy") == 1.0
      and SP["CELESTICA_TRAIL"].get("alt_forms", {}).get("weights", {}).get("412_trash") == 1.0,
      "Burmy's cloaks in the wild: Sandy in the Mirelands, Trash in the Highlands")
k, c = asks[73]
d73 = [o for o in opts(_tm[k]) if (o.get("event") or {}).get("flag") == "hi_rq73_done"]
check(d73 and {"world:hisui_requests:form:412:normal", "world:hisui_requests:form:412:sandy"} <= set(d73[0]["condition"]),
      "#73: a Plant and a Sandy Cloak Burmy (Jordan 12-02)")

print("10) the missing battle portraits (Jordan's directions via the hub, 12-02)")
from src.states.overworld.common import _trainer_sprite, _start_event_battle
for nm in ("ress", "security", "beni", "cogita", "mai"):
    img = _trainer_sprite(g, nm + ".png")
    check(img is not None and img.get_width() > 0, f"{nm}.png loads as a battle portrait")
used = {c["event"]["battle"].get("sprite") for _k, c in every(lambda e: isinstance(e.get("battle"), dict))}
missing = sorted(u for u in used if u and not _os.path.exists("assets/graphics/sprites/trainers/" + u))
check(not [m_ for m_ in missing if m_ in ("ress.png", "security.png", "beni.png", "ingo.png")],
      f"every map battle's portrait is there but those still to come ({missing})")
k35, c35 = asks[35]
b35 = next(o for o in opts(_tm[k35]) if (o.get("event") or {}).get("flag") == "hi_rq35_won")["event"]["battle"]
intro = _start_event_battle(g, "HISUI_JUBILIFE", dict(b35, _intro_lines=["..."]), None)
check(getattr(intro, "next_state", None) is not None, "a request battle with the Security Corps portrait starts")
check(_os.path.exists(char_sheet("assets", "hi_cogita.png")) and "sheet:hi_cogita.png" in json.dumps(_tm["ANCIENT_RETREAT"]["people"]),
      "Cogita walks in her own colours (no longer the elder stand-in)")
print("9) Jordan's 12-02 engine picks: size, where caught, alphas, Exp. Candy, Origin items, target practice")
from src.pokemon import data as _pd, items as _it
m = _mon(418, 20)
check(m.size is None and m.caught_area is None and m.alpha is False,
      "a new Pokemon: no size until it's kept (no roll in Pokemon() - other regions' seeded rolls don't move), no catch place")
rec = story._pokemon_record(m)
check(0 <= rec["size"] <= 255 and m.size == rec["size"], f"kept (saved): its size rolled then, and kept ({rec['size']})")
rec2 = dict(rec); [rec2.pop(k) for k in ("size", "caught_area", "alpha")]
old = story._load_pokemon(rec2, g.loader)
check(old.size is None and old.caught_area is None and old.alpha is False, "an older save's Pokemon loads: no size yet, no catch place")
check(0 <= story._pokemon_record(old)["size"] <= 255, "...its size rolled at its next save")
import random as _random
old2 = story._load_pokemon(rec2, g.loader)   # (loading rolls its own IVs: not the size's business)
from src.world.story import _kept_size
_st0 = _random.getstate()
_kept_size(old2); _pd.roll_size()
check(_random.getstate() == _st0, "a size roll never moves the shared random stream (its own RNG - the hub, 12-02)")
m.size, m.caught_area = 240, "GRUELING_GROVE"
back = story._load_pokemon(story._pokemon_record(m), g.loader)
check(back.size == 240 and back.caught_area == "GRUELING_GROVE" and _pd.size_class(240) == "XXL" and _pd.size_class(0) == "XXXS"
      and _pd.size_class(255) == "XXXL" and _pd.size_class(120) == "M", "saved and loaded: size and catch place; Scarlet / Violet's classes")
a1, a2 = _mon(95, 50), _mon(95, 50)
a2.ivs = dict(getattr(a1, "ivs", {}))   # (the same IVs: random ones could hide the boost on HP - flaky, 12-02)
a2.make_alpha()
check(a2.alpha and a2.get_stat("ATTACK") == int(a1.get_stat("ATTACK") * _pd.ALPHA_BOOST) and a2.get_max_hp() > a1.get_max_hp(),
      "an alpha: stronger stats (x%.2f)" % _pd.ALPHA_BOOST)
story.current_area_key = "OREBURROW_TUNNEL"
check((story.get_current_area_data().get("area_boss") or {}).get("alpha") is True, "Kochika's Onix is fought as an alpha")
story.current_area_key = "HISUI_VERITY_CAVERN"
flags["hi_plate_tasks"] = True
check((story.get_current_area_data().get("area_boss") or {}).get("alpha") is False, "...but the lake trio (a cavern's later variant) isn't")
flags.pop("hi_plate_tasks", None)
from src.world import hisui_training as TG
TD = g.loader.area_data.get("HISUI_TRAINING", {})
check(TD["regular"]["ingo3"]["alpha"] == [True, True, True] and TG.battle_info(g, TD["regular"]["ingo3"])["alpha"] == [True] * 3,
      "Ingo's alphas: the file's alpha flags reach the battle")
check(_it.EXP_CANDY["EXP_CANDY_L"] == 10000 and _it.info("EXP_CANDY_XS").get("text") and _it.ORIGIN_ITEMS["LUSTROUS_GLOBE"] == 484
      and _os.path.exists("assets/graphics/sprites/items/pokeshi-doll.png") and _os.path.exists("assets/graphics/sprites/items/exp-candy-xl.png"),
      "Exp. Candy XS-XL, the Pokeshi Doll (the Poke Doll's icon), the Adamant Crystal / Lustrous Globe / Griseous Core")
lv0 = _mon(399, 10); x0 = lv0.level
lv0.gain_xp(_it.EXP_CANDY["EXP_CANDY_M"], cap=100)
check(lv0.level > x0, f"an Exp. Candy M's experience levels a Bidoof up (Lv {x0} -> {lv0.level})")
for n in (4, 18, 26, 57):
    check(n in asks, f"request #{n} built")
k4, c4 = asks[4]
d4 = [o for o in opts(_tm[k4]) if (o.get("event") or {}).get("flag") == "hi_rq4_done"]
check(d4 and d4[0]["event"].get("min_size") == 155 and "world:hisui_requests:size_over:418:155" in d4[0]["condition"],
      "#4: a Buizel bigger than Dorian's (over M)")
story.player_team[:] = [_mon(25), _mon(418)]
story.player_team[1].size = 100
r1 = HR.condition(story, "size_over:418:155")
story.player_team[1].size = 200
check(not r1 and HR.condition(story, "size_over:418:155"), "...an M won't do, an XL will")
cb = _mon(415); cb.caught_area = "AIPOM_HILL"
story.player_team[:] = [cb]
check(HR.condition(story, "caught_in:415:AIPOM_HILL") and not HR.condition(story, "caught_in:415:RAMANAS_ISLAND"),
      "#57: a Combee by where it was caught")
story.player_team[:] = team0
from src.minigames.target_practice import TargetPractice
done = []
tp = TargetPractice(g, done.append)
tp.setup()
while tp.score < tp.target():
    right = next(i for i, t in enumerate(tp.targets) if str(t[1]) == str(tp.question[1]))
    tp._throw(right)
check(tp.score >= 10000 and int(flags.get("target_best") or 0) >= 10000, f"target practice: right answers score up to 10,000 ({tp.score})")
tm = [o for o in opts(_tm["ASPIRATION_HILL"]) if (o.get("event") or {}).get("minigame") == "target_practice"]
check(tm and tm[0]["event"]["prize_flag"] == "hi_target_won", "the practice field on Aspiration Hill; a win finishes #26")

print("11) battle backgrounds: a shot of each place (Jordan 12-02; dev/builders/hisui_battle_bg.py)")
from src.world import battle_bg as _bb
BI = json.load(open("assets/graphics/battle_bg/HISUI/index.json", encoding="utf-8"))
check(len(BI["areas"]) >= 90 and all(_os.path.exists("assets/graphics/battle_bg/HISUI/" + v) for v in BI["areas"].values()),
      f"every walked map with a live 3D scene has its own picture ({len(BI['areas'])})")
pk = _bb.pick(g, "HORSESHOE_PLAINS")
check(pk and pk.replace("\\", "/").endswith("HISUI/HORSESHOE_PLAINS.jpg"), f"a battle on the Horseshoe Plains: the plains themselves ({pk})")
check(_bb.pick(g, "GINKGO_LANDING", trainer=True), "a trainer battle at Ginkgo Landing finds its picture too")

print("12) Hisui's own music (Legends: Arceus's field themes; dev/builders/hisui_music.py)")
from src.core import music as _mu
MJ = json.load(open("assets/audio/music/hisui/music.json", encoding="utf-8"))
_names = lambda t: list(t.values()) if isinstance(t, dict) else [t]
_all = [n for t in list(MJ["areas"].values()) + list(MJ["rooms"].values()) for n in _names(t)]
check(len(MJ["areas"]) >= 90 and all(_os.path.exists("assets/audio/music/hisui/%s.ogg" % t) for t in _all),
      f"every walked map has its area's own track ({len(MJ['areas'])} maps, {len(set(_all))} tracks)")
_fields = [MJ["areas"][k] for k in ("HORSESHOE_PLAINS", "GOLDEN_LOWLANDS", "GINKGO_LANDING", "WAYWARD_WOOD", "WHITEOUT_VALLEY")]
day = {t.get("DAY") if isinstance(t, dict) else t for t in _fields}
check(len(day) == 5, f"the five field areas play five different themes (each its own Wwise switch, not their shared parent) ({sorted(day)})")
check(all(isinstance(t, dict) and t.get("NIGHT") == "ha_fi_cmn_night" and "EVE" not in t for t in _fields),
      "the field areas: PLA's night theme at night, no evening piece (EVE falls back to DAY; 328fbfb23)")
mm = g.music if hasattr(g, "music") and hasattr(g.music, "region_track") else _mu.MusicManager(g)
story.current_area_key = "HORSESHOE_PLAINS"
_tod0 = g.assets.__dict__.get("time_of_day")
from src.world import game_clock as _gc9   # (the plain DAY / EVE / NIGHT keys: not the real hour's morning or late night)
_part0, _gc9.part = _gc9.part, (lambda t=None: "day")
_hour0, _gc9._hour = _gc9._hour, (lambda t=None: 13)   # (and the hour itself: 1 p.m., whatever the real clock - 12-15)
for _tod, _want in (("", "ha_fi_area01_day"), ("eve", "ha_fi_area01_day"), ("night", "ha_fi_cmn_night")):
    g.assets.time_of_day = (lambda now=None, _t=_tod: _t)
    tr = mm.region_track("route", "HISUI")
    check(tr and tr.replace("\\", "/").endswith("hisui/%s.ogg" % _want), f"on the Horseshoe Plains at {_tod or 'day'}: {_want} ({tr})")
(setattr(g.assets, "time_of_day", _tod0) if _tod0 else g.assets.__dict__.pop("time_of_day", None))
_gc9.part, _gc9._hour = _part0, _hour0
check(MJ["rooms"].get("HISUI_JUBILIFE:hall_1f") == "ha_fi_area00_s01" and MJ["rooms"].get("PEARL_SETTLEMENT:tent") == "ha_fi_area02_r07",
      "the Galaxy Hall and the clans' tents their own themes")
print("13) Pokemon on the right ground (Jordan 12-06: no land Pokemon out on the water, no sea Pokemon on land)")
# (kanto_maps' scan: a figure's own tile (N) hides its ground, so its four neighbours decide; Water and Flying kinds may
# be over the water, and Unown float)
exec(open("dev/checks/land_sea_lib.py", encoding="utf-8").read())   # (the scan, shared: Checks 12-06)
_HK = set(json.load(open("assets/data/hisui_area_data.json", encoding="utf-8"))["STORY_PROGRESSION"])
_mon_wrong, _seen_mons = ls_mons(sorted(k for k in _tm if k in _HK or k.startswith("HISUI_")), _tm,
                                 sea_only=LS_SEA_ONLY - {120, 121, 382, 489, 490})   # (Hisui: PLA spawns its Phione and Manaphy on Seaside Hollow's dry floor - the room has no pool)
check(_seen_mons > 100 and not _mon_wrong, f"Hisui: every Pokemon on a map stands on the right ground ({_seen_mons} looked at) {_mon_wrong[:6]}")
_LL = _tm["LUNKERS_LAIR"]
_wx = [(x, y) for y, r in enumerate(_LL["art"]) for x, c in enumerate(r) if c == "N"]
check(_wx and ls_ground(_LL["art"], *_wx[0]) == "land" and _LL["people"][0].get("text") == "A wisp",
      f"Lunker's Lair's wisp stands on the rock islet's shelf, met from the water - not out on the sea ({_wx})")
_SHo = _tm["SEASIDE_HOLLOW"]
_px = [(x, y) for y, r in enumerate(_SHo["art"]) for x, c in enumerate(r) if c == "N"]
check(_px == [(18, 28)] and ls_ground(_SHo["art"], 18, 28) == "land" and "o" not in "".join(_SHo["art"]),
      f"Seaside Hollow's three Phione where the file's spawners stand, (20, 40) in the world = (18, 28) on the cave floor - PLA's room has no pool ({_px})")
print(f"##### {len(fails)} failures")
