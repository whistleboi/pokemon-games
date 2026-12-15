"""A save that has won every region's League once, in story order, ending with Paldea (Jordan, 11-01).
No post-game: nothing after any title is done, and no post-game Pokemon caught.

Each region's story is played as flags: open what can be opened, take the story battles and
events there, repeat; then the League and the title. Items behind a Champion are skipped, and a
legendary battle only counts where a gate needs it (the story ones). Each region gets its own
team of six, led by its first partner, a little above its Champion's level. Written to the first
empty save slot as ALL CHAMPIONS; no other file is touched.

    python dev/tools/make_all_champions_save.py [--to ALOLA] [--dir FOLDER]   (--dir: that folder's first empty slot)
    python dev/tools/make_all_champions_save.py --check game_data_N.json   (load it as Continue does and check it)

12-10: every region in REGION_START, 13 titles: Kanto, Orange, Johto, Hoenn, Orre, Sinnoh, Hisui, Unova, Kalos, Lumiose
(Legends Z-A's end, za_mm42), Alola, Galar, Paldea. Sevii, Decolore, the Isle of Armor / Crown Tundra and Kitakami /
Blueberry are their regions' post-game (no League of their own), so they're left as they are. Hisui can't be gone back
to once left (no Fly points, no rift on walked Jubilife): --check notes it.
"""
import json
import os
import re
import sys

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"
sys.path.insert(0, os.getcwd())
import pygame  # noqa: E402

pygame.display.init()
pygame.display.set_mode((1280, 720))
pygame.display.Info = lambda: type("I", (), {"current_w": 1280, "current_h": 720})()
import src.core.game as gm  # noqa: E402
from src.core import save_slots  # noqa: E402
from src.pokemon.data import Pokemon  # noqa: E402
from src.pokemon.balance import is_legendary  # noqa: E402
from src.world import levels, league_redo  # noqa: E402

NAME = "ALL CHAMPIONS"
# Story steps the game sets in its own code (not in the area data), by region.
CODE_FLAGS = {
    "KANTO": ["received_pokedex_kanto", "kanto_parcel_era", "tower_ghost_defeated", "met_mr_fuji", "silph_co_cleared",
              "received_silph_reward",
              "game_corner_cleared", "nugget_bridge_moved", "caught_snorlax", "defeated_rival_kanto", "beat_elite_four"],
    "JOHTO": ["johto_rival_met_in_lab", "met_mr_pokemon", "elm_received_egg", "elm_silver_report", "ampharos_cured",
              "defeated_rival_johto", "met_bill_johto"],
    "HOENN": ["got_mega_bracelet", "got_starter_mega_stone", "got_mt_pyre_orb", "got_stolen_orb"],
}
# Key items the story gives in code.
CODE_ITEMS = {"KANTO": ["SILPH_SCOPE", "POKE_FLUTE"]}
# Key items the story takes back in code (grant_gifts leaves them out): Oak takes his parcel (town_story).
CODE_TAKEN = {"KANTO": ["OAKS_PARCEL"]}
# Optional legendary battles a gate somewhere mentions, but the story doesn't need (no post-game, no extras).
SKIP_FLAGS = {"UNOVA_ROUTE_22_boss_defeated", "MISTRALTON_CAVE_boss_defeated", "VICTORY_ROAD_UNOVA_boss_defeated"}
HOENN_VERSION = "OMEGA_RUBY"
# 12-15: what a real playthrough has at each title (flags, Bag, trainers beaten), gathered from the playthrough checks' own
# saves. The regions are walked now and most of their scenes are in the maps, which run() and finish_story() don't read: a
# save without these replayed the story wherever you went. Lumiose has no playthrough save: lumiose_scenes().
PLAYED = os.path.join("dev", "tools", "champion_flags.json")
# The post-game run() and the Journal still reach: taken out again, with what it gave.
POST_FLAGS = ["unlocked_national_dex", "got_rainbow_pass", "got_sevii_gems", "network_machine_fixed", "got_shiny_charm", "visited_SHAMOUTI_ISLAND"]
POST_ITEMS = ["RAINBOW_PASS", "SAPPHIRE", "OLD_SEA_MAP", "SHINY_CHARM"]


