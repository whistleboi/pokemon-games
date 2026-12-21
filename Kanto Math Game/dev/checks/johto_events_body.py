# Johto's events PLAYED on their maps (J3, 11-23; AUDIT_GUIDE 8, as kanto_events): walk up to whoever it is, talk (walk into
# them), tap through what's said, pick what a player would, fight the battles; then look at what you got. The data side is
# checked in johto_canon (which already plays the Apricorns, Kurt, the phone, Primo, the radio, the Contest, the Frontier, the
# Safari Zone, the Odd Egg, the tutors and the Dragon Shrine's Dratini); this plays the rest.
#   bash dev/checks/run.sh -v johto_events
_src = open("dev/checks/kanto_events_body.py", encoding="utf-8").read()
exec(_src[:_src.index("_flags0, _inv0, _team0, _money0 = ")])
import datetime as _dt

story.starting_region = "JOHTO"
g.player_character = "ethan"
BADGES8 = ["ZEPHYR", "HIVE", "PLAIN", "FOG", "STORMBADGE", "MINERAL", "GLACIER", "RISING"]
_real_date = _dt.date


def on_day(name):
    """Make the game's clock read this weekday ("mon" ... "sun"): the Week Siblings, Friday's Lapras."""
    days = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]
    base = _real_date(2026, 11, 23)   # (a Monday)

    class _Day(_real_date):
        @classmethod
        def today(cls):
            return base + _dt.timedelta(days=days.index(name))
    _dt.date = _Day


def johto(badges=8, flags=(), items=()):
    """A Johto save part-way: badges, flags, key items."""
    story.badges["JOHTO"] = BADGES8[:badges]
    for f in flags:
        story.story_flags[f] = True
    for i in items:
        story.inventory[i] = story.inventory.get(i, 0) + 1


def fight_trainer(st, name, n=8000):
    """Walk into a route's trainer called name (on whichever floor he stands) and fight it out."""
    said.clear()
    hit = lambda fl: next((m for m in fl.movers if m.kind == "trainer" and isinstance(m.payload, tuple) and (m.payload[1] or {}).get("name") == name), None)
    if hit(st.run.floor) is None:
        for i in range(st.run.n_floors):
            if hit(st.run.made(i)) is not None:
                st.run.enter_floor(i); frames(2)
                break
    f = st.run.floor
    f.movers = [m for m in f.movers if m.kind != "wild"]
    m = hit(f)
    if m is None:
        return None
    for dx, dy in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        b = (m.x + dx, m.y + dy)
        if f.walkable(*b) and f.mover_at(*b) is None and b not in f.exits:
            st.run.player = b; st.anim = 0
            st.step(-dx, -dy)
            break
    else:
        return None
    play((), n)
    return list(said)


def won(flag):
    return bool(story.story_flags.get(flag))


story.balls_left = 20
story.story_flags.update({"received_starter_johto": True, "starter_johto": 155})

print("1) In-game trades: walk up with the Pokemon they want, get theirs with its nickname and held item (HGSS)")
for area, came, who, want, give, nick, item, flag in (
        ("VIOLET_CITY", "JOHTO_ROUTE_31", "Kyle", 69, 95, "Rocky", "PERSIM_BERRY", "violet_onix_trade"),
        ("GOLDENROD_CITY", "JOHTO_ROUTE_34", "Trader", None, None, None, None, "goldenrod_machop_trade"),
        ("OLIVINE_CITY", "JOHTO_ROUTE_39", "Trader", None, None, None, None, "olivine_krabby_trade"),
        ("BLACKTHORN_CITY", "JOHTO_ROUTE_45", "Trader", None, None, None, None, "blackthorn_dodrio_trade")):
    opt = next(o for o in g.loader.area_data["STORY_PROGRESSION"][area]["explore_options"]
               if o.get("text") == who and (o.get("event") or {}).get("trade"))
    tr = opt["event"]["trade"]
    want, give, nick, item = tr["want"], tr["give"], tr.get("nickname"), tr.get("item")
    story.story_flags.pop(flag, None)
    johto()
    team(want, level=20)
    t = town(area, came)
    w = meet(t, who, picks=[True, True, True])
    got = next((p for p in story.player_team if p.id == give), None)
    check(w is not None and got is not None and won(flag) and (not nick or nick in str(getattr(got, "nickname", "") or getattr(got, "name", "")))
          and (not item or getattr(got, "held_item", None) == item),
          f"{area}: {who} takes #{want}, gives #{give} {nick!r} holding {item} (got {got and (got.id, getattr(got, 'nickname', None), getattr(got, 'held_item', None))}; {w and w[:1]})")

print("2) Kenya: the Goldenrod gate guard's Spearow carries a letter to the sleepy man on Route 31; HP Up back (HGSS)")
for f in ("got_kenya", "kenya_delivered", "got_hp_up_kenya_guard"):
    story.story_flags.pop(f, None)
johto(badges=2)
team(158, level=20)
story.inventory.pop("HP_UP", None)
t = town("GOLDENROD_CITY", "JOHTO_ROUTE_35")
meet(t, "Gate guard", picks=[True, True])
check(won("got_kenya") and any(p.id == 21 for p in story.player_team), f"the guard lends you Kenya (Spearow) {[p.id for p in story.player_team]}")
r = route("JOHTO_ROUTE_31", "VIOLET_CITY")
w = meet(r, "Sleepy man")
check(won("kenya_delivered") and story.inventory.get("TM085", 0) >= 1, f"Route 31's sleepy man reads the letter: TM Rest ({w and w[:1]})")
t = town("GOLDENROD_CITY", "JOHTO_ROUTE_35")
meet(t, "Gate guard", picks=[True, True])
check(won("got_hp_up_kenya_guard") and story.inventory.get("HP_UP", 0) >= 1, "back at the gate: an HP Up")

print("3) Kirk's Shuckie (Cianwood): a Shuckle holding Berry Juice")
story.story_flags.pop("got_shuckie", None)
johto(badges=4)
team(158, level=30)
t = town("CIANWOOD_CITY", "JOHTO_ROUTE_41")
meet(t, "Kirk", picks=[True, True])
sh = next((p for p in story.player_team if p.id == 213), None)
check(won("got_shuckie") and sh is not None and getattr(sh, "held_item", None) == "BERRY_JUICE", f"Shuckie joins, holding Berry Juice ({sh and sh.held_item})")

print("4) The Week Siblings: each on their own day, an item once (HGSS; their Ribbons: part 20)")
for day, area, came, who in (("mon", "JOHTO_ROUTE_40", "OLIVINE_CITY", "Monica"), ("tue", "JOHTO_ROUTE_29", "NEW_BARK_TOWN", "Tuscany"),
                             ("wed", "LAKE_OF_RAGE", "JOHTO_ROUTE_43", "Wesley"), ("thu", "JOHTO_ROUTE_36", "VIOLET_CITY", "Arthur"),
                             ("fri", "JOHTO_ROUTE_32", "VIOLET_CITY", "Frieda"), ("sat", "BLACKTHORN_CITY", "JOHTO_ROUTE_45", "Santos"),
                             ("sun", "JOHTO_ROUTE_37", "ECRUTEAK_CITY", "Sunny")):
    johto(badges=8)
    other = "tue" if day != "tue" else "wed"
    on_day(other)
    st = place(area, came)
    absent = meet(st, who) is None
    on_day(day)
    inv0 = dict(story.inventory)
    st = place(area, came)
    w = meet(st, who, picks=[True])
    gained = {k: v - inv0.get(k, 0) for k, v in story.inventory.items() if v > inv0.get(k, 0)}
    inv1 = dict(story.inventory)
    meet(place(area, came), who, picks=[True])
    again = {k: v - inv1.get(k, 0) for k, v in story.inventory.items() if v > inv1.get(k, 0)}
    check(absent and w is not None and gained and not again, f"{who} ({day}): not there on other days; an item ({gained}), once ({again or 'nothing more'})")
_dt.date = _real_date

print("5) Mr. Pokemon trades vitamins for the Red Scale (ours: the Exp. Share retired, 11-16)")
johto(badges=7, flags=("defeated_red_gyarados",), items=("RED_SCALE",))
story.story_flags.pop("traded_red_scale", None)
r = place("MR_POKEMONS_HOUSE", "JOHTO_ROUTE_30")
w = meet(r, "Show the Red Scale", picks=[True])
check(won("traded_red_scale") and not story.inventory.get("RED_SCALE") and story.inventory.get("CARBOS", 0) >= 1, f"the scale for six vitamins ({w and w[:1]})")

print("6) Mt. Mortar's Karate King: beat him, a Tyrogue (HGSS)")
johto(badges=6)
ace()
r = route("MT_MORTAR", "JOHTO_ROUTE_42")
w = fight_trainer(r, "Karate King Kiyo")
check(any(p.id == 236 for p in story.player_team) or any(p.id == 236 for p in (story.pc_boxes[0] if getattr(story, "pc_boxes", None) else [])),
      f"Kiyo beaten: a Tyrogue joins ({[p.id for p in story.player_team]}; {w and w[-1:]})")

print("7) The legends, met where they wait (SoulSilver's levels since 12-13: Lugia 45, Ho-Oh 70; their wings and bell)")
for area, came, who, flags_, items_, day, flag in (
        ("UNION_CAVE", "JOHTO_ROUTE_33", "CHALLENGE LAPRAS", (), (), "fri", None),
        ("ILEX_FOREST", "AZALEA_TOWN", "CHALLENGE CELEBI", ("kurt_examined_gs_ball",), ("GS_BALL",), None, None),
        ("BELL_TOWER", "BELLCHIME_TRAIL", "CHALLENGE HO-OH", ("got_rainbow_wing",), ("RAINBOW_WING",), None, None),
        ("WHIRL_ISLANDS", "JOHTO_ROUTE_41", "CHALLENGE LUGIA", ("got_silver_wing", "got_tidal_bell"), ("SILVER_WING", "TIDAL_BELL"), None, None),
        ("MT_SILVER", "MT_SILVER_CITY", "SEEK MOLTRES", ("beat_johto_champion",), (), None, "mt_silver_moltres_defeated"),
        ("BELL_TOWER", "BELLCHIME_TRAIL", "Suicune", ("wise_trio_beaten",), ("CLEAR_BELL",), None, "bell_tower_suicune_defeated"),   # (Crystal's Clear Bell, 12-13)
        ("JOHTO_EMBEDDED_TOWER", "JOHTO_ROUTE_47", "Embedded Tower", (), ("HM_ROCK_CLIMB", "RED_ORB"), None, None),   # (SoulSilver's Groudon)
        ("JOHTO_EMBEDDED_TOWER", "JOHTO_ROUTE_47", "AWAKEN KYOGRE", ("beat_johto_champion", "JOHTO_EMBEDDED_TOWER_boss_defeated"), ("HM_ROCK_CLIMB", "BLUE_ORB"), None, "embedded_kyogre_defeated"),   # (the other version's, after the title)
        ("JOHTO_EMBEDDED_TOWER", "JOHTO_ROUTE_47", "CALL RAYQUAZA", ("beat_johto_champion", "JOHTO_EMBEDDED_TOWER_boss_defeated", "embedded_kyogre_defeated"), ("HM_ROCK_CLIMB",), None, "embedded_rayquaza_defeated")):
    johto(badges=8, flags=flags_, items=items_)
    if day:
        on_day(day)
    ace()
    if f"{area}_boss_defeated" not in flags_:
        story.story_flags.pop(f"{area}_boss_defeated", None)
    if flag:
        story.story_flags.pop(flag, None)
    r = route(area, came)
    f0 = set(k for k, v in story.story_flags.items() if v)
    w = meet(r, who, n=8000)
    caught = [k for k, v in story.story_flags.items() if v and k.startswith("caught_") and k not in f0]
    done = (won(flag) if flag else won(f"{area}_boss_defeated")) or bool(caught)
    check(w is not None and done, f"{area}: walk up to it ({who}) and battle it ({'beaten or caught ' + str(caught) if done else 'not won'}; {w and w[:1]})")
    _dt.date = _real_date

print("8) Elm's aide's Egg (a story step since 11-23): Violet's Center, after the Zephyr Badge")
story.story_flags.pop("got_togepi_egg", None)
johto(badges=1, flags=("elm_received_egg",))
story.story_flags["move_offer_johto"] = True   # (7)'s title: Mom's call has come - Feats no longer speak up first and put it off, 12-20)
team(158, level=12)
t = town("VIOLET_CITY", "JOHTO_ROUTE_31")
meet(t, "Elm's aide", picks=[True])
check(won("got_togepi_egg") and any(getattr(p, "is_egg", False) or p.id == 175 for p in story.player_team), f"the Egg joins your party ({[p.id for p in story.player_team]})")

print("9) The Name Rater (Goldenrod): pick a Pokemon you caught, type a name, it's renamed")
johto(badges=3)
story.story_flags.pop("beat_johto_champion", None)   # (after the title the town asks "where next?" first)
team(158, level=20)
t = town("GOLDENROD_CITY", "JOHTO_ROUTE_34")
said.clear()
_spot = None
for room in (t.town_map.get("rooms") or {}):
    t._go(room, ""); frames(2)
    _spot = next((sp for sp, o in t._people().items() if o.get("text") == "Name Rater"), None)
    if _spot:
        break
for dx, dy in ((0, 1), (0, -1), (1, 0), (-1, 0)):
    b = (_spot[0] + dx, _spot[1] + dy) if _spot else None
    if b and t._open(b) and b not in t.exits:
        t.player = t.anim_from = b; t.anim = 0; t.step(-dx, -dy)
        break
for _ in range(300):   # (his words, then the party list)
    st = g.current_state
    if type(st).__name__ == "PokemonPartyMenuState":
        break
    if getattr(st, "npc_active", False):
        st.handle_events([pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(640, 600))])
    st.update(); st.draw()
menu = g.current_state
check(type(menu).__name__ == "PokemonPartyMenuState", f"his words, then the party list ({type(menu).__name__})")
if type(menu).__name__ == "PokemonPartyMenuState":
    menu.on_select(0)
    for _ in range(300):   # (his words on the name it has now, then the box)
        box = g.current_state
        if type(box).__name__ == "NameRaterState":
            break
        if getattr(box, "npc_active", False):
            box.handle_events([pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(640, 600))])
        box.update(); box.draw()
    check(type(box).__name__ == "NameRaterState", f"a Pokemon picked: the name box ({type(box).__name__})")
    if type(box).__name__ == "NameRaterState":
        said.clear(); box.text = "Blaze"; box.confirm(); play()
        check(story.player_team[0].nickname == "Blaze", f"renamed: {story.player_team[0].nickname}")
        check(any("shall be called BLAZE" in l for l in said), f"in his own words, SoulSilver's ({[l for l in said if 'called' in l][:1]})")


print("10) Raikou and Entei roam Johto's walked routes (HGSS, 12-13): they move as you travel, turn up on their route, run")
print("    unless held, keep their HP, and show on the Town Map")
from src.world import roamers as _ro
from src.states.battle import WildBattleState as _WBS
import random as _rnd
johto(badges=8)
story.story_flags.pop("roamers", None); story.story_flags.pop("johto_beasts_fled", None)
check(_ro.loose(story) == {}, "before the Burned Tower: none out")
story.story_flags["johto_beasts_fled"] = True
_l = _ro.loose(story)
check(set(_l) == {243, 244} and all(e["area"] in _ro.NEXT for e in _l.values()), f"after it: Raikou and Entei out, each on a route ({ {k: e['area'] for k, e in _l.items()} })")
check(all(set(v) <= set(_ro.NEXT) and all(k in _ro.NEXT[n] for n in v) for k, v in _ro.NEXT.items()), "every route's neighbours are routes, both ways")
_e = _l[243]; _e["area"] = "JOHTO_ROUTE_36"
_ro.on_arrive(story, "VIOLET_CITY")
check(_e["area"] in _ro.NEXT["JOHTO_ROUTE_36"], f"you arrive somewhere: Raikou moves to a route next to its own ({_e['area']})")
_was = _e["area"]; _ro.on_arrive(story, "VIOLET_CITY")
check(_e["area"] == _was, "...once an arrival")
_l[243]["area"] = _l[244]["area"] = "JOHTO_ROUTE_36"
_l[243].update(hp=None, status=None); _l[244].update(hp=None, status=None)
story.story_flags["roamers"]["_last"] = "JOHTO_ROUTE_36"   # (already arrived: they stay put for the test)
_chance = _ro.CHANCE; _ro.CHANCE = 0.0   # (none while the route opens: the check's walk would fight them)
r36 = route("JOHTO_ROUTE_36", "VIOLET_CITY")
_ro.CHANCE = 1.0
for _e2 in _l.values():
    _e2.pop("_seen", None); _e2.pop("caught", None); _e2["area"] = "JOHTO_ROUTE_36"
