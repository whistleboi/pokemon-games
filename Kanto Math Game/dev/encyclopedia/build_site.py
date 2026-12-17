"""The encyclopedia site: one page that shows many linked pages, from the game's own data (region/encyclopedia, 11-24).

    python dev/encyclopedia/build_site.py OUT_DIR

Writes OUT_DIR/index.html (the page and its views), OUT_DIR/icons.css (every icon once), OUT_DIR/data/species.json (every
Pokemon: types, kind, size, base stats, evolutions) and OUT_DIR/data/<region>.json (a region: its walkthrough parts,
place pages, where each Pokemon and item turns up, its important trainers). A new region is one more data file and one
more line in REGIONS; the page needs no change.

Views (the page's hash, plain names only as the artifact allows): #home, #part-<region>-<n>, #place-<key>, #pokemon-<id>,
#item-<key>, #trainer-<slug>, #list-places, #list-pokemon, #list-items, #list-trainers.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build as B   # noqa: E402
import facts as F   # noqa: E402

REGIONS = [("kanto", "Kanto + Sevii Islands", "FireRed and LeafGreen, with HeartGold/SoulSilver and Yellow extras"),
           ("johto", "Johto", "HeartGold and SoulSilver, on SoulSilver's maps, with Crystal extras"),
           ("orange", "Orange Islands", "the anime and the fan game Pokémon Orange Islands"),
           ("hoenn", "Hoenn", "Omega Ruby and Alpha Sapphire's story on Emerald's maps, with Ruby, Sapphire and Emerald extras"),
           ("sinnoh", "Sinnoh", "Diamond, Pearl and Platinum on Platinum's maps, with Brilliant Diamond and Shining Pearl's story"),
           ("unova", "Unova", "Black 2 and White 2 on their own maps, with Black and White's places"),
           ("orre", "Orre", "Colosseum and XD: Gale of Darkness as one journey, on the Orre fan game's maps"),
           ("kalos", "Kalos", "X and Y on X's own maps, in live 3D"),
           ("lumiose", "Lumiose City", "Legends: Z-A as its own start, on Kalos's walked Lumiose maps")]
if F.ALOLA_READY:   # (Alola joins once its file is on the branch: region/alola, then main)
    REGIONS.append(("alola", "Alola", "Ultra Sun and Ultra Moon's story on Ultra Moon's own maps, with Sun and Moon's Aether story"))
REGIONS.append(("hisui", "Hisui", "Legends: Arceus, on maps walked from its own world"))
REGIONS.append(("galar", "Galar", "Sword and Shield, on maps walked from Shield's own world (the story, the post-game, the Isle of Armor and the Crown Tundra)"))
REGIONS.append(("paldea", "Paldea", "Scarlet and Violet, on maps walked from Scarlet's own world (the main story, the post-game, The Teal Mask, The Indigo Disk and Mochi Mayhem)"))
LATER = []
IMPORTANT = ("GYM_LEADER", "ELITE_FOUR", "CHAMPION", "RIVAL", "ROCKET_LEADER")


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", str(s).lower()).strip("-")


def place_route(k):
    return "place-" + slug(k)


# ---------------------------------------------------------------- links inside the written parts, as views
B.mon_link = lambda pid, name: (f'<a class="x" href="#pokemon-{F.base_id(pid)}">{B.esc(name)}</a>'
                                if 0 < F.base_id(pid) <= 1025 else B.esc(name))
B.item_link = lambda key, name: f'<a class="x" href="#item-{slug(key)}">{B.esc(name)}</a>'


def species_json():
    """Every species the game knows (1-1025): name, types, kind, size, stats, evolutions (pokemon_levels.json pairs)."""
    ms = json.load(open(os.path.join(F.A, "data", "pokemon_movesets.json"), encoding="utf-8"))
    dex = json.load(open(os.path.join(F.A, "data", "dex_info.json"), encoding="utf-8"))
    out = {}
    for pid in range(1, 1026):
        m = ms.get(str(pid)) or {}
        d = dex.get(str(pid)) or {}
        if not m and not d:
            continue
        out[pid] = {"n": F.mon_name(pid), "t": [t.title() for t in m.get("types", [])], "k": d.get("kind"), "h": d.get("height"),
                    "w": d.get("weight"), "s": [m.get("stats", {}).get(x) for x in ("HP", "ATTACK", "DEFENSE", "SPECIAL-ATTACK",
                                                                                      "SPECIAL-DEFENSE", "SPEED")],
                    "i": B.icon("p", f"{pid}.png") != ""}
    evo = []
    for k, how in F.EVO.get("pairs", {}).items():
        a, b = (int(x) for x in k.split(">"))
        if a in out and b in out:
            evo.append([a, b, evo_words(how)])
    return {"species": out, "evo": evo}


def evo_words(how):
    if how.get("level"):
        w = f"Lv {how['level']}"
    elif how.get("item"):
        w = F.item_name(how["item"])
    elif how.get("friendship"):
        w = "friendship"
    elif how.get("trade"):
        w = "trade"
    elif how.get("move"):
        w = f"knowing {str(how['move']).replace('-', ' ').title()}"
    elif how.get("counter"):   # (src/pokemon/evolution.py condition_hint)
        (name, n), = how["counter"].items()
        w = {"crits": f"{n} critical hits", "damage_battle": f"win a battle after losing {n}+ HP", "damage_total": f"take {n} damage in all",
             "attacks": f"attack {n} times", "wins": f"win {n} battles", "bisharp": f"beat {n} Bisharp",
             "catches": f"catch {n} Pokémon with it in your party"}[name]
    elif how.get("material"):
        w = f"{how['material'][1]} {how['material'][0]}s"
    elif how.get("beauty"):
        w = "high Beauty, from Pokéblocks"
    else:
        w = ", ".join(f"{k.replace('_', ' ')}" for k in how) or "special"
    if how.get("time"):
        w += {"night": " at night", "day": " by day", "dusk": " at dusk"}.get(how["time"], f" ({how['time']})")
    if how.get("move_type"):
        w += f", knowing a {how['move_type'].title()} move"
    if how.get("party_species"):
        w += f", with {how['party_species'].title()} in your party"
    if how.get("party_type"):
        w += f", with a {how['party_type'].title()}-type in your party"
    if how.get("weather"):
        w += ", in the rain"
    return w


def item_desc(key):
    """The game's own description (items.describe); a TM's move from moves.json; an evolution item's Pokemon."""
    key = str(key)
    if re.match(r"^TM\d+$", key):
        move = (F.TMS.get(key) or {}).get("move") or ""
        mv = MOVES.get(move) or {}
        power = f", power {mv['power']}" if mv.get("power") else ""
        return (f"Teaches {move.replace('-', ' ').title()} ({str(mv.get('type', '')).title()}{power}). "
                f"{mv.get('effect') or ''} It can be used again and again.").replace("  ", " ")
    try:
        from src.pokemon import items as I
        d = I.describe("POKE_BALLS" if key == "balls" else key) or ""
    except Exception:
        d = ""
    evos = [f"{F.mon_name(k.split('>')[0])} into {F.mon_name(k.split('>')[1])}" for k, how in F.EVO.get("pairs", {}).items()
            if how.get("item") == key]
    if evos:
        d = (d + " " if d else "") + "It evolves " + ", ".join(evos) + "."
    return F.fix(d).replace("Pokemon", "Pokémon")


