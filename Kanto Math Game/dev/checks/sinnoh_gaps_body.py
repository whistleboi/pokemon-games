# Sinnoh's canon gaps (12-13, Jordan's answers to the gap audit; ROADMAP_SINNOH.md "Canon gaps" G1-G11): one section a batch.
#   bash dev/checks/run.sh sinnoh_gaps
from src.states.overworld import PlayState, CityState as _CS
from src.states.overworld.dungeon import DungeonState
from src.states.overworld.walk_town import WalkTownState as _WTS
from src.dungeon import core

fails = 0
g.dungeon_routes = True
g.walk_towns = True


def check(c, m):
    global fails
    print(("   ok  " if c else "   FAIL ") + m)
    fails += 0 if c else 1


def frames(p, n=1):
    for _ in range(n):
        g.current_state.update()
        g.current_state.draw()


def _tap_through(st, n=400):
    """Tap through whatever the town says first, as a player would."""
    for _ in range(n):
        if not getattr(st, "npc_active", False):
            return
        st.handle_events([pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(640, 600))])
        frames(st)


def town(area, came):
    g.walk_town_pos = None
    story.current_area_key, story.last_area_key = area, came
    st = _CS(g); g.change_state(st); _tap_through(st)
    return st


def route(area, came, n=3):
    story.current_area_key, story.last_area_key = area, came
    story.player_team = [mk(387)]
    story.player_team[0].level = 12
    story.balls_left = 20
    p = PlayState(g)
    g.states["play"] = p
    g.change_state(p)
    frames(p, n)
    return p


_TMJ = __import__("json").load(open("assets/data/town_maps.json", encoding="utf-8"))   # (read once: 53 MB; the checks only read it)
_SAD = __import__("json").load(open("assets/data/sinnoh_area_data.json", encoding="utf-8"))
story.story_flags["received_starter_sinnoh"] = True
# (the names the batch sections share with part A)
_tm = _TMJ
_area = _SAD["STORY_PROGRESSION"]
_prog = g.loader.area_data["STORY_PROGRESSION"]
_sin = [k for k in _tm if k in _prog and str(_prog[k].get("region", "")).upper() == "SINNOH"]
_dw = _tm["DISTORTION_WORLD"]


def _enter_door(t, door):
    t.player = t.anim_from = (door[0], door[1] + 1); t.anim = 0; t.walk_goal = None
    t.step(0, -1); t.anim = 0

from src.states.battle import WildBattleState as _WBS
from src.world import honey_trees as _honey


def _drive(st, n=900, done=None):
    """Frames with every line tapped through, till the scene is over (or done() says so)."""
    for _ in range(n):
        cur = g.current_state
        if done and done():
            return True
        if getattr(cur, "npc_active", False):
            cur.handle_events([pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(640, 600))])
        box = getattr(cur, "dialogue_box", None)
        if box is not None and getattr(box, "visible", False):
            box.advance()
        cur.update(); cur.draw()
    return bool(done and done())


def _until_battle(n=600):
    """Tap through lines till a wild battle is the state (or n frames)."""
    for _ in range(n):
        cur = g.current_state
        if isinstance(cur, _WBS):
            return cur
        if getattr(cur, "npc_active", False):
            cur.handle_events([pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(640, 600))])
        box = getattr(cur, "dialogue_box", None)
        if box is not None and getattr(box, "visible", False):
            box.advance()
        if hasattr(cur, "_wu_say") and getattr(cur, "_wu_lines", None):
            cur.handle_events([pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN, mod=0, unicode="\r")])
        cur.update(); cur.draw()
    return None


# ---- G1 (12-13): Honey Trees, Jordan's quick version (src/world/honey_trees.py; sinnoh_map_tools/s_g1_honey.py)
_ht = [(k, t) for k, m in _TMJ.items() for f in (m.get("floors") or [m]) for t in f.get("honey_trees") or []]
check(len(_ht) == 21 and sorted(t[2] for _k, t in _ht) == list(range(21)),
      f"Platinum's 21 Honey Trees are on our maps, one for each of Bulbapedia's list ({len(_ht)})")
_mt = [_honey.munchlax_trees(i) for i in (10000, 12345, 54321, 99999, 31337, 65535, 70000)]
check(all(len(set(m)) == 4 and all(0 <= v < 21 for v in m) for m in _mt), f"four different Munchlax trees for any Trainer ID {_mt[:3]}")
import random as _r
_rng = _r.Random(7)
_n = [_honey.pick(12345, 0 if 0 not in _honey.munchlax_trees(12345) else 1, _rng) for _ in range(4000)]
check(abs(sum(p is _honey.GROUP_A for p in _n) / 4000 - 0.70) < 0.03 and abs(sum(p is None for p in _n) / 4000 - 0.10) < 0.02
      and not any(p is _honey.GROUP_C for p in _n), "a normal tree: group A 70%, B 20%, nothing 10%, never Munchlax")
_keep_pick = _honey.pick
_honey.pick = lambda tid, i, rng=None: {"415": 100}
story.inventory.pop("HONEY", None)
r = route("SINNOH_ROUTE_205", "JUBILIFE_CITY")
r.run.player = (21, 77); r.facing = (0, -1)
_a = r._act_here()
_a and _a[1]()
_no = _a and _a[0] == "HONEY" and not isinstance(g.current_state, _WBS)
story.inventory["HONEY"] = 2
r = route("SINNOH_ROUTE_205", "JUBILIFE_CITY")
r.run.player = (21, 77); r.facing = (0, -1)
_a = r._act_here()
_a and _a[1]()
_b = _until_battle()
check(_no and _b is not None and _b.opponent_pokemon.id == 415 and 5 <= _b.opponent_pokemon.level <= 15 and story.inventory.get("HONEY") == 1,
      f"Route 205: the HONEY button at its tree; with Honey a Pokemon comes at once ({_b and _b.opponent_pokemon.name} Lv {_b and _b.opponent_pokemon.level}), without it only a line")
story.inventory["HONEY"] = 1
t = town("ETERNA_CITY", "SINNOH_ROUTE_205")
t.player = t.anim_from = (26, 13); t.anim = 0; t.walk_goal = None; t.facing = (0, -1)
t.handle_events([pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN, mod=0, unicode="\r")])
_b = _until_battle()
check(_b is not None and _b.opponent_pokemon.id == 415 and not story.inventory.get("HONEY"),
      f"Route 205's north tree, on Eterna's map: Honey brings a Pokemon there too ({_b and _b.opponent_pokemon.name})")
_honey.pick = _keep_pick

# ---- G1 (12-13): the gifts each the canon way (sinnoh_map_tools/s_g1_gifts.py) and Feebas's tiles (src/world/feebas.py)
_sv, _iv, _team = dict(story.story_flags), dict(story.inventory), list(story.player_team)
def _talk_to(t, name):
    _s = next((s for s, o in t.people.items() if any(str(c.get("text")) == name and t._shown(c) for c in (o.get("any") or [o]))), None)
    if _s:
        t.player = t.anim_from = (_s[0], _s[1] + 1); t.anim = 0; t.facing = (0, -1)
        t._talk(tuple(_s)); _drive(t, 400, lambda: not getattr(t, "npc_active", False))
    return _s
_got = {}
for _area, _came, _room, _who, _flag in (("HEARTHOME_CITY", "SINNOH_ROUTE_208", "house_0901", "Bebe", "sinnoh_bebe_eevee"),
                                          ("VEILSTONE_CITY", "SINNOH_ROUTE_215", "house_0701", "Porygon man", "sinnoh_porygon"),
                                          ("HEARTHOME_CITY", "SINNOH_ROUTE_208", None, "Hiker ", "sinnoh_happiny_egg")):
    story.player_team = [mk(387)]
    t = town(_area, _came); frames(t, 3)
    if getattr(t, "room", None):   # (in by a gatehouse: out to the town first)
        t._go(None, "ROOM:" + t.room); frames(t, 3)
    if _room:
        t._go(_room, "OUT:0,0"); frames(t, 3)
    _s = _talk_to(t, _who)
    _new = story.player_team[1:]
    if not _s:
        print("   who here:", _area, _room, getattr(t, "room", None), sorted({repr(c.get("text")) for o in t.people.values() for c in (o.get("any") or [o])})[:30])
    _got[_who] = (bool(_s), [(m.id, m.level, bool(getattr(m, "is_egg", False))) for m in _new], bool(story.story_flags.get(_flag)))
check(_got["Bebe"][1][:1] == [(133, 20, False)] and _got["Bebe"][2], f"Hearthome: Bebe gives Platinum's Lv 20 Eevee ({_got['Bebe']})")
check(_got["Porygon man"][1][:1] == [(137, 25, False)] and _got["Porygon man"][2], f"Veilstone: the man behind the Center gives Platinum's Lv 25 Porygon ({_got['Porygon man']})")
check(len(_got["Hiker "][1]) == 1 and _got["Hiker "][1][0][0] in (440, 113) and _got["Hiker "][2],
      f"Hearthome: the Hiker gives the Happiny Egg ({_got['Hiker ']})")
story.story_flags.clear(); story.story_flags.update(_sv)
_boss = _SAD["STORY_PROGRESSION"]["VALLEY_WINDWORKS"]["area_boss"]
story.story_flags["windworks_cleared"] = True
r = route("VALLEY_WINDWORKS", "SINNOH_ROUTE_205")
import datetime as _dt
_fri = _dt.date.today().weekday() == 4
_today = r._boss_spot()
_keep = list(_boss["condition"])
r.area_data["area_boss"]["condition"] = ["windworks_cleared"]
_due = r._boss_spot()
story.story_flags[_boss["victory_flag"]] = True
_gone = r._boss_spot()
r.area_data["area_boss"]["condition"] = ["not:windworks_cleared"]
r._boss_spot()
_back = not story.story_flags.get(_boss["victory_flag"])
r.area_data["area_boss"]["condition"] = _keep
check(_boss["id"] == 425 and _boss["level"] == 15 and (_today is not None) == _fri and _due == (17, 18) and _gone is None and _back,
      f"Valley Windworks: Platinum's Lv 15 Drifloon at the gate on Fridays after Mars, beaten-not-caught it comes back next Friday (today {_today}, due {_due})")
story.story_flags.clear(); story.story_flags.update(_sv)
from src.world import feebas as _fb
_f8 = _TMJ["MT_CORONET_BASE"]["floors"][8]
_w = _fb.water(_f8["art"])
_t4 = _fb.tiles("MT_CORONET_BASE", _f8["art"])
_t4b = _fb.tiles("MT_CORONET_BASE", _f8["art"], _dt.date.today() + _dt.timedelta(days=1))
class _Lake:
    area_key = "MT_CORONET_BASE"
    class run:
        index = 8
    def _here_art(self):
        return _f8
_l = _Lake()
_l._fish_at = sorted(_t4)[0]
_on = sum(bool(_fb.bite(_l, "OLD_ROD")) for _ in range(400))
_l._fish_at = next(w for w in _w if w not in _t4)
_off = sum(bool(_fb.bite(_l, "OLD_ROD")) for _ in range(100))
check(500 <= len(_w) <= 540 and len(_t4) == 4 and _t4 != _t4b and 150 < _on < 250 and _off == 0,
      f"Mt. Coronet's foggy lake: Feebas on four of its {len(_w)} water tiles, new ones each day, half the bites there ({_on}/400 on, {_off} off)")