# Story scenes before the titles that the playthroughs stepped round or were saved just short of (walk-in scenes still
# waiting in the finished save, 12-15): the story's own, not the side content.
PASSED = ["sm_strangers", "sm_center_tour", "gl_wy_walkout", "gl_credits_go", "mt_chimney_other_leader", "wattson_square_talk",
          "hideout_horde_beaten", "petalburg_center_tour", "xy_hq_escape", "xy_labs_az", "xy_vr_rival", "xy_vr_rival_seen",
          "xy_hall_of_fame", "xy_parade", "xy_az_battled", "xy_floette", "xy_home_champion", "got_gs_ball_ivy", "xd_cave_folly", "xd_libra_gorigan", "pd_rika_poppy", "pd_klawf_den",
          "pd_tusk_den", "pd_dondozo_den", "pd_orthworm_den", "pd_bombirdier_den", "dw_saw_mesprit", "b2_charge_voice",
          "b2_opelucid_iris", "b2_ledge_demo", "b2_r7_mom_call"]


def as_played(game, region):
    """The region's flags, Bag and beaten trainers at its title, from a real playthrough."""
    story = game.story_manager
    with open(PLAYED, encoding="utf-8") as f:
        got = json.load(f).get(region) or {}
    for k in got.get("flags") or []:
        story.story_flags[k] = True
    story.story_flags.update(got.get("ints") or {})
    for item, n in (got.get("bag") or {}).items():
        story.inventory[item] = max(n, story.inventory.get(item, 0))
    for area, ids in (got.get("trainers") or {}).items():
        have = story.defeated_trainers.setdefault(area, [])
        add = [i for i in ids if i not in have]
        have.update(add) if isinstance(have, set) else have.extend(add)


def lumiose_scenes(game):
    """Z-A's own scenes and gifts between its missions (za_mm..., the simulations, the Royales up to the last the story asks
    for, each Rogue Mega's stone): everything in the maps the story passes through. Its side missions stay open."""
    flags = game.story_manager.story_flags
    maps = json.load(open(os.path.join("assets", "data", "town_maps.json"), encoding="utf-8"))

    def walk(o):
        if isinstance(o, dict):
            f = o.get("flag") or o.get("victory_flag")
            if isinstance(f, str) and (re.match(r"za_(mm\d|sim_\d|got_|josee$)", f)
                                       or re.match(r"za_royale_([1-9]|1[0-4])$", f)):
                if "za_starter:" not in str(o.get("condition")) or "za_starter:152" in str(o.get("condition")):
                    flags[f] = True
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
    for key, m in maps.get("maps", maps).items():
        walk(m)



def is_champ_cond(c):
    c = str(c)
    return bool(re.search(r"beat_(\w+_)?champion", c)) and not c.startswith(("not:", "not "))


def conds(x):
    if not x:
        return []
    return x if isinstance(x, list) else [x]


def gate_refs(game):
    """Flags some gate needs set (positive references in conditions)."""
    refs = set()

    def walk(o, key=None):
        if isinstance(o, dict):
            for k, v in o.items():
                if k in ("condition", "flag", "flags", "flag_condition", "requires", "required_flag"):
                    for c in conds(v):
                        if isinstance(c, str) and not c.startswith(("not:", "not ")):
                            refs.add(c.split(":")[-1] if c.startswith("flag:") else c)
                walk(v, k)
        elif isinstance(o, list):
            for v in o:
                walk(v, key)
    walk(game.loader.area_data.get("STORY_PROGRESSION", {}))
    for m in game.loader.area_data.get("JOURNAL_MISSIONS", []):
        if str(m.get("type", "")).upper() == "MAIN":
            walk(m)
    return refs


NO_ITEMS = {"RAINBOW_PASS", "TRI_PASS", "MYSTICTICKET", "AURORATICKET", "OLD_SEA_MAP", "EON_TICKET"}


def _ok(story, c):
    from src.world import guide
    if guide._ok(story, c):
        return True
    return isinstance(c, str) and c.startswith("has_8_") and story.check_requirements(c)


def _trainers(o, top=True):
    """Trainers anywhere in an area, but not its gym (the gym is taken badge by badge) or the
    things only the Champion opens."""
    if isinstance(o, dict):
        if not top and isinstance(o.get("team"), list) and o.get("name"):
            yield o
        for k, v in o.items():
            if k in ("gym", "post_champion_events", "area_boss", "boss"):
                continue
            yield from _trainers(v, False)
    elif isinstance(o, list):
        for v in o:
            yield from _trainers(v, False)


