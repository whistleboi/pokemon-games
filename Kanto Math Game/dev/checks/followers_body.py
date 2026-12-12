
# Every form that can be seen on a map has its own following-Pokemon sheet (Jordan, 11-17: "any form variation
# or regional form change should have an accompanying overworld sprite"), normal and shiny, and the game picks it:
# for a Pokemon in your party (meta_id + form), for a map's bare id (a boss's 9103, "mon:2008") and a species
# with a form (201 "b", 6 "mega_x"). The forms that still need art are listed in kanto_handoff/FOLLOWER_FORMS.md.
import json
from src.states.overworld import dungeon as dn
from src.states.overworld.dungeon import DungeonState, follower_names

fails = 0


def check(c, m):
    global fails
    print(("   ok  " if c else "   FAIL ") + m)
    fails += 0 if c else 1


BASE = os.path.join(g.assets.assets_dir, "graphics", "dungeon", "followers")
fm = g.loader.area_data.get("FORM_MAP", {})
SAME_LOOK = {"shadow", "single", "own_tempo"}            # (looks like its species in the games: the species' sheet is right)
SAME_IDS = {7005, 3025}                                   # (Silvally Normal; Nown)
NEEDS_ART = set()   # (no walking art anywhere yet: FOLLOWER_FORMS.md)
NEEDS_ART_MEGA = set()
NEEDS_ART_UNOWN = set()
CRYSTAL = 9201                                            # (Crystal Onix: its sheet is another worker's, 95_crystal.png)


class _Mon:
    def __init__(self, pid, form="normal", shiny=False, meta=None, gender=None):
        self.id, self.form, self.is_shiny, self.gender = pid, form, shiny, gender
        if meta is not None:
            self.meta_id = meta


def first(mon, shiny):
    for n in follower_names(g, mon):
        for sub in (("shiny", "") if shiny else ("",)):
            if os.path.isfile(os.path.join(BASE, sub, n + ".png")):
                return (sub + "/" if sub else "") + n
    return None


def own(mon, species):
    """(normal, shiny) sheet names the game picks, and whether both are the form's own (not the species')."""
    a, b = first(mon, False), first(mon, True)
    return a, b, a not in (None, str(species)) and b not in (None, "shiny/" + str(species), str(species))


print("1) every FORM_MAP form: its own sheet, from a party Pokemon and from a bare id")
gaps, checked = [], 0
for k, m in sorted(fm.items(), key=lambda kv: int(kv[0])):
    fid, sp, form = int(k), int(m.get("id", 0)), str(m.get("form", "normal")).lower()
    if form in SAME_LOOK or fid in SAME_IDS or fid == CRYSTAL:
        continue
    checked += 1
    for mon, how in ((_Mon(fid, form, meta=sp), "party"), (_Mon(fid), "bare id")):
        a, b, ok = own(mon, sp)
        if fid in NEEDS_ART:
            gaps.append(f"{fid} {m.get('name')}")
            print(f"   gap  {fid} {m.get('name')} ({how}): needs art, species sheet for now ({a})")
            break
        check(ok, f"{fid} {m.get('name')} ({how}): {a} / {b}")

print("2) Pinkan and Valencia: every one recoloured, normal and shiny")
orange = json.load(open(os.path.join(g.assets.assets_dir, "data", "orange_area_data.json"), encoding="utf-8"))["FORM_MAP"]
for k, m in sorted(orange.items()):
    if m.get("form") in ("pinkan", "valencia"):
        n = f"{m['id']}_{m['form']}"
        check(os.path.isfile(os.path.join(BASE, n + ".png")) and os.path.isfile(os.path.join(BASE, "shiny", n + ".png")),
              f"{k} {m['name']}: {n}.png + shiny")

print("3) Megas / Primals by the form the battle gives (mega_x...) and Unown's letters")
mf = json.load(open(os.path.join(g.assets.assets_dir, "data", "mega_forms.json"), encoding="utf-8"))
for sp, forms in sorted(mf.items(), key=lambda kv: int(kv[0])):
    for f in forms:
        if sp in NEEDS_ART_MEGA:
            continue
        a, b, ok = own(_Mon(int(sp), f["form"]), sp)
        check(ok, f"{f['name']} ({sp} {f['form']}): {a} / {b}")
