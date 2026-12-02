"""Hisui's engine pieces (12-01, main card: Hisui 1-4): the region file loads (shown on the start screen since 12-01, Jordan), Hisuian forms' home is HISUI (menu-era
Hisui places still count), star ranks in the badge case and obedience, the Pokedex order, hi_ people sizing, and the
after-title portal (Sinnoh first, its own words, Mom's picker untouched)."""
_fails = []
def ok(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c: _fails.append(m)
_orig_region = story.get_current_region
from src.world import regional_forms, levels
from src.states.systems.badge_case import BadgeCaseState
from src.states.systems import pokedex
_order = [r for r, _ in story.get_region_starts()]
ok("HISUI" in _order and _order.index("HISUI") == _order.index("SINNOH") + 1, "Hisui on the start screen, right after Sinnoh")
g.loader.area_data["REGION_START"]["HISUI"]["hidden"] = True
ok("HISUI" not in [r for r, _ in story.get_region_starts()], "a region marked hidden stays off the lists")
g.loader.area_data["REGION_START"]["HISUI"].pop("hidden", None)
from src.states.menus import RegionSelectionState as _RSS
ok("Hisui" not in sum(_RSS.SUB_REGIONS.values(), ()), "Sinnoh's card no longer lists Hisui as a side area")
_rift = next(o for o in g.loader.area_data["STORY_PROGRESSION"]["JUBILIFE_CITY"]["travel_options"] if "Hisui" in o["text"])
ok(_rift["target_area"] == "PRELUDE_BEACH" and _rift["condition"] == "beat_sinnoh_champion",
   "Sinnoh's rift (Jubilife City) leads to the walked Hisui's Prelude Beach after Sinnoh's title")
_vis = story.visited_region_set; _st = story.starting_region
story.visited_region_set = {"SINNOH"}; story.starting_region = "SINNOH"
ok("HISUI" in [r for r, _ in _RSS.new_regions(story)], "Mom's move offers Hisui to a Sinnoh Champion")
story.visited_region_set = _vis; story.starting_region = _st
ok(story.get_region_start("HISUI").get("dex_list") and len(story.get_region_start("HISUI")["dex_list"]) == 242, "Hisui dex 242")
ok(regional_forms.FORM_HOME["hisuian"] == "HISUI", "hisuian forms' home is HISUI")
# the walked Hisui (region HISUI) is home for Hisuian forms (the menu-era Hisui was retired by Sinnoh, main 215db197a)
story.current_area_key = "ASPIRATION_HILL"
ok(regional_forms.in_hisui(g) and regional_forms.form_allowed(g, "hisuian"), "the walked Hisui (Aspiration Hill, region HISUI): Hisuian forms at home")
ok(regional_forms.counts_for_area(g, 2039), "Hisuian Growlithe counts in the walked Hisui")
story.current_area_key = "TWINLEAF_TOWN"
ok(not regional_forms.in_hisui(g), "Twinleaf is not Hisui")
# unhide to view the star-rank page and obedience
story.badges["HISUI"] = ["STAR_1", "STAR_2", "STAR_3"]
story.story_flags["unlocked_hisui_badges"] = True
bc = BadgeCaseState(g, g.current_state)
ok("HISUI" in bc.rank_regions and bc.region_maps["HISUI"]["STAR_10"] == 10, "badge case ranks page")
bc.current_page_idx = bc.unlocked_regions.index("HISUI"); bc.draw()
orig = story.get_current_region
story.get_current_region = lambda: "HISUI"
story.story_flags["level_cap_mode"] = "OBEDIENCE"
mode = levels.cap_mode(story)
ok(levels.story_ace(story) == 36, "3 stars -> next ace Arcanine 36")
story.get_current_region = orig
ok("HISUI" in pokedex.GEN_ORDER, "pokedex order has HISUI")
from src.states.overworld import dungeon as _dg
ok(abs(_dg.person_scale("hi_akari.png", 64, 64) - 72 / 54) < 1e-6, "hi_ people: a 54 px adult stands PERSON_H tall")
from src.world import region_portal
story.current_area_key = "ASPIRATION_HILL"
story.get_current_region = lambda: "HISUI"
story.visited_region_set = {"HISUI"}; story.starting_region = "HISUI"
o = region_portal.options(story)
ok(o["first"] == ["SINNOH"], "Hisui's portal lists Sinnoh first")
class S:  # a stand-in map state
    game = g
    def start(self): pass
    def end(self): pass
    def exit(self): pass
    def cleanup(self): pass
    def show_message(self, lines, callback=None):
        self.said = lines
        if callback: callback()
st = S()
region_portal.event(st, {"world": "region_portal"}, ["A tear in the sky hangs over the beach."], None)
rs = g.current_state
ok(type(rs).__name__ == "RegionSelectionState" and rs.mode == "move", "the portal opens the move picker")
ok(rs.regions[0] == "SINNOH" and "HISUI" not in rs.regions, "Sinnoh first, Hisui not offered: " + ",".join(rs.regions[:4]))
rs.draw()
rs.stay(); ok(st.said and "portal" in st.said[0], "staying: the portal's line")
rs = __import__("src.states.menus", fromlist=["x"]).RegionSelectionState(g, mode="move", return_state=st, first=["SINNOH"],
                                                                         host={"message": "You land in the {region} region!"})
print("fresh region ->", end=" "); rs.selected_idx = 0; rs.confirm_selection(); print(type(g.current_state).__name__)
story.story_flags["received_starter_kalos"] = True
rs = __import__("src.states.menus", fromlist=["x"]).RegionSelectionState(g, mode="move", return_state=st, first=["KALOS"], host={"message": "You land in the {region} region!"})
import src.states.overworld.area_transition as _at
_seen = {}
_orig = _at.AreaTransitionState.__init__
def _cap(self, game, key, initial_message=None, **kw):
    _seen["m"] = initial_message
    return _orig(self, game, key, initial_message=initial_message, **kw)
_at.AreaTransitionState.__init__ = _cap
rs.selected_idx = 0; rs.confirm_selection()
ok(g.current_state is not None and story.get_current_region is not None, "moved")
print("arrive:", _seen.get("m"))
ok("Kalos region" in str(_seen.get("m")), "arrival line is the portal's")
# Mom's picker unchanged
from src.states.menus import RegionSelectionState as R
m = R(g, mode="move")
ok("Where will Mom" not in "" and not m.host, "Mom's picker has no host")
# Hisui's rides (Jordan 12-01: "do riding", Alola's way - key-item style rides doing the HM's job; Wyrdeer = speed)
from src.world import hms as _hms
from src.states.overworld import dungeon as _dng
story.get_current_region = lambda: "HISUI"
for _f in ("hi_ride_basculegion", "hi_ride_sneasler", "hi_ride_braviary", "hi_ride_wyrdeer"):
    story.story_flags.pop(_f, None)
ok(not _hms.field(story, "HM_SURF") and not _dng.skating(g), "Hisui: no rides till their wardens give them")
story.story_flags.update({"hi_ride_basculegion": True, "hi_ride_sneasler": True, "hi_ride_braviary": True, "hi_ride_wyrdeer": True})
ok(_hms.field(story, "HM_SURF") and _hms.field(story, "HM_ROCK_CLIMB") and story.can_fly() and _dng.skating(g),
   "Basculegion swims, Sneasler climbs, Braviary flies between camps, Wyrdeer runs")
ok(_hms.ride_words(story, "HM_SURF")[1].startswith("Basculegion"), "the water says Basculegion could carry you")
for _f in ("hi_ride_basculegion", "hi_ride_sneasler", "hi_ride_braviary", "hi_ride_wyrdeer"):
    story.story_flags.pop(_f, None)
story.get_current_region = _orig_region
# the follower walks 2 tiles behind on Hisui's maps (questions/HISUI.md 10a), 1 elsewhere
from src.world import follow_gap as _fg
class _W: pass
_w = _W(); _w.game = g
story.get_current_region = lambda: "HISUI"
_got = [_fg.next_partner(_w, (5, y)) for y in (10, 9, 8, 7)]
ok(_got == [(5, 10), (5, 10), (5, 9), (5, 8)], "Hisui: follower 2 tiles back " + str(_got))
ok(_fg.next_partner(_w, (40, 40)) == (40, 40), "a jump (door, warp) starts the path again")
story.get_current_region = lambda: "SINNOH"
_w2 = _W(); _w2.game = g
ok([_fg.next_partner(_w2, (5, y)) for y in (10, 9)] == [(5, 10), (5, 9)], "elsewhere: one step behind, as before")
story.get_current_region = _orig_region
# area_boss "variants" (12-02, batch 6: Dialga or Palkia by your ally): the first whose "when" holds overrides the boss
_spx = g.loader.area_data["STORY_PROGRESSION"]
_spx["ZZ_VARIANT_TEST"] = {"area_boss": {"id": 483, "name": "Dialga", "level": 65, "victory_flag": "zz_v",
                                         "variants": [{"when": ["zz_ally_irida"], "id": 484, "name": "Palkia"}]}}
_was_key = story.current_area_key
story.current_area_key = "ZZ_VARIANT_TEST"
_b1 = story.get_current_area_data()["area_boss"]
story.story_flags["zz_ally_irida"] = True
_b2 = story.get_current_area_data()["area_boss"]
ok(_b1["id"] == 483 and _b2["id"] == 484 and _b2["name"] == "Palkia" and _b2["level"] == 65 and "variants" not in _b2,
   "area_boss variants: Dialga, or Palkia once its flag holds (the rest kept)")
from src.world import hisui_story as _hst
story.story_flags.update({"hi_banished": True})
ok(_hst.condition(story, "banished"), "banished: Jubilife shut")
story.story_flags["hi_reinstated"] = True
ok(not _hst.condition(story, "banished"), "taken back: open again")
_dex = g.data.data.setdefault("pokedex", {})
_saved = dict(_dex)
_want = [i for i in story.get_region_start("HISUI")["dex_list"] if i not in _hst.DEX_EXTRAS]
for _i in _want[:-1]:
    _dex[str(_i)] = {"id": _i, "caught": True}
ok(not _hst.condition(story, "dex_complete"), "dex_complete: not with one still missing")
_dex[str(_want[-1])] = {"id": _want[-1], "caught": True}
ok(_hst.condition(story, "dex_complete"), "dex_complete: every Hisui entry caught (no Shaymin / Darkrai / Manaphy / Phione needed)")
_dex.clear(); _dex.update(_saved)
from src.world import noble as _nb
ok("SPACE_BALM" in _nb.BALMS and "TIME_BALM" in _nb.BALMS, "Space and Time Balms for the Origin legends")
for _k in ("zz_ally_irida", "hi_banished", "hi_reinstated"):
    story.story_flags.pop(_k, None)
story.current_area_key = _was_key
del _spx["ZZ_VARIANT_TEST"]
# an old save standing in the menu-era Hisui (Sinnoh's Obsidian Fieldlands, retired on main 8ff6af46c): it still loads, onto a
# real place (Region Checklist "old saves loaded"; Hisui close-out 12-02)
import copy as _copy
_saved_data = _copy.deepcopy(g.data.data)
_sd = story.serialize()
_sd.update(current_area_key="OBSIDIAN_FIELDLANDS", active_badge_region="SINNOH", starting_region="SINNOH", player_name="ASH", player_char="red")
g.data.data["story"] = _sd
_ok_load = g.load_game_data()
_sm = g.story_manager
ok(_ok_load is not False and _sm.current_area_key in g.loader.area_data["STORY_PROGRESSION"] and _sm.get_current_region() == "SINNOH",
   f"an old Sinnoh save in the menu-era Obsidian Fieldlands loads onto a real Sinnoh place ({_sm.current_area_key})")
g.data.data.clear(); g.data.data.update(_saved_data)
print(f"##### {len(_fails)} failures")
