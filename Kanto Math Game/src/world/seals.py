"""Seals and Ball Capsules (HeartGold / SoulSilver, as Diamond / Pearl; Johto gaps 12-14).
- The Seal Case: the twin in Moomoo Farm's barn gives it once Miltank is well again (SoulSilver's R39R0201); her sister
  gives a handful of Seals for the trouble. A girl in Olivine's northeast house gives one to three random Seals once a day
  (T26R0501's GiveRandomSeal: "I can give you better ones tomorrow!").
- Seals are kept in story_flags["seals"] {kind: count}; up to 99 of a kind (the Case is full past it).
- A Pokemon's Ball Capsule: pokemon.capsule = [{"s": kind, "x", "y"}...] (up to 8 Seals; x, y from -1 to 1 across the
  capsule), stuck on in the Ball Capsule screen (src/states/systems/ball_capsules.py, from the Seal Case in the Bag). A Seal
  on a capsule comes out of the Case; taken off, it goes back.
- In battle, as your Pokemon comes out of its Ball, its Seals burst out round it (src/vfx/seal_burst.py).
Events {"world": "seals", "case" | "twin_seals" | "daily": true, "lines": [their usual words]}."""
import datetime
import math
import random

import pygame

MAX_KIND = 99
MAX_ON_CAPSULE = 8

# (the families, their letters, colours: Diamond / Pearl's Seals, A-F the colour runs)
FAMILIES = {"HEART": "ABCDEF", "STAR": "ABCDEF", "LINE": "ABCD", "SMOKE": "ABCD", "ELE": "ABCD", "FOAMY": "ABCD", "FIRE": "ABCD",
            "PARTY": "ABCD", "FLORA": "ABCDEF", "SONG": "ABCD"}
LETTERS = [chr(c) for c in range(ord("A"), ord("Z") + 1)] + ["?", "!"]
COLOURS = {"A": (240, 90, 120), "B": (250, 170, 60), "C": (250, 225, 80), "D": (110, 200, 110), "E": (90, 160, 240),
           "F": (190, 120, 230)}
NAMES = {"ELE": "Ele", "FOAMY": "Foamy"}
KINDS = [f"{f}_{v}" for f, vs in FAMILIES.items() for v in vs] + [f"LETTER_{c}" for c in LETTERS]


def label(kind):
    if kind.startswith("LETTER_"):
        return f"Seal {kind[7:]}"
    f, v = kind.rsplit("_", 1)
    return f"{NAMES.get(f, f.title())} Seal {v}"


def case(story):
    return story.story_flags.setdefault("seals", {})


def has_case(story):
    return story.inventory.get("SEAL_CASE", 0) > 0


def add(story, kind, n=1):
    """Into the Case, up to 99 of a kind. How many went in."""
    c = case(story)
    put = max(0, min(n, MAX_KIND - int(c.get(kind, 0))))
    if put:
        c[kind] = int(c.get(kind, 0)) + put
    return put


def take(story, kind):
    c = case(story)
    if int(c.get(kind, 0)) <= 0:
        return False
    c[kind] = int(c[kind]) - 1
    if not c[kind]:
        c.pop(kind)
    return True


def stick(story, mon, kind, x, y):
    """A Seal from the Case onto a Pokemon's capsule (False: none left, or the capsule has 8)."""
    cap = list(getattr(mon, "capsule", None) or [])
    if len(cap) >= MAX_ON_CAPSULE or not take(story, kind):
        return False
    cap.append({"s": kind, "x": round(max(-1.0, min(1.0, x)), 3), "y": round(max(-1.0, min(1.0, y)), 3)})
    mon.capsule = cap
    return True


def peel(story, mon, i):
    """A Seal off a capsule, back into the Case."""
    cap = list(getattr(mon, "capsule", None) or [])
    if 0 <= i < len(cap):
        add(story, cap.pop(i)["s"])
        mon.capsule = cap


def _gift(story, kinds):
    lines = []
    for k in kinds:
        if add(story, k):
            lines.append(f"The {label(k)} was put away in the Seal Case.")
        else:
            lines.append("Your Seal Case is full!")
            break
    return lines


def event(state_, ev, lines, show):
    story = state_.game.story_manager
    flags = story.story_flags
    usual = list(lines or ["..."])
    if ev.get("case"):   # (the twin: the Seal Case, once Miltank is well)
        if has_case(story):
            show(usual)
            return
        story.inventory["SEAL_CASE"] = 1
        show(["Thank you! Moomoo is totally healthy again! I'll give you this Seal Case for your trouble.",
              f"{getattr(state_.game, 'player_name', 'You')} received the SEAL CASE!",
              "You can dress up your Poke Balls! Open the Seal Case in your Bag, stick Seals any way you like on a Ball Capsule, "
              "then put the Capsule on one of your Pokemon."])
        return
    if ev.get("twin_seals"):   # (her sister: a handful of Seals, once)
        if flags.get("johto_twin_seals"):
            show(usual)
            return
        if not has_case(story):
            show(["Shocking! I really want to give you some Seals, but you don't have a Seal Case...",
                  "But don't you worry. My sister can give you a Seal Case!"])
            return
        flags["johto_twin_seals"] = True
        show(["Thank you! Moomoo is totally healthy again! I'll give you these Seals for your trouble."]
             + _gift(story, ["HEART_A", "STAR_A", "FLORA_A"]))
        return
    if ev.get("daily"):   # (Olivine's little girl: one to three random Seals a day)
        today = datetime.date.today().isoformat()
        if flags.get("johto_seal_girl_day") == today:
            show(["I can give you better ones tomorrow!"])
            return
        if not has_case(story):
            show(usual + ["Huh? You don't have a Seal Case? I was gonna give you some Seals..."])
            return
        flags["johto_seal_girl_day"] = today
        kinds = [random.choice(KINDS) for _ in range(random.randint(1, 3))]
        show(["My sister gave me a lot of Seals! Here, have some!"] + _gift(story, kinds) + ["Stick them on your Ball Capsules!"])
        return
    show(usual)