EDGES = {"^": "N", "v": "S", "<": "W", ">": "E"}   # (a map's edge exits; town_maps "exits")
OTHER = {"n": "Entrance", "w": "By water", "u": "Stairs", "d": "Stairs"}


def connections(k, f):
    """The places next door: by the map's edges (north / south / west / east, the map and its floors), then the other
    ways (a cave mouth or a door "n", the water "w", stairs, a building's letter), then the area's travel options
    (ferries, Fly spots...)."""
    m = F.MAPS.get(k) or {}
    out = {"N": [], "S": [], "W": [], "E": [], "other": []}
    seen = {k}
    sea = set(m.get("surf_exits") or ())   # (exits you swim to: Paldea's rivers and coasts, 12-15)
    for ex in [m.get("exits") or {}] + [fl.get("exits") or {} for fl in m.get("floors") or [] if isinstance(fl, dict)]:
        for sym, v in ex.items():
            if not isinstance(v, str) or v not in B.FACTS or v in seen:
                continue
            seen.add(v)
            if sym in EDGES:
                out[EDGES[sym]].append(v)
            else:
                out["other"].append(["By water" if sym in sea else OTHER.get(sym, "Door"), v])
    for t in f.get("travel") or []:
        v = t.get("target_area") if isinstance(t, dict) else None
        if isinstance(v, str) and v in B.FACTS and v not in seen:
            seen.add(v)
            out["other"].append(["Travel", v])
    return out