def run(game, region, extra_flags=()):
    from src.world import guide, story_events, hms
    story = game.story_manager
    prog = game.loader.area_data["STORY_PROGRESSION"]
    refs = gate_refs(game)
    start = story.get_region_start(region).get("start_area")
    for f in extra_flags:
        story.story_flags[f] = True
    for item in CODE_ITEMS.get(region, []):
        story.inventory[item] = max(1, story.inventory.get(item, 0))
    # key items the story hands over in code (Bicycle, S.S. Ticket...): any a gate here asks for
    for key, area in prog.items():
        if story.area_region(key) != region:
            continue
        for o in (area.get("travel_options") or []) + (area.get("route_menu") or []) + (area.get("explore_options") or []):
            cs = conds(o.get("condition"))
            if any(is_champ_cond(c) for c in cs):
                continue
            for c in cs:
                if isinstance(c, str) and c.startswith("has_item:") and not c[9:].startswith("HM_") and c[9:] not in NO_ITEMS:
                    story.inventory[c[9:]] = max(1, story.inventory.get(c[9:], 0))

    def ok_item(item):
        cs = conds(item.get("condition"))
        if any(is_champ_cond(c) for c in cs):
            return False
        if not all(_ok(story, c) for c in cs if isinstance(c, str) and not c.startswith("can_") and c not in
                   ("boss_not_defeated", "boss_defeated", "has_trainers", "no_trainers", "dungeon_cleared")):
            return False
        fc = item.get("flag_condition")
        if fc:
            p = fc.split()
            if p[0] == "not" and len(p) == 2:
                return True  # it's there until done: take it
            if is_champ_cond(p[0]) or not story.story_flags.get(p[0]):
                return False
        return True

    def take(flag):
        if flag and flag not in SKIP_FLAGS and not story.story_flags.get(flag):
            story.story_flags[flag] = True
            return True
        return False

    changed, rounds = True, 0
    seen = set()
    league_done = False
    while (changed or not league_done) and rounds < 80:
        if not changed:  # stuck: the League now (Unova's story goes on after Alder)
            league_done = True
            for key in seen:
                gym = (prog.get(key) or {}).get("gym") or {}
                from src.states.overworld import is_league
                if gym and is_league(gym):
                    for t in gym.get("trainers", []) + [gym.get("leader") or {}]:
                        f = t.get("victory_flag")
                        if f and not is_champ_cond(f):
                            take(f)
        changed, rounds = False, rounds + 1
        # the Journal's main story steps that only code sets (Hoenn's Cozmo, Meteor Falls...)
        for m in story.get_active_missions():
            if str(m.get("type", "")).upper() == "MAIN" and m.get("completed_flag") and not is_champ_cond(m["completed_flag"]):
                if m.get("target") in seen or not m.get("target"):
                    changed |= take(m["completed_flag"])
        eight = f"has_8_{region.lower()}_badges"  # (guide's check reads it as a flag; dropped at the end)
        if len(story.badges.get(region, [])) >= 8:
            story.story_flags[eight] = True
        # reachable areas of this region
        reach, todo = {start}, [start]
        while todo:
            a = todo.pop()
            for n in guide.neighbours(game, a, True):
                if n in prog and n not in reach and story.area_region(n) == region:
                    reach.add(n)
                    todo.append(n)
        seen |= reach
        for key in reach:
            area = prog.get(key) or {}
            changed |= take(f"visited_{key}")
            if area.get("post_champion_events"):
                pass
            for t in _trainers(area):  # every trainer in here, nested ones too (Rocket HQ's executives)
                if not any(is_champ_cond(c) for c in conds(t.get("condition"))) and not is_champ_cond(t.get("victory_flag")):
                    changed |= take(t.get("victory_flag"))
            evs = area.get("on_enter_event")
            for ev in conds(evs):
                if isinstance(ev, dict) and ok_item(ev):
                    changed |= take(ev.get("flag_check") or (ev.get("trainer") or {}).get("victory_flag"))
                    for f in guide._event_flags(ev):
                        changed |= take(f)
            items = (area.get("route_menu") or []) + (area.get("explore_options") or [])
            for it in items:
                if not ok_item(it):
                    continue
                act = it.get("action")
                fc = it.get("flag_condition") or ""
                if act == "GALACTIC_GAUNTLET" and fc.startswith("not "):
                    changed |= take(fc.split()[1])
                if act == "TRAINER" and fc.startswith("not "):
                    changed |= take(fc.split()[1])
                if act in ("NPC", "EVENT", "HOENN_EVENT"):
                    changed |= take(it.get("victory_flag"))
                    ev = it.get("event") if isinstance(it.get("event"), dict) else {}
                    for f in guide._event_flags(ev) | guide._event_flags(story_events.get(it.get("target"))):
                        changed |= take(f)
                    for item_key in (ev.get("gift_item") or {}):
                        if story.inventory.get(item_key, 0) <= 0:
                            story.inventory[item_key] = 1
                            changed = True
                    if fc.startswith("not "):
                        changed |= take(fc.split()[1])
                if act == "BOSS":
                    boss = it.get("boss") or area.get("area_boss") or {}
                    flag = boss.get("victory_flag", f"{key}_boss_defeated")
                    if flag in refs:
                        changed |= take(flag)
            gym = area.get("gym")
            if gym:
                reqs = gym.get("requirements") or {}
                need = len(story.badges.get(region, [])) >= reqs.get("badges", 0) and all(
                    story.story_flags.get(f) for f in conds(reqs.get("flags")) + conds(reqs.get("flag")))
                pre = gym.get("pre_battle_event") or {}
                if pre.get("flag_check") and not pre.get("invert_flag"):
                    pass
                elif pre.get("flag_check"):
                    changed |= take(pre["flag_check"])
                if need:
                    from src.states.overworld import is_league
                    leader = gym.get("leader") or {}
                    if is_league(gym):
                        continue  # the League last
                    for t in gym.get("trainers", []):
                        changed |= take(t.get("victory_flag"))
                    b = leader.get("badge_reward")
                    if b and b not in story.badges.setdefault(region, []):
                        story.badges[region].append(b)
                        story.story_flags[f"badge_{hms._norm(b).lower()}_earned"] = True
                        hms.give_for_badges(story)
                        changed = True
                    changed |= take(leader.get("victory_flag"))
    story.story_flags.pop(f"has_8_{region.lower()}_badges", None)
    return seen


