# Kanto and Sevii events PLAYED on their maps (11-19, ROADMAP_KANTO "Played, not only data-checked"): walk up to whoever it is,
# talk (walk into them), tap through what's said, pick from the lists a player would, fight the battles; then look at what
# you got. The data side of each is checked elsewhere (sevii_maps, kanto_maps, kanto_canon); this is the player's side.
#   bash dev/checks/run_par.sh kanto_events
import json
from src.states.overworld import PlayState, CityState as _CS
from src.states.overworld.walk_town import WalkTownState as _WTS
from src.dungeon import core
from src.pokemon import moves as _mv

fails = 0
g.dungeon_routes = True
g.walk_towns = True
g.player_character = "red"
said = []


exec(open("dev/checks/events_lib.py", encoding="utf-8").read())   # (check, frames, _note, town, place, team, ace, meet, play, _fight, route: shared, Checks C5 / 12-06)


_flags0, _inv0, _team0, _money0 = dict(story.story_flags), dict(story.inventory), list(story.player_team), story.money
story.balls_left = 20

print("1) The move tutors: Body Slam (Four Island's house) and Swords Dance (Seven Island)")
for area, came, room, who, move, mon, flag in (("FOUR_ISLAND", "ICEFALL_CAVE", "bodyslam", "Body Slam Tutor", "BODY-SLAM", 143, "frlg_tutor_body_slam"),
                                               ("SEVEN_ISLAND", "SEVAULT_CANYON", None, "Swords Dance Tutor", "SWORDS-DANCE", 123, "frlg_tutor_swords_dance")):
    story.story_flags.pop(flag, None)
    t = town(area, came, room)
    team(mon, level=5)   # (young: it doesn't know the move yet)
    before = move in _mv.move_pool(g, story.player_team[0])
    w = meet(t, who, picks=["teach", True, True])
    check(w is not None and not before and story.story_flags.get(flag) and move in _mv.move_pool(g, story.player_team[0]),
          f"{area}: walk up to the {who}, and your {story.player_team[0].display_name if hasattr(story.player_team[0], 'display_name') else mon} learns {move} ({w and w[:2]}, {getattr(story.player_team[0], 'moves', None)})")

print("2) Memorial Pillar: a Lemonade for Tectonix, TM025 Facade back (FireRed)")
story.story_flags.pop("got_tm_facade_pillar", None)
story.inventory.pop("LEMONADE", None); story.inventory.pop("TM025", None)
team(25)
p = route("MEMORIAL_PILLAR", "FIVE_ISLE_MEADOW")
w1 = meet(p, "Memorial man")
none_yet = not story.inventory.get("TM025")
story.inventory["LEMONADE"] = 2
w2 = meet(p, "Memorial man")
check(w1 is not None and none_yet and story.inventory.get("TM025") == 1 and story.inventory.get("LEMONADE") == 1 and story.story_flags.get("got_tm_facade_pillar"),
      f"...no Lemonade, no TM; with one, he takes it and gives TM025 ({(w1 or [])[:1]}, {(w2 or [])[-1:]})")

print("3) Water Labyrinth: the old man's Egg (Togepi) for a lead Pokemon that loves you")
story.story_flags.pop("got_sevii_togepi", None)
team(25)
story.player_team[0].friendship = 70
p = route("WATER_LABYRINTH", "FIVE_ISLAND")
meet(p, "THE OLD MAN'S EGG")
early = len(story.player_team) == 1
story.player_team[0].friendship = 255
w = meet(p, "THE OLD MAN'S EGG")
egg = story.player_team[-1] if len(story.player_team) > 1 else None
check(early and egg is not None and egg.id == 175 and (getattr(egg, "is_egg", False) or getattr(egg, "egg_steps", None) is not None),
      f"...not yet at friendship 70; at 255 an Egg, and it's a Togepi ({(w or [])[:1]}, {egg and egg.id})")

print("4) Water Path: the Heracross fan's Nest Ball")
story.story_flags.pop("got_nestball_waterpath", None)
story.inventory.pop("NEST_BALL", None)
team(25)
p = route("WATER_PATH", "SIX_ISLAND")
meet(p, "HERACROSS FAN")
none_yet = not story.inventory.get("NEST_BALL")
team(25, 214)
w = meet(p, "HERACROSS FAN")
check(none_yet and story.inventory.get("NEST_BALL") == 1, f"...nothing without a Heracross; show her one, a Nest Ball ({(w or [])[:1]})")

print("5) Sevault Canyon: the Lucky Punch")
story.story_flags.pop("got_luckypunch_sevault", None)
story.inventory.pop("LUCKY_PUNCH", None)
p = route("SEVAULT_CANYON", "CANYON_ENTRANCE")
w = meet(p, "LUCKY PUNCH")
check(story.inventory.get("LUCKY_PUNCH") == 1, f"...picked up where it lies ({w})")

print("6) Seven Island: Psychic Dario and Psychic Rodette")
for who, flag in (("Psychic Dario", "beat_dario_seven"), ("Psychic Rodette", "beat_rodette_seven")):
    story.story_flags.pop(flag, None)
    ace()
    t = town("SEVEN_ISLAND", "SEVAULT_CANYON")
    w = meet(t, who)
    check(w is not None and story.story_flags.get(flag), f"...{who}: talk, battle, win ({(w or [])[:1]}, {(w or [])[-1:]})")

print("7) The Lost Cave: Lady Selphy's battle, then her villa")
story.story_flags.pop("rescued_selphy", None); story.story_flags.pop("selphy_home", None)
ace()
p = route("LOST_CAVE", "RESORT_GORGEOUS")
w = meet(p, "LADY SELPHY")
spot = p.run.index
check(spot is not None and story.story_flags.get("rescued_selphy"), f"...found in the cave's last room (floor {spot}), battled and beaten ({(w or [])[:1]}, {(w or [])[-1:]})")

print("8) Mt. Ember: the Grunts let the first password slip")
story.story_flags["met_ember_researchers"] = True
story.story_flags.pop("ember_password", None)
p = route("MT_EMBER", "KINDLE_ROAD")
said.clear()
sc = next((s for s in json.load(open("assets/data/town_maps.json", encoding="utf-8"))["MT_EMBER"]["floors"][0].get("scenes", []) if s.get("flag") == "ember_password"), None)
if sc:
    z = sc["trigger"]["zone"]
    p.run.player = (z[0], z[1] + 1); p.anim = 0
    p.step(0, -1)
    play(n=2000, until=lambda: story.story_flags.get("ember_password") and any("Goldeen" in l for l in said))
    play()
check(sc is not None and story.story_flags.get("ember_password") and any("Goldeen need log" in l for l in said),
      f"...walk past them and you hear 'Goldeen need log' ({said[:3]})")

print("7b) ...then home: she waits by her villa, and inside wishes to see a Pokemon")
t = route("RESORT_GORGEOUS", "LOST_CAVE")   # (a route map, as the game opens it)
w = meet(t, "Lady Selphy")
home = story.story_flags.get("selphy_home")
story.story_flags["selphy_wish"] = 25
team(25)
inv = dict(story.inventory)
t = route("RESORT_GORGEOUS", "LOST_CAVE")
w2 = meet(t, "SELPHY'S VILLA")
got = {k: v - inv.get(k, 0) for k, v in story.inventory.items() if v > inv.get(k, 0)}
check(home and sum(got.values()) == 1 and set(got) <= {"NUGGET", "PEARL", "BIG_PEARL", "STARDUST", "STAR_PIECE", "RARE_CANDY"}
      and story.story_flags.get("selphy_wish") != 25,
      f"...outside her villa she thanks you (home); inside, show her the Pikachu she wished for and get one of her gifts ({(w or [])[:1]}, {got}, {(w2 or [])[:1]})")

print("9) Fishing from a town: a bite, the battle, and back on the same shore (Vermilion)")
from src.states.overworld.route_actions import RouteActions as _RA
story.inventory["SUPER_ROD"] = 1
ace()
t = town("VERMILLION_CITY", "KANTO_ROUTE_6")
shore = None
for y in range(t.h):
    for x in range(t.w):
        if t._open((x, y)) and (x, y) not in t.exits:
            t.player = t.anim_from = (x, y); t.facing = (0, 1)
            if t._fish_spot():
                shore = (x, y)
                break
    if shore:
        break
bit = None
for _try in range(40):
    if not shore:
        break
    t.player = t.anim_from = shore; t.anim = 0
    t.fish_here()
    play(n=400, until=lambda: hasattr(g.current_state, "math_ui"))
    if hasattr(g.current_state, "math_ui"):
        bit = g.current_state.opponent_pokemon.id
        break
    play()
play(n=6000, until=lambda: isinstance(g.current_state, _WTS) and not getattr(g.current_state, "npc_active", False))
back = g.current_state
check(shore and bit and isinstance(back, _WTS) and back.area_key == "VERMILLION_CITY" and tuple(back.player) == shore,
      f"...cast from {shore}, a bite (#{bit}), the battle won, and you stand where you cast ({type(back).__name__}, {getattr(back, 'player', None)})")

