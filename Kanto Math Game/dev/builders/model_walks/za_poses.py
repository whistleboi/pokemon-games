"""How each Mega Dimension Mega stands and steps (za_shoot.py). turns(s): bone turns in degrees for the step s (0 standing, 1,
-1); fix(part, x, y, z, s, view): the posed point moved - heads bigger than life, long tails shorter, as the fan sheets
draw them; size: its long side in the sheet's own pixels (two of the game's each). x: the Pokemon's left is +, y: forward is -, z: up."""
from math import cos, radians, sin


def spin(a, b, deg):
    c, s = cos(radians(deg)), sin(radians(deg))
    return a * c - b * s, a * s + b * c


def about(p, c, k, kz=None):
    """p grown k times (kz upwards) from the point c."""
    return tuple(c[i] + (p[i] - c[i]) * (kz if i == 2 and kz else k) for i in range(3))


def legs(s, deg, *pairs):
    """Opposite swings for the left and right of each bone name."""
    return [("left_" + n, "X", -deg * s * d) for n, d in pairs] + [("right_" + n, "X", deg * s * d) for n, d in pairs]


def squat(p, neck, head, body=.75, wide=1.0, up=None):
    """The game's own proportions: below the neck pressed down and widened, the head (up: is this point of it?) grown."""
    x, y, z = p
    if z > neck[2] if up is None else up:
        x, y, z = about(p, neck, head)
        return x, y, z - neck[2] * (1 - body)
    return x * wide, y * wide, z * body


# ---- Staraptor: on the wing, flapping as its ordinary sheet does, feet drawn up
def staraptor(n, x, y, z, s, view):
    if n.endswith("wing"):
        side, w = (1 if x > 0 else -1), max(0, abs(x) - .32) * .46
        y = -.1 + (y + .1) * 1.15
        a = {0: 34, 1: 62, -1: -24}[s]                         # (halfway, up, down)
        u = (z - .85) * 1.1
        return side * (.36 + w * cos(radians(a)) - u * .3), y + w * (.55 if view else .25), .82 + w * sin(radians(a)) + u
    up = n in ("head", "eye")
    if up:
        if z > 1.55:                                           # (the crest)
            z = 1.55 + (z - 1.55) * .6
        if y < -.66:
            x *= .75
    elif y > .45:
        y = .45 + (y - .45) * .45; z += .16 * (y - .45)
    elif z < .4 and "foot" in n:
        z = .4 + (z - .4) * .5; y += .12
    return squat((x, y, z), (0, -.25, .95), 1.5, .85, 1.1, up)


# ---- Golurk: its head out over the straps
def golurk(n, x, y, z, s, view):
    if n == "head" or n.startswith("eyelash"):
        if z > 3.05:
            z = 3.05 + (z - 3.05) * .5
        x, y, z = about((x, y, z), (0, 0, 2.62), 2.9, 2.2)
        return x, y - .45, z - .75
    if n == "energy_b":
        x, y, z = x * .82, y, 2.1 + (z - 2.1) * .72
    if "foot" in n:
        return x * 1.35, y * 1.45, z * .62
    return x * 1.02, y * 1.05, z - .55


# ---- Meowstic: it floats, its two big tails hanging
def meowstic(n, x, y, z, s, view):
    if n.startswith("tail"):
        x, y, z = about((x, y, z), (0, .07, .3), .6)
        return x * 1.2, y, z + .03
    if n in ("head", "hair", "eye", "teeth"):
        if z > .75 and abs(x) > .06:                           # (the ears)
            z = .75 + (z - .75) * .62
        return about((x, y, z), (0, 0, .46), 1.85, 1.6)
    return x * 1.35, y * 1.4, .46 + (z - .46) * .85


# ---- Crabominable: gloves up
def crabominable(n, x, y, z, s, view):
    if n == "hand":
        x, y, z = about((x, y, z), ((.6 if x > 0 else -.6), 0, 1.0), .72)
        return x * 1.28, y, z + .05
    if n in ("hair_a", "hair_b"):
        return x * 2.4, y - .1, 1.75 + (z - 1.66) * .7
    if z < .3:
        z = .3 + (z - .3) * .6
    return about((x, y, z), (0, 0, .8), 1.4)


