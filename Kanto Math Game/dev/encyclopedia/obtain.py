"""How you get each Pokemon of a region's own Pokedex when it isn't met in the wild there (W18, 12-16): gifts, Eggs, trades,
Pokemon that stand on the map, raids, Fossils, prizes, swarms, snagging, then evolving and breeding - read from the same
maps and events the game runs (the ways dev/tools/dex_audit_body.py and dev/checks/canon_species_* count).

    python dev/encyclopedia/obtain.py <SITE>      # after a build: each region's Pokemon that nothing here explains

ways(region, ...) -> {species id: [{"k": kind, "p": place key or None, "w": words}]}, the surest way first."""
import json
import os
import re
import sys

import facts as F

if F.ROOT not in sys.path:
    sys.path.insert(0, F.ROOT)

ORDER = ["meet", "gift", "egg", "trade", "fossil", "snag", "raid", "prize", "swarm", "radio", "other", "starter", "evolve", "hatch"]
FOSSILS = {"HELIX_FOSSIL": 138, "DOME_FOSSIL": 140, "OLD_AMBER": 142, "ROOT_FOSSIL": 345, "CLAW_FOSSIL": 347, "SKULL_FOSSIL": 408,
           "ARMOR_FOSSIL": 410, "COVER_FOSSIL": 564, "PLUME_FOSSIL": 566, "JAW_FOSSIL": 696, "SAIL_FOSSIL": 698}
NOT_PEOPLE = ("A", "An", "The", "Return", "Give", "Visit", "Trade", "Bring", "Take", "Use", "Look", "Encounter", "Challenge", "Open", "Read", "Item")


def _src(*p):
    return open(os.path.join(F.ROOT, "src", *p), encoding="utf-8").read()


def _pid(x):
    s = str(x).split("-")[0].split("+")[0]
    return int(s) if s.isdigit() else None


def _who(text):
    t = re.sub(r"^(Talk to |Show )", "", F.fix(str(text or "")).strip())
    t = re.sub(r"(?i)'s Egg$", "", t)
    if not t or t.split(" ")[0] in NOT_PEOPLE or "{" in t or len(t) > 40:
        return ""
    return " ".join(w if w in ("HP", "PP") else w.capitalize() for w in t.split()) if t.isupper() else t


SPECIES = json.load(open(os.path.join(F.A, "data", "species_data.json"), encoding="utf-8"))
SPECIES = SPECIES.get("species", SPECIES)
_B = _src("pokemon", "breeding.py")
INCENSE = eval(re.search(r"^INCENSE_BABIES = (\{.*?\})", _B, re.M | re.S).group(1))
NO_INCENSE = eval(re.search(r"^NO_INCENSE_REGIONS = (\{.*?\})", _B, re.M).group(1))


def _street(o, quests={}):
    """Lumiose's own wild Pokemon (za_mode people with "wz_alpha": [0, n]): out once a main mission is done, met once a day."""
    if not quests:
        def walk(x):
            for v in x.values() if isinstance(x, dict) else x:
                if isinstance(v, dict) and v.get("type") == "MAIN" and v.get("completed_flag"):
                    quests.setdefault(v["completed_flag"], v["title"])
                if isinstance(v, (dict, list)):
                    walk(v)
        walk(json.load(open(os.path.join(F.A, "data", "kalos_area_data.json"), encoding="utf-8")))
    after = next((quests[c] for c in o.get("condition") or [] if c in quests), None)
    return "Waits there to battle you, once a day" + (f", after the mission \u201c{F.fix(after)}\u201d" if after else "")