print("10) FireRed's nine trades, each from its trader on the map")
for area, came, who, want, give, nick, item in (("KANTO_ROUTE_2", "VIRIDIAN_CITY", "TRADER", 63, 122, "MIMIEN", None),
                                                ("CERULEAN_CITY", "KANTO_ROUTE_4", "Trader", 61, 124, "ZYNX", None),
                                                ("UNDERGROUND_PATH", "KANTO_ROUTE_5", "Trader", 32, 29, "MS. NIDO", "TINY_MUSHROOM"),
                                                ("VERMILLION_CITY", "KANTO_ROUTE_6", "Trader", 21, 83, "CH'DING", "STICK"),
                                                ("KANTO_ROUTE_11", "VERMILLION_CITY", "Trader", 33, 30, "NINA", None),
                                                ("KANTO_ROUTE_18", "FUCHSIA_CITY", "Trader", 55, 108, "MARC", None),
                                                ("CINNABAR_ISLAND", "KANTO_ROUTE_21", "Old Trader", 26, 101, "ESPHERE", None),
                                                ("CINNABAR_ISLAND", "KANTO_ROUTE_21", "Lab Trader", 48, 114, "TANGENY", "STARDUST"),
                                                ("CINNABAR_ISLAND", "KANTO_ROUTE_21", "Young Trader", 77, 86, "SEELOR", None),
                                                ("POWER_PLANT", "KANTO_ROUTE_10", "Trader", 51, 82, "MAGGIE", "METAL_COAT")):   # (11-23: SoulSilver's Power Plant trade, Jordan's Gen 1 pick)
    ev = next((o for k in ("explore_options", "route_menu") for o in g.loader.area_data["STORY_PROGRESSION"][area].get(k, []) if o.get("text") == who and (o.get("event") or {}).get("trade")), None)
    fl = (ev or {}).get("event", {}).get("flag")
    if fl:
        story.story_flags.pop(fl, None)
    team(25, want, level=20)
    st = place(area, came)
    w = meet(st, who, picks=[want, True, True])
    ids = [p.id for p in story.player_team]
    new = next((p for p in story.player_team if p.id == give), None)
    nm = getattr(new, "nickname", None) or getattr(new, "name", None)
    check(new is not None and want not in ids and str(nm).upper() == nick and (item is None or getattr(new, "held_item", None) == item),
          f"{area}: {who} - your #{want} for #{give} {nick}{' holding ' + item if item else ''} ({(w or [])[:1]}, {ids}, {nm}, {getattr(new, 'held_item', None)})")

# SoulSilver's Volty: Lt. Surge at Saffron's Magnet Train station after the title, his Pikachu for yours (11-23)
story.story_flags.pop("saffron_volty_trade", None); story.story_flags.pop("beat_champion", None)
st = place("SAFFRON_CITY", "KANTO_ROUTE_5")
_pre = [o.get("text") for o in st._door_options("station")]
story.story_flags["beat_champion"] = True
st = place("SAFFRON_CITY", "KANTO_ROUTE_5")
_post = [o.get("text") for o in st._door_options("station")]
_sv = next(o for o in st._door_options("station") if o.get("text") == "Lt. Surge")
team(25, 25, level=20)
said.clear()
st._get_callback_for_option(_sv)()
play(picks=[25, True, True], n=1500, until=lambda: story.story_flags.get("saffron_volty_trade"))
play(n=200)
_pk = next((p for p in story.player_team if p.id == 25 and str(getattr(p, "nickname", "")).upper() == "VOLTY"), None)
check("Lt. Surge" not in _pre and "Lt. Surge" in _post and _pk is not None and getattr(_pk, "held_item", None) == "YELLOW_SHARD",
      f"SAFFRON_CITY: Lt. Surge at the Magnet Train station after the title - your Pikachu for his Volty holding a Yellow Shard ({_pre}, {_post}, {said[:1]})")

# SoulSilver's 9 Kanto swarms, from the start (no National Pokedex needed), the Gen 1 lock still filtering (11-23)
from src.world import swarms as _SW
_nd = story.story_flags.pop("unlocked_national_dex", None)
_kt = _SW.SWARMS.get("KANTO") or {}
_tday = _SW.today(story, "KANTO")
if _nd: story.story_flags["unlocked_national_dex"] = _nd
check(len(_kt) == 9 and _kt.get("KANTO_ROUTE_13") == 113 and _kt.get("VIRIDIAN_FOREST") == 401 and _tday is not None and _tday[0] in _kt,
      f"Kanto's swarms: SoulSilver's nine, running from the start ({sorted(_kt)}, today {_tday})")

print("11) The VS Seeker as FireRed plays it: the pose, the bubbles, then the message (11-19)")
from src.world import vs_seeker as _V
story.inventory["VS_SEEKER"] = 1
story.story_flags["vs_seeker_steps"] = _V.CHARGE
g.player_character = "red"
ace()
p = route("KANTO_ROUTE_3", "PEWTER_CITY")
_tr = sorted([m for m in p.run.floor.movers if m.kind == "trainer"], key=lambda m: abs(m.x - p.run.player[0]) + abs(m.y - p.run.player[1]))
if _tr:
    p.run.player = (_tr[0].x, _tr[0].y + 2) if p.run.floor.walkable(_tr[0].x, _tr[0].y + 2) else p.run.player
    story.mark_trainer_defeated("KANTO_ROUTE_3", _tr[0].payload[0])
    p.run.floor.movers.remove(_tr[0])
_rc, _ch = _V.READY_CHANCE, dict(_V.CHANCE)
_V.READY_CHANCE = 1.0; _V.CHANCE.clear()
_btn = "VS SEEKER" in [b[1] for b in p._buttons()]
p.use_vs_seeker()
_pose = p._player_img() is not None and p._vs_pose() is not None
_hidden = all(getattr(m, "_vs_hidden", False) for m in p._vs_anim["res"]["rematch"])
p._vs_anim["t"] -= p.VS_POP + 10
p.update()
_bub = dict(p._vs_bubbles())
p._vs_anim["t"] -= p.VS_HOLD
p.update()
_said = list(p.dialogue_box.text_lines) if p.dialogue_box.visible else []
_V.READY_CHANCE = _rc; _V.CHANCE.update(_ch)
check(_btn and _pose and _hidden and "!!" in _bub.values() and _said[:1] == ["You used the VS Seeker!"],
      f"...a VS SEEKER button; Red holds it up (FireRed's frames); the rematch steps out with \"!!\", others in view get \"!\"; then the message ({_btn}, {_pose}, {sorted(set(_bub.values()))}, {_said[:2]})")
play()

print("12) The Hall of Fame: the team, the record, Mom's call (11-19)")
from src.states.hall_of_fame import HallOfFameState, records as _hof_records
story.player_team = [mk(i) for i in (6, 25, 131)]
_n0 = len(_hof_records(g))
_out = []
_hs = HallOfFameState(g, "KANTO", lambda ls: _out.extend(ls + ["(done)"]))
g.current_state = _hs
for _ in range(4000):
    if _out:
        break
    _hs.handle_events([pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(640, 600))])
    _hs.update(); _hs.draw()
_rec = _hof_records(g)[-1] if len(_hof_records(g)) > _n0 else {}
check(len(_hof_records(g)) == _n0 + 1 and [m["id"] for m in _rec.get("team", [])] == [6, 25, 131] and _rec.get("region") == "KANTO"
      and _out[-1:] == ["(done)"] and any("pack your bags" in l for l in _hs.call_lines),
      f"...each Pokemon, the group, the music cut and Mom's call to pack for the move; the team saved in this save's records ({_rec.get('team') and len(_rec['team'])}, {_hs.call_lines[1:2]})")

print("13) A new game's opening talk: the professor knows your name and your rival's (11-19)")
from src.states.intro_speech import IntroSpeechState, INTROS
g.player_name, g.rival_name = "ASH", "GARY"
_ok = []
for _reg in ("KANTO", "JOHTO", "HOENN", "SINNOH", "ORANGE", "ORRE", "UNOVA"):
    _d = []
    _is = IntroSpeechState(g, _reg, lambda: _d.append(1))
    _lines = []
    for _ in range(400):
        if _d:
            break
        _who, _txt = _is._line()
        if _txt and (not _lines or _lines[-1] != _txt):
            _lines.append(_txt)
        _is.handle_events([pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(640, 600))])
        _is.update(); _is.draw()
        if _who == "out":
            _is.t_line -= 5000
    _ok.append((_reg, bool(_d) and any("ASH" in l for l in _lines) and (_reg in ("JOHTO", "ORRE") or any("GARY" in l for l in _lines))))
check(all(o for _, o in _ok), f"...every region's opening plays through, by name ({_ok})")

print("\n== Celadon Dept. Store's 5F and roof (11-23 cleanup: FireRed's clerks, vending machines and the thirsty girl's TMs)")
for _k in ("FRESH_WATER", "SODA_POP", "LEMONADE", "TM075", "TM236", "TM074"):
    story.inventory.pop(_k, None)
for _f in ("got_celadon_roof_tm_water", "got_celadon_roof_tm_soda", "got_celadon_roof_tm_lemonade"):
    story.story_flags.pop(_f, None)