# ---- Golisopod
def golisopod(n, x, y, z, s, view):
    if n in ("eye", "eyelid") or (n in ("body", "shell") and y < -.22 and z > 1.22 and abs(x) < .5):
        x, y, z = about((x, y, z), (0, -.22, 1.42), 1.55)
        return x, y - .1, z - .26
    if "arm_a" in n:
        x *= .84
    if "arm_b" in n or "claw" in n:
        x, y, z = x * .95, y, 1.6 + (z - 1.6) * .8
    return x * 1.05, y * 1.1, z * .8 if z < 1 else z - .2


# ---- Magearna: gears afloat at its sides, its skirt open over its legs
def magearna(n, x, y, z, s, view):
    if n == "gear":
        up = x > 0
        c = .24 if up else -.24
        x, y, z = (x - c) * .74, y * .66, (z - .05) * 1.3
        y, z = spin(y, z, 48)
        x, z = spin(x, z, -14 if up else 14)
        near = {"left": up, "right": not up}.get(view)         # (from the side: the near one behind it, the far one ahead)
        y += 0 if near is None else .42 if near else -.40
        return (x + .60, y, z + .70 + .03 * s) if up else (x - .58, y, z + .34 - .03 * s)
    if n == "ear" or (z > 1.12 and n == "body"):
        x, y, z = about((x, y, z), (0, 0, 1.06), 1.05, .9)
        z += .16
    elif n == "eyelid" or z > .9:
        x, y, z = about((x, y, z), (0, 0, .9), 2.0, 1.75)
    elif n.startswith("ball"):
        x, y = x * 1.1, y * 1.1
    elif abs(x) > .1 and z > .5:
        y = y * 1.5
    elif z < .3:
        x, y = x * 1.7, y * 1.7
    return x, y, z * .8 if z < .9 else z - .18


# ---- Zeraora
def zeraora(n, x, y, z, s, view):
    if n == "tail":
        x, y, z = about((x, y, z), (0, .08, .95), .74)
        return x * 1.1, y + .05, z - .2
    up = n in ("eye", "feeler", "horn") or (z > 1.08 and abs(x) < .3)
    if not up and n in ("hair_a", "hair_c"):
        x *= 1.2
    return squat((x, y, z), (0, -.02, 1.02), 1.95, .72, 1.3, up)


# ---- Scovillain: the heads come apart from the body in the file; here each is on its neck
def scovillain(n, x, y, z, s, view):
    for parts, to, c in ((("head_a", "eye_a", "seed_a", "teeth_a"), (.40, .42, -.06), (0, -.6, .9)),
                         (("head_b", "eye_b", "seed_b", "teeth_b"), (-.40, .42, .59), (0, -.6, .25))):
        if n in parts:
            x, y, z = about((x, y, z), c, 1.7)
            if n.startswith("seed"):
                z -= .1
            side = 1 if to[0] > 0 else -1
            x, yy = spin(x, y + .6, 16 * side); y = yy - .6
            return x + to[0], y + to[1], z + to[2]
    if n == "neck":
        return x * 1.5, y, .68 * .85 + (z - .68) * .6
    if y > .3:
        y = .3 + (y - .3) * .6; z += .25 * (y - .3)
    return x * 1.05, y * 1.05, z * .85


# ---- Glimmora: afloat, its petals turning round it
def glimmora(n, x, y, z, s, view):
    if n == "body_e":
        x, z = spin(x * .80, z * .80, 9 * s); y = y * .62 + .1
    elif n in ("eye", "body_a", "head_a"):                     # (the face, bigger)
        x, y, z = x * 1.9, y, z * 1.9
        if y < -.3:
            y = -.3 + (y + .3) * .36; x *= .8; z *= .8
    else:
        x, y, z = x * 1.2, y, z * 1.2
        if y > .6:
            y = .6 + (y - .6) * .7
    return x, y, z


# ---- Tatsugiri: the one whose form it is sits in the middle with the roe, the other two at its sides
def tatsugiri(lead, left, right):
    def fix(n, x, y, z, s, view):
        if n == "efe":
            return x * .95, y * .95, z * .8
        k = n[-1] if n.startswith("body") else lead
        y = -.1 + (y + .1) * (.62 if y > -.1 else 1.1)
        if k == lead:
            return x * 1.7, y, z * 1.6 + .10 + .008 * s
        side = 1 if k == left else -1
        x, y = spin(x * 1.5, y, 34 * side)
        return x + .25 * side, y + .02, z * 1.4 + .0 - .008 * s * side
    return fix


