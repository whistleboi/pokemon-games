"""Perrin's photo survey in the Timeless Woods (Paldea gap G14, 12-15; The Teal Mask's Bloodmoon Beast quest). You and
Perrin wait in the tent for a foggy night, then you photograph 10 of the 15 kinds of Pokemon out in the woods, on foot.
The Pokemon stand where Scarlet's own survey scene stands them (assets/data/paldea_photos.json, made by
kanto_handoff/paldea_rom_tools/photo_hunt.py): some up in the trees, some on their rounds, some that run off when you come
close and turn up elsewhere, and Duskull that fade in and out. Only on the 3D map; on a flat map Perrin tells it in lines.

    camp      (event "step": "camp")   Perrin at her tent: what she's after, then the survey; during it, how it goes or
                                       ending it early (your photos are kept)
    PHOTO     the map's button during the survey: the Pokemon you face, photographed from where you stand (the live 3D
              view from your eyes), shown, saved in the photos folder, and Perrin's word on it
    the 10th  back to the camp: Perrin's slump, and the one sign left on her Pokemon Searcher (flag pd_kt_photos)
    the Beast the map's own scene ("KITAKAMI_TIMELESS_WOODS" in dev/builders/town_maps/paldea.py), then its battle

story_flags: "pd_kt_camp" (she has explained), "pd_kt_survey" (it's on), "pd_kt_shots" [species], "pd_kt_fled" [tags],
"pd_kt_photos" (done), "pd_kt_hunt" (the foggy night the Beast is out: till it's beaten). The two nights are
assets/data/night_tint.json's rules; the fog is fog() here."""
import json
import math
import os

import pygame

AREA = "KITAKAMI_TIMELESS_WOODS"
SURVEY, HUNT, SHOTS, FLED = "pd_kt_survey", "pd_kt_hunt", "pd_kt_shots", "pd_kt_fled"
NEED = 10
CAMP, CAMP_YOU = (429, 240), (429, 241)
FOG = {"color": [210, 195, 150], "near": 5, "far": 26}   # (seen through night_tint: a grey-blue)
TENT = "sv_perrin_tent"
TENT_K = 1.5 * 0.75   # (1.5 as Scarlet's scene has it; the prop is in metres, our tiles 2 m, and people here 1.5 times life size)
SEE, SIDE = 22.0, 40.0    # (tiles and degrees from the way you face: what the camera can pick out)
SCARE = 3.0               # (tiles: the shy ones run)
RUN_MS, SPEED = 2600, 1.4   # (how long one takes to run off; tiles a second on their rounds)
GHOST_ON, GHOST_ALL = 5200, 8000   # (Duskull: shown this long in each turn, ms)
W, H = 640, 400
_DATA = {}

# Perrin on each kind (ours, after hers), and where to look for the ones you're missing
SAID = {
    185: "Perrin: Sudowoodo! In this fog I'd have walked right past that 'tree'.",
    607: "Perrin: Litwick! Those tiny flames drifting in the dark... gorgeous.",
    856: "Perrin: A Hatenna. A quiet forest must suit it perfectly.",
    74: "Perrin: Geodude! Watch your step, or you'll be tripping over those.",
    757: "Perrin: Salandit - out hunting in the dark, I'd bet.",
    738: "Perrin: A Vikavolt! With jaws like that, the picture takes itself!",
    314: "Perrin: Illumise! They say there's always a Volbeat nearby.",
    273: "Perrin: That's an acorn. No - it's a Seedot! Good eye!",
    167: "Perrin: Spinarak! Is it stringing up a new web, do you think?",
    819: "Perrin: Skwovet! Looking for a midnight snack up there, I bet.",
    270: "Perrin: Lotad, just drifting along. What a life!",
    602: "Perrin: Tynamo! How did you even spot something that small?",
    313: "Perrin: Volbeat! They draw pictures in the air with that light.",
    355: "Perrin: Brr, a Duskull! That one gives the night some character.",
    163: "Perrin: Hoothoot! One day I'll catch one switching feet."}
