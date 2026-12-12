# Paldea's bosses as Scarlet plays them (F8, 12-12): src/world/paldea_bosses.py - the wide named bar, Terapagos's three shields
# and phases, the rogue Koraidon / Miraidon against your own, Area Zero's tag battles, Stellar once a type, Tera Shell,
# Ogerpon's and Pecharunt's HP. The battles are the story's own events (story_events.py, the built maps).
#   bash dev/checks/run.sh paldea_bosses
fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m, flush=True)
    if not c:
        fails.append(m)


import json, random
from src.world import paldea_bosses as B, story_events as SE, walked_legend as WL, ogerpon_fight as OF
from src.states.overworld import common as C, titan_view as TV
from src.states.battle import TrainerBattleState, TrainerIntroState
random.seed(8)
g.live3d_headless = True
F = story.story_flags
F["received_starter_paldea"] = F["pd_tera_orb"] = True
F["paldea_version"] = "SCARLET"
story.inventory["TERA_ORB"] = 1
story.current_area_key = "PALDEA_AREA_TWO"
T = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
MV = json.load(open("assets/data/moves.json", encoding="utf-8"))


def team(*ids, lv=85):
    story.player_team = [mk(i) for i in ids]
    for p in story.player_team:
        p.level = lv; p.current_hp = p.get_max_hp()
    return story.player_team


def walk(o):
    if isinstance(o, dict):
        yield o
        for v in o.values():
            yield from walk(v)
    elif isinstance(o, list):
        for v in o:
            yield from walk(v)


def battle_of(info, flag="x_test"):
    b = C._start_event_battle(g, story.current_area_key, info, flag).next_state
    g.change_state(b)
    return b


def lines_of(b, n=900):
    return " | ".join(drive(b, n))


print("1) the bar's words")
EV = SE.EVENTS
got = {k: B.title_for(EV[k]["battle"]) for k in ("paldea_klawf_1", "paldea_bombirdier_2", "paldea_orthworm_1", "paldea_great_tusk_2",
       "paldea_iron_treads_1", "paldea_dondozo_1", "paldea_tatsugiri", "paldea_starmobile", "kitakami_okidogi", "paldea_katy", "paldea_zero_greattusk")}
check(all(got[k] and got[k].endswith("Titan") for k in got if k.split("_")[1] in ("klawf", "bombirdier", "orthworm", "great", "iron", "dondozo", "tatsugiri"))
      and got["paldea_starmobile"] == "Segin Starmobile" and got["kitakami_okidogi"] == "Okidogi", f"Titans, Starmobiles, the Loyal Three: {got}")
check(got["paldea_katy"] is None and got["paldea_zero_greattusk"] is None, "a Leader and Area Zero's Great Tusk: the usual box")
legends = {e["legend"]["name"]: e["legend"] for e in walk(T["APPLE_HILLS"]) if isinstance(e.get("legend"), dict)}
pe = legends["Pecharunt"]
check(pe["title"] == "Pecharunt" and pe["hp_mult"] == 2 and pe["mint"] == "TIMID" and pe["level"] == 88 and all(m in MV for m in pe["moves"]), f"Pecharunt: {pe['moves']}")

print("2) Terapagos: the first shield")
fights = [e["battle"] for e in walk(T["UNDERDEPTHS_CHAMBER"]) if isinstance(e.get("battle"), dict) and e["battle"].get("team") == [1024]]
ktp = next(f for f in fights if f["hp_mult"] == 2)
stp = next(f for f in fights if f["hp_mult"] == 4)
scn = [s for s in T["UNDERDEPTHS_CHAMBER"]["scenes"] if any((c.get("event") or {}).get("battle") for c in s.get("cast") or [])]
check(len(scn) == 1 and "not:pd_ud_stellar" in scn[0]["condition"], "the scene goes straight into the second battle")
team(9, 6, 3)
b = battle_of(ktp); lines_of(b)
check(b.boss_title == "Terapagos, the Indigo Disk" and not B.rules(b) and b.opponent_pokemon.__dict__["_hp_mult"] == 2, "Kieran's: the bar, no shield")
foe = b.opponent_pokemon
from src.pokemon.mechanics import TypeAdvantage
chart = TypeAdvantage(g.loader.area_data.get("TYPE_CHART", {}))
d = dict(MV["SURF"], type="WATER"); me = b.player_pokemon
check(b.ab(foe) == "TERASHELL" and b.mv_effectiveness(me, foe, "SURF", d, 1.0, chart) == 0.5 and b.mv_effectiveness(me, foe, "AURA-SPHERE", d, 2.0, chart) == 0.5,
      "Tera Shell, unhurt: every hit is not very effective")
