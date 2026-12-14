# Every species in one playthrough: Hoenn's Safari Zone, Togepi Egg, DexNav (G4: search levels, chains; ORAS's levels), Birch's other starters (split from canon_species 11-23).
#   bash dev/checks/run.sh canon_species_hoenn
exec(open("dev/checks/canon_species_lib.py", encoding="utf-8").read())

print("5) Hoenn: the Safari Zone's water and rocks; Lavaridge's Togepi Egg")
sz = _P["HOENN_SAFARI_ZONE"]
check(sz.get("can_fish") and {"194", "195", "183", "54"} <= set(_AD[sz["surf_pool_percentages"]])
      and "213" in _AD[sz["rock_smash_pool_percentages"]] and _AD.get("HOENN_SAFARI_ZONE_SUPER_ROD_PERCENTAGES"),
      "Safari Zone: Emerald's Surf (Wooper, Quagsire, Marill, Psyduck), rods and Rock Smash (Shuckle)")
lady = next(p for p in _TM["LAVARIDGE_TOWN"]["people"] if isinstance(p, dict) and p.get("text") == "Egg lady")
story.enter_region("HOENN")
for f in ("got_lavaridge_egg", "got_lavaridge_togepi_egg", "cave_of_origin_cleared"):
    story.story_flags.pop(f, None)
story.player_team = [mk(25)]
ok = lambda c: (len(story.player_team) < 6) if c == "party_room" else bool(story.story_flags.get(c))
_run_story_event(st, lady["event"], ok, lambda ls: None)
first = [p.id for p in story.player_team][-1] == 360
_run_story_event(st, lady["event"], ok, lambda ls: None)
not_yet = len(story.player_team) == 2
story.story_flags["cave_of_origin_cleared"] = True
_run_story_event(st, lady["event"], ok, lambda ls: None)
check(first and not_yet and len(story.player_team) == 3 and story.player_team[-1].id == 175,
      "Lavaridge's Egg lady: Wynaut's Egg first, Togepi's once Sootopolis's crisis is over (ORAS)")

print("6) Hoenn's DexNav (ORAS, G4 12-13): hidden Pokemon from the start, search levels, chains, sneaking; ORAS's wild levels")
from src.world import dexnav as _dn, levels as _lv
story.enter_region("HOENN")
story.inventory["POKE_NAV"] = 1
story.story_flags.pop("dexnav", None)
for f in ("cave_of_origin_cleared", "beat_hoenn_champion"):
    story.story_flags.pop(f, None)
_b0 = list(story.badges.get("HOENN") or [])
story.badges["HOENN"] = []
check(set(_dn.pool(g, "HOENN_ROUTE_101")) == {"261", "263", "265"} and _dn.pool(g, "HOENN_ROUTE_124", "surf", mobile=True) == {},
      f"from the start: Route 101's own Pokemon hide in its grass ({sorted(_dn.pool(g, 'HOENN_ROUTE_101'))}); none on the water yet")
story.badges["HOENN"] = ["STONE", "KNUCKLE", "DYNAMO", "HEAT", "BALANCE"]
check(set(_dn.pool(g, "HOENN_ROUTE_124", "surf", mobile=True)) == {"72", "73", "279"},
      "with the Balance Badge: on the water and caves' floors too (Route 124: Tentacool, Tentacruel, Pelipper)")
story.story_flags["cave_of_origin_cleared"] = True
sz_pool, r101 = _dn.pool(g, "HOENN_SAFARI_ZONE"), _dn.pool(g, "HOENN_ROUTE_101")
check({"14", "17"} <= set(sz_pool) and not {"506", "540", "570"} & set(r101) and "427" not in sz_pool,
      f"after Groudon/Kyogre: the Gen 1-3 DexNav-only ones (Safari: Kakuna, Pidgeotto), not yet Buneary or the Unova ones")
story.story_flags["beat_hoenn_champion"] = True
check("427" in _dn.pool(g, "HOENN_SAFARI_ZONE") and {"506", "540", "570"} <= set(_dn.pool(g, "HOENN_ROUTE_101"))
      and "594" in _dn.pool(g, "HOENN_ROUTE_124", "surf", mobile=True), "as Champion: the later ones too (Buneary; Lillipup, Sewaddle, Zorua; Alomomola surfing)")
_all = set()
for _k, _a in _P.items():
    for _f in ("dexnav_pool_percentages", "dexnav_surf_pool_percentages"):
        if isinstance(_a, dict) and _a.get(_f):
            _all |= set(_AD[_a[_f]])