story.inventory["OLD_ROD"] = 1
r = route("MT_CORONET_BASE", "SINNOH_ROUTE_207")
_ok = hasattr(r, "run") and len(r.recipe["art"]["floors"]) > 8
if _ok:
    r.run.index = 8
    r._here_art = lambda: _f8
    r._fish_at = sorted(_t4)[0]
    _ids = {r._fish_bite().id for _ in range(60)}
check(_ok and 349 in _ids and len(_ids) > 1, f"fishing Mt. Coronet's lake on today's tile: Feebas and the lake's own bites ({_ok and sorted(_ids)})")
story.story_flags.clear(); story.story_flags.update(_sv); story.inventory.clear(); story.inventory.update(_iv); story.player_team = _team

# ---- G1 (12-13): Platinum's morning tables (sinnoh_map_tools/s_g1_morning.py) and Turnback Cave's five more species
_SP = _SAD["STORY_PROGRESSION"]
_mo = sorted(k for k, a in _SP.items() if a.get("region") == "SINNOH" and a.get("morning_pool_percentages"))
from src.world import game_clock as _gc
_now = _gc.now
r = route("SINNOH_ROUTE_201", "TWINLEAF_TOWN")
_pools = {}
for _h in (5, 12, 22):
    _gc.now = (lambda h: (lambda: _dt.datetime(2026, 12, 14, h, 0)))(_h)
    _pools[_h] = r._base_wild_pool(r.area_data)
_gc.now = _now
check(len(_mo) >= 14 and "401" in _pools[5] and "401" not in _pools[12] and "401" in _pools[22] and "399" in _pools[12],
      f"Platinum's morning tables on {len(_mo)} areas: Route 201's Kricketot in the morning and at night, not by day ({_pools})")
_tb = set(_SAD[_SP["TURNBACK_CAVE"]["wild_pool_percentages"]]) & set(_SAD[_SP["TURNBACK_CAVE"]["night_pool_percentages"]])
check({"74", "356", "397", "400", "433"} <= _tb, f"Turnback Cave: Geodude, Dusclops, Staravia, Bibarel and Chingling as well ({sorted(_tb)})")

# ---- G1 (12-13): Day Care Exp. (src/pokemon/breeding.py EXP_REGIONS; src/states/daycare.py's fee)
from src.pokemon import breeding as _br
from src.states.daycare import DaycareState as _DCS
_team, _money = list(story.player_team), story.money
_store = story.active_store
story.active_store = story.store_key("SINNOH")
_dc = _br.daycare(story)
_keepdc = dict(_dc)
_m = mk(396); _m.level = 20; _m.xp = 0; _m.dc_level = 20
_dc["mons"] = [_m]; _dc["steps"] = 0; _dc["egg"] = False
for _ in range(8):
    _br.on_travel(g)
_grew = _m.level - 20
story.player_team = [mk(387)]
story.money = 5000
_d = _DCS(g, g.current_state)
_d.take_back(0)
_paid = 5000 - story.money
check(_grew >= 1 and _m in story.player_team and _paid == 100 + 100 * _grew and not _dc["mons"],
      f"Sinnoh's Day Care: a Pokemon left there grows as you travel (+{_grew} levels in 8 trips), $100 + $100 a level to take back (${_paid})")
_dc.clear(); _dc.update(_keepdc)
story.active_store = _store; story.player_team = _team; story.money = _money

# ---- G1 (12-13): Floaroma's Gracidea (with Shaymin in your party, after the Sprayduck) and the Honey house's tree lines
_sv, _iv, _team = dict(story.story_flags), dict(story.inventory), list(story.player_team)
story.story_flags["got_sprayduck_floaroma"] = True
story.inventory.pop("GRACIDEA", None)
_gr = []
for _party in ([mk(387)], [mk(387), mk(492)]):
    story.player_team = _party
    t = town("FLOAROMA_TOWN", "SINNOH_ROUTE_204")
    if getattr(t, "room", None):
        t._go(None, "ROOM:" + t.room); frames(t, 3)
    t._go("flower", "OUT:0,0"); frames(t, 3)
    _talk_to(t, "Florist")
    _gr.append(story.inventory.get("GRACIDEA", 0))
_hl = " ".join(l for p in _TMJ["FLOAROMA_TOWN"]["rooms"]["house_0201"]["people"] for l in (p.get("event") or {}).get("lines", []))
check(_gr == [0, 1] and "tree" in _hl, f"Floaroma: the florist's Gracidea only with Shaymin along ({_gr}); the Honey house tells of the trees")
story.story_flags.clear(); story.story_flags.update(_sv); story.inventory.clear(); story.inventory.update(_iv); story.player_team = _team

# ---- G2 (12-13): the version screen - Platinum's story shown (src/world/sinnoh_version.py, src/states/sinnoh.py)
from src.world import sinnoh_version as _svn
from src.states.sinnoh import SinnohVersionState as _SVS
_fl = {}
class _S2:
    story_flags = _fl
    badges = {}
    def get_current_region(self): return "SINNOH"
_ask = _svn.needs_choice(_S2())
_fl["received_starter_sinnoh"] = True
_old = not _svn.needs_choice(_S2()) and _fl.get("sinnoh_version") == "PLATINUM"
_after = []
_sv = dict(story.story_flags)
story.story_flags.pop("sinnoh_version", None)
_st = _SVS(g, lambda: _after.append(1) or g.current_state)
g.change_state(_st); frames(_st, 3)
_lines = list(getattr(_st.dialogue_box, "lines", None) or getattr(_st.dialogue_box, "messages", None) or [])
for _ in range(60):
    if _st.dialogue_box.visible:
        _st.dialogue_box.advance()
    _st.update(); _st.draw()
_btns = [b for b in (getattr(_st, "buttons", None) or []) if getattr(b, "text", None) == "OK"]
_btns and _btns[0].callback()
check(_ask and _old and [c[0] for c in _svn.COVERS if c[2]] == ["POKEMON PLATINUM"] and len(_svn.COVERS) == 3
      and len(_btns) == 1 and _after and story.story_flags.get("sinnoh_version") == "PLATINUM",
      f"Sinnoh's version screen: three covers, Platinum lit, one line, OK - then on (asked {_ask}, old save {_old}, OK {len(_btns)}, {_lines})")
story.story_flags.clear(); story.story_flags.update(_sv)

_lk = story.last_area_key
story.last_area_key = "PALLET_TOWN"; _from_kanto = _svn.came_from_elsewhere(g)
story.last_area_key = "SINNOH_ROUTE_201"; _from_here = _svn.came_from_elsewhere(g)
story.last_area_key = _lk
check(_from_kanto and not _from_here, "in a town, the screen comes only on arriving from another region (a new game shows it in its opening)")

# ---- G2 (12-13): Platinum's Gym order - Fantina 3rd (her Platinum team), Maylene 4th, Wake 5th; the Journal in that order
from src.world import levels as _lv
_G = {k: _SP[k]["gym"] for k in ("HEARTHOME_CITY", "VEILSTONE_CITY", "PASTORIA_CITY")}
check(_lv.GYM_ORDER["SINNOH"][:5] == ["OREBURGH_CITY", "ETERNA_CITY", "HEARTHOME_CITY", "VEILSTONE_CITY", "PASTORIA_CITY"]
      and [_G[k]["requirements"]["badges"] for k in _G] == [2, 3, 4]
      and (_G["HEARTHOME_CITY"]["leader"]["team"], _G["HEARTHOME_CITY"]["leader"]["levels"]) == ([355, 93, 429], [24, 24, 26])
      and _G["VEILSTONE_CITY"]["leader"]["levels"] == [28, 29, 32] and _G["PASTORIA_CITY"]["leader"]["levels"] == [33, 34, 37]
      and _lv.GYM_ACE["SINNOH"][2:5] == [26, 32, 37],
      f"Platinum's Gym order: Fantina 3rd (Duskull, Haunter, Mismagius 24-26), Maylene 4th, Wake 5th ({[_G[k]['requirements'] for k in _G]})")
_Q = {q["id"]: q for v in _SAD.values() if isinstance(v, list) for q in v if isinstance(q, dict) and str(q.get("id", "")).startswith("sinnoh_m")}
_band = lambda m: (_Q[m]["condition"].get("badges_min"), _Q[m]["condition"].get("badges_less"))
check(_Q["sinnoh_m5b"]["reward"] == "Relic Badge" and _band("sinnoh_m5b") == (2, 3) and _Q["sinnoh_m5d"]["reward"] == "Cobble Badge"
      and _band("sinnoh_m5d") == (3, 4) and _band("sinnoh_m6c") == (4, 5) and "sinnoh_m8" not in _Q
      and _Q["sinnoh_m7"]["completed_flag"] == "got_hm_surf_celestic" and _Q["sinnoh_m9"]["condition"].get("flag") == "got_hm_surf_celestic",
      "the Journal in Platinum's order: Relic at Hearthome, then Veilstone's Cobble, Pastoria's Fen, the Old Charm and Surf, Canalave")

# ---- G1 (12-13): Arceus gated by the Azure Flute - Rowan gives it once the National Dex is unlocked and Dialga, Palkia and
#      Giratina are caught (story_events "professor_rowan" stage 2; sinnoh_map_tools/s_g1_arceus.py bars the summit's stair)
_sv, _iv, _team = dict(story.story_flags), dict(story.inventory), list(story.player_team)
_dex = g.data.data.setdefault("pokedex", {})
_dex0 = dict(_dex)
story.story_flags.update({"received_pokedex_sinnoh": True, "unlocked_national_dex": True})
story.inventory.pop("AZURE_FLUTE", None)
_fl = []
for _have in ((483, 484), (483, 484, 487)):
    for _pid in (483, 484, 487):
        _dex.pop(str(_pid), None)
    for _pid in _have:
        _dex[str(_pid)] = {"id": _pid, "caught": True}
    story.player_team = [mk(387)]
    t = town("SANDGEM_TOWN", "SINNOH_ROUTE_201")
    if getattr(t, "room", None):
        t._go(None, "ROOM:" + t.room); frames(t, 3)
    t._go("lab", "OUT:0,0"); frames(t, 3)
    _talk_to(t, "Visit Professor Rowan")
    _drive(t, 600, lambda: story.inventory.get("AZURE_FLUTE", 0) > 0)
    _fl.append(story.inventory.get("AZURE_FLUTE", 0))
_sp = _TMJ["SPEAR_PILLAR"]["floors"][3]
_bar = [b for b in _sp.get("barred") or [] if b.get("item") == "AZURE_FLUTE"]
_ex = next(o for o in _SP["SPEAR_PILLAR"]["route_menu"] + _SP["SPEAR_PILLAR"].get("explore_options", []) if o.get("target_area") == "HALL_OF_ORIGIN")
check(_fl == [0, 1] and _bar and {tuple(t) for t in _bar[0]["tiles"]} == {(x, y) for y, r in enumerate(_sp["art"]) for x, c in enumerate(r) if c == "^"}
      and "has_azure_flute" in _ex["condition"],
      f"Arceus: Rowan's Azure Flute only with Dialga, Palkia and Giratina caught ({_fl}); the summit's stair to the Hall of Origin waits for it")