class Ways:
    def __init__(self):
        self.got = {}

    def add(self, x, kind, place, words):
        n = _pid(x)
        if not n:
            return
        b = F.base_id(n)
        for nm in {F.mon_name(n), F.mon_name(b)}:   # (the map's own words name the Pokemon, not a person: "EEVEE")
            words = re.sub(rf"^(Gift|Egg) from {re.escape(nm)}(?= \(|:|,|$)", r"\1", words)
        if not 0 < b <= 1025:
            return
        form = F.mon_name(n) if n != b else ""
        if form and form != F.mon_name(b) and not form.startswith("Shadow "):
            words = f"{words} ({form})" if form not in words else words
        e = {"k": kind, "p": place, "w": words}
        lst = self.got.setdefault(b, [])
        if not any(o["k"] == kind and o["p"] == place and o["w"] == words for o in lst):
            lst.append(e)


def _events():
    from src.world.story_events import EVENTS
    return EVENTS


def scan(o, place, who, out, seen, up=None):
    """Every Pokemon handed over or standing somewhere in this map's data."""
    if isinstance(o, list):
        for v in o:
            scan(v, place, who, out, seen, up)
        return
    if not isinstance(o, dict):
        return
    who = _who(o.get("text") or (o.get("name") if o.get("team") else "")) or who
    frm = f" from {who}" if who else ""
    lv = lambda v: f" (Lv. {v})" if v else ""
    for k, v in o.items():
        if k in ("_comment", "version_pools", "early"):
            continue
        m = re.match(r"(POKEMON|EGG)_(\d+)$", str(k))
        if m:   # (a battle's "rewards")
            out.add(m.group(2), "gift" if m.group(1) == "POKEMON" else "egg", place, ("Gift" if m.group(1) == "POKEMON" else "Egg") + " after the battle" + (f" with {who}" if who else " there"))
        elif k == "gift_pokemon" and v is not None:
            many = [y for w in v.values() for y in (w if isinstance(w, list) else [w])] if isinstance(v, dict) and "id" not in v else v if isinstance(v, list) else [v]
            caught = "is caught" in json.dumps(o.get("lines") or "")   # (Hisui's Dialga and Palkia: caught as the story's scene plays)
            for x in many:
                x = x.get("id") if isinstance(x, dict) else x
                out.add(x, "meet" if caught else "gift", place, ("Caught there in the story" if caught else f"Gift{frm}") + lv(o.get("gift_level")))
        elif k == "gift_egg" and v is not None:
            for x in v if isinstance(v, list) else [v]:
                out.add(x, "egg", place, f"Egg{frm}")
        elif k == "trade" and isinstance(v, dict) and v.get("give") is not None:
            want = _pid(v.get("want"))
            out.add(v["give"], "trade", place, f"Trade{(' with ' + who) if who else ''}" + (f" for your {F.mon_name(want)}" if want else ""))
        elif k == "choose" and isinstance(v, dict) and (v.get("pokemon") or v.get("egg")):
            for c in v.get("choices") or []:
                out.add(c.get("value"), "egg" if v.get("egg") else "gift", place, f"{'Egg' if v.get('egg') else 'Gift'}{frm}: pick one" + lv(v.get("level")))
        elif k in ("boss", "area_boss", "legend", "wild_flag", "houndoom") and isinstance(v, dict) and v.get("id") is not None:
            out.add(v["id"], "meet", place, "Waits there to battle you" + lv(v.get("level")))
            for x in v.get("variants") or []:
                out.add(x.get("id"), "meet", place, "Waits there to battle you")
        elif k == "totem_gift" and isinstance(v, dict):
            out.add(v.get("id"), "gift", place, f"Gift{frm}, for Totem Stickers" + lv(v.get("level")))
        elif k == "gift_shadow" and isinstance(v, dict):
            out.add(v.get("id"), "gift", place, f"Shadow Pokémon given to you{frm and ' by ' + who}" + lv(v.get("level")))
        elif k == "catch_id":
            out.add(v, "meet", place, "Waits there to battle you")
        elif k == "battle" and isinstance(v, dict) and v.get("catchable") and v.get("team"):
            for x in v["team"]:
                out.add(x, "meet", place, "Waits there to battle you" + lv(v.get("level")))
        elif k == "wild_fixed" and isinstance(v, list) and v:
            out.add(v[0], "meet", place, "Jumps out at you" + lv(v[1] if len(v) > 1 else None))
        elif k == "wild" and isinstance(v, list):
            for r in v if (o.get("wz_alpha") or [0])[0] == 0 else []:   # (a Wild Zone's Alphas: listed with their zone, below)
                if isinstance(r, list) and r:
                    out.add(r[0], "meet", place, _street(up) if o.get("wz_alpha") else "Jumps out at you")
        elif k == "beast_hunt" and isinstance(v, list):
            for r in v:
                if isinstance(r, dict):
                    out.add(r.get("id"), "meet", place, "Waits there to battle you" + lv(r.get("level")))
        elif k == "meet" and isinstance(v, (int, str)):
            out.add(v, "meet", place, "Waits there during a request" + lv(o.get("level")))
        elif k == "raid" and isinstance(v, list) and len(v) > 1:
            out.add(v[1], "raid", place, "Its own Tera Raid crystal")
        elif k == "gives" and o.get("starters"):
            for x in v:
                out.add(x, "gift", place, f"Gift{frm}: the two you didn't pick")
        elif k in ("max_raid_den", "version_dens") and isinstance(v, dict):
            _dens(v, place, out)
        elif isinstance(v, str) and v in _events():
            if (place, v) not in seen:
                seen.add((place, v))
                scan(_events()[v], place, who, out, seen)
        elif isinstance(v, (dict, list)):
            scan(v, place, who, out, seen, o)