HINT = [((167, 273, 819), "Perrin: Don't forget to look up! There's plenty living in the trees."),
        ((270, 602), "Perrin: Have you been by the water yet, over in the northwest?"),
        ((738,), "Perrin: Hear that crackling, east of camp? Something electric's up there..."),
        ((185, 856, 607), "Perrin: The shy ones bolt if you get close. Take the picture before they do!"),
        ((74,), "Perrin: Mind your feet around the rocks - not all of them are rocks."),
        ((355,), "Perrin: The Ghost types come and go. Keep your finger on the shutter!"),
        ((163, 313), "Perrin: Some of them never sit still. Wait on their path and let them come to you."),
        ((757,), "Perrin: There are warm little caves north of here. Something's bound to like those."),
        ((314,), "Perrin: Where there's a Volbeat, there's an Illumise...")]
SHY_PERRIN = ["Perrin: Hm? Did you just take one of me?", "Perrin: Was I smiling, at least? I'm never on this side of the camera...",
              "Perrin: Hey, quit it! The Pokemon! Take the Pokemon!"]


def _flags(state):
    return state.game.story_manager.story_flags


def data(game=None):
    root = getattr(getattr(game, "assets", None), "assets_dir", None) or "assets"
    if root not in _DATA:
        try:
            with open(os.path.join(root, "data", "paldea_photos.json"), encoding="utf-8") as f:
                _DATA[root] = json.load(f)
        except (OSError, ValueError):
            _DATA[root] = {"pokemon": [], "tent": None}
    return _DATA[root]


def here(state):
    return getattr(state, "area_key", None) == AREA and not getattr(state, "room", None)


def live(state):
    f = getattr(state, "_live", None)
    return bool(f and f())


def on(state):
    """The survey is under way where you are."""
    return here(state) and bool(_flags(state).get(SURVEY)) and live(state)


def fog(state, was):
    """The map's fog: the survey's and the Beast's nights; else its own."""
    if not here(state):
        return was
    fl = _flags(state)
    if fl.get(HUNT) and fl.get("pd_kt_ursaluna"):   # (it's been met: the night is over)
        fl.pop(HUNT, None)
    return FOG if fl.get(SURVEY) or fl.get(HUNT) else was


# ------------------------------------------------------------------------------------------------- the Pokemon out there
def spot(e, now, ran=None):
    """Where one is now: ((x, y, height), the way it faces). ran: when it ran off (ms; 0: already there), or None."""
    way = e.get("way")
    if ran is not None and e.get("away"):
        a, b = e["at"], e["away"]
        k = 1.0 if not ran else min(1.0, max(0.0, (now - ran) / RUN_MS))
        if k >= 1.0:
            return tuple(b), (0, 1)
        dx, dy = b[0] - a[0], b[1] - a[1]
        n = math.hypot(dx, dy) or 1.0
        d = 9.0 * k   # (nine tiles off into the fog, then it's at its other spot)
        return (a[0] + dx / n * d, a[1] + dy / n * d, a[2] + (b[2] - a[2]) * d / n), _way(dx, dy)
    if not way:
        return tuple(e["at"]), (0, 1)
    pts = list(way) + list(way[-2:0:-1])   # (there and back)
    legs = [math.dist(pts[i][:2], pts[(i + 1) % len(pts)][:2]) for i in range(len(pts))]
    s = (now / 1000.0 * SPEED) % (sum(legs) or 1.0)
    for i, g in enumerate(legs):
        if s <= g and g > 0:
            a, b = pts[i], pts[(i + 1) % len(pts)]
            k = s / g
            return tuple(a[j] + (b[j] - a[j]) * k for j in range(3)), _way(b[0] - a[0], b[1] - a[1])
        s -= g
    return tuple(pts[0]), (0, 1)


def _way(dx, dy):
    return ((dx > 0) - (dx < 0), 0) if abs(dx) >= abs(dy) else (0, (dy > 0) - (dy < 0))


def shown(e, now):
    """Duskull fade in and out; the rest are always there."""
    return e["id"] != 355 or (now + 1700 * (sum(map(ord, e["tag"])) % 5)) % GHOST_ALL < GHOST_ON