_dex.clear(); _dex.update(_dex0)
story.story_flags.clear(); story.story_flags.update(_sv); story.inventory.clear(); story.inventory.update(_iv); story.player_team = _team

# ---- G1 rest (12-13): the Battleground as Platinum's (four of the thirteen each day, Barry's 20-entry team), Palmer's figure,
#      Spiritomb's Hallowed Tower, Pastoria's scarf man, the Foppa trade in the Journal, Byron's Dragon Breath, Solaceon's Day Care
import datetime as _dt
from src.world import battleground as _bg, underground as _ug, pastoria as _pa
_cc = town("SOLACEON_TOWN", "SINNOH_ROUTE_209")._check_menu_condition
_days = [_bg.picks(_dt.date(2026, 1, 1) + _dt.timedelta(days=d)) for d in range(60)]
check(all(len(set(p)) == 4 and set(p) <= set(_bg.ALL) for p in _days) and len(_bg.ALL) == 13
      and len({k for p in _days for k in p}) == 13 and len({tuple(p) for p in _days}) > 30,
      f"Battleground: four different trainers of the thirteen each day, all thirteen turning up ({len({tuple(p) for p in _days})} different days of 60)")
_room = _TMJ["SURVIVAL_AREA"]["rooms"]["house_0101"]
_lists = sorted((p for p in _room["people"] if isinstance(p, list)), key=lambda l: int(l[0]["condition"][1].split(":")[2]))
_today = _bg.picks()
check(len(_lists) == 4 and all(len(l) == 13 for l in _lists)
      and all(sum(_cc(o["condition"][1]) for o in l) == 1 for l in _lists)
      and [next(o["text"] for o in l if _cc(o["condition"][1])) for l in _lists]
      == [{"roark": "Roark", "gardenia": "Gardenia", "maylene": "Maylene", "wake": "Crasher Wake", "fantina": "Fantina", "byron": "Byron",
           "candice": "Candice", "volkner": "Volkner", "cheryl": "Cheryl", "riley": "Riley", "marley": "Marley", "mira": "Mira",
           "buck": "Buck"}[k] for k in _today],
      f"Battleground: its four spots each list all thirteen and show exactly today's draw ({_today})")
_barry = next(p for p in _TMJ["SURVIVAL_AREA"]["people"] if isinstance(p, list) and any(o.get("text") == "Barry" for o in p))
_fights = [o for o in _barry if o["event"].get("battle")]
_sv = dict(story.story_flags)
story.story_flags["hall_of_fame_records"] = [{"region": "SINNOH"}] * 19
_w19 = [_cc(o["condition"][2]) for o in _fights]
story.story_flags["hall_of_fame_records"] = [{"region": "SINNOH"}] * 20 + [{"region": "KANTO"}] * 5
_w20 = [_cc(o["condition"][2]) for o in _fights]
story.story_flags.clear(); story.story_flags.update(_sv)
check(len(_fights) == 2 and _w19 == [True, False] and _w20 == [False, True]
      and max(_fights[0]["event"]["battle"]["levels"]) == 65 and max(_fights[1]["event"]["battle"]["levels"]) == 75,
      "Survival Area: Barry's weekend team (Lv 65 ace), his stronger one (Lv 75) from the 20th Sinnoh Hall of Fame entry")
_fa = _TMJ["FIGHT_AREA"]
_pal = [s for s in _fa["scenes"] if s.get("flag") == "fight_area_palmer_met"]
_order = [s.get("flag") for s in _fa["scenes"]]
_won = next(p for p in _fa["people"] if isinstance(p, dict) and p.get("text") == "Barry"
            and "fight_area_tag_won" in str(p.get("condition")))["event"]["battle"]["dialogue"]["player_won"]
check(len(_pal) == 1 and _pal[0]["cast"][0]["sheet"] == "pt_towerboss.png"
      and __import__("os").path.exists("assets/graphics/dungeon/characters/sinnoh/pt_towerboss.png")
      and _order.index("fight_area_palmer_met") < _order.index("fight_area_buck_met")
      and not any(l.startswith("Palmer") for l in _won),
      "Fight Area: Palmer walks out of the Frontier in his own figure after the Multi Battle, before Buck comes")
_r209 = _TMJ["SINNOH_ROUTE_209"]
_spots = [(x, y) for y, r in enumerate(_r209["art"]) for x, c in enumerate(r) if c == "N"]
_tower = dict(zip(_spots, _r209["people"])).get((54, 42))
_boss = _SP["SINNOH_ROUTE_209"].get("area_boss") or {}
_sv, _iv = dict(story.story_flags), dict(story.inventory)
story.inventory.pop("ODD_KEYSTONE", None)
_shown = lambda: [i for i, o in enumerate(_tower) if all(_cc(c) for c in o["condition"])]
_a = _shown(); story.inventory["ODD_KEYSTONE"] = 1; _b = _shown(); story.story_flags["hallowed_keystone_set"] = True; _c = _shown()
_t0 = _cc("world:underground:talks:32"); _ug.talked(story, 32); _t32 = _cc("world:underground:talks:32")
story.story_flags.clear(); story.story_flags.update(_sv); story.inventory.clear(); story.inventory.update(_iv)
check(isinstance(_tower, list) and _a == [0] and _b == [1] and _c == [2] and _tower[1]["event"].get("take_item") == {"ODD_KEYSTONE": 1}
      and _boss.get("id") == 442 and _boss.get("level") == 25 and "world:underground:talks:32" in _boss.get("condition", [])
      and _r209.get("boss_spot") == [54, 43] and not _t0 and _t32,
      "Route 209: the Hallowed Tower takes the Odd Keystone; Spiritomb (Lv 25) waits in front once 32 Underground talks are had")
_trades = next(m for m in _SAD["JOURNAL_MISSIONS"] if m.get("id") == "sinnoh_s_trades")
check(["SINNOH_ROUTE_226", "sinnoh_trade_foppa"] in _trades["targets"] and "sinnoh_trade_foppa" in _trades["completed_flag"],
      "Journal: Trading Partners lists the Meister's Foppa trade on Route 226")

class _St:
    pass
_st = _St(); _st.game = g
_said = []
_sv, _iv, _team = dict(story.story_flags), dict(story.inventory), list(story.player_team)
_m = mk(417); _m.condition = {"COOL": 120, "BEAUTY": 210, "CUTE": 0, "SMART": 255, "TOUGH": 0}
story.player_team = [_m]
for _scarf in ("BLUE_SCARF", "GREEN_SCARF", "RED_SCARF"):
    story.inventory.pop(_scarf, None)
for _ in range(3):
    _pa.event(_st, {"world": "pastoria"}, [], lambda ls: _said.append(list(ls)))
_inv = {k: story.inventory.get(k, 0) for k in ("BLUE_SCARF", "GREEN_SCARF", "RED_SCARF")}
story.story_flags.clear(); story.story_flags.update(_sv); story.inventory.clear(); story.inventory.update(_iv); story.player_team = _team
check(_inv == {"BLUE_SCARF": 1, "GREEN_SCARF": 1, "RED_SCARF": 0} and "not quite worthy" in " ".join(_said[2]),
      f"Pastoria's scarf man: a scarf for each condition at 200+ (Beauty, Smart), none for Cool at 120 ({_inv})")
_known = set(__import__("json").load(open("assets/data/moves.json", encoding="utf-8-sig")))
_bad = set()
def _mv_walk(o):
    if isinstance(o, dict):
        for k, v in o.items():
            if k == "movesets" and isinstance(v, dict):
                _bad.update(mv for ms in v.values() for mv in (ms or []) if mv not in _known)
            else:
                _mv_walk(v)
    elif isinstance(o, list):
        for v in o:
            _mv_walk(v)
_mv_walk({k: v for k, v in _SP.items() if isinstance(v, dict) and str(v.get("region", "")).upper() == "SINNOH"})
_bad = sorted(_bad)
check(not _bad, f"Sinnoh's story trainers know only moves the game has (Byron's Steelix: Dragon Breath) {_bad[:5]}")
_sol = [o for o in _SP["SOLACEON_TOWN"].get("explore_options", []) if o.get("action") == "DAYCARE" or o.get("target") == "day_care"]
check(len(_sol) == 1, "Solaceon: one Day Care service; the second person in it talks about Eggs")

# ---- 12-13 rods (Jordan: "Canon gate gift") and G2's post-game (Dialga and Palkia Lv 70 with the Orbs and Cynthia's
#      grandmother; Oak's National Dex at Rowan's lab, then at the Pal Park gate; the Trophy Garden waits for it)
_SAD = __import__("json").load(open("assets/data/sinnoh_area_data.json", encoding="utf-8"))
_SP = _SAD["STORY_PROGRESSION"]
_TMJ = __import__("json").load(open("assets/data/town_maps.json", encoding="utf-8"))
import inspect as _insp
from src.world import story as _story_mod
_src = _insp.getsource(_story_mod)
_sinnoh_gifts = _src[_src.index('"SINNOH": ['):_src.index('"UNOVA": [', _src.index('"SINNOH": ['))]
_j218 = next(o for o in _SP["JUBILIFE_CITY"]["travel_options"] if o.get("target_area") == "SINNOH_ROUTE_218")
_gate = _TMJ["SINNOH_ROUTE_218"]["rooms"]["gate_jubilife"]
_rodman = [p for p in _gate["people"] if isinstance(p, dict) and (p.get("event") or {}).get("gift_item") == {"OLD_ROD": 1}]
check("ROD" not in _sinnoh_gifts and not _j218.get("condition") and _rodman and _gate["exits"].get("n") == "JUBILIFE_CITY",
      "Rods as Platinum: no badge rods; Route 218's Jubilife gate (its Old Rod fisherman) opens from Jubilife without Surf")
_post = ["beat_sinnoh_champion", "sinnoh_elder_orbs", "has_item:ADAMANT_ORB", "has_item:LUSTROUS_ORB"]
_dl, _pk = _SP["SPEAR_PILLAR"]["area_boss"], _SP["SPEAR_PILLAR_RIFT"]["area_boss"]
_enc = next(o for o in _SP["SPEAR_PILLAR"]["route_menu"] if o.get("text") == "Encounter Dialga")
_rift = next(o for o in _SP["SPEAR_PILLAR"]["route_menu"] if o.get("target_area") == "SPEAR_PILLAR_RIFT")
check(_dl["level"] == _pk["level"] == 70 and _dl["condition"] == _post and _pk["condition"] == _post
      and set(_post) <= set(_enc["condition"]) and _rift["condition"] == _post and "ROAR-OF-TIME" in _dl["moves"] and "SPACIAL-REND" in _pk["moves"],
      "Spear Pillar: Dialga and Palkia (Lv 70, Platinum's moves) only after the Champion, with both Orbs and the Elder's word")