def _dens(v, place, out, side=""):
    for a, b in v.items():
        if a in ("SWORD", "SHIELD") and isinstance(b, dict):
            _dens(b, place, out, f" in {a.title()}")
        elif isinstance(b, dict):
            for s in b:
                out.add(s, "raid", place, "Max Raid Battles" + side)


def _keys(region):
    if region == "lumiose":
        return [k for k in F.region_keys("KALOS") if "LUMIOSE" in k or k.startswith("WILD_ZONE_") or k == "LYSANDRE_LABS"]
    return F.region_keys(region.upper()) + (F.region_keys("SEVII") if region == "kanto" else [])


DAY_CARE = {"paldea": "a picnic", "galar": "a Pokémon Nursery"}   # (the others: the Day Care, where the region's data has one)


def pairs():
    return [(*(int(x) for x in k.split(">")), how) for k, how in F.EVO.get("pairs", {}).items()]


def ways(region, items, wild, dex, words):
    """items: the item keys this region gives or sells; wild: the species met in its tables; words(rule): how it evolves."""
    out = Ways()
    keys = _keys(region)
    seen = set()
    for k in keys:
        F.CUR["region"] = F.region_of(k)
        scan(F.MAPS.get(k) or {}, k, "", out, seen)
        p = F.PLACES.get(k) or {}
        scan(p, k, "", out, seen)
        for sh in p.get("shadow_pool") or []:
            out.add(sh.get("id") if isinstance(sh, dict) else sh, "snag", k, "Snag it from a Trainer (Shadow Pokémon)")
        for stn, sps in (p.get("radio_sounds") or {}).items():
            for x in sps or []:
                out.add(x, "radio", k, f"In the grass while the radio plays {stn.title()} Sound")
    from src.world import swarms as SW
    for reg in {"kanto": ("KANTO",)}.get(region, (region.upper(),)):
        for a, e in (SW.SWARMS.get(reg) or {}).items():
            out.add(SW._entry(e)[1], "swarm", a.split("|")[0], "On days when it has a swarm there")
    import shops as SH
    for place, rows in SH.prizes().items():
        if place in keys:
            for kind, what, cost in rows:
                if kind == "POKEMON":
                    out.add(what, "prize", place, f"Game Corner prize: {cost:,} coins")
    for it, pid in FOSSILS.items():
        if it in items:
            out.add(pid, "fossil", None, f"Restored from the {F.item_name(it)}")
    extra(region, out, keys, items)
    rs = (F.DATA.get("REGION_START") or {}).get(region.upper()) or {}
    for x in rs.get("starters") or []:
        out.add(x, "starter", rs.get("starter_area"), "Your first Pokémon, if you pick it")
    # evolving, then breeding, until nothing new comes
    have = set(out.got) | set(wild)
    family = pairs()
    nursery = None if region in ("lumiose", "hisui") else DAY_CARE.get(region) or ("the Day Care" if any('"DAYCARE"' in json.dumps(F.PLACES.get(k) or {}) + json.dumps(F.MAPS.get(k) or {}) for k in keys) else None)
    out.need = {}
    laid = set()   # (the incense babies whose Egg row is in: shown beside any other way)
    changed = True
    while changed:
        changed = False
        for a, b, how in family:
            it = {"UP_GRADE": "UPGRADE"}.get(how.get("item"), how.get("item"))
            if a in have and 0 < b <= 1025:
                if it and it not in items:
                    if b not in have:
                        out.need[b] = it
                    continue
                if b not in have:
                    have.add(b)
                    changed = True
            if nursery and b in have:   # (breeding.INCENSE_BABIES: either parent holds the incense; Paldea's picnics don't ask for one)
                baby, inc = INCENSE.get(int((SPECIES.get(str(b)) or {}).get("egg") or b), (None, None))
                if baby and baby not in laid and not (region == "galar" and baby == 439):   # (Galar's Mr. Mime is Galarian: its Eggs are too)
                    free = region.upper() in NO_INCENSE
                    if free or inc in items:
                        laid.add(baby)
                        have.add(baby)
                        out.need.pop(baby, None)
                        out.got.setdefault(baby, []).append({"k": "hatch", "p": None, "w": nursery, "m": b, **({} if free else {"i": F.item_name(inc)})})
                        changed = True
                    elif baby not in have:
                        out.need[baby] = inc
            if nursery and b in have and a not in have:   # (src/pokemon/breeding.py egg_species: the bottom of its line)
                sp = SPECIES.get(str(b)) or {}
                a = int(sp.get("egg") or b)
                if a in have or "UNDISCOVERED" in (sp.get("egg_groups") or ["UNDISCOVERED"]):
                    continue
                have.add(a)
                out.got.setdefault(a, []).append({"k": "hatch", "p": None, "w": nursery, "m": b})
                changed = True
    if nursery and 490 in have:   # (breeding.PHIONE)
        have.add(489)
        out.got.setdefault(489, []).append({"k": "hatch", "p": None, "w": nursery, "m": 490})
    if 290 in have and 292 not in have:   # (evolution.py "shed")
        have.add(292)
        out.got.setdefault(292, []).append({"k": "evolve", "p": None, "w": "appears beside Ninjask, with a free spot in your party", "m": 290})
    for a, b, how in family:
        it = {"UP_GRADE": "UPGRADE"}.get(how.get("item"), how.get("item"))
        if a in have and b in have and (not it or it in items) and 0 < b <= 1025:
            out.got.setdefault(b, []).append({"k": "evolve", "p": None, "w": words(how), "m": a})
    for lst in out.got.values():
        lst.sort(key=lambda e: ORDER.index(e["k"]))
    out.have = have
    return out