def finish_story(game, region):
    """Every Gym won and every Journal MAIN step before the title done (12-06: the walked regions' stories are flags the
    flood in run() can't all reach). A step counts when every flag its condition names is set; the title flag itself is
    held back, so nothing that waits on the title (the post-game) is ever reached."""
    from src.world import hms
    story = game.story_manager
    prog = game.loader.area_data["STORY_PROGRESSION"]
    title = story.champion_flag(region)
    gyms, _league = league_redo.gyms(story, region)
    gyms = [(key, badge, prog[key]["gym"]) for key, badge in gyms]
    from src.states.overworld import is_league
    for key, area in prog.items():   # (a second Gym in one area, "gym_<name>": Orre's Birch in Realgam - 12-10, Orre had 7)
        if story.area_region(key) != region:
            continue
        for k, gym in area.items():
            badge = (gym.get("leader") or {}).get("badge_reward") if k.startswith("gym_") and isinstance(gym, dict) else None
            if badge and not is_league(gym) and all(b != badge for _k, b, _g in gyms):
                gyms.append((key, badge, gym))
    for key, badge, gym in gyms:
        for t in gym.get("trainers", []) + [gym.get("leader") or {}]:
            if t.get("victory_flag") and not is_champ_cond(t["victory_flag"]):
                story.story_flags[t["victory_flag"]] = True
        if badge not in story.badges.setdefault(region, []):
            story.badges[region].append(badge)
        story.story_flags[f"badge_{hms._norm(badge).lower()}_earned"] = True
    hms.give_for_badges(story)
    mains = [m for m in game.loader.area_data.get("JOURNAL_MISSIONS", [])
             if str(m.get("type", "")).upper() == "MAIN" and str(m.get("region", "")).upper() == region]
    # the story's last step before the title: nothing after it in the list counts (Unova's past, Z-A after its end)
    last = {"UNOVA": "b2_hall_of_fame"}.get(region, title)
    cut = next((i for i, m in enumerate(mains) if last in conds(m.get("completed_flag"))), None)
    if cut is not None:
        # (12-10: the list isn't always story order - Paldea lists the Zero Lab before the Gyms, paths and Way Home that
        #  lead to it. So the steps the last one needs, step by step back, are before it wherever they're listed, and
        #  the steps that wait on it are after it wherever they're listed)
        need = lambda m: [n for n in conds((m.get("condition") or {}).get("flag") if isinstance(m.get("condition"), dict)
                                           else None) if isinstance(n, str)]
        maker = {f: m["id"] for m in mains for f in conds(m.get("completed_flag"))}
        byid = {m["id"]: m for m in mains}
        before, todo = set(), [mains[cut]["id"]]
        while todo:
            for n in need(byid[todo.pop()]):
                if n in maker and maker[n] not in before:
                    before.add(maker[n])
                    todo.append(maker[n])
        waits, grew = set(), True
        while grew:
            grew = False
            for m in mains:
                if m["id"] not in waits and any(n in (last, title) or maker.get(n) in waits for n in need(m)):
                    waits.add(m["id"])
                    grew = True
        ids = (before | {m["id"] for m in mains[:cut]}) - waits - {mains[cut]["id"]}
        if last != title:
            ids.add(mains[cut]["id"])
        after = [m for m in mains if m["id"] not in ids]
        mains = [m for m in mains if m["id"] in ids]
        keep = {f for m in mains for f in conds(m.get("completed_flag"))}
        for m in after:   # (the flood in run() can reach post-title steps whose gate isn't the title flag: undo them)
            for f in conds(m.get("completed_flag")):
                if f not in keep and f != title:
                    story.story_flags.pop(f, None)
    made = {f for m in mains for f in conds(m.get("completed_flag"))}   # (flags a step sets; others the game sets in code)
    changed = True
    while changed:
        changed = False
        for m in mains:
            fs = conds(m.get("completed_flag"))
            if not fs or any(f == title or is_champ_cond(f) for f in fs) or all(story.story_flags.get(f) for f in fs):
                continue
            c = m.get("condition") or {}
            need = conds(c.get("flag")) if isinstance(c, dict) else []
            if any(n == title or is_champ_cond(n) for n in need):
                continue
            if all(story.story_flags.get(n) or (n not in made and isinstance(n, str) and not n.startswith("not")) for n in need):
                for n in need:
                    story.story_flags[n] = True
                for f in fs:
                    story.story_flags[f] = True
                changed = True
    for m in mains:   # (12-10: a hint step with nothing to finish closes on its "flag_not" - Johto's Cut, Rocket HQ, the
        c = m.get("condition")   #  Burned Tower's beasts are set in code, so the Journal still showed them open)
        if conds(m.get("completed_flag")) or m.get("completed_badge") or not isinstance(c, dict):
            continue
        for f in conds(c.get("flag_not")):
            if isinstance(f, str) and f != title and not is_champ_cond(f) and f not in (c.get("flag") or []):
                story.story_flags[f] = True
    left = [m for m in mains if conds(m.get("completed_flag")) and not all(story.story_flags.get(f) for f in conds(m["completed_flag"]))]
    for m in left[:6]:
        print("   open:", m["id"], m.get("completed_flag"), m.get("condition"))
    return [m["id"] for m in left]