# The region boxes (like Bulbapedia's): badges, then Settlements / Routes / Landmarks, then the regions you can reach.
NAV = {"kanto": [("Kanto", "KANTO", "kanto", "Settlements", ["Sevii Islands", "Johto", "Orange Islands"]),
                 ("Sevii Islands", "SEVII", None, "Islands", ["Kanto"])],
       "johto": [("Johto", "JOHTO", "johto", "Settlements", ["Kanto", "Orange Islands"])],
       "orange": [("Orange Islands", "ORANGE", "orange", "Islands", ["Kanto", "Johto"])],
       "hoenn": [("Hoenn", "HOENN", "hoenn", "Settlements", [])],
       "sinnoh": [("Sinnoh", "SINNOH", list(range(25, 33)), "Settlements", [])],
       "unova": [("Unova", "UNOVA", list(range(33, 41)), "Settlements", [])],
       "orre": [("Orre", "ORRE", None, "Settlements", [])],
       "kalos": [("Kalos", "KALOS", [43, 47, 44, 45, 46, 48, 49, 50], "Settlements", [])],
       "alola": [("Alola", "ALOLA", None, "Settlements", [])],
       "hisui": [("Hisui", "HISUI", None, "Settlements", [])],
       "galar": [("Galar", "GALAR", [51, 52, 53, 54, 56, 57, 59, 60], "Settlements", [])],
       "paldea": [("Paldea", "PALDEA", None, "Settlements", [])]}   # (Sinnoh's badges: REGION_START badge_images


def starter_place(region):
    """Where the starter scene plays when REGION_START names no starter_area (Kalos: Aquacorde, the meeting place):
    the region's place with a scene waiting on not:received_starter_<region>."""
    want = f"not:received_starter_{region.lower()}"
    for k in F.region_keys(region.upper()):
        for sc in (F.MAPS.get(k) or {}).get("scenes") or []:
            c = sc.get("condition") if isinstance(sc, dict) else None
            if want in (c if isinstance(c, list) else [c]):
                return k
    return None


def navboxes(region, places, first_part):
    out = []
    for title, reg, badges, towns_word, access in NAV.get(region, []):
        keys = [k for k in F.region_keys(reg) if k in places]
        keys.sort(key=lambda k: (first_part.get(k, 99), F.region_keys(reg).index(k)))
        towns, routes, marks = [], [], []
        for k in keys:
            m = re.search(r"ROUTE_(\d+)(_\w+)?$", k)
            if m and not m.group(2):
                routes.append([int(m.group(1)), k])
            elif m:
                continue   # (Route 10's south half: Route 10's own page covers it in the list)
            elif (F.PLACES.get(k) or {}).get("area_type") == "town" and (reg != "KANTO" or re.search(r"(Town|City|Island|Plateau)$", places[k]["name"])):
                towns.append(k)
            else:
                marks.append(k)
        seen = set()   # (one link per name: Fortree's treetop half, the Trick House's six puzzle rooms)
        towns = [k for k in towns if not (places[k]["name"] in seen or seen.add(places[k]["name"]))]
        marks = [k for k in marks if not (places[k]["name"] in seen or seen.add(places[k]["name"]))]
        groups = [[towns_word, [[places[k]["name"], k] for k in towns]],
                  ["Routes", [[str(n), k] for n, k in sorted(routes)]],
                  ["Landmarks", [[places[k]["name"], k] for k in marks]]]
        out.append({"title": title, "slug": slug(title), "keys": keys,
                    "badges": [i for i in (B.icon("b", f"{n}.png" if isinstance(badges, list) else f"{badges}_{n}.png")
                                           for n in (badges if isinstance(badges, list) else range(1, 9))) if i] if badges else [],
                    "groups": [g for g in groups if g[1]], "access": access})
    return out