def extra(region, out, keys, items):
    """Ways written in the game's code and its other data files, not on its maps (each from the module it names)."""
    P = F.PLACES
    A = F.DATA
    mod = lambda n: __import__("src.world." + n, fromlist=["x"])
    if region == "kanto":   # (states/overworld/town_kanto.py visit_dojo)
        for x in (106, 107):
            out.add(x, "gift", "SAFFRON_CITY", "Gift at the Fighting Dojo, after you beat the Karate Master (Lv. 25): pick one; the other comes once Sabrina is beaten")
    if region == "johto":
        for x in mod("odd_egg").SPECIES:
            out.add(x, "egg", "JOHTO_ROUTE_34", "The Day-Care Man's Odd Eggs")
        src = _src("states", "overworld", "common.py")
        for x in eval(re.search(r"^PRIMO_EGGS = (\[.*?\])", src, re.M).group(1)):
            out.add(x, "egg", "VIOLET_CITY", "Egg from Primo")
        out.add(133, "gift", "GOLDENROD_CITY", "Gift from Bill at his house, once you've met him")   # (town_johto.py)
        for x in (152, 155, 158):   # (town_story.py: Professor Elm, as Champion)
            out.add(x, "gift", "NEW_BARK_TOWN", "Gift from Professor Elm once you're Champion: the two you didn't pick")
        blocks = json.load(open(os.path.join(F.A, "data", "johto_safari_blocks.json"), encoding="utf-8"))
        for area, kinds in blocks["areas"].items():
            for kd in kinds.values():
                for o in kd.get("objects") or []:
                    for x, lv in o.get("mon") or []:
                        out.add(x, "meet", "JOHTO_SAFARI_ZONE", "In the wild there, once you've set out the objects it likes")
    if region in ("johto", "kanto"):
        for c in json.load(open(os.path.join(F.A, "data", "pokewalker_courses.json"), encoding="utf-8"))["courses"]:
            for m in c["pokemon"]:
                out.add(m["id"], "other", None, f"Pokéwalker: {F.fix(c['name'])}")
    R = mod("roamers").ROAMERS.get(region.upper())
    for x in (R or (None, []))[1]:
        out.add(x[0], "meet", None, f"Roams the region once it's loose (Lv. {x[1]})")
    if region == "hoenn":
        out.add(380, "meet", "HOENN_SOUTHERN_ISLAND", "Southern Island's Pokémon or the one you soar on, by your version")
        out.add(381, "meet", "HOENN_SOUTHERN_ISLAND", "Southern Island's Pokémon or the one you soar on, by your version")
    for k in keys:   # (route_actions._feebas_bite; feebas.LAKES)
        if (P.get(k) or {}).get("feebas_tiles") or k in mod("feebas").LAKES:
            out.add(349, "meet", k, "Fishing, on a few special water tiles only")
    if region == "sinnoh":
        H = mod("honey_trees")
        for g in (H.GROUP_A, H.GROUP_B):
            for x in g:
                out.add(x, "meet", None, "Honey Trees")
        for x in H.GROUP_C:
            out.add(x, "meet", None, "Honey Trees (very rare, and on four of the trees only)")
        G = mod("great_marsh")
        for lst, w in ((G.BEFORE, "some days"), (G.AFTER, "some days, after the National Pokédex")):
            for x in lst:
                if not any(e["p"] == "GREAT_MARSH" for e in out.got.get(x, [])):
                    out.add(x, "meet", "GREAT_MARSH", f"In the grass on {w}")
        for x in mod("pokemon_mansion").SPECIES:
            out.add(x, "meet", "TROPHY_GARDEN", "In the garden on days Mr. Backlot talks about it, after the National Pokédex")
    if region == "unova":
        for g in A.get("HIDDEN_GROTTOES") or []:
            for x in mod("grottoes").species(g):
                out.add(x, "meet", g["area"], "In the Hidden Grotto, some days")
        D = mod("dream_radar")
        for x in [*D.MONS, *D.NAMES]:
            out.add(x, "other", None, "Dream Radar")
    if region == "orre":
        for who, sets in mod("orre_mall").SETS.items():
            for m in sets:
                out.add(m[0], "prize", "ORRE_SHOPPING_MALL", f"The {mod('orre_mall').WHO[who]} sells it: ${mod('orre_mall').PRICE:,} (Lv. {m[1]})")
        for who, sets in mod("orre_safari").SETS.items():
            for m in sets:
                out.add(m[0], "prize", "ORRE_SAFARI_ZONE", f"The {F.fix(mod('orre_safari').WHO[who])} sells it: ${mod('orre_safari').PRICE:,} (Lv. {m[1]})")
    if region == "kalos":
        days = {}
        for t, slots in mod("friend_safari").SAFARI.items():
            for sl in slots:
                for x, _r in sl:
                    days.setdefault(x, []).append(t.title())
        for x, ts in days.items():
            out.add(x, "meet", "FRIEND_SAFARI", f"On days the {' or '.join(ts)} Safari is open")
    if region == "lumiose":
        for th in (A.get("HYPERSPACE_THEMES") or {}).values():
            for x in A.get(th.get("wild_pool_percentages") or "") or {}:   # (src/states/overworld/hyperspace.py)
                out.add(x, "meet", None, f"Hyperspace Lumiose: {F.fix(th['hyperspace']['theme'])}")
        for n, z in mod("kalos_wild_zones").ZONES.items():
            for x, lo, _hi in z.get("alphas") or []:
                out.add(x, "meet", f"WILD_ZONE_{n}", f"An Alpha lives there (Lv. {lo})")
    if region == "hisui":
        for kind, w in (("tree", "Now and then one leaps out when you take a tree's Wood or Apricorn"), ("ore", "Now and then one leaps out when you take ore")):
            for x in mod("hisui_field_acts")._pool(kind):
                out.add(x, "meet", None, w)
        for a in (A.get("HISUI_DISTORTIONS") or {}).values():
            for pl in dict.fromkeys(s[0] for s in a["spots"]):
                for x in a["mons"]:
                    out.add(x, "meet", pl, "In a space-time distortion")
    if region == "galar":
        for (top, bottom), x in {("Bird", "Drake"): 880, ("Bird", "Dino"): 881, ("Fish", "Drake"): 882, ("Fish", "Dino"): 883}.items():   # (town_kanto.FOSSIL_COMBOS)
            out.add(x, "fossil", "GALAR_ROUTE_6", f"Restored by Cara Liss from a Fossilized {top} and a Fossilized {bottom}")
        L = json.load(open(os.path.join(F.A, "data", "galar_max_lair.json"), encoding="utf-8"))
        for x in L["pool"] + L["legends"]:
            out.add(x["id"], "raid", "CROWN_TUNDRA", "Dynamax Adventures in the Max Lair")
    if region == "paldea":
        for k in keys:
            up = (P.get(k) or {}).get("upgrades") or {}
            for n in (up.get("pools") or {}).values():
                sides = [s for s in ("SCARLET", "VIOLET") if A.get(n.replace("_PERCENTAGES", f"_{s}_PERCENTAGES"))]
                pools = [set(A[n.replace("_PERCENTAGES", f"_{s}_PERCENTAGES")]) for s in sides] or [set(A.get(n) or {})]
                base = set(A.get(n.replace("_UPGRADED", "")) or {})
                for x in sorted(set().union(*pools) - base):
                    inn = [s.title() for s, p in zip(sides, pools) if x in p]
                    out.add(x, "meet", k, "In the wild once the Terarium's biome has had its upgrade from the League Club" + (f" ({inn[0]})" if len(inn) == 1 and len(sides) == 2 else ""))
        den = A.get("MAX_RAID") or {}
        rows = {}
        for side, stars in (den.get("version_dens") or {}).items():
            for st, mons in stars.items():
                for x in mons:
                    rows.setdefault(x, {}).setdefault(side, set()).add(int(st))
        for x, by in rows.items():
            st = sorted(set().union(*by.values()))
            out.add(x, "raid", None, f"Tera Raid Battles, {st[0]}{'-' + str(st[-1]) if st[-1] != st[0] else ''} star{'s' if st[-1] > 1 else ''}" + (f" ({next(iter(by)).title()})" if len(by) == 1 else ""))
        for row in mod("paldea_snacks").LEGENDS:
            out.add(row[1], "meet", None, f"Waits {row[7]} once you have its treat from Snacksworth (Lv. {row[3]})")
        C = json.load(open(os.path.join(F.A, "data", "paldea_coaches.json"), encoding="utf-8"))["trades"]
        for who, t in C.items():
            out.add(t["id"], "trade", "TERARIUM_CENTRAL_PLAZA", f"Trade with {who.title()} in the League Club Room")


