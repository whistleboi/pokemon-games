"""Deep snow's three depths (Platinum, 11-29; Jordan: "Build both next", questions/SINNOH.md Q8).

Platinum's deep snow comes in three: TILE_BEHAVIOR_SNOW_DEEP / DEEPER / DEEPEST (0xA1-0xA3). Walking is the same in all
three (ours: each step takes twice as long, the '8' tile); what differs is how far you sink: the sprite is set 12, 14 or 16
units down (pret pokeplatinum map_object_move.c sinkInDeep/Deeper/DeepestSnowDistance) and the snow hides your legs - of a
figure 32 units tall. Drawn here as the figure's lower part cut away with its feet where they stood: the same look, flat or
in the live 3D scene. A map (or floor) says which tiles are deeper: "snow_depth" {"x,y": 2 | 3} (3 deepest); any other '8'
tile is deep (1). Written by kanto_handoff/sinnoh_map_tools/s_clean_snow.py from Platinum's own tiles."""
import pygame

SINK = {1: 12 / 32, 2: 14 / 32, 3: 16 / 32}


def depth_at(grid, spec, tile):
    """0 off deep snow, else 1-3: grid the map's letters, spec the map / floor dict (its "snow_depth")."""
    x, y = tile
    if not grid or not (0 <= y < len(grid) and 0 <= x < len(grid[y])) or grid[y][x] != "8":
        return 0
    return int(((spec or {}).get("snow_depth") or {}).get(f"{x},{y}", 1))


def sink(img, depth):
    """The figure as it shows in snow that deep: its lower part cut away (the feet's line kept). Counts as a person when
    img does (src/states/overworld/dungeon.py same_kind: its live 3D height scales the same)."""
    if img is None or not depth:
        return img
    h = img.get_height()
    keep = max(1, int(round(h * (1 - SINK.get(int(depth), SINK[1])))))
    out = img.subsurface(pygame.Rect(0, 0, img.get_width(), keep)).copy()
    from src.states.overworld.dungeon import same_kind
    return same_kind(out, img)
