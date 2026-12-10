# Battle backgrounds from each region's own game (main 11-23, src/world/battle_bg.py): a walked region's
# assets/graphics/battle_bg/<REGION>/index.json picks by area, kind of battle, terrain and time of day; a Gym it doesn't name
# keeps its own (Kanto's custom Gyms); a region with no index is untouched (the menu regions).
#   bash dev/checks/run.sh battle_bg
import json, os, tempfile, datetime
import pygame
from src.world import battle_bg as bbg

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


tmp = tempfile.mkdtemp(prefix="bbg_")
_folder = bbg.folder
bbg.folder = lambda game, region: os.path.join(tmp, str(region).upper())
story.enter_region("JOHTO")
reg = str(story.area_region("VIOLET_CITY")).upper()
check(reg == "JOHTO", f"Violet City is in Johto ({reg})")
d = os.path.join(tmp, reg); os.makedirs(d)
for n in ("grass_summer.png", "grass_summer_night.png", "grass.png", "grass_night.png", "cave.png", "water.png", "r29.png", "town_w.png", "town_t.png", "gym.png", "lead.png", "e1.png", "e2.png"):
    pygame.image.save(pygame.Surface((8, 8)), os.path.join(d, n))
json.dump({"terrain": {"grass": "grass.png", "cave": "cave.png", "water": "water.png"},
           "areas": {"JOHTO_ROUTE_29": "r29.png",
                     "VIOLET_CITY": {"wild": "town_w.png", "trainer": "town_t.png", "gym": "gym.png", "leader": "lead.png",
                                     "elite": ["e1.png", "e2.png"]}}}, open(os.path.join(d, "index.json"), "w"))
bbg._INDEX.clear()
noon, night = datetime.datetime(2026, 1, 1, 12), datetime.datetime(2026, 1, 1, 23)
name = lambda p: os.path.basename(p) if p else None

print("1) by area and kind")
check(name(bbg.pick(g, "JOHTO_ROUTE_29", water=False, now=noon)) == "r29.png", "one picture for an area")
check(name(bbg.pick(g, "VIOLET_CITY", water=False, now=noon)) == "town_w.png", "wild")
check(name(bbg.pick(g, "VIOLET_CITY", trainer=True, water=False, now=noon)) == "town_t.png", "trainer")
check(name(bbg.pick(g, "VIOLET_CITY", gym=True, trainer=True, water=False, now=noon)) == "gym.png", "Gym trainer")
check(name(bbg.pick(g, "VIOLET_CITY", gym=True, leader=True, water=False, now=noon)) == "lead.png", "Gym Leader")
check(bbg.pick(g, "JOHTO_ROUTE_29", gym=True, leader=True, water=False, now=noon) is None, "a Gym in an area naming only one picture: its own (None)")
_ent = bbg.index(g, reg)["areas"]["VIOLET_CITY"]; _gl = (_ent.pop("gym"), _ent.pop("leader"))
check(bbg.pick(g, "VIOLET_CITY", gym=True, leader=True, trainer=True, water=False, now=noon) is None, "a Gym town naming only trainer / wild: the Gym keeps its own (None)")
_ent["gym"], _ent["leader"] = _gl
check(name(bbg.pick(g, "VIOLET_CITY", gym=True, elite_index=1, water=False, now=noon)) == "e2.png", "Elite Four by place")
check(name(bbg.pick(g, "VIOLET_CITY", gym=True, elite_index=9, water=False, now=noon)) == "e2.png", "a place past the list: the last")

print("2) terrain and time")
area = next((k for k, a in g.loader.area_data.get("STORY_PROGRESSION", {}).items()
             if str(story.area_region(k)).upper() == reg and k not in ("JOHTO_ROUTE_29", "VIOLET_CITY")
             and bbg.TERRAIN.get(str(a.get("battle_type") or "").lower()) == "grass"), None)