# ---- drawing (ours, in code: each family's shape in its colour)

def colour(kind):
    if kind.startswith("LETTER_"):
        return (245, 245, 245)
    return COLOURS.get(kind[-1], (240, 240, 240))


def _star(cx, cy, r, n=5, inner=0.45, turn=-math.pi / 2):
    pts = []
    for i in range(n * 2):
        a = turn + i * math.pi / n
        rr = r if i % 2 == 0 else r * inner
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    return pts


def draw_seal(surf, kind, center, size, alpha=255, font=None):
    """One Seal at center, about size pixels across."""
    cx, cy = center
    r = max(2, size // 2)
    col = colour(kind)
    tmp = pygame.Surface((r * 2 + 4, r * 2 + 4), pygame.SRCALPHA)
    c = (r + 2, r + 2)
    fam = kind.rsplit("_", 1)[0]
    if fam == "HEART":
        pygame.draw.circle(tmp, col, (c[0] - r // 2, c[1] - r // 4), r // 2 + 1)
        pygame.draw.circle(tmp, col, (c[0] + r // 2, c[1] - r // 4), r // 2 + 1)
        pygame.draw.polygon(tmp, col, [(c[0] - r, c[1] - r // 6), (c[0] + r, c[1] - r // 6), (c[0], c[1] + r)])
    elif fam == "STAR":
        pygame.draw.polygon(tmp, col, _star(c[0], c[1], r))
    elif fam == "FLORA":
        for i in range(5):
            a = i * 2 * math.pi / 5
            pygame.draw.circle(tmp, col, (int(c[0] + r * 0.5 * math.cos(a)), int(c[1] + r * 0.5 * math.sin(a))), max(2, r // 2))
        pygame.draw.circle(tmp, (255, 235, 120), c, max(2, r // 3))
    elif fam == "LINE":
        pygame.draw.line(tmp, col, (c[0] - r, c[1]), (c[0] + r, c[1]), max(2, r // 3))
    elif fam == "SMOKE":
        for dx, dy, k in ((-0.4, 0.2, 0.55), (0.35, 0.25, 0.5), (0, -0.25, 0.6)):
            pygame.draw.circle(tmp, col + (170,), (int(c[0] + dx * r), int(c[1] + dy * r)), max(2, int(r * k)))
    elif fam == "ELE":
        pygame.draw.lines(tmp, col, False, [(c[0] - r * 0.3, c[1] - r), (c[0] + r * 0.2, c[1] - r * 0.1),
                                            (c[0] - r * 0.2, c[1] + r * 0.1), (c[0] + r * 0.3, c[1] + r)], max(2, r // 3))
    elif fam == "FOAMY":
        pygame.draw.circle(tmp, col, c, r, max(1, r // 4))
        pygame.draw.circle(tmp, (255, 255, 255), (c[0] - r // 3, c[1] - r // 3), max(1, r // 5))
    elif fam == "FIRE":
        pygame.draw.polygon(tmp, col, [(c[0], c[1] - r), (c[0] + r * 0.7, c[1] + r * 0.3), (c[0], c[1] + r), (c[0] - r * 0.7, c[1] + r * 0.3)])
        pygame.draw.circle(tmp, (255, 240, 150), (c[0], int(c[1] + r * 0.35)), max(2, r // 3))
    elif fam == "PARTY":
        for i in range(6):
            a = i * math.pi / 3
            pygame.draw.circle(tmp, COLOURS["ABCDEF"[i]], (int(c[0] + r * 0.6 * math.cos(a)), int(c[1] + r * 0.6 * math.sin(a))), max(1, r // 4))
    elif fam == "SONG":
        pygame.draw.circle(tmp, col, (int(c[0] - r * 0.3), int(c[1] + r * 0.5)), max(2, r // 3))
        pygame.draw.line(tmp, col, (c[0] - r * 0.3 + r // 3, c[1] + r * 0.5), (c[0] - r * 0.3 + r // 3, c[1] - r), max(1, r // 5))
        pygame.draw.line(tmp, col, (c[0] - r * 0.3 + r // 3, c[1] - r), (c[0] + r * 0.6, c[1] - r * 0.6), max(1, r // 5))
    else:   # (a letter)
        f = font or pygame.font.Font(None, max(10, int(size * 1.3)))
        t = f.render(kind[7:], True, col)
        o = f.render(kind[7:], True, (40, 40, 60))
        for d in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            tmp.blit(o, o.get_rect(center=(c[0] + d[0], c[1] + d[1])))
        tmp.blit(t, t.get_rect(center=c))
    if alpha < 255:
        tmp.set_alpha(alpha)
    surf.blit(tmp, tmp.get_rect(center=(int(cx), int(cy))))