check(len(_all) >= 57 and {"133", "443", "610", "633", "707"} <= _all, f"ORAS's hidden species, all placed ({len(_all)}: Eevee, Gible, Axew, Deino, Klefki...)")
for f in ("cave_of_origin_cleared", "beat_hoenn_champion"):
    story.story_flags.pop(f, None)
# ORAS's levels, slot by slot (h_g4_wild_levels.py)
_l = [_lv.slot_level(g, "HOENN_ROUTE_101", 261, "land") for _ in range(20)] + [_lv.slot_level(g, "HOENN_ROUTE_102", 129, "old") for _ in range(40)]
_wl = sum(1 for _a in _P.values() if isinstance(_a, dict) and (_a.get("wild_levels") or {}).get("kinds"))
check(set(_l[:20]) == {2} and set(_l[20:]) <= {10, 15} and _wl >= 60 and _P["HOENN_ROUTE_124"].get("floor_levels") == {"1": [25, 35]},
      f"ORAS's own levels: Route 101's Poochyena Lv 2, Route 102's Old Rod Magikarp Lv 10 / 15, Route 124's seabed 25-35 ({_wl} areas)")


class _Always:
    @staticmethod
    def random():
        return 0.0

    @staticmethod
    def choice(s):
        return s[0]

    @staticmethod
    def choices(a, weights=None):
        return [a[0]]

    @staticmethod
    def randrange(n):
        return 0

    @staticmethod
    def shuffle(s):
        return None


class _Never(_Always):
    @staticmethod
    def random():
        return 0.99

    @staticmethod
    def randrange(n):
        return n - 1


# search levels: what a hidden Pokemon may bring (ORAS's table)
p0, i0 = _dn.make(g, "HOENN_ROUTE_101", 263, 1, rng=_Never)
check(p0 and not i0.get("egg_move") and not i0.get("hidden_ability") and i0["stars"] == 0 and not p0.is_shiny and p0.level == 2,
      f"Search Level 0, no luck: a plain Zigzagoon, Lv {getattr(p0, 'level', None)} (ORAS's)")
_dn.seen(g, 263, 120)
p1, i1 = _dn.make(g, "HOENN_ROUTE_101", 263, 1, rng=_Always)
check(_dn.search_level(story, 263) == 120 and i1.get("egg_move") and p1.preset_moves == [i1["egg_move"]] and i1.get("hidden_ability")
      and p1.ability_slot == 2 and i1["stars"] == 3 and sum(1 for v in p1.ivs.values() if v == 31) >= 5 and p1.is_shiny and i1["boost"]
      and p1.level == 12, f"Search Level 120, every roll: egg move first ({i1.get('egg_move')}), Hidden Ability, 3 stars, shiny, boosted to Lv {p1.level}")
check("Hidden Ability!" in _dn.details(g, p1, i1) and "***!" in _dn.details(g, p1, i1), f"...and the DexNav says so as you near it ({_dn.details(g, p1, i1)})")
p5, i5 = _dn.make(g, "HOENN_ROUTE_101", 263, 5, rng=_Never)
p25, i25 = _dn.make(g, "HOENN_ROUTE_101", 263, 25, rng=_Never)
check(i5["boost"] and p5.level == 2 + 1 + 10 and not i25["boost"] is False and p25.level == 2 + 5 + 10,
      f"a chain: +1 level every five, the boost every fifth (+10): 5th Lv {p5.level}, 25th Lv {p25.level}")
