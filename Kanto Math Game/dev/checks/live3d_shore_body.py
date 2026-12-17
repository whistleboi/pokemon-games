# What the ground sweep found past Unova (12-17): surfing on the water you see, walking on the beach, no floor you can't see,
# a low camera that lifts over a crest. bash dev/checks/run.sh live3d_shore
import json, os
import numpy as np
from src.states.overworld import PlayState as _PS
from src.states.overworld.walk_town import WalkTownState
from src.dungeon import live3d
from src.world import third_cam
g.dungeon_routes = True; g.walk_towns = True; g.live3d_headless = True
live3d.ALLOW_HOLES = True
story.story_flags.update({"alola_version": "ULTRA_MOON", "galar_version": "SHIELD", "paldea_version": "SCARLET"})
TM = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


def at(area, tile, room=None):
    story.current_area_key = area
    g.walk_town_pos = (area, tile, (0, 1)); g.walk_town_room = (area, room) if room else None
    town = g.loader.area_data["STORY_PROGRESSION"][area].get("area_type") == "town"
    t = WalkTownState(g) if town else _PS(g)
    g.current_state = t
    if not town:
        t.run.player = tile; t._render_floor(); t._dl_key = None
    return t


def drop():
    for sc in live3d._SCENES.values():
        if sc is not None:
            sc.release()
    live3d._SCENES.clear(); live3d._GROUPS.clear()


print("1) you surf on top of the water, not along its bed")
for area, tile, top in (("COASTAL_BIOME", (167, 297), 74.75), ("CANYON_BIOME", (299, 191), 118.93), ("POLAR_BIOME", (306, 220), 74.75),
                        ("SAVANNA_BIOME", (277, 65), 68.84), ("ONI_MOUNTAIN", (351, 292), 125.25), ("INFERNAL_PASS", (193, 159), 224.1),
                        ("SEAGRASS_HAVEN", (36, 38), 12.5), ("FIRESPIT_ISLAND", (93, 16), 12.5), ("ISLESPY_SHORE", (130, 49), 12.5)):
    t = at(area, tile); lv = t._dl_live(); h = t._dl_height(*tile) if lv else None
    check(h is not None and abs(h - top) < 0.3, "%s %s: at %s, the water at %s" % (area, tile, h and round(h, 2), top))
    drop()

print("2) Alola's beaches are walked, its sea surfed")
for area, sand, sea in (("ALOLA_ROUTE_14", (89, 29), (60, 26)), ("ALOLA_ROUTE_15", (88, 68), None), ("ALOLA_ROUTE_16", (26, 37), None),
                        ("ALOLA_ROUTE_7", (21, 24), None), ("ULTRA_FOREST", (17, 53), None), ("ULTRA_DESERT", (17, 102), None)):
    art = TM[area]["art"]
    check(art[sand[1]][sand[0]] == "." and (sea is None or art[sea[1]][sea[0]] == "o"), "%s: sand at %s" % (area, sand))

print("3) the tiles with nothing drawn under them are shut, and each map still joins up (build_town_maps checks that too)")
todo = json.load(open("dev/builders/undrawn_tiles.json", encoding="utf-8"))
left = []
for name, tiles in todo.items():
    if name.startswith("sand "):
        continue
    key, _, room = name.partition(":")
    art = (TM[key]["rooms"][room] if room else TM[key])["art"]
    left += [(name, t) for t in tiles.split() if art[int(t.split(",")[1])][int(t.split(",")[0])] in '.",s']
check(len(todo) > 50 and not left, "%d places, none open again %s" % (len(todo), left[:4] or ""))
hall = TM["PALDEA_LEAGUE"]["rooms"]["elite"]["art"]
check(hall[30][23] == hall[30][24] == ".", "Paldea's League: the hall's north doorway is open")
for area, tile in (("ALOLA_ROUTE_14", (89, 29)), ("LUMIOSE_PLAZAS", tuple(int(v) for v in todo["LUMIOSE_PLAZAS"].split()[0].split(",")))):
    story.current_area_key = area
    g.walk_town_room = None; g.walk_town_pos = (area, tile, (0, 1))
    town = g.loader.area_data["STORY_PROGRESSION"][area].get("area_type") == "town"
    t = WalkTownState(g) if town else _PS(g); g.current_state = t
    me = t.player if town else t.run.player
    art = TM[area]["art"]
    check(art[me[1]][me[0]] not in "c#", "a save standing on %s %s loads on a floor: %s" % (area, tile, tuple(me)))
    drop()

print("3b) who belongs in the water stands in it (WORLD BRAIN 12-17: Route 14's swimmer and the den's Totems were on the sand)")
import json as _js
_maps, _dry = _js.load(open("assets/data/town_maps.json", encoding="utf-8")), _js.load(open("dev/builders/undrawn_tiles.json", encoding="utf-8"))
_bad, _seen = [], 0
for _n in (q[5:] for q in _dry if q.startswith("sand ")):
    _k, _, _r = _n.partition(":")
    _m = _maps[_k]["rooms"][_r] if _r else _maps[_k]
    _sand = {tuple(map(int, t.split(","))) for t in _dry["sand " + _n].split()}
    _at = lambda ch: [(x, y) for y, r in enumerate(_m["art"]) for x, c in enumerate(r) if c == ch]   # noqa: E731
    _who = [(t, n) for t, n in zip(_at("X"), _m.get("trainer_spots") or []) if "Swimmer" in n]
    _who += [(t, "Totem") for t, p in zip(_at("N"), _m["people"]) if "Totem's den" in str(p) or "'text': 'Totem'" in str(p)]
    _seen += len(_who)
    _bad += [(_n, w) for w in _who if w[0] in _sand]
check(_seen >= 5 and not _bad, "%d swimmers and Totems, none on dry sand %s" % (_seen, _bad))
print("4) the camera: up over a crest that hides your feet, never against your own tilt")
class Hill:   # (flat where you stand, the ground behind you climbing from half a tile on: to a crest 1.2 high, or a cliff)
    indoor = False; clip = None
    def __init__(self, slope): self.slope = slope
    def ground_under(self, x, z, below=None):
        y = min(1.2 if self.slope < 3 else 99, max(0.0, (z - 0.5) * self.slope)); return y if below is None or y <= below else None
    def clip_eye(self, me, eye, margin=0.35): return eye
pitch = lambda cam: np.degrees(np.arctan2(cam["eye"][1] - cam["target"][1], cam["eye"][2] - cam["target"][2]))
flat, hill, cliff = (pitch(live3d.play_cam(0, 0, 0, Hill(s))) for s in (0.0, 2.0, 9.0))
check(abs(flat - live3d.THIRD["pitch"]) < 0.1, "level ground: as before, %.1f degrees" % flat)
check(flat < hill <= flat + live3d.CAM_CREST + 0.1, "a gentle crest behind you: %.1f" % hill)
check(cliff <= flat + live3d.CAM_CREST + 0.1, "a cliff behind you: no further up than that, %.1f" % cliff)
real = third_cam.tilt
try:
    class St: pass
    third_cam.tilt = lambda s: 0.0
    free = pitch(live3d.play_cam(0, 0, 0, Hill(2.0), state=St()))
    third_cam.tilt = lambda s: -6.0
    low = pitch(live3d.play_cam(0, 0, 0, Hill(2.0), state=St()))
finally:
    third_cam.tilt = real
check(abs(free - hill) < 0.1 and abs(low - (live3d.THIRD["pitch"] - 6)) < 0.1, "tipped by you: left where you put it, %.1f" % low)
print("##### %d failures" % len(fails))
