"""Someone in a scene up in the air, or far bigger than their kind (12-15, first for The Teal Mask's Fezandipiti, seen off
the ledge on Oni Mountain at Scarlet's own size and height: sdc01_3gods_c_before, 3.75 times its size, 327 m up). Only the
live 3D view draws these; the flat map walks them as ever.

A cast member's keys (src/dungeon/npc.py's scenes):
  "big":     times its real size (a Pokemon's dex height beside a person 1.6 m tall).
  "air":     the height it's at (tiles, the scene's own heights): a number, held where it stands; or [from, to], changing
             evenly along its "path".
  "air_off": [from, to] the same along its "leave_path", from where it left off.
A flyer rises and dips a little where it hangs, and throws no shadow."""
import math

HOVER, HOVER_MS = 0.18, 1500.0


def size(a, img, live_sprite):
    """How tall it is drawn (tiles), or None: as anyone."""
    big = a["spec"].get("big")
    if not big or img is None:
        return None
    from src.states.overworld import dungeon as dn
    try:
        pid = int(str(a["sheet"]).split(":")[1])
    except (IndexError, ValueError):
        return dn.live_height(img, live_sprite) * float(big)
    dn.follower_height(type("_M", (), {"id": pid})(), img, live_sprite)   # (reads the dex heights once)
    metres = dn._DEX_H.get(pid) or 1.6
    return dn.LIVE_PERSON * metres / 1.6 * float(big) * img.get_height() / max(1, img.get_bounding_rect().height)


def height(a, now):
    """Its feet's height in the scene (tiles), or None: on the ground. now: the clock (ms)."""
    spec, m = a["spec"], a["m"]
    off = bool(a.get("off")) and spec.get("air_off")
    air = spec["air_off"] if off else spec.get("air")
    if air is None:
        return None
    if isinstance(air, (int, float)):
        y = float(air)
    else:
        key = (id(spec), bool(off))
        left = len(m.path) + (1.0 - m.t)
        if a.get("_air_key") != key:
            a["_air_key"], a["_air_n"] = key, max(left, 1e-6)
        k = 1.0 - min(1.0, left / a["_air_n"])
        y = float(air[0]) + (float(air[1]) - float(air[0])) * k
    return y + HOVER * math.sin(now / HOVER_MS * 2 * math.pi)
