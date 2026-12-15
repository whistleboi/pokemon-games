# Paldea's walked story, part 23 (12-09): D1 part C, The Teal Mask to Grandpa's story, from part 22's save (after The Way
# Home: everyone's _strong team). IGN's "Second Signpost and The Dreaded Den" and "The Mask Festival": Jacq's Egg on
# Reveler's Road (a Sinnoh first partner at random), the Kitakami Hall signpost, Kieran at the Dreaded Den and a look in,
# the festival clothes at Kieran's house and Carmine's battle at the shack for the masks, the Mask Festival at Kitakami
# Hall (Ogre Oustin' told), the masked child's Teal Mask, the night, Grandpa's true story of the Loyal Three.
# Maps: dev/builders/town_maps/paldea.py ("D1 part C"). Glue after harness_head.py:  bash dev/checks/run.sh paldea_story_23
exec(open("dev/checks/paldea_story_lib.py", encoding="utf-8").read())
_gs_from = gs_load_save(22)
if not GS_MAKING:
    print("== " + _gs_from, flush=True)
exec(open("dev/checks/paldea_b8_lib.py", encoding="utf-8").read())
exec(open("dev/checks/paldea_b9_lib.py", encoding="utf-8").read())
from collections import deque
KH, RR, OM, DD, MT = "KITAKAMI_HALL", "KITAKAMI_REVELERS_ROAD", "ONI_MOUNTAIN", "DREADED_DEN", "MOSSUI_TOWN"


def talk_to(area, label, room=None):
    st = town(area, open_tile(area) if not room else tiles_of(area, ".", room)[0], room=room)
    k = spot_of(st, label)
    if k is None:
        return None
    st = town(area, beside(st, k), room=room); settle(30)
    said.clear(); st._talk(k); settle(120)
    return k


print("80) Jacq's Egg on Reveler's Road; the second signpost, at Kitakami Hall")
while len([p for p in story.player_team if p]) > 5:   # (room for the Egg)
    story.player_team.pop()
_n = len(story.player_team)
check(talk_to(RR, "Jacq"), "Jacq's picnic, just out of Mossui")
_egg = story.player_team[-1] if len(story.player_team) > _n else None
check(flags.get("pd_kt_egg") and _egg is not None and int(_egg.id) in (387, 390, 393),
      f"an Egg: a Sinnoh first partner ({getattr(_egg, 'id', None)}) {said[-1:]}")
_sg = tiles_of(KH, "!")
st = town(KH, beside(town(KH, open_tile(KH)), _sg[0]))
said.clear(); st._read(_sg[0]); settle(150)
check(flags.get("pd_kt_sign2") and "Dreaded Den" in heard(), f"the Kitakami Hall signpost: the festival, and the ogre's den {said[-2:]}")

print("81) Kieran at the Dreaded Den: a battle on the stone bridge, then a look inside")
st = town(OM, zone_tile(OM, "pd_kt_kieran2_on")); settle(60)
fight([(162, 62), (193, 62), (61, 66)], "Kieran by the Dreaded Den (Furret, Yanma, Poliwhirl - Lv 62-66 after The Way Home)")
check(flags.get("pd_kt_kieran2"), "Kieran beaten")
_dd = next((x, y) for y, r in enumerate(_tm[DD]["art"]) for x, c in enumerate(r) if c == ".")
st = town(DD, _dd); settle(200)
check(flags.get("pd_kt_den") and "small" in heard(), f"the den: far too small for an ogre - and the festival's starting {said[-2:]}")

print("82) Kieran's house: the festival clothes; Carmine's battle at the shack for the masks")
check(talk_to(MT, "Kieran's house") and flags.get("pd_kt_garb"), f"the festival clothes, the Teal Style Card {said[-2:]}")
check(talk_event(MT, "kitakami_carmine_3_strong"), "Carmine at the shack: two masks, one battle")
fight([(877, 62), (541, 63), (262, 63), (1013, 64)], "Carmine (Lv 62-64, Sinistcha after The Way Home)")
check(flags.get("pd_kt_carmine3"), "Carmine beaten: a mask for the festival")

print("83) The Mask Festival at Kitakami Hall; the masked child; the night; Grandpa's true story")
st = town(KH, open_tile(KH)); settle(200)
check(flags.get("pd_kt_fest_on"), f"lanterns over Kitakami Hall - the festival {said[-2:]}")
talk_to(KH, "Kieran"); settle(60)
from src.states.ogre_oustin import OgreOustinState as _OOS
_oo = g.current_state
check(isinstance(_oo, _OOS) and _oo.story_round and _oo.mode == "EASY", f"Kieran's round of Ogre Oustin' opens, Easy ({type(_oo).__name__})")
if isinstance(_oo, _OOS):
    _oo._finish(False); _oo.leave(); settle(120)
check(flags.get("pd_kt_oustin") and flags.get("pd_kt_oustin_charm"), f"Kieran at the apple stall: Ogre Oustin', the Exp. Charm {said[-2:]}")
check(any((o.get("event") or {}).get("world") == "ogre_oustin" and not (o.get("event") or {}).get("story")
          for p in _tm[KH]["people"] for o in (p if isinstance(p, list) else [p])), "and the stall stays open for more rounds")
talk_to(KH, "Masked child")
for _ in range(60):   # (G12 12-14: the chase is played now - it runs, stops, runs again)
    if flags.get("pd_kt_mask"):
        break
    settle(30)
check(flags.get("pd_kt_mask") and "Teal Mask" in heard(), f"the masked child runs - and drops a Teal Mask {said[-2:]}")
talk_to(KH, "Kieran"); settle(250)
cur = g.current_state
check(flags.get("pd_kt_festival") and getattr(cur, "area_key", None) == MT and getattr(cur, "room", None) == "center",
      f"back to the Community Center for the night ({getattr(cur, 'area_key', None)}, {getattr(cur, 'room', None)})")
talk_to(MT, "Kieran's house")
check(flags.get("pd_kt_truth") and "Ogerpon" in heard(), f"Grandpa: the Loyal Three were the villains; the ogre is Ogerpon {said[-3:]}")
st = town(MT, open_tile(MT))
check(spot_of(st, "Kieran") is not None, "Kieran by the shop: the last signpost, Paradise Barrens (D1-D)")
gs_write_save(23)
if not GS_MAKING:
    print(f"##### {len(fails)} failures")
