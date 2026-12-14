"""A Ball Capsule's Seals bursting out round your Pokemon as it comes out of its Ball (HGSS / DP; src/world/seals.py).
src/vfx/renderer.py calls draw() each frame with your Pokemon and where it stands: a Pokemon not seen there just before has
just come out, and its Seals fly out from its middle to where they sit on the capsule (scaled out), turning and fading."""
import time

FRAMES = 1.1   # (seconds the burst lasts)
_last = {"mon": None, "t0": 0.0}


def draw(screen, mon, rect):
    cap = getattr(mon, "capsule", None) or []
    now = time.time()
    if mon is not _last["mon"]:
        _last["mon"], _last["t0"] = mon, now
    if not cap:
        return
    k = (now - _last["t0"]) / FRAMES
    if k >= 1.0:
        return
    from src.world import seals
    cx, cy = rect.center
    spread = max(rect.width, rect.height) * 0.9
    for i, s in enumerate(cap):
        e = min(1.0, k * 1.6)   # (out fast, then hang and fade)
        x = cx + s["x"] * spread * e
        y = cy + s["y"] * spread * e - 30 * k
        a = int(255 * (1.0 - max(0.0, k - 0.55) / 0.45))
        seals.draw_seal(screen, s["s"], (x, y), int(28 + 10 * (1 - k)), alpha=max(0, a))


def reset():
    _last["mon"], _last["t0"] = None, 0.0
