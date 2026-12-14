"""python dev/builders/unova_ns_pokemon.py : marks the places where N's Pokemon turn up (Black 2 / White 2; 12-13).

Sets "wild_world": "ns_pokemon" on each place in src/world/ns_pokemon.py GROUPS in assets/data/unova_area_data.json
(text edit, the file's layout kept - unova_trainers.write's way), so dungeon.py _make_wild asks src/world/ns_pokemon.py
wild() for each wild Pokemon there. The Pokemon themselves: assets/data/b2_ns_pokemon.json (Bulbapedia's "N's Pokemon")."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
GAME = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, GAME)
P = os.path.join(GAME, "assets", "data", "unova_area_data.json")


def put_block(text, nl, area, a):
    """The area's block in STORY_PROGRESSION replaced by a's JSON (indented as the file has it)."""
    block = json.dumps(a, indent=2, ensure_ascii=False).replace("\n", nl + "    ")
    start = text.index('%s    "%s": {' % (nl, area))
    i = start + len(nl) + 4 + len('"%s": ' % area)
    depth, k, ins = 0, i, False
    while True:
        c = text[k]
        if ins:
            if c == "\\":
                k += 2
                continue
            if c == '"':
                ins = False
        elif c == '"':
            ins = True
        elif c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                break
        k += 1
    return text[:i] + block + text[k + 1:]


if __name__ == "__main__":
    from src.world.ns_pokemon import GROUPS
    text = open(P, encoding="utf-8", newline="").read()
    nl = "\r\n" if "\r\n" in text else "\n"
    data = json.loads(text)["STORY_PROGRESSION"]
    for area in GROUPS:
        a = data[area]
        if a.get("wild_world") != "ns_pokemon":
            a["wild_world"] = "ns_pokemon"
            text = put_block(text, nl, area, a)
    json.loads(text)
    open(P, "w", encoding="utf-8", newline="").write(text)
    print("marked", len(GROUPS), "places")