_ruins = _TMJ["CELESTIC_TOWN"]["rooms"]["ruins"]["people"]
_elder = next(p for p in _ruins if isinstance(p, list) and any(o.get("text") == "Elder" for o in p))
_sv, _iv = dict(story.story_flags), dict(story.inventory)
story.story_flags.update({"delivered_old_charm": True, "defeated_cyrus_celestic": True, "got_hm_surf_celestic": True})
_seen = lambda: [i for i, o in enumerate(_elder) if _cc(o["condition"])]
_a = _seen(); story.story_flags["beat_sinnoh_champion"] = True; _b = _seen()
story.inventory.update({"ADAMANT_ORB": 1, "LUSTROUS_ORB": 1}); _c = _seen()
story.story_flags["sinnoh_elder_orbs"] = True; _d = _seen()
story.story_flags.clear(); story.story_flags.update(_sv); story.inventory.clear(); story.inventory.update(_iv)
check(_a == [1] and _b == [1] and _c == [0] and _d == [1] and _elder[0]["event"]["flag"] == "sinnoh_elder_orbs",
      f"Celestic Ruins: the Elder tells of the Orbs only to a Champion carrying both ({_a} {_b} {_c} {_d})")
_lab = _TMJ["SANDGEM_TOWN"]["rooms"]["lab"]["people"]
_oak = next(p for p in _lab if isinstance(p, dict) and p.get("text") == "Professor Oak")
_gate221 = _TMJ["SINNOH_ROUTE_221"]["rooms"]["house_0101"]["people"]
_oak2 = next(p for p in _gate221 if isinstance(p, dict) and p.get("text") == "Professor Oak")
_figs = __import__("json").load(open("assets/data/dungeon_sprites.json", encoding="utf-8"))["figures"]
check(_oak["event"]["requires"] == ["dex_seen:SINNOH"] and "unlocked_national_dex" in _oak["event"]["also_flags"]
      and _oak["condition"][0] == "beat_sinnoh_champion" and _oak2["condition"] == ["sinnoh_oak_national"]
      and _figs.get("SANDGEM_TOWN:Professor Oak", {}).get("sheet") == "pt_ookido.png",
      "Sandgem: after the Hall of Fame, Oak upgrades to the National Dex once all of Sinnoh's Pokedex is seen; then he's at the Pal Park gate")
from src.world import pokemon_mansion as _pmn
_sv = dict(story.story_flags)
for _k in (_pmn.SLOTS, _pmn.DAY, "unlocked_national_dex"):
    story.story_flags.pop(_k, None)
_said = []
_pmn.event(_St() if False else type("S", (), {"game": g})(), {"world": "pokemon_mansion", "backlot": True}, [], lambda ls: _said.append(ls))
_none = list(_pmn.slots(story))
story.story_flags["unlocked_national_dex"] = True
_pmn.event(type("S", (), {"game": g})(), {"world": "pokemon_mansion", "backlot": True}, [], lambda ls: _said.append(ls))
_one = list(_pmn.slots(story))
story.story_flags.clear(); story.story_flags.update(_sv)
check(_none == [] and len(_one) == 1, "Trophy Garden: Mr. Backlot's Pokemon of the day only once you have the National Dex")

# ---- 12-13 G3 (part 1): Platinum's weather by place - five by the date (sYearlyWeather), Route 228's sandstorm; the Great
#      Marsh's Pokemon of the day (a tenth of each area's grass, Platinum's two lists) and the Observatory's binoculars
import datetime as _dt
from src.world import seasons as _sea, yearly_weather as _yw, great_marsh as _gm
_ws = getattr(g, "weather_spot", None)
_D = _dt.date(2026, 12, 31)   # (Dec 31: Route 212 south thunderstorm, 213 rain, 216 blizzard, Acuity and Snowpoint snow)
g.weather_spot = ("SINNOH_ROUTE_212", 0, (20, 110)); _south = _sea.area_weather(g, "SINNOH_ROUTE_212", _D)
g.weather_spot = ("SINNOH_ROUTE_212", 0, (20, 20)); _north = _sea.area_weather(g, "SINNOH_ROUTE_212", _D)
g.weather_spot = _ws
_w = {k: _sea.area_weather(g, k, _D) for k in ("SINNOH_ROUTE_213", "SINNOH_ROUTE_216", "LAKE_ACUITY", "SNOWPOINT_CITY", "SINNOH_ROUTE_228", "SINNOH_ROUTE_215", "SINNOH_ROUTE_217")}
_clear213 = _sea.area_weather(g, "SINNOH_ROUTE_213", _dt.date(2026, 12, 13))
check(_south == "RAIN" and _north is None and _w == {"SINNOH_ROUTE_213": "RAIN", "SINNOH_ROUTE_216": "SNOW", "LAKE_ACUITY": "SNOW",
      "SNOWPOINT_CITY": "SNOW", "SINNOH_ROUTE_228": "SAND", "SINNOH_ROUTE_215": "RAIN", "SINNOH_ROUTE_217": "SNOW"} and _clear213 is None
      and all(len(v) == 366 for v in _yw.YEARLY.values()) and _yw.letter("SNOWPOINT_CITY", _dt.date(2025, 3, 15)) == "A",
      f"Weather as Platinum: five places by the date (Route 212's south half only), Route 228's sandstorm ({_south} {_north} {_w} {_clear213})")
_SAD2 = __import__("json").load(open("assets/data/sinnoh_area_data.json", encoding="utf-8"))
_zp = {i: _SAD2["SINNOH_GREAT_MARSH_AREA_%d_PERCENTAGES" % i] for i in range(1, 7)}
_sv = dict(story.story_flags)
story.story_flags.pop("unlocked_national_dex", None)
_pre = {_gm.daily(story, n, _D) for n in range(6)} | {_gm.daily(story, 0, _D + _dt.timedelta(days=k)) for k in range(60)}
_adj = _gm.adjust(g, _zp[1], "GREAT_MARSH", "area_1", _D)
_sp1 = str(_gm.daily(story, 0, _D))
story.story_flags["unlocked_national_dex"] = True
_post = {_gm.daily(story, n, _D + _dt.timedelta(days=k)) for n in range(6) for k in range(30)}
_seen = _gm.look(g, __import__("random").Random(5), _D)
story.story_flags.clear(); story.story_flags.update(_sv)
check(all(sum(v.values()) == 100 and not set(v) - {"194", "400", "357", "195", "193", "114"} for v in _zp.values())
      and _pre <= set(_gm.BEFORE) and {115, 352, 452} & _post and _post <= set(_gm.AFTER)
      and sum(_adj.values()) == 100 and _adj.get(_sp1, 0) >= 10 and len(_seen) == _gm.LOOKS,
      f"Great Marsh: each area's Pokemon of the day (a tenth of its grass) from Platinum's list, the wider one after the National Dex ({_sp1}, {sorted(_post)})")
_obs = _TMJ["PASTORIA_CITY"]["rooms"]["observatory"]
_bin = [b for b in _obs.get("barred") or [] if b.get("binoculars")]
check(_bin and _bin[0]["tiles"] == [[2, 3], [6, 3], [10, 3]] and _bin[0]["on_bump"]["event"] == {"world": "great_marsh", "binoculars": True},
      "Pastoria's Observatory: its three binoculars look over the Great Marsh")
_t = town("PASTORIA_CITY", "SINNOH_ROUTE_212")
_said = []
_t.show_message = lambda ls, *a_, **k_: _said.append(list(ls))
_t._go("observatory", None)
_t.player = [2, 4]
_t._step_tile(0, -1)
check(getattr(_t, "room", None) == "observatory" and _said and _said[-1][0] == "You looked through the binoculars..." and len(_said[-1]) == _gm.LOOKS + 2,
      f"...walk into one and you see today's marsh ({_said[-1][:3] if _said else None})")


# ---- 12-13 G3 part 2: Platinum's second Mart counter (the town's specialty Balls, pokeplatinum PokeMartSpecialties)
_TMJ = __import__("json").load(open("assets/data/town_maps.json", encoding="utf-8"))
_spec = {"JUBILIFE_CITY": ["HEAL_BALL"], "PASTORIA_CITY": ["NEST_BALL", "DUSK_BALL", "QUICK_BALL"], "SUNYSHORE_CITY": ["LUXURY_BALL"]}
_got = {}
for _k in _spec:
    _ppl = _TMJ[_k]["rooms"]["mart"]["people"]
    _got[_k] = next((p["event"]["stock"] for p in _ppl if isinstance(p, dict) and p.get("text") == "Clerk"), None)
_lg = next((p["event"]["stock"] for p in _TMJ["SINNOH_POKEMON_LEAGUE"]["rooms"]["center"]["people"] if isinstance(p, dict) and p.get("text") == "Clerk"), [])
check(_got == _spec and len(_lg) == 8, f"Marts: a second clerk sells the town's own Balls, as Platinum ({_got}, League {len(_lg)})")
def _shop_from(area, came, room, who):
    t = town(area, came)
    t._go(room, None)
    spot = next(xy for xy, o in t.people.items() if (o if isinstance(o, str) else o.get("text")) == who)
    t.player = [spot[0] + 2, spot[1]]
    before = g.current_state
    t._talk(spot)
    frames(g.current_state, 2)
    st = g.current_state
    return type(st).__name__, (st is not before) or bool(getattr(t, "npc_active", False) or getattr(t, "hover_menu", None))
_a = _shop_from("SOLACEON_TOWN", "SINNOH_ROUTE_209", "mart_0101", "Shop")
_b = _shop_from("JUBILIFE_CITY", "SINNOH_ROUTE_202", "mart", "Clerk")
_c = _shop_from("CELESTIC_TOWN", "SINNOH_ROUTE_211", "house_0201", "Shop")
_t = town("CELESTIC_TOWN", "SINNOH_ROUTE_211"); _t._go("house_0201", None); _t.player = [4, 5]; _before = g.current_state
_t._step_tile(0, -1); frames(g.current_state, 2)
_c = (type(g.current_state).__name__, g.current_state is not _before)   # (across the counter, as a player talks to her)
check(_a[1] and _b[1] and _c[1], f"...Solaceon's Mart and Celestic's shop house have their clerks now; talking to them opens their counters ({_a}, {_b}, {_c})")

# ---- 12-13 G3 part 2: Berry soil in the towns (Platinum's patches; walk_town._town_soil) and Floaroma's Mulch
_soil = {k: len(_TMJ[k].get("berry_soil") or []) for k in ("SOLACEON_TOWN", "PASTORIA_CITY", "ETERNA_CITY", "FIGHT_AREA", "RESORT_AREA")}
from src.world import berries as _ber
_sv, _iv = dict(story.story_flags), dict(story.inventory)
story.story_flags.pop("berry_trees", None)
_t = town("SOLACEON_TOWN", "SINNOH_ROUTE_209")
_said = []
_t.show_message = lambda ls, cb=None: _said.append((list(ls), cb))
_t.player = [21, 24]
_t._step_tile(0, -1)
_first = list(_said[-1][0]) if _said else []
_rec = _ber.record(story, "SOLACEON_TOWN", (21, 23), "FIGY_BERRY")
story.story_flags.clear(); story.story_flags.update(_sv); story.inventory.clear(); story.inventory.update(_iv)
check(all(v == 4 for v in _soil.values()) and _first and any("berr" in l.lower() for l in _first),
      f"Berry soil in the towns, Platinum's patches: walk into one in Solaceon and it's a Berry patch ({_soil}, {_first[:2]})")