story.money = 1000
_t = town("CELADON_CITY", "KANTO_ROUTE_7", room="dept_roof")
said.clear(); _t._read((10, 3)); play()
check(story.money == 800 and story.inventory.get("FRESH_WATER") == 1, f"a roof vending machine sells Fresh Water for $200 (money {story.money}, {story.inventory.get('FRESH_WATER')})")
said.clear(); _t._read((12, 3)); play()
check(story.money == 450 and story.inventory.get("LEMONADE") == 1, f"...and the next-but-one Lemonade for $350 ({story.money})")
_s = meet(_t, "Little girl") or []
check(story.inventory.get("TM075") == 1 and not story.inventory.get("FRESH_WATER"), f"the thirsty girl takes the Fresh Water and gives TM Light Screen ({_s[-2:]})")
_s = meet(_t, "Little girl") or []
check(story.inventory.get("TM074") == 1 and not story.inventory.get("LEMONADE"), "...then the Lemonade for TM Reflect, one TM per drink")
_s = meet(_t, "Little girl") or []
check(not story.inventory.get("TM236") and any("thirsty" in l for l in _s), f"...with no drink left she's still thirsty ({_s[-1:]})")
story.money = 3
said.clear(); _t._read((11, 3)); play()
check(story.money == 3 and not story.inventory.get("SODA_POP"), "...and the machines want the money first")
_t = town("CELADON_CITY", "KANTO_ROUTE_7", room="dept_5")
_shelves = {o.get("text"): o.get("stock") for o in _t._people().values() if o.get("action") == "SHOP"}
check(_shelves.get("Vitamin clerk") == ["HP_UP", "PROTEIN", "IRON", "CARBOS", "CALCIUM"] and "X_ATTACK" in (_shelves.get("Battle item clerk") or []),
      f"5F's two clerks sell FireRed's vitamins and X items ({_shelves})")
_cb = _t._get_callback_for_option(next(o for o in _t._people().values() if o.get("text") == "Vitamin clerk")); _cb()
check(type(g.current_state).__name__ == "PokeMartState" and g.current_state.stock[:1] == ["HP_UP"], f"...talking to the vitamin clerk opens her shelf ({type(g.current_state).__name__})")
_ng = next(t for t in g.loader.area_data["STORY_PROGRESSION"]["KANTO_ROUTE_24"]["trainer_pool"] if t["name"] == "Team Rocket Grunt")
check(_ng["rewards"].get("NUGGET") == 1, "the Nugget Bridge Grunt gives the nugget he talks about")
_up = town("UNDERGROUND_PATH", "KANTO_ROUTE_5")
_up._get_callback_for_option({"action": "NPC", "target": "stoneman"})()
_m = list(getattr(getattr(_up, "npc_dialogue", None), "text_lines", None) or getattr(_up, "npc_messages", None) or [])
check(not any("fossil lab" in str(l) for l in _m) and _m, f"the Underground Path's Fossil Maniac doesn't call it the fossil lab ({_m[:1]})")
print("\n== Pokemon Tower's Black Fog on the walked tower (11-24 cleanup: was a menu-stairs ambush)")
_bf = lambda fl: next((m for m in fl.movers if m.kind == "figure" and isinstance(m.payload, dict) and m.payload.get("text") == "THE BLACK FOG"), None)
story.story_flags["tower_ghost_defeated"] = True
story.story_flags.pop("black_fog_banished_kanto_pokemon_tower", None)
story.inventory["SILPH_SCOPE"] = 1   # (it shows with the Silph Scope; the game hands the Scope back by itself once the ghost is beaten)
p = route("KANTO_POKEMON_TOWER", "LAVENDER_TOWN", floor=3)
_m = _bf(p.run.floor)
check(_m is not None and (_m.x, _m.y) == (11, 3), f"with the Scope it haunts 4F's top hall ({_m and (_m.x, _m.y)})")
ace()
_w = meet(p, "THE BLACK FOG") or []
check(any("giant Haunter rises" in str(l) for l in _w) and story.story_flags.get("black_fog_banished_kanto_pokemon_tower"),
      f"walking up to it starts the Black Fog's battle, and beating it banishes it ({[l for l in _w if 'Black Fog' in str(l)][:1]})")
import datetime as _dt   # (no 10% return today: black_fog.maybe_return, once a day per place)
story.story_flags["black_fog_back_KANTO_POKEMON_TOWER"] = _dt.date.today().isoformat()
p = route("KANTO_POKEMON_TOWER", "LAVENDER_TOWN", floor=3)
check(_bf(p.run.floor) is None, "...after which 4F is clear")
print("\n== Professor Oak's GS Ball errand after the Kanto title (11-24, a Journal Journey)")
for _f in ("oak_gs_errand", "got_gs_ball_ivy"):
    story.story_flags.pop(_f, None)
story.story_flags["beat_champion"] = True
for _f in ("kanto_lab_intro", "received_starter_kanto", "kanto_rival_left_lab", "got_oak_potions", "received_pokedex_kanto",
           "got_oaks_parcel", "kanto_rival_pokedex"):   # (the lab's early scenes, long done by the title)
    story.story_flags[_f] = True
said.clear()
_t = town("PALLET_TOWN", "KANTO_ROUTE_1", room="lab"); play(n=1500, until=lambda: story.story_flags.get("oak_gs_errand")); play()
check(story.story_flags.get("oak_gs_errand") and any("Professor Ivy" in str(l) for l in said),
      f"walking into the lab, Oak asks you to fetch Professor Ivy's Poke Ball from the Orange Islands ({[l for l in said if 'Ivy' in str(l)][:1]})")
said.clear()
_t = town("PALLET_TOWN", "KANTO_ROUTE_1", room="lab"); play()
check(not any("Professor Ivy" in str(l) for l in said), "...and only once")
print("\n== Pokemon Yellow's starter gifts: only the two starters you didn't choose (Jordan 11-24)")
_GIFTS = [(1, "CERULEAN_CITY", "KANTO_ROUTE_4", "house_s", "Melanie", "got_yellow_bulbasaur"),
          (4, "KANTO_ROUTE_24", "CERULEAN_CITY", None, "Damian", "got_yellow_charmander"),
          (7, "VERMILLION_CITY", "KANTO_ROUTE_6", None, "Officer Jenny", "got_yellow_squirtle")]
story.story_flags["received_starter_kanto"] = True
story.badges["KANTO"] = ["BOULDER", "CASCADE", "THUNDER"]
for _mine in (1, 4, 7):
    story.story_flags["starter_kanto"] = _mine
    _got = []
    for _pid, _area, _came, _room, _who, _flag in _GIFTS:
        story.story_flags.pop(_flag, None)
        team(_mine, level=20)
        _st = town(_area, _came, room=_room) if _room or _area != "KANTO_ROUTE_24" else route(_area, _came)
        _w = meet(_st, _who)
        _ids = [getattr(p, "id", None) for p in story.player_team]
        _got.append(_pid if (_pid in _ids and story.story_flags.get(_flag)) else None)
        if _pid in _ids:
            _m = next(p for p in story.player_team if p.id == _pid)
            if _pid != _mine:
                check(_m.level == 10 and len(_m.moves) == 3, f"...{_who}'s gift: Lv {_m.level}, Yellow's three moves {_m.moves}")
    _want = [p for p in (1, 4, 7) if p != _mine]
    check([g for g in _got if g] == _want, f"starter {_mine}: the gifts are {_want} only ({_got})")
story.badges["KANTO"] = ["BOULDER", "CASCADE"]
story.story_flags["starter_kanto"] = 4
story.story_flags.pop("got_yellow_squirtle", None)
team(4, level=20)
_st = town("VERMILLION_CITY", "KANTO_ROUTE_6")
check(meet(_st, "Officer Jenny") is None, "...Officer Jenny waits for the Thunder Badge")
_t = town("CELADON_CITY", "KANTO_ROUTE_7", room="dept_4")
_gift = {o.get("text"): o.get("stock") for o in _t._people().values() if o.get("action") == "SHOP"}.get("Clerk") or []
check({"FIRE_STONE", "THUNDER_STONE", "WATER_STONE", "LEAF_STONE", "LINKING_CORD", "POKE_DOLL"} <= set(_gift),
      f"Celadon 4F sells FireRed's stones, the Poke Doll and the Linking Cord - every Kanto evolution in one run ({_gift})")
_k = mk(64); _k.level = 30
from src.pokemon import evolution as _evo
check(all(_evo.item_evolution(g, mk(_a), "LINKING_CORD") for _a in (64, 67, 75, 93)), "...and the Linking Cord evolves Kadabra, Machoke, Graveler and Haunter")
print("\n== Eevee: a second on Celadon Mansion's roof (Yellow), and Bill's third for two evolved Eevee (Jordan 11-24)")
story.story_flags.pop("got_eevee_celadon_roof", None)
team(25, level=30)
_t = town("CELADON_CITY", "KANTO_ROUTE_7", room="mansion_roof")
meet(_t, "EEVEE")
check(story.story_flags.get("got_eevee_celadon_roof") and any(getattr(p, "id", None) == 133 for p in story.player_team),
      "the Poke Ball out on Celadon Mansion's roof is an Eevee (Lv 25)")
