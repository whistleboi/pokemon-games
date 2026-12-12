# Partner Pokemon beside the important people on the walked maps (Jordan 11-24, region/systems; src/world/partners.py):
# Gym Leaders, the Elite Four and Champions, rivals, villain bosses and admins have their ace beside them, following them.
#   bash dev/checks/run.sh partners
exec(open("dev/checks/dungeon_lib.py", encoding="utf-8").read())
import os as _os
from src.world import partners
g.dungeon_routes = True
g.walk_towns = True
SHOTS = _os.path.join(S, "partners")
_os.makedirs(SHOTS, exist_ok=True)

print("1) who counts: from their own battle data")
area = {"gym": {"leader": {"name": "Brock", "class": "GYM_LEADER", "team": [74, 95], "levels": [12, 14]},
                "trainers": [{"name": "Lorelei", "class": "ELITE_FOUR", "team": [87, 91, 80, 124, 131], "levels": [52, 51, 52, 54, 54]}]}}
check(partners.trainer_of(area, {"text": "Gym", "action": "GYM"})[1:] == ([74, 95], [12, 14]), "a Gym's leader (action GYM)")
check(partners.ace([74, 95], [12, 14]) == 95, "the ace: the highest level (Brock's Onix)")
check(partners.ace([87, 91, 80, 124, 131], [52, 51, 52, 54, 54]) == 131, "...the last of those that share it (Lorelei's Lapras)")
check(partners.trainer_of(area, {"text": "Lorelei", "action": "LEAGUE", "index": "0"})[0] == "Lorelei", "a League room (action LEAGUE, its index)")
grunt = {"text": "Grunt", "action": "EVENT", "event": {"battle": {"name": "Rocket Grunt", "class": "ROCKET_GRUNT", "team": [19], "levels": [9]}}}
admin = {"text": "Archer", "action": "EVENT", "event": {"battle": {"name": "Archer", "class": "ROCKET_ADMIN", "team": [229], "levels": [35]}}}
rival = {"text": "Silver", "action": "EVENT", "event": {"battle": {"name": "Silver", "class": "RIVAL", "team": [155], "levels": [5]}}}
james = {"text": "James", "action": "EVENT", "event": {"battle": {"name": "James", "class": "ROCKET_ADMIN", "team": [109], "levels": [20]}}}
check(partners.trainer_of({}, grunt) is None, "a grunt: no partner")
check(partners.trainer_of({}, admin) and partners.trainer_of({}, rival), "an admin and a rival: a partner each")
check(partners.trainer_of({}, james) is None, "Jessie and James: their own Meowth (escorts.py), no other")
check(partners.partner_for(g, area, {"text": "Gym", "action": "GYM"}) == ("Onix", "Brock"), "Brock's partner: Onix")


def town(area_key, came):
    story.current_area_key, story.last_area_key = area_key, came
    g.walk_town_pos = None
    t = _CS(g)
    g.change_state(t)
    frames(t, 2)
    _tap_through(t)
    return g.current_state


def partner_people(t):
    return {spot: o for spot, o in t.people.items() if isinstance(o, dict) and o.get("_partner_of") is not None}


# (11-25, Unova: Iris at the end of the League temple's one-tile corridor - her Haxorus stood in it, in front of her)
_corr = {(5, y) for y in range(0, 10)}   # (a corridor running north-south, x = 5; the owner at its north end, (5, 0))
check(partners.pick_spot((5, 0), lambda t: t in _corr and t != (5, 0)) is None, "the owner at the end of a one-tile corridor: no partner (it would block the way)")
_hall = {(x, y) for x in range(3, 8) for y in range(0, 6)}
check(partners.pick_spot((5, 2), lambda t: t in _hall and t != (5, 2)) is not None, "...but in an open room: a partner beside them")