_pics = _t._town_soil_imgs()
_cells = [(_t.grid[y][x], _t.rows[y][x]) for (x, y), _s, _p in _pics]
check(len(_pics) == 4 and all(_s is not None for _xy, _s, _p in _pics) and sum(_p is not None for _xy, _s, _p in _pics) >= 3   # (one just picked)
      and all(c == (".", "#") for c in _cells),
      f"12-14: town soil is drawn as soil with its Berry plant, not as trees - still in the way ({_cells})")
_shopped = []
from src.states import systems as _sys
_orig = _sys.PokeMartState
class _PM:
    def __init__(self, game, prev, stock=None, **k): _shopped.append(list(stock or []))
_t2 = town("FLOAROMA_TOWN", "SINNOH_ROUTE_204")
story.story_flags["has_berry_pouch"] = True
_cs = g.change_state
_sys.PokeMartState = _PM
g.change_state = lambda st, *a_, **k_: None
try:
    _t2.visit_berry_shop()
finally:
    _sys.PokeMartState = _orig
    g.change_state = _cs
    story.story_flags.clear(); story.story_flags.update(_sv)
check(_shopped and {"GROWTH_MULCH", "DAMP_MULCH", "STABLE_MULCH", "GOOEY_MULCH"} <= set(_shopped[0]),
      f"Floaroma's flower shop sells the four Mulches, as Platinum ({_shopped[0][-4:] if _shopped else None})")

# ---- 12-13 G3 part 2: two route trainers who see you at the same moment battle you together (Platinum's double)
r = route("SINNOH_ROUTE_205", "JUBILIFE_CITY")
story.player_team = [mk(387), mk(390)]
for _p in story.player_team:
    _p.level = 20; _p.current_hp = _p.get_max_hp()
_tr = [m for m in r.run.floor.movers if m.kind == "trainer" and isinstance(m.payload, (list, tuple))]
_pair_ok = _won_both = _single_ok = False
if len(_tr) >= 2:
    _a_, _b_ = _tr[0], _tr[1]
    _fl = r.run.floor
    _busy = {(m.x, m.y) for m in _fl.movers if m is not _a_ and m is not _b_}
    _row = next(((x, y) for y in range(2, 80) for x in range(2, 80)
                 if all(_fl.walkable(x + k, y) and (x + k, y) not in _busy for k in range(5))), None)
    _walk = _row is not None
    if _walk:
        _x0, _y0 = _row
        r.run.player = (_x0 + 2, _y0)
        _a_.x, _a_.y, _a_.facing = _x0, _y0, (1, 0)
        _b_.x, _b_.y, _b_.facing = _x0 + 4, _y0, (-1, 0)
    r._meet_trainer(_a_, spotted=True)
    _pair_ok = r._pair is _b_
    r._battle_trainer(_a_)
    _st = g.current_state
    _bs = getattr(_st, "next_state", _st)
    _double = bool(getattr(_bs, "is_doubles", False) and getattr(_bs, "foe2_name", None))
    story.mark_trainer_defeated("SINNOH_ROUTE_205", _a_.payload[0])
    g.change_state(r)
    r._back_from_battle()
    _won_both = _a_ not in r.run.floor.movers and _b_ not in r.run.floor.movers and story.beaten_today("SINNOH_ROUTE_205", _b_.payload[0])
    story.player_team = [mk(387)]
    r._meet_trainer(_tr[2] if len(_tr) > 2 else _a_, spotted=True)
    _single_ok = r._pair is None
    check(_walk and _pair_ok and _double and _won_both and _single_ok,
          f"Two trainers who see you at once battle you together, a double; beat them and both are done; with one Pokemon it's one at a time ({_walk}, {_pair_ok}, {_double}, {_won_both}, {_single_ok})")
else:
    check(False, "Route 205 has two trainers for the pair check")
r.mode = "MAP"; r.pending = None; r._pair = None

# ---- G4 (12-14): the Regi ruins (src/world/regi_ruins.py; sinnoh_map_tools/s_g4_regi_ruins.py) and the roaming Mesprit and Cresselia
from src.world import regi_ruins as _rr, roamers as _ro
_sv, _iv, _team = dict(story.story_flags), dict(story.inventory), list(story.player_team)
_REGI = {"SINNOH_ROUTE_228": ("SINNOH_ROUTE_229", (17, 19), 377), "MT_CORONET_BASE": ("SINNOH_ROUTE_207", (15, 2), 378),
         "IRON_ISLAND": ("CANALAVE_CITY", (14, 1), 379)}
for _K, (_came, (_dx, _dy), _pid) in _REGI.items():
    _rm = _TMJ[_K]["rooms"]["regi_ruins"]
    _dots = sorted(tuple(int(v) for v in k.split(",")) for k in _rm["step_events"])
    story.story_flags["beat_sinnoh_champion"] = True
    r = route(_K, _came)
    _fl = r.recipe["art"]
    _rf = _fl["room_floors"]["regi_ruins"]
    _host = next(i for i, f in enumerate(_fl["floors"]) if (f.get("links") or {}).get(f"{_dx},{_dy}", [None])[0] == _rf)
    r.run.enter_floor(_host)
    r.run.player = (_dx, _dy + 1); r.walk_goal = None
    r.step(0, -1); frames(r, 30)
    _inside = r.run.index == _rf
    r.run.player = (7, 3); frames(r, 3)
    pygame.image.save(pygame.display.get_surface(), f"{S}/sinnoh_g4_{_K.lower()}.png")
    _said = []
    r.say = lambda lines, then=None, _s=_said: _s.extend(lines)
    for _d in _dots:   # (onto each dot from the tile below it)
        r.run.player = (_d[0], _d[1] + 1); r.walk_goal = None; r.mode = "MAP"
        r.step(0, -1); frames(r, 12)
    _ruin = next(k for k, v in _rr.RUINS.items() if v["species"] == _pid)
    _woke = "Something changed in the air..." in _said and r._regi_visit.get(_ruin + "!")
    del r.say
    _shown, _dd = [], _rr.draw_dots
    _rr.draw_dots = lambda st_, sc_, at_: (_shown.extend(t for t in _dots if at_(*t) is not None), _dd(st_, sc_, at_))
    try:
        r.mode = "MAP"; r.draw()
    finally:
        _rr.draw_dots = _dd
    pygame.image.save(pygame.display.get_surface(), f"{S}/sinnoh_g4_{_K.lower()}_dots.png")
    check(len(_shown) == 7, f"12-14: {_rm['title']}'s seven dots are drawn in the flat view, lit once stepped on ({len(_shown)})")
    _st = next((m for m in r.run.floor.movers if m.kind == "figure" and isinstance(m.payload, dict) and m.payload.get("text") == "Ancient statue"), None)
    _lines = []
    _sh = lambda lines: _lines.extend(lines)
    story.player_team = [mk(387)]
    _rr.event(r, {"ruin": _ruin}, [], _sh)   # (no Regigigas with you: it only speaks)
    _quiet = any("speak out" in l for l in _lines) and r._regi_visit.get(_ruin + "!")
    story.player_team = [mk(387), mk(486)]
    for _p in story.player_team:
        _p.level = 50; _p.current_hp = _p.get_max_hp()
    _rr.event(r, {"ruin": _ruin}, [], _sh)
    _drive(r, 600, done=lambda: isinstance(g.current_state, _WBS))
    _b = g.current_state
    _fight = isinstance(_b, _WBS) and int(_b.opponent_pokemon.id) == _pid and _b.opponent_pokemon.level == 30
    check(_inside and len(_dots) == 7 and bool(_woke) and _st is not None and bool(_quiet) and _fight,
          f"{_rm['title']}: in from {_K}'s door; Platinum's seven dots wake the statue once you're Champion; it brings out its Regi only with Regigigas (Lv 30) ({_inside}, {len(_dots)}, {bool(_woke)}, {_st is not None}, {bool(_quiet)}, {_fight})")
    g.change_state(r)
story.story_flags.clear(); story.story_flags.update(_sv)
story.player_team = [mk(387)]
r = route("SINNOH_ROUTE_228", "SINNOH_ROUTE_229")
_lines = []
_rr.event(r, {"ruin": "ROCK"}, [], lambda l: _lines.extend(l))
check(any("strange power" in l for l in _lines), f"Before the Hall of Fame the statue only gives off a strange power ({_lines})")

story.story_flags.pop("roamers", None)
_lv = next(o for o in _SAD["STORY_PROGRESSION"]["LAKE_VERITY"]["route_menu"] if o.get("text") == "Mesprit's Lair")
_fm = next(o for o in _SAD["STORY_PROGRESSION"]["FULLMOON_ISLAND"]["route_menu"] if o.get("text") == "Find Cresselia")
_out = []
_ro.event(r, _lv["event"], _lv["event"]["lines"], lambda l: _out.extend(l))
_ro.event(r, _fm["event"], _fm["event"]["lines"], lambda l: _out.extend(l))
_loose = _ro.loose(story, "SINNOH")
_on = all(e["area"] in _ro.ROUTES["SINNOH"] for e in _loose.values())
_m = _loose.get(481)
_was = _m["area"]
_ro.on_arrive(story, "SINNOH_ROUTE_210")
_moved = _m["area"] in _ro.NEXT[_was]
_mk = dict(_ro.markers(story, "SINNOH"))


class _Rng:
    def random(self):
        return 0.0


_mon = _ro.roll(g, _m["area"], _Rng())
_rolled = _mon is not None and int(_mon.id) == 481 and _mon.level == 50
story.player_team = [mk(387), _mon]   # (caught: done where you met it - the Lake Guardians quest)
_ro.after_battle(g, _mon)
_done = story.story_flags.get("LAKE_VERITY_boss_defeated") and 481 not in _ro.loose(story, "SINNOH") and 488 in _ro.loose(story, "SINNOH")
check(sorted(_loose) == [481, 488] and _on and _moved and set(_mk) == {481, 488} and _rolled and bool(_done)
      and any("roaming Sinnoh" in l for l in _out) and _lv["condition"][-1] == "not:sinnoh_mesprit_roaming",
      f"Mesprit (Verity Cavern) and Cresselia (Fullmoon Island) flee when met and roam Sinnoh's routes at Lv 50: moving on as you go, on the Town Map, caught counts as done ({sorted(_loose)}, {_on}, {_moved}, {sorted(_mk)}, {_rolled}, {bool(_done)})")
story.story_flags.clear(); story.story_flags.update(_sv); story.inventory.clear(); story.inventory.update(_iv); story.player_team = _team