print("\n== G4 (12-13): Bill's Cell Separator, three Eevee in one run, the Dojo's pick")
for _f in ("got_ss_ticket_bill", "bill_in_pod", "bill_separated", "received_bill_eevee_1", "received_bill_eevee_evolved"):
    story.story_flags.pop(_f, None)
story.inventory.pop("SS_TICKET", None)
_b = place("BILLS_HOUSE", "KANTO_ROUTE_25")
check({o.get("text") for o in _b._people().values()} == {"Talk to Bill"} and (5, 5) in _b.signs, "Bill's house before the ticket: only the Pokemon-Bill, and his PC to use")
said.clear(); _b._read((5, 5)); play()
check(not story.story_flags.get("bill_separated") and not story.inventory.get("SS_TICKET"), "...the PC does nothing till Bill has asked for help")
_w = meet(_b, "Talk to Bill", n=1500) or []
play(n=1500, until=lambda: not _b.scenes.busy())
check(story.story_flags.get("bill_in_pod") and any("stuck together" in str(l) for l in said) and "Talk to Bill" not in {o.get("text") for o in _b._people().values()},
      f"talking to the Pokemon: Bill explains and walks into the Teleporter ({said[-1:]})")
said.clear(); _b.player = _b.anim_from = (5, 6); _b.facing = (0, -1); _b._read((5, 5))
play(n=3000, until=lambda: story.story_flags.get("bill_separated") and not _b.scenes.busy())
play()
check(story.story_flags.get("got_ss_ticket_bill") and story.inventory.get("SS_TICKET") == 1 and any("Cell Separation" in str(l) for l in said) and any("old self" in str(l) for l in said),
      f"the Cell Separation System: Bill walks out of the pod and gives the S.S. Ticket ({said[-2:]})")
_b = place("BILLS_HOUSE", "KANTO_ROUTE_25")
check({o.get("text") for o in _b._people().values()} == {"Bill"}, "...after that Bill himself stands by his machine")
team(25, level=30)
_w = meet(_b, "Bill") or []
check(not story.story_flags.get("received_bill_eevee_1") and not any(p.id == 133 for p in story.player_team) and any("evolved Eevee" in str(l) for l in _w),
      f"Bill with no evolved Eevee: he asks to see one, no gift yet ({_w[-1:]})")
team(25, 134, level=30)
_w = meet(_b, "Bill") or []
check(story.story_flags.get("received_bill_eevee_1") and not story.story_flags.get("received_bill_eevee_evolved") and any(p.id == 133 for p in story.player_team),
      f"...show him Vaporeon and he gives you an Eevee ({_w[-1:]})")
_n = len(story.player_team)
_w = meet(_b, "Bill") or []
check(len(story.player_team) == _n and any("two evolved Eevee" in str(l) for l in _w), f"...with one evolved still, no more: he wants to see two ({_w[-1:]})")
team(134, 135, level=30)
_w = meet(_b, "Bill") or []
check(story.story_flags.get("received_bill_eevee_evolved") and any(p.id == 133 for p in story.player_team), f"...Vaporeon and Jolteon: his last Eevee, the run's third with Celadon's ({_w[-1:]})")
_n = len(story.player_team)
meet(_b, "Bill")
check(len(story.player_team) == _n, "...and no more after that")
story.story_flags.pop("received_bill_eevee_1", None); story.story_flags["received_bill_eevee_evolved"] = True
team(134, 135, level=30); _n = len(story.player_team); meet(_b, "Bill")
check(len(story.player_team) == _n, "an old save that had Bill's one Eevee gets no more")
for _f in ("dojo_master_beaten", "dojo_gift_1", "dojo_gift_1_id", "dojo_gift_2"):
    story.story_flags.pop(_f, None)
_bd = {k: list(v) for k, v in story.badges.items()}
for _k in list(story.badges): story.badges[_k] = [b for b in story.badges[_k] if "MARSH" not in str(b).upper()]
team(25, level=30)
_t = town("SAFFRON_CITY", "KANTO_ROUTE_5")
_t.visit_dojo(); play()
check(not story.story_flags.get("dojo_gift_1") and len(story.player_team) == 1, "the Dojo before its Master is beaten: no prize")
story.story_flags["dojo_master_beaten"] = True
_t.visit_dojo(); said.clear(); play(picks=[107])
check(story.story_flags.get("dojo_gift_1_id") == 107 and any(p.id == 107 for p in story.player_team) and not any(p.id == 106 for p in story.player_team)
      and next(p for p in story.player_team if p.id == 107).level == 25, f"...beat the Karate Master and pick: Hitmonchan, Lv 25 ({said[-1:]})")
_n = len(story.player_team)
_t.visit_dojo(); play()
check(len(story.player_team) == _n and not story.story_flags.get("dojo_gift_2"), "...the other one waits for the Marsh Badge")
story.badges.setdefault("KANTO", []).append("MARSH")
_t.visit_dojo(); play()
check(story.story_flags.get("dojo_gift_2") and any(p.id == 106 for p in story.player_team), "...beat Sabrina and Hitmonlee is yours too")
story.badges.clear(); story.badges.update(_bd)
from src.states.game_corner import prizes_here as _ph
story.current_area_key = "TWO_ISLAND"
check(_ph(story) == [], "Two Island's Joyful Game Corner has no prize list of its own (FireRed: its games give Berries), not Celadon's")
story.inventory.clear(); story.inventory.update(_inv0)

print("G1) Jordan's 12-13 canon gaps: the quick fixes")
_kcc = story.kanto_caught_count
story.story_flags.pop("got_diploma_kanto", None); story.inventory.pop("DIPLOMA", None)
story.kanto_caught_count = lambda: 149
_w1 = meet(town("CELADON_CITY", "KANTO_ROUTE_7", room="mansion_3"), "Game designer") or []
_none = not story.inventory.get("DIPLOMA")
story.kanto_caught_count = lambda: 150
_w2 = meet(town("CELADON_CITY", "KANTO_ROUTE_7", room="mansion_3"), "Game designer") or []
story.kanto_caught_count = _kcc
check(_none and story.inventory.get("DIPLOMA") == 1, f"the Celadon Mansion's game designer: a Diploma for 150 kinds caught, not before ({_w1[-1:]}, {_w2[-1:]})")
for _f in ("pplant_electrode_1", "pplant_electrode_2"):
    story.story_flags.pop(_f, None)
ace()
_pp = route("POWER_PLANT", "KANTO_ROUTE_10")
_w = meet(_pp, "ITEM BALL") or []
check(story.story_flags.get("pplant_electrode_1") and any("Electrode" in str(l) for l in _w),
      f"the Power Plant: an item ball that's really an Electrode (FireRed's) ({_w[:1]})")
_hy = next(o for o in g.loader.area_data["STORY_PROGRESSION"]["BERRY_FOREST"]["route_menu"] if o.get("text") == "FIND LOSTELLE")["boss"]
check(_hy["id"] == 97 and _hy["level"] == 30 and not _hy.get("no_catch"), "Berry Forest's Hypno: Lv 30, and it can be caught (FireRed)")
from src.pokemon import tutors as _tut
team(6, level=50)
story.player_team[0].friendship = 100
_cb_ev = next(o for o in g.loader.area_data["STORY_PROGRESSION"]["CAPE_BRINK"]["route_menu"] if o.get("text") == "VISIT THE MOVE TUTOR")
_lead = ["teach"] if _tut.tutor_event_tms(g, _cb_ev["event"]) else []
_w1 = meet(route("CAPE_BRINK", "TWO_ISLAND"), "VISIT THE MOVE TUTOR", picks=_lead + ["BLAST-BURN", True, True]) or []
_not_yet = "BLAST-BURN" not in _mv.move_pool(g, story.player_team[0])
story.player_team[0].friendship = 255
_w2 = meet(route("CAPE_BRINK", "TWO_ISLAND"), "VISIT THE MOVE TUTOR", picks=_lead + ["BLAST-BURN", True, True]) or []
check(_not_yet and "BLAST-BURN" in _mv.move_pool(g, story.player_team[0]),
      f"Cape Brink: Blast Burn only for a Charizard at full friendship, and you pick the move ({_w1[-1:]}, {_w2[-1:]})")
_tr = route("TANOBY_RUINS", "SEVEN_ISLAND", floor=2)
import random as _rnd
_forms = set()
for _i in range(150):
    _p = _tr._wild_for_pool(_rnd.Random(_i))
    if _p is not None and _p.id == 201:
        _forms.add(getattr(_p, "form", None) or "a")
check(_forms and _forms <= {"c", "d", "h", "u", "o"}, f"Tanoby's Liptoo Chamber: only its own Unown letters, C D H U O (FireRed) {sorted(_forms)}")
from src.states.daycare import DaycareState as _DCS
from src.pokemon import breeding as _br
_br.daycare_solo(story)["mons"].clear()
team(25, 7, level=20)
story.money = 5000
_dc = _DCS(g, g.current_state, solo=True); g.change_state(_dc)
_dc.leave(1)
_left = len(_br.daycare_solo(story)["mons"]) == 1 and len(story.player_team) == 1
_br.daycare_solo(story)["steps"] = 6
_dc.take_back(0)
_back = next((p for p in story.player_team if p.id == 7), None)
check(_left and _back is not None and _back.level == 23 and story.money == 5000 - 400 and not _br.daycare_solo(story)["mons"],
      f"Route 5's Day Care: one Pokemon, it grows while you travel (3 levels in 6 trips), $100 + $100 a level (Lv {_back and _back.level}, ${story.money})")
