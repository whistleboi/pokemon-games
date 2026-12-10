"""Bake Ogre Oustin's six fields (12-09; the game: src/states/ogre_oustin.py): for each, a window of its Kitakami map -
well inside it, mostly open with some trees and rocks, wholly on Scarlet's own ground (the live 3D scene has ground under
every part of it) - and its picture, the scene seen from straight above. Rendering a field takes 5-30 s (the scene loads,
the camera draws it), too long to wait for at the festival stall, so it's done once here.

Writes assets/graphics/ogre_oustin/fields.json ({field name: {"origin": [x0, y0], "map": key}}) and assets/graphics/ogre_oustin/<slug>.jpg.
Run from the game folder (needs the live 3D libraries: moderngl / Mesa):
    python dev/builders/build_ogre_oustin_fields.py"""
import json
import os
import sys

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"
sys.path.insert(0, os.getcwd())
import pygame  # noqa: E402

pygame.display.init()
pygame.display.set_mode((1280, 720))
pygame.display.Info = lambda: type("I", (), {"current_w": 1280, "current_h": 720})()
from src.core.data import DataManager  # noqa: E402

DataManager.save = lambda self, *a, **k: None
import src.core.game as gm  # noqa: E402
from src.states import ogre_oustin as OO  # noqa: E402

SAMPLE = 6   # (tiles between the ground checks)


def covered(sc, x0, y0):
    """Ground under the whole window (no sky, no hole off the scene's edge)."""
    for j in range(0, OO.WIN_H + 1, SAMPLE):
        for i in range(0, OO.WIN_W + 1, SAMPLE):
            if sc.ground_at(int(x0 + min(i, OO.WIN_W - 1)), int(y0 + min(j, OO.WIN_H - 1))) is None:
                return False
    return True


def main():
    g = gm.Game()
    g.live3d_headless = True
    from src.dungeon import live3d
    from src.states.overworld import dungeon as _dg
    if not live3d.available(g):
        sys.exit("No live 3D here (moderngl / Mesa): can't bake the fields.")
    out_dir = os.path.join(g.assets.assets_dir, OO.FIELDS_DIR)
    os.makedirs(out_dir, exist_ok=True)
    OO._BAKED[g.assets.assets_dir] = {}   # (choose afresh, not from an old fields.json)
    fields = {}
    for key, name, half in OO.ARENAS:
        m = (_dg.recipe_for(g, key) or {}).get("art") or {}
        full = m.get("art") or []
        a = OO.Arena(g, key, name, half)
        sc = live3d.scene_of(g, (a.spec or {}).get("f"), (a.spec or {}).get("at"))
        pick = None
        for _score, x0, y0 in a.candidates(full)[:400]:
            if sc is not None and covered(sc, x0, y0):
                pick = (x0, y0)
                break
        if pick is None:
            print(f"{name}: no window wholly on the scene - skipped")
            continue
        fields[name] = {"origin": list(pick), "map": key}
        OO._BAKED[g.assets.assets_dir] = dict(fields)   # (the Arena takes this window)
        a = OO.Arena(g, key, name, half)
        img = a._live_picture()
        if img is None:
            print(f"{name}: the scene didn't draw - skipped")
            fields.pop(name)
            continue
        pygame.image.save(img, os.path.join(out_dir, OO.slug(name) + ".jpg"))
        print(f"{name}: {key} at {pick}, open {sum(map(sum, a.open))}/{a.w * a.h}")
    with open(os.path.join(out_dir, "fields.json"), "w", encoding="utf-8") as f:
        json.dump(fields, f, indent=1)
    print(f"{len(fields)} fields -> {out_dir}")


if __name__ == "__main__":
    main()