check(area is not None, f"a grass area in {reg}: {area}")
if area:
    check(name(bbg.pick(g, area, water=False, now=noon)) == "grass.png", f"{area}: the region's grass")
    check(name(bbg.pick(g, area, water=False, now=night)) == "grass_night.png", f"{area} at night: its night picture")
    check(name(bbg.pick(g, area, water=True, now=noon)) == "water.png", f"{area} on the water: water")
    check(bbg.pick(g, area, gym=True, water=False, now=noon) is None, "a Gym the index doesn't name: its own (None)")
    _jul, _julnight = datetime.datetime(2026, 2, 1, 12), datetime.datetime(2026, 2, 1, 23)   # (February: Black 2's summer)
    check(name(bbg.pick(g, area, water=False, now=_jul)) == "grass_summer.png", f"{area} in summer: its summer picture (Unova 11-24)")
    check(name(bbg.pick(g, area, water=False, now=_julnight)) == "grass_summer_night.png", f"{area} on a summer night: both")
    check(name(bbg.pick(g, area, water=False, now=datetime.datetime(2026, 3, 1, 12))) == "grass.png", f"{area} in autumn with no autumn picture: the plain one")

print("3) no index: untouched")
check(bbg.pick(g, "PALLET_TOWN", water=False, now=noon) is None, "Kanto (no index in the test folder): None")
bbg.folder = _folder; bbg._INDEX.clear()
real = [r for r in ("KANTO", "JOHTO", "HOENN", "SINNOH", "UNOVA", "ORANGE", "ORRE") if bbg.index(g, r)]
print("   regions with their own index now:", real or "none yet")

print("4) event Leaders and trainers in a Gym's room (Orange 11-23)")
from src.states.battle import TrainerBattleState as _TBS
bbg.folder = lambda game, region: os.path.join(tmp, str(region).upper()); bbg._INDEX.clear()
_seen = []
_pick = bbg.pick
bbg.pick = lambda *a, **k: (_seen.append(k) or _pick(*a, **dict(k, water=False, now=noon)))
story.current_area_key = "VIOLET_CITY"
_g0 = getattr(g, "walk_town_room", None)
g.walk_town_room = None
_seen.clear(); _TBS(g, [mk(19)], trainer_class="GYM_LEADER", trainer_name="Falkner", area_name="VIOLET_CITY", trainer_img_name="falkner")
check(_seen and _seen[0].get("leader"), f"a Leader met through an event asks for the Leader's picture ({_seen[:1]})")
_seen.clear(); _TBS(g, [mk(19)], trainer_class="YOUNGSTER", trainer_name="Joey", area_name="VIOLET_CITY", trainer_img_name="youngster")
check(_seen and not _seen[0].get("gym") and not _seen[0].get("leader"), f"an ordinary trainer outside: the trainer picture ({_seen[:1]})")
g.walk_town_room = ("VIOLET_CITY", "gym")
_seen.clear(); _TBS(g, [mk(19)], trainer_class="BIRD_KEEPER", trainer_name="Rod", area_name="VIOLET_CITY", trainer_img_name="bird_keeper")
check(_seen and _seen[0].get("gym"), f"a trainer inside the Gym's room: the Gym's picture ({_seen[:1]})")
g.walk_town_room = _g0
_seen.clear(); _TBS(g, [mk(19)], trainer_class="GYM_LEADER", trainer_name="Falkner", area_name="VIOLET_CITY", trainer_img_name="falkner",
                   battle_type="gym", is_boss_battle=True)
check(_seen and _seen[0].get("leader") and _seen[0].get("gym"), f"a Gym Leader in the Gym (battle_type gym) asks the index for the Leader's picture ({_seen[:1]})")
bbg.pick = _pick; bbg.folder = _folder; bbg._INDEX.clear()

print("5) a Gym town listing several pictures isn't a League (Hoenn 11-24)")
bbg.folder = lambda game, region: os.path.join(tmp, str(region).upper()); bbg._INDEX.clear()
_vg = g.loader.area_data["STORY_PROGRESSION"].get("VIOLET_CITY") or {}
_saved_bg = _vg.get("backgrounds")
_vg["backgrounds"] = dict(_saved_bg or {}, gym=["a.png", "b.png"])
_seen = []
_pick = bbg.pick
bbg.pick = lambda *a, **k: (_seen.append(k) or _pick(*a, **dict(k, water=False, now=noon)))
story.get_gym_battle_background("VIOLET_CITY", 0, True)
check(_seen and _seen[0].get("leader") and _seen[0].get("elite_index") is None, f"Violet's Leader with two Gym pictures: the Leader's, not an Elite Four place ({_seen[:1]})")
bbg.pick = _pick; bbg.folder = _folder; bbg._INDEX.clear()
if _saved_bg is None:
    _vg.pop("backgrounds", None)
else:
    _vg["backgrounds"] = _saved_bg