check(next(o for o in g.loader.area_data["STORY_PROGRESSION"]["KANTO_ROUTE_5"]["route_menu"] if o.get("action") == "DAYCARE").get("solo"),
      "...Route 5's is the one-Pokemon Day Care; Four Island's keeps the pair and the Eggs")
check(not any(o.get("text") == "DIG IN THE SAND" for o in g.loader.area_data["STORY_PROGRESSION"]["TREASURE_BEACH"]["route_menu"])
      and not any(o.get("text") == "UNLOCK THE DOORS" for o in g.loader.area_data["STORY_PROGRESSION"]["ROCKET_WAREHOUSE"]["route_menu"]),
      "removed (Jordan 12-13): Treasure Beach's sand dig and the Warehouse's extra number lock")
_pres = next(o for o in g.loader.area_data["STORY_PROGRESSION"]["SILPH_CITY"]["route_menu"] if o.get("text") == "VISIT THE PRESIDENT")["event"]
check(not _pres.get("gift_pokemon") and _pres.get("gift_item") == {"MASTER_BALL": 1}, "the Silph president gives the Master Ball only (Porygon stays a Game Corner prize)")

print("G2) Marts and the Game Corner, FireRed's own (Jordan 12-13)")
from src.states.systems import PokeMartState as _PMS
import pygame as _pg
# (the clerks themselves - Viridian's four, Celadon 2F's TM clerk - are walked up to in the items suite)
_two = next(o for o in g.loader.area_data["STORY_PROGRESSION"]["TWO_ISLAND"]["explore_options"] if o.get("action") == "SHOP")["stock"]
_stages = []
for _fl in ((), ("rescued_lostelle",), ("rescued_lostelle", "beat_champion"), ("rescued_lostelle", "beat_champion", "network_machine_fixed")):
    for _f in ("rescued_lostelle", "beat_champion", "network_machine_fixed"):
        story.story_flags.pop(_f, None)
    story.story_flags.update({_f: True for _f in _fl})
    _stages.append(_PMS(g, g.current_state, stock=_two)._shop_items())
check(_stages[0] == ["GREAT_BALL", "FRESH_WATER"] and "ULTRA_BALL" in _stages[1] and "SODA_POP" in _stages[1] and "LEMONADE" not in _stages[1]
      and "MOOMOO_MILK" in _stages[2] and "GREAT_BALL" not in _stages[3] and {"TIMER_BALL", "REPEAT_BALL", "LAVA_COOKIE"} <= set(_stages[3]),
      f"Two Island's stall grows: Lostelle home, the Hall of Fame, the Ruby and Sapphire found ({[len(x) for x in _stages]})")
story.current_area_key = "CELADON_CITY"
from src.states.game_corner import PrizeCounterState as _PCS
_pc = _PCS(g, g.current_state); g.change_state(_pc); frames(2)
_have = {p[1] for p in _pc.list}
check({127, 123, 137, "TM135", "TM126", "TM125", "TM114", "TM265", "SMOKE_BALL", "YELLOW_FLUTE"} <= _have and "RARE_CANDY" not in _have
      and all(r.bottom < g.height - 86 for r, _ in _pc.cards), f"Celadon's Prize Corner: FireRed's Pokemon + Pinsir, its 5 TMs and held items, all on screen ({len(_have)})")
add_coins = __import__("src.states.game_corner", fromlist=["add_coins"]).add_coins
add_coins(story, 4000 - __import__("src.states.game_corner", fromlist=["coins"]).coins(story))
_pc.buy(next(p for p in _pc.list if p[1] == "TM126"))
check(story.inventory.get("TM126") and "Thunderbolt" in _pc.message.title(), f"...a TM prize goes in the Bag ({_pc.message})")
_pc.draw(); _pg.image.save(g.screen, "dev/checks/out/kanto_prize_counter.png") if __import__("os").path.isdir("dev/checks/out") else None

print("G3) FireRed's own wild levels, slot by slot, and Sevii's Rock Smash (Jordan 12-13)")
from src.world import levels as _lv
from src.pokemon.data import Pokemon as _Pk
import random as _rnd
def _lvls(area, pid, kind, n=300):
    out = set()
    for _ in range(n):
        _m = _Pk(g.loader.fetch_specific(pid), g.assets)
        _lv.set_wild(g, _m, area, kind=kind)
        out.add(_m.level)
    return out
_r1 = _lvls("KANTO_ROUTE_1", 16, "land")
check(_r1 <= {2, 3, 4, 5} and len(_r1) >= 3, f"Route 1's Pidgey at FireRed's Lv 2-5 ({sorted(_r1)})")
_pt = _lvls("PALLET_TOWN", 72, "surf")
check(_pt <= set(range(5, 41)) and min(_pt) < 11 and max(_pt) > 20, f"Pallet Town's surfing Tentacool across FireRed's five slots, Lv 5-40 ({min(_pt)}-{max(_pt)})")
_old = _lvls("PALLET_TOWN", 129, "old")
check(_old <= set(range(5, 11)), f"...the Old Rod's Magikarp Lv 5-10 ({sorted(_old)})")
_sev = g.loader.area_data["STORY_PROGRESSION"]
_ks = g.loader.area_data.get(_sev["KINDLE_ROAD"].get("rock_smash_pool_percentages") or "") or {}
_kg = _lvls("KINDLE_ROAD", 74, "smash")
check(set(_ks) == {"74", "75"} and _ks["74"] > _ks["75"] and _kg <= set(range(5, 31)) and min(_kg) < 15,
      f"Kindle Road's Rock Smash: FireRed's Geodude and Graveler, at its levels ({_ks}, Geodude {sorted(_kg)})")
check(set(g.loader.area_data.get(_sev["MT_EMBER"].get("rock_smash_pool_percentages") or "") or {}) >= {"74", "218"},
      "Mt. Ember's rocks hide Geodude and Slugma")
core.CURRENT_TILE = None   # (not on the water)
_ver = _lvls("VIRIDIAN_FOREST", 10, None)
check(_ver <= {3, 4, 5}, f"...with no kind given, land on land: Viridian Forest's Caterpie Lv 3-5 ({sorted(_ver)})")

print("G6) HGSS's errands in Kanto (Jordan 12-13): the Machine Part chase, Misty's date, the EXPN Card's Poke Flute, the Leaders' numbers")
from src.world import leader_phone as _lp, radio as _rad, phone as _ph
for _f in ("heard_machine_part", "machine_part_grunt_fled", "machine_part_grunt_beaten", "got_machine_part", "power_plant_fixed", "misty_date_done",
           "lavender_radio_visited", "radio_station") + tuple(f"kanto_phone_{w}" for w in _lp.LEADERS):
    story.story_flags.pop(_f, None)
for _i in ("MACHINE_PART", "EXPN_CARD", "TM023", "POKE_FLUTE", "POKEGEAR", "RADIO_CARD"):
    story.inventory.pop(_i, None)
_bd = {k: list(v) for k, v in story.badges.items()}
story.badges["KANTO"] = ["BOULDER", "CASCADE", "THUNDER", "RAINBOW", "SOUL", "MARSH", "VOLCANO", "EARTH"]
ace()
_t = town("CERULEAN_CITY", "KANTO_ROUTE_4", room="gym")
check("Rocket Grunt" not in {o.get("text") for o in _t._people().values()}, "the Cerulean Gym before the Power Plant's trouble: no Rocket")
story.story_flags["heard_machine_part"] = True
said.clear()
_t = town("CERULEAN_CITY", "KANTO_ROUTE_4", room="gym")
_t.player = _t.anim_from = (8, 16); _t.anim = 0
play(n=3000, until=lambda: story.story_flags.get("machine_part_grunt_fled") and not _t.scenes.busy())
play()
check(story.story_flags.get("machine_part_grunt_fled") and any("Bump" in str(l) for l in said), f"...after the manager's word: a Rocket bumps into you in the Gym and runs off ({said[:2]})")
_w = meet(town("CERULEAN_CITY", "KANTO_ROUTE_4", room="gym"), "Search the Gym's Pool") or []
check(not story.inventory.get("MACHINE_PART"), "...the pool has nothing yet: he hasn't owned up")
_r = place("KANTO_ROUTE_24", "CERULEAN_CITY")
_w = meet(_r, "Rocket Grunt ") or []
check(story.story_flags.get("machine_part_grunt_beaten") and any("inflatable tube" in str(l) for l in said),
      f"Route 24: he's hiding by Nugget Bridge; beat his Golbat and he says where he hid it ({said[-2:]})")
