# Hoenn G13 (12-14): ORAS's side pieces (kanto_handoff/hoenn_rom_tools/h_g13_side.py). a) Deoxys's forms: the Meteorite
# on display in Professor Cozmo's house changes a Deoxys, Normal -> Attack -> Defense -> Speed (src/world/meteorite.py).
#   cat dev/checks/harness_head.py dev/checks/hoenn_side_body.py > dev/checks/out/check_hoenn_side.py
import json
import os
from src.states.overworld import PlayState, CityState as _CS
from src.states.overworld.walk_town import WalkTownState as _WTS
from src.dungeon import core
from src.world import meteorite as _met

fails = 0
g.dungeon_routes = True
g.walk_towns = True
said = []
story.story_flags["hoenn_version"] = "OMEGA_RUBY"
SHOTS = os.environ.get("SIDE_SHOTS")   # (a folder: screenshots saved there, to look at)
MAPS = json.load(open("assets/data/town_maps.json", encoding="utf-8"))

exec(open("dev/checks/events_lib.py", encoding="utf-8").read())


def shot(name):
    if SHOTS:
        g.current_state.draw()
        pygame.image.save(g.screen, os.path.join(SHOTS, name + ".png"))


print("a) Deoxys's forms: the Meteorite in Professor Cozmo's house")
room = MAPS["FALLARBOR_TOWN"]["rooms"]["cozmo_house"]
check(room["art"][1][1] == "N" and room["people"][0] == {"text": "Meteorite", "action": "EVENT", "event": {"world": "meteorite"}},
      f"...on display on the glass case at the back of the house (1,1: {room['people'][0]})")
_stats = {f: Pokemon(g.loader.fetch_specific(386, form=f), g.assets).base_stats for f in _met.ORDER}
check(_stats["attack"]["ATTACK"] == 180 and _stats["attack"]["DEFENSE"] == 20 and _stats["defense"]["DEFENSE"] == 160
      and _stats["speed"]["SPEED"] == 180 and _stats["normal"]["ATTACK"] == 150,
      f"...each form its own base stats (Attack {_stats['attack']['ATTACK']}/{_stats['attack']['DEFENSE']}, Defense {_stats['defense']['DEFENSE']}, Speed {_stats['speed']['SPEED']})")
t = town("FALLARBOR_TOWN", "HOENN_ROUTE_113", "cozmo_house")
story.player_team = [mk(25)]
w = meet(t, "Meteorite")
check(w is not None and any("strange glow" in s for s in w), f"...with no Deoxys: just a Meteorite on display ({w and w[-1:]})")
d = mk(386); d.level = 50; d.moves = ["PSYCHO-BOOST", "SUPERPOWER", "RECOVER", "ZAP-CANNON"]; d.heal_full()
story.player_team = [mk(25), d]
_ivs, _nat = dict(d.ivs), d.nature
seen = []
for _ in range(4):
    t = town("FALLARBOR_TOWN", "HOENN_ROUTE_113", "cozmo_house")
    w = meet(t, "Meteorite")
    p = story.player_team[1]
    seen.append((p.form, p.base_stats["SPEED"], p.moves == d.moves, dict(p.ivs) == _ivs and p.nature == _nat))
    if len(seen) == 1:
        check(w is not None and any("Attack Forme" in s for s in w), f"...walk up to it with a Deoxys: it reacts ({w and w[-2:]})")
        shot("side_a_meteorite")
check([s[0] for s in seen] == ["attack", "defense", "speed", "normal"], f"...Normal -> Attack -> Defense -> Speed -> Normal ({[s[0] for s in seen]})")
check([s[1] for s in seen] == [150, 90, 180, 150] and all(s[2] and s[3] for s in seen),
      f"...its Speed by form, its moves, IVs and nature kept ({seen})")
_img = g.assets.get_pokemon_image(386, "attack", False)
check(_img is not None and pygame.image.tostring(_img, "RGBA") != pygame.image.tostring(g.assets.get_pokemon_image(386, "normal", False), "RGBA"),
      "...and its own picture")

print(f"\n##### {fails} failures")
