# Field moves from the party screen (12-13, Jordan's canon-gap cards): Dig, Teleport and Sweet Scent in every region
# (src/world/field_moves.py; party_menu.py's buttons). Played through the party screen's taps.
#   bash dev/checks/run.sh field_moves
exec(open("dev/checks/dungeon_lib.py", encoding="utf-8").read())
from src.world import field_moves
from src.states.systems import PokemonPartyMenuState
from src.states.battle_horde import HordeBattleState
g.dungeon_routes = True
story.level_cap_mode = "NONE"


def until(cond, n=900):
    for _ in range(n):
        if cond():
            return True
        frames(g.current_state)
    return cond()


def party(p, moves):
    """Open the party screen from the map with a Pokemon that knows these moves; its menu open."""
    story.player_team[0].moves = list(moves)
    story.player_team[0].current_hp = story.player_team[0].get_max_hp()
    menu = PokemonPartyMenuState(g, p, context="normal")
    g.change_state(menu)
    menu._slot_clicked(0)
    return menu


def shown(menu):
    return [m for m, b in menu.field_buttons.items() if b.visible]


print("1) which moves it knows")
m = mk(50)
m.moves = ["SCRATCH", "DIG", "Sweet Scent", "teleport"]
check(field_moves.known(m) == ["DIG", "TELEPORT", "SWEET-SCENT"], f"Dig, Teleport, Sweet Scent ({field_moves.known(m)})")
m.moves = ["SCRATCH"]
check(field_moves.known(m) == [], "none")

print("2) Dig: out of a cave to the last Pokemon Center")
p = kanto("MT_MOON", came="KANTO_ROUTE_3")
story.last_center = "PEWTER_CITY"
menu = party(p, ["DIG", "SCRATCH"])
check(shown(menu) == ["DIG"] and menu.popup_rect.h > 176, "the menu shows DIG under SUMMARY / MOVE")
menu.field_buttons["DIG"].callback()
st = g.current_state
check(type(st).__name__ == "AreaTransitionState" and st.next_area_key == "PEWTER_CITY", f"Dig takes you to the Center ({type(st).__name__} {getattr(st, 'next_area_key', None)})")
p = kanto("KANTO_ROUTE_1")
menu = party(p, ["DIG"])
menu.field_buttons["DIG"].callback()
check(g.current_state is menu and menu.dialogue_box.visible and "cave" in str(menu.dialogue_box.__dict__).lower(),
      "on a route: Dig only works in a cave or a building")

print("3) Teleport: from outdoors back to the Center")
p = kanto("KANTO_ROUTE_1")
story.last_center = "VIRIDIAN_CITY"
menu = party(p, ["TELEPORT"])
menu.field_buttons["TELEPORT"].callback()
st = g.current_state
check(type(st).__name__ == "AreaTransitionState" and st.next_area_key == "VIRIDIAN_CITY", f"Teleport takes you to the Center ({getattr(st, 'next_area_key', None)})")
p = kanto("MT_MOON", came="KANTO_ROUTE_3")
story.player_team[0].moves = ["TELEPORT"]
ok, line = field_moves.check(g, story.player_team[0], "TELEPORT")
check(not ok and "cave" in line, f"not in a cave ({line!r})")
story.player_team[0].current_hp = 0
check(not field_moves.check(g, story.player_team[0], "TELEPORT")[0], "a fainted Pokemon can't")
story.player_team[0].current_hp = 1

print("4) Sweet Scent: the route's catch, or a horde")
p = kanto("KANTO_ROUTE_1")
story.repel_routes = 0
story.inventory["HONEY"] = 0
menu = party(p, ["SWEET-SCENT"])
menu.field_buttons["SWEET-SCENT"].callback()
check(g.current_state is p, "back on the map")
talk(p)
check(until(lambda: p.mode == "CATCH", 1500), f"wild Pokemon came: the catch screen ({p.mode})")
p.action_flee()
until(lambda: p.mode == "MAP", 400)
story.repel_routes = 3
check(not field_moves.check(g, story.player_team[0], "SWEET-SCENT")[0], "with a Repel: nothing comes")
story.repel_routes = 0
story.enter_region("HOENN")
p = kanto("HOENN_ROUTE_101", came="LITTLEROOT_TOWN")
menu = party(p, ["SWEET-SCENT"])
menu.field_buttons["SWEET-SCENT"].callback()
talk(p)
check(isinstance(g.current_state, HordeBattleState), f"where hordes live: a horde ({type(g.current_state).__name__})")
p = kanto("HOENN_ROUTE_101", came="LITTLEROOT_TOWN")
story.current_area_key = "LITTLEROOT_TOWN"
story.player_team[0].moves = ["SWEET-SCENT"]
ok, line = field_moves.check(g, story.player_team[0], "SWEET-SCENT")
check(not ok, f"in a town with no wild Pokemon: nothing ({line!r})")

print("5) only on the overworld's party screen")
menu = PokemonPartyMenuState(g, p, context="battle_switch")
g.change_state(menu)
story.player_team[0].moves = ["DIG"]
check(menu._field_known(0) == [], "not in a battle's switch screen")

print(f"##### {fails} failures")