print("2) in the towns' rooms: Pewter Gym, the Indigo Plateau's League rooms")
story.enter_region("KANTO")
t = town("PEWTER_CITY", "KANTO_ROUTE_2")
t._go("gym", None)
frames(t, 3)
pp = partner_people(t)
check(any(o["text"] == "Onix" for o in pp.values()), f"Pewter Gym: Brock with his Onix beside him ({[o['text'] for o in pp.values()]})")
for spot, o in pp.items():
    lead = o["_partner_of"]
    check(abs(spot[0] - lead[0]) + abs(spot[1] - lead[1]) == 1, f"...on the tile beside him ({spot} by {lead})")
    check(t.motions[spot].kind == "trail", "...following him (a trail move)")
t.draw()
pygame.image.save(g.screen, _os.path.join(SHOTS, "pewter_gym.png"))
check(not any(o["text"] in ("Geodude",) for o in pp.values()) and len(pp) == 1, f"the Gym's trainers have none ({len(pp)} partner)")

t = town("INDIGO_PLATEAU", "VICTORY_ROAD")
got = {}
for room in ("league_lorelei", "league_bruno", "league_agatha", "league_lance", "league_champion"):
    t._go(room, None)
    frames(t, 2)
    got[room] = [o["text"] for o in partner_people(t).values()]
    if room == "league_lorelei":
        t.draw()
        pygame.image.save(g.screen, _os.path.join(SHOTS, "lorelei.png"))
print("    League partners:", got)
check(sum(1 for v in got.values() if v) >= 4, f"the Elite Four and the Champion each have their ace ({got})")

print("3) on the route maps: a rival or a villain trainer gets one; the others don't")
found = []
for area_key in ("KANTO_ROUTE_22", "SILPH_CITY", "ROCKET_HIDEOUT", "JOHTO_ROUTE_22", "ROCKET_HQ", "HOENN_MT_CHIMNEY",
                 "SINNOH_LAKE_VALOR", "ETERNA_GALACTIC_BUILDING"):
    if area_key not in g.loader.area_data["STORY_PROGRESSION"]:
        continue
    try:
        p = kanto(area_key)
    except Exception as e:   # (a place that can't open headless)
        print("    skip", area_key, type(e).__name__)
        continue
    if not hasattr(p, "run"):
        continue
    for i in range(p.run.n_floors):
        if i:
            p.run.enter_floor(i)
        p._partners_key = None
        p._sync_partners()
        for m in p.run.floor.movers:
            if getattr(m, "_partner_of", None) is not None:
                lead = m._partner_of
                who = lead.payload.get("text") if lead.kind == "figure" else (lead.payload[1] or {}).get("name")
                found.append((area_key, i, who, m.payload["text"]))
                if len(found) == 1:
                    p.run.player = (lead.x, lead.y + 2) if p.run.floor.walkable(lead.x, lead.y + 2) else p.run.player
                    p.draw()
                    pygame.image.save(g.screen, _os.path.join(SHOTS, f"route_{area_key}.png"))
print("    route partners:", found[:12])
check(len(found) >= 1, f"at least one rival or villain on a route map has a partner ({len(found)})")
check(all(not str(w).lower().startswith(("grunt", "team rocket grunt")) for _, _, w, _ in found), "...and no grunt does")
print("4) walking companions stand in the live 3D picture (12-12: Lance, Dragonite and Platinum's five were never drawn there)")
from src.dungeon import live3d as _l3
from src.world import walk_partners as _wp
from src.states.overworld import PlayState as _PS3


