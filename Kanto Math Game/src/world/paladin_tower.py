"""Decolore's Paladin Tower (D11, 12-21; Jordan: "add a few optional areas and a Trainer Tower", "Yes, build the Paladin Tower"): FireRed's
Trainer Tower rules (src/world/trainer_tower.py) on its own islet east of Paladin Island, opened after the tournament. The building is
Pokemon X's Battle Maison; its lobby is the Maison's, its eight floors the Maison's battle hall, its roof the Battle Chateau's tower room
(dev/builders/town_maps/decolore_tower.py). Its trainers: assets/data/paladin_tower.json (Unova and Kalos trainers, ours; their
Pokemon at your strongest one's level, as FireRed's). Its flags start "pt_" (Sevii's start "tt_"), so each tower keeps its own records.
Area options: {"world": "paladin_tower", "tt": "desk" | "trainer" | "owner"}."""
from src.world import trainer_tower

AREA = "PALADIN_TOWER_ISLE"
LOBBY = (11, 15)   # (in the lobby, before the counter: a lost or finished climb sets you down here)


def _floor_of(state):
    run = getattr(state, "run", None)   # (walked in 3D, the rooms are floors of the islet's run: room_floors, room -> floor)
    floors = ((getattr(run, "recipe", None) or {}).get("art") or {}).get("room_floors") if run is not None else None
    room = next((r for r, i in (floors or {}).items() if i == getattr(run, "index", -1)), "") if floors else str(getattr(state, "room", "") or "")
    if room.startswith("f") and room[1:].isdigit():
        return int(room[1:])
    return 9 if room == "roof" else 0


def _to_lobby(game, lines):
    from src.states.overworld import AreaTransitionState
    game.arrive_floor = (AREA, "lobby", list(LOBBY))   # (walked in 3D: the lobby is a floor of the islet's run, by its name)
    game.walk_town_pos = (AREA, LOBBY, (0, -1))         # (walked flat: the lobby room)
    game.walk_town_room = (AREA, "lobby")
    game.change_state(AreaTransitionState(game, AREA, initial_message=list(lines)))


PALADIN = {"area": AREA, "world": "paladin_tower", "data": "paladin_tower.json", "lobby": LOBBY, "prefix": "pt_",
           "name": "Paladin Tower", "clock": "PALADIN TOWER", "floor_of": _floor_of, "to_lobby": _to_lobby}
_T = trainer_tower.make(PALADIN)
event, after_battle, condition, climb, on_climb, data = _T.event, _T.after_battle, _T.condition, _T.climb, _T.on_climb, _T.data