def around(state, now=None):
    """The Pokemon out near you: [(entry, (x, y, height), facing, running off)]. The shy ones run when you're close."""
    now = pygame.time.get_ticks() if now is None else now
    px, py = state.player
    fled = _flags(state).get(FLED) or []
    ran = state.__dict__.setdefault("_photo_ran", {})
    out = []
    for e in data(state.game)["pokemon"]:
        tag = e["tag"]
        r = ran.get(tag, 0 if tag in fled else None)
        at, way = spot(e, now, r)
        d = math.hypot(at[0] - px, at[1] - py)
        if d > SEE + 12:
            continue
        if r is None and e.get("away") and d < SCARE:
            ran[tag] = r = max(1, now)
            _flags(state)[FLED] = sorted(set(fled) | {tag})
            fled = _flags(state)[FLED]
        if shown(e, now):
            out.append((e, at, way, bool(r) and now - r < RUN_MS))
    return out


def _tall(pid, img):
    from src.states.overworld import dungeon as dn
    from src.states.overworld.walk_town import LIVE_SPRITE
    return dn.follower_height(type("_M", (), {"id": pid})(), img, LIVE_SPRITE)


def live_sprites(state, sprites, sc, now=None):
    """The survey's Pokemon, drawn at their own heights (the trees, the air)."""
    if not on(state):
        return
    for e, (x, y, h), way, _run in around(state, now):
        img = state._mon_img(e["id"], state._live_face(way) if hasattr(state, "_live_face") else way)
        if img is not None:
            sprites.append((img, (x + 0.5, h, sc.wz(int(x), int(y)) + (y - int(y)) + 0.5), _tall(e["id"], img)))


def props(state, sc):
    """Perrin's tent, Scarlet's own, from the night it goes up till the Beast is met."""
    fl = _flags(state) if here(state) else {}
    t = data(state.game).get("tent")
    if not t or not fl.get("pd_kt_ariados") or fl.get("pd_kt_ursaluna"):
        return []
    from src.dungeon import live3d
    p = live3d.prop(state.game, TENT)
    if p is None:
        return []
    return [(p, (t[0] + 0.5, t[2], sc.wz(int(t[0]), int(t[1])) + t[1] % 1 + 0.5), False, (0.0, 0.0, TENT_K))]


# --------------------------------------------------------------------------------------------------------- the camera
def _look_way(state):
    """The way you look, as (x, y) on the map (your own facing: the live view turns with it)."""
    return getattr(state, "facing", (0, 1)) or (0, 1)


def reach(pid):
    """How near it has to be for a clear picture (tiles): the bigger, the further."""
    from src.states.overworld import dungeon as dn
    return 7.0 + 4.0 * min(1.5, float((dn._DEX_H or {}).get(pid) or 0.6))


def aim(state, now=None):
    """What the camera gets: ("ok" | "old" | "run" | "far", entry, at) or (None, None, None)."""
    px, py = state.player
    fx, fy = _look_way(state)
    shots = _flags(state).get(SHOTS) or []
    best = None
    for e, at, _w, run in around(state, now):
        dx, dy = at[0] - px, at[1] - py
        d = math.hypot(dx, dy)
        if d > SEE:
            continue
        if d > 0.8:
            off = abs(math.degrees(math.atan2(dx * fy - dy * fx, dx * fx + dy * fy)))
            if off > SIDE:
                continue
        kind = "run" if run else "far" if d > reach(e["id"]) else "old" if e["id"] in shots else "ok"
        key = (("ok", "run", "old", "far").index(kind), d)
        if best is None or key < best[0]:
            best = (key, kind, e, at)
    return best[1:] if best else (None, None, None)