a, b, ok = own(_Mon(658, "ash"), 658)
check(ok, f"Ash-Greninja: {a} / {b}")
a, b, ok = own(_Mon(964, "hero"), 964)
check(ok, f"Palafin Hero Form: {a} / {b}")
a, b, ok = own(_Mon(150, "shadow"), 150)   # (no shiny sheet: it keeps its own colours)
check(ok, f"Shadow Mewtwo: {a} / {b}")
for sp, f in ((1024, "terastal"), (1024, "stellar"), (670, "eternal"), (876, "female")):   # (shinies from the games' models, 12-12)
    a, b, ok = own(_Mon(sp, f), sp)
    check(ok and b.startswith("shiny/"), f"{sp} {f}: {a} / {b}")
a, b, ok = own(_Mon(521, gender="F"), 521)
check(ok and b == "shiny/521_female", f"female Unfezant: {a} / {b}")
check("890_gmax.png" in g.assets.shiny_sprite_map, "Eternamax Eternatus has a shiny battle picture")
for letter in "bcdefghijklmnopqrstuvwxyz":   # (the A is 201.png itself)
    a, b, ok = own(_Mon(201, letter), 201)
    check(ok, f"Unown {letter.upper()}: {a} / {b}")
for f in ("question", "exclamation"):
    a, b, ok = own(_Mon(201, f), 201)
    check(ok, f"Unown {f}: {a} / {b}")

print("4) the game's own loader picks the sheet (a party Pinkan Butterfree; a map boss's bare 3003; Alolan by form)")
loaded = []
party_pinkan = mk(9103)
_load = pygame.image.load
pygame.image.load = lambda p, *a: (loaded.append(os.path.basename(os.path.dirname(p)) + "/" + os.path.basename(p)) if isinstance(p, str) else None, _load(p, *a))[1]


class _Stub:
    game = g
    _sprite = DungeonState._sprite
    _trainer_scale = lambda self: 2
    _jumbo = lambda self, c: c


try:
    for mon, want in ((party_pinkan, "followers/12_pinkan.png"), (_Mon(3003), "followers/6_mega_y.png"),
                      (_Mon(50, "alolan"), "followers/2008.png"), (_Mon(9517, shiny=True), "shiny/130_valencia.png"),
                      (_Mon(479, "heat"), "followers/479_heat.png"), (_Mon(25, gender="F"), "followers/25_female.png")):
        loaded.clear()
        img = DungeonState._follower_img(_Stub(), mon, (0, 1))
        check(img is not None and loaded and loaded[0] == want, f"{getattr(mon, 'display_name', mon.id)} {mon.form}: {loaded[:1]}")
finally:
    pygame.image.load = _load

# Gigantamax (12-12): the sheets had their back where "left" goes, and the enlarged steps were mixed up between Pokemon.
class _Giant(_Stub):
    _jumbo = DungeonState._jumbo


_giants, _wrong = _Giant(), []
_ticks, pygame.time.get_ticks = pygame.time.get_ticks, lambda: 0
try:
    for _n in sorted(f[:-4] for f in os.listdir(BASE) if f.endswith("_gmax.png") and f.count("_") == 1):
        _sheet = pygame.image.load(os.path.join(BASE, _n + ".png")).convert_alpha()
        _w, _h = _sheet.get_width() // 4, _sheet.get_height() // 4
        _cells = [_sheet.subsurface((0, _r * _h, _w, _h)) for _r in range(4)]
        _box = None
        for _c in range(4):
            for _r in range(4):
                _b = _sheet.subsurface((_c * _w, _r * _h, _w, _h)).get_bounding_rect()
                _box = _b if _box is None else _box.union(_b)
        for _r, _face in enumerate(((0, 1), (-1, 0), (1, 0), (0, -1))):
            _img = DungeonState._follower_img(_giants, _Mon(int(_n.split("_")[0]), "gmax"), _face)
            _k = _img.get_width() // _box.w
            _want = pygame.transform.scale(_cells[_r].subsurface(_box), (_box.w * _k, _box.h * _k))
            if pygame.image.tobytes(_img, "RGBA") != pygame.image.tobytes(_want, "RGBA"):
                _wrong.append((_n, _face))
