"""Where a walking sheet is on disk (Sprites branch, 12-09; kanto_handoff/ROADMAP_SPRITES.md Part 3a).

Every sheet is named by its bare file name everywhere (dungeon_sprites.json, town_maps.json, the code): "b2_c10.png".
char_sheet(where, name) finds it in assets/graphics/dungeon/characters/ or in any folder under it, so sheets can be sorted into
folders (shared/, one per region) without changing a single name. Names must stay unique across those folders.

- A sheet straight in characters/ is found first, without looking further (today every sheet is there).
- Otherwise an index of the folders under characters/ (made once, remade once for each name it lacks).
- A name still not found gives the plain characters/<name> path, so a caller sees the same missing-file error as before.
- A name with a folder in it ("orre_garden/x.png") is taken as a path under characters/.

`where` is the game, its assets (anything with assets_dir), or the assets folder itself.
"""
import os

_INDEX = {}   # characters folder -> {name: full path}
_MISSED = set()   # (root, name) already looked for after a rescan: not rescanned again


def char_dir(where):
    """The characters folder for the game, its assets, or an assets folder."""
    assets = getattr(where, "assets", where)
    assets = getattr(assets, "assets_dir", assets)
    return os.path.join(assets if isinstance(assets, str) and assets else "assets", "graphics", "dungeon", "characters")


def _scan(root):
    found = {}
    for here, dirs, files in os.walk(root):
        if here == root:
            continue   # (the sheets straight in characters/ are found by the fast path)
        dirs.sort()
        for f in files:
            found.setdefault(f, os.path.join(here, f))
    _INDEX[root] = found
    return found


def char_sheet(where, name):
    """The full path of the walking sheet `name` (see the module's note)."""
    root = char_dir(where)
    name = str(name)
    flat = os.path.join(root, *name.replace("\\", "/").split("/"))
    if "/" in name or "\\" in name or os.path.exists(flat):
        return flat
    idx = _INDEX.get(root)
    if idx is None or (name not in idx and (root, name) not in _MISSED):
        idx = _scan(root)
        if name not in idx:
            _MISSED.add((root, name))
    return idx.get(name, flat)


def in_chars(where, path):
    """True if `path` is a sheet in the characters folder or a folder under it."""
    root = os.path.abspath(char_dir(where))
    return os.path.abspath(path).startswith(root + os.sep)


def char_at(folder, name):
    """os.path.join(folder, name), except when `folder` is a characters folder: then the sheet wherever it is under it
    (char_sheet). For the dev builders and checks, which kept a characters-folder variable: reading or rewriting a sheet
    finds it where it is; a new sheet is written straight in characters/ (Sprites branch, 12-09)."""
    full = os.path.abspath(folder)
    if os.path.normcase(full).endswith(os.path.normcase(os.path.join("graphics", "dungeon", "characters"))):
        return char_sheet(os.path.dirname(os.path.dirname(os.path.dirname(full))), name)   # (assets/graphics/dungeon/characters)
    return os.path.join(folder, name)