# on the map: it hides, you sneak up, the chain grows
st = open_route("HOENN_ROUTE_101", "LITTLEROOT_TOWN")
grass = [(x, y) for y in range(st.run.floor.h) for x in range(st.run.floor.w) if st.run.floor.tile(x, y) == _core.GRASS and st.run.floor.walkable(x, y)]
st.run.player = grass[len(grass) // 2]
st.run.floor.movers = [m for m in st.run.floor.movers if m.kind != "wild"]
story.story_flags.pop("dexnav", None)
st._dexnav = None
_dn.on_step(st, _Always)
spot = (st._dexnav or {}).get("spot")
st.run.player = spot if spot else st.run.player
met = _dn.on_step(st) if spot else False
check(spot and met and st.encounter is not None and st.encounter.payload.id in (261, 263, 265) and st.encounter.payload._dexnav,
      f"on Route 101: a tail in the grass nearby {spot}; creep onto it and the hidden Pokemon is there ({getattr(getattr(st.encounter, 'payload', None), 'name', None)})")
_dn.ended(g, st.encounter.payload, "won")
_c1 = _dn.chain(story)
st.encounter = None
st._dexnav = None
_dn.on_step(st, _Always)
spot = (st._dexnav or {}).get("spot")
import src.states.overworld.dungeon as _dgm
_run0 = _dgm.running
_dgm.running = lambda: True
st.run.player = (spot[0] + 2, spot[1] + 1) if spot else st.run.player
_dn.on_step(st)
_dgm.running = _run0
check(_c1 == 1 and spot and not st._dexnav.get("spot") and _dn.chain(story) == 0,
      "beaten: the chain is 1; the next one, run at it (Shift) within 4 tiles and it flees - the chain breaks")
story.inventory.pop("POKE_NAV", None)
st._dexnav = None
_dn.on_step(st, _Always)
check(not (st._dexnav or {}).get("spot"), "...and nothing without the DexNav")
story.badges["HOENN"] = _b0
story.story_flags.pop("dexnav", None)
for f in ("cave_of_origin_cleared", "beat_hoenn_champion"):   # (as the section before G4 left them)
    story.story_flags[f] = True

print("7) Professor Birch's other starters on Route 101 (ORAS), one from each region")
bi = next(p for p in _TM["HOENN_ROUTE_101"]["people"] if isinstance(p, dict) and p.get("text") == "Professor Birch")
for f in [k for k in story.story_flags if k.startswith("hoenn_birch_")] + ["delta_episode_cleared", "hall_of_fame_twice_hoenn"]:
    story.story_flags.pop(f, None)
story.player_team = [mk(25)]
okc = lambda c: (len(story.player_team) < 6) if c == "party_room" else bool(story.story_flags.get(c))


def birch_pick(value):
    _run_story_event(st, bi["event"], okc, lambda ls: None)
    for _ in range(60):
        if type(g.current_state).__name__ == "PickListState":
            break
        cur = g.current_state
        if getattr(cur, "dialogue_box", None) is not None and getattr(cur.dialogue_box, "visible", False):
            cur.dialogue_box.advance()
        frames()
    if type(g.current_state).__name__ == "PickListState":
        g.current_state.pick(value)
        g.change_state(st)
        return True
    g.change_state(st)
    return False


got = [birch_pick(155)]
check(got[0] and story.player_team[-1].id == 155 and bi["condition"] == "beat_hoenn_champion",
      "after the Hall of Fame: one Johto starter of your choice (Cyndaquil)")
check(not birch_pick(498), "...the Unova ones wait for the Delta Episode")
story.story_flags["delta_episode_cleared"] = True
check(birch_pick(501) and story.player_team[-1].id == 501, "after the Delta Episode: one Unova starter (Oshawott)")
check(not birch_pick(387), "...Sinnoh's wait for a second Hall of Fame")
story.story_flags["hall_of_fame_twice_hoenn"] = True
check(birch_pick(387) and story.player_team[-1].id == 387 and not birch_pick(390),
      "after the second: one Sinnoh starter (Turtwig), and that's all - one from each")
story.player_team = [mk(25)]


print("12) Emerald's mass outbreaks, told on TV, after the Hall of Fame (main M6, 11-24)")
from src.world import swarms as _sw
check(_sw.SWARMS["HOENN"] == {"HOENN_ROUTE_102": 273, "HOENN_ROUTE_114": 274, "HOENN_ROUTE_116": 300,
                              "HOENN_ROUTE_117": 273, "HOENN_ROUTE_120": 273},
      "Emerald's five: Seedot on Routes 102, 117 and 120, Nuzleaf on 114, Skitty on 116")
story.enter_region("HOENN")
_fl = dict(story.story_flags)
story.story_flags.pop("unlocked_national_dex", None)
check(_sw.today(story, "HOENN") is None and _sw.news(g, "HOENN") is None, "...none before the Hall of Fame (the National Pokedex)")
story.story_flags["unlocked_national_dex"] = True
_real = _sw.today
try:
    _sw.today = lambda s, r, day=None: ("HOENN_ROUTE_116", 300) if str(r).upper() == "HOENN" else None
    _pool = _sw.adjust(g, {"263": 50, "276": 50}, "HOENN_ROUTE_116", "grass")
    check(_pool.get("300") == 100, f"Route 116's Skitty outbreak is half the grass encounters, Emerald's way ({_pool})")
    _news = _sw.news(g, "HOENN") or []
    check(any("Skitty" in x and "Route 116" in x for x in _news), f"...and the TV news tells you ({_news[:1]})")
finally:
    _sw.today = _real
story.story_flags = _fl

print(f"##### {fails} failures")