_m1 = r36._make_wild(_rnd.Random(1)); _m2 = r36._make_wild(_rnd.Random(2)); _m3 = r36._make_wild(_rnd.Random(3))
_ro.CHANCE = _chance
_ids = [getattr(m, "id", None) for m in (_m1, _m2, _m3)]
check(getattr(_m1, "roamer", None) in (243, 244) and getattr(_m2, "roamer", None) in (243, 244) and getattr(_m3, "roamer", None) is None
      and _m1.level == 40, f"on Route 36 they turn up among the wild Pokemon, Lv 40, each once a visit ({_ids}, Lv {getattr(_m1, 'level', None)})")
_mon = _ro.make(g, 243, _l[243])
team(158, level=50)
b = _WBS(g, _mon, "JOHTO_ROUTE_36"); g.change_state(b); frames(2)
b.opponent_attack()
check(b.dialogue_box.callback == b.on_flee_complete and any("fled" in x for x in (b.dialogue_box.text_lines or [])),
      f"in battle it runs on its turn ({(b.dialogue_box.text_lines or [''])[:1]})")
b2 = _WBS(g, _ro.make(g, 243, _l[243]), "JOHTO_ROUTE_36"); g.change_state(b2); frames(2)
b2.vol(b2.opponent_pokemon)["no_escape"] = True
check(_ro.flees(b2) is None, "...not when held (Mean Look)")
b2.vol(b2.opponent_pokemon).pop("no_escape"); b2.opponent_pokemon.status = "sleep"
check(_ro.flees(b2) is None, "...nor asleep")
_mon.current_hp = 37; _mon.status = "paralysis"
_ro.after_battle(g, _mon)
_m4 = _ro.make(g, 243, _l[243])
check(_m4.current_hp == 37 and _m4.status == "paralysis" and _l[243]["area"] in _ro.NEXT, f"it keeps its HP and status for next time, and runs off ({_m4.current_hp}, {_m4.status}, {_l[243]['area']})")
_mon.current_hp = 0; _ro.after_battle(g, _mon)
check(243 not in _ro.loose(story), "knocked out: gone...")
story.story_flags.setdefault("hall_of_fame_records", []).append({"region": "JOHTO", "team": []})
_m5 = _ro.make(g, 243, _l[243])
check(243 in _ro.loose(story) and _m5.current_hp == _m5.get_max_hp(), f"...until your next Hall of Fame, back at full HP ({_l[243]}, owned {_ro._owned(story, 243)})")
story.story_flags["hall_of_fame_records"].pop()
from src.states.region_map import RegionMapState as _RMS
story.current_area_key = "VIOLET_CITY"
_mk = _ro.markers(story, "JOHTO")
rm = _RMS(g, g.current_state); g.change_state(rm); frames(2)
_vi = rm.views.index("JOHTO") if "JOHTO" in rm.views else -1
if _vi >= 0:
    rm.view_idx = _vi; rm._layout(); frames(2)
pygame.image.save(g.screen, "dev/checks/out/johto_roamers_map.png")
check(len(_mk) == 2 and all(isinstance(p, tuple) for _, p in _mk) and _vi >= 0, f"the Town Map marks both on their routes ({_mk}; dev/checks/out/johto_roamers_map.png)")
story.story_flags.pop("roamers", None); story.story_flags.pop("johto_beasts_fled", None)


print("10b) ...and in Kanto (Jordan 12-13, with the Kanto lane): once you're Johto's Champion, the same two roam Kanto's land routes")
johto(badges=8)
story.story_flags.pop("roamers", None); story.story_flags["johto_beasts_fled"] = True
_ch = story.champion_flag("JOHTO"); story.story_flags.pop(_ch, None)
_l = _ro.loose(story)
check(set(_ro.ROUTES["KANTO"]) == {f"KANTO_ROUTE_{n}" for n in list(range(1, 19)) + ["10_SOUTH", 21, 22, 23, 24, 25]},
      "Kanto's walked land routes, not the sea routes 19 and 20")
_ro.on_arrive(story, "KANTO_ROUTE_1")
check(all(e["area"].startswith("JOHTO_") for e in _l.values()) and _ro.here(story, "KANTO_ROUTE_1") == [] and _ro.markers(story, "KANTO") == [],
      "before the Johto title: going to Kanto, they stay in Johto")
story.story_flags[_ch] = True
_ro.on_arrive(story, "KANTO_ROUTE_2")
check(all(e["area"] in _ro.ROUTES["KANTO"] for e in _l.values()), f"Johto's Champion in Kanto: they come along to Kanto's routes ({[e['area'] for e in _l.values()]})")
_was = dict((k, e["area"]) for k, e in _l.items()); _ro.on_arrive(story, "KANTO_ROUTE_3")
check(all(_l[k]["area"] in _ro.NEXT[_was[k]] for k in _l), "then they hop to a neighbouring Kanto route as you travel, as in Johto")
_l[243]["area"] = "KANTO_ROUTE_3"; _l[244]["area"] = "KANTO_ROUTE_1"   # (12-21: it may have hopped to Route 3 itself)
check([p for p, _e in _ro.here(story, "KANTO_ROUTE_3")] == [243] and len(_ro.markers(story, "KANTO")) == 2 and _ro.markers(story, "JOHTO") == [],
      "on its Kanto route it can turn up; Kanto's Town Map shows them (Johto's doesn't)")
story.story_flags["roamers"]["_last"] = None
_ro.on_arrive(story, "VIOLET_CITY")
check(all(e["area"] in _ro.ROUTES["JOHTO"] for e in _l.values()), "back in Johto, they roam Johto again")
story.story_flags["roamers"]["243"]["caught"] = True
story.story_flags["roamers"]["_last"] = None; _ro.on_arrive(story, "KANTO_ROUTE_1")
check(set(_ro.loose(story)) == {244}, "a caught one is gone, in Kanto too")
story.story_flags.pop("roamers", None); story.story_flags.pop(_ch, None)

print("11) Dragon's Den after the title (HGSS): Silver training, then Lance and Clair - you and Silver against them, a double")
from src.states.battle_double import DoubleBattleState as _DBS
johto(badges=8)
story.story_flags["beat_johto_champion"] = True
for _f in ("johto_den_double_done", "johto_den_double_seen"):
    story.story_flags.pop(_f, None)
story.story_flags["starter_johto"] = 155; story.story_flags["johto_starter"] = 155
team(157, level=70)
den = route("DRAGONS_DEN", "BLACKTHORN_CITY", floor=1)
den.run.floor.movers = [m for m in den.run.floor.movers if m.kind != "wild"]   # (Checks 12-14: a wild one that comes for you
#  could jump in beside you before the scene - a wild battle, no Lance and Clair; 1 run seen, as Ilex below)
den.run.player = (24, 37); frames(2)
den.step(0, 1) if hasattr(den, "step") else None
_b = None
for _ in range(4000):
    st = g.current_state
    if isinstance(st, _DBS) or isinstance(getattr(st, "next_state", None), _DBS):
        _b = st if isinstance(st, _DBS) else st.next_state
        break
    if getattr(st, "npc_active", False) or (getattr(st, "dialogue_box", None) is not None and getattr(st.dialogue_box, "visible", False)):
        _note(st)
        if getattr(st, "npc_active", False):
            st.handle_events([pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(640, 600))])
        else:
            st.dialogue_box.advance()
    st.update(); st.draw()
_said = " ".join(said)
check("double battle" in _said and "Clair" in _said, f"the scene plays: Silver, then Lance and Clair ({len(said)} lines)")
check(_b is not None and [p.id for p in _b.foe_teams[0]] == [130, 6, 149] and [p.id for p in _b.foe_teams[1]] == [148, 230, 149]
      and [p.id for p in _b.partner_team] == [160, 169, 94] and _b.victory_flag == "johto_den_double_done",
      f"you and Silver (Feraligatr, Crobat, Gengar: you chose Cyndaquil) against Lance (Gyarados, Charizard, Dragonite) and Clair (Kingdra...) "
      f"({[p.id for p in _b.partner_team] if _b else None}, {[[p.id for p in t] for t in _b.foe_teams] if _b else None})")
check(_b is not None and [p.level for p in _b.foe_teams[0]] == [68, 68, 75] and "DRACO-METEOR" in [str(m).upper() for m in getattr(_b.foe_teams[0][2], "preset_moves", [])],
      f"SoulSilver's levels and moves ({[p.level for p in _b.foe_teams[0]] if _b else None}, {getattr(_b.foe_teams[0][2], "preset_moves", None) if _b else None})")
_tm = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
_rv = [p for p in _tm["DRAGONS_DEN"]["floors"][1]["people"] if isinstance(p, dict) and p.get("text") == "{rival_name}"][0]
check(_rv["condition"][0] == "johto_den_double_done", "afterwards Silver trains there on Tuesdays and Thursdays (not before)")
for _f in ("johto_den_double_done", "johto_den_double_seen", "beat_johto_champion"):
    story.story_flags.pop(_f, None)


print("12) quick fixes (12-13): Violet's Shard trader, Rock Smash items, Ilex's Farfetch'd chase")
johto(badges=2)
vio = place("VIOLET_CITY", "JOHTO_ROUTE_31")
_st = [h for h, o in vio.people.items() if isinstance(o, dict) and o.get("text") == "Shard trader"]
check(_st == [(52, 48)], f"the Shard trader stands where SoulSilver has him (52, 48) ({_st})")
for _k in ("RED_SHARD", "BLUE_SHARD", "YELLOW_SHARD", "GREEN_SHARD", "CHERI_BERRY", "PECHA_BERRY", "LEPPA_BERRY", "RAWST_BERRY", "LUM_BERRY", "AGUAV_BERRY"):
    story.inventory.pop(_k, None)
story.inventory["GREEN_SHARD"] = 1
said.clear(); vio._talk(_st[0]); play()
check(story.inventory.get("GREEN_SHARD", 0) == 0 and all(story.inventory.get(b, 0) == 1 for b in ("RAWST_BERRY", "LUM_BERRY", "AGUAV_BERRY")),
      f"a Green Shard for Berry set D: Rawst, Lum, Aguav ({[l for l in said if 'traded' in l]})")
story.inventory["RED_SHARD"] = 1; story.inventory["BLUE_SHARD"] = 1
said.clear(); vio._talk(_st[0]); play(picks=["BLUE_SHARD"])
check(story.inventory.get("BLUE_SHARD", 0) == 0 and story.inventory.get("RED_SHARD") == 1 and story.inventory.get("WIKI_BERRY", 0) >= 1,
      "two kinds of Shard: you pick which (Blue: Oran, Chesto, Wiki)")
from src.states.overworld.dungeon import DungeonState as _DS
import random as _r
check(set(i for i, _w in _DS.SMASH_ITEMS["DARK_CAVE"]) >= {"RED_SHARD", "BLUE_SHARD", "YELLOW_SHARD", "GREEN_SHARD", "MAX_ETHER", "REVIVE", "STAR_PIECE"},
      "Dark Cave's rocks hide SoulSilver's items, the four Shards among them")
dc = route("DARK_CAVE", "JOHTO_ROUTE_31")
_got = []
for _i in range(40):
    _got += dc._smash_item(_r.Random(_i))
check(any("SHARD" in l for l in _got), f"smashing rocks turns up Shards ({len(_got)} of 40 rocks held something)")

story.story_flags["slowpoke_well_cleared"] = True
for _f in ("ilex_farfetchd_1", "ilex_farfetchd_2", "ilex_chase_hint", "ilex_twig_hint"):
    story.story_flags.pop(_f, None)
il = route("ILEX_FOREST", "AZALEA_TOWN")
il.run.floor.movers = [m for m in il.run.floor.movers if m.kind != "wild"]   # (Checks 12-14: a wandering Pokemon on its dash
#  path kept it put - 4 runs in 30; the chase itself is what is checked)
_ff = [m for m in il.run.floor.movers if isinstance(m.payload, dict) and m.payload.get("chase") and m.payload.get("text") == "Farfetch'd"][0]
_mo = il._motion(_ff)
check((_ff.x, _ff.y) == (25, 62) and tuple(_mo.facing) == (0, -1), "the first Farfetch'd waits at (25, 62), looking north")
il.run.player = (25, 61); il.facing = (0, 1)   # (in front of it, face to face)
said.clear(); il._use_figure(_ff); play(); frames(200)
check((_ff.x, _ff.y) != (25, 62) and not story.story_flags.get("ilex_farfetchd_1") and any("from behind" in l for l in said),
      f"walk up in front of it and it runs off to another corner ({(_ff.x, _ff.y)}): 'catch it from behind'")
_at = (_ff.x, _ff.y)
_tw = [t for t in _ff.payload["chase"]["twigs"]]
_tx, _ty = min(((x, y) for x, y, w, h in _tw), key=lambda t: abs(t[0] - _at[0]) + abs(t[1] - _at[1]))
il.run.player = (_tx, _ty); said.clear(); il._chase_step(); play()
_face = tuple(_il_mo.facing) if (_il_mo := il._motion(_ff)) else None
check(_face == tuple(il._motion(_ff).facing) and any("twig" in l.lower() for l in said + [str(getattr(il, "flash_text", ""))]),
      f"a twig snaps: it turns to the noise ({_face})")
_bx, _by = _at[0] - _face[0], _at[1] - _face[1]   # (the tile behind it)
il.run.player = (_bx, _by); il.facing = _face
said.clear(); il._use_figure(_ff); play()
check(story.story_flags.get("ilex_farfetchd_1") and any("crept up" in l for l in said), "come up behind it and you catch it")


print("13) more quick fixes (12-13): Mr. Pokemon's Orbs, the Embedded Tower, the Clear Bell, music, legend levels, the gate traveller")
P = g.loader.area_data["STORY_PROGRESSION"]
johto(badges=8)
for _f in ("got_johto_orbs", "defeated_red"):
    story.story_flags.pop(_f, None)
for _k in ("RED_ORB", "BLUE_ORB", "CLEAR_BELL"):
    story.inventory.pop(_k, None)
_orb = next(o for o in P["MR_POKEMONS_HOUSE"]["explore_options"] if o.get("text") == "Mr. Pokemon's Orbs")
check(_orb["condition"] == "defeated_red" and _orb["event"]["gift_item"] == {"RED_ORB": 1, "BLUE_ORB": 1},
      "Mr. Pokemon gives the Red and Blue Orbs once you've beaten Red (SoulSilver: after Oak's Kanto Pokemon, which comes then)")
_tm = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
check(["Talk to Mr. Pokemon", "Mr. Pokemon's Orbs"] in _tm["MR_POKEMONS_HOUSE"]["people"], "...when you talk to him")
_et = {o.get("text"): o for o in P["JOHTO_EMBEDDED_TOWER"]["route_menu"]}
check("has_item:RED_ORB" in _et["Embedded Tower"]["condition"] and "has_item:BLUE_ORB" in _et["AWAKEN KYOGRE"]["condition"],
      "the Embedded Tower: Groudon comes for the Red Orb, Kyogre for the Blue")
