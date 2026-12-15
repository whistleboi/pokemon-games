# Atticus's ninja suits (Paldea sign-off 7, 12-15): one male and one female sheet for every character you can be
# (dev/builders/ninja_suits.py; dungeon_sprites.json "players_ninja"). The sheets walk; worn (story flag "player_look"),
# each character draws in the suit on foot and on a ride, and no sheet of their own (running, fishing) takes it off.
# Glue after harness_head.py:   bash dev/checks/run.sh paldea_ninja
import os
from types import SimpleNamespace
import pygame
from src.core.sprite_paths import char_sheet
from src.states.overworld import dungeon as dn
from src.world import rides

fails = 0


def check(c, m):
    global fails
    print(("   ok  " if c else "   FAIL ") + m)
    fails += 0 if c else 1


sm = dn.sprite_map(g)
suits = sm.get("players_ninja") or {}
for who in ("male", "female"):
    p = char_sheet(g, suits.get(who, ""))
    ok = os.path.isfile(p)
    im = pygame.image.load(p).convert_alpha() if ok else None
    cell = lambda r, f: pygame.image.tostring(im.subsurface((f * 32, r * 48, 32, 48)), "RGBA")
    check(ok and im.get_size() == (128, 192) and all(len({cell(r, f) for f in range(4)}) == 3 for r in range(4)),
          f"{who}: {suits.get(who)} stands and steps both ways, all four ways")
    check((suits.get(who) or "").rsplit(".", 1)[0] in rides.riders(g), f"{who}: riding pictures")
players = {k: v for k, v in sm["players"].items() if isinstance(v, str)}
girls = sm["players"].get("girls") or []
keep = g.player_character, dict(g.story_manager.story_flags)
for char, own in players.items():
    suit = suits["female" if char in girls or char == "female" else "male"]
    g.player_character = char
    g.story_manager.story_flags["player_look"] = {char: suit}
    rides._cache.clear()
    me = SimpleNamespace(game=g)
    img = rides.picture(g, "tauros", (-1, 0))
    check(dn.player_sheet(g) == suit and rides.rider_name(g) == suit[:-4] and img is not None
          and all(dn.DungeonState._player_extra(me, k) is None for k in ("run", "fish", "bike", "surf")), f"{char} in {suit}")
    g.story_manager.story_flags.pop("player_look")
    rides._cache.clear()
    check(dn.player_sheet(g) == own and not rides.rider_name(g).startswith("g5_ninja"), f"{char} out of it")
g.player_character = keep[0]
g.story_manager.story_flags.clear()
g.story_manager.story_flags.update(keep[1])
print(f"##### {fails} failures")
