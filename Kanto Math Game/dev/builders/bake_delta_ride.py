"""The Delta ride's pictures for a phone (no live 3D there): src/states/delta_ride.py's render2d plays the same timeline over
these, baked from the same scenes (assets/3d/hoenn_delta). Run on a PC with moderngl:

    python dev/builders/bake_delta_ride.py

Writes assets/graphics/delta_ride/: apex.jpg (the Sky Pillar's top, as the ride starts), space.jpg (space ahead, the planet
below), meteo.png and delta.png (the meteoroid whole and what comes out of it, on see-through), aura.png (ORAS's
glow round Mega Rayquaza, on black: added over the picture)."""
import os
import sys

sys.path.insert(0, os.getcwd())
import pygame  # noqa: E402

pygame.init()
from src.dungeon import live3d  # noqa: E402
from src.states import delta_ride as D  # noqa: E402

OUT = os.path.join("assets", "graphics", "delta_ride")
KEY = (255, 0, 255)
SIZE = (960, 540)


def cut(img):
    """A picture on the key colour -> on see-through, cropped to what's drawn."""
    img = img.convert_alpha() if pygame.display.get_surface() else img.copy()
    out = pygame.Surface(img.get_size(), pygame.SRCALPHA)
    w, h = img.get_size()
    for y in range(h):
        for x in range(w):
            c = img.get_at((x, y))
            if abs(c.r - KEY[0]) + abs(c.g - KEY[1]) + abs(c.b - KEY[2]) > 60:
                out.set_at((x, y), (c.r, c.g, c.b, 255))
    return out.subsurface(out.get_bounding_rect()).copy()


def main():
    os.makedirs(OUT, exist_ok=True)
    d = os.path.join("assets", "3d", "hoenn_delta")
    sky, space, delta = (live3d.Scene(os.path.join(d, k + ".npz")) for k in ("sky", "space", "delta"))
    pieces = [live3d.Scene(os.path.join(d, "meteo_%d.npz" % i)) for i in range(D.PIECES)]
    cam = {"eye": (0.0, 10.5, 17.0), "target": (0.0, 7.5, 0.0), "fov": 55, "clip": (0.5, 4000.0)}   # (the ride's first view)
    pygame.image.save(sky.render(SIZE, cam, backdrop=False), os.path.join(OUT, "apex.jpg"))
    m = D.METEO_AT
    cam = {"eye": (0.0, m[1] - 5.0, 160.0), "target": (0.0, m[1], 0.0), "fov": 55, "clip": (0.5, 4000.0)}
    space.props = []
    pygame.image.save(space.render(SIZE, cam, sky=(4, 4, 16), backdrop=False), os.path.join(OUT, "space.jpg"))
    near = {"eye": (0.0, 0.0, 120.0), "target": (0.0, 0.0, 0.0), "fov": 40, "clip": (0.5, 4000.0)}
    holder = pieces[0]
    holder_parts = holder.parts
    holder.parts = []   # (the pieces stood as props in an empty stage, drawn on the key colour)
    holder.props = [(p, (0.0, 0.0, 0.0), False) for p in pieces]
    pygame.image.save(cut(holder.render((420, 420), near, sky=KEY, backdrop=False)), os.path.join(OUT, "meteo.png"))
    holder.props = [(delta, (0.0, -1.8, 0.0), False, (30.0, 0.0, 1.0))]
    near = {"eye": (0.0, 2.0, 16.0), "target": (0.0, 2.0, 0.0), "fov": 40, "clip": (0.5, 400.0)}
    pygame.image.save(cut(holder.render((240, 240), near, sky=KEY, backdrop=False)), os.path.join(OUT, "delta.png"))
    aura = live3d.Scene(os.path.join(d, "aura.npz"))   # (ORAS's glow round Mega Rayquaza, seen from behind as on the ride;
    holder.props = [(aura, (0.0, 0.0, 0.0), False, (90.0, 0.0, D.AURA_K))]   #  on black: the phone adds it over the picture)
    holder.prop_glows = True
    near = {"eye": (0.0, 3.0, 22.0), "target": (0.0, 0.0, 0.0), "fov": 40, "clip": (0.5, 400.0)}
    pygame.image.save(holder.render((320, 320), near, sky=(0, 0, 0), backdrop=False), os.path.join(OUT, "aura.png"))
    holder.prop_glows = False
    holder.parts = holder_parts
    print("baked", sorted(os.listdir(OUT)))


if __name__ == "__main__":
    main()