from src.pokemon import items as _items
check("CLEAR_BELL" in _items.STORY_TEXT and "CLEAR_BELL" in g.loader.area_data["GAME_CONFIG"]["KEY_ITEMS"], "the Clear Bell is a key item")
_sb = {o.get("text"): o for o in P["BELL_TOWER"]["route_menu"]}
check(_sb["Suicune"]["boss"]["level"] == 40 and "has_item:CLEAR_BELL" in _sb["Suicune"]["condition"]
      and not any(o.get("text") == "ENCOUNTER SUICUNE" for o in P["BURNED_TOWER"]["route_menu"]),
      "Suicune waits on the Bell Tower's first floor for the Clear Bell (Lv 40, Crystal), not in the Burned Tower")
check(P["BELL_TOWER"]["area_boss"]["level"] == 70 and P["WHIRL_ISLANDS"]["area_boss"]["level"] == 45,
      "SoulSilver's levels: Lugia (its own legend) Lv 45, Ho-Oh Lv 70")
_mu = json.load(open("assets/audio/music/johto/music.json", encoding="utf-8"))
check(_mu["kinds"].get("rival") == "vs_rival" and _mu["legends"].get("245") == "vs_suicune" and _mu["legends"].get("249") == "vs_lugia"
      and _mu["trainer_classes"].get("ELITE_FOUR") == "vs_gymreader" and _mu["eyes"].get("KIMONO_GIRL") == "eye_maiko"
      and all(os.path.isfile(f"assets/audio/music/johto/{t}.ogg") for t in ("vs_rival", "vs_suicune", "vs_entei", "vs_raikou", "vs_houou", "vs_lugia", "eye_maiko")),
      "SoulSilver's own battle music: the rival's, the legends', the Elite Four's, the Kimono Girls' meeting")

class _B:
    trainer_class, trainer_name, victory_flag = "RIVAL", "{rival_name}", ""
_mz = g.music if hasattr(g, "music") else None
if _mz is not None:
    story.current_area_key = "JOHTO_ROUTE_29"
    check(_mz._region_own(_B(), "trainers") == "johto/vs_rival", f"a rival battle in Johto plays it ({_mz._region_own(_B(), 'trainers')})")
_tr = _tm["CLIFF_EDGE_GATE"]["floors"][0]["people"][0]["any"]
check([o["text"] for o in _tr] == ["Traveller"] * 3, "the Cliff Edge Gate traveller, where SoulSilver has her, with her own lines")


print("14) Mom's savings and the Lucky Channel (12-13, like HGSS): Mom keeps a quarter of each prize and shops with it;")
print("    Felicity's daily lottery matches your Pokemon's ID numbers")
from src.world import mom_savings as _ms, lottery as _lo, phone as _ph, radio as _rad
import random as _r
johto(badges=2, flags=("received_starter_johto",), items=("POKEGEAR",))
ace()
for _k in [k for k in story.story_flags if k.startswith("mom_")]:
    story.story_flags.pop(_k)
nb = town("NEW_BARK_TOWN", "JOHTO_ROUTE_29")
said.clear(); nb.visit_mom(); play(picks=["yes"])
check(story.story_flags.get("mom_asked") and story.story_flags.get("mom_saving") and any("save some of your prize money" in l for l in said),
      f"at home, Mom offers to save some of your prize money: yes ({said[-1:]})")
story.money = 20000
_sent = _ms.on_prize(g, 4000)
check(_sent == 1000 and story.money == 19000, f"a $4,000 prize: a quarter, $1,000, goes to Mom ({_sent}, ${story.money})")
check(story.story_flags.get("mom_parcels") == [["SUPER_POTION", 1]] and _ms.savings(story) == 400,
      f"past $900 saved she buys a Super Potion for $600 ({story.story_flags.get('mom_parcels')}, ${_ms.savings(story)})")
_call = _ph.ring(g, "NEW_BARK_TOWN")
check(any("It's Mom" in l for l in _call) and any("Super Potion" in l for l in _call), f"...and rings to say so ({_call[1:2]})")
story.story_flags["mom_bought"] = list(range(len(_ms.ONCE)))
story.story_flags["mom_savings"] = 2950; story.story_flags["mom_berry_mark"] = 3000
_ms.on_prize(g, 400)
_pa = story.story_flags["mom_parcels"]
check(len(_pa) == 2 and _pa[1][0] in _ms.BERRIES and _pa[1][1] == 5 and _ms.savings(story) == 2950 and story.story_flags["mom_berry_mark"] == 6000,
      f"crossing $3,000: five of one damage-halving Berry for $100 ({_pa[1:]}, ${_ms.savings(story)})")
story.story_flags["mom_savings"] = 0; story.story_flags["mom_berry_mark"] = 3000; story.story_flags["mom_parcels"] = [["REPEL", 1]] * 5
story.story_flags["mom_calls"] = []
_ms.on_prize(g, 16000)
check(len(story.story_flags["mom_parcels"]) == 5 and _ms.savings(story) == 4000, "five parcels waiting: she buys nothing more")
story.story_flags["mom_parcels"] = [["SUPER_POTION", 1], ["OCCA_BERRY", 5]]
story.inventory.pop("OCCA_BERRY", None); _sp0 = story.inventory.get("SUPER_POTION", 0)
cg = town("CHERRYGROVE_CITY", "JOHTO_ROUTE_29")
said.clear(); cg._open_shop(); play()
check(story.inventory.get("OCCA_BERRY") == 5 and story.inventory.get("SUPER_POTION", 0) == _sp0 + 1 and not story.story_flags["mom_parcels"]
      and any("Deliveryman" in l for l in said), f"the deliveryman at Cherrygrove's Mart hands the parcels over ({said[:1]})")
g.change_state(nb); nb = town("NEW_BARK_TOWN", "JOHTO_ROUTE_29")
story.money = 5000; story.story_flags["mom_savings"] = 4000
said.clear(); nb.visit_mom(); play(picks=["save", 1000])
check(story.money == 4000 and _ms.savings(story) == 5000, f"Mom's menu: save $1,000 (${story.money}, saved ${_ms.savings(story)})")
said.clear(); nb.visit_mom(); play(picks=["take", 5000])
check(story.money == 9000 and _ms.savings(story) == 0, f"...take it all out (${story.money})")
said.clear(); nb.visit_mom(); play(picks=["toggle"])
check(not story.story_flags.get("mom_saving") and not _ms.saving(g, 1000), "...and stop saving prizes")
story.story_flags["mom_saving"] = True
# (a real battle: the prize screen says so and the share moves)
_r30 = g.loader.area_data["STORY_PROGRESSION"]["JOHTO_ROUTE_30"]
_tn = next(t.get("name") for t in _r30.get("trainer_pool", []) if isinstance(t, dict) and t.get("name"))
story.defeated_trainers.pop("JOHTO_ROUTE_30", None)
story.money = 0; story.story_flags["mom_savings"] = 0
r30 = route("JOHTO_ROUTE_30", "CHERRYGROVE_CITY")
w = fight_trainer(r30, _tn)
check(_ms.savings(story) > 0 and any("sent to Mom" in l for l in (w or [])), f"beat {_tn}: 'Some of it was sent to Mom!' (${_ms.savings(story)} saved, ${story.money} kept)")

check(_lo.digits_matched(12345, 99345) == 3 and _lo.digits_matched(12345, 12345) == 5 and _lo.digits_matched(12345, 12340) == 0,
      "the lottery matches from the last digit up")
on_day("wed")
_num = _lo.today_number()
check(_num == _lo.today_number() and 0 <= _num <= 99999, f"one number a day ({_num:05d})")
check(("lucky", "LUCKY CHANNEL") in _rad.channels(g) and any(f"{_num:05d}" in l for l in _rad.tune(g, "lucky")), "the radio's Lucky Channel reads it out")
story.story_flags.pop("radio_takeover_started", None); story.story_flags["radio_tower_cleared"] = True
story.story_flags.pop("loto_day", None)
story.trainer_id = _num
for _k in ("MASTER_BALL", "PP_UP"):
    story.inventory.pop(_k, None)
rt = route("RADIO_TOWER", "GOLDENROD_CITY")
_fe = [m for m in rt.run.floor.movers if m.kind == "figure" and isinstance(m.payload, dict) and m.payload.get("text") == "Felicity"]
check(len(_fe) == 1 and (_fe[0].x, _fe[0].y) == (8, 9), f"Felicity at the 1F desk, where SoulSilver has her ({[(m.x, m.y) for m in _fe]})")
rt.run.floor.movers = [m for m in rt.run.floor.movers if m.kind != "wild"]
rt.run.player = (8, 7); rt.anim = 0
said.clear(); rt.step(0, 1); play(picks=[True])
check(story.inventory.get("MASTER_BALL") == 1 and any("jackpot" in l.lower() for l in said),
      f"talk across the desk: all five digits of your ID match - the Master Ball ({[l for l in said if 'Ticket' in l][:1]})")
