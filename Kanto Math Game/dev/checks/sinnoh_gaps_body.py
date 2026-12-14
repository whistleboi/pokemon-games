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

g.walk_towns = False
print(f"##### {fails} failures")