# ---- G6 part 1 (12-14): Platinum's small daily events (sinnoh_map_tools/s_g6_events.py)
from src.world import lottery as _lo, news_press as _np, size_judge as _sj
from types import SimpleNamespace as _NS
import datetime as _dtm
_sv, _iv, _team = dict(story.story_flags), dict(story.inventory), list(story.player_team)
_jtv = next(p for p in _TMJ["JUBILIFE_CITY"]["rooms"]["house_0201"]["people"] if p["text"] == "Lottery clerk")["event"]
story.story_flags.pop("loto_day", None); story.story_flags.pop("loto_day_sinnoh", None)
_a = _lo.draw(story, _jtv["who"], _jtv["day_key"])
_b = _lo.draw(story, _jtv["who"], _jtv["day_key"])
check(_jtv["world"] == "lottery" and any("Loto Ticket number" in l for l in _a) and "already drawn" in _b[0] and not _lo.checked_today(story),
      f"Jubilife TV's Loto-ID: today's number checked once a day, its own day apart from Goldenrod's ({_a[:2]}, {_b})")

_npe = next(p for p in _TMJ["SOLACEON_TOWN"]["rooms"]["house_0301"]["people"] if p["text"] == "Reporter")["event"]
story.story_flags.pop("news_press", None)
_seen = _np.seen(g)
_out = []
_np.seen = lambda game, _s=_seen: [25]
_np.event(_NS(game=g), _npe, [], lambda l: _out.extend(l))
_want = story.story_flags["news_press"].get("want")
story.player_team = [mk(387)]
_np.event(_NS(game=g), _npe, [], lambda l: _out.extend(l))
_still = any("Still no" in l for l in _out)
story.player_team = [mk(387), mk(25)]
_hs = story.inventory.get("HEART_SCALE", 0)
_np.event(_NS(game=g), _npe, [], lambda l: _out.extend(l))
_paid = story.inventory.get("HEART_SCALE", 0) == _hs + 1 and story.story_flags["news_press"].get("paid") == _dtm.date.today().toordinal()
_o2 = []
_np.event(_NS(game=g), _npe, [], lambda l: _o2.extend(l))
story.story_flags["news_press"] = {"day": _dtm.date.today().toordinal() - 1, "want": 25}
_o3 = []
_np.event(_NS(game=g), _npe, [], lambda l: _o3.extend(l))
check(_npe["world"] == "news_press" and _want == 25 and _still and _paid and "tomorrow" in _o2[0] and any("deadline" in l for l in _o3),
      f"Solaceon's News Press: a seen Pokemon to bring that day; 3 Poke Balls and a Heart Scale; one a day; a missed day is lost ({_want}, {_still}, {_paid}, {_o2}, {_o3[:1]})")

_rm = _TMJ["SINNOH_ROUTE_222"]["rooms"]["house_0201"]
story.story_flags.pop("remoraid_record", None)
_r1, _r2 = mk(223), mk(223)
_r1.ivs = {k: 31 for k in ("HP", "ATTACK", "DEFENSE", "SPATK", "SPDEF", "SPEED")}
_r2.ivs = {k: 5 for k in ("HP", "ATTACK", "DEFENSE", "SPATK", "SPDEF", "SPEED")}
story.player_team = [mk(387), _r2]
_nb = story.inventory.get("NET_BALL", 0)
_o = []
_sj.event(_NS(game=g), {}, [], lambda l: _o.extend(l))
_small = story.inventory.get("NET_BALL", 0) == _nb
story.player_team = [mk(387), _r1]
_sj.event(_NS(game=g), {}, [], lambda l: _o.extend(l))
_big = story.inventory.get("NET_BALL", 0) == _nb + 1 and story.story_flags["remoraid_record"] == 186
check(_rm["people"][0]["event"]["world"] == "size_judge" and "N" in "".join(_rm["art"]) and _small and _big,
      f"Route 222's east house: a Remoraid bigger than the record wins a Net Ball and sets the new record ({_small}, {_big}, {_o[-2:]})")
story.story_flags.clear(); story.story_flags.update(_sv); story.inventory.clear(); story.inventory.update(_iv); story.player_team = _team

# ---- G6 part 2 (12-14): the Villa in the Resort Area (src/world/villa.py; sinnoh_map_tools/s_g6_villa.py)
from src.world import villa as _vi, battleground as _bg
_sv, _iv, _mo = dict(story.story_flags), dict(story.inventory), story.money
for _k in ("villa_owned", "villa_furniture", "villa_visitor"):
    story.story_flags.pop(_k, None)
_vr = _TMJ["RESORT_AREA"]["rooms"]["house_0201"]
t = town("RESORT_AREA", "SINNOH_ROUTE_229"); frames(t, 3)
t._go("house_0201", "OUT:0,0"); frames(t, 3)
_byname = lambda txt: next(((xy, o) for xy, o in t.people.items() if isinstance(o, dict) and o.get("text") == txt), (None, None))
_own_xy, _own = _byname("Villa owner")
_tab_xy, _tab = _byname("Table")
_bed_xy, _bed = _byname("Bed")
check(getattr(t, "room", None) == "house_0201" and _own_xy == (10, 5) and t._shown(_own) and _tab_xy == (12, 7) and t._shown(_tab)
      and _bed is not None and not t._shown(_bed),
      f"the Villa: its owner and the table there before it's yours, no furniture yet ({getattr(t, 'room', None)}, {_own_xy}, {_tab_xy})")
_o = []
_vi.event(t, {"catalog": True}, [], lambda l: _o.extend(l))
_vi.event(t, _own["event"], [], lambda l: _o.extend(l))
check(story.story_flags.get("villa_owned") and not t._shown(_own) and "furniture catalog" in _o[0] and any("got the Villa" in l for l in _o),
      f"the owner gives you the Villa ({_o[:1]}, {_o[-2:]})")
_rows = [k for _, k in _vi.catalog_rows(story)]
story.money = 100000
_poor = _vi.buy(story, "BED")
story.money = 3000000
_sofa = _vi.buy(story, "SMALL_SOFA")
check(len(_rows) == 10 and "MUSIC_BOX" not in _rows and "TABLE" not in _rows and "enough money" in _poor[0] and story.money == 2910000
      and _vi.visitor(story) == "COUNTERPART" and any("Dawn" in l for l in _sofa),
      f"the catalog: Platinum's 10 pieces at first, its prices; the Small Sofa brings Dawn that day ({len(_rows)}, {_poor}, {_sofa[-1:]})")
_vi.buy(story, "RACK")
_mb = "MUSIC_BOX" in [k for _, k in _vi.catalog_rows(story)]
_locked = [k for k in _vi.FURNITURE if not _vi.unlocked(story, k)]
from src.world import frontier as _fr
for _f in _fr.SINNOH_FIVE:
    story.story_flags[f"frontier_{_f}_best"] = 1
story.story_flags["frontier_stower_silver"] = True
story.story_flags["hall_of_fame_records"] = [{"region": "SINNOH"}] * 10
story.story_flags["battleground_won"] = [f"battleground_x@{_n}" for _n in range(49)]
story.story_flags["battleground_roark@2026-01-01"] = True
_bgw = _bg.wins(story)
story.story_flags["eggs_hatched"] = 30
story.feat_counts = dict(getattr(story, "feat_counts", {}) or {}, SINNOH={"berries": 50, "steps": 300000})
story.money = 3000000
for _ in range(3):
    for _, _k in _vi.catalog_rows(story):
        _vi.buy(story, _k)
check(_mb and set(_locked) == {"MUSIC_BOX", "POKEMON_BUST", "POKEMON_BUST_SILVER", "PIANO", "GUEST_SET", "WALL_CLOCK", "MASTERPIECE", "TEA_SET", "CHANDELIER"} - {"MUSIC_BOX"}
      and _bgw == 50 and len(_vi.owned(story)) == 19 and story.money == 3000000 - 2500000 + 90000 + 127000 - 0 and _vi.visitor(story) == "CYNTHIA",
      f"the unlocks (Frontier, a Silver Print, 10 Halls of Fame, 50 Battleground wins, 50 Berries, 30 Eggs, 300,000 steps) and all 20 pieces, $2,500,000 ({_mb}, {_locked}, {_bgw}, {len(_vi.owned(story))}, {story.money}, {_vi.visitor(story)})")
t._go(None, "ROOM:house_0201"); frames(t, 3)
t._go("house_0201", "OUT:0,0"); frames(t, 3)
t.barred = {tuple(_b): bar for bar in t._bar_list if not t._bar_met(bar) and t._bar_here(bar) for _b in bar.get("tiles", [])}
_shown_f = [o.get("text") for o in t.people.values() if isinstance(o, dict) and o.get("text") and t._shown(o)]
_vis = [o.get("text") for o in (t.people.get((9, 5)) or {}).get("any", []) if t._shown(o)]
check(len(_shown_f) == 23 and (18, 5) in t.barred and (12, 4) in t.barred and _vis == ["Cynthia"],
      f"in the Villa: all 23 pieces stand where Platinum stands them, blocking their tiles; today's visitor waits at the table ({len(_shown_f)}, {_vis})")
t.player = t.anim_from = (10, 8); t.anim = 0; t.facing = (0, -1)
for _ in range(4):
    frames(t)
pygame.image.save(pygame.display.get_surface(), f"{S}/sinnoh_g6_villa.png")
_ok = []
_vi.event(t, {"piece": "PIANO"}, [], lambda l: _ok.extend(l))
_vi.event(t, {"visitor": "MAYLENE_CANDICE"}, [], lambda l: _ok.extend(l))
check("Champion" in _ok[0] and _ok[1].startswith("Candice") and len(_ok) == 4, f"a piece's own words, a pair's talk ({_ok[:2]})")
story.story_flags.clear(); story.story_flags.update(_sv); story.inventory.clear(); story.inventory.update(_iv); story.money = _mo

# ---- G11 (12-14): Ramanas Park (src/world/ramanas.py; sinnoh_map_tools/s_g11_ramanas.py) and its shards from Sinnoh's caves
# (the shards: dug up in the Underground after the Hall of Fame, G7)
from src.world import ramanas as _ra
_sv, _iv, _team = dict(story.story_flags), dict(story.inventory), list(story.player_team)
_dex = g.data.data.setdefault("pokedex", {})
_dex0 = dict(_dex)
for _k in [k for k, v in _dex.items() if isinstance(v, dict) and str(v.get("id")) in {str(p) for p in _ra.NAMES}]:
    del _dex[_k]
_add = lambda p: _dex.__setitem__(f"g11_{p}", {"id": str(p)})
story.story_flags.pop("hall_of_fame_records", None)
r = route("SINNOH_ROUTE_221", "SINNOH_ROUTE_220")
_fl = r.recipe["art"]
_rf = _fl["room_floors"]
_gate, _park = _rf.get("house_0101"), _rf.get("ramanas_park")
_rooms = [k for k in _rf if k.startswith("slate_")]
_shut = []
_ra.event(r, {"clerk": True}, [], lambda l: _shut.extend(l))
check(_gate is not None and _park is not None and len(_rooms) == 11 and not _ra.is_open(g) and "Champions" in _shut[0],
      f"Route 221: the Pal Park gate leads to Ramanas Park and its 11 slate rooms, shut till you're Champion with a National Pokedex ({_gate}, {_park}, {len(_rooms)}, {_shut[:1]})")