def _events(o):
    """Every event (a dict with "gift_item" or "take_item") inside o."""
    if isinstance(o, dict):
        if isinstance(o.get("gift_item"), dict) or isinstance(o.get("take_item"), dict):
            yield o
        for v in o.values():
            yield from _events(v)
    elif isinstance(o, list):
        for v in o:
            yield from _events(v)


def grant_gifts(game, regions):
    """What the finished story steps hand you (12-06, Jordan found no Route 19 in Kanto: finish_story marks the steps done
    but never ran their gifts, so HM Surf and the rest were missing). Every event whose "flag" is set gives its gift_item
    (and takes its take_item back, as in play: Oak's Parcel is delivered); every HM an event of a beaten region gives goes
    in even if its own flag wasn't set (HMs are all before the title: Johto's Surf at the theatre, Hoenn's from Wally's
    dad, Sinnoh's at Celestic); Alola's ride Pokemon too (hms.RIDE_FLAGS / RIDE_ITEMS). Returns the items added."""
    from src.world import hms, paldea_lp
    story = game.story_manager
    flags, bag = story.story_flags, story.inventory
    prog = game.loader.area_data.get("STORY_PROGRESSION", {})
    try:
        maps = json.load(open(os.path.join("assets", "data", "town_maps.json"), encoding="utf-8"))
        maps = maps.get("maps", maps)
    except (OSError, ValueError):
        maps = {}
    beaten = set(regions)
    give, take = {}, {}
    for area in set(prog) | set(maps):
        here = story.area_region(area) in beaten
        for ev in list(_events(prog.get(area))) + list(_events(maps.get(area))):
            done = bool(ev.get("flag")) and bool(flags.get(ev["flag"]))
            if done and (ev.get("gift_item") or {}).get("lp"):
                paldea_lp.add_lp(story, ev["gift_item"]["lp"])   # (Team Star's League Points: not a Bag item, 12-15)
            for item, n in (ev.get("gift_item") or {}).items():
                if item in ("balls", "money", "lp") or not isinstance(n, int):
                    continue
                if done or (here and item.startswith("HM_")):
                    give[item] = max(give.get(item, 0), n)
            for item, n in (ev.get("take_item") or {}).items():
                if done or here:   # (a beaten region took it back somewhere in its story: Oak's Parcel)
                    take[item] = take.get(item, 0) + (n if isinstance(n, int) else 1)
    for region in beaten:
        take.update({it: 1 for it in CODE_TAKEN.get(region, [])})
        give.update({it: 1 for it in (hms.RIDE_ITEMS.get(region) or {}).values()})
        if region == "ALOLA":
            for f in (hms.RIDE_FLAGS.get(region) or {}).values():
                for one in ([f] if isinstance(f, str) else f):
                    flags[one] = True
    added = []
    for item, n in give.items():
        if item in take:
            continue   # (given, then handed back in the story)
        if bag.get(item, 0) <= 0:
            bag[item] = n
            added.append(item)
    return added


