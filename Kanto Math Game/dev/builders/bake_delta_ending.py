"""The Delta Episode ending's pictures for a phone (no live 3D there): src/states/delta_ending.py's render2d plays the same
shots over these, baked from the same stages and cameras (assets/3d/hoenn_delta). Run on a PC with moderngl:

    python dev/builders/bake_delta_ending.py

Writes assets/graphics/delta_ending/: <shot>.jpg (the hideout once per version: hideout_omega_ruby / hideout_alpha_sapphire),
each the stage as the shot's camera starts, with nobody on it; and spots.json - {picture: {"at": [[x, y, height], ...],
"y": [ground, ...]}}: where each of the cast's feet land and how tall they stand (as parts of the picture), in cast order;
and star.png, the shower's shooting star - ORAS's own flame (star.npz) on black, added over the picture."""
import json
import os
import sys

sys.path.insert(0, os.getcwd())
import pygame  # noqa: E402

pygame.init()
from src.dungeon import live3d  # noqa: E402
from src.states import delta_ending as E  # noqa: E402

OUT = os.path.join("assets", "graphics", "delta_ending")
SIZE = (960, 540)


def main():
    os.makedirs(OUT, exist_ok=True)
    spots = {}
    for shot in E.SHOTS:
        stages = shot["stage"].items() if isinstance(shot["stage"], dict) else [(None, shot["stage"])]
        for ver, stage in stages:
            name = shot["key"] + ("_" + ver.lower() if ver else "")
            sc = live3d.Scene(os.path.join("assets", "3d", "hoenn_delta", stage + ".npz"))
            cam = {"eye": shot["eye"][0], "target": shot["target"], "fov": shot.get("fov", 50), "clip": (0.3, 3000.0)}
            if shot.get("night"):
                cam["night"] = E.NIGHT
            sc.props = []
            img = sc.render(SIZE, cam, sky=(10, 14, 40) if shot.get("night") else (150, 190, 235), backdrop=stage == "sky")
            pygame.image.save(img, os.path.join(OUT, name + ".jpg"))
            at, ys = [], []
            for token, xz, _row in shot["cast"]:
                x, z = xz[:2]
                y = xz[2] if len(xz) > 2 else (sc.ground_under(x, z) or 0.0)
                h = E.H * (0.55 if str(token).startswith("mon:") else 1.0)
                foot, head = sc.project(SIZE, cam, (x, y, z)), sc.project(SIZE, cam, (x, y + h, z))
                if foot is None or head is None:
                    at.append([0.5, 2.0, 0.0])   # (behind the camera: off the picture)
                else:
                    at.append([round(foot[0] / SIZE[0], 4), round(foot[1] / SIZE[1], 4), round(abs(foot[1] - head[1]) / SIZE[1], 4)])
                ys.append(round(float(y), 3))
            spots[name] = {"at": at, "y": ys}
            sc.release()
    star = live3d.Scene(os.path.join("assets", "3d", "hoenn_delta", "star.npz"))   # (the shower's shooting star for the phone:
    holder = live3d.Scene(os.path.join("assets", "3d", "hoenn_delta", "star.npz"))   #  ORAS's flame, as the 3D sky shows it, on black)
    holder.parts, holder.props, holder.prop_glows = [], [(star, (0.0, 0.0, 0.0), False, (E.STAR_TURN[0], E.STAR_TURN[1], E.STAR_K))], True
    img = holder.render((128, 128), {"eye": (0.0, 0.0, 22.0), "target": (0.0, 0.0, 0.0), "fov": 40, "clip": (0.5, 200.0)}, sky=(0, 0, 0), backdrop=False)
    pygame.image.save(img, os.path.join(OUT, "star.png"))
    with open(os.path.join(OUT, "spots.json"), "w", encoding="utf-8") as f:
        json.dump(spots, f, indent=1)
    print("baked", sorted(os.listdir(OUT)))


if __name__ == "__main__":
    main()