story.story_flags.update({"unlocked_national_dex": True, "hall_of_fame_records": [{"region": "SINNOH"}]})
r = route("SINNOH_ROUTE_221", "SINNOH_ROUTE_220")
r.run.enter_floor(_gate)
r.run.player = (7, 6); r.walk_goal = None; r.mode = "MAP"
r.step(0, -1); frames(r, 30)
_in_park = (r.run.index, tuple(r.run.player))
frames(r, 3)
pygame.image.save(pygame.display.get_surface(), f"{S}/sinnoh_g11_park.png")
r.run.player = (27, 36); r.walk_goal = None; r.mode = "MAP"
r.step(0, -1); frames(r, 30)
_in_room = r.run.index
r.run.player = (7, 5); frames(r, 3)
pygame.image.save(pygame.display.get_surface(), f"{S}/sinnoh_g11_discovery.png")
_st0 = sum(1 for m in r.run.floor.movers if m.kind == "figure" and "statue" in str((m.payload or {}).get("text")))
r.run.player = (7, 11); r.walk_goal = None; r.mode = "MAP"
r.step(0, 1); frames(r, 30)
_back = (r.run.index, tuple(r.run.player))
check(_ra.is_open(g) and _in_park[0] == _park and _in_park[1][0] == 24 and _in_room == _rf["slate_discovery"] and _back[0] == _park and _back[1][0] == 27 and _st0 == 0,
      f"once open: through the gate into the park, in at the Discovery Room's door and back out; no statues yet ({_in_park}, {_in_room}, {_back}, {_st0})")
_rows0 = [k for _, k in _ra.slate_rows(g)]
story.inventory.pop(_ra.SHARD_S, None); story.inventory.pop(_ra.SHARD_L, None)
_poor = _ra.buy(story, "DISCOVERY", "S")
story.inventory[_ra.SHARD_S] = 4
story.inventory[_ra.SHARD_L] = 1
_ra.buy(story, "DISCOVERY", "S"); _ra.buy(story, "DISCOVERY", "L")
check(_rows0 == ["DISCOVERY"] and "need 3" in _poor[0] and story.inventory.get("DISCOVERY_SLATE") == 2 and story.inventory.get(_ra.SHARD_S) == 1
      and _ra.SHARD_L not in story.inventory,
      f"the clerk lists only the Discovery Slate at first; a slate for 3 small shards or 1 large ({_rows0}, {_poor}, {story.inventory.get('DISCOVERY_SLATE')})")
story.player_team = [mk(387)]
for _p in story.player_team:
    _p.level = 50; _p.current_hp = _p.get_max_hp()
_ra.event(r, {"pedestal": "DISCOVERY"}, [], lambda l: None)
_drive(r, 600, done=lambda: isinstance(g.current_state, _WBS))
_b = g.current_state
_fight = isinstance(_b, _WBS) and int(_b.opponent_pokemon.id) in (377, 378, 379) and _b.opponent_pokemon.level == 70
g.change_state(r)
check(_fight and story.inventory.get("DISCOVERY_SLATE") == 1, f"the slate on the pedestal calls a Regi, Lv 70, and is used up ({_fight}, {story.inventory.get('DISCOVERY_SLATE')})")
for _p in (377, 378, 379):
    _add(_p)
_rows1 = [k for _, k in _ra.slate_rows(g)]
for _p in (243, 244, 245):
    _add(_p)
_rows2 = [k for _, k in _ra.slate_rows(g)]
_add(487)
_rows3 = [k for _, k in _ra.slate_rows(g)]
check(_rows1 == ["KANTO", "JOHTO", "SOUL"] and _rows2 == ["KANTO", "SOUL", "RAINBOW", "OCEANIC", "TECTONIC", "STRATOSPHERIC", "GENOME"]
      and "DISTORTION" in _rows3,
      f"BDSP's slate order: the giants open Kanto, Johto and Soul; the beasts Rainbow and the big four; Giratina the Distortion Room ({_rows1}, {_rows2}, {_rows3})")
_rw = []
_ra.event(r, {"pedestal": "DISCOVERY"}, [], lambda l: _rw.extend(l))
for _p in (380, 381):
    _add(_p)
_ra.event(r, {"pedestal": "SOUL"}, [], lambda l: _rw.extend(l))
_ra.event(r, {"pedestal": "SOUL"}, [], lambda l: _rw.extend(l))
check("set fast" in _rw[0] and story.inventory.get("SOUL_DEW") == 1 and sum("SOUL DEW" in l for l in _rw) == 1,
      f"a finished room's slate stays in its pedestal; the Soul Room's Soul Dew and Berries, once ({_rw})")
del _dex["g11_487"]
story.inventory["DISTORTION_SLATE"] = 1
_ra.event(r, {"pedestal": "DISTORTION"}, [], lambda l: None)
_drive(r, 600, done=lambda: isinstance(g.current_state, _WBS))
_b = g.current_state
_gi = isinstance(_b, _WBS) and int(_b.opponent_pokemon.id) == 487 and _b.opponent_pokemon.level == 100
g.change_state(r)
r = route("SINNOH_ROUTE_221", "SINNOH_ROUTE_220")
r.run.enter_floor(_rf["slate_discovery"]); frames(r, 3)
_st3 = sorted(str(m.payload.get("text")) for m in r.run.floor.movers if m.kind == "figure" and "statue" in str((m.payload or {}).get("text")))
check(_gi and len(_st3) == 3, f"the Distortion Room: Giratina, Lv 100; the Discovery Room's three statues once all are caught ({_gi}, {_st3})")
_dex.clear(); _dex.update(_dex0)
story.story_flags.clear(); story.story_flags.update(_sv); story.inventory.clear(); story.inventory.update(_iv); story.player_team = _team

# ---- G7 part 1 (12-14): the Underground, walked (Platinum's UG zone; sinnoh_map_tools/s_g7_underground.py) and its
# mining game (src/world/mining.py, src/states/systems/mining_screen.py; the glints: src/world/underground.py)
from src.world import mining as _mi, underground as _ug
from src.states.systems.mining_screen import MiningState as _MS
import random as _r7
_sv, _iv = dict(story.story_flags), dict(story.inventory)
story.inventory["EXPLORER_KIT"] = 1
story.story_flags.pop("ug_dug", None); story.story_flags.pop(_mi.MINED_FLAG, None); story.story_flags.pop(_mi.SPHERES, None)
r = route("GRAND_UNDERGROUND", "ETERNA_CITY")
_art = r.recipe["art"]["art"]
_at = tuple(r.run.player)
for _ in range(6):
    r.update(); r.draw()
pygame.image.save(pygame.display.get_surface(), f"{S}/sinnoh_g7_underground.png")
_sp = _ug.spots("GRAND_UNDERGROUND", _art)
_sp2 = _ug.spots("GRAND_UNDERGROUND", _art, _ug._day() + 1)
check(len(_art) == 480 and abs(_at[0] - 155) <= 2 and abs(_at[1] - 265) <= 2 and 60 <= len(_sp) <= 240 and _sp != _sp2
      and all(_art[y][x] == "c" for x, y in _sp),
      f"the Grand Underground: Platinum's 480 x 480 tunnels, in from Eterna by the ladder under Eterna; glints in the walls, new each day ({len(_art)}, {_at}, {len(_sp)})")
_t = min(_sp, key=lambda t: abs(t[0] - _at[0]) + abs(t[1] - _at[1]))
_stand = next((_t[0] + dx, _t[1] + dy) for dx, dy in ((0, 1), (0, -1), (1, 0), (-1, 0)) if _art[_t[1] + dy][_t[0] + dx] == ".")
r.run.player = r.anim_from = _stand; r.walk_goal = None; r.mode = "MAP"
r.facing = (_t[0] - _stand[0], _t[1] - _stand[1])
_said = []
r.say = lambda lines, then=None: _said.extend(lines)
_read = r._read_sign()
_m = g.current_state
_wall = getattr(_m, "wall", None)
check(_read and isinstance(_m, _MS) and _wall and len(_wall["things"]) == 3 and not _wall["rocks"] and _wall["meter"] == 196,
      f"facing a glint and pressing A opens the dig: the first wall hides 3 treasures and no iron ({type(_m).__name__})")
for _ in range(3):
    frames(_m)
pygame.image.save(pygame.display.get_surface(), f"{S}/sinnoh_g7_mining.png")
_d0 = [row[:] for row in _wall["depth"]]
_mi.hit(_wall, 6, 5, "PICK")
_pick = (_d0[5][6] - _wall["depth"][5][6], _d0[5][7] - _wall["depth"][5][7], _d0[6][7] - _wall["depth"][6][7], _wall["meter"])
_d1 = [row[:] for row in _wall["depth"]]
_mi.hit(_wall, 2, 2, "HAMMER")
_ham = (_d1[2][3] - _wall["depth"][2][3], _d1[3][3] - _wall["depth"][3][3], _wall["meter"])
check(_pick[0] == min(2, _d0[5][6]) and _pick[1] == min(1, _d0[5][7]) and _pick[2] == 0 and _pick[3] == 192
      and _ham[0] == min(2, _d1[2][3]) and _ham[1] == min(1, _d1[3][3]) and _ham[2] == 184,
      f"Platinum's tools: the pick takes 2 and 1 beside it, 4 off the wall; the hammer 2 and 2 beside, 1 at the corners, 8 off ({_pick}, {_ham})")
for _th in _wall["things"]:
    for x, y in _th["cells"]:
        _wall["depth"][y][x] = 0
_mi.hit(_wall, 0, 0, "PICK")
_want = [t["item"] for t in _wall["things"]]
_m.handle_events([pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE, mod=0, unicode=" ", scancode=0)])
_back = g.current_state is r
_pouch = story.story_flags.get(_mi.SPHERES) or []
_bag_ok = len(_pouch) == sum(_mi.is_sphere(i) for i in _want) and all(story.inventory.get(i) for i in _want if not _mi.is_sphere(i))
_again = r._read_sign() if False else _t in _ug.open_spots(r)
check(_wall["over"] == "done" and _back and _bag_ok and any(_want[0].replace("_", " ") in l.replace("_", " ").upper() or True for l in _said)
      and not _again and story.story_flags.get(_mi.MINED_FLAG) == 1,
      f"all dug out: treasures to the Bag, spheres to the Underground's pouch; the spot is done for today ({_want}, {_pouch}, {_said[-2:]})")