b.opponent_hp -= 1
check(b.mv_effectiveness(me, foe, "SURF", d, 1.0, chart) == 1.0, "hurt: as usual")

team(9, 6, 3)
b = battle_of(stp); said = lines_of(b)
foe, R, full = b.opponent_team[0], b.boss_rules, b.opponent_team[0].get_max_hp()
check(b.is_doubles and b.partner_name == "Carmine" and b.boss_title.endswith("Hidden Treasure of Area Zero") and B.shield_up(b) and "shield" in said, f"{b.boss_title}: {said[:160]}")
check(foe.types == ["NORMAL"] and getattr(foe, "_stellar", False) and full > 1400, f"Stellar Form, Normal, {full} HP")
b.draw(); pygame.image.save(g.screen, "dev/checks/out/paldea_boss_terapagos.png")
me, mate = b.p_slots
water = dict(MV["SURF"], type="WATER")
check(B.hit(b, me, foe, water, 100, []) == 50, "half of a hit gets through")
me._tera_types, me.tera_type = list(me.types), "WATER"
check((B.hit(b, me, foe, water, 100, []), B.hit(b, me, foe, dict(water, type="ICE"), 100, [])) == (120, 100), "Terastallized: 100%, 120% of its own type")
me._tera_types = None
check(B.blocks(b, me, foe, MV["THUNDER-WAVE"]) and not B.blocks(b, me, me, MV["SWORDS-DANCE"]) and not B.blocks(b, foe, me, MV["THUNDER-WAVE"]), "status moves don't reach it; yours and its own do")
left = foe.current_hp - B._floor(foe, 0)
check(B.hit(b, me, foe, water, 10 ** 6, []) == left and B._floor(foe, 0) == round(full * .73), f"a giant hit stops at the shield's edge ({left} of {full})")

print("3) the shield breaks: phase 2, you alone")
me._tera_types, me.types, me.tera_type = list(me.types), ["FIRE"], "FIRE"
b._gimmicks()["tera_used"]["player"] = True
foe.status = "poison"
b.stages(me)["ATTACK"], b.stages(foe)["SPATK"] = 2, 3
b.weather, b.weather_turns = "RAIN", 5
b._hurt(foe, left)
ln = b._collect_faints(); txt = " | ".join(ln)
check(R["phase"] == 1 and foe.current_hp == B._floor(foe, 0) and "shattered" in txt and foe.types == ["PSYCHIC"], txt)
check(mate.current_hp == 0 and "ZEN HEADBUTT" in txt and "fainted" in txt, "Carmine's Sinistcha is knocked out")
check(not foe.status and not any(b.stages(me).values()) and not any(b.stages(foe).values()) and b.weather == "RAIN", "its condition and every stat change gone, the rain stays")
check(me.types == ["WATER"] and not me._tera_types and R["charge"] == 0 and not b.tera_option(), "your Terastallization undone, the Tera Orb empty")
out = []
B.hit(b, me, foe, water, 10, out); one = b.tera_option(); B.hit(b, me, foe, water, 10, out)
b._focus(me, foe)
check(not one and b.tera_option() and "full of energy" in " ".join(out), "two damaging hits charge it")
lines_of(b)
check(b.p_slots[1] is mate and b._next_input_slot(0) is None and b.battlers("player") == [me], "you alone beside an empty spot")

print("4) phase 3, Kieran; the last stretch")
b._hurt(foe, foe.current_hp - 1)   # (past the shield by something that isn't a move: still held at its edge)
txt = " | ".join(b._collect_faints())
check(foe.current_hp == B._floor(foe, 1) and foe.types == ["WATER"] and "Kieran" in txt and B.shield_up(b), txt)
lines_of(b, 2500); b._replace_fainted()   # (the turn's end fills the empty spot)
check(b.p_slots[1] is not None and b.p_slots[1].id == 1019 and b.is_partner(b.p_slots[1]) and b.partner_name == "Kieran" and len(b.partner_team) == 6,
      f"Kieran's {b.p_slots[1] and b.p_slots[1].display_name} beside you, four more behind it")