def build_region(region, title):
    pdir, files = B.prepare(region)
    site_ids = {k: place_route(k) for k in B.PLACE_ID}
    OWN = {} if region == "lumiose" else B.FACTS   # (Lumiose City's places are Kalos's: their pages, tables and index are there)
    parts, places, first_part = [], {}, {}
    for fn in files:
        n = int(re.search(r"\d+", fn).group())
        text = open(os.path.join(pdir, fn), encoding="utf-8").read()
        ptitle = re.search(r"<!--title:\s*(.*?)-->", text).group(1).strip()
        body = B.link_places(B.fill(text))
        body = re.sub(r'href="#mon-(\d+)"', lambda q: f'href="#pokemon-{F.base_id(int(q.group(1)))}"', body)   # (hand-written boxes)
        for k, anchor in B.PLACE_ID.items():   # (a place's name in the text opens its own page)
            body = body.replace(f'href="#{anchor}"', f'href="#{site_ids[k]}"')
        body, box = B.toc(body, f"p{n}")
        box = re.sub(r'href="#([^"]+)"', r'href="#\1" data-scroll="\1"', box)
        parts.append({"n": n, "title": ptitle, "html": body, "toc": box})
        # each place's own section(s), for its place page
        chunks = re.split(r"(?=<h2[\s>])", body)
        for c in chunks:
            m = re.match(r'<h2[^>]*data-place="([^"]+)"', c)
            if m:
                k = m.group(1)
                places.setdefault(k, {"html": "", "part": n})
                places[k]["html"] += c
                first_part.setdefault(k, n)
    for k in OWN:
        f = OWN[k]
        if k not in places:   # (no written section: the data's own tables)
            places[k] = {"html": f"<h2>{B.esc(f['name'])}</h2>" + B.fill(f"{{{{tables:{k}}}}}{{{{trainers:{k}}}}}"), "part": None}
        w = f["wild"]   # (the infobox's wild level: what's really met here, on land first; none where nothing wild lives)
        rows = w.get("land") or [r for z in w.get("zones") or [] if not z.get("alpha") for r in z["rows"]] or w.get("water") or []
        lvs = [int(x) for r in rows for x in (r.get("lv") if isinstance(r.get("lv"), (list, tuple)) else []) if x]
        places[k]["wild"] = [min(lvs), max(lvs)] if lvs else [max(2, f["level"] - 2), f["level"] + 1] if rows and f["level"] else None
        places[k].update(name=f["name"], conn=connections(k, f), level=f["level"], sevii=k in F.SEVII["STORY_PROGRESSION"])

    # the buildings of each place (buildings.py): a page each, with a written description where buildings.html has one
    import buildings as BL
    desc = BL.descriptions(region)
    blds = {}
    for k, f in OWN.items():
        lst = BL.buildings(k, f, slug, lambda room, name: pictures_of(room, name, ROOMDATA))
        for b in lst:
            d = desc.get(b["id"]) or {}
            if d.get("title"):
                b["name"] = d["title"]
            body = (B.link_places(d["html"]) if d.get("html") else "") + b["html"]
            for kk, anchor in B.PLACE_ID.items():
                body = body.replace(f'href="#{anchor}"', f'href="#{site_ids[kk]}"')
            body = body.replace('<img data-map="rooms/', f'<img data-region="{region}-rooms" data-map="rooms/')
            blds[b["id"]] = {"name": b["name"], "p": k, "kind": b["kind"], "html": body, "written": bool(d.get("html"))}
        places[k]["buildings"] = [[b["id"], blds[b["id"]]["name"]] for b in lst if blds[b["id"]]["html"]]
    unknown = set(desc) - set(blds)
    if unknown:
        print("buildings.html: no such building:", sorted(unknown))

    # where each Pokemon and item turns up, and who uses each Pokemon
    mons, items, trainers = {}, {}, {}
    # the professor's first Pokemon (REGION_START: the region's starters, where they're given, at what level)
    rs = (F.DATA.get("REGION_START") or {}).get(region.upper()) or {}
    sts = [int(x) for x in rs.get("starters") or []] if OWN else []
    for pid in sts:
        lv = (rs.get("starter_levels") or {}).get(str(pid)) or rs.get("starter_level") or 5   # (Pokemon's own default: Lv. 5)
        others = [F.mon_name(x) for x in sts if x != pid]
        prof = rs.get("professor") or "the professor"
        how = (f"Joins you at the start, together with {' and '.join(others)}" if rs.get("partners_join")
               else f"Gift from {prof} at the start: pick one of {({2: "two", 3: "three"}).get(len(sts), len(sts))} (the others are {' and '.join(others)})")
        mons.setdefault(F.base_id(pid), {"wild": [], "used": []}).setdefault("gift", []).append(
            {"p": rs.get("starter_area") or starter_place(region) or rs.get("start_area"), "how": how, "lv": str(lv)})
    for k, f in OWN.items():
        w = f["wild"]
        special = [dict(r, id=i, how="Horde of five") for r in w.get("hordes") or [] for i in dict.fromkeys(r["ids"])]
        special += [dict(r, how={"radar": "Poké Radar, after the National Pokédex", "origin": r["how"] + ", after the Cave of Origin",
                                 "title": r["how"] + ", once you're Champion"}[r["dex_when"]]) for r in w.get("dexnav") or []]
        for r in w["land"] + w["water"] + w["trees"] + [dict(r, zone=z["zone"]) for z in w["zones"] for r in z["rows"]] + special:
            b = F.base_id(r["id"])
            if not 0 < b <= 1025:
                continue
            mons.setdefault(b, {"wild": [], "used": []})["wild"].append(
                {"p": k, "how": r["how"] + (f" ({r['zone']})" if r.get("zone") else ""), "lv": B.lv(r), "rate": (" / ".join(f"{t[0]} {B.rate(v)}" for t, v in r["times"].items()) if r.get("times") else B.rate(r["rate"])),
                 "form": r["name"] if r["name"] != F.mon_name(b) and "ids" not in r else "", "after": (r.get("after") or "").title(),
                 "ours": bool(r.get("ours") or r.get("after"))})
        for r in w.get("tera") or []:   # (Paldea's wild Tera Pokemon: facts.tera_of)
            for m in r["mons"]:
                e = {"p": k, "how": f"Wild Tera Pokémon ({r['tera']} Tera Type)", "lv": str(m["lv"]), "rate": "Every day" if len(r["mons"]) == 1 else "Some days",
                     "form": m["name"] if m["name"] != F.mon_name(F.base_id(m["id"])) else "", "after": "", "ours": False}
                got = mons.setdefault(F.base_id(m["id"]), {"wild": [], "used": []})["wild"]
                if e not in got:
                    got.append(e)
        for t in B.all_trainers(f):
            for m in [m for tm in ((t.get("by_starter") or {}).values() or [t["team"]]) for m in tm] or t["team"]:
                b = F.base_id(m["id"])
                if 0 < b <= 1025 and str(m["id"]) not in F.PLACEHOLDER:
                    u = mons.setdefault(b, {"wild": [], "used": []})["used"]
                    e = {"p": k, "who": B.trainer_name(t), "lv": m.get("lv")}
                    if e not in u:
                        u.append(e)
            if (str(t.get("class") or "").upper() in IMPORTANT or (t.get("boss") and "Gym" not in t["where"])
                    or "Jessie" in (t.get("name") or "")) and any(m.get("lv") for m in t["team"]):
                name = B.trainer_name(t)
                tr = trainers.setdefault(slug(name), {"name": name, "cls": B.class_word(t.get("class")), "battles": []})
                tr["battles"].append({"p": k, "html": B.battle_box(f, t)})
        for (i, where, when, qty) in B.item_rows(f):
            e = items.setdefault(slug(i["item"]), {"key": i["item"], "name": i["name"], "ic": B.icon("i", i.get("sprite")),
                                                   "desc": item_desc(i["item"]), "where": []})
            e["where"].append({"p": k, "w": where + (f" ({when})" if when else "") + (qty and f" {qty}")})
    import trainer_classes as TC
    for k, f in OWN.items():
        TC.collect(title, k, f)
    import shops as SH   # (sold or exchanged: the Mart counter by badges, Game Corner prizes, BP counters)
    for key, place, words, link in SH.entries(["KANTO", "SEVII"] if region == "kanto" else [region.upper()]):
        key = {"POKE_BALLS": "POKE_BALL"}.get(key, key)
        e = items.setdefault(slug(key), {"key": key, "name": F.item_name(key), "ic": B.icon("i", F.item_sprite(key)),
                                         "desc": item_desc(key), "where": []})
        e["where"].append({"p": place, "w": words, **({"l": link} if link else {})})
    for e in mons.values():
        e["wild"].sort(key=lambda r: first_part.get(r["p"], 99))
    return {"key": region, "title": title, "parts": parts, "places": places, "mons": mons, "items": items, "buildings": blds,
            "nav": navboxes(region, places, first_part),
            "trainers": trainers, "order": sorted(places, key=lambda k: (first_part.get(k, 99), list(OWN).index(k)))}