finally:
    pygame.time.get_ticks = _ticks
check(not _wrong, f"every Gigantamax shows its own sheet's row each way it walks {_wrong[:4]}")


def _across(name):
    """How far a sheet's left row is from its right row mirrored (0 alike), and its back row from its right row mirrored."""
    s = pygame.image.load(os.path.join(BASE, name)).convert_alpha()
    w, h = s.get_width() // 4, s.get_height() // 4
    m = [pygame.mask.from_surface(s.subsurface((0, r * h, w, h))) for r in range(4)]
    right = pygame.mask.from_surface(pygame.transform.flip(s.subsurface((0, 2 * h, w, h)), True, False))

    def off(a):
        return min(a.count() + right.count() - 2 * a.overlap_area(right, (dx, dy)) for dx in range(-8, 9, 2) for dy in range(-6, 7, 2))
    return off(m[1]), off(m[3])


_turned = [n for n in ("9_gmax.png", "52_gmax.png", "131_gmax.png", "809_gmax.png", "861_gmax.png", "892_gmax.png",
                       "shiny/809_gmax.png", "shiny/892_gmax.png") if _across(n)[0] >= _across(n)[1]]
check(not _turned, f"a Gigantamax's second row is its left side, not its back {_turned}")

# Every sheet's rows are down, left, right, up (12-12: Galar's forms and Dreepy stood as down, up, left, right, and two
# shinies had left and right the wrong way round): the left row is the right row's mirror, the back row is not; and a
# shiny's rows face the way its normal sheet's do.
import numpy as np


def _rows(path):
    a = pygame.surfarray.array_alpha(pygame.transform.scale(pygame.image.load(path).convert_alpha(), (256, 256))).T > 40
    return [a[r * 64:r * 64 + 64, :64] for r in range(4)]


def _tight(m):
    ys, xs = np.nonzero(m)
    return m[ys.min():, xs.min():xs.max() + 1] if len(ys) else m[:1, :1]


def _unlike(a, b):
    """How unlike two shapes are, b mirrored, both standing at the bottom left of their own box."""
    a, b = _tight(a), _tight(b)[:, ::-1]
    h, w = max(a.shape[0], b.shape[0]), max(a.shape[1], b.shape[1])
    x, y = np.zeros((2, h, w), bool)
    x[h - a.shape[0]:, :a.shape[1]] = a
    y[h - b.shape[0]:, :b.shape[1]] = b
    return int((x != y).sum())


_mixed, _apart, _normal = [], [], {}
for _d in ("", "shiny"):
    for _f in sorted(os.listdir(os.path.join(BASE, _d))):
        if not _f.endswith(".png"):
            continue
        _r = _rows(os.path.join(BASE, _d, _f))
        if _f != "858.png" and _unlike(_r[2], _r[3]) * 2 < _unlike(_r[1], _r[2]) - 40:
            _mixed.append(_d + "/" + _f)
        if not _d:
            _normal[_f] = _r
        elif _f in _normal:
            _n = _normal[_f]
            _as_is = int((_r[1] != _n[1]).sum() + (_r[2] != _n[2]).sum())
            if int((_r[1] != _n[2]).sum() + (_r[2] != _n[1]).sum()) * 2 < _as_is:
                _apart.append(_f)
check(not _mixed, f"no sheet has its back where its left side belongs {_mixed[:6]}")
check(not _apart, f"every shiny faces the way its normal sheet does {_apart[:6]}")

print(f"   ({checked} FORM_MAP forms checked; still needing art: {len(set(gaps))})")
print(f"##### {fails} failures")