# ---- Baxcalibur: head and tail up, the blade swinging from side to side as it walks
def baxcalibur(n, x, y, z, s, view):
    if n in ("jaw", "eye", "lower_eyelid", "upper_eyelid", "tongue") or (n == "body" and z > 1.72 and y < .35):
        x, y, z = about((x, y, z), (0, -.12, 1.75), 2.1, 1.95)
        return x, y, z - .42
    if n == "body" and z > 1.15 and y > .3:
        w = y - .3; y = .3 + w * .58
        if view:                                               # (straight up at rest, over one shoulder, then the other: Jordan)
            x += w * .72 * s; y = .3 + w * .3; z += w * (.1 if s else .22); x *= 1 if s else 3.2
        return x, y, z - .28
    if y > .3:
        y = .3 + (y - .3) * .62
    return x * 1.12, y * 1.08, z * .82 if z > 0 else z


ARMS = lambda y, z=0: [("left_arm_01", "Y", y), ("right_arm_01", "Y", -y), ("left_arm_01", "Z", -z), ("right_arm_01", "Z", z)]
F = dict(cell=48)
POSES = {
    "398": dict(F, size=33, hide=("left_closed_wing", "right_closed_wing"), views=("", "left", "right"),
                fix=staraptor, turns=lambda s: [("tail_01", "X", 6 * s)]),
    "623": dict(F, size=37, hide=("left_rocket", "right_rocket", "eyelash_b", "eyelash_c", "eyelash_d", "eyelash_e"),
                fix=golurk, turns=lambda s: ARMS(-16) + legs(s, 20, ("leg_01", 1), ("arm_01", -.7))),
    "678": dict(F, size=32, fix=meowstic,
                turns=lambda s: legs(s, 14, ("leg_01", 1)) + [("tail_a_01", "X", -62 + 4 * s), ("tail_b_01", "X", -38 - 4 * s), ("tail_a_01", "Z", 24),
                                                              ("tail_b_01", "Z", -24)]),
    "740": dict(F, size=34, fix=crabominable,
                turns=lambda s: ARMS(-48 - 4 * s) + [("left_hand", "Y", -36), ("right_hand", "Y", 36)] + legs(s, 18, ("leg_a_01", 1), ("leg_b_01", -1))),
    "768": dict(F, size=33, fix=golisopod,
                turns=lambda s: ARMS(38 + 3 * s, 28) + legs(s, 16, ("leg_a_01", 1), ("leg_b_01", -1))),
    "801": dict(F, size=35, hide=("ball_c", "ball_d", "blaster"), views=("", "left", "right"), fix=magearna,
                turns=lambda s: ARMS(50 + 4 * s, 10) + legs(s, 14, ("leg_01", 1))),
    "807": dict(F, size=31, fix=zeraora,
                turns=lambda s: ARMS(52, 18) + legs(s, 24, ("leg_01", 1), ("arm_01", -.8)) + [
                    ("left_tail_01", "X", 48), ("right_tail_01", "X", 48), ("left_tail_01", "Z", -20 + 4 * s), ("right_tail_01", "Z", 20 + 4 * s)]),
    "952": dict(F, size=33, fix=scovillain,
                turns=lambda s: legs(s, 20, ("leg_01", 1), ("arm_01", -1)) + [("tail_01", "Z", 5 * s)]),
    "970": dict(F, size=32, hide=("head_b",), fix=glimmora, turns=lambda s: []),
    **{"978" + k: dict(F, size=32, hide=("ikura_b", "ikura_c"), fix=tatsugiri(*who),
                       turns=lambda s: [(f"tail_c_0{i}", "X", 28) for i in (1, 2, 3)])      # (Curly's tail is always up)
       for k, who in (("", "cba"), ("_droopy", "bac"), ("_stretchy", "acb"))},
    "998": dict(F, size=33, views=("", "front", "back"), fix=baxcalibur,
                turns=lambda s: ARMS(42, 30) + legs(s, 18, ("leg_01", 1)) + [("tail_01", "X", 34), ("tail_04", "X", 14), ("tail_01", "Z", 6 * s)]),
}