MAPDATA = {}   # (the map pictures, as data: URIs in data/<region>-maps.json: loaded when a place page first opens)


def map_pictures(out, key):
    """The area's map as the game draws it: its ground picture with the top layer (trees, roofs) over it, one image per
    floor for caves and buildings (town_maps "_picture" + "overheads", 16-pixel tiles). Returns [{"src", "label"}]."""
    return pictures_of(F.MAPS.get(key) or {}, f"maps/{slug(key)}", MAPDATA)


ROOMDATA = {}   # (the building pages' room pictures: data/<region>-rooms-maps.json)


# Johto's flat map pictures left the game 11-24 (main 21246abb: SoulSilver's maps draw from their 3D scenes); the
# encyclopedia keeps showing them from a copy of the last version that had them (outside the repo).
def _handoff():
    d = os.path.abspath(F.ROOT)
    while d != os.path.dirname(d) and not os.path.isdir(os.path.join(d, "kanto_handoff")):
        d = os.path.dirname(d)   # (pokemon-games/, from the main folder or a worktree under .claude/worktrees)
    return os.path.join(d, "kanto_handoff")


TILE_CACHE = os.path.join(_handoff(), "encyclopedia_tiles", "Kanto Math Game", "assets", "tiles")   # (the copy keeps the old layout: the 12-09 assets tidy moved only the repo's own folders)
if not os.path.isdir(TILE_CACHE):
    TILE_CACHE = os.path.join(_handoff(), "encyclopedia_tiles", "Kanto Math Game", "assets", "graphics", "tiles")