print("6) a battle loads one by path")
from src.states.battle import TrainerBattleState
p = os.path.join(d, "gym.png")
b = TrainerBattleState(g, [mk(19)], trainer_class="YOUNGSTER", trainer_name="Joey", area_name=story.current_area_key, background_image=p)
check(b.background is not None, "background_image given as a path loads")
print("platforms under both sides where the region's own scenes have none (12-06: Kalos, Alola, Hisui; DS-style)")
from src.world import battle_bg as _B
from src.vfx import animations as _an
def _pic(reg, stem):   # (12-07: the HD pictures are JPGs; a branch may still have the old PNGs)
    return next((q for q in (os.path.join(_B.folder(g, reg), stem + e) for e in (".jpg", ".png")) if os.path.isfile(q)), stem)


for _reg, _f in (("ALOLA", "kusa1"), ("KALOS", "kusa"), ("HISUI", "HORSESHOE_PLAINS")):
    _p = _pic(_reg, _f)
    check(_B.wants_platforms(g, _p), f"{_reg}: platforms drawn on its own pictures")
_sp = os.path.join(_B.folder(g, "SINNOH"), sorted(f for f in os.listdir(_B.folder(g, "SINNOH")) if f.endswith(".png"))[0])
check(not _B.wants_platforms(g, _sp), "Sinnoh: Platinum's own platforms, none drawn over them")
story.enter_region("ALOLA")
_p = _pic("ALOLA", "kusa1")
b = TrainerBattleState(g, [mk(19)], trainer_class="YOUNGSTER", trainer_name="Joey", area_name=story.current_area_key, background_image=_p)
_plain = pygame.transform.scale(pygame.image.load(_p).convert(), b.background.get_size())
_fx, _fy = _an.feet_spot(g, "opponent")
_a, _b2 = b.background.get_at((int(_fx), int(_fy)))[:3], _plain.get_at((int(_fx), int(_fy)))[:3]
check(sum(_a) > sum(_b2) + 30, f"a battle in Alola: a lighter platform under the foe's feet ({_b2} -> {_a})")
print("Dynamax / Gigantamax Pokemon giant on the map, not in the classic battle (Jordan 12-07)")
from src.states.overworld import dungeon as _dn0
from src.vfx import animations as _an
from src.pokemon.data import Pokemon as _P
_dm = _P(g.loader.fetch_specific(143, form="normal"), g.assets); _dm.raid_stage = 2
_gm = _P(g.loader.fetch_specific(25, form="gmax"), g.assets)
_nm = _P(g.loader.fetch_specific(25, form="normal"), g.assets)
check(_dn0.is_giant(_dm) and _dn0.is_giant(_gm) and not _dn0.is_giant(_nm), "a raid boss and a G-Max one count as giant, a plain one doesn't")
check(not hasattr(_an, "giant_sprite"), "the classic battle draws them as before")
check(_dn0.GIANT_H > _dn0.DungeonState.JUMBO, f"giant on the map: {_dn0.GIANT_H} px tall (jumbo {_dn0.DungeonState.JUMBO})")
print("your Pokemon in live 3D: at least a tile tall (Jordan 12-07)")
from src.states.overworld import dungeon as _dn
for _pid in (813, 25, 143):
    _m = mk(_pid)
    _s = pygame.Surface((64, 64), pygame.SRCALPHA); _s.fill((255, 0, 0, 255), (16, 24, 32, 40))
    _t = _dn.follower_height(_m, _s, 1.5) * _s.get_bounding_rect().height / _s.get_height()
    check(_t >= 0.99, f"{_m.display_name}: {_t:.2f} tiles")
print("a Max Raid at its den on the map: its own view (Jordan 12-07) - walking sprites, the stage raid-lit, clouds")
from src.states.overworld import raid_view as _rv
class _Play:   # (just what the view asks of the walking map)
    game, facing = g, (0, 1)
    def _follower_img(self, mon, facing):
        s = pygame.Surface((40, 40), pygame.SRCALPHA); s.fill((200, 80, 60, 255) if facing == (0, 1) else (60, 80, 200, 255), (8, 4, 24, 32)); return s
    def _trainer_img(self, info, facing=(0, 1)):
        return self._follower_img(None, facing)
    def _player_img(self):
        return self._follower_img(None, self.facing)
class _Den:
    x, y, size = 10, 10, 2