EVO_ALIAS = {"UP_GRADE": "UPGRADE"}


def region_items(region, known):
    """The evolution items this region gives or sells: its item pages', any its maps' data names, a department store's shelf
    (src/states/systems/mart.py: every evolution item), and the shops written in the code."""
    ev = {EVO_ALIAS.get(h["item"], h["item"]) for h in F.EVO.get("pairs", {}).values() if h.get("item")} | set(FOSSILS) | {i for _b, i in INCENSE.values()}
    keys = _keys(region)
    text = " ".join(json.dumps(F.MAPS.get(k) or {}) + json.dumps(F.PLACES.get(k) or {}) for k in keys)
    from src.world.story_events import EVENTS
    text += " ".join(json.dumps(v) for n, v in EVENTS.items() if f'"{n}"' in text)
    have = {EVO_ALIAS.get(i, i) for i in known} | {i for i in ev if f'"{i}' in text} | ({"UPGRADE"} if '"UP_GRADE' in text else set())
    if any((F.PLACES.get(k) or {}).get("department_store") or k in ("CELADON_CITY", "GOLDENROD_CITY") for k in keys):
        have |= ev - {"UPGRADE", "CRYSTAL_STONE"} - set(FOSSILS) - {i for _b, i in INCENSE.values()}
    mod = lambda n: __import__("src.world." + n, fromlist=["x"])
    more = []
    if region == "hisui":
        more = [i for i, _c in mod("hisui_village").SHELF] + list(mod("hisui_distortions").ITEM_POOL)
    if region == "paldea":
        A = mod("paldea_auction")
        more = [r[0] for v in A.VENUES.values() for r in v] + [r[0] for r in A.LEGEND_LOTS] + [r[0] for r in mod("paldea_printer").STANDARD + mod("paldea_printer").LOTTO] \
            + [s[0] for s in mod("paldea_others").SWAPS]
    if region == "unova":
        J = mod("join_avenue")
        more = re.findall(r"[A-Z][A-Z_]{4,}", json.dumps([J.KINDS, J.ANTIQUE], default=str))
    if region == "orre":
        more = re.findall(r"[A-Z][A-Z_]{4,}", _src("world", "orre_safari.py") + _src("world", "orre_coupons.py"))
    return have | {EVO_ALIAS.get(i, i) for i in more if EVO_ALIAS.get(i, i) in ev}


if __name__ == "__main__":
    import build_site as BS
    site = sys.argv[1]
    for key, title, _s in BS.REGIONS:
        d = json.load(open(os.path.join(site, "data", f"{key}.json"), encoding="utf-8"))
        its = region_items(key, {v["key"] for v in d["items"].values()})
        wild = {int(i) for i, m in d["mons"].items() if m["wild"]}
        if key == "lumiose":
            k2 = json.load(open(os.path.join(site, "data", "kalos.json"), encoding="utf-8"))
            its = region_items(key, {v["key"] for v in k2["items"].values()})
            wild = {int(i) for i, m in k2["mons"].items() if any(w["p"] in _keys(key) for w in m["wild"])}
        o = ways(key, its, wild, d["dex"], BS.evo_words)
        miss = [i for i in d["dex"] if i not in wild and not o.got.get(i)]
        print(f"{key}: dex {len(d['dex'])}, wild {len(set(d['dex']) & wild)}, unexplained {len(miss)}:",
              [(i, F.mon_name(i)) + ((o.need[i],) if i in o.need else ()) for i in miss])