_gr = next((o for o in json.load(open("assets/data/town_maps.json", encoding="utf-8"))["KANTO_ROUTE_24"]["people"] if isinstance(o, dict) and o.get("text") == "Rocket Grunt "), {})
check(_gr.get("event", {}).get("battle", {}).get("team") == [42] and _gr["event"]["battle"]["levels"] == [39], "...HGSS's own Grunt: Golbat, Lv 39")
_w = meet(town("CERULEAN_CITY", "KANTO_ROUTE_4", room="gym"), "Search the Gym's Pool") or []
check(story.inventory.get("MACHINE_PART") == 1, f"...and there it is, by the pool ({_w[-1:]})")
_pp = place("POWER_PLANT", "KANTO_ROUTE_10")
_w = meet(_pp, "RETURN THE MACHINE PART") or []
check(story.story_flags.get("power_plant_fixed") and story.inventory.get("TM023") and not story.inventory.get("MACHINE_PART"),
      f"the manager: the generator runs, and HGSS's thanks, TM Charge Beam ({_w[-1:]})")
_lav = next(o for o in g.loader.area_data["STORY_PROGRESSION"]["LAVENDER_TOWN"]["explore_options"] if o.get("text") == "Radio Tower")
check(_lav["event"]["gift_item"].get("EXPN_CARD") == 1 and _lav.get("condition") == "power_plant_fixed", "Lavender's Radio Tower, back on air: the EXPN Card")
story.inventory.update({"POKEGEAR": 1, "RADIO_CARD": 1})
story.current_area_key = "KANTO_ROUTE_12"
check("flute" not in [k for k, _n in _rad.channels(g)], "...without it, no Poke Flute channel in Kanto")
story.inventory["EXPN_CARD"] = 1
_rad.tune(g, "flute")
check(_rad.flute_playing(story), "...with it, the Poke Flute channel plays")
story.story_flags.pop("KANTO_ROUTE_12_boss_defeated", None)
_r = place("KANTO_ROUTE_12", "LAVENDER_TOWN")
check(_r._check_route_condition("boss_available_with_flute", False), "...and beside Route 12's Snorlax it wakes it, no Poke Flute in the Bag (HGSS)")
story.story_flags["radio_station"] = "talk"
check(not _r._check_route_condition("boss_available_with_flute", False), "...another station doesn't")
story.inventory.pop("POKEGEAR", None)
_r = place("KANTO_ROUTE_25", "KANTO_ROUTE_24")
_w = meet(_r, "Misty") or []
play(n=2000, until=lambda: story.story_flags.get("misty_date_done"))
check(story.story_flags.get("misty_date_done") and any("Pests" in str(l) for l in said) and not story.story_flags.get("kanto_phone_MISTY"),
      f"Route 25: Misty's date at the cape, cut short; no phone yet, so no number ({said[-1:]})")
story.story_flags.pop("misty_date_done", None); story.story_flags[story.champion_flag("KANTO")] = True; story.inventory["POKEGEAR"] = 1
story.story_flags["move_offer_kanto"] = True   # (the new Champion's call from Mom and the move picker: not this part)
_r = place("KANTO_ROUTE_25", "KANTO_ROUTE_24")
_w = meet(_r, "Misty") or []
play(n=2000, until=lambda: story.story_flags.get("kanto_phone_MISTY"))
check(story.story_flags.get("kanto_phone_MISTY") and any("Wednesday" in str(l) for l in said), f"...with a phone and the title, she gives her number: Wednesday mornings ({said[-2:]})")
story.story_flags.pop("kanto_phone_MISTY", None); said.clear()   # (12-15: the date long over before the title - she's back on the cape)
_r = place("KANTO_ROUTE_25", "KANTO_ROUTE_24")
_w = meet(_r, "Misty") or []
play(n=2000, until=lambda: story.story_flags.get("kanto_phone_MISTY"))
check(story.story_flags.get("misty_date_done") and story.story_flags.get("kanto_phone_MISTY") and not any("Pests" in str(l) for l in said),
      f"...and after the date too, when the title came later ({said[-2:]})")
_spots = (("BROCK", "Brock", "DIGGLETT_CAVE", "KANTO_ROUTE_2"), ("ERIKA", "Erika", "CELADON_CITY", "KANTO_ROUTE_7"),
          ("KOGA", "Koga", "KANTO_ROUTE_22", "VIRIDIAN_CITY"), ("BLAINE", "Blaine", "CINNABAR_ISLAND", "KANTO_ROUTE_21"))
for _who, _nm, _area, _came in _spots:
    _w = meet(place(_area, _came), _nm) or []
    check(story.story_flags.get(f"kanto_phone_{_who}") and any("registered" in str(l) for l in said), f"{_nm} at HGSS's spot ({_area}): the number ({said[-2:]})")
_w = meet(place("KANTO_ROUTE_10", "LAVENDER_TOWN"), "Lt. Surge")
check(_w is None and not story.story_flags.get("kanto_phone_SURGE"), "Lt. Surge by the Power Plant waits for a Pikachu in your party (HGSS)")
story.player_team.append(mk(25))
_w = meet(place("KANTO_ROUTE_10", "LAVENDER_TOWN"), "Lt. Surge") or []
check(story.story_flags.get("kanto_phone_SURGE"), f"...bring one and he gives his number ({said[-2:]})")
_w = meet(town("PALLET_TOWN", "KANTO_ROUTE_1", room="rival"), "Daisy") or []
check(story.story_flags.get("kanto_phone_RIVAL") and any("Sunday nights" in str(l) for l in said), f"Daisy: her brother's number ({said[-2:]})")
_n = len(story.story_flags)
meet(place("DIGGLETT_CAVE", "KANTO_ROUTE_2"), "Brock")
check(_w is not None and "Brock" not in str(said), "...once in your phone, they don't stand there again")
_bk = [n for n, _wh, _l in _ph.book(g)]
check({"Brock", "Misty", "Lt. Surge", "Erika", "Koga", "Blaine"} <= set(_bk), f"the phone book lists them ({_bk})")
import datetime as _dt
_lp._now = lambda: _dt.datetime(2026, 12, 12, 22, 0)   # (a Saturday night: Brock's)
story.story_flags["roamers"] = {"_last": None}
_rg = _ph.ring(g, "PEWTER_CITY")
check(any("Brock" in str(l) for l in _rg) and any("Pewter Gym" in str(l) for l in _rg), f"on Saturday night Brock rings for your battle ({_rg[-1:]})")
check(not any("Brock" in str(l) for l in _ph.ring(g, "PEWTER_CITY")), "...once that day")
_lp._now = _dt.datetime.now
story.badges.clear(); story.badges.update(_bd)
story.story_flags.pop(story.champion_flag("KANTO"), None); story.story_flags.pop("move_offer_kanto", None)

print("G7) Yellow's talk-to Pikachu (Jordan 12-13): turn round to the rowdy Pikachu and it shows how it feels")
from src.world import pika_talk as _pt
from src.pokemon import rowdy as _rowdy
_pk = _rowdy.make(g); _pk.level = 30; _pk.heal_full()
story.player_team = [_pk]


def _turn_and_talk(st, key=True, hold=False):
    """Take a step, turn back to whoever follows, and press the action key (or tap it). What was said."""
    said.clear()
    _dun = hasattr(st, "run")
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        here = st.run.player if _dun else st.player
        st.step(dx, dy); play(n=60)
        now = st.run.player if _dun else st.player
        if now != here:
            break
    for _ in range(30):
        st.update()
        if not st.anim:
            break
    me = st.run.player if _dun else st.player
    behind = tuple(st.partner)
    st.facing = (behind[0] - me[0], behind[1] - me[1])
    if key:
        st.handle_events([pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE, mod=0, unicode=" ", scancode=0)])
    else:
        r = st._view(); ts = getattr(st, "tile_px", None)
        pos = next(((x, y) for x in range(r.left, r.right, 4) for y in range(r.top, r.bottom, 4) if st._tile_at((x, y)) == behind), None)
        if pos is not None:
            st.handle_events([pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=pos)])
    if hold:
        return None, behind, me
    play(n=200)
    return list(said), behind, me


for _f, _want in ((10, "turned away"), (80, "isn't sure"), (150, "happy to be walking"), (220, "beaming"), (255, "loves you")):
    _pk.friendship = _f
    check(any(_want in l for l in _pt.lines(_pk)), f"friendship {_f}: {_pt.mood(_pk)} ({_pt.lines(_pk)[-1]})")
_pk.friendship = 255; _pk.status = "sleep"
check(_pt.mood(_pk) == "asleep", "asleep comes before how much it likes you")
_pk.status = None; _pk.current_hp = 1
check(_pt.mood(_pk) == "hurt", "badly hurt: tired")
_pk.heal_full(); _pk.friendship = 255
_v = town("PEWTER_CITY", "KANTO_ROUTE_2")
_w, _b, _me = _turn_and_talk(_v)
check(any("loves you" in str(l) for l in _w) and _v.player == _me and tuple(_v.partner) == _b,
      f"in town: face Pikachu, press the action key, it hugs you; nobody moved ({_w[-1:]})")
for _m in _pt.MOODS:
    check(_pt.face(_m) is not None and _pt.face(_m).get_size() == (_pt.FACE_PX, _pt.FACE_PX), f"G7b: a face for '{_m}' (PMD's Pikachu portraits)")