said.clear(); rt.run.player = (8, 7); rt.step(0, 1); play(picks=[True])
check(story.inventory.get("MASTER_BALL") == 1 and any("already drawn" in l for l in said), "once a day")
story.story_flags.pop("loto_day", None)
story.trainer_id = ((_num // 100 + 1) % 1000) * 100 + _num % 100   # (the last two digits only)
_d0 = _lo.digits_matched(story.trainer_id, _num)
said.clear(); rt.run.player = (8, 7); rt.step(0, 1); play(picks=[True])
check(_d0 == 2 and story.inventory.get("PP_UP", 0) == 1 and any("third prize" in l for l in said),
      f"the last two digits: the third prize, a PP Up ({[l for l in said if 'received' in l]})")
_tr = mk(25); _tr.traded = True; _tr.nickname = "SPARKY"
check(_lo.id_no(story, _tr) != story.trainer_id % 100000 and _lo.id_no(story, _tr) == _lo.id_no(story, _tr),
      "a traded Pokemon brings its own ID No.: more numbers to match")
_dt.date = _real_date


print("15) the Berry Pots (12-13, HGSS): Floria's gift after Sudowoodo, Mulch at the Flower Shop, four pots on the shared Berry engine")
from src.world import berries as _be, berry_pots as _bp
johto(badges=3, flags=("defeated_sudowoodo",), items=("SQUIRT_BOTTLE",))
for _k in ("BERRY_POTS", "ORAN_BERRY", "PECHA_BERRY") + tuple(_be.MULCHES):
    story.inventory.pop(_k, None)
story.story_flags.pop("got_floria_berries", None)
story.story_flags["berry_patches"] = {}
r36 = route("JOHTO_ROUTE_36", "VIOLET_CITY")
w = meet(r36, "Floria")
check(story.inventory.get("BERRY_POTS") == 1 and story.inventory.get("ORAN_BERRY") == 3 and story.inventory.get("PECHA_BERRY") == 3,
      f"Floria, after the odd tree: the Berry Pots, 3 Oran and 3 Pecha Berries (SoulSilver's script) ({(w or [''])[:1]})")
from src.states.systems.bag import BagState as _Bag
check("BERRY_POTS" in _Bag.USABLE_KEYS and "BERRY_POTS" in g.loader.area_data["GAME_CONFIG"]["KEY_ITEMS"], "a key item you use from the Bag")
gr = town("GOLDENROD_CITY", "JOHTO_ROUTE_34")
gr.visit_flower_shop(); play(until=lambda: type(g.current_state).__name__ == "PokeMartState", n=400)
_mt = g.current_state
check(type(_mt).__name__ == "PokeMartState" and set(getattr(_mt, "stock", None) or getattr(_mt, "items", None) or []) >= set(_be.MULCHES),
      f"the Flower Shop sells Mulch once you have the Pots ({type(_mt).__name__})")
g.change_state(gr); frames(2)
_T = [1_000_000.0]
_be.clock = lambda: _T[0]
story.inventory["GROWTH_MULCH"] = 1
_bp.open_pots(g, gr); play(picks=[0, "GROWTH_MULCH"], until=lambda: type(g.current_state).__name__ == "PlantBerryState", n=200)
_pb = g.current_state
check(type(_pb).__name__ == "PlantBerryState", f"pick an empty pot: Mulch first, then which Berry ({type(_pb).__name__})")
if type(_pb).__name__ == "PlantBerryState":
    _pb.chose("ORAN_BERRY"); play()
_rec = story.story_flags["berry_patches"].get("BERRY_POTS:0,0") or {}
check(_rec.get("berry") == "ORAN_BERRY" and _rec.get("mulch") == "GROWTH_MULCH" and not story.inventory.get("GROWTH_MULCH")
      and story.inventory.get("ORAN_BERRY") == 2, "planted in pot 1 with Growth Mulch")
check(_be._stage_hours(_rec) == 3.0, f"Growth Mulch: an Oran grows in 75% of its time ({_be._stage_hours(_rec)} h a stage, not 4)")
_bp.open_pots(g, gr); play(picks=[0])
_box = [l for e in g.ui_manager.elements for l in (getattr(e, "text_lines", None) or getattr(e, "lines", None) or []) if isinstance(l, str)]
check(0 in (story.story_flags["berry_patches"]["BERRY_POTS:0,0"].get("water") or []) and any("Squirt Bottle" in l for l in _box),
      f"water it with the Squirt Bottle ({[l for l in _box if 'Squirt' in l][:1]})")
check("1. ORAN: PLANTED, DAMP" == _be.pot_label(story, 0), f"the pots' list says how each is doing ({_be.pot_label(story, 0)})")
for _st in (1, 2, 3):
    _T[0] = 1_000_000.0 + _st * 3 * 3600 + 60
    _bp.open_pots(g, gr); play(picks=[0])
_T[0] = 1_000_000.0 + 12 * 3600 + 60
_o0 = story.inventory.get("ORAN_BERRY", 0)
said.clear(); _bp.open_pots(g, gr); play(picks=[0])
check(story.inventory.get("ORAN_BERRY", 0) - _o0 == 5 and _be.pot_label(story, 0) == "1. EMPTY",
      f"watered every stage: the most Berries, 5 Orans, and the pot's empty again ({said[1:2]})")
story.story_flags["berry_patches"]["BERRY_POTS:1,0"] = {"berry": "PECHA_BERRY", "t": 0.0, "water": [], "regrows": 0}
_be.settle(story, 1, now=3 * 3600 * 4 * 2 + 10)
_r1 = story.story_flags["berry_patches"]["BERRY_POTS:1,0"]
check(_r1.get("regrows") == 1 and _r1.get("berry") == "PECHA_BERRY", "left ripe as long again as it took to grow: the Berries drop and it regrows")
_be.settle(story, 1, now=3 * 3600 * 4 * 2 * 20)
check(_be.stage(story.story_flags["berry_patches"]["BERRY_POTS:1,0"]) is None, "after 9 regrowths the plant is spent (Gen IV)")
story.story_flags["berry_patches"]["BERRY_POTS:2,0"] = {"berry": "PECHA_BERRY", "t": 0.0, "water": [], "regrows": 0, "mulch": "STABLE_MULCH"}
_be.settle(story, 2, now=3 * 3600 * 4 * 2 + 10)
check(story.story_flags["berry_patches"]["BERRY_POTS:2,0"].get("regrows") == 0, "Stable Mulch: ripe Berries hang on half as long again")
story.story_flags["berry_patches"]["BERRY_POTS:3,0"] = {"berry": "PECHA_BERRY", "t": 0.0, "water": [], "regrows": 9, "mulch": "GOOEY_MULCH"}
_be.settle(story, 3, now=3 * 3600 * 4 * 2 + 10)
check(story.story_flags["berry_patches"]["BERRY_POTS:3,0"].get("regrows") == 10, "Gooey Mulch: it regrows half as many times again (13)")
_dm = {"berry": "ORAN_BERRY", "t": 0.0, "water": [0, 2], "mulch": "DAMP_MULCH"}
check(_be.harvest_size(_dm) == _be.GROWTH["ORAN_BERRY"][3] and _be._stage_hours(_dm) == 6.0, "Damp Mulch: slower, but one watering lasts two stages")
import time as _time
_be.clock = _time.time


print("16) Celebi's time trip (12-13, HGSS): Celebi leading at Ilex's shrine, Route 22 three years ago, Giovanni behind Tohjo Falls")
from src.world import celebi_trip as _ct
johto(badges=8, flags=("beat_johto_champion",))
for _f in ("celebi_trip_started", "celebi_trip_done", "celebi_trip_home", "celebi_past_r22", "celebi_past_tohjo", "celebi_r22_seen", "celebi_tohjo_seen"):
    story.story_flags.pop(_f, None)
tj = route("TOHJO_FALLS", "KANTO_ROUTE_27", floor=1)
check(not [m for m in tj.run.floor.movers if isinstance(m.payload, dict) and m.payload.get("text") == "Giovanni"],
      "today the hidden room behind Tohjo Falls is empty: Giovanni is only there three years ago")
_cel = mk(251); _cel.level = 100; _cel.moves = ["ICE-BEAM", "PSYCHIC"]; _cel.heal_full()
story.player_team = [_cel]
il = route("ILEX_FOREST", "AZALEA_TOWN")
il.run.floor.movers = [m for m in il.run.floor.movers if m.kind != "wild"]   # (Checks 12-14: a wandering Pokemon on (16, 58)
#  blocked the step up to the shrine - 1 run in 30)
il.run.player = (16, 59); frames(2)
for _k in range(2):
    il.step(0, -1); frames(20)
said.clear()
play(until=lambda: story.current_area_key == _ct.PAST and g.current_state.__class__.__name__ == "DungeonState", n=6000)
check(story.current_area_key == _ct.PAST and story.story_flags.get(_ct.R22) and any("legend of this shrine" in x for x in said),
      f"with Celebi leading, stepping up to the shrine brings Lyra, and Celebi takes you both back in time ({story.current_area_key}; {said[:1]})")
said.clear()
_bt = []
play(until=lambda: bool(_bt.append(g.current_state) or type(g.current_state).__name__ == "TrainerIntroState"), n=6000)
_j = " ".join(said)
check("you were the best in the world" in _j and "What are you staring at" in _j and "Time Travel" in _j,
      f"Route 22, three years ago: the young Silver argues with Giovanni, both leave, and Celebi jumps again ({len(said)} lines)")
_in = g.current_state
_b = getattr(_in, "next_state", None)
check(story.current_area_key == "TOHJO_FALLS" and "radio" in _j.lower() and _b is not None
      and [p.id for p in _b.opponent_team] == [34, 115, 430, 31] and (_b.facility or {}).get("world") == "celebi_trip"
      and "SHADOW-BALL" in [str(m).upper() for m in getattr(_b.opponent_team[2], "preset_moves", [])],
      f"behind Tohjo Falls the radio calls Giovanni back; you battle him: SoulSilver's Nidoking, Kangaskhan, Honchkrow, Nidoqueen "
      f"({story.current_area_key}; {[p.id for p in _b.opponent_team] if _b else None})")
said.clear()
play(until=lambda: story.story_flags.get("celebi_trip_home"), n=8000)
play()
_j = " ".join(said)
check(story.story_flags.get(_ct.DONE) and story.current_area_key == "ILEX_FOREST" and not story.story_flags.get(_ct.TOHJO)
      and "Where has Giovanni gone" in _j and "Marill" in _j,
      f"beaten, Giovanni vanishes; Celebi takes you home to the shrine, where Lyra's Marill waited ({story.current_area_key}; {len(said)} lines; "
      f"done {story.story_flags.get(_ct.DONE)}, past {story.story_flags.get(_ct.TOHJO)}, radio {'Where has Giovanni gone' in _j}, Marill {'Marill' in _j}; {said[-3:]})")
story.story_flags[_ct.TOHJO] = True; story.story_flags["celebi_trip_started"] = True
_go = _ct.after_battle(g, {"world": "celebi_trip"}, False)
check(callable(_go) and not story.story_flags.get("celebi_trip_started") and not story.story_flags.get(_ct.TOHJO),
      "lose to Giovanni and Celebi takes you home anyway; the trip can be made again (as SoulSilver)")
story.story_flags[_ct.DONE] = True


print("17) the Frontier (12-13, HGSS): the Judge in the Battle Tower lobby; Frontier Access's second clerk sells Net and Dusk Balls")
johto(badges=16, flags=("beat_johto_champion",))
_jl = team(149)[0]
_jl.ivs = {"HP": 31, "ATTACK": 31, "DEFENSE": 31, "SPATK": 31, "SPDEF": 31, "SPEED": 31}
bf = route("JOHTO_BATTLE_FRONTIER", "FRONTIER_ACCESS")
w = meet(bf, "Judge")
_j = " ".join(said)
check("call me the Judge" in _j and "outstanding" in _j and "can't be beat" in _j,
      f"the Judge stands in the Battle Tower lobby (SoulSilver's spot) and rates your lead's potential from its IVs ({said[-2:]})")
fa = route("FRONTIER_ACCESS", "JOHTO_ROUTE_40")
for _i in range(fa.run.n_floors):   # (the Mart is a room of the place: its clerks stand behind the counter, you talk across it)
    if any(isinstance(m.payload, dict) and m.payload.get("text") == "Ball clerk" for m in fa.run.made(_i).movers):
        fa.run.enter_floor(_i); frames(2); break
_ck = next(m for m in fa.run.floor.movers if isinstance(m.payload, dict) and m.payload.get("text") == "Ball clerk")
fa.run.player = (_ck.x + 2, _ck.y); fa.anim = 0; said.clear(); fa.step(-1, 0)
play(until=lambda: type(g.current_state).__name__ == "PokeMartState", n=400)
_mt = g.current_state
check(type(_mt).__name__ == "PokeMartState" and list(getattr(_mt, "stock", None) or getattr(_mt, "items", None) or []) == ["NET_BALL", "DUSK_BALL"],
      f"Frontier Access's Mart: the second clerk sells Net and Dusk Balls, as SoulSilver ({type(_mt).__name__})")
g.change_state(fa); frames(2)


print("18) every Johto Mart's second clerk and its shoppers (12-13, HGSS): each town's special Balls")
johto(badges=8, flags=("defeated_rival_cherrygrove", "defeated_rival_azalea"))   # (Silver waits at their entrances otherwise)
story.story_flags.pop("beat_johto_champion", None)
_want = {"CHERRYGROVE_CITY": ["HEAL_BALL"], "VIOLET_CITY": ["HEAL_BALL", "NET_BALL"], "AZALEA_TOWN": ["HEAL_BALL", "NET_BALL"],
         "ECRUTEAK_CITY": ["HEAL_BALL", "NET_BALL"], "OLIVINE_CITY": ["HEAL_BALL", "NET_BALL"], "BLACKTHORN_CITY": ["NET_BALL", "DUSK_BALL"]}
_got = {}
for _tk, _stock in _want.items():
    _t = town(_tk, None, room="mart")
    play(n=300)   # (a Feat or a call on arrival: tapped through first)
    _ppl = {o.get("text"): s for s, o in _t._people().items()}
    _sp = _ppl.get("Ball clerk")
    if _sp is None:
        _got[_tk] = ("no clerk", sorted(_ppl)); continue
    _t.player = _t.anim_from = (_sp[0] + 2, _sp[1]); _t.anim = 0; _t.walk_goal = None
    said.clear(); _t.step(-1, 0)
    play(until=lambda: type(g.current_state).__name__ == "PokeMartState", n=400)
    _m = g.current_state
    _got[_tk] = (list(getattr(_m, "stock", None) or getattr(_m, "items", None) or []), len(_ppl))
    if _tk == "VIOLET_CITY":
        g.change_state(_t); frames(10); pygame.image.save(g.screen, "dev/checks/out/johto_violet_mart.png")
check(all(_got[k][0] == v and _got[k][1] == 4 for k, v in _want.items()),
      f"talk across each Mart's counter: SoulSilver's second clerk sells the town's special Balls; two shoppers stand there too ({_got})")


print("19) Sabrina on Olivine's dock, by the S.S. Aqua (12-13, HGSS): with Kanto's title and a phone, she gives her number")
from src.world import leader_phone as _lp
johto(badges=8)
_kb0 = list(story.badges.get("KANTO", []))
story.badges["KANTO"] = ["BOULDER", "CASCADE", "THUNDER", "RAINBOW", "SOUL", "MARSH", "VOLCANO", "EARTH"]
story.inventory["POKEGEAR"] = 1
story.story_flags.pop("kanto_phone_SABRINA", None)
_ol = town("OLIVINE_CITY", None, room="harbor_2")
check("Sabrina" not in [o.get("text") for o in _ol._people().values()], "before Kanto's title she isn't there")
story.story_flags[story.champion_flag("KANTO")] = True
_ol = town("OLIVINE_CITY", None, room="harbor_2")
_sb = [s for s, o in _ol._people().items() if o.get("text") == "Sabrina"]
w = meet(_ol, "Sabrina")
check(_sb == [(13, 26)] and story.story_flags.get("kanto_phone_SABRINA") and any("Sunday" in str(l) for l in said),
      f"after it, Sabrina waits on the dock where SoulSilver has her ({_sb}) and gives her number: Sundays around noon ({said[-2:]})")
_ol = town("OLIVINE_CITY", None, room="harbor_2")
check("Sabrina" not in [o.get("text") for o in _ol._people().values()], "...once she's in your phone, she's gone from the dock")
story.story_flags.pop(story.champion_flag("KANTO"), None); story.story_flags.pop("kanto_phone_SABRINA", None)
story.badges["KANTO"] = _kb0


print("20) Johto's Ribbons (12-14, HGSS): the Week siblings' day Ribbons once you've met all seven, Blackthorn's Effort Ribbon, Red's Legend Ribbon")
from src.world import johto_ribbons as _jr
from src.pokemon.contest import ribbon_label as _rl
johto(badges=8)
team(25, 158, level=50)
for _f in _jr.SIBLING_FLAGS:
    story.story_flags.pop(_f, None)
for _r in ("ALERT", "SHOCK"):
    story.story_flags.pop(f"johto_ribbon_day_{_r}", None)
on_day("mon")
st = place("JOHTO_ROUTE_40", "OLIVINE_CITY")
meet(st, "Monica", picks=[True])
meet(place("JOHTO_ROUTE_40", "OLIVINE_CITY"), "Monica", picks=[True])
_lead = story.player_team[0]
check(story.story_flags.get("got_sharp_beak_johto_route_40") and not _lead.ribbons, f"before meeting all seven: Monica's gift, no Ribbon yet ({_lead.ribbons})")
for _f in _jr.SIBLING_FLAGS:
    story.story_flags[_f] = True
said.clear()
meet(place("JOHTO_ROUTE_40", "OLIVINE_CITY"), "Monica", picks=[True])
check(_lead.ribbons == ["ALERT"] and any("put on the Alert Ribbon" in str(l) for l in said), f"all seven met: Monday's Monica puts the Alert Ribbon on the lead ({_lead.ribbons}, {said[-1:]})")
story.player_team[0], story.player_team[1] = story.player_team[1], story.player_team[0]
meet(place("JOHTO_ROUTE_40", "OLIVINE_CITY"), "Monica", picks=[True])
check(not story.player_team[0].ribbons, f"...one a day: the next Pokemon gets none today ({story.player_team[0].ribbons})")
on_day("tue")
meet(place("JOHTO_ROUTE_29", "NEW_BARK_TOWN"), "Tuscany", picks=[True])
check(story.player_team[0].ribbons == ["SHOCK"], f"...and Tuesday's Tuscany gives the Shock Ribbon ({story.player_team[0].ribbons})")
_dt.date = _real_date
print("   (Blackthorn's east house)")
team(149, level=60)
_lead = story.player_team[0]; _lead.ribbons = []
_lead.evs = {"hp": 252, "attack": 252, "defense": 6, "special-attack": 0, "special-defense": 0, "speed": 0}
said.clear()
_bh = town("BLACKTHORN_CITY", None, room="dodriotrade")
_el = [s for s, o in _bh._people().items() if o.get("text") == "Effort lady"]
meet(_bh, "Effort lady")
check(_el == [(8, 5)] and _lead.ribbons == ["EFFORT"], f"the woman where SoulSilver has her ({_el}) gives a lead at 510 effort points the Effort Ribbon ({_lead.ribbons})")
_lead.ribbons = []; _lead.evs = {"hp": 252, "attack": 255, "speed": 2}
said.clear()
meet(town("BLACKTHORN_CITY", None, room="dodriotrade"), "Effort lady")
check(not _lead.ribbons and any("almost there" in str(l) for l in said), f"...at 509 she says it's nearly there ({said[-1:]})")
print("   (Red, Mt. Silver)")
from src.states.overworld import common as _cm
_red = next(o["event"] for o in g.loader.area_data["STORY_PROGRESSION"]["MT_SILVER"]["route_menu"] if (o.get("event") or {}).get("flag") == "defeated_red")
team(25, 6, level=90)
_it = _cm._start_event_battle(g, "MT_SILVER", _red["battle"], "defeated_red")
_b = _it.next_state
_b.player_won = True
g.change_state(_b); _b.exit_battle()
check(_rl("LEGEND") == "Legend Ribbon" and all(p.ribbons == ["LEGEND"] for p in story.player_team),
      f"beating Red puts the Legend Ribbon on every Pokemon on the team ({[p.ribbons for p in story.player_team]})")
story.story_flags.pop("defeated_red", None)


print("21) Johto's phone on its days (12-14, HGSS): trainers ring on their own day; gift-givers ring once a week, then hand it over on their route")
from src.world import phone as _ph2, johto_phone as _jp
import datetime as _dtm
johto(badges=8)
story.inventory["POKEGEAR"] = 1
story.story_flags["phone_contacts"] = {"JOHTO_ROUTE_34|Picnicker Gina": -1}
for _k in [k for k in story.story_flags if str(k).startswith(("phone_gift", "phone_swarm"))]:
    story.story_flags.pop(_k, None)
story.current_area_key = "VIOLET_CITY"
_jp._NOW = _dtm.datetime(2026, 11, 23, 14, 0)   # (a Monday: not Gina's day)
_c0 = _ph2.ring(g, "VIOLET_CITY")
_jp._NOW = _dtm.datetime(2026, 11, 29, 14, 0)   # (Sunday afternoon: hers)
_c1 = _ph2.ring(g, "VIOLET_CITY")
check(not any("Gina" in str(l) for l in _c0) and any("Leaf Stone" in str(l) for l in _c1), f"Gina rings on Sunday, not Monday, about a Leaf Stone ({_c1[1:2]})")
check(not any("Leaf Stone" in str(l) for l in _ph2.ring(g, "VIOLET_CITY")), "...once a week")
_n0 = story.inventory.get("LEAF_STONE", 0)
_c2 = _ph2.ring(g, "JOHTO_ROUTE_34")
check(story.inventory.get("LEAF_STONE", 0) == _n0 + 1 and any("received" in str(l) for l in _c2), f"...and on Route 34 she hands it over ({_c2[-1:]})")
_bk = dict((n, l) for n, w, l in _ph2.book(g))
_jp._NOW = _dtm.datetime(2026, 11, 26, 14, 0)   # (a Thursday)
_bk2 = dict((n, l) for n, w, l in _ph2.book(g))
check("Sunday afternoon" in _bk2.get("Picnicker Gina", ""), f"calling her on another day: she names her day ({_bk2.get('Picnicker Gina')})")
_jp._NOW = None
story.story_flags.pop("phone_contacts", None)


print("22) Seals and Ball Capsules (12-14, HGSS): Moomoo's twins give the Seal Case and Seals, Olivine's girl one to three a day; stuck on a capsule they burst out in battle")
from src.world import seals as _se
johto(badges=8, flags=("moomoo_healed",))
team(25, 158, level=30)
story.inventory.pop("SEAL_CASE", None); story.story_flags.pop("seals", None)
for _f in ("johto_twin_seals", "johto_seal_girl_day"):
    story.story_flags.pop(_f, None)
said.clear()
meet(town("JOHTO_ROUTE_39", None, room="barn"), "Twin ")
check(not story.inventory.get("SEAL_CASE") and any("Seal Case" in str(l) for l in said), "the second twin has Seals but you've no Case yet: her sister has one")
meet(town("JOHTO_ROUTE_39", None, room="barn"), "Twin")
check(story.inventory.get("SEAL_CASE") == 1, "the twin gives the Seal Case once Moomoo is well")
meet(town("JOHTO_ROUTE_39", None, room="barn"), "Twin ")
check(sum(_se.case(story).values()) == 3, f"...and her sister gives three Seals ({_se.case(story)})")
_n = sum(_se.case(story).values())
meet(town("OLIVINE_CITY", None, room="islandhouse"), "Little girl")
_n1 = sum(_se.case(story).values())
meet(town("OLIVINE_CITY", None, room="islandhouse"), "Little girl")
check(1 <= _n1 - _n <= 3 and sum(_se.case(story).values()) == _n1, f"Olivine's girl gives one to three Seals, once a day ({_n1 - _n})")
print("   (the Ball Capsule screen, from the Seal Case in the Bag)")
from src.states.systems.ball_capsules import BallCapsuleState, CAP_C
_bc = BallCapsuleState(g, g.current_state); g.change_state(_bc)
_r, _k = _bc._seal_rects()[0]
_bc.tap(_r.center); _bc.tap((CAP_C[0] + 60, CAP_C[1] - 40))
_bc._pick_mon(1); _bc.tap(_bc._seal_rects()[0][0].center); _bc.tap((CAP_C[0] - 80, CAP_C[1]))
_pk = story.player_team[0]
check(len(_pk.capsule) == 1 and _pk.capsule[0]["s"] == _k and len(story.player_team[1].capsule) == 1,
      f"tap a Seal, tap the capsule: it's stuck on, out of the Case ({_pk.capsule})")
_bc._pick_mon(0); _bc.draw(); frames(2); pygame.image.save(g.screen, "dev/checks/out/johto_ball_capsule.png")
_left = dict(_se.case(story))
_bc.tap((CAP_C[0] + 60 * 0.98, CAP_C[1] - 40 * 0.98))
check(not _pk.capsule and sum(_se.case(story).values()) == sum(_left.values()) + 1, "tap it on the capsule: peeled off, back in the Case")
_se.stick(story, _pk, _k if _se.case(story).get(_k) else next(iter(_se.case(story))), 0.5, -0.5)
_rec = story._pokemon_record(_pk)
_back = story._load_pokemon(_rec, g.loader)
check(_back.capsule == _pk.capsule, f"the capsule is saved with the Pokemon ({_back.capsule})")
print("   (in battle)")
from src.vfx import seal_burst as _sb
_sb.reset()
_surf = pygame.Surface((400, 400)); _surf.fill((0, 0, 0))
_sb.draw(_surf, _pk, pygame.Rect(150, 150, 100, 100))
frames(8)
_sb.draw(_surf, _pk, pygame.Rect(150, 150, 100, 100))
check(pygame.transform.average_color(_surf)[:3] != (0, 0, 0), "as it comes out of its Ball, its Seals burst out round it")


print("23) the Spiky-eared Pichu (12-14, HGSS; form 2060): a Pichu leading at Ilex's shrine; she joins at Lv 30 and never evolves")
from src.world import spiky_pichu as _sp
johto(badges=8)
for _f in (_sp.GOT, _sp.SEEN, "celebi_trip_started"):
    story.story_flags.pop(_f, None)
story.story_flags["celebi_trip_done"] = story.story_flags["celebi_trip_home"] = True
_pc = mk(172); _pc.level = 20; _pc.heal_full()
story.player_team = [_pc]
il = route("ILEX_FOREST", "AZALEA_TOWN")
il.run.floor.movers = [m for m in il.run.floor.movers if m.kind != "wild"]   # (Checks 12-14: a wandering Pokemon on (16, 58)
#  blocked the step up to the shrine - 1 run in 30)
il.run.player = (16, 59); frames(2)
for _k in range(2):
    il.step(0, -1); frames(20)
said.clear()
play(until=lambda: story.story_flags.get(_sp.GOT), n=8000)
play()
_j = " ".join(said)
_sk = next((p for p in story.player_team if p and int(p.id) == 2060), None)
check(_sk is not None and "spiky" in _j.lower() and "old friends" in _j,
      f"with a Pichu leading, stepping up to the shrine: the Spiky-eared Pichu comes out, an old man comes by, and she joins ({said[:2]})")
check(_sk is not None and _sk.level == 30 and _sk.gender == "F" and str(_sk.nature).upper() == "NAUGHTY" and not _sk.is_shiny
      and [str(m).upper() for m in _sk.moves] == _sp.MOVES and "SPIKY" in _sk.name.upper(),
      f"...SoulSilver's own: Lv 30, female, Naughty, Helping Hand / Volt Tackle / Swagger / Pain Split, never Shiny "
      f"({_sk and (_sk.name, _sk.level, _sk.gender, _sk.nature, _sk.moves)})")
from src.pokemon import evolution as _ev
_sk.level = 100; _sk.friendship = 255
check(_ev.evolution_options(g, _sk) == [] and _ev.evolution_options(g, _pc) != [], "...and she never evolves (a plain Pichu still does)")
_sk.level = 30
from src.states.overworld.dungeon import follower_names as _fn
import os as _os
check(all(_os.path.exists(f"assets/graphics/sprites/pokemon/{d}2060.png") for d in ("", "back/", "shiny/", "shiny/back/"))
      and "2060" in _fn(g, _sk) and _os.path.exists("assets/graphics/dungeon/followers/2060.png"),
      f"her own battle pictures and walking sheet, SoulSilver's ({_fn(g, _sk)[:3]})")
story.player_team = [_pc] + [mk(16) for _ in range(5)]
story.story_flags.pop(_sp.GOT, None); story.story_flags[_sp.SEEN] = True; said.clear()
_sp.event(g.current_state, {}, [], lambda ls: said.extend(ls))
check(not story.story_flags.get(_sp.GOT) and not story.story_flags.get(_sp.SEEN) and "Pokemon Center" in " ".join(said),
      "a full team: the old man asks you to make room at a Center and come back (the scene plays again)")
story.story_flags[_sp.GOT] = True


print("24) the Pokewalker (12-14, HGSS; Bulbapedia's course pages): Elm's aide gives it; a Stroll, steps to watts, Radar, Dowsing, home")
from src.world import pokewalker as _pw
from src.states.systems import pokewalker_screens as _pws
import random as _rnd
johto(badges=1)
for _f in ("pokewalker", "pokewalker_total", "pokewalker_open"):
    story.story_flags.pop(_f, None)
story.inventory.pop("POKEWALKER", None)
story.story_flags["got_potions_elm_aide"] = True; said.clear()
_pw.event(g.current_state, {}, [], lambda ls: said.extend(ls))
check(story.inventory.get("POKEWALKER") == 1 and "Pokewalker" in " ".join(said),
      f"Elm's aide hands over the Pokewalker - also when the Potions were given before ({said[-1:]})")
check([_pw.courses()[i]["name"] for i in _pw.open_courses(story)] == ["Refreshing Field", "Noisy Forest"] and len(_pw.courses()) == 27,
      "27 courses, two open from the start (Refreshing Field, Noisy Forest)")
_a, _b = mk(155), mk(16)
_a.level, _a.xp = 10, 0
story.player_team = [_a, _b]
_lines = _pw.send(g, _a, 0)
check(_pw.strolling(story) and story.player_team == [_b] and "Refreshing Field" in _lines[0] and _pw.state(story)["fav"],
      f"Cyndaquil goes on a Stroll to Refreshing Field and leaves the team (Fire: a favoured type there) ({_lines[0]})")
check("need another" in _pw.send(g, _b, 0)[0], "...the last Pokemon with you can't go too")
il = route("ILEX_FOREST", "AZALEA_TOWN")
il.run.floor.movers = [m for m in il.run.floor.movers if m.kind != "wild"]   # (Checks 12-14: a wandering Pokemon on (16, 58)
#  blocked the step up to the shrine - 1 run in 30)
il.run.player = (16, 59); frames(2)
_s0 = _pw.state(story)["steps"]
for _k in range(4):
    il.step(0, -1 if _k % 2 == 0 else 1); frames(16)
check(_pw.state(story)["steps"] > _s0, f"steps walked on a map count for the Stroll ({_s0} -> {_pw.state(story)['steps']})")
_st = _pw.state(story)
_st["steps"], _st["today"], _st["watts"], _st["earned"] = 0, 0, 0, 0
for _k in range(400):
    _pw.on_step(g)
check(_st["watts"] == 20 and _st["today"] == 400, f"1 watt a 20 steps ({_st['watts']} W after 400 steps)")
_c = _pw.courses()[0]
_r = _rnd.Random(3)
_low = _pw.radar_find(_st, _c, 4, _r)
check(_low is not None and _low["group"] == "C", f"early in the day only group C shows, however many Radar rounds ({_low and _low['group']})")
_st["today"] = 9000
check(_pw.radar_find(_st, _c, 4, _r)["group"] == "A", "...with the day's steps, four rounds find group A (Kangaskhan or Doduo)")
_items = {_pw.dowse_item(_st, _c, _rnd.Random(k)) for k in range(40)}
check("POTION" in _items and _items <= {it["item"] for it in _c["items"]}, f"Dowsing finds the course's own items ({sorted(_items)[:4]})")
for _k in range(4):
    _pw.keep(story, "found", "POTION" if _k < 3 else "REVIVE")
check(_st["found"] == ["POTION", "POTION", "REVIVE"], "...three held at most: the oldest goes")
_st["found"] = []
_rs = _pws.RadarState(g, g.current_state, rng=_rnd.Random(1))
for _k in range(4):
    if _rs.foe is not None:
        break
    _rs.tap(_rs.mark)
_rs.draw()
class _Sure(_rnd.Random):
    def random(self):
        return 0.0
_rs.rng = _Sure(0)
_rs.act("catch")
check(_rs.foe is not None and len(_st["caught"]) == 1 and "caught" in _rs.msg, f"the Poke Radar: the right bushes, a battle, a catch ({_rs.msg})")
_ds = _pws.DowseState(g, g.current_state, rng=_rnd.Random(2))
_ds.look((_ds.at + 3) % 6)
_hint = _ds.msg
_ds.look(_ds.at)
_ds.draw()
check("far" in _hint.lower() and _ds.tries == 0 and len(_st["found"]) == 1, f"Dowsing: a hint after a miss, then the find ({_hint} / {_ds.msg})")
_st["steps"], _st["earned"] = 6000, 60
story.story_flags["pokewalker_total"] = 0
_n0 = len(story.player_team)
_home = _pw.bring_home(g)
_back = next((p for p in story.player_team if int(p.id) == 155), None)
_got = [p for p in story.player_team if int(p.id) != 155 and p is not _b]
check(_back is not None and _back.level == 11 and not _pw.strolling(story) and len(_got) == 1 and int(_got[0].id) in [q["id"] for q in _c["pokemon"]]
      and story.inventory.get(_st["found"][0], 0) >= 1 and "Rugged Road" in " ".join(_home),
      f"home again: one level at most for 6000 steps, the caught Pokemon and found item come too, and 60 watts open Rugged Road ({_home})")
check(not story.story_flags.get("pokewalker", {}).get("mon") and story.story_flags["pokewalker"].get("watts") == 20,
      f"...the Pokewalker keeps its watts for next time ({story.story_flags['pokewalker'].get('watts')})")
check(_pw.next_course(story) is None, "...one course a Stroll, and the next needs its watts (Beautiful Beach: 200)")


print("25) the Safari Zone's objects and day counts (12-14, SoulSilver's a/2/3/0): points x the days' multiplier bring Pokemon")
import datetime as _dt
from src.world import johto_safari as _js
from src.states.systems import safari_objects as _so
johto(badges=8)
for _f in ("jsafari_objects", "jsafari_days", "jsafari_stamp", "jsafari_obj_since", "unlocked_national_dex"):
    story.story_flags.pop(_f, None)
story.story_flags["safari_layout"] = 0
check(_js.objects_open(story) == [], "no objects before the National Pokedex")
story.story_flags["unlocked_national_dex"] = True
story.play_seconds = 1000.0
_o1 = _js.objects_open(story)
story.play_seconds = 1000.0 + 3 * 3600
_o2 = _js.objects_open(story)
story.play_seconds = 1000.0 + 20 * 3600
check(len(_o1) == 6 and _o1[0] == "SHRUBBERY" and len(_o2) == 12 and len(_js.objects_open(story)) == 24,
      f"...then six objects, six more every 3 hours played, all 24 ({len(_o1)}, {len(_o2)}, {len(_js.objects_open(story))})")
check(_js.layout(story) == ["plains", "swamp", "meadow", "wetland", "peak", "forest"], "layout 1's six areas (the receptionist's first)")
_day = _dt.date(2026, 12, 1)
story.story_flags.pop("jsafari_stamp", None)
_js.tick(story, _day)
_js.tick(story, _day + _dt.timedelta(days=12))
check(_js.days(story, "peak") == 12 and _js.days(story, "desert") == 0 and _js.multiplier(story, "peak", "plains") == 2
      and _js.multiplier(story, "peak", "forest") == 1,
      f"each midnight ages the areas in the layout only; Plains objects count x2 from 10 days, Forest from 20 ({_js.days(story, 'peak')} days)")
check(_js.place(story, "peak", "SHRUBBERY", 5) == 5 and _js.points(story, "peak")["plains"] == 10 and _js.place(story, "peak", "TREE", 40) == 25
      and _js.total_placed(story, "peak") == 30, "placing: 5 Shrubbery = 10 Plains points at x2; 30 objects an area at most")
_js.place(story, "peak", "TREE", -25)
_noon = 12
_sl = _js.slots(story, "peak", "grass", _noon)
check(_sl[0] == (264, 46) and _sl[1][0] != 335, f"Peak: 10 Plains points bring Linoone (slot 0, Lv 46), not yet Zangoose (12) ({_sl[:2]})")
story.story_flags["jsafari_days"]["peak"] = 110
_js.place(story, "peak", "SHRUBBERY", 2)
_js.place(story, "peak", "TREE", 14)
_p = _js.points(story, "peak")
check(_p["forest"] == 56 and _p["plains"] == 28 and (288, 47) in _js.slots(story, "peak", "grass", _noon),
      f"after 110 days (x4 each): 14 Trees + 7 Shrubbery = Forest 56 + Plains 28 - Vigoroth, as Bulbapedia's Peak table ({_p})")
_js.place(story, "peak", "PUDDLE", 10)
_sf = _js.slots(story, "peak", "surf", _noon)
check(_sf[0] == (195, 25), f"...and its water: 10 Puddles (x3 Waterside at 110 days) bring Quagsire ({_sf[:2]})")
saf = route("JOHTO_SAFARI_ZONE", "SAFARI_ZONE_GATE")
story.story_flags["zone_JOHTO_SAFARI_ZONE"] = "peak"
_pool = saf._get_wild_pool(saf.area_data)
check(_pool.get("288") and _pool.get("264") and sum(_pool.values()) == 100, f"in the Safari's Peak the grass has them now ({_pool})")
from src.world import levels as _lv
_m = mk(288)
_lv._set_wild(g, _m, "JOHTO_SAFARI_ZONE", "land")
check(_m.level == 47, f"...at the game's own level (Vigoroth Lv {_m.level})")
check(_js.pool(g, "OLD_ROD") and sum(_js.pool(g, "SUPER_ROD").values()) == 100, "the rods fish the area's own slots")
story.story_flags["zone_JOHTO_SAFARI_ZONE"] = "plains"
check(not _js.pool(g, "grass").get("288"), "...and another area keeps its own (no Vigoroth in the Plains)")
_ad = g.loader.area_data["STORY_PROGRESSION"]["SAFARI_ZONE_GATE"]
_rc = next(o for o in _ad["explore_options"] if o.get("text") == "Safari receptionist")
said.clear()
_js.event(saf, _rc["event"], [], lambda ls: said.extend(ls))
_pl = g.current_state
check([r[1] for r in getattr(_pl, "choices", [])] == ["area", "objects"], "the receptionist: AREA SETUP or OBJECT SETUP, with the National Dex")
_pl.pick("objects")
_os = g.current_state
check(isinstance(_os, _so.SafariObjectsState) and _os.areas[_os.sel] == "plains", "OBJECT SETUP opens on the layout's first area")
_os.sel = _os.areas.index("peak")
_n0 = _js.placed(story, "peak").get("RED_FLOWER", 0)
_rows = {k: (mi, pl) for mi, pl, _r, k in _os.object_rects()}
_os.tap(_rows["RED_FLOWER"][1].center)
_os.draw()
check(_js.placed(story, "peak").get("RED_FLOWER", 0) == _n0 or _js.total_placed(story, "peak") == 30,
      "a tap on + with the area full does nothing (30 at most)")
_js.place(story, "peak", "PUDDLE", -10)
_os.tap(_rows["RED_FLOWER"][1].center)
check(_js.placed(story, "peak").get("RED_FLOWER", 0) == _n0 + 1, "...with room, + puts one in")
import pygame as _pg
_os.draw(); _pg.image.save(g.screen, "dev/checks/out/jsafari_objects.png")
_os.leave()
story.story_flags.pop("unlocked_national_dex", None)
_js.event(saf, _rc["event"], [], lambda ls: said.extend(ls))
_seen = []
play(until=lambda: type(g.current_state).__name__ == "PickListState" and _seen.append(len(g.current_state.choices)) is None)
check(_seen[:1] == [12],
      "...before the National Dex, straight to the Area Setup (12 layouts)")


print("26) the Battle Factory with rentals (12-14, HGSS; the shared frontier_rules): six to choose three, a swap after a win")
from src.world import frontier as _fr2, frontier_rules as _fru
johto(badges=8)
for _k in [k for k in story.story_flags if k.startswith("frontier_jfactory")]:
    story.story_flags.pop(_k, None)
_own = list(story.player_team)
check(_fr2.RULE_OF.get("jfactory") == "factory" and any("rentals" in l for l in _fr2.intro_lines(g, "jfactory")),
      "Johto's Factory battles by the Factory's rules, and the attendant says so before the first battle")
_went = []
check(_fru.counter(g.current_state, g, "jfactory", lambda: _went.append(1)), "...the counter asks before a new streak")
play(picks=[True, True, True])
_rent = _fru.rentals(g, "jfactory")
check(len(_rent) == 3 and len(set(_rent)) == 3 and _went == [1], f"...three rentals chosen from six, then on to the battle ({_rent})")
_info = _fr2.next_trainer(g, "jfactory")
check(_info["battle_options"].get("rental") == _rent and _info["battle_options"].get("no_bag") and story.player_team == _own,
      "...the battle gets the rentals (no Bag), and your own team waits at the counter")
story.story_flags["frontier_jfactory_wins"] = 1
_fr2.after_battle(g, "jfactory", True)
_foe = _info["team"][0]
_went.clear()
check(_fru.counter(g.current_state, g, "jfactory", lambda: _went.append(1)), "...after a win, the counter offers a swap")
play(picks=[_foe, 0])
check(_fru.rentals(g, "jfactory")[0] == _foe and _went == [1], f"...one of the beaten team swapped in ({_fru.rentals(g, 'jfactory')})")
_ln = _fr2.after_battle(g, "jfactory", False)
check(not _fru.rentals(g, "jfactory") and any("returned" in l for l in _ln), "...a loss ends the streak: the rentals go back")


print("27) the Pokeathlon's Speed Course (12-14, HGSS: SoulSilver's own stars, teams and event art; Bulbapedia's rules)")
import datetime as _dt27
import random as _r27
from src.world import pokeathlon as _pa
from src.states.systems import pokeathlon_events as _pe
johto(badges=2)
for _k in [k for k in story.story_flags if k.startswith("athlon_")]:
    story.story_flags.pop(_k, None)
check(len(_pa.data()["stats"]) == 493 and _pa.species_stars(25)["speed"] == (3, 4, 1) and _pa.species_stars(250)["jump"] == (5, 5, 5),
      "every Gen 1-4 Pokemon's stars from SoulSilver's file (Pikachu's Speed: 3, at most 4, at least 1; Ho-Oh's Jump always 5)")
_pk = mk(25); _pk.nature = "HARDY"
_days = {_pa.stars(_pk, _dt27.date(2026, 12, d))["speed"] for d in range(1, 29)}
_pows = {_pa.stars(_pk, _dt27.date(2026, 12, d))["power"] for d in range(1, 29)}
check(_days <= {1, 2, 3, 4} and _pows <= {1, 2, 3, 4} and len(_days | _pows) > 2, f"...a Hardy one moves by the day, within its least and most ({_days}, {_pows})")
_hoh = mk(250); _hoh.nature = "BRAVE"
check({_pa.stars(_hoh, _dt27.date(2026, 12, d))["jump"] for d in range(1, 29)} == {5}, "...and never below its least (Ho-Oh's Jump)")
_rv = _pa.rivals()["teams"]
check(len(_rv) == 100 and _rv[0]["mons"] == [25, 216, 37] and _rv[0]["name"] == "Susie",
      "the other teams from the file: 100 (Susie's Pikachu, Teddiursa, Vulpix first)")
_seen = set()
for _s in range(40):
    for _t in _pa.rival_teams(_r27.Random(_s), "speed"):
        _seen.add(_t["leader"])
check(_seen == {_rv[k]["name"] for k in range(5)} and all(_t["name"].startswith("Team ") for _t in _pa.rival_teams(_r27.Random(1), "jump")),
      f"...the Speed Course draws three of its own five ({sorted(_seen)})")
import os as _os27
_need = ["hurdle_lane1", "hurdle_hurdle", "hurdle_hurdle_down", "pennant_field", "pennant_flag", "relay_track", "relay_switch", "ready"]
check(all(_os27.path.isfile(_os27.path.join(_pe.ART_DIR, n + ".png")) for n in _need), "the events' own pictures, from the file")
dome = route("POKEATHLON_DOME", "NATIONAL_PARK")
_door = next(o for o in g.loader.area_data["STORY_PROGRESSION"]["POKEATHLON_DOME"]["explore_options"] if o.get("door") == "dome")
said.clear()
_pa.event(dome, _door["event"], [], lambda ls: said.extend(ls))
check(any("UNDER CONSTRUCTION" in l for l in said), "before Whitney the Dome is shut")
johto(badges=3)
story.player_team = [mk(25), mk(155), mk(16), mk(187)]
dome = route("POKEATHLON_DOME", "NATIONAL_PARK")
_pa.event(dome, _door["event"], [], lambda ls: said.extend(ls))
_pl = g.current_state
check([r[1] for r in _pl.choices][:5] == ["speed", "power", "skill", "stamina", "jump"], "...after: the reception's five courses")
_pl.pick("speed")
for _k in (0, 1, 2):
    g.current_state.pick(_k)
_run = g.current_state
check(isinstance(_run, _pe.AthlonState) and [m.id for m in _run.teams[0]["mons"]] == [25, 155, 16] and len(_run.teams) == 4,
      "...the Speed Course with three of yours, against three other teams")
import pygame as _pg
_run.draw(); _pg.image.save(g.screen, "dev/checks/out/athlon_intro.png")
_run.next()
for _i in range(240):
    _run.ev.autoplay(); _run.ev.step(1 / 30)
_run.draw(); _pg.image.save(g.screen, "dev/checks/out/athlon_hurdle.png")
_hd = _pe.HurdleDash(_run, _r27.Random(4))
while not _hd.done:
    _hd.step(1 / 30)
check(all(_hd.misses[0]) and _hd.points[0] < 100, f"Hurdle Dash: never jumping breaks hurdles (a miss each) and costs time ({_hd.points[0]} points)")
_hd = _pe.HurdleDash(_run, _r27.Random(4))
while not _hd.done:
    _hd.autoplay(); _hd.step(1 / 30)
check(not any(_hd.misses[0]) and _hd.points[0] > 100 and max(r["boost"] for r in _hd.r[:3]) == 4,
      f"...jumping just before each hurdle: no misses, full boost ({_hd.points[0]} points; the others {_hd.points[1:]})")
_pc = _pe.PennantCapture(_run, _r27.Random(5))
for _i in range(600):
    _pc.autoplay(); _pc.step(1 / 30)
_run.ev = _pc; _run.draw(); _pg.image.save(g.screen, "dev/checks/out/athlon_pennant.png")
while not _pc.done:
    _pc.autoplay(); _pc.step(1 / 30)
check(_pc.got >= 15 and _pc.points[0] == min(200, _pc.got * 3) and all(_pc.points[1:]), f"Pennant Capture: flags back to the start, 3 points each ({_pc.got} flags)")
_rr = _pe.RelayRun(_run, _r27.Random(6))
while not _rr.done:
    _rr.dash(); _rr.step(1 / 30)
check(any(_rr.misses[0]), "Relay Run: dashing without a switch tires it out - it faints (a miss)")
_rr = _pe.RelayRun(_run, _r27.Random(6))
for _i in range(900):
    _rr.autoplay(); _rr.step(1 / 30)
_run.ev = _rr; _run.draw(); _pg.image.save(g.screen, "dev/checks/out/athlon_relay.png")
while not _rr.done:
    _rr.autoplay(); _rr.step(1 / 30)
check(not any(_rr.misses[0]) and 9 <= _rr.tm[0]["laps"] and _rr.points[0] == min(200, int(_rr.tm[0]["laps"] * 10)),
      f"...switching before it tires: no misses, {_rr.tm[0]['laps']:.1f} laps")
_run = _pe.AthlonState(g, dome, "speed", story.player_team[:3], rng=_r27.Random(7))
_run.stars[1:] = [[{s: 1 for s in _pa.STATS}] * 3 for _ in range(3)]
_place, _ln = _run.play_all()
_run.draw(); _pg.image.save(g.screen, "dev/checks/out/athlon_final.png")
_ch = _run.teams[0]["bonus"]["challenge"]
check(_place == 1 and story.story_flags.get("athlon_points") == 100 + _run.teams[0]["total"] and "speed" in story.story_flags["athlon_medals"].get("25", [])
      and _ch == 75 - _pa.team_stars(story.player_team[:3]),
      f"a win: the score + 100 Athlete Points, and a Speed Medal for each species; the Challenge bonus = 75 - the team's stars ({_ln[:2]}, {_ch})")
check(story.story_flags["athlon_records"]["speed"] == _run.teams[0]["total"], "...and the course record")

# (pictures to look at: the Bell Tower's Suicune, Ilex's Farfetch'd)
johto(badges=8, flags=("wise_trio_beaten",), items=("CLEAR_BELL",))
story.story_flags.pop("bell_tower_suicune_defeated", None)
bt = route("BELL_TOWER", "BELLCHIME_TRAIL")
_su = [m for m in bt.run.floor.movers if isinstance(m.payload, dict) and m.payload.get("text") == "Suicune"]
check(len(_su) == 1 and (_su[0].x, _su[0].y) == (12, 6), f"Suicune stands in the Bell Tower ({[(m.x, m.y) for m in _su]})")
bt.run.player = (12, 9); frames(30); pygame.image.save(g.screen, "dev/checks/out/johto_bell_suicune.png")
story.story_flags.pop("ilex_farfetchd_1", None); story.story_flags.pop("ilex_farfetchd_2", None)
il = route("ILEX_FOREST", "AZALEA_TOWN"); il.run.player = (25, 65); frames(30); pygame.image.save(g.screen, "dev/checks/out/johto_ilex_farfetchd.png")

print("28) the Pokeathlon's Power Course (12-14, HGSS: SoulSilver's own art; Bulbapedia's rules)")
import random as _r28
import os as _os28
import pygame as _pg
from src.world import pokeathlon as _pa
from src.states.systems import pokeathlon_events as _pe
johto(badges=3)
for _k in [k for k in story.story_flags if k.startswith("athlon_")]:
    story.story_flags.pop(_k, None)
story.player_team = [mk(68), mk(208), mk(143), mk(25)]   # (Machamp, Steelix, Snorlax)
_need = ["block_dojo", "block_block", "block_fist", "circle_stage", "circle_rim", "circle_c5", "goal_field", "goal_ball", "goal_net"]
check(all(_os28.path.isfile(_os28.path.join(_pe.ART_DIR, n + ".png")) for n in _need), "the Power events' own pictures, from the file")
dome = route("POKEATHLON_DOME", "NATIONAL_PARK")
_door = next(o for o in g.loader.area_data["STORY_PROGRESSION"]["POKEATHLON_DOME"]["explore_options"] if o.get("door") == "dome")
said.clear()
_pa.event(dome, _door["event"], [], lambda ls: said.extend(ls))
_pl = g.current_state
_pl.pick("power")
for _k in (0, 1, 2):
    g.current_state.pick(_k)
_run = g.current_state
_run.stars[0] = [{s: _pa.species_stars(m.id)[s][0] for s in _pa.STATS} for m in _run.teams[0]["mons"]]   # (the species' usual stars: a Nature's swing for the day would make it change)
check(isinstance(_run, _pe.AthlonState) and _run.order == ["block", "circle", "goal"] and
      {t["leader"] for t in _run.teams[1:]} <= {_pa.rivals()["teams"][k]["name"] for k in range(5, 10)},
      f"the reception runs the Power Course, against three of its own five teams ({[t['name'] for t in _run.teams[1:]]})")
_run.next()
# Block Smash
_bs = _pe.BlockSmash(_run, _r28.Random(1))
for _i in range(300):
    _bs.hit(0); _bs.step(1 / 30)
check(any(_bs.misses[0]), "Block Smash: hitting on and on without a switch tires it out - it faints (a miss)")
_bs = _pe.BlockSmash(_run, _r28.Random(1))
for _i in range(450):
    _bs.autoplay(); _bs.step(1 / 30)
    if _i == 200:
        _bs.hit(0, crack=True); _bs.hit(0, crack=True); _bs.hit(0, crack=True)
    if _i == 240:
        _run.ev = _bs; _run.draw(); _pg.image.save(g.screen, "dev/checks/out/athlon_block.png")
while not _bs.done:
    _bs.autoplay(); _bs.step(1 / 30)
_low = _pe.BlockSmash(_run, _r28.Random(1)); _low.st = [[{s: 1 for s in _pa.STATS}] * 3] * 4
check(_bs.done and _bs.points[0] == min(200, _bs.tm[0]["blocks"]) and _bs.tm[0]["blocks"] > 30 and _low.need(0) == 6 and _pe.BlockSmash(_run, _r28.Random(9)).need(0) == 2,
      f"...Power decides the hits a block takes (six at one star; two for Machamp); switching in time: {_bs.tm[0]['blocks']} blocks, the others {[t['blocks'] for t in _bs.tm[1:]]}")
_bs2 = _pe.BlockSmash(_run, _r28.Random(2))
for _i in range(6):
    _bs2.hit(0, crack=True)
check(_bs2.tm[0]["high"] > 0 and _bs2.tm[0]["blocks"] == 18, "...six cracks in a row: High Tension (three blocks a crack)")
# Circle Push
_cp = _pe.CirclePush(_run, _r28.Random(3))
check([len(r[1]) for r in _cp.ROUNDS] == [1, 2, 2, 3, 3, 3] and sum(max(r[1]) * 3 for r in _cp.ROUNDS) == 66,
      "Circle Push: six rounds, 1; 2,3; 2,3; 2,3,5; 3,5,5; 3,5,5 (a perfect 66)")
for _i in range(int(20 / (1 / 30))):
    _cp.autoplay(); _cp.step(1 / 30)
_run.ev = _cp; _run.draw(); _pg.image.save(g.screen, "dev/checks/out/athlon_circle.png")
while not _cp.done:
    _cp.autoplay(); _cp.step(1 / 30)
check(_cp.got[0] >= 25 and all(_cp.got[1:]) and _cp.points[0] == min(200, _cp.got[0] * 3), f"...heading for the best circles scores ({_cp.got}, points {_cp.points})")
_cp = _pe.CirclePush(_run, _r28.Random(3))
_m = _cp.mine(0); _m["tx"], _m["ty"] = _cp.STAGE.x - 80, _m["y"]
for _i in range(120):
    _cp.step(1 / 30)
check(_m["out"], "...walking off the stage: out till the round ends")
# Goal Roll
_gr = _pe.GoalRoll(_run, _r28.Random(4))
_b = _gr.balls[0]; _b["x"], _b["y"] = _gr.at(20, 20); _b["last"] = (0, 0)
_gr.step(1 / 30)
check(_gr.got[0] == 0 and _gr.got.count(0) == 4, "Goal Roll: into your own goal scores nothing")
_gr.got = [0, 2, 0, 0]
_b = _gr.balls[0]; _b["x"], _b["y"] = _gr.at(250, 6); _b["last"] = (0, 1); _b["gold"] = True
_gr.step(1 / 30)
check(_gr.got[:2] == [2, 1], "...into another's: a gold ball 2 for the last to touch it, one less for that goal's team")
_gr = _pe.GoalRoll(_run, _r28.Random(5))
for _i in range(int(70 / (1 / 30))):
    _gr.autoplay(); _gr.step(1 / 30)
_run.ev = _gr; _run.draw(); _pg.image.save(g.screen, "dev/checks/out/athlon_goal.png")
while not _gr.done:
    _gr.autoplay(); _gr.step(1 / 30)
_beat = sum(1 for k in (1, 2, 3) if _gr.got[0] > _gr.got[k])
check(len(_gr.balls) == 2 and sum(_gr.got) > 0 and _gr.points[0] == min(200, 60 + 5 * _gr.got[0] + (0, 10, 20, 40)[_beat]),
      f"...Second wind brings a second ball; 60 + 5 a goal + the beat bonus ({_gr.got}, points {_gr.points})")
_run = _pe.AthlonState(g, dome, "power", story.player_team[:3], rng=_r28.Random(7))
_place, _ln = _run.play_all()
_run.draw(); _pg.image.save(g.screen, "dev/checks/out/athlon_power_final.png")
check(_place in (1, 2, 3, 4) and story.story_flags["athlon_records"]["power"] == _run.teams[0]["total"],
      f"the whole Power Course to the end: place {_place}, the course record ({_ln[:4]})")

print("29) the Pokeathlon's Skill Course (12-14, HGSS: Snow Throw on SoulSilver's own art; Bulbapedia's rules)")
import random as _r29
import os as _os29
import pygame as _pg
from src.world import pokeathlon as _pa
from src.states.systems import pokeathlon_events as _pe
johto(badges=3)
for _k in [k for k in story.story_flags if k.startswith("athlon_")]:
    story.story_flags.pop(_k, None)
story.player_team = [mk(26), mk(68), mk(154), mk(25)]   # (Raichu, Machamp, Meganium)
check(all(_os29.path.isfile(_os29.path.join(_pe.ART_DIR, n + ".png")) for n in ("snow_field", "snow_ball", "snow_hit", "snow_burst4")),
      "Snow Throw's own pictures, from the file")
dome = route("POKEATHLON_DOME", "NATIONAL_PARK")
_door = next(o for o in g.loader.area_data["STORY_PROGRESSION"]["POKEATHLON_DOME"]["explore_options"] if o.get("door") == "dome")
_pa.event(dome, _door["event"], [], lambda ls: None)
g.current_state.pick("skill")
for _k in (0, 1, 2):
    g.current_state.pick(_k)
_run = g.current_state
check(isinstance(_run, _pe.AthlonState) and _run.order == ["snow", "goal", "pennant"] and
      {t["leader"] for t in _run.teams[1:]} <= {_pa.rivals()["teams"][k]["name"] for k in range(10, 15)},
      f"the reception runs the Skill Course: Snow Throw, Goal Roll, Pennant Capture, against its own teams ({[t['name'] for t in _run.teams[1:]]})")
_st = _pe.SnowThrow(_run, _r29.Random(1))
_me = _st.mine(0)
_st.tap((_me["x"], _me["y"] - 24))
for _i in range(30):
    _st.step(1 / 30)
_st.tap((_me["x"], _me["y"] - 24))
for _i in range(30):
    _st.step(1 / 30)
check(_me["ball"] == 2, "Snow Throw: a tap packs a snowball, another a bigger one")
_st.balls.clear()
_st.rng.gauss = lambda mu, sd: 0.0
for _o in _st.p:
    _o["cd"] = 99.0
_foe = _st.p[3]
_st.throw(_me, _foe["x"], _foe["y"] - 24)
_h0, _f0 = _st.hits[0], _foe["fat"]
for _i in range(30):
    _st.step(1 / 30)
check(_st.hits[0] >= _h0 + 1 and _foe["fat"] > _f0, f"...thrown at another team's Pokemon: a hit, and it tires ({_st.hits[0]} hits, {_foe['fat']:.0f})")
_st2 = _pe.SnowThrow(_run, _r29.Random(2))
_a, _b = _st2.mine(0), _st2.p[3]
_a["ball"] = _b["ball"] = 1
for _o in _st2.p:
    _o["cd"] = 99.0   # (the rest hold their fire)
_st2.rng.gauss = lambda mu, sd: 0.0   # (dead straight, to meet midway)
_st2.throw(_a, _b["x"], _b["y"] - 24); _st2.throw(_b, _a["x"], _a["y"] - 24)
for _i in range(30):
    _st2.step(1 / 30)
check(_st2.hits[0] + _st2.hits[1] == 0 and not _st2.balls, "...two snowballs that meet break each other")
_st = _pe.SnowThrow(_run, _r29.Random(3))
for _i in range(900):
    _st.autoplay(); _st.step(1 / 30)
_run.ev, _run.phase = _st, "play"; _run.draw(); _pg.image.save(g.screen, "dev/checks/out/athlon_snow.png")
while not _st.done:
    _st.autoplay(); _st.step(1 / 30)
check(all(_st.hits) and _st.points[0] == min(200, _st.hits[0] * 3) and 15 <= _st.hits[0] <= 90,
      f"...a minute of it: 3 points a hit ({_st.hits}, points {_st.points})")
_run = _pe.AthlonState(g, dome, "skill", story.player_team[:3], rng=_r29.Random(7))
_place, _ln = _run.play_all()
check(story.story_flags["athlon_records"]["skill"] == _run.teams[0]["total"] and len(_run.teams[0]["events"]) == 3,
      f"the whole Skill Course to the end: place {_place}, the course record ({_ln[:4]})")

print("30) the Pokeathlon's Stamina Course (12-14, HGSS: Ring Drop on SoulSilver's own arena; Bulbapedia's rules)")
import random as _r30
import os as _os30
import pygame as _pg
from src.world import pokeathlon as _pa
from src.states.systems import pokeathlon_events as _pe
johto(badges=3)
for _k in [k for k in story.story_flags if k.startswith("athlon_")]:
    story.story_flags.pop(_k, None)
story.player_team = [mk(195), mk(80), mk(217), mk(25)]   # (Quagsire, Slowbro, Ursaring)
check(all(_os30.path.isfile(_os30.path.join(_pe.ART_DIR, n + ".png")) for n in ("ring_arena", "ring_wave_r", "ring_switch", "ring_flag1")),
      "Ring Drop's own pictures, from the file")
dome = route("POKEATHLON_DOME", "NATIONAL_PARK")
_door = next(o for o in g.loader.area_data["STORY_PROGRESSION"]["POKEATHLON_DOME"]["explore_options"] if o.get("door") == "dome")
_pa.event(dome, _door["event"], [], lambda ls: None)
g.current_state.pick("stamina")
for _k in (0, 1, 2):
    g.current_state.pick(_k)
_run = g.current_state
_run.stars = [[{s: _pa.species_stars(m.id)[s][0] for s in _pa.STATS} for m in t["mons"]] for t in _run.teams]   # (the species' usual stars: the day's would make it change)
check(isinstance(_run, _pe.AthlonState) and _run.order == ["ring", "relay", "block"] and
      {t["leader"] for t in _run.teams[1:]} <= {_pa.rivals()["teams"][k]["name"] for k in range(15, 20)},
      f"the reception runs the Stamina Course: Ring Drop, Relay Run, Block Smash, against its own teams ({[t['name'] for t in _run.teams[1:]]})")
_rd = _pe.RingDrop(_run, _r30.Random(1))
_me, _o = _rd.tm[0], _rd.tm[1]
for _t in _rd.tm:
    _t["cd"] = 99.0; _t["safe"] = 0.0
_me["u"], _me["v"] = 0.5, 0.5
_o["u"], _o["v"] = 0.7, 0.5
_rd.tackle(_me, 1, 0)
for _i in range(20):
    _rd.step(1 / 30)
check(_me["score"] == 1 and _o["fat"][0] > 0 and _o["u"] > 0.75, f"Ring Drop: a tackle that lands: a point, and they're pushed back ({_me['score']}, {_o['u']:.2f})")
_o["u"], _o["v"], _o["vu"], _o["vv"] = 0.95, 0.5, 0.0, 0.0
_me["u"], _me["v"], _me["vu"], _me["vv"] = 0.75, 0.5, 0.0, 0.0
_rd.tackle(_me, 1, 0)
for _i in range(30):
    _rd.step(1 / 30)
check(_me["score"] == 12 and _o["a"] == 1 and _rd.misses[1][0], f"...off the ring: 10 more, and their next comes in ({_me['score']})")
_me["u"], _me["v"] = 0.9, 0.5
_rd.tackle(_me, 1, 0)
_s0 = _me["score"]
for _i in range(30):
    _rd.step(1 / 30)
check(_me["score"] == max(0, _s0 - 10) and _me["a"] == 1, "...off the ring by itself: 10 off")
_t2 = _rd.tm[2]
_t2["u"], _t2["v"], _t2["vu"], _t2["vv"], _t2["safe"] = 0.4, 0.4, 0.0, 0.0, 0.0
_me["u"], _me["v"], _me["vu"], _me["vv"], _me["safe"] = 0.42, 0.42, 0.0, 0.0, 0.0
_s0 = _me["score"]
_rd.jump(_me)
for _i in range(20):
    _rd.step(1 / 30)
check(_me["score"] == _s0 + 2, "...a jump that lands on one: 2 points")
_me["u"], _me["v"] = 0.5, 0.5
_rd.switch(_me)
_a0 = _me["a"]
_me["u"], _me["v"], _me["vu"], _me["vv"] = 0.1, 0.1, 0.0, 0.0
_rd.switch(_me)
check(_me["a"] == (_a0 + 1) % 3, "...SWITCH only at your corner")
_rd = _pe.RingDrop(_run, _r30.Random(3))
for _i in range(900):
    _rd.autoplay(); _rd.step(1 / 30)
_run.ev, _run.phase = _rd, "play"; _run.draw(); _pg.image.save(g.screen, "dev/checks/out/athlon_ring.png")
while not _rd.done:
    _rd.autoplay(); _rd.step(1 / 30)
check(all(t["score"] for t in _rd.tm) and _rd.points[0] == min(200, int(_rd.tm[0]["score"] * 1.5)),
      f"...a minute of it: 1.5 points a point ({[t['score'] for t in _rd.tm]}, points {_rd.points})")
_run = _pe.AthlonState(g, dome, "stamina", story.player_team[:3], rng=_r30.Random(7))
_place, _ln = _run.play_all()
check(story.story_flags["athlon_records"]["stamina"] == _run.teams[0]["total"] and len(_run.teams[0]["events"]) == 3,
      f"the whole Stamina Course to the end: place {_place}, the course record ({_ln[:4]})")

print("31) the Pokeathlon's Jump Course (12-14, HGSS: Lamp Jump and Disc Catch on SoulSilver's own art; Bulbapedia's rules)")
import random as _r31
import os as _os31
import pygame as _pg
from src.world import pokeathlon as _pa
from src.states.systems import pokeathlon_events as _pe
johto(badges=3)
for _k in [k for k in story.story_flags if k.startswith("athlon_")]:
    story.story_flags.pop(_k, None)
story.player_team = [mk(123), mk(25), mk(166), mk(22)]   # (Scyther, Pikachu, Ledian)
check(all(_os31.path.isfile(_os31.path.join(_pe.ART_DIR, n + ".png")) for n in
          ("lamp_top", "lamp_forest", "lamp_lamp_yellow", "lamp_lamp_out", "disc_pier", "disc_disc", "circle_c1", "circle_rim")),
      "Lamp Jump's, Disc Catch's and Circle Push's own pictures, from the file")
dome = route("POKEATHLON_DOME", "NATIONAL_PARK")
_door = next(o for o in g.loader.area_data["STORY_PROGRESSION"]["POKEATHLON_DOME"]["explore_options"] if o.get("door") == "dome")
_pa.event(dome, _door["event"], [], lambda ls: None)
g.current_state.pick("jump")
for _k in (0, 1, 2):
    g.current_state.pick(_k)
_run = g.current_state
_run.stars[0] = [{s: _pa.species_stars(m.id)[s][0] for s in _pa.STATS} for m in _run.teams[0]["mons"]]   # (the species' usual stars: a Nature's swing for the day would make it change)
check(isinstance(_run, _pe.AthlonState) and _run.order == ["lamp", "disc", "hurdle"] and set(_pa.BUILT) == set(_pa.COURSES) and
      {t["leader"] for t in _run.teams[1:]} <= {_pa.rivals()["teams"][k]["name"] for k in range(20, 25)},
      f"the reception runs the Jump Course - every course open now - against its own teams ({[t['name'] for t in _run.teams[1:]]})")
# Lamp Jump
_lj = _pe.LampJump(_run, _r31.Random(1))
check(len(_lj.LAMPS) == 29 and all(len(fl["lit"]) == 25 for fl in _lj.f), "Lamp Jump: 29 lamps, 25 lit")
_fl = _lj.f[0]
_fl["lit"] = set(range(29))
_m = _fl["m"][0]; _m["x"] = _m["tx"] = 28.0
for _t in _lj.f[0]["m"][1:]:
    _t["x"] = _t["tx"] = 200.0
_fl["m"][2]["x"] = _fl["m"][2]["tx"] = 240.0
for _o in _lj.f[1:]:
    for _t in _o["m"]:
        _t["cd"] = 99.0
_lj.launch(0, 0)
for _i in range(90):
    _lj.step(1 / 30)
_n = 29 - len(_fl["lit"])
check(_n >= 2 and _fl["score"] == sum(min(5, k) for k in range(1, _n + 1)), f"...a jump up a column: each lamp 1 more than the last, 5 at most ({_n} lamps, {_fl['score']} points)")
_lj = _pe.LampJump(_run, _r31.Random(2))
_a, _b = _lj.f[0]["m"][0], _lj.f[0]["m"][1]
_b["x"] = _b["tx"] = _a["x"] + 5
_lj.launch(0, 0)
for _i in range(6):
    _lj.step(1 / 30)
check(_a["stun"] > 0 and _b["stun"] > 0 and _lj.misses[0][0], "...two of yours bumping: both stunned (a miss)")
_lj = _pe.LampJump(_run, _r31.Random(3))
for _i in range(900):
    _lj.autoplay(); _lj.step(1 / 30)
_run.ev, _run.phase = _lj, "play"; _run.draw(); _pg.image.save(g.screen, "dev/checks/out/athlon_lamp.png")
while not _lj.done:
    _lj.autoplay(); _lj.step(1 / 30)
check(all(fl["score"] for fl in _lj.f) and _lj.points[0] == min(200, int(_lj.f[0]["score"] / 3.5)),
      f"...a minute of it: a point each 3.5 ({[fl['score'] for fl in _lj.f]}, points {_lj.points})")
# Disc Catch
_dc = _pe.DiscCatch(_run, _r31.Random(4))
check([_dc.zone(*_dc.at(121, y)) for y in (30, 90, 130, 160)] == [1, 2, 3, 5], "Disc Catch: the pier's bands, 1, 2, 3, 5 towards the front")
_me = _dc.mine(0)
for _m in _dc.b:
    _m["x"], _m["y"] = _dc.at(20 + 18 * (_dc.b.index(_m)), 20)   # (all out of the way, at the far end)
    _m["tx"], _m["ty"] = _m["x"], _m["y"]
_me["x"], _me["y"] = _dc.at(121, 160); _me["tx"], _me["ty"] = _me["x"], _me["y"]
_dc.next_disc = 99.0
_dc.discs = [{"x": _me["x"], "y": _me["y"] - 80, "vx": 0.0, "vy": 200.0}]
for _i in range(6):
    _dc.step(1 / 30)
_dc.jump(_me)
for _i in range(10):
    _dc.step(1 / 30)
check(_dc.got[0] == 5 and not _dc.discs, f"...a disc caught in a jump at the front: 5 points ({_dc.got})")
_me["tx"], _me["ty"] = _dc.PIER.x - 60, _me["y"]
for _i in range(300):
    _dc.step(1 / 30)
    if _me["out"]:
        break
check(_me["out"] and _dc.misses[0][0], "...off the pier, into the water (a miss)")
for _i in range(100):
    _dc.step(1 / 30)
check(not _me["out"] and (_me["x"], _me["y"]) == _me["home"], "...back at its own spot 3 s later")
_dc = _pe.DiscCatch(_run, _r31.Random(5))
for _i in range(900):
    _dc.autoplay(); _dc.step(1 / 30)
_run.ev = _dc; _run.draw(); _pg.image.save(g.screen, "dev/checks/out/athlon_disc.png")
while not _dc.done:
    _dc.autoplay(); _dc.step(1 / 30)
check(all(_dc.got) and _dc.points[0] == min(200, int(30 + 120 * _dc.got[0] / (12.5 + _dc.got[0]))),
      f"...a minute of it: 30 + 120 x score / (12.5 + score) ({_dc.got}, points {_dc.points})")
_cp = _pe.CirclePush(_run, _r31.Random(6))
for _i in range(200):
    _cp.autoplay(); _cp.step(1 / 30)
_run.ev = _cp; _run.draw(); _pg.image.save(g.screen, "dev/checks/out/athlon_circle.png")
_run = _pe.AthlonState(g, dome, "jump", story.player_team[:3], rng=_r31.Random(7))
_place, _ln = _run.play_all()
check(story.story_flags["athlon_records"]["jump"] == _run.teams[0]["total"] and len(_run.teams[0]["events"]) == 3,
      f"the whole Jump Course to the end: place {_place}, the course record ({_ln[:4]})")

print("32) the Pokeathlon Dome's counters (12-14, HGSS: SoulSilver's own shop lists and Data Cards; Bulbapedia's Aprijuice and star rules)")
import random as _r32
import datetime as _dt32
from src.world import pokeathlon as _pa
from src.world import pokeathlon_dome as _dm
from src.states.systems import pokeathlon_events as _pe
johto(badges=3)
_f = story.story_flags
for _k in [k for k in _f if k.startswith("athlon_") or k == "apriblender"]:
    _f.pop(_k, None)
_f.pop("unlocked_national_dex", None)
_sd = _dm.data()
check(all(len(d["always"]) == 6 and len(d["national_dex"]) == 6 for d in _sd["shop"].values()) and
      _sd["shop"]["monday"]["always"][0] == ["RED_APRICORN", 200] and ["KINGS_ROCK", 3000] in _sd["shop"]["sunday"]["always"] and
      ["THUNDER_STONE", 2500] in _sd["shop"]["thursday"]["always"],
      "the Athlete Shop's week from the file: six prizes a day, six more with the National Pokedex (Monday: Red Apricorn, 200)")
check([len(s) for s in _sd["cards"]] == [6, 6, 6, 6, 3] and _sd["cards"][4][2] == [27, 9999] and
      _sd["vending"] == [["FRESH_WATER", 200, 50], ["SODA_POP", 300, 80], ["LEMONADE", 350, 100]],
      "...the 27 Data Cards in five sets (Card 27: 9,999 points), the vending machine's money and point prices")
# the stars: Bulbapedia's formula
check([_pa.to_stars(v) for v in (14, 15, 39, 40, 80, 120, -15, -40)] == [0, 1, 1, 2, 3, 4, -1, -2], "stars from the day's score: Bulbapedia's table")
_jf = _pa.juice_factor({"flav": [30, 10, 0, 0, 0], "mild": 0})
check(_jf["power"] == 55 and _jf["stamina"] == 15 and _jf["speed"] == -40 and _jf["skill"] == 0,
      f"an Aprijuice: strongest x1.5 + 10, next x1.5, the weakest minus the two ({_jf})")
check(_pa.juice_factor({"flav": [30, 10, 0, 0, 0], "mild": 255})["speed"] == -4, "...a mild one (255) takes only a tenth off")
# the Apriblender
_f["apriblender"] = None; _f.pop("apriblender")
story.inventory["APRICORN_BOX"] = 1
_b = _dm.blender(story)
_b["mixing"], _b["steps"] = ["RED_APRICORN"] * 5, 0
check(_dm.on_travel(g) == [] and _b["mixing"], "the Apriblender: five Red Apricorns in, still mixing after one trip")
for _i in range(3):
    _ln = _dm.on_travel(g)
check(_ln and _b["flav"] == [20, 0, 0, 0, 0] and _b["uses"] == 3, f"...100 steps on (four trips): spicy 20, for three Pokemon ({_b})")
_j = {"flav": [0] * 5, "mild": 50}
_dm.mix(_j, "BLK_APRICORN", _r32.Random(1)); _dm.mix(_j, "WHT_APRICORN")
check(_j["flav"] == [0, 0, 0, 0, 0], f"...a Black Apricorn: +2 to every flavour; a White one -2 to all ({_j})")
_j = {"flav": [20, 20, 0, 0, 0], "mild": 50}
_dm.mix(_j, "BLU_APRICORN")
check(_j["flav"][2] == 4 and _j["mild"] == 40, f"...raising a flavour that isn't one of the two strongest: 10 less mild ({_j})")
_j = {"flav": [63, 37, 0, 0, 0], "mild": 0}
_dm.mix(_j, "BLU_APRICORN")
check(sum(_j["flav"]) == 100 and _j["flav"][2] == 4 and _j["flav"][0] == 59, f"...past 100: the strongest flavour not raised is cut back ({_j})")
_pk = mk(25); _pk.nature = "BASHFUL"; _pk.__dict__.pop("aprijuice", None)
_day = _dt32.date(2026, 12, 14)
_before = _pa.stars(_pk, _day)
_lines = _dm.feed(story, _pk)
_after = _pa.stars(_pk, _day)
check(_pk.__dict__["aprijuice"]["flav"][0] == 20 and _b["uses"] == 2 and _after["power"] >= _before["power"],
      f"...a Pikachu drinks it, two left: its Power goes up ({_before['power']} -> {_after['power']} stars)")
_with = _pa.score_of(_pk, "power", _day)
_jj = _pk.__dict__.pop("aprijuice")
_without = _pa.score_of(_pk, "power", _day)
_pk.__dict__["aprijuice"] = _jj
check(_with - _without == 40, f"...exactly floor(20 x 1.5) + 10 more on Power ({_without} -> {_with})")
# Athlete Points from the score; the Supreme Cup's 300
_teams = [{"name": "You", "mons": [mk(25)] * 3, "events": [100, 100, 100], "misses": [False] * 3},
          {"name": "A", "mons": [mk(25)] * 3, "events": [10, 10, 10], "misses": [True] * 3}]
_f["athlon_points"] = 0
_place, _ln = _pa.finish(g, "speed", [dict(t) for t in _teams])
_tot = 300 + _pa.challenge_bonus([mk(25)] * 3) + 30
check(_place == 1 and _f["athlon_points"] == _tot + 100, f"your score becomes Athlete Points, +100 for a win ({_f['athlon_points']})")
_place, _ln = _pa.finish(g, "speed", [dict(t) for t in _teams], supreme=True)
check(_f["athlon_points"] == 2 * _tot + 400, "...+300 in the Supreme Cup")
_lose = [dict(_teams[1], name="You"), dict(_teams[0], name="A")]
_p0 = _f["athlon_points"]
_place, _ln = _pa.finish(g, "speed", _lose)
check(_place == 2 and _f["athlon_points"] == _p0 + _lose[0]["total"] and _f["athlon_losses"] == 1, "...and even last place's score counts")
# the Athlete Shop
_f["athlon_points"] = 5000
_mon = _dt32.date(2026, 12, 14)
from src.states.systems import pokedex as _pdx
_real_nd = _pdx.has_national_dex
_pdx.has_national_dex = lambda st: bool(st.story_flags.get("unlocked_national_dex"))   # (the test save has two regional Pokedexes)
check(len(_dm.todays_prizes(story, _mon)) == 6 and _dm.todays_prizes(story, _mon)[0] == ("RED_APRICORN", 200), "the Athlete Shop on a Monday: its six")
_red = story.inventory.get("RED_APRICORN", 0)
_ln1 = _dm.buy_prize(story, 0, _mon); _ln2 = _dm.buy_prize(story, 0, _mon)
check(story.inventory["RED_APRICORN"] == _red + 1 and _f["athlon_points"] == 4800 and "sold out" in _ln2[0],
      "...a prize for its points, once a day")
_dm.buy_prize(story, 0, _mon + _dt32.timedelta(days=7))
check(story.inventory["RED_APRICORN"] == _red + 2, "...and again next Monday")
_f["unlocked_national_dex"] = True
check(len(_dm.todays_prizes(story, _mon)) == 12 and _dm.todays_prizes(story, _mon)[7] == ("KINGS_ROCK", 3000), "...twelve with the National Pokedex")
_f.pop("unlocked_national_dex", None)
_pdx.has_national_dex = _real_nd
# the vending machine
_money = story.money = 1000
_ln = _dm.buy_drink(story, 1, False); _ln2 = _dm.buy_drink(story, 2, True)
check(story.money == 700 and _f["athlon_points"] == 4500 and "Clang" in _ln[0], "the vending machine: Soda Pop for $300, Lemonade for 100 points")
# Data Cards
_f["athlon_points"] = 20000
_left, _why = _dm.card_on_sale(story, _mon)
for _c, _p in _left:
    _dm.buy_card(story, _c, _mon)
_l2, _w2 = _dm.card_on_sale(story, _mon)
_l3, _w3 = _dm.card_on_sale(story, _mon + _dt32.timedelta(days=1))
check([c for c, _p in _left] == [1, 2, 3, 4, 5, 6] and _f["athlon_points"] == 20000 - 4000 and _w2 == "later" and
      [c for c, _p in _l3] == [7, 8, 9, 10, 11, 12], "Data Cards: the first six; then sold out till tomorrow, when the next six come")
_f["athlon_tally"] = {"dash": 1000, "jump": 12, "time": 3725}
check(_dm.card_value(story, 3) == "1000" and _dm.card_value(story, 1) == str(_f.get("athlon_wins", 0)) and _dm.card_value(story, 27) == "1:02:05",
      "...the monitor: what each card counts")
# the jogger
_rc = story.inventory.get("RARE_CANDY", 0)
said.clear()
_dm.jogger(type("S", (), {"game": g})(), lambda ls: said.extend(ls))
check(story.inventory["RARE_CANDY"] == _rc + 3 and _f.get("athlon_jogger_candy"), "the jogger outside: 1,000 dashes, three Rare Candies")
# the Supreme Cup
_pdx.has_national_dex = lambda st: bool(st.story_flags.get("unlocked_national_dex"))
check(not _pa.supreme_open(story), "the Supreme Cup: shut before the National Pokedex and the ten records")
_f["unlocked_national_dex"] = True
_f["athlon_event_best"] = {k: (v - 1 if k == "hurdle" else v + 1) for k, v in _pa.FIRST_RECORDS.items()}
_f["athlon_event_best"]["goal"] = 3
check(not _pa.supreme_open(story) and len(_pa.records_beaten(story)) == 9, "...a record tied isn't beaten")
_f["athlon_event_best"]["goal"] = 4
check(_pa.supreme_open(story), "...open with all ten beaten")
_pdx.has_national_dex = _real_nd
story.player_team = [mk(123), mk(25), mk(166), mk(22)]
_run = _pe.AthlonState(g, route("POKEATHLON_DOME", "NATIONAL_PARK"), "jump", story.player_team[:3], rng=_r32.Random(3), supreme=True)
_rv = _pa.rivals()
_sup = {_rv["teams"][_rv["courses"]["jump"] * _rv["per_course"] + _rv["supreme"] + k]["name"] for k in range(_rv["per_course"])}
check({t["leader"] for t in _run.teams[1:]} <= _sup, f"...its own harder teams ({[t['name'] for t in _run.teams[1:]]})")
_f["athlon_tally"] = {}
_place, _ln = _run.play_all()
_t = _f["athlon_tally"]
check(_t.get("jump", 0) > 0 and _t.get("time", 0) >= 120 and _t.get("event_won", 0) + _t.get("event_lost", 0) == 3 and
      set(_f["athlon_event_best"]) >= {"lamp", "disc", "hurdle"},
      f"a course counts for the Data Cards: jumps, time, events won and lost ({_t})")
# the stand and the reception
story.inventory["APRICORN_BOX"] = 0
_f.pop("apriblender", None)
said.clear()
_dm.stand(type("S", (), {"game": g})(), lambda ls: said.extend(ls))
check("apriblender" not in _f and any("carry" in l for l in said), "the Aprijuice stand: no Apricorn Box, no Apriblender")
story.inventory["APRICORN_BOX"] = 1
said.clear()
_dm.stand(type("S", (), {"game": g})(), lambda ls: said.extend(ls))
check("apriblender" in _f and any("Apriblender" in l for l in said), "...with it: the Apriblender")
dome = route("POKEATHLON_DOME", "NATIONAL_PARK")
_door = next(o for o in g.loader.area_data["STORY_PROGRESSION"]["POKEATHLON_DOME"]["explore_options"] if o.get("door") == "dome")
_pa.event(dome, _door["event"], [], lambda ls: None)
_rows = [v for _l, v in getattr(g.current_state, "choices", [])]
g.current_state.pick("shop")
check({"shop", "vending", "cards", "monitor"} <= set(_rows) and "ATHLETE SHOP" in str(getattr(g.current_state, "title", "")),
      f"the reception: the courses, the Athlete Shop, the vending machine, the Data Cards and the monitor ({getattr(g.current_state, 'title', '')})")
frames(2); pygame.image.save(g.screen, "dev/checks/out/athlon_shop.png")
print(f"##### {fails} failures")