def picture(state, e, at):
    """The photo: the live scene from your eyes, zoomed in on it; a white frame and its name."""
    import datetime
    sc = state._live()[0]
    px, py = state.player
    eye = (px + 0.5, state._live_height(px, py) + 1.3, sc.wz(px, py) + 0.55)
    img = state._mon_img(e["id"], (0, 1))
    tall = _tall(e["id"], img) if img is not None else 1.0
    at3 = (at[0] + 0.5, at[2], sc.wz(int(at[0]), int(at[1])) + (at[1] - int(at[1])) + 0.5)
    mid = (at3[0], at3[1] + tall * 0.45, at3[2])
    full, tries = math.dist(eye, mid), []
    for up in (0.0, 1.5, 3.0, 5.0):   # (a trunk or a rise between you: from over it, else from in front of it)
        c = sc.clip_eye(mid, (eye[0], eye[1] + up, eye[2]))
        tries.append((math.dist(c, mid), c))
        if tries[-1][0] >= min(2.5, 0.6 * full):
            break
    d, eye = tries[-1] if tries[-1][0] >= min(2.5, 0.6 * full) else max(tries, key=lambda t: t[0])
    if d < 1.5:   # (hemmed in on every side: from just off it, whatever is there)
        k = 1.5 / max(d, 0.05)
        d, eye = 1.5, tuple(mid[j] + (eye[j] - mid[j]) * k for j in range(3))
    cam = dict(state._live_cam(), eye=eye, target=mid, fov=max(7.0, min(55.0, math.degrees(2 * math.atan(tall * 1.25 / d)))))
    figs = [(img, at3, tall)] if img is not None else []
    for o, p, way, _r in around(state):
        if o is not e:
            i2 = state._mon_img(o["id"], way)
            if i2 is not None:
                figs.append((i2, (p[0] + 0.5, p[2], sc.wz(int(p[0]), int(p[1])) + (p[1] - int(p[1])) + 0.5), _tall(o["id"], i2)))
    pic = sc.render((W, H), cam, sprites=figs)
    out = pygame.Surface((W + 24, H + 64))
    out.fill((250, 250, 246))
    out.blit(pic, (12, 12))
    font = state.game.assets.fonts.get("label") or pygame.font.Font(None, 28)
    t = font.render("Timeless Woods - %s - %s" % (e["name"], datetime.date.today().isoformat()), True, (40, 40, 48))
    out.blit(t, ((out.get_width() - t.get_width()) // 2, H + 12 + (52 - t.get_height()) // 2))
    return out


def hint(shots):
    for kinds, line in HINT:
        if not any(k in shots for k in kinds):
            return line
    return "Perrin: There are still a few we haven't met. Keep looking!"


def snap(state, now=None):
    """The PHOTO button."""
    from src.states.overworld.common import _say_then
    from src.states import photo_club
    from src.world import rides
    game, fl = state.game, _flags(state)
    if rides.active(state):
        return _say_then(state, ["(You'd scare everything off riding up like this. Better to go on foot.)"], lambda: None)
    kind, e, at = aim(state, now)
    if kind is None:
        px, py = state.player
        fx, fy = _look_way(state)
        dx, dy = CAMP[0] - px, CAMP[1] - py
        if abs(dx) + abs(dy) <= 5 and dx * fx + dy * fy > 0:
            n = state.__dict__["_photo_shy"] = state.__dict__.get("_photo_shy", -1) + 1
            return _say_then(state, [SHY_PERRIN[min(n, len(SHY_PERRIN) - 1)]], lambda: None)
        return _say_then(state, ["(Click!)", "Perrin: Um... is there a Pokemon in this one?"], lambda: None)
    if kind == "far":
        return _say_then(state, ["(Click!)", "Perrin: It's just a speck... Can you get any closer?"], lambda: None)
    if kind == "run":
        return _say_then(state, ["(Click!)", "Perrin: All blurry! It was already running away."], lambda: None)
    pic = picture(state, e, at)
    path = photo_club.save(game, pic, prefix="paldea")
    fl["pd_photos"] = int(fl.get("pd_photos", 0) or 0) + 1
    if path:
        fl["pd_last_photo"] = path
    new = kind == "ok"
    if new:
        fl[SHOTS] = list(fl.get(SHOTS) or []) + [e["id"]]

    def after():
        n = len(fl.get(SHOTS) or [])
        if not new:
            return _say_then(state, ["Perrin: Nice one - but we've already got %s. Let's find another kind!" % e["name"]], lambda: None)
        lines = [SAID.get(e["id"], "Perrin: %s! Lovely." % e["name"]), "(%d of %d kinds photographed.)" % (min(n, NEED), NEED)]
        if n >= NEED:
            return _say_then(state, lines + ["Perrin: And that's the survey done! Come on back to camp!"], lambda: finish(state))
        lines.append("Perrin: One more and we're there!" if n == NEED - 1 else hint(fl[SHOTS]))
        _say_then(state, lines, lambda: None)
    game.change_state(photo_club.PhotoState(game, state, pic, after))


# ------------------------------------------------------------------------------------------------------------ the camp
def _go(state, lines):
    """Back by the tent, after a fade."""
    from src.states.overworld.area_transition import AreaTransitionState
    game = state.game
    game.walk_town_room = None
    game.walk_town_pos = (AREA, CAMP_YOU, (0, -1))
    game.change_state(AreaTransitionState(game, AREA, initial_message=lines))


def start(state):
    fl = _flags(state)
    fl[SURVEY] = True
    fl.pop(FLED, None)
    _go(state, ["(You wait in the tent until the fog rolls in...)", "Perrin: It won't get better than this. Off you go, partner - and good hunting!",
                "(Press PHOTO when you face a Pokemon. Photograph %d kinds!)" % NEED])


SLUMP = ["Perrin: Your photos and mine together... that's everything that comes out in this fog! We did it!",
         "Perrin: Now my Pokemon Searcher has to chew on it all. ...You've got a real eye, you know that?",
         "Perrin: Me, I'm in a slump. I was the prodigy once. Then the prizes stopped, and I forgot what I even wanted to photograph.",
         "Perrin: So when I heard of the Bloodmoon Beast, I was on the next boat. One picture like that, and maybe something in me would change.",
         "(Dingle-dee-dee! The Pokemon Searcher is done.)",
         "Perrin: Ha! That's the tune my dryer plays! ...Look - take away everything we photographed, and there's one sign left, off to the north.",
         "Perrin: That has to be it. Growlithe and I will be right behind you. Let's go, while the fog holds!"]


def finish(state):
    fl = _flags(state)
    fl.pop(SURVEY, None)
    fl.pop(FLED, None)
    fl["pd_kt_photos"] = True
    fl[HUNT] = True
    _go(state, SLUMP)


def camp(state):
    from src.states.overworld.common import _say_then
    from src.states.systems.pick_list import PickListState
    game, fl = state.game, _flags(state)
    if not live(state):   # (no 3D map: the survey told, as it was before 12-15)
        return _say_then(state, ["Perrin: The fog's thick... Let's photograph what lives here, and see what's left over.",
                                 "(You and Perrin photograph ten kinds of Pokemon in the fog.)"], lambda: finish(state))
    going = bool(fl.get(SURVEY))
    n = len(fl.get(SHOTS) or [])

    def chose(v):
        game.change_state(state)
        if v == "go":
            return start(state)
        if v == "end":
            fl.pop(SURVEY, None)
            fl.pop(FLED, None)
            return _go(state, ["Perrin: All right, that's a wrap for tonight! I'll hang on to your photos."])
        _say_then(state, ["Perrin: Good luck out there!" if going else "Perrin: Whenever you're ready. The fog isn't going anywhere."], lambda: None)

    def ask():
        rows = [("KEEP GOING", "no"), ("END THE SURVEY", "end")] if going else [("START THE SURVEY", "go"), ("NOT YET", "no")]
        game.change_state(PickListState(game, state, "THE PHOTO SURVEY", rows, chose))
    if going:
        lines = ["Perrin: How's it going, partner? That's %d of %d so far." % (n, NEED), hint(fl.get(SHOTS) or [])]
    elif not fl.get("pd_kt_camp"):
        fl["pd_kt_camp"] = True
        lines = ["Perrin: Dad's old tent! He wasn't using it. Meet our base for the Bloodmoon Beast survey!",
                 "Perrin: It's a wary one. So here's the plan: we photograph the Pokemon that come out on foggy nights, as many kinds as we can.",
                 "Perrin: I feed the photos to this Pokemon Searcher, it learns to ignore them - and whatever is left over is our Beast!",
                 "Perrin: Well, so the manual says. I got it at a thrift shop.",
                 "Perrin: We'll split the work: %d kinds for you. Get in close, big and clear - and on foot, no noisy rides!" % NEED]
    else:
        lines = ["Perrin: Ready to head out with the camera?"] + (["(%d of %d kinds photographed.)" % (n, NEED)] if n else [])
    _say_then(state, lines, ask)


def event(state, ev, lines, show):
    if ev.get("step") == "camp":
        return camp(state)
    show(lines)