b.draw(); pygame.image.save(g.screen, "dev/checks/out/paldea_boss_kieran.png")
b._hurt(foe, foe.current_hp - 1)
b._collect_faints()
check(R["phase"] == 3 and foe.current_hp == B._floor(foe, 2) and not B.shield_up(b) and foe.types == ["WATER"], "the last shield gone: Water to the end")
check(B.hit(b, me, foe, water, 100, []) == 100, "full hits now")
foe.pp = {"TERA-STARSTORM": 0}; b._collect_faints()
check(not foe.__dict__.get("pp"), "it never runs out of PP")
F["pd_ud_kieran"] = F["pd_ud_berserk"] = True
B.lost(b)
check(not F.get("pd_ud_kieran") and not F.get("pd_ud_berserk"), "lost: back to before Kieran's battle")

print("5) played through, turn by turn")
team(9, 6, 3, lv=100)
b = battle_of(stp); foe = b.opponent_team[0]; turns = 0
lines_of(b)
kinds = [foe.types[0]]
while turns < 60 and not b.player_won and g.current_state is b:
    if b.phase == "D_PICK" or b.phase not in ("MENU",):
        break
    b.chosen_move = next((m for m in ("SURF", "FLAMETHROWER", "ENERGY-BALL") if m in b.player_pokemon.moves), None) or next(m for m in b.player_pokemon.moves if MV[m]["power"])
    b._pending_target, b._answer_mode = foe, "max_roll"
    me = b.player_pokemon; me.current_hp = b.player_hp = me.get_max_hp(); me.cure_status(); me.pp = {}
    b.resolve_turn(True)
    drive(b, 4000); turns += 1
    if foe.types[0] != kinds[-1]:
        kinds.append(foe.types[0])
check(b.player_won and kinds == ["NORMAL", "PSYCHIC", "WATER"], f"beaten in {turns} turns, by way of {kinds} ({b.phase}, {foe.current_hp} HP)")

print("6) the Guardian of Paradise")
for ver, pid in (("SCARLET", 1007), ("VIOLET", 1008)):
    F["paldea_version"] = ver
    mine = team(9, 6)
    b = B.guardian(g, dialogue=EV["paldea_zero_koraidon"]["dialogue"]); g.change_state(b); lines_of(b)
    me, foe = b.player_pokemon, b.opponent_pokemon
    check((me.id, me.level, foe.id, foe.level) == (pid, 68, pid, 72) and me not in mine and b.boss_title.endswith("the Guardian of Paradise"), b.boss_title)
    b.open_party_menu(); t1 = " ".join(b.dialogue_box.text_lines); lines_of(b)
    b._open_bag(); t2 = " ".join(b.dialogue_box.text_lines); lines_of(b)
    check("won't open" in t1 and "Bag" in t2 and not b.tera_option(), "your Poke Balls and the Bag are locked; the Tera Orb isn't ready")
    b.player_hp = me.current_hp = 5
    said, n = "", 0
    while b.phase == "MENU" and not b.tera_option() and n < 6:
        b.chosen_move = "ENDURE"; b.opponent_hp = b.opp_max_hp; b.resolve_turn(True); said += lines_of(b, 3000); n += 1
    check(n == B.ORB_TURNS and b.player_hp > 0 and b.tera_option(), f"it holds on; after {n} turns the Orb shines ({b.player_hp} HP)")
    b.draw(); pygame.image.save(g.screen, f"dev/checks/out/paldea_boss_{pid}.png")
    b.activate_tera(); lines_of(b)
    check(me.types == ["DRAGON"], "Terastallized: Dragon")
    me.current_hp = b.player_hp = me.get_max_hp(); b.opponent_hp = foe.current_hp = 40
    b.chosen_move = "TERA-BLAST"; b._answer_mode = "max_roll"; b.stages(foe)["SPEED"] = -6; b.resolve_turn(True); drive(b, 3000)
    check(b.player_won or b.opponent_hp <= 0, f"Tera Blast ends it ({b.phase})")
    b.player_won = True; b.exit_battle()
    check(story.player_team == mine and F.get("pd_zero_koraidon"), "your own team back, the story goes on")
    F.pop("pd_zero_koraidon", None)
    b = B.guardian(g); g.change_state(b); b.player_won = False; b.exit_battle(lost=True)
    check(story.player_team == mine and not F.get("pd_zero_koraidon"), "lost: your team back, still there to try again")
F["paldea_version"] = "SCARLET"

