# Paldea's walked story, part 24 (12-09): D1 part D (its first half), from part 23's save (after The Way Home: the _strong teams). IGN's
# "Third Signpost" and "Fighting the Loyal Three": the Paradise Barrens signpost and Kieran's third battle, the second night,
# Carmine at the house, the Crystal Pool's Milotic and its Crystal Cluster, Kieran gone with the Teal Mask - his battle at
# Loyalty Plaza and the Loyal Three's waking, the Kitakami Hall caretaker, Munkidori at the Dreaded Den.
# Maps: dev/builders/town_maps/paldea.py ("D1 part D"). Glue after harness_head.py:  bash dev/checks/run.sh paldea_story_24
exec(open("dev/checks/paldea_story_lib.py", encoding="utf-8").read())
_gs_from = gs_load_save(23)
if not GS_MAKING:
    print("== " + _gs_from, flush=True)
exec(open("dev/checks/paldea_b8_lib.py", encoding="utf-8").read())
exec(open("dev/checks/paldea_b9_lib.py", encoding="utf-8").read())
from collections import deque
KH, PB, IP, AH, OM, MT = "KITAKAMI_HALL", "KITAKAMI_PARADISE_BARRENS", "INFERNAL_PASS", "APPLE_HILLS", "ONI_MOUNTAIN", "MOSSUI_TOWN"


def talk_to(area, label, room=None):
    st = town(area, open_tile(area) if not room else tiles_of(area, ".", room)[0], room=room)
    k = spot_of(st, label)
    if k is None:
        return None
    st = town(area, beside(st, k), room=room); settle(30)
    said.clear(); st._talk(k); settle(120)
    return k


print("84) The last signpost, at Paradise Barrens; Kieran's third battle")
_sg = tiles_of(PB, "!")
st = town(PB, beside(town(PB, open_tile(PB)), _sg[0]))
said.clear(); st._read(_sg[0]); settle(150)
check(flags.get("pd_kt_sign3") and "Kieran" in heard(), f"the Paradise Barrens signpost: the assignment's done {said[-2:]}")
st = town(PB, zone_tile(PB, "pd_kt_kieran3_on")); settle(60)
fight([(193, 64), (162, 64), (62, 66), (1011, 67)], "Kieran at Paradise Barrens (Yanma, Furret, Poliwrath, Dipplin - Lv 64-67)")
check(flags.get("pd_kt_kieran3"), "Kieran beaten: he storms off")

print("85) The second night; Carmine at the house; the Crystal Pool's Milotic")
check(talk_to(MT, "Double doors", room="center") and flags.get("pd_kt_night2"), f"the Community Center's doors: a night without Kieran {said[-2:]}")
check(talk_to(MT, "Kieran's house") and flags.get("pd_kt_pool_on"), f"Carmine: the cracked mask, the Crystal Pool {said[-2:]}")
check(talk_event(IP, "kitakami_milotic_strong"), "Carmine at the Crystal Pool, atop Infernal Pass")
cur = until(BATTLES, 900)
b = getattr(cur, "next_state", None) or cur
_o = (getattr(b, "opponent_team", None) or [None])[0]
check(_o is not None and int(_o.id) == 350 and int(_o.level) == 73, f"a Milotic out of the pool, Lv 73 ({type(b).__name__} {_o and (_o.id, _o.level)})")
win(cur); no_evolve(); settle(300)
check(flags.get("pd_kt_milotic"), "Milotic beaten: the Crystal Cluster (its after-battle lines)")

print("86) Kieran's gone with the Teal Mask: Loyalty Plaza, and the Loyal Three wake")
check(talk_to(MT, "Kieran's house") and flags.get("pd_kt_stolen"), f"Kieran's run off with the mask {said[-2:]}")
st = town(AH, zone_tile(AH, "pd_kt_kieran4_on")); settle(60)
fight([(469, 68), (207, 66), (845, 65), (1011, 69), (62, 71)], "Kieran at Loyalty Plaza (Yanmega, Gligar, Cramorant, Dipplin, Poliwrath - Lv 65-71)")
settle(300)
check(flags.get("pd_kt_kieran4"), "Kieran beaten")
said.clear()   # (F12 12-14, as in Scarlet: the Loyal Three Monument breaks in a pillar of purple light, and they run off)
st = town(AH, zone_tile(AH, "pd_kt_kieran4")); settle(1)   # (back on the map where you beat him: after win() the map isn't up)
for _ in range(12):
    settle(200)
    if flags.get("pd_kt_loyal_wake") and not _busy(g.current_state):
        break
_h = heard().lower()
check(flags.get("pd_kt_loyal_wake") and "pillar of purple light" in _h and "kitakami hall" in _h and "mask" in _h,
      f"the monument breaks: the Loyal Three wake and race off, Carmine sees them {said[:2]} {said[-1:]}")

print("87) The caretaker at Kitakami Hall; Munkidori at the Dreaded Den")
check(talk_to(KH, "Caretaker") and flags.get("pd_kt_caretaker"), f"the caretaker: they've gone for the den {said[-2:]}")
st = town(OM, zone_tile(OM, "pd_kt_munki1_on")); settle(60)
cur = until(BATTLES, 900)
b = getattr(cur, "next_state", None) or cur
_o = (getattr(b, "opponent_team", None) or [None])[0]
check(_o is not None and int(_o.id) == 1015 and int(_o.level) == 70, f"Munkidori leaps at you, Lv 70 ({type(b).__name__} {_o and (_o.id, _o.level)})")
win(cur); no_evolve(); settle(300)
check(flags.get("pd_kt_munki1"), "Munkidori beaten; Ogerpon follows you down to Mossui (its after-battle lines)")
gs_write_save(24)
if not GS_MAKING:
    print(f"##### {len(fails)} failures")