def team_for(game, region, starter, starters=()):
    """The first partner (fully evolved), then the region's strongest of five other types (not
    the other first partners)."""
    story = game.story_manager
    _by_name, data = league_redo._species(game)
    cap = league_redo.GEN_CAP.get(region, 1025)
    allowed = {p for p in data if p <= cap and p not in league_redo.PARADOX}
    dex = [p for p in league_redo._region_dex(story, region) if p in allowed]
    team = [league_redo.fully_evolved(game, starter, allowed | {starter})]
    skip = {league_redo.fully_evolved(game, s, allowed | {s}) for s in starters}
    types = set((data.get(team[0], {}).get("types") or [])[:1])
    bst = lambda p: sum((data[p].get("stats") or {}).values())
    for p in sorted(set(dex), key=lambda p: (-bst(p), p)):
        if len(team) >= 6:
            break
        t = (data[p].get("types") or ["?"])[0]
        if p in team or p in skip or is_legendary(p) or league_redo._next_stages(game, p, allowed) or t in types:
            continue
        team.append(p)
        types.add(t)
    return team


def main():
    g = gm.Game()
    where = sys.argv[sys.argv.index("--dir") + 1] if "--dir" in sys.argv else save_slots.folder(g)
    slot = save_slots.first_empty(where)
    g.data.save_file = save_slots.slot_path(where, slot)  # before anything can write
    g.start_new_game()
    g.player_name, g.player_character = "CHAMP", "red"
    story = g.story_manager
    prog = g.loader.area_data["STORY_PROGRESSION"]
    from src.states.overworld import is_league
    from src.states.hall_of_fame import record
    order = [r for r, _c in story.get_region_starts()]
    if "--to" in sys.argv:   # (stop after this region, e.g. --to ALOLA: Kanto through Alola; Jordan 12-06)
        last = sys.argv[sys.argv.index("--to") + 1].upper()
        order = order[:order.index(last) + 1]
    story.starting_region = order[0]
    story.story_flags["hoenn_version"] = HOENN_VERSION
    story.story_flags.update(unova_version="BLACK_2", kalos_version="X", alola_version="SUN",
                             galar_version="SHIELD", paldea_version="SCARLET")   # (picked, so no version screen on load)
    report = []
    for region in order:
        cfg = story.get_region_start(region)
        story.current_area_key = cfg.get("start_area")  # first: each region keeps its own team, PC and Bag
        story.use_region_store(region)
        story.enter_region(region)
        rival = story.assign_region_rival(region)  # the canon rival, already met (no rival screen)
        story.record_region_rival(region, rival["name"], rival["character"], chosen=True)
        r = region.lower()
        starters = cfg.get("starters") or [1]
        for f in (f"received_starter_{r}", f"has_{r}_starter"):
            story.story_flags[f] = True
        story.story_flags[f"starter_{r}"] = starters[0]
        if region != order[0] and not cfg.get("travel_only"):
            story.story_flags[f"moved_to_{r}"] = True
        seen = run(g, region, CODE_FLAGS.get(region, []))
        as_played(g, region)
        if region == "LUMIOSE":
            lumiose_scenes(g)
        left = finish_story(g, region)   # (MAIN steps still open here wait on the title: the post-game)
        # the League, then the title
        _gyms, league = league_redo.gyms(story, region)
        gym = (prog.get(league) or {}).get("gym") or {}
        for t in gym.get("trainers", []) + [gym.get("leader") or {}]:
            if t.get("victory_flag"):
                story.story_flags[t["victory_flag"]] = True
        story.story_flags[story.champion_flag(region)] = True
        story.story_flags[f"move_offer_{r}"] = True  # the title's offers are past
        for key in prog:
            if story.area_region(key) == region:
                story.story_flags[f"gym_progress_{key}"] = 0 if (prog[key].get("gym") and is_league(prog[key]["gym"]))                     else story.story_flags.get(f"gym_progress_{key}", 0)
        if story.storage_region(region) != region:  # a trip (Orange, Orre): the home region's team goes along
            report.append((region, len(story.badges.get(region, [])), len(seen), "(travels with the home team)"))
            continue
        # the team: a little above the Champion's ace
        top = max(levels.gym_team_levels(region, league, 6, "champion")) if league else 50
        ids = team_for(g, region, starters[0], starters)
        if cfg.get("partners_join"):
            ids = list(dict.fromkeys(list(starters) + ids))[:6]
        team = []
        for pid in ids:
            p = Pokemon(g.loader.fetch_specific(pid), g.assets, size_mult=2.5)
            p.level = min(100, top + 2)
            p.current_hp = p.get_max_hp()
            team.append(p)
            g.data.add_pokemon(p)
        story.player_team = team
        story.balls_left = max(story.balls_left, 30)
        record(g, region, team)   # (the Hall of Fame: 12-15)
        story.story_flags[f"hall_of_fame_count_{r}"] = 1
        report.append((region, len(story.badges.get(region, [])), len(seen), [(p.display_name, p.level) for p in team]))
        print(f"{region}: MAIN steps left after the title (post-game): {len(left)} {left[:8]}")
    story.link_champion_regions()
    last = order[-1]
    story.current_area_key = story.get_region_start(last).get("start_area")
    story.use_region_store(last)
    story.active_badge_region = last
    for f in PASSED:
        story.story_flags[f] = True
    for f in POST_FLAGS:
        story.story_flags.pop(f, None)
    got = grant_gifts(g, order)   # (12-06, Jordan: no Route 19 - the steps were marked done but their gifts never handed over)
    print(f"gifts handed over: {len(got)} {sorted(got)}")
    for item in POST_ITEMS:
        story.inventory.pop(item, None)
    story.balls_left += story.inventory.pop("balls", 0)   # (a gift of Poke Balls: a count, not an item)
    g.update_save_data()
    g.data.data["save_name"] = NAME
    g.data.data["save_area"] = prog[story.current_area_key].get("route_name", story.current_area_key.title())
    g.data.save()
    blank = g.data.save_file + ".bak"  # (the blank new game the first save wrote: not a real backup)
    if os.path.exists(blank) and os.path.getsize(blank) < 1000:
        os.remove(blank)
    for region, badges, areas, team in report:
        print(f"{region:8} {badges} badges, {areas} areas  {team}")
    print(f"slot {slot + 1} ({os.path.basename(g.data.save_file)}): {NAME}, {g.data.data['save_area']}")