print("7) Area Zero's tag battles")
want = {"paldea_zero_glimmora": ("Nemona", 62), "paldea_zero_screamtail": ("Penny", 62), "paldea_zero_ironbundle": ("Penny", 62),
        "paldea_zero_greattusk": ("Arven", 62), "paldea_zero_irontreads": ("Arven", 62),
        **{"paldea_zero_lab_door" + k + v: (w, 64) for v in ("", "_v") for k, w in (("", "Nemona"), ("_2", "Penny"), ("_3", "Arven"))}}
bad = []
for k, (who, lv) in want.items():
    team(9, 6)
    b = battle_of(EV[k]["battle"])
    ms = set(b.opponent_team[0].moves) | {m for p in b.partner_team for m in p.moves}
    if not (b.is_doubles and b.partner_name == who and len(b.partner_team) == 6 and b.opponent_team[0].level == lv and ms <= set(MV) and len(b.opponent_team) == 1
            and getattr(b, "titan_view", None) is None):
        bad.append(k)
check(not bad, f"{len(want)} battles, each friend with their six and the file's moves {bad}")
check([EV["paldea_zero_lab_door" + k]["flag"] for k in ("", "_2", "_3")] == ["pd_zero_door_1", "pd_zero_door_2", "pd_zero_lab_open"], "the lab door: three in a row, the last opens it")
door = [s for s in T["PALDEA_AREA_ZERO_DEPTHS"]["scenes"] if str(s.get("flag", "")).startswith("pd_zero_door_")]
check(len(door) == 4, f"and on into the next: {len(door)} scenes")

print("8) the Titans' chases")
runs = {s["flag"]: s for m in T.values() for s in m.get("scenes") or [] if str(s.get("flag", "")).startswith("pd_") and str(s.get("flag", "")).split("_run")[-1] in ("", "_scarlet", "_violet") and "_run" in s["flag"]}
check(len(runs) == 6 and all(s["cast"][0]["leave_path"] and str(s["cast"][0]["sheet"]).startswith("mon:") for s in runs.values()), f"{sorted(runs)}")

print("9) Stellar once a type; Teraform Zero")
team(445, 6); p = story.player_team[0]; p.tera_type = "STELLAR"
b = TrainerBattleState(g, [mk(143)], trainer_class="TRAINER", trainer_name="Rival"); g.change_state(b); lines_of(b)
b.terastallize(p); b.turn_count = 3
first = (b.stab_mult(p, "DRAGON"), b.stab_mult(p, "FIRE"))
p._stellar_used = {"DRAGON": 3, "FIRE": 3}
same = (b.stab_mult(p, "DRAGON"), b.stab_mult(p, "FIRE")); b.turn_count = 4
check((first, same, (b.stab_mult(p, "DRAGON"), b.stab_mult(p, "FIRE"), b.stab_mult(p, "WATER"))) == ((2.0, 1.2), (2.0, 1.2), (1.5, 1.0, 1.2)), "each type's boost once, all through its turn")
p.__dict__.pop("_stellar_used"); b._use_move(p, b.opponent_pokemon, "EARTHQUAKE", "A", "B", 500, 500)
check(p.__dict__.get("_stellar_used") == {"GROUND": 4}, "a hit uses it up")
t = mk(1024); team(1024, 6); t = story.player_team[0]; t.tera_type = "STELLAR"
b = TrainerBattleState(g, [mk(143)], trainer_class="TRAINER", trainer_name="Rival"); g.change_state(b); lines_of(b)
b.weather, b.weather_turns = "RAIN", 5; b.set_terrain("grassy")
txt = " ".join(b.terastallize(t)); t._stellar_used = {"FIRE": 0}
check("Teraform Zero" in txt and not b.weather and not b.terrain() and b.stab_mult(t, "FIRE") == 1.2, "Terapagos clears the field, and its boost never runs out")

print("10) Ogerpon and Pecharunt")
o = OF.make(g, 20); import copy; base = copy.copy(o); base.__dict__.pop("_hp_mult")
check(o.get_max_hp() == int(base.get_max_hp() * 1.7) and not o.is_shiny, f"Ogerpon: {o.get_max_hp()} HP in each mask, 170% of {base.get_max_hp()}")
team(1017, 1014)
check(len(B.pecharunt_lines(g)) == 2, "Pecharunt knows Ogerpon and the Loyal Three")


class _Map:
    game, area_key = g, "APPLE_HILLS"

    def show_message(self, lines, callback=None):
        callback()