_turn_and_talk(_v, hold=True)
_v.update(); _v.draw()
pygame.image.save(g.screen, "dev/checks/out/kanto_pika_face_town.png")
check(getattr(_v, "_pika_face", None) and _v._pika_face[0] == "adoring", f"G7b: its face shows over its words: {getattr(_v, '_pika_face', None)} (dev/checks/out/kanto_pika_face_town.png)")
play(n=200); _v.draw()
check(not getattr(_v, "_pika_face", None), "...and is gone once the words are closed")
_v.show_message(["Someone else talking."]); _v.draw()
check(not getattr(_v, "_pika_face", None), "...not on anyone else's words")
play(n=50)
_pk.friendship = 20
_w, _b, _me = _turn_and_talk(_v, key=False)
check(any("turned away" in str(l) for l in _w) and _v.player == _me, f"...a tap on it does the same; a low friendship and it huffs ({_w[-1:]})")
_pk.friendship = 160
_r = place("KANTO_ROUTE_2", "PEWTER_CITY")
_r.run.floor.movers = [m for m in _r.run.floor.movers if m.kind != "wild"]; _r.encounter_free = 999
_turn_and_talk(_r, hold=True)
_r.update(); _r.draw()
pygame.image.save(g.screen, "dev/checks/out/kanto_pika_face_route.png")
_rf = getattr(_r, "_pika_face", None)
said.clear(); play(n=200); _w = list(said)
check(any("happy to be walking" in str(l) for l in _w) and _rf and _rf[0] == "content" and not getattr(_r, "_pika_face", None),
      f"on a route the same, its face too, gone after ({_w[-1:]}; dev/checks/out/kanto_pika_face_route.png)")
story.player_team = [mk(25)]; story.player_team[0].level = 30; story.player_team[0].heal_full()
_v = town("PEWTER_CITY", "KANTO_ROUTE_2")
_w, _b, _me = _turn_and_talk(_v)
check(not any("Pikachu:" in str(l) for l in _w), "...a Pikachu of your own (not Yellow's) doesn't: only the rowdy one")

print("G8) The shared Safari screen (Jordan 12-13): Ball / Bait / Rock / Run, and it may flee - FireRed's rules")
import random as _rnd
from src.states import battle_safari as _bs


class _Never(_rnd.Random):   # (it never flees)
    def random(self):
        return 0.999


class _Always(_rnd.Random):   # (it always flees)
    def random(self):
        return 0.0


_ch = mk(113); _ch.level = 25; _ch.heal_full()
_f = _bs.SafariFight(g, _ch, {"balls": 30}, _Never(1))
check(_f.base_catch == 30 * 100 // 1275 and _f.base_flee == 125 * 100 // 1275 and abs(_f.flee_chance() - 0.45) < 1e-9,
      f"Chansey: FireRed's catch factor and flee rate 125 (45% a turn) ({_f.base_catch}, {_f.base_flee})")
_nd = mk(29); _nd.level = 22
check(_bs.SafariFight(g, _nd, {"balls": 30}).base_flee == 3 and _bs.SafariFight(g, mk(203), {"balls": 30}).base_flee == _bs.OTHER_FLEE,
      "Nidoran F's flee rate 50 (15% a turn); a Pokemon FireRed's table leaves out, Emerald's 3")
_w = _f.rock()
check(_f.catch == min(20, _f.base_catch * 2) and _f.flee == min(20, _f.base_flee * 2) and _f.angry >= 2 and "angry" in _w[-1],
      f"a Rock: it's angry, easier to catch and quicker to run ({_f.catch}, {_f.flee}, {_w})")
_w = _f.bait()
check(_f.angry == 0 and _f.eating >= 2 and _f.catch == max(3, min(20, _f.base_catch * 2) // 2) and "eating" in _w[-1],
      f"Bait: it calms and eats; harder to catch, stays longer ({_f.catch}, {_f.flee})")
for _ in range(8):
    _w = _f._its_turn()
check(_f.eating == 0 and _f.catch == _f.base_catch and _f.flee == _f.base_flee and "watching carefully" in _w[-1],
      f"...it finishes eating and watches carefully again ({_w})")
_f2 = _bs.SafariFight(g, _ch, {"balls": 30}, _Always(1))
check(_f2.rock()[-1].endswith("fled!") and _f2.result == "fled", "after your turn it may flee")
_sf = {"balls": 1}
_f3 = _bs.SafariFight(g, _ch, _sf, _Never(1))
_w, _got = _f3.ball(False)
check(_got is None and _sf["balls"] == 0 and _f3.result == "out" and "missed" in _w[0].lower(),
      f"a wrong answer: the Safari Ball misses; the last one gone, the game's over ({_w})")


def _tap_safari(st, n=40):
    for _ in range(n):
        if st.mode != "TEXT":
            return
        st.handle_events([pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN, mod=0, unicode="\r")])


team(25)
_sz = route("SAFARI_ZONE", "FUCHSIA_CITY")
_balls0 = _sz.safari["balls"]
_x, _y = _sz.run.player
_wm = _sz._make_wild(_rnd.Random(3), (_x, _y - 1)); _wm = _wm and core.Mover("wild", _x, _y - 1, payload=_wm)
_wm_ok = _wm is not None
if _wm_ok:
    _wm.payload.is_shiny = True   # (a shiny is caught even on a wrong answer, as on the map: a sure catch for the check)
    _sz.run.floor.movers.append(_wm)
    _sz._meet_wild(_wm)
_ss = g.current_state
check(_wm_ok and isinstance(_ss, _bs.SafariState) and _ss.back is _sz, f"Safari Zone: meeting a wild Pokemon opens the Safari screen ({type(_ss).__name__})")
if isinstance(_ss, _bs.SafariState):
    _ss.fight.rng = _Never(1)
    _tap_safari(_ss)
    _ss.draw()
    pygame.image.save(g.screen, "dev/checks/out/kanto_safari_screen.png")
    check(_ss.mode == "MENU" and [c[0] for c in _ss.COMMANDS] == ["BALL", "BAIT", "ROCK", "RUN"],
          "...FireRed's four: BALL, BAIT, ROCK, RUN (dev/checks/out/kanto_safari_screen.png)")
    _ss.pick(2); _tap_safari(_ss)
    check(_ss.mode == "MENU" and _ss.fight.angry, "...throw a Rock: it's angry")
    _ss.pick(0)
    _ss.draw()
    pygame.image.save(g.screen, "dev/checks/out/kanto_safari_math.png")
    check(_ss.mode == "MATH", "...BALL: a sum first")
    _pr, _right, _opts = _ss.problem
    _ss.answer(next(i for i, o in enumerate(_opts) if o != _right))
    _team_n = len(story.player_team) + len(getattr(story, "pc_box", []) or [])
    for _ in range(80):
        if g.current_state is not _ss:
            break
        _ss.update(); _tap_safari(_ss)
    said.clear(); play(n=200)
    _gotit = any(m is _wm.payload for m in story.player_team)
    check(g.current_state is _sz and _gotit and _wm not in _sz.run.floor.movers and _sz.safari["balls"] == _balls0 - 1,
          f"...thrown and caught: back on the map, it's yours, one Safari Ball spent ({_sz.safari}, {said[-2:]})")
_wm2 = _sz._make_wild(_rnd.Random(5), (_x, _y - 1)); _wm2 = _wm2 and core.Mover("wild", _x, _y - 1, payload=_wm2)
if _wm2 is not None:
    _sz.run.floor.movers.append(_wm2)
    _sz._meet_wild(_wm2)
    _ss = g.current_state
    if isinstance(_ss, _bs.SafariState):
        _ss.fight.rng = _Never(1)
        _tap_safari(_ss); _ss.pick(3); _tap_safari(_ss)
    check(g.current_state is _sz and _wm2 not in _sz.run.floor.movers and _sz.safari["balls"] == _balls0 - 1,
          "...RUN: back on the map, it's gone, no ball spent")
check(not _sz.__class__._safari_screen.__get__(_sz)() or story.get_current_region() == "KANTO", "the screen is Kanto's own Safari (others switch it on in their data)")

print("G10) The Center 2F desks point at co-op; Berry Crush and Cerulean's Berry Powder man; the Fame Checker page")
from src.world import berry_powder as _bp, fame_checker as _fc
from src.states import berry_crush as _bc
story.inventory.pop("POWDER_JAR", None); story.story_flags.pop("berry_powder", None); story.story_flags.pop("got_powder_jar", None)


def _desk(st, who):
    """Step up to the counter in front of who (behind it, as FireRed's 2F attendants) and talk across it."""
    said.clear()
    spot = next(s for s, o in st._people().items() if o.get("text") == who)
    st.player = st.anim_from = (spot[0], spot[1] + 2); st.anim = 0; st.walk_goal = None
    st.step(0, -1)
    play(until=lambda: type(g.current_state).__name__ == "PickListState", n=400)
    return g.current_state


_c2 = town("CERULEAN_CITY", "KANTO_ROUTE_4", "center_2")
_pl = _desk(_c2, "Trade attendant")
check(type(_pl).__name__ == "PickListState" and [c[1] for c in _pl.choices] == ["open", None] and any("co-op session" in str(l) for l in said),
      f"Center 2F: the Trade Center attendant points at co-op, and offers to open a session ({said[-1:]})")
if type(_pl).__name__ == "PickListState":
    _pl.pick("open"); frames(2)
check(type(g.current_state).__name__ == "CoopState" and g.current_state.mode == "host", f"...yes: Options' co-op screen, to host ({type(g.current_state).__name__})")
if type(g.current_state).__name__ == "CoopState":
    g.change_state(g.current_state.back); frames(2)