_vb = TrainerBattleState(g, [mk(19)], trainer_class="YOUNGSTER", trainer_name="Joey", area_name=story.current_area_key)
_view = _rv.RaidView(_Play(), _Den(), _vb)
_was_state, _was_look = g.current_state, _an.LOOK
_an.LOOK = _view
try:
    g.current_state = None
    check(_an.look() is None, "another screen showing: the classic look")
    g.current_state = _vb
    _foe, _me = _an.battle_sprite(_dm, "opponent"), _an.battle_sprite(_nm, "player")
    check(abs(_foe.get_height() - g.height * _rv.GIANT) <= 2, f"the boss its walking sprite, {_foe.get_height()} px tall")
    check(_me.get_at((_me.get_width() // 2, _me.get_height() // 2))[2] > 150, "your Pokemon its walking sprite from behind")
    check(_an.feet_spot(g, "opponent") == _view.feet("opponent"), "the boss's spot is the view's")
    _stage = pygame.Surface((g.width, 540)); _stage.fill((90, 150, 230))
    _bg = _view.background(_stage)
    _c = _bg.get_at((g.width // 2, 10))
    check(_bg.get_width() == g.width and _c[0] > _c[1] and _c[2] > _c[1], f"the stage in the raid's red-purple light ({tuple(_c)[:3]})")
    _scr = pygame.Surface((g.width, g.height)); _scr.fill((0, 0, 0))
    _view.draw_clouds(_scr)
    _avg = pygame.transform.average_color(_scr, pygame.Rect(0, 0, g.width, int(g.height * 0.5)))
    check(_avg[2] > _avg[1] and _avg[2] > 8, f"purple clouds swirl round the boss (sky average {tuple(_avg)[:3]})")
finally:
    g.current_state, _an.LOOK = _was_state, _was_look
print("a Titan (Scarlet/Violet): its own battle - the map behind your back, the Titan huge, round two's aura (Jordan 12-08)")
from src.states.overworld import titan_view as _tv
from src.utils import Utils
_kl = {"name": "Klawf", "class": "POKEMON", "team": [950], "no_catch": True, "is_boss_battle": True}
check(_tv.titan(_kl) == 1 and _tv.titan(dict(_kl, totem={"aura": {"DEF": 1}})) == 2, "Klawf alone, no Poke Balls: a Titan, round two with its aura")
check(_tv.titan(dict(_kl, no_catch=False)) == 0 and _tv.titan(dict(_kl, team=[19])) == 0 and _tv.titan({"class": "GYM_LEADER", "team": [950]}) == 0,
      "a catchable one, another kind, a trainer: no Titan")
check(_tv.titan({"titan": 2, "team": [1]}) == 2, "a battle may say it is one (\"titan\")")
class _TPlay(_Play):
    def draw_backdrop(self, screen):
        screen.fill((40, 160, 60))
        if self._player_img() is not None:
            screen.fill((255, 255, 255), (g.width // 2 - 20, g.height // 2 - 40, 40, 80))
_was_state, _was_look = g.current_state, _an.LOOK
try:
    _tb = TrainerBattleState(g, [mk(19)], trainer_class="POKEMON", trainer_name="Klawf", area_name=story.current_area_key)
    _tp = _TPlay()
    g.current_state = _tp
    _v1 = _tv.start(g, _tb, _kl)
    g.current_state = _tb
    check(_v1 is not None and _an.LOOK is _v1 and _tb.titan_view is _v1, "the battle takes the Titan view")
    _c = _tb.background.get_at((g.width // 2, g.height // 2))
    check(_c[1] > 120 and _c[0] < 100, f"its place the map you stood on, you off it ({tuple(_c)[:3]})")
    _foe = _an.battle_sprite(_dm, "opponent")
    check(abs(_foe.get_height() - g.height * _tv.TitanView.GIANT) <= 2, f"the Titan huge: {_foe.get_height()} px")
    _v2 = _tv.TitanView(_tp, _tb, 2)
    _an.LOOK = _v2
    _foe2 = _an.battle_sprite(_dm, "opponent")
    check(_foe2.get_height() > _foe.get_height(), "round two: grown on the Herba Mystica")
    _tb.opponent_pokemon, _tb.opponent_hp = _dm, 10
    _scr = pygame.Surface((g.width, g.height)); _scr.fill((0, 0, 0))
    _v2.draw_field(_scr)
    _avg = pygame.transform.average_color(_scr, pygame.Rect(0, 0, g.width, int(g.height * 0.6)))
    check(_avg[0] > _avg[1] + 3, f"round two: its pink-red aura ({tuple(_avg)[:3]})")
    _fx, _fy = _v2.feet("player")
    check(_fy < Utils.get_full_dialogue_rect(g).top and _v2.YOU[0][1] * g.height < Utils.get_full_dialogue_rect(g).top,
          "you and your Pokemon stand clear of the text box")
finally:
    g.current_state, _an.LOOK = _was_state, _was_look
print("a Titan's round two: Arven battles beside you, the Titan at twice its HP (Jordan 12-08: \"as in scarlet\")")
_k2 = dict(_kl, totem={"aura": {"DEF": 1}})
_p2 = _tv.prepare(_k2)
_pt = (_p2.get("battle_options") or {}).get("partner") or {}
check(_p2["battle_options"].get("double") and _pt.get("name") == "Arven" and _pt.get("team") == [90] and _pt.get("levels") == [16],
      f"round two with Klawf: a tag battle, Arven's Shellder Lv.16 ({_pt.get('team')}, {_pt.get('levels')})")
check(_pt.get("movesets", {}).get("90") == ["WATER-GUN", "ICE-SHARD", "LIFE-DEW", "LEER"], "...with its moves from the game")
check(_tv.prepare(_kl) is _kl and _tv.prepare(dict(_k2, titan_partner=None)).get("battle_options") is None,
      "round one, or a battle that says no partner: alone")
_tt = [mk(950)]
_h1 = _tt[0].get_max_hp()
_tv.prepare_team(_tt, _k2)
check(_tt[0].get_max_hp() == 2 * _h1 and _tt[0].current_hp == 2 * _h1, f"the Titan's HP doubled, full ({_h1} -> {_tt[0].get_max_hp()})")
from src.states.battle_double import DoubleBattleState
_was_state, _was_look = g.current_state, _an.LOOK
try:
    _db = TrainerBattleState(g, _tt, trainer_class="POKEMON", trainer_name="Klawf", area_name=story.current_area_key, options=_p2["battle_options"])
    check(isinstance(_db, DoubleBattleState) and [m.id for m in _db.partner_team] == [90], "the battle a double one, Shellder in your second slot")
    _v3 = _tv.TitanView(_TPlay(), _db, 2)
    _an.LOOK = _v3
    g.current_state = _db
    check(_db._feet("player", 1) == _v3.slot_feet("player", 1) and _db._feet("opponent", 0) == _v3.feet("opponent"),
          "the double battle stands everyone where the Titan view says")
finally:
    g.current_state, _an.LOOK = _was_state, _was_look
print("the Loyal Three's round two: Carmine battles beside you, her team from the game (Jordan 12-09)")
_ok = {"name": "Okidogi", "class": "POKEMON", "team": [1014], "levels": [35], "no_catch": True, "titan": 2, "totem": {"aura": {"DEF": 1}}}
_pc = _tv.prepare(_ok)
_cp = (_pc.get("battle_options") or {}).get("partner") or {}
check(_pc["battle_options"].get("double") and _cp.get("name") == "Carmine" and _cp.get("team") == [877, 541, 262, 1012]
      and _cp.get("levels") == [28] * 4, f"Okidogi: a tag battle with Carmine's Morpeko, Swadloon, Mightyena, Poltchageist Lv.28 ({_cp.get('team')})")
check(_cp.get("movesets", {}).get("1012") == ["MEGA-DRAIN", "ASTONISH", "WITHDRAW", "STUN-SPORE"] and _pc.get("titan_partner") == _tv.CARMINE_LOOK,
      "...their moves from the game, and Carmine stands with you on the map")
_cs = (_tv.prepare(dict(_ok, team=[1016], levels=[85])).get("battle_options") or {}).get("partner") or {}
check(_cs.get("team") == [877, 541, 262, 1013] and _cs.get("levels") == [70] * 4, "after The Way Home (Lv.85): her Lv.70 team, Sinistcha")
_was_state, _was_look = g.current_state, _an.LOOK
try:
    _ct = [mk(1014)]
    _tv.prepare_team(_ct, _pc)
    _dc = TrainerBattleState(g, _ct, trainer_class="POKEMON", trainer_name="Okidogi", area_name=story.current_area_key, options=_pc["battle_options"])
    check(isinstance(_dc, DoubleBattleState) and [m.id for m in _dc.partner_team] == [877, 541, 262, 1012] and _dc.partner_name == "Carmine",
          "the battle a double one, Carmine's four behind your second slot")
finally:
    g.current_state, _an.LOOK = _was_state, _was_look
print(f"##### {len(fails)} failures")