WL.event(_Map(), {"legend": pe}, [], None); b = getattr(g.current_state, "next_state", None) or g.current_state
check(b.boss_title == "Pecharunt" and b.opponent_pokemon.__dict__["_hp_mult"] == 2 and b.opponent_pokemon.mint == "TIMID" and not b.opponent_pokemon.is_shiny and b.worn_lines, "Pecharunt at twice its HP, under its bar, never Shiny")
print("11) Nemona by your Badges")
from src.world import paldea_story as PS
nem = {}   # {lobby: {event key: conditions}}
for k in ("PALDEA_AREA_TWO", "PALDEA_ARTAZON", "PALDEA_LEVINCIA", "PALDEA_CASCARRAFA", "PALDEA_MEDALI", "PALDEA_MONTENEVERA", "PALDEA_ALFORNADA", "PALDEA_GLASEADO"):
    for p in walk({"r": T[k]["rooms"]["gym"]["people"], "m": T[k]["people"]}):
        if str(p.get("_from_event", "")).startswith("paldea_nemona_") and p["_from_event"][-1] in "357":
            nem.setdefault(k, {})[p["_from_event"][-1]] = p["condition"]
check(len(nem) == 8 and all(set(v) == set("357") for v in nem.values()), f"all three battles at every Gym: { {k: sorted(v) for k, v in nem.items()} }")


def ok(c):
    if isinstance(c, dict):
        return any(map(ok, c["any"]))
    return not ok(c[4:]) if c.startswith("not:") else bool(PS.condition(story, c.split(":")[-1]) if c.startswith("world:") else story.story_flags.get(c))


def here(k, flags):
    story.story_flags.clear(); story.story_flags.update({f: True for f in flags})
    return [n for n, cond in sorted(nem[k].items()) if all(map(ok, cond))]


def lines_up(k, label, flags, room="gym"):   # how many things they have to say right now (one, or the game opens a menu)
    story.story_flags.clear(); story.story_flags.update({f: True for f in flags})
    return max([0] + [sum(all(map(ok, c["condition"])) for c in (p if isinstance(p, list) else [p])) for p in T[k]["rooms"][room]["people"]
                      if any(c.get("text") == label for c in (p if isinstance(p, list) else [p]))])


import itertools
G = PS.GYM_FLAGS
SIGNED = {"pd_brassius": ["pd_brassius_signup"], "pd_iono": ["pd_iono_signup", "pd_iono_test"], "pd_kofu": ["pd_kofu_wallet", "pd_kofu_test"],
          "pd_larry": ["pd_larry_signup"], "pd_ryme": ["pd_ryme_signup"], "pd_tulip": ["pd_tulip_signup"], "pd_grusha": ["pd_slope_signup", "pd_slope"]}
bad = []
for n in range(9):
    for has in (G[:n], G[8 - n:]):
        for extra in itertools.product((0, 1), repeat=3):
            fl = [*has, *[f"pd_nemona_{x}" for x, e in zip("357", extra) if e], *(["pd_grusha_league"] if n == 8 else []),
                  *[f for w, fs in SIGNED.items() if w in has for f in fs]]
            bad += [(k, who, fl) for k in nem for who in ("Nemona", "Receptionist") if lines_up(k, who, fl) > 1]
check(not bad, f"never two things to say at once {bad[:3]}")
check(here("PALDEA_LEVINCIA", G[:1]) == [] and here("PALDEA_LEVINCIA", G[:2]) == ["3"] and here("PALDEA_LEVINCIA", [*G[:2], "pd_nemona_3"]) == [], "the third Gym, as the Journal goes")
check(here("PALDEA_MONTENEVERA", [G[1], G[3]]) == ["3"] and here("PALDEA_MONTENEVERA", [G[1], G[3], "pd_nemona_3"]) == [], "or any other that's your third")
check(here("PALDEA_MEDALI", [*G[:5], "pd_nemona_3"]) == ["5"] and here("PALDEA_MEDALI", [*G[:4], "pd_nemona_3"]) == [] and here("PALDEA_GLASEADO", [*G[:4], G[7]]) == ["5"], "after the fifth Badge, whichever it was")
check(here("PALDEA_ALFORNADA", [*G[:6], "pd_nemona_5"]) == ["7"] and here("PALDEA_GLASEADO", [*G[:6], "pd_nemona_5"]) == ["7"] and here("PALDEA_ALFORNADA", [*G[:6], "pd_nemona_5", "pd_nemona_7"]) == [], "the seventh Gym")
print(f"##### {len(fails)} failures")