_c2 = town("CERULEAN_CITY", "KANTO_ROUTE_4", "center_2")
said.clear()
_spot = next(s for s, o in _c2._people().items() if o.get("text") == "Link attendant")
_ev = _c2._people()[_spot]["event"]
check(_ev == {"world": "coop_desk", "desk": "union"}, f"...the Union Room desk too ({_ev})")
_rows = []


def _grab(st):
    _rows[:] = [c[1] for c in (getattr(st, "choices", None) or [])]


_c2b = town("CERULEAN_CITY", "KANTO_ROUTE_4", "house_n")
w = meet(_c2b, "Berry Powder man")
check(story.inventory.get("POWDER_JAR") and _bp.amount(story) == 0 and any("POWDER JAR" in str(l) for l in said),
      f"Cerulean's Berry Powder man: the Powder Jar, and his errand ({said[-2:]})")
check(_bc.powder_for("ORAN_BERRY", [True] * _bc.PRESSES) == _bc.strength("ORAN_BERRY") * (_bc.PRESSES + 2) + 2 * _bc.PRESSES
      and _bc.powder_for("CHERI_BERRY", [False, False]) == 2 * _bc.strength("CHERI_BERRY"),
      "Berry Crush: powder for each right answer, more for quick ones and a finished crush")
story.inventory["ORAN_BERRY"] = 2
_c2 = town("CERULEAN_CITY", "KANTO_ROUTE_4", "center_2")
_pl = _desk(_c2, "Link attendant")
check(type(_pl).__name__ == "PickListState" and "crush" in [c[1] for c in _pl.choices] and "open" in [c[1] for c in _pl.choices],
      f"...with the Powder Jar, the Union Room desk has the Berry crusher too ({[c[1] for c in getattr(_pl, 'choices', [])]})")
if type(_pl).__name__ == "PickListState":
    _pl.pick("crush"); frames(2)
    _pl2 = g.current_state
    check(type(_pl2).__name__ == "PickListState" and "ORAN_BERRY" in [c[1] for c in _pl2.choices], "...pick a Berry to crush")
    if type(_pl2).__name__ == "PickListState":
        _pl2.pick("ORAN_BERRY"); frames(2)
_cr = g.current_state
check(isinstance(_cr, _bc.BerryCrushState) and story.inventory.get("ORAN_BERRY") == 1, f"...the Berry goes in the crusher ({type(_cr).__name__})")
if isinstance(_cr, _bc.BerryCrushState):
    _cr.handle_events([pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN, mod=0, unicode="\r")])
    for _k in range(_bc.PRESSES):
        _pr, _right, _opts = _cr.problem
        _cr.answer(_opts.index(_right))
        if _k == 3:
            _cr.update(); _cr.draw(); pygame.image.save(g.screen, "dev/checks/out/kanto_berry_crush.png")
    _cr.update(); _cr.draw(); pygame.image.save(g.screen, "dev/checks/out/kanto_berry_crush_done.png")
    _want = _cr.powder
    for _k in range(30):
        _cr.update()
    _cr.close()
    said.clear(); play(n=200)
    check(g.current_state is _c2 and _want > 0 and _bp.amount(story) == _want and any("total amount" in str(l) for l in said),
          f"...sums crush it: {_want} units of Berry Powder in the Jar ({said[-2:]})")
story.story_flags["berry_powder"] = 120
_c2b = town("CERULEAN_CITY", "KANTO_ROUTE_4", "house_n")
story.inventory.pop("ENERGY_ROOT", None)
w = meet(_c2b, "Berry Powder man", picks=[("ENERGY_ROOT", 80)])
check(story.inventory.get("ENERGY_ROOT") == 1 and _bp.amount(story) == 40, f"...he swaps 80 units for an Energy Root, FireRed's price ({_bp.amount(story)}, {said[-2:]})")
w = meet(_c2b, "Berry Powder man", picks=[("PP_UP", 3000)])
check(not story.inventory.get("PP_UP") and _bp.amount(story) == 40 and any("enough" in str(l) for l in said), "...not enough powder: nothing")
# the Fame Checker page
from src.states.systems.journal import JournalState
for _f in ("visited_PEWTER_CITY", "visited_CERULEAN_CITY"):
    story.story_flags[_f] = True
_bdg = {k: list(v) for k, v in story.badges.items()}
story.badges.setdefault("KANTO", [])
if not story.has_badge("BOULDER"):
    story.badges["KANTO"].append("BOULDER")
_fr = {r["key"]: r for r in _fc.rows(g)}
check("BROCK" in _fr and [k for k, _t in _fr["BROCK"]["facts"]][:2] == [True, True] and "GIOVANNI" not in _fr,
      f"Fame Checker: people you've met, their notes filled in as you go ({sorted(_fr)})")
_js = JournalState(g, g.current_state, tab="FAME")
check("FAME" in _js.tab_buttons and any(r["title"] == "Brock" for r in _js.rows), "...a FAME tab in the Journal, in Kanto")
_js.selected = next(i for i, r in enumerate(_js.rows) if r["title"] == "Brock")
g.change_state(_js); _js.draw(); pygame.image.save(g.screen, "dev/checks/out/kanto_fame_checker.png")
_js.go_back(); frames(2)
story.badges.clear(); story.badges.update(_bdg)

# ---- end-of-region verify list (12-14)
# Berry Forest's hidden Berries come back every 1,500 steps (FireRed's recurring hidden items); others stay found
from src.world import daily_hidden as _dh, trainer_tower as _tt
import types as _types
_fc0 = {k: dict(v) for k, v in (getattr(story, "feat_counts", None) or {}).items()}
story.feat_counts = {"KANTO": {"steps": 100}}
_bf, _ot = "hidden_BERRY_FOREST_0_31_25", "hidden_SEVEN_ISLAND__59_32"
_dh.mark(story, _bf); _dh.mark(story, _ot)
check(_dh.found(story, _bf) and _dh.found(story, _ot), "Berry Forest: a hidden Berry, once picked, is gone for now")
story.feat_counts["KANTO"]["steps"] += 1499
check(_dh.found(story, _bf), "...still gone after 1,499 steps")
story.feat_counts["KANTO"]["steps"] += 1
check(not _dh.found(story, _bf) and _dh.found(story, _ot), "...back after 1,500 steps, as in FireRed; Seven Island's hidden Berry stays found")
story.feat_counts = _fc0
# the Trainer Tower's owner gives each climb's prize once (FireRed's GiveChallengePrize); a second climb: a time, no prize
_said_tt = []
def _tt_climb():
    story.story_flags.update({"tt_on": True, "tt_climb_KNOCKOUT": True, "tt_floor_8": True})
    _said_tt.clear(); _tt._owner(_types.SimpleNamespace(game=g), _said_tt.extend)
_pz = {"UP_GRADE": "UPGRADE"}.get(_tt.data()["prizes"]["KNOCKOUT"], _tt.data()["prizes"]["KNOCKOUT"])
story.story_flags.pop("tt_prize_KNOCKOUT", None); story.inventory.pop(_pz, None)
_tt_climb()
_n1 = story.inventory.get(_pz, 0)
_tt_climb()
check(_n1 == 1 and story.inventory.get(_pz, 0) == 1 and not any("received" in str(l) for l in _said_tt),
      f"Trainer Tower: the Knockout climb's prize ({_pz}) once; climbing again gives a time, no second prize ({_said_tt[-2:]})")

# Navel Rock's Ho-Oh (12-14): on its perch (9,6) as you arrive, FireRed's; step onto the walkway's head and it flaps,
# cries and flies down five tiles to you, and the battle starts (NavelRock_Summit_EventScript_HoOh)
story.story_flags.pop("navel_rock_ho_oh", None)
p = route("NAVEL_ROCK", "ONE_ISLAND", floor=8)
_ho = p._scene_mover("SEEK HO-OH") if hasattr(p, "_scene_mover") else None
frames(3)
check(_ho is not None and (_ho.x, _ho.y) == (9, 6), f"Navel Rock: Ho-Oh up on its perch as you come up ({(_ho.x, _ho.y) if _ho else None})")
p.run.player = [9, 12]
_seen, _bt = set(), None
for _k in range(900):
    frames(1)
    if _ho is not None:
        _seen.add((_ho.x, _ho.y))
    if _k == 200:
        pygame.image.save(g.screen, "dev/checks/out/kanto_ho_oh_perch.png")
    if hasattr(g.current_state, "math_ui"):
        _bt = g.current_state
        break
    if getattr(g.current_state, "dialogue_box", None) is not None and getattr(g.current_state.dialogue_box, "visible", False):
        g.current_state.dialogue_box.advance()
check(_bt is not None and {(9, 8), (9, 10), (9, 11)} <= _seen,
      f"...step onto the walkway and it flies down to you, then the battle ({type(g.current_state).__name__}, {sorted(_seen)})")
g.change_state(p); frames(2)

story.story_flags.clear(); story.story_flags.update(_flags0)
story.inventory.clear(); story.inventory.update(_inv0)
story.player_team, story.money = _team0, _money0
print(f"##### {fails} failures")
