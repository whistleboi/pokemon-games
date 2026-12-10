"""Area Zero's wild pools (12-09, the encyclopedia found most rows at weight 0): rebuilt from Bulbapedia's saved Area Zero
page (sources/paldea), each row's own probability weight. The Upper Field -> PALDEA_AREA_ZERO_UPPER; the Lower Field and its
four caves (Small, Station No. 3, Waterfall, Grassy) -> _LOWER; the Depths -> _DEPTHS. A row in only one game (its S or V
cell left white) goes in that version's pool; a row with a footnote that says "after" the story is left out of the _STORY
(before the ending) pools. Weights by time of day (morning / day / evening / night) are averaged, at least 1. A form's row
(Floette White Flower, Lycanroc Midday Form) goes by its species.

    python -I dev/builders/paldea_area_zero_pools.py
"""
import html
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
GAME = os.path.normpath(os.path.join(HERE, "..", ".."))
PAGE = "Area Zero - Bulbapedia, the community-driven Pokémon encyclopedia.html"
SRC = next(p for p in (os.path.join(GAME, *[".."] * k, "sources", "paldea", PAGE) for k in (1, 2, 5, 6)) if os.path.exists(p))
DATA = os.path.join(GAME, "assets", "data", "paldea_area_data.json")
PARTS = {"UPPER": ["Upper Field"], "LOWER": ["Lower Field", "Small Cave", "Station No. 3 Cave", "Waterfall Cave", "Grassy Cave"],
         "DEPTHS": ["Depths"]}


def _text(c):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", c))).strip()


def sections(page):
    heads = [(m.start(), _text(m.group(2))) for m in re.finditer(r"<h([2-5])[^>]*>(.*?)</h\1>", page, re.S)]
    out = {}
    for (a, name), (b, _n) in zip(heads, heads[1:]):
        out.setdefault(name, page[a:b])
    return out


def rows(seg, names):
    notes = [_text(n) for n in re.findall(r'<li id="cite_note[^"]*"[^>]*>(.*?)</li>', seg, re.S)]
    later = {i + 1 for i, n in enumerate(notes) if re.search(r"\bafter\b", n, re.I)}
    for tr in re.findall(r"<tr[^>]*>(.*?)</tr>", seg, re.S):
        cells = re.findall(r"<t[dh]([^>]*)>(.*?)</t[dh]>", tr, re.S)
        if len(cells) < 10 or _text(cells[1][1]) != "S" or _text(cells[2][1]) != "V":
            continue
        raw = _text(cells[0][1])
        note = {int(n) for n in re.findall(r"note (\d+)", raw)}
        name = re.sub(r"\[.*?\]", "", raw).strip().lower()
        words = name.split()
        pid = next((names[" ".join(words[:n])] for n in range(len(words), 0, -1) if " ".join(words[:n]) in names), None)
        if pid is None:
            raise SystemExit("no species for %r" % raw)
        games = {g for g, (st, _c) in zip("SV", cells[1:3]) if "#FFF" not in st.upper()}
        vals = [_text(c) for _s, c in cells[3:]]
        lv = next(i for i, v in enumerate(vals) if re.fullmatch(r"\d+(-\d+)?", v) and ("-" in v or i >= 5))
        w = []
        for v in vals[lv + 1:]:
            if not re.fullmatch(r"\d+", v):
                break
            w.append(int(v))
        yield pid, games, max(1, round(sum(w) / len(w))) if any(w) else 0, bool(note & later)


def main():
    page = open(SRC, encoding="utf-8", errors="ignore").read()
    sec = sections(page)
    names = {v.replace("-", " "): int(k) for k, v in json.load(open(os.path.join(GAME, "assets", "data", "pokemon_names.json"), encoding="utf-8")).items()}
    names.update({"flabébé": 669, "kommo o": 784})
    for k, v in list(names.items()):   # (lycanroc-midday: "lycanroc")
        names.setdefault(k.split()[0], v)
    raw = open(DATA, "rb").read().decode("utf-8")
    data = json.loads(raw)
    for part, heads in PARTS.items():
        pools = {}
        for h in heads:
            for pid, games, w, late in rows(sec[h], names):
                if not w:
                    continue
                for ver in ("", "_SCARLET", "_VIOLET"):
                    if ver and ver[1] not in games:
                        continue
                    for story in ("", "_STORY"):
                        if story and late:
                            continue
                        p = pools.setdefault("PALDEA_AREA_ZERO_%s%s%s_PERCENTAGES" % (part, ver, story), {})
                        p[str(pid)] = p.get(str(pid), 0) + w
        for k, p in pools.items():
            m = re.search(r'"%s": \{[^{}]*\}' % re.escape(k), raw)   # (in place: the file keeps its own layout)
            assert m and set(json.loads("{" + m.group(0) + "}")[k]) == set(p), k   # (the same species, new weights)
            new = dict(sorted(p.items(), key=lambda kv: int(kv[0])))
            raw = raw[:m.start()] + json.dumps({k: new})[1:-1] + raw[m.end():]
            print(k, len(p), "species, weight", sum(p.values()))
    json.loads(raw)
    open(DATA, "wb").write(raw.encode("utf-8"))


if __name__ == "__main__":
    main()