# Regions the game has no way back into once you've left (12-10): the check notes them instead of failing.
ONE_WAY = {"HISUI"}
ONE_WAY_WHY = {"HISUI": "it has no Fly points, and walked Jubilife has no Space-Time Rift (only the old menu option, "
                        "beat_sinnoh_champion); you leave through Prelude Beach's portal"}


def check(path):
    """Load a built save the way Continue does and check it (12-10): every region's title flag set, the Journal shows each
    region's title step done and nothing after the title started, the trainer card counts every title, and from where the
    save stands every region can be walked to through the game's own gates (dev/checks/reach_lib.py). Writes nothing."""
    import copy
    from src.core.data import DataManager
    from src.world import quest_book
    from src.ui import trainer_card
    DataManager.save = lambda self, *a, **k: None
    fails = []

    def ok(c, m):
        print(("   ok   " if c else "   FAIL ") + m)
        if not c:
            fails.append(m)

    g = gm.Game()
    g.dungeon_routes = g.walk_towns = g.live3d_headless = True
    sv = json.load(open(path, encoding="utf-8"))
    g.data.data = copy.deepcopy(sv)
    ok(g.load_game_data(), f"{os.path.basename(path)} loads ({sv.get('save_name')}, {sv.get('save_area')}, "
                           f"{type(g.current_state).__name__})")
    story = g.story_manager
    here = story.current_area_key
    ok(bool(story.player_team), f"a team in hand ({len(story.player_team)}) at {here}")
    starts = story.get_region_starts()
    regions = [r for r, _c in starts]
    ok(all(story.is_region_champion(r) for r in regions),
       f"every region's title: {[r for r in regions if not story.is_region_champion(r)] or 'all ' + str(len(regions))}")
    want = sum(1 for _r, c in starts if not c.get("travel_only"))
    titles = trainer_card._titles(g, story.story_flags)
    ok(titles == want, f"the trainer card counts every title ({titles}/{want})")
    ok(set(story.linked_regions) >= {r for r, c in starts if not c.get("travel_only")},
       f"PCs and Bags linked across the titles ({len(story.linked_regions)})")
    # the Journal, region by region
    for r, cfg in starts:
        story.current_area_key = cfg.get("start_area")
        mode = (cfg.get("shares_areas") or {}).get("flag")
        if mode:
            story.story_flags[mode] = True   # (Lumiose: its Journal is Z-A's while its mode is on)
        title = story.champion_flag(r)
        states = quest_book._mission_states(g)
        mains = [m for m in story.region_missions() if str(m.get("type", "")).upper() == "MAIN"]
        maker = {f: m["id"] for m in mains for f in conds(m.get("completed_flag"))}
        need = lambda m: [n for n in conds((m.get("condition") or {}).get("flag") if isinstance(m.get("condition"), dict)
                                           else None) if isinstance(n, str)]
        # (the post-game: steps that wait on the title, step by step; Sevii's second trip waits on its pass, an item)
        waits = {m["id"] for m in mains if set(conds(m.get("completed_flag"))) & set(POST_FLAGS)}
        grew = True
        while grew:
            grew = False
            for m in mains:
                if m["id"] not in waits and title not in conds(m.get("completed_flag")) and any(
                        n == title or maker.get(n) in waits for n in need(m)):
                    waits.add(m["id"])
                    grew = True
        if r == "UNOVA":   # (Unova's past and Z-A-style after-story come after B2's Hall of Fame in its list)
            cut = next((i for i, m in enumerate(mains) if "b2_hall_of_fame" in conds(m.get("completed_flag"))), None)
            waits |= {m["id"] for m in mains[cut + 1:]} if cut is not None else set()
        pre = [m for m in mains if m["id"] not in waits]
        undone = [m["id"] for m in pre if (m.get("completed_flag") or m.get("completed_badge"))   # (hint-only steps have
                  and states.get(m["id"], ("?",))[0] != "done"]                                    #  nothing to finish)
        started = [m["id"] for m in mains if m["id"] in waits and states.get(m["id"], ("?",))[0] == "done"]
        arcs = quest_book.arcs(g, r)
        ok(not undone and arcs, f"{r}: every Journal step up to the title done ({len(pre)}; not done: {undone[:8] or 'none'}), "
                                f"{sum(1 for a in arcs if a['state'] == 'done')}/{len(arcs)} arcs done, "
                                f"{len(mains) - len(pre)} post-game steps")
        if started:
            print(f"        (post-game steps already done: {started[:8]})")
        if mode:
            story.story_flags.pop(mode, None)
    # travel: Fly between regions (its map has a tab per region you've been to; a town with a Center or the region's
    # home town), then on from each landing through the game's own gates (Hisui through Jubilife's portal)
    story.current_area_key = here
    ok(story.can_fly(), "Fly is in hand")
    from src.states.region_map import RegionMapState
    fly = RegionMapState(g, g.current_state, fly=True)
    glb = {"g": g, "story": story}
    exec(open(os.path.join("dev", "checks", "reach_lib.py"), encoding="utf-8").read(), glb)
    seen = set()
    for start in [here] + sorted(fly.visited):
        if start not in seen:
            got, _gyms = glb["reach"](start)
            seen |= got
        story.current_area_key = here
    flown = {story.area_region(a) for a in fly.visited}
    got = {story.area_region(a) for a in seen}
    for r, cfg in starts:
        sh = cfg.get("shares_areas")
        if sh and set(sh.get("areas") or []) & seen:   # (Lumiose: Z-A is played on Kalos's own Lumiose maps)
            got.add(r)
    for r in sorted((ONE_WAY & set(regions)) - got):
        print(f"   note {r}: not reachable once left - {ONE_WAY_WHY[r]}")
    ok(set(regions) - ONE_WAY <= got, f"every region reachable: Fly lands in {len(flown)} regions ({len(fly.visited)} places, "
                            f"{len(fly.views)} map tabs), {len(seen)} places in all; cut off: {sorted(set(regions) - got - ONE_WAY) or 'none'}")
    print(f"##### {len(fails)} fails")
    return not fails


if __name__ == "__main__":
    if "--check" in sys.argv:
        _i = sys.argv.index("--check")
        _p = sys.argv[_i + 1] if len(sys.argv) > _i + 1 else save_slots.slot_path(".", 0)
        sys.exit(0 if check(_p) else 1)
    main()