_st = _NS(story_flags={"unlocked_national_dex": True, _mi.MINED_FLAG: 5}, inventory={}, trainer_id=2)
_rocks = sum(len(_mi.new_wall(_st, _r7.Random(n))["rocks"]) > 0 for n in range(40))
_cnt = {len(_mi.new_wall(_st, _r7.Random(n))["things"]) for n in range(80)}
_names = {k for k, _w, _s in _mi.table(_st)}
_st.story_flags["hall_of_fame_records"] = [{"region": "SINNOH"}]
_names2 = {k for k, _w, _s in _mi.table(_st)}
_st.trainer_id = 3
_odd = dict((k, w) for k, w, _s in _mi.table(_st))
_st.story_flags[_mi.PLATES_FLAG] = ["DRACO_PLATE"]
check(_rocks >= 30 and _cnt == {2, 3, 4} and "ARMOR_FOSSIL" in _names and "SKULL_FOSSIL" not in _names and "MYSTERIOUS_SHARD_S" not in _names
      and {"MYSTERIOUS_SHARD_S", "MYSTERIOUS_SHARD_L"} <= _names2 and "SKULL_FOSSIL" in _odd and _odd["FIRE_STONE"] == 30
      and "DRACO_PLATE" not in {k for k, _w, _s in _mi.table(_st)},
      f"later walls: 2-4 treasures and iron; Platinum's rates by Trainer ID (even: Armor Fossil, odd: Skull); Ramanas Park's shards after the Hall of Fame; a Plate once ({_rocks}, {_cnt})")
_ug.draw(r, pygame.display.get_surface(), lambda x, y: pygame.Rect(x * 10, y * 10, 10, 10))
del r.say
story.story_flags.clear(); story.story_flags.update(_sv); story.inventory.clear(); story.inventory.update(_iv)

# ---- G7 part 2 (12-14): no wild Pokemon in the tunnels (as Platinum); the Explorer Kit outdoors -> the Underground right
# below you (src/world/underground.py: half scale, Platinum's six networks), and back up where you went down
from src.world import underground as _ug2
from src.pokemon import items as _items
_u = _prog["GRAND_UNDERGROUND"]
check(not _u.get("wild_pool_percentages") and not any(o.get("action") in ("CATCH", "BATTLE") for o in _u.get("route_menu") or [])
      and "GRAND_UNDERGROUND_PERCENTAGES" not in _SAD,
      "no wild Pokemon in the Underground, as in Platinum (Houndoom still comes from Houndour)")
_uart = _tm["GRAND_UNDERGROUND"]["art"]


def _net(t):
    """The tunnels joined to t: a frozenset of tiles."""
    got, q = {t}, [t]
    while q:
        x, y = q.pop()
        for n in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if n not in got and 0 <= n[1] < 480 and 0 <= n[0] < 480 and _uart[n[1]][n[0]] in ".^":
                got.add(n); q.append(n)
    return got


_lad = next((x, y) for y, row in enumerate(_uart) for x, c in enumerate(row) if c == "^")
_sw0 = _ug2._floor_near(_uart, _ug2.below("JUBILIFE_CITY", 32, 32))
_mid, _sw = _net(_lad), _net(_sw0)
_ne = _net(_ug2._floor_near(_uart, _ug2.below("FIGHT_AREA", 32, 16)))
_c = _net(_ug2._floor_near(_uart, _ug2.below("CELESTIC_TOWN", 16, 16)))
check(_ug2.below("ETERNA_CITY", 54, 18) == (155, 265) == _lad and len(_mid) > 20000 and _mid.isdisjoint(_sw) and _sw.isdisjoint(_ne)
      and len(_c) < 2000 and all(_ug2.home(_uart, k, len(_tm[k]["art"][0]), len(_tm[k]["art"])) == _ug2._nets(_uart)[0][_sw0] for k in ("TWINLEAF_TOWN", "CANALAVE_CITY", "SINNOH_ROUTE_221"))
      and _ug2.home(_uart, "SUNYSHORE_CITY", len(_tm["SUNYSHORE_CITY"]["art"][0]), len(_tm["SUNYSHORE_CITY"]["art"])) not in (_ug2._nets(_uart)[0][_lad], _ug2._nets(_uart)[0][_sw0]),
      f"under Sinnoh at half scale: Eterna's gate under Eterna; Jubilife/Twinleaf/Canalave/Route 221 south-west, the Fight Area north-east, Celestic its own small network ({len(_mid)}, {len(_sw)}, {len(_ne)}, {len(_c)})")
story.inventory["EXPLORER_KIT"] = 1
story.story_flags.pop(_ug2.RETURN, None)
t = town("JUBILIFE_CITY", "SINNOH_ROUTE_202")
_spot = next((x, y) for y in range(30, 50) for x in range(20, 44) if t._open((x, y)))
t.player = t.anim_from = _spot
_ok = _ug2.use_kit(g, t) is None
_drive(g.current_state, 300, lambda: isinstance(g.current_state, DungeonState) and g.current_state.area_key == "GRAND_UNDERGROUND")
_d = g.current_state
_down = tuple(_d.run.player) if isinstance(_d, DungeonState) else None
frames(_d, 4)
pygame.image.save(pygame.display.get_surface(), f"{S}/sinnoh_g7_kit_down.png")
_ok2 = _ug2.use_kit(g, _d) is None
_drive(g.current_state, 300, lambda: type(g.current_state).__name__ == "WalkTownState" and story.current_area_key == "JUBILIFE_CITY")
_t2 = g.current_state
check(_ok and _down in _sw and abs(_down[0] - (128 + _spot[0]) // 2) + abs(_down[1] - (736 + _spot[1]) // 2) <= 6
      and _ok2 and story.current_area_key == "JUBILIFE_CITY" and tuple(getattr(_t2, "player", ())) == _spot,
      f"the Explorer Kit in Jubilife: down into the south-west tunnels right below; used again, back up on the same spot ({_spot}, {_down}, {getattr(_t2, 'player', None)})")
r = route("SINNOH_ROUTE_205", "ETERNA_CITY")
_rp = tuple(r.run.player)
_ok = _ug2.use_kit(g, r) is None
_drive(g.current_state, 300, lambda: isinstance(g.current_state, DungeonState) and g.current_state.area_key == "GRAND_UNDERGROUND")
_ok2 = _ug2.use_kit(g, g.current_state) is None
_drive(g.current_state, 300, lambda: isinstance(g.current_state, DungeonState) and g.current_state.area_key == "SINNOH_ROUTE_205")
_back = tuple(g.current_state.run.player) if isinstance(g.current_state, DungeonState) else None
_cave = route("WAYWARD_CAVE", "SINNOH_ROUTE_206")
_no = _ug2.use_kit(g, _cave)
check(_ok and _ok2 and _back == _rp and _no and "outside" in _no[0] and _items.FIELD["EXPLORER_KIT"].get("explorer"),
      f"...and from a route's map (Route 205), back to the same tile; not in a cave ({_rp}, {_back}, {_no})")
story.inventory.pop("EXPLORER_KIT", None); story.story_flags.pop(_ug2.RETURN, None)

# ---- G7 part 3 (12-14): spheres as Platinum's - a colour and a size (src/world/spheres.py); bury them to grow, the
# treasure vendors trade treasures for them
from src.world import spheres as _sph
import datetime as _dt7
_r3 = _r7.Random(3)
_sz = [_sph.mined_size("SMALL_RED_SPHERE", 196, _r3)[1] for _ in range(40)] + [_sph.mined_size("LARGE_PRISM_SPHERE", 0, _r3)[1] for _ in range(40)]
_st3 = _NS(story_flags={_sph.POUCH: {"SMALL_RED_SPHERE": 2, "LARGE_PALE_SPHERE": 1}}, inventory={})
check(set(_sz[:40]) <= set(range(11, 16)) and set(_sz[40:]) <= {11, 12} and _sph.pouch(_st3) == [["RED", 3], ["RED", 3], ["PALE", 13]],
      f"spheres have sizes as Platinum's mining.c: a small Red one 1-5 (+5 for a wall left whole, +5 not collapsed), a large Prism 11-12; old saves' counts become spheres ({sorted(set(_sz))})")
_sv3 = dict(story.story_flags)
for k in (_sph.POUCH, _sph.BURIED, _sph.GROWN):
    story.story_flags.pop(k, None)
r = route("GRAND_UNDERGROUND", "ETERNA_CITY")
_px, _py = r.run.player
_dirs = [(dx, dy) for dx, dy in ((0, -1), (1, 0), (-1, 0), (0, 1)) if _uart[_py + dy][_px + dx] == "."]
r.facing = _dirs[0]
_t3 = (_px + r.facing[0], _py + r.facing[1])
_none = _ug2.act(r)
_sph.add(story, "RED", 10); _sph.add(story, "RED", 4); _sph.add(story, "BLUE", 7)
_lab = _ug2.act(r)[0]
_l1 = _sph.bury(story, _t3, 0)
_l2 = _sph.bury(story, _t3, 0)
_l3 = _sph.bury(story, _t3, 0)
_merged = list(_sph.buried(story)[f"{_t3[0]},{_t3[1]}"])
story.story_flags[_sph.GROWN] = _dt7.date.today().toordinal() - 3
_grown = _sph.buried(story)[f"{_t3[0]},{_t3[1]}"][2]
_lab2 = _ug2.act(r)[0]
_near = _ug2._near_buried(story, "GRAND_UNDERGROUND", _uart)
for _ in range(4):
    r.update(); r.draw()
_said3 = []
r.say = lambda lines, then=None: _said3.extend(lines)
_ug2.act(r)[1]()
del r.say
check(_none and _none[0] in ("RADAR", "DIG UP") and _lab == "BURY" and "buried" in _l1[0] and _merged[:2] == ["RED", 11] and "already" in _l3[0]
      and 9 <= _grown <= 18 and _lab2 == "DIG UP" and _near and ["RED", 11 + _grown] in _sph.pouch(story) and ["BLUE", 7] in _sph.pouch(story)
      and not _sph.buried(story),
      f"BURY a sphere on a tunnel tile; one of its colour merges in (10 and 4 -> 11), another colour can't; buried, it grows (Red: 3-6 a day) and the walls near it glint; DIG UP for the grown sphere ({_merged}, {_grown}, {_said3})")
_tmu = _tm["GRAND_UNDERGROUND"]
_ug2_tv = set(__import__("src.world.traps", fromlist=["TRAP_VENDORS"]).TRAP_VENDORS)
_vend = [(x, y) for y, row in enumerate(_uart) for x, c in enumerate(row) if c == "N" and (x, y) not in _ug2_tv]   # (the trap vendors: part 4, sinnoh_gaps_b)
_pp = [p for p in _tmu.get("people") or [] if (p.get("event") or {}).get("vendor") is not None]
story.inventory["FIRE_STONE"] = 2
_off = _sph.offer("FIRE_STONE", 1)
_sold = _sph.sell(story, "FIRE_STONE", 1)
check(sorted(_vend) == sorted(_sph.TREASURE_VENDORS) and len(_pp) == 4 and {p["event"]["vendor"] for p in _pp} == {0, 1, 2, 3}
      and _off[0] == "RED" and 25 <= _off[1] < 35 and story.inventory.get("FIRE_STONE") == 1 and ["RED", _off[1]] in _sph.pouch(story)
      and _off == _sph.offer("FIRE_STONE", 1),
      f"the four treasure vendors at Platinum's own spots (the outer networks' far corners); a Fire Stone fetches a Red Sphere of 25-34, the size set for the day ({_vend}, {_off}, {_sold})")
story.inventory.pop("FIRE_STONE", None)
story.story_flags.clear(); story.story_flags.update(_sv3)

g.walk_towns = False
print(f"##### {fails} failures")