def _walk_out(p):
    """Walk p's player six tiles sideways, on the straight row nearest the way in (heading north the low camera leaves
    even your own Pokemon under the picture's edge); the spots of everyone walking with you."""
    f, (sx, sy) = p.run.floor, p.run.player
    ok = lambda x, y: f.walkable(x, y) and (x, y) not in f.exits and not p._on_surf((x, y)) and f.mover_at(x, y) is None
    rows = [(abs(x - sx) + abs(y - sy), x, y) for y in range(f.h) for x in range(f.w - 6) if all(ok(x + i, y) for i in range(7))]
    for _, x, y in sorted(rows):
        p.run.player = p.anim_from = p.partner = p.partner_from = (x, y); p.anim = 0
        p._follow_trail = []; p._reset_trail(); p.run.look() if hasattr(p.run, "look") else None
        p.dialogue_box.visible = False
        for _i in range(6):
            p.step(1, 0)
            for _ in range(20):
                p.update()
        if tuple(p.run.player) == (x + 6, y):
            break
    return p._companion_spots()


def _companions_seen(region, area, came_from, flags, want):
    _keep = (story.starting_region, dict(story.story_flags), story.current_area_key, story.last_area_key, getattr(g, "live3d_headless", None),
             getattr(g, "dungeon_routes", None), list(story.player_team), pygame.time.get_ticks)
    g.live3d_headless = True; g.dungeon_routes = True
    story.starting_region = region; story.story_flags.update(flags)
    story.current_area_key, story.last_area_key = area, came_from
    got = {}
    try:
        p = _PS3(g); g.change_state(p)
        for i in range(1, p.run.n_floors):   # (outdoors the camera sits behind your back, and those behind you at its foot: go inside)
            if getattr((p._dl_live() or (None,))[0], "indoor", False):
                break
            p.run.enter_floor(i); p._reset_trail(); p.update(); p.draw()
        p.run.floor.movers[:] = []   # (nobody to stop you, or to stand in the picture)
        p.npc_active = False; p.dialogue_box.visible = False
        spots = _walk_out(p)
        pygame.time.get_ticks = lambda: 1000   # (water and lamps held still between the pictures)
        shot = lambda: (p.draw(), pygame.surfarray.array3d(pygame.display.get_surface()).astype(int))[1]
        p.dialogue_box.visible = False
        whole = shot()
        pygame.image.save(pygame.display.get_surface(), _os.path.join(SHOTS, f"walk_{area}.png"))
        real = p._companion_spots
        for who, *_ in spots:   # (the same picture without this one: what changes is them)
            p._companion_spots = lambda w=who: [s for s in real() if s[0] != w]
            d = abs(shot() - whole).sum(2) > 24
            p._companion_spots = real
            got[who] = int(d.sum())
        here = bool(p._dl_live())
    finally:
        pygame.time.get_ticks = _keep[7]
        story.starting_region = _keep[0]; story.story_flags.clear(); story.story_flags.update(_keep[1])
        story.current_area_key, story.last_area_key = _keep[2], _keep[3]
        g.live3d_headless, g.dungeon_routes = _keep[4], _keep[5]; story.player_team = _keep[6]
    check(here and set(got) == set(want) and all(1000 < v < 60000 for v in got.values()), f"{area}: {', '.join(want)} seen in the live 3D picture, behind you (pixels each: {got}, live {here})")


_hl3 = getattr(g, "live3d_headless", None); g.live3d_headless = True
if _l3.available(g):
    _companions_seen("JOHTO", "ROCKET_HQ", "MAHOGANY_TOWN", {"defeated_red_gyarados": True, "got_hm_whirlpool_lance": False}, ("Lance", "Dragonite"))
    for _k, _from in (("cheryl", "SINNOH_ROUTE_205"), ("mira", "SINNOH_ROUTE_206"), ("riley", "CANALAVE_CITY"), ("buck", "SINNOH_ROUTE_227"), ("marley", "SINNOH_LEAGUE")):
        _companions_seen("SINNOH", _wp.PARTNERS[_k]["area"], _from, {f"walk_{_k}": True, f"walk_{_k}_done": False}, (_wp.PARTNERS[_k]["figure"],))
else:
    print("   (no OpenGL 3.3 card here: the live view isn't checked)")
g.live3d_headless = _hl3
print(f"##### {fails} failures")