def tile_path(f):
    p = os.path.join(F.A, "graphics", "tiles", f)
    return p if os.path.exists(p) else os.path.join(TILE_CACHE, f)


def pictures_of(m, prefix, store):
    from PIL import Image
    tiles = os.path.join(F.A, "graphics", "tiles")
    names = m.get("floor_names") or []
    layers = [(m, "")] + [(fl, F.fix(names[i]) if i < len(names) and names[i] else f"Floor {i + 1}")
                          for i, fl in enumerate(m.get("floors") or []) if isinstance(fl, dict)]
    pics = []
    for i, (lay, label) in enumerate(layers):
        pic = ((lay.get("roofs") or {}).get("_picture") or {})
        if not pic.get("f") or not os.path.exists(tile_path(pic["f"])):
            continue
        im = Image.open(tile_path(pic["f"])).convert("RGBA")
        for o in lay.get("overheads") or []:
            if isinstance(o, dict) and o.get("kind") == "picture" and os.path.exists(tile_path(o.get("f", ""))):
                top = Image.open(tile_path(o["f"])).convert("RGBA")
                x, y = (int(v) * int(o.get("px") or pic.get("px") or 16) for v in (o.get("at") or [0, 0]))
                im.alpha_composite(top, (x, y))
        px = int(pic.get("px") or 16)
        if px != 16:   # (SoulSilver's pictures are 32 pixels a tile: drawn at FireRed's 16, like the rest)
            im = im.resize((im.width * 16 // px, im.height * 16 // px), Image.NEAREST)
        name = f"{prefix}{'-' + str(i) if i else ''}.png"
        import base64
        from io import BytesIO
        buf = BytesIO()
        im.convert("RGB").quantize(256).convert("RGB").save(buf, "WEBP", lossless=True, method=6)   # (lossless WebP of the 256-colour picture: smallest for pixel art)
        store[name] = "data:image/webp;base64," + base64.b64encode(buf.getvalue()).decode()
        pics.append({"src": name, "label": label, "w": im.width, "h": im.height})
    return pics


MOVES = json.load(open(os.path.join(F.A, "data", "moves.json"), encoding="utf-8"))


def mechanics(folder="mechanics"):
    """The mechanics pages: dev/encyclopedia/mechanics/<slug>.html, each with <!--title: -->, <!--group: --> and
    <!--blurb: --> (a line for the list), then its HTML. A building's kind (buildings.KINDS) opens the page of that slug."""
    out = {}
    d = os.path.join(HERE, folder)
    if not os.path.isdir(d):
        return out
    for fn in sorted(os.listdir(d)):
        if not fn.endswith(".html"):
            continue
        text = open(os.path.join(d, fn), encoding="utf-8").read()
        meta = {k: (re.search(rf"<!--{k}:\s*(.*?)-->", text) or [None, ""])[1].strip() for k in ("title", "group", "blurb")}
        body = re.sub(r"<!--\w+:.*?-->\s*", "", text)
        body = B.dress_mons(body).replace('href="#mon-', 'href="#pokemon-')
        body, box = B.toc(body, "m-" + fn[:-5])
        box = re.sub(r'href="#([^"]+)"', r'href="#\1" data-scroll="\1"', box)
        out[fn[:-5]] = {"title": meta["title"] or fn[:-5], "group": meta["group"] or "Other", "blurb": meta["blurb"],
                        "html": body, "toc": box}
    return dict(sorted(out.items(), key=lambda kv: (kv[1]["group"], kv[1]["title"])))


def how_to_get(key, data, kalos):
    """data["ways"]: every way but the wild to get each Pokemon here (obtain.py); Lumiose City's own Pokedex also takes the wild
    Pokemon of its places, which are Kalos's (data["near"]: {species: [places]})."""
    import obtain as O
    known = {v["key"] for v in data["items"].values()}
    wild = {int(i) for i, m in data["mons"].items() if m["wild"]}
    if key == "lumiose":
        mine = set(O._keys(key))
        known |= {v["key"] for v in kalos["items"].values() if any(w["p"] in mine for w in v["where"])}
        data["near"] = {i: pl for i, m in kalos["mons"].items() for pl in [list(dict.fromkeys(w["p"] for w in m["wild"] if w["p"] in mine))] if pl}
        wild |= {int(i) for i in data["near"]}
    w = O.ways(key, O.region_items(key, known), wild, data["dex"], evo_words)
    for i, m in data["mons"].items():   # (the starters' own rows say where, with the others: one row, not two)
        if m.get("gift"):
            w.got[int(i)] = [{"k": "starter", "p": g["p"], "w": f"{g['how']} (Lv. {g['lv']})"} for g in m.pop("gift")] \
                + [e for e in w.got.get(int(i), []) if e["k"] != "starter"]
    data["ways"] = {i: [{k: v for k, v in e.items() if v is not None} for e in lst] for i, lst in sorted(w.got.items())}
    missing = [i for i in data["dex"] if i not in wild and not w.got.get(i)]
    data["need"] = {i: [next((a for a, b, h in O.pairs() if b == i and h.get("item")), next((r for r, (b, _i) in O.INCENSE.items() if b == i), None)), F.item_name(w.need[i])] for i in missing if i in w.need}
    if key == "lumiose":   # (the rest of Kalos has them)
        data["else"] = {i: list(dict.fromkeys(x["p"] for x in kalos["mons"][i]["wild"])) for i in missing if kalos["mons"].get(i, {}).get("wild")}
    if missing:
        print(f"{key}: no way found to get", ", ".join(f"#{i} {F.mon_name(i)}" + (f" (needs {w.need[i]})" if i in w.need else "") for i in missing))


def main(out):
    os.makedirs(os.path.join(out, "data"), exist_ok=True)
    regions, built = [], {}
    for key, title, src in REGIONS:
        data = build_region(key, title)
        for k, p in data["places"].items():
            p["maps"] = map_pictures(out, k)
        with open(os.path.join(out, "data", f"{key}-maps.json"), "w", encoding="utf-8", newline="\n") as fh:
            json.dump(MAPDATA, fh, separators=(",", ":"))
        MAPDATA.clear()
        with open(os.path.join(out, "data", f"{key}-rooms-maps.json"), "w", encoding="utf-8", newline="\n") as fh:
            json.dump(ROOMDATA, fh, separators=(",", ":"))
        ROOMDATA.clear()
        data["src"] = src
        import more_data as M   # (the region's own Pokedex, in its own order: src/states/systems/pokedex.py region_dex)
        dexes = M.region_dexes()
        data["dex"] = dexes.get(key.upper()) or []
        built[key] = data if key == "kalos" else None
        how_to_get(key, data, built.get("kalos"))
        with open(os.path.join(out, "data", f"{key}.json"), "w", encoding="utf-8", newline="\n") as fh:
            json.dump(data, fh, ensure_ascii=False, separators=(",", ":"))
        regions.append({"key": key, "title": title, "src": src, "parts": len(data["parts"]), "places": len(data["places"])})
    mech = mechanics()
    import facilities   # (the battle facilities' lists, made from their data files; items linked only where they have a page)
    known = set()
    for key, _t, _s in REGIONS:
        known |= set(json.load(open(os.path.join(out, "data", f"{key}.json"), encoding="utf-8")).get("items", {}))
    mech.update(facilities.pages(B, F, known))
    import shops as SH
    mech["type-chart"] = SH.type_chart_page()   # (the game's own TYPE_CHART)
    import trainer_classes as TC   # (a page per trainer class, from every region's trainers; collected region by region)
    mech.update(TC.pages())
    with open(os.path.join(out, "data", "trainers-maps.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(TC.PICS, fh, separators=(",", ":"))
    with open(os.path.join(out, "data", "mechanics.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(mech, fh, ensure_ascii=False, separators=(",", ":"))
    import journal as J   # (the Journal pages, from quest_book.json / the missions / quest_feats.json every build)
    with open(os.path.join(out, "data", "journal.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(J.pages(HERE, slug), fh, ensure_ascii=False, separators=(",", ":"))
    sp = species_json()   # (after the regions: their icons are in, and every species with an icon gets one)
    import more_data as M   # (more of each Pokemon and every move, loaded when their pages open; the town maps)
    pd, _ab = M.pokedex()
    md = M.movedex()
    for name, obj in (("pokedex.json", pd), ("movedex.json", md)):
        with open(os.path.join(out, "data", name), "w", encoding="utf-8", newline="\n") as fh:
            json.dump(obj, fh, ensure_ascii=False, separators=(",", ":"))
    keep = {"KANTO", "SEVII", "JOHTO", "ORANGE", "HOENN", "SINNOH", "UNOVA", "ORRE", "KALOS", "ALOLA", "HISUI", "GALAR", "PALDEA"} & {k.upper() for k, _t, _s in REGIONS} | {"SEVII"}
    rmaps = {r: v for r, v in M.region_maps(slug).items() if r in keep and v["pts"]}
    with open(os.path.join(out, "data", "regionmaps.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(rmaps, fh, ensure_ascii=False, separators=(",", ":"))
    sp["mv"] = {k: [v["n"], v["t"], v["c"]] for k, v in md.items()}   # (names for links, the move list and search)
    sp["tms"] = {tm: [v.get("move"), v.get("price"), v.get("tier", 8)] for tm, v in F.TMS.items()}   # (tier: badges for the Mart, src/pokemon/tms.py)
    sp["maps"] = sorted(rmaps)
    with open(os.path.join(out, "data", "species.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(sp, fh, ensure_ascii=False, separators=(",", ":"))
    css = "".join(f".{c}{{background-image:url(data:image/png;base64,{b})}}" for c, b in B.ICONS.items())
    with open(os.path.join(out, "icons.css"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write(css)
    page = open(os.path.join(HERE, "site.html"), encoding="utf-8").read()
    import check_links as C   # (how many pages there are, for the front page)
    count = len(C.pages(out, regions)[0])
    # (the icons go in the page's own style: the viewer won't apply a style the page adds after it loads, 11-24)
    page = page.replace("/*CSS*/", B.CSS + "\n" + css).replace("/*REGIONS*/", json.dumps({"live": regions, "later": LATER, "pages": count}))
    with open(os.path.join(out, "index.html"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write(page)
    sizes = {fn: os.path.getsize(os.path.join(out, fn)) // 1024 for fn in ("index.html", "icons.css")}
    sizes.update({f"data/{fn}": os.path.getsize(os.path.join(out, "data", fn)) // 1024 for fn in os.listdir(os.path.join(out, "data"))})
    print(sizes, len(B.ICONS), "icons")


if __name__ == "__main__":
    main(sys.argv[1])
