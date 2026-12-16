"""Build the walkthrough page from the written parts and the game's facts (region/encyclopedia, 11-24).

    python dev/encyclopedia/build.py kanto OUT.html

Reads dev/encyclopedia/<region>/part*.html (our own words) and fills their markers from facts.py:

    {{tables:KEY}}            the place's Available Pokemon table(s) and its Items table, side by side
    {{wild:KEY}} {{items:KEY}} one of them on its own ({{items:KEY:Room title}} = that room's items only)
    {{trainers:KEY}}          the trainers on the place's map (and in its rooms, Gym Leaders left out);
                              {{trainers:KEY:Room title}} = one room's only
    {{battle:KEY:Name}}       a story battle box (a Leader, the rival, a boss), found by name
    {{battle:KEY:Name|text}}  ...with a line under it
    {{journal:ID}}            the Journal's own mission text, in its box
    {{mart}} {{prizes}}       the Poke Mart counter by badges; route trainers' prizes by badges

Each part file starts with <!--title: ...-->; its h2 / h3 headings make its contents box. Every icon goes into the page
once, as a CSS class, so the page stays small.
"""
import base64
import html
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import facts as F  # noqa: E402

SPR = os.path.join(F.A, "graphics", "sprites")
ICONS = {}


def icon(kind, fname):
    """A CSS class for one sprite (embedded once)."""
    if not fname:
        return ""
    path = (os.path.join(F.A, "graphics", "badges", fname) if kind == "b"
            else os.path.join(SPR, "icons" if kind == "p" else "items", fname))
    if not os.path.exists(path):
        return ""
    cls = kind + re.sub(r"[^a-z0-9]", "_", fname.lower().rsplit(".", 1)[0])
    if cls not in ICONS:
        from io import BytesIO
        from PIL import Image
        im = Image.open(path).convert("RGBA")
        if kind == "p" and im.width == 2 * im.height:   # (party icons: two frames side by side, the first one)
            im = im.crop((0, 0, im.height, im.height))
        box = im.getbbox()
        if box:
            im = im.crop(box)
        buf = BytesIO()
        im.save(buf, "PNG", optimize=True)
        ICONS[cls] = base64.b64encode(buf.getvalue()).decode()
    return f'<i class="ic {cls}" aria-hidden="true"></i>'


def esc(s):
    return html.escape(str(s), quote=False)


def ours():
    return '<span class="ours">ours</span>'


def rate(v):
    if v < 0.1:
        return "&lt;0.1%"
    if v < 0.95:
        return "&lt;1%"
    return f"{int(v + 0.5)}%"


def lv(r):
    a, b = r["lv"]
    return f"{a}" if a == b else f"{a}–{b}"


def mon_link(pid, name):
    b = F.base_id(pid)
    return f'<a class="x" href="#mon-{b}">{esc(name)}</a>' if 0 < b <= 1025 else esc(name)


_BY_NAME = {}


def dress_mons(text):
    """A hand-written battle box's Pokemon (<span class="mon sm">Galarian Meowth <span class="lv">..) gets its picture and its
    link, as the generated boxes have: found by its name, a form by its species' (12-15). A name it can't place stays as it is."""
    import unicodedata

    def key(n):
        n = unicodedata.normalize("NFD", n.lower().replace("’", "'"))
        return " ".join(re.sub(r"[^a-z0-9♀♂ ]", "", re.sub(r"[-:]", " ", n)).split())
    if not _BY_NAME:
        names = {i: key(F.mon_name(i)) for i in range(1, 1026)}
        for i, n in names.items():   # ("aegislash shield", "mr rime": a species the data names with its form, by its first word too)
            first = n.split(" ")[0]
            if " " in n and sum(x.split(" ")[0] == first for x in names.values()) == 1:
                _BY_NAME[first] = i
        _BY_NAME.update({n: i for i, n in names.items()})

    def rep(m):
        raw = re.sub(r"&#(?:39|x27);", "'", m.group(2))
        low = key(raw)
        pid = _BY_NAME.get(low)
        if pid is None and " or " not in low and "," not in raw:
            words = low.split()   # ("Necrozma (Dusk Mane)", "Zacian - Crowned Sword", "Shadow Skarmory")
            hits = {_BY_NAME[" ".join(words[i:j])] for i in range(len(words)) for j in range(i + 1, len(words) + 1)
                    if " ".join(words[i:j]) in _BY_NAME}
            pid = hits.pop() if len(hits) == 1 else None
        if pid is None:
            return m.group(0)
        return f'{m.group(1)}{icon("p", f"{pid}.png")}<a class="x" href="#mon-{pid}">{m.group(2).strip()}</a>{m.group(3)}'
    return re.sub(r'(<span class="mon sm">)([^<>{}]+?)(\s*<(?:span|/span))', rep, text)


def item_link(key, name):
    return f'<a class="x" href="#item-{str(key).lower()}">{esc(name)}</a>'


def mon_cell(r):
    tags = ""
    if r.get("after"):
        tags += f' <span class="when">after {esc(r["after"].title())}</span>'
    if r.get("ours") or r.get("after"):
        tags += " " + ours()
    return f'<span class="mon">{icon("p", r["icon"])}{mon_link(r["id"], r["name"])}</span>{tags}'


# ---------------------------------------------------------------- the story level cap (src/world/levels.py)
_LV = open(os.path.join(F.ROOT, "src", "world", "levels.py"), encoding="utf-8").read()
CAP_OVER = int(re.search(r"CAP_OVER_ACE = (\d+)", _LV).group(1))
LIFT_BELOW = int(re.search(r"CAP_LIFT_BELOW = (\d+)", _LV).group(1))
LIFT_ABOVE = int(re.search(r"CAP_LIFT_ABOVE = (\d+)", _LV).group(1))
CAP = {"badges": 0, "post": False, "region": "KANTO", "done": -1}   # set as the parts go, by {{badges:N}} / {{badges:post}}
#   ("done": a ladder region's last story step done, {{ladder:FLAG}}: REGION_START "level_ladder" - Lumiose City, 12-01)


def ladder():
    """REGION_START "level_ladder" [[flag, ace], ...] of the region being built (levels.story_ace: no Gyms, the story climbs)."""
    return ((F.DATA.get("REGION_START") or {}).get(CAP["region"]) or {}).get("level_ladder") or []


def _table(name, region):
    """levels.py's per-region table entry: GYM_ACE (a list), CHAMPION_ACE / LEAGUE_REMATCH_FLOOR (a number)."""
    block = _LV[_LV.index(name + " = {"):]
    m = re.search(rf'"{region}": (\[[\d, ]+\]|\d+)', block[:block.index("}") + 1])
    return eval(m.group(1)) if m else None


def story_ace(badges):
    """levels.story_ace: the next Leader's ace (never lower than an earlier one), the Champion's with all eight."""
    aces = _table("GYM_ACE", CAP["region"])
    return max(aces[:badges + 1]) if badges < len(aces) else _table("CHAMPION_ACE", CAP["region"])


def cap_band(f):
    """Gone (Jordan 11-24, main): wild Pokemon always come at their place's own level (levels.wild_level), so the tables
    have no "At the cap" column any more."""
    return None


RODS = {"Old Rod": 5, "Good Rod": 10, "Super Rod": 15}


def at_cap(r, band, fixed_land):
    if not band or (fixed_land and r["how"] not in RODS and r["how"] != "Surfing"):
        return "—"
    lo, hi = band
    need = RODS.get(r["how"])
    if need:
        lo, hi = max(lo, need), max(hi, need)
    return f"{lo}" if lo == hi else f"{lo}–{hi}"


def cap_html():
    lad = ladder()
    if lad and not CAP["post"]:   # (levels.story_ace: the next step's ace, never below an earlier one's)
        d = CAP["done"]
        ace = max(int(a) for _f, a in lad[:min(d + 2, len(lad))])
        nxt = int(lad[d + 1][1]) if d + 1 < len(lad) else ace
        return (f'<div class="note cap"><b>Level cap: Lv {ace + CAP_OVER}</b> until your next story battle. Your Pokémon stop '
                f"gaining Exp. there, and Rare Candies stop working. That battle's best Pokémon is Lv {nxt}.</div>")
    if CAP["post"]:
        return ('<div class="note cap"><b>Level cap: your team.</b> After the title the cap follows your own team: it\'s your '
                f'highest level, and never below Lv {_table("LEAGUE_REMATCH_FLOOR", CAP["region"]) or 50}. Wild Pokémon stay at each place\'s own level, and '
                'trainers keep their own levels.</div>')
    n = CAP["badges"]
    ace = story_ace(n)
    nb = len(_table("GYM_ACE", CAP["region"]))
    boss = "Leader"
    if CAP["region"] == "HISUI":   # (levels.py: Hisui's "badges" are the Galaxy Team's star ranks; the credits are its title)
        who, boss = (f"you reach {n + 1} star{'s' if n else ''}" if n < nb else "the credits"), "big battle"
    elif CAP["region"] == "ALOLA" and n < nb:   # (levels.py: Alola's "badges" are the four Kahunas' grand-trial stamps)
        who = f"the {['first', 'second', 'third', 'fourth'][n]} Kahuna's grand trial"
    else:
        who = (f"your {['first', 'second', 'third', 'fourth', 'fifth', 'sixth', 'seventh', 'eighth'][n]} badge" if n < nb
               else "the Champion")
    return (f'<div class="note cap"><b>Level cap: Lv {ace + CAP_OVER}</b> until {who}. Your Pokémon stop gaining Exp. there, '
            f"and Rare Candies stop working. The next {boss}'s best Pokémon is Lv {ace}.</div>")


def captable_html():
    """The cap for each badge count, with the Leader usually next (levels.GYM_ORDER) and his best Pokemon."""
    order = re.findall(r'"([A-Z_]+)"', re.search(rf'"{CAP["region"]}": \[([^\]]+)\]', _LV[_LV.index("GYM_ORDER"):]).group(1))
    rows = []
    nb = len(_table("GYM_ACE", CAP["region"]))
    for n in range(nb + 1):
        ace = story_ace(n)
        if n < nb:
            leader = ((F.PLACES.get(order[n]) or {}).get("gym") or {}).get("leader") or {}
            town = (FACTS[order[n]]["name"] if order[n] in FACTS
                    else (F.PLACES.get(order[n]) or {}).get("route_name") or order[n].replace("_", " ").title())
            nxt = f"{leader['name']} ({town})" if leader.get("name") else f"the {town} Gym"
            if CAP["region"] == "ALOLA":   # (no Gyms: each island's Kahuna, levels.GYM_ORDER's places)
                nxt = f"{['Hala', 'Olivia', 'Nanu', 'Hapu'][n]}'s grand trial ({town})"
        else:
            nxt = "the Elite Four and the Champion" if nb == 8 else "the League's champion"
        rows.append(f"<tr><td>{n}</td><td><b>Lv {ace + CAP_OVER}</b></td><td>{esc(nxt)}</td><td>Lv {ace}</td></tr>")
    rows.append(f"<tr><td>Champion</td><td><b>Your team</b></td><td>the post-game</td><td>—</td></tr>")
    return ('<div class="frame captab"><table><caption>The story level cap</caption><thead><tr><th>Badges</th><th>Cap</th>'
            '<th>Next (usual order)</th><th>Their best</th></tr></thead>'
            f'<tbody>{"".join(rows)}</tbody></table></div>')


def wild_table(rows, caption, water=False, band=None, fixed_land=False):
    if not rows:
        return ""
    cap_col = band is not None
    times = any(r.get("times") for r in rows)   # (HGSS's morning / day / night tables, or B2W2's seasons: a rate for each)
    order = ("Morning", "Day", "Evening", "Night", "Spring", "Summer", "Autumn", "Winter")
    tt = [t for t in order if any(t in (r.get("times") or {}) for r in rows)]

    def rates(r):
        if times:
            if not r.get("times"):   # (the same all year: its one rate in every season)
                return "".join(f'<td class="rate">{rate(r["rate"])}</td>' for t in tt)
            return "".join(f'<td class="rate">{rate(r["times"][t]) if r.get("times", {}).get(t) else "—"}</td>' for t in tt)
        return f'<td class="rate">{rate(r["rate"])}</td>'
    body = "".join(f'<tr><td>{mon_cell(r)}</td><td><span class="how">{esc(r["how"])}</span></td><td>{lv(r)}</td>'
                   + (f'<td>{at_cap(r, band, fixed_land)}</td>' if cap_col else "")
                   + rates(r) + '</tr>' for r in rows)
    return (f'<div class="frame{" water" if water else ""}"><table><caption>{esc(caption)}</caption>'
            '<thead><tr><th>Pokémon</th><th>How</th><th>Levels</th>' + ("<th>At the cap</th>" if cap_col else "")
            + ("".join(f"<th>{t}</th>" for t in tt) if times else '<th>Rate</th>') + '</tr></thead>'
            f'<tbody>{body}</tbody></table></div>')


def wild_html(f):
    w = f["wild"]
    out = []
    band = cap_band(f)
    fixed = any("wild_levels" in n for n in w.get("notes", []))
    if w["land"]:
        out.append(wild_table(w["land"], "Available Pokémon", band=band, fixed_land=fixed))
    for z in w["zones"]:
        out.append(wild_table(z["rows"], f"Available Pokémon: {z['zone']}", band=band, fixed_land=fixed))
    for how, cap in (("Headbutt", "Headbutt trees"), ("Rock Smash", "Rock Smash")):
        rows = [r for r in w["trees"] if r["how"] == how]
        if rows:
            out.append(wild_table(rows, cap, band=band, fixed_land=fixed))
    if w["water"]:
        out.append(wild_table(w["water"], "On the water" if (w["land"] or w["zones"]) else "Available Pokémon (water)", water=True,
                              band=band, fixed_land=fixed))
    if w.get("tera"):
        out.append(tera_table(w["tera"]))
    if w.get("hordes"):
        out.append(horde_table(w["hordes"]))
    if w.get("shadows"):
        out.append(shadow_table(w["shadows"]))
    if w.get("dexnav"):   # (Hoenn's DexNav and Sinnoh's Poke Radar)
        out.append(dexnav_table(w["dexnav"], band))
    return "".join(out)


def tera_table(rows):
    """Paldea's wild Tera Pokemon here, and the Terarium's Stellar crystals (facts.tera_of)."""
    out = ""
    one = sorted((r for r in rows if r["tera"] != "Stellar"), key=lambda r: r["mons"][0]["lv"])
    if one:
        body = "".join(f'<tr><td>{mon_cell(r["mons"][0])}</td><td>{esc(r["tera"])}</td><td>{r["mons"][0]["lv"]}</td>'
                       f'<td>{esc(r["where"])}</td></tr>' for r in one)
        out += ('<div class="frame"><table><caption>Wild Tera Pokémon</caption><thead><tr><th>Pokémon</th><th>Tera Type</th>'
                f'<th>Level</th><th>Where</th></tr></thead><tbody>{body}</tbody></table>'
                '<p class="small">Back every day. See <a href="#mechanic-paldea-wild-tera">Wild Tera Pokémon</a>.</p></div>')
    star = [r for r in rows if r["tera"] == "Stellar"]
    if star:
        body = "".join(f'<tr><td>{mon_cell(r["mons"][0])} Lv {r["mons"][0]["lv"]}</td><td>'
                       + ", ".join(f'{mon_link(m["id"], m["name"])} Lv {m["lv"]}' for m in r["mons"][1:])
                       + f'</td><td>{esc(r["where"])}</td></tr>' for r in star)
        out += ('<div class="frame"><table><caption>Stellar Pokémon (after The Indigo Disk)</caption><thead><tr><th>First</th>'
                f'<th>Then one of these each day</th><th>Where</th></tr></thead><tbody>{body}</tbody></table>'
                '<p class="small">See <a href="#mechanic-paldea-wild-tera">Wild Tera Pokémon</a>.</p></div>')
    return out


def shadow_table(rows):
    """Orre's Shadow Pokemon here: whose team each one is in, to snag with the Snag Machine (src/world/shadow.py)."""
    body = "".join(f'<tr><td>{mon_cell(dict(r, after=None))}</td><td>{esc(r["trainer"]) or "—"}'
                   + (' <span class="small">(in a story scene)</span>' if r["event"] else "")
                   + f'</td><td>{("Lv " + str(r["lv"])) if r.get("lv") else "—"}</td></tr>' for r in rows)
    return ('<div class="frame"><table><caption>Shadow Pokémon to snag</caption><thead><tr><th>Pokémon</th><th>Trainer</th>'
            f'<th>Level</th></tr></thead><tbody>{body}</tbody></table></div>')


def horde_table(rows):
    """ORAS's hordes (src/world/hordes.py): five wild Pokemon at once, your one Pokemon against all five."""
    share = rows[0]["share"]

    def who(r):
        ids = r["ids"]
        if len(set(ids)) == 1:
            return f"{mon_cell(r)} ×5"
        parts = []
        for i in dict.fromkeys(ids):
            parts.append(f"{mon_cell(dict(r, id=i, name=F.mon_name(i), icon=f'{F.base_id(i)}.png'))} ×{ids.count(i)}")
        return " + ".join(parts)
    body = "".join(f'<tr><td>{who(r)}</td><td>{lv(r)}</td><td class="rate">{rate(r["rate"])}</td></tr>' for r in rows)
    return ('<div class="frame"><table><caption>Hordes</caption><thead><tr><th>Five at once</th><th>Levels</th><th>Rate</th></tr></thead>'
            f'<tbody>{body}</tbody></table><p class="small">About {round(share * 100)}% of the wild battles here are hordes: five '
            'Pokémon at once against your one.</p></div>')


def dexnav_table(rows, band):
    early = [r for r in rows if r["dex_when"] == "origin"]
    late = [r for r in rows if r["dex_when"] == "title"]
    radar = [r for r in rows if r["dex_when"] == "radar"]
    out = wild_table(radar, "Poké Radar (after the National Pokédex)", band=band) if radar else ""
    if early:
        out += wild_table(early, "Hidden Pokémon (DexNav, after the Cave of Origin)", band=band)
    if late:
        out += wild_table(late, "Hidden Pokémon (DexNav, after the title)", band=band)
    return out


def human_cond(c):
    """A condition from the data, in words (only the kinds we can say for sure); None when we can't."""
    if not c:
        return None
    cs = c if isinstance(c, list) else [c]
    words = []
    for x in cs:
        x = str(x)
        m = re.match(r"caught_range:(\d+)-(\d+)", x)
        if m:
            words.append(f"Catch all {int(m.group(2)) - int(m.group(1)) + 1} Pokémon from #{m.group(1)} to #{m.group(2)}")
            continue
        m = re.match(r"has_badge:(\w+)$", x)
        if m:
            words.append(f"After the {m.group(1).replace('_', ' ').title()} Badge")
            continue
        m = re.match(r"(?:not:|not )?has_(\w+)_badge$", x)
        if m:
            words.append(("Before" if x.startswith("not") else "After") + f" the {m.group(1).title()} Badge")
            continue
        if x.startswith(("not got_", "not received_", "not:got_", "not:received_")):
            continue   # (just "once")
        return None
    return "; ".join(words) or None


def item_rows(f, room=None):
    rows, seen = [], set()
    for i in f["items"]:
        if room and i["where"] != room:
            continue
        key = (i["item"], i["where"], i.get("at"), i.get("who"), i.get("flag"))
        if key in seen:
            continue
        seen.add(key)
        place = "" if i["where"] == "outside" else i["where"]
        if i.get("hidden"):
            how = ("Hidden: step on the spot (the Dowsing Machine finds it)" if CAP["region"] in ("UNOVA", "KALOS")
                   else "Hidden: step on the spot (the Itemfinder beeps near it)")
        elif i.get("found"):
            how = "On the ground"
        elif str(i.get("who") or "").lower() == "item ball":
            how = "In a Poké Ball on the ground"
        elif i.get("story"):
            how = "Given in the story"
        else:
            who = re.sub(r"^(Talk to |Show )", "", i.get("who") or "")
            if who.split(" ")[0] in ("A", "An", "The", "Return", "Give", "Visit", "Trade", "Bring", "Take", "Use", "Look"):
                who = ""   # (a menu label, not a person: "Return the Gold Teeth")
            keep = {"HP", "PP", "CD", "TM", "HM", "X", "SS", "S.S."}   # (letters that stay capitals: "HP Up", "Battle CD 33")
            how = (f"From {' '.join(w if w in keep else w.capitalize() for w in who.split()) if who.isupper() else who}"
                   if who else "Given")
        where = f"{place}: {how}" if place else how
        when = WHEN.get(f"{f['key']}:{i['item']}:{i['where']}") or human_cond(i.get("needs")) or ""
        qty = f" ×{i['qty']}" if isinstance(i.get("qty"), int) and i["qty"] > 1 else ""
        rows.append((i, where, when, qty))
    return rows


def items_html(f, room=None):
    rows = item_rows(f, room)
    n = 0 if room else f.get("digs", 0)   # (Hisui's dig spots: one line, not a row each)
    digs = (f'<p class="small">{"One spot" if n == 1 else f"{n} spots"} here {"has" if n == 1 else "have"} something buried. Ride Ursaluna to sniff '
            f'{"it" if n == 1 else "them"} out and dig: what comes up is a surprise.</p>') if n else ""
    if not rows:
        return digs
    has_when = any(w for _, _, w, _ in rows)
    head = "<th>Item</th><th>Where</th>" + ("<th>When</th>" if has_when else "")
    body = "".join(f'<tr><td><span class="item">{icon("i", i.get("sprite"))}{item_link(i["item"], i["name"])}{qty}</span></td><td>{esc(where)}</td>'
                   + (f"<td>{esc(when)}</td>" if has_when else "") + "</tr>" for i, where, when, qty in rows)
    return f'<div class="frame"><table><caption>Items</caption><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>' + digs


def team_html(team):
    def alt(m):   # (Hoenn's villains: Omega Ruby's Pokemon / Alpha Sapphire's)
        a = m.get("alt")
        return f' / {icon("p", a["icon"])}{mon_link(a["id"], a["name"])}' if a else ""
    return " ".join(f'<span class="mon sm">{icon("p", m["icon"])}{mon_link(m["id"], m["name"])}{alt(m)}'
                    + (f' <span class="lv">Lv {m["lv"]}</span>' if m.get("lv") else "") + "</span>" for m in team)


CLASS_WORDS = {"GYM_LEADER": "Gym Leader", "ROCKET": "Team Rocket", "TEAM_ROCKET": "Team Rocket", "TEAM_VILLAIN": "Team Magma/Aqua", "MIROR_BPEON": "Miror B. Peon", "ROCKET_GRUNT": "Team Rocket Grunt", "ACE_TRAINER": "Ace Trainer",
               "COOLTRAINER": "Cooltrainer", "BLACKBELT": "Black Belt", "BUG_CATCHER": "Bug Catcher", "POKEMANIAC": "PokéManiac",
               "SUPER_NERD": "Super Nerd", "BIRD_KEEPER": "Bird Keeper", "CUE_BALL": "Cue Ball", "PSYCHIC_M": "Psychic",
               "PSYCHIC_F": "Psychic", "ELITE_FOUR": "Elite Four", "RIVAL": "Rival", "CHAMPION": "Champion",
               "BB_ELITE_FOUR": "BB Elite Four", "BB_CHAMPION": "BB League Champion"}


def class_word(c):
    c = str(c or "")
    return CLASS_WORDS.get(c, c.replace("_", " ").title())


def trainer_name(t):
    who = t.get("who") or ""
    n = (t["name"] if who.isupper() and t.get("name") else who) or t["name"] or ""
    n = re.sub(r"\s+\d+$", "", n.replace("{rival_name}", "Your rival").strip())   # ("Grunt 373": the fan game's trainer number)
    if not str(t.get("class") or "").startswith("BATTLE") and not re.match(r"Battle (Girl|Boy)\b", n):
        n = re.sub(r"^Battle\s+", "", n)   # (an event battle named by its menu label: "Battle Courtney")
    cw = class_word(t.get("class"))
    if re.search(r"(Magma|Aqua)", n) or (t.get("class") == "ROCKET_LEADER" and CAP["region"] == "HOENN"):
        return n   # (Hoenn's teams name themselves: "Magma Admin Tabitha"; Zinnia uses the boss class, not Team Rocket)
    if n.lower() in cw.lower().split() or n.lower() == cw.lower():
        return cw
    if len(n.split()) >= 2 and t.get("class") not in ("ROCKET", "ROCKET_GRUNT", "TEAM_ROCKET"):
        return n   # (the name already says who: "Karate Master Koichi", "Camper Liam")
    return n if n.lower().startswith(cw.lower().split()[0]) or t.get("class") in ("RIVAL", "GYM_LEADER", None) else f"{cw} {n}"


def all_trainers(f):
    """Every trainer once; a Gym trainer's copy in the Gym room wins over the gym data's (so room tables find it)."""
    seen, out = {}, []
    for t in f["battles"] + f["trainers"]:
        k = (trainer_name(t), tuple(m["id"] for m in t["team"]))
        lvs = tuple(m.get("lv") for m in t["team"])
        if k in seen and all(lvs) and all(m.get("lv") for m in out[seen[k]]["team"])                 and lvs != tuple(m.get("lv") for m in out[seen[k]]["team"]):
            k = k + (lvs,)   # (same name and Pokemon, other levels: another trainer, as the hideout's grunts)
        if k in seen:
            if t.get("spot"):
                out[seen[k]]["spot"] = True   # (the same trainer stands on a map spot: fought on the map)
            if t.get("by_starter") and not out[seen[k]].get("by_starter"):   # (keep the copy with the teams by starter)
                t = dict(t, where=out[seen[k]]["where"], who=out[seen[k]].get("who"))
                out[seen[k]] = t
            continue
        seen[k] = len(out)
        out.append(t)
    return out


def trainers_html(f, room=None):
    """The place's trainers as a table: all of them (a Where column when they're on several floors / in rooms), or one
    room's / floor's ({{trainers:KEY:Title}}). Leaders, rivals and story battles get boxes instead."""
    picked = []
    for t in all_trainers(f):
        if t["where"] == "Gym Leader" or t.get("class") in ("GYM_LEADER", "RIVAL", "CHAMPION", "ELITE_FOUR", "ROCKET_LEADER", "ROCKET_BOSS"):
            continue
        if id(t) in BOXED:
            continue   # (it has its own battle box somewhere in the walkthrough)
        if t.get("name") == "Nemona" and str(f["key"]).startswith("PALDEA_"):
            continue   # (she waits in every Gym's lobby, by your Badges: three battles, each boxed once in the walkthrough)
        if t["where"].startswith("story") or (t.get("boss") and "Gym" not in t["where"]):
            continue   # (bosses get a battle box: Jessie & James, a Rocket admin)
        if room and t["where"] != room:
            continue
        picked.append(t)
    if not picked:
        return ""
    wheres = {t["where"] for t in picked}
    show = not room and len(wheres) > 1
    rows = []
    for t in picked:
        w = "" if t["where"] in ("on the map", "outside") else t["where"]
        rows.append(f'<tr><td><b>{esc(trainer_name(t))}</b></td>' + (f'<td>{esc(w)}</td>' if show else "")
                    + f'<td>{team_html(t["team"])}</td></tr>')
    town = (F.PLACES.get(f["key"]) or {}).get("area_type") == "town"
    cap = "Trainers" + (f": {esc(room)}" if room else "") + f'<span class="style">{"battle screen" if town else "on the map"}</span>'
    return (f'<div class="frame"><table><caption>{cap}</caption><thead><tr><th>Trainer</th>' + ("<th>Where</th>" if show else "")
            + f'<th>Pokémon</th></tr></thead><tbody>{"".join(rows)}</tbody></table></div>')


def find_trainer(f, name):
    """By name (or who); "Name@2" = the second one with that name (the late Route 22 rival)."""
    nth = 1
    if "@" in name:
        name, nth = name.rsplit("@", 1)
        nth = int(nth)
        hits = [t for t in all_trainers(f) if name.lower() in ((t.get("who") or "") + " " + (t["name"] or "")).lower()]
        return hits[nth - 1] if len(hits) >= nth else None
    n = name.lower().strip()
    for t in all_trainers(f):
        if n == (t.get("who") or "").lower() or n == (t["name"] or "").lower():
            return t
    for t in all_trainers(f):
        if n in (t.get("who") or "").lower() or n in (t["name"] or "").lower():
            return t
    return None


def reward_words(t):
    out = []
    for k, v in (t.get("reward_keys") or {}).items():
        if k == "message" or v in (0, False, None):   # (balls: 0 = none)
            continue
        mm = re.match(r"^(?:POKEMON_?)?(\d+)$", str(k))
        nm = F.mon_name(mm.group(1)) if mm else F.item_name(k)
        out.append(f"{nm} ×{v}" if isinstance(v, int) and v > 1 else nm)
    cls = str(t.get("class") or "").upper()
    keys = [str(k) for k in (t.get("reward_keys") or {})]
    if cls in ("ELITE_FOUR", "CHAMPION"):   # (battle.py, every region: _calc_candy_reward 4 / 10 on a win; _tm_reward a TM unless their rewards hold one)
        if "RARE_CANDY" not in keys:
            out.append(f"Rare Candy ×{10 if cls == 'CHAMPION' else 4}")
        if not any(re.match(r"^TM\d{3}$", k) for k in keys):
            out.append("a TM")
    if t.get("badge"):
        b = t["badge"].replace("_", " ").title()
        out.insert(0, f"the {b}" if b.lower().endswith(("badge", "trophy")) else f"the {b} Badge")
    return ", ".join(out)


STORY_CLASSES = ("RIVAL", "ROCKET_LEADER", "GYM_LEADER", "ELITE_FOUR", "CHAMPION")


def on_map(f, t):
    """In the Overworld style, fought on the map: a trainer standing on a walked map's spot (not a town's), unless it's an
    important story battle (dungeon.py story_battle: a boss, or a rival / Rocket leader / Leader / Elite Four / Champion,
    Jordan 11-24). Event and town battles use the battle screen."""
    if not t.get("spot") or (F.PLACES.get(f["key"]) or {}).get("area_type") == "town":
        return False
    return not (t.get("boss") or str(t.get("class") or "").upper() in STORY_CLASSES)


def battle_html(f, name, note=None, pick=None):
    t = find_trainer(f, name)
    if t is None:
        raise SystemExit(f"battle not found: {f['key']} {name}")
    return battle_box(f, t, note)


def battle_box(f, t, note=None):
    who = trainer_name(t)
    if t.get("by_starter"):
        teams = "".join(f'<div class="small">If you chose {esc(s)}:</div><div>{team_html(tm)}</div>'
                        for s, tm in t["by_starter"].items())
    else:
        teams = f"<div>{team_html(t['team'])}</div>"
    rw = reward_words(t)
    rw_html = f'<div class="small">Rewards: {esc(rw)}</div>' if rw else ""
    note_html = f'<div class="small">{note}</div>' if note else ""
    style = "on the map" if on_map(f, t) else "battle screen"
    cls = ("Team Magma/Aqua" if t.get("villain") or re.search(r"(Magma|Aqua)", t.get("name") or "")
           else "Boss" if t.get("class") == "ROCKET_LEADER" and CAP["region"] == "HOENN"
           else class_word(t.get("class")))   # (Hoenn's leader is ROCKET_LEADER for the classic screen)
    cls_part = "" if cls and str(who).lower().startswith(cls.lower()) else f"{esc(cls)} · "   # ("Pkmn Trainer Emma · Pkmn Trainer")
    return (f'<div class="battle"><div><div class="who">{esc(who)}</div><div class="small">{cls_part}'
            f'{style}</div>'
            f'{rw_html}</div><div class="teams">{teams}{note_html}</div></div>')


def journal_html(mid):
    m = next((x for x in F.MISSIONS if x.get("id") == mid), None)
    if m is None:
        raise SystemExit(f"journal mission not found: {mid}")
    m = F.deep_fix(m)
    kind = {"MAIN": "Main", "SIDE": "Side"}.get(m.get("type"), (m.get("type") or "").title())
    desc = (m.get("desc") or m.get("description") or "")
    desc = re.sub(r"([Yy]our rival),? \{rival_name\}", lambda q: q.group(1), desc).replace("{rival_name}", "your rival").replace("{player_name}", "you")
    desc = re.sub(r"(^|[.!?]\s+)your rival", lambda q: q.group(1) + "Your rival", desc)   # (a sentence's first word)
    title = (m.get("text") or m.get("title") or "").replace("{rival_name}", "Your rival")
    return (f'<div class="journal"><span class="tag">Journal · {esc(kind)}</span><br><b>{esc(title)}</b>: '
            f'<q>{esc(desc)}</q></div>')


def mart_html():
    from_items = []
    import importlib.util
    spec = importlib.util.spec_from_file_location("itemsmod", os.path.join(F.ROOT, "src", "pokemon", "items.py"))
    src = open(spec.origin, encoding="utf-8").read()
    std = eval(re.search(r"STANDARD_MART = (\[.*?\n\])", src, re.S).group(1))
    spc = eval(re.search(r"SPECIALTY_BALLS = (\[.*?\])\n", src, re.S).group(1))
    rows = []
    for need in sorted({n for n, _ in std + spc}):
        items = [i for n, its in std + spc if n == need for i in its] + (["EVERSTONE"] if need == 2 else [])
        cells = " ".join(f'<span class="item">{icon("i", F.item_sprite(i))}{esc(F.item_name(i))}</span>' for i in items)
        rows.append(f"<tr><td>{need}</td><td class=\"wrapcell\">{cells}</td></tr>")
    return ('<div class="frame"><table><caption>Poké Mart counter</caption><thead><tr><th>Badges</th><th>Added to the shelf</th></tr>'
            f'</thead><tbody>{"".join(rows)}</tbody></table></div>')


def _stock_events(o):
    if isinstance(o, dict):
        ev = o.get("event") if isinstance(o.get("event"), dict) else None
        if ev and ev.get("stock") and not ev.get("battle"):
            yield o, ev["stock"]
        elif isinstance(o.get("stock"), list) and o.get("action") in ("SHOP", "EVENT"):
            yield o, o["stock"]   # (a clerk with his own shelf, walk_town's SHOP with "stock"; Lumiose's drink seller)
        for v in o.values():
            yield from _stock_events(v)
    elif isinstance(o, list):
        for v in o:
            yield from _stock_events(v)


def stock_all(key):
    """Every person's own goods in the place (its tables show them under the items)."""
    seen, out = set(), []
    for o, _st in _stock_events(F.MAPS.get(key) or {}):
        who = (o.get("text") or "").strip()
        if who not in seen:
            seen.add(who)
            out.append(stock_html(key, who))
    return "".join(out)


def stock_html(key, who):
    """A person's own goods (common.py: an event with "stock" opens a Poke Mart of just those - Route 4's vending machine,
    a market stall), priced as the Mart prices them (src/states/systems/mart.py PokeMartState._price)."""
    import types
    if F.ROOT not in sys.path:
        sys.path.insert(0, F.ROOT)
    from src.states.systems.mart import PokeMartState
    from src.pokemon import tms
    found = [(o, ev) for o, ev in _stock_events(F.MAPS.get(key) or {}) if not who or (o.get("text") or "").strip() == who]
    if not found:
        raise SystemExit(f"no stock event {who!r} in {key}")
    o, stock = found[0]
    dummy = types.SimpleNamespace(BASE_PRICES=PokeMartState.BASE_PRICES, WEATHER_ROCKS=getattr(PokeMartState, "WEATHER_ROCKS", {}), game=None)
    rows = []
    tiers = False
    for e in stock:   # (mart.py _stock_items: "ITEM@3" from 3 of the region's badges, "ITEM@post" after its League; "$3000" its own price)
        e, _, cost = str(e).partition("$")
        it, _, need = e.partition("@")
        tiers = tiers or bool(need)
        price = f"${int(cost):,}" if cost else ("—" if tms.is_tm(it) else f"${PokeMartState._price(dummy, it):,}")
        when = "" if not need else ("After the League" if need == "post" else f"{need} badge{'s' if need != '1' else ''}")
        rows.append(f'<tr><td><span class="item">{icon("i", F.item_sprite(it))}{esc(F.item_name(it))}</span></td><td>{price}</td>'
                    + '<td>{}</td></tr>'.format(when or "From the start"))
    if not tiers:
        rows = [r.rsplit("<td>", 1)[0] + "</tr>" for r in rows]
    head = "<th>Item</th><th>Price</th>" + ("<th>On sale</th>" if tiers else "")
    return (f'<div class="frame"><table><caption>{esc(F.fix(o.get("text") or "Shop"))}</caption><thead><tr>{head}</tr>'
            f'</thead><tbody>{"".join(rows)}</tbody></table></div>')


def prizes_html():
    src = open(os.path.join(F.ROOT, "src", "pokemon", "items.py"), encoding="utf-8").read()
    pr = eval(re.search(r"TRAINER_PRIZES = (\[.*?\])\n", src, re.S).group(1))
    rows = "".join(f"<tr><td>{n}+</td><td>" + ", ".join(f"{F.item_name(k)} ×{v}" if v > 1 else F.item_name(k) for k, v in p.items())
                   + "</td></tr>" for n, p in pr)
    return ('<div class="frame"><table><caption>Route trainers\' prize</caption><thead><tr><th>Badges</th><th>You get</th></tr>'
            f'</thead><tbody>{rows}</tbody></table></div>')


def cd_prize_name(prize):
    """A Battle CD's first-clear prize (assets/data/orre_battle_cds.json "prize"): an item key, or "tm:<MOVE>" for the TM that
    teaches it (src/world/battle_cd.py _give_prize, tms.key_for_move)."""
    p = str(prize or "")
    if p.startswith("tm:"):
        tm = next((k for k, d in F.TMS.items() if isinstance(d, dict) and d.get("move") == p[3:]), None)
        return F.item_name(tm) if tm else ""
    return F.item_name(p) if p else ""


def cdprizes_html():
    """Orre's fifty Battle CDs and what each gives the first time you clear it."""
    cds = F.load("orre_battle_cds.json")
    rows = "".join(f'<tr><td>{int(k):02d}</td><td>{esc(str(cd.get("title") or ""))}</td><td>{esc(cd_prize_name(cd.get("prize")) or "—")}</td></tr>'
                   for k, cd in sorted(cds.items(), key=lambda kv: int(kv[0])))
    return ('<div class="frame"><table><caption>Battle CD prizes (first clear)</caption><thead><tr><th>CD</th><th>Title</th>'
            f'<th>Prize</th></tr></thead><tbody>{rows}</tbody></table></div>')


WHEN = {}
FACTS = {}
BOXED = set()   # trainers with a {{battle}} box: left out of the trainer tables
PLACE_ID = {}      # KEY -> the anchor of its first section
used_places = set()


def place_id(key):
    return "place-" + key.lower().replace("_", "-")


def link_places(body):
    """Link place names in the text (first mention in each paragraph) to their section, not to the one you're in."""
    first = {}
    for k in PLACE_ID:   # (one link per name: the Trick House's seven places share theirs)
        if k in FACTS:
            first.setdefault(FACTS[k]["name"], k)
    names = sorted(first.items(), key=lambda nk: -len(nk[0]))
    alias = {"Vermillion City": "Vermilion City"}
    pats = [(re.compile(r"(?<![\w-])" + re.escape(alias.get(n, n)) + r"(?![\w-])"), k) for n, k in names]
    here = [None]

    def para(m):
        inner = m.group(2)
        done = set()
        pieces = re.split(r"(<[^>]+>)", inner)
        depth = 0
        for i, piece in enumerate(pieces):
            if piece.startswith("<"):
                depth += 1 if re.match(r"<a[\s>]", piece) else -1 if piece.startswith("</a") else 0
                continue
            if depth:
                continue
            for pat, k in pats:
                if k in done or k == here[0]:
                    continue
                taken = [(q.start(), q.end()) for q in re.finditer(r"\[\[PL:.*?\]\]", piece)]
                mm = next((q for q in pat.finditer(piece)   # (not inside a longer name already linked: "Trovitopolis Sewers")
                           if not any(a <= q.start() < b for a, b in taken)), None)
                if mm:
                    done.add(k)
                    piece = piece[:mm.start()] + '[[PL:' + k + '|' + mm.group(0) + ']]' + piece[mm.end():]
            pieces[i] = piece
        txt = "".join(pieces)
        txt = re.sub(r"\[\[PL:(\w+)\|(.*?)\]\]", lambda q: f'<a class="x" href="#{PLACE_ID[q.group(1)]}">{q.group(2)}</a>', txt)
        return m.group(1) + txt + m.group(3)

    out = []
    for chunk in re.split(r"(<h2[^>]*>)", body):
        dp = re.search(r'data-place="([^"]+)"', chunk) if chunk.startswith("<h2") else None
        if chunk.startswith("<h2"):
            here[0] = dp.group(1) if dp else None
            out.append(chunk)
            continue
        out.append(re.sub(r"(<(?:p|li|q)(?:\s[^>]*)?>)(.*?)(</(?:p|li|q)>)", para, chunk, flags=re.S))
    return "".join(out)


def fill(text):
    def rep(m):
        kind, arg = m.group(1), m.group(2) or ""
        note = None
        if "|" in arg:
            arg, note = arg.split("|", 1)
        parts = arg.split(":", 1) if arg else []
        key = parts[0] if parts else ""
        sub = parts[1] if len(parts) > 1 else None
        if kind in ("tables", "wild", "items", "trainers", "battle") and key not in FACTS:
            raise SystemExit(f"no facts for {key}")
        f = FACTS.get(key)
        if kind == "tables":
            inner = wild_html(f) + items_html(f, sub) + ("" if sub else stock_all(key))
            return f'<div class="grid">{inner}</div>' if inner else ""
        if kind == "wild":
            inner = wild_html(f)
            return f'<div class="grid">{inner}</div>' if inner else ""
        if kind == "items":
            inner = items_html(f, sub)
            return f'<div class="grid">{inner}</div>' if inner else ""
        if kind == "trainers":
            inner = trainers_html(f, sub)
            return f'<div class="grid">{inner}</div>' if inner else ""
        if kind == "battle":
            return battle_html(f, sub or "", note)
        if kind == "journal":
            return journal_html(arg)
        if kind == "mart":
            return f'<div class="grid">{mart_html()}</div>'
        if kind == "stock":
            return f'<div class="grid">{stock_html(key, sub or "")}</div>'
        if kind == "badges":
            CAP.update(post=(arg == "post"), badges=8 if arg == "post" else int(arg))
            return ""
        if kind == "ladder":   # ({{ladder:FLAG}}: that story step is done - the cap moves to the next one's)
            i = next((i for i, (fl, _a) in enumerate(ladder()) if fl == arg), None)
            if i is None:
                raise SystemExit(f"not on the level ladder: {arg}")
            CAP.update(done=i, post=False)
            return ""
        if kind == "cap":
            return cap_html()
        if kind == "captable":
            return f'<div class="grid">{captable_html()}</div>'
        if kind == "prizes":
            return f'<div class="grid">{prizes_html()}</div>'
        if kind == "cdprizes":
            return f'<div class="grid">{cdprizes_html()}</div>'
        raise SystemExit(f"unknown marker {kind}")

    def soft(m):   # (ENC_SOFT=1: list every marker that can't be filled instead of stopping at the first; never publish that build)
        try:
            return rep(m)
        except SystemExit as e:
            print("SOFT", m.group(0)[:90], "->", e)
            return ""
    return re.sub(r"\{\{(\w+)(?::([^}]*))?\}\}", soft if os.environ.get("ENC_SOFT") else rep, dress_mons(text))


def place_ref(k):
    nm = esc(FACTS[k]["name"])
    return f'<a href="#{PLACE_ID[k]}">{nm}</a>' if k in PLACE_ID else nm


def index_html():
    """Where every Pokemon and item turns up, from the same facts as the tables."""
    mons, items = {}, {}
    for k, f in FACTS.items():
        w = f["wild"]
        for r in w["land"] + w["water"] + w["trees"] + [r for z in w["zones"] for r in z["rows"]]:
            b = F.base_id(r["id"])
            if not 0 < b <= 1025:
                continue
            e = mons.setdefault(b, {"name": F.mon_name(b), "at": {}})
            e["at"].setdefault(k, set()).add(r["how"] + (" (" + r["name"] + ")" if r["name"] != F.mon_name(b) else ""))
        for t in all_trainers(f):
            for m in [m for tm in ((t.get("by_starter") or {}).values() or [t["team"]]) for m in tm] or t["team"]:
                b = F.base_id(m["id"])
                if not 0 < b <= 1025 or str(m["id"]) in F.PLACEHOLDER:
                    continue
                e = mons.setdefault(b, {"name": F.mon_name(b), "at": {}})
                e.setdefault("by", {}).setdefault(k, set()).add(trainer_name(t))
        for (i, where, when, qty) in item_rows(f):
            e = items.setdefault(i["item"], {"name": i["name"], "sprite": i.get("sprite"), "at": {}})
            e["at"].setdefault(k, []).append(where + (f" ({when})" if when else ""))
    rows = []
    for b in sorted(mons):
        e = mons[b]
        at = "; ".join(f"{place_ref(k)} <span class=\"small\">{esc(', '.join(sorted(h)))}</span>" for k, h in e["at"].items())
        by = "; ".join(f"{place_ref(k)} <span class=\"small\">{esc(', '.join(sorted(h)))}</span>" for k, h in (e.get("by") or {}).items())
        rows.append(f'<tr id="mon-{b}"><td>#{b:03d}</td><td><span class="mon">{icon("p", f"{b}.png")}{esc(e["name"])}</span></td>'
                    f'<td class="places">{at or "<span class=small>not in the wild</span>"}</td><td class="places">{by}</td></tr>')
    mon_t = ('<div class="frame idx"><table><caption>Pokémon</caption><thead><tr><th>No.</th><th>Pokémon</th><th>In the wild</th><th>Trainers who use it</th></tr>'
             f'</thead><tbody>{"".join(rows)}</tbody></table></div>')
    rows = []
    for key in sorted(items, key=lambda k: items[k]["name"]):
        e = items[key]
        at = "; ".join(f"{place_ref(k)} <span class=\"small\">{esc(' / '.join(ws))}</span>" for k, ws in e["at"].items())
        rows.append(f'<tr id="item-{key.lower()}"><td><span class="item">{icon("i", e["sprite"])}{esc(e["name"])}</span></td>'
                    f'<td class="places">{at}</td></tr>')
    item_t = ('<div class="frame idx"><table><caption>Items found and given</caption><thead><tr><th>Item</th><th>Where</th></tr>'
              f'</thead><tbody>{"".join(rows)}</tbody></table></div>')
    return ('<h2 id="index-pokemon">Pokémon</h2><p>Every Pokémon you can meet in this region: where it lives in the wild, and which trainers use it.</p>'
            + mon_t + '<h2 id="index-items">Items</h2><p>Every item lying on the ground, hidden, or handed to you.</p>' + item_t)


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", html.unescape(re.sub("<[^>]+>", "", s)).lower()).strip("-")


def toc(body, pid):
    """Contents box from the part's h2/h3 headings (giving each an id)."""
    items, used = [], set()

    def add_id(m):
        tag, attrs, inner = m.group(1), m.group(2) or "", m.group(3)
        mm = re.search(r'id="([^"]+)"', attrs)
        dp = re.search(r'data-place="([^"]+)"', attrs)
        hid = mm.group(1) if mm else PLACE_ID.get(dp.group(1)) if dp and dp.group(1) not in used_places else f"{pid}-{slug(inner)}"
        if dp:
            used_places.add(dp.group(1))
        while hid in used:
            hid += "-2"
        used.add(hid)
        items.append((tag, hid, re.sub("<[^>]+>", "", inner)))
        attrs = re.sub(r'\s*id="[^"]+"', "", attrs)
        return f'<{tag} id="{hid}"{attrs}>{inner}</{tag}>'
    body = re.sub(r"<(h2|h3)([^>]*)>(.*?)</\1>", add_id, body, flags=re.S)
    out, open3 = ["<ol>"], False
    for tag, hid, label in items:
        if tag == "h2":
            if open3:
                out.append("</ol></li>")
                open3 = False
            elif len(out) > 1:
                out.append("</li>")
            out.append(f'<li><a href="#{hid}">{label}</a>')
        else:
            if not open3:
                out.append("<ol>")
                open3 = True
            out.append(f'<li><a href="#{hid}">{label}</a></li>')
    out.append("</ol></li>" if open3 else "</li>" if len(out) > 1 else "")
    out.append("</ol>")
    return body, f'<nav class="toc" aria-label="Contents"><b>Contents</b>{"".join(out)}</nav>'


CSS = open(os.path.join(HERE, "page.css"), encoding="utf-8").read()


def prepare(region, only=None):
    """Facts, "when" lines, place anchors and boxed trainers for a region's parts; returns the part files to build."""
    global FACTS, WHEN
    CAP.update(badges=0, post=False, region=region.upper(), done=-1)   # (each region from scratch: the site builds them in turn)
    PLACE_ID.clear()
    BOXED.clear()
    keys = [k for r in (["KANTO", "SEVII"] if region == "kanto" else [region.upper()]) for k in F.region_keys(r)]
    FACTS = {k: F.place(k) for k in keys}
    WHEN = {}
    for fn in sorted(os.listdir(os.path.join(HERE, region))):
        if re.match(r"when.*\.json$", fn):
            WHEN.update(json.load(open(os.path.join(HERE, region, fn), encoding="utf-8")))
    pdir = os.path.join(HERE, region)
    files = sorted(fn for fn in os.listdir(pdir) if re.match(r"part\d+\.html$", fn))
    if only:
        files = [fn for fn in files if int(re.search(r"\d+", fn).group()) in only or fn == "part01.html"]
    for fn in files:
        for k in re.findall(r'data-place="([^"]+)"', open(os.path.join(pdir, fn), encoding="utf-8").read()):
            PLACE_ID.setdefault(k, place_id(k))
    for fn in os.listdir(pdir):   # (every part, so a box in another part counts too)
        if re.match(r"part\d+\.html$", fn):
            for key, name in re.findall(r"\{\{battle:(\w+):([^}|]+)", open(os.path.join(pdir, fn), encoding="utf-8").read()):
                t = find_trainer(FACTS[key], name) if key in FACTS else None
                if t is not None:
                    BOXED.add(id(t))
    return pdir, files


def build(region, out, only=None):
    pdir, files = prepare(region, only)
    parts = []
    for fn in files:
        n = int(re.search(r"\d+", fn).group())
        text = open(os.path.join(pdir, fn), encoding="utf-8").read()
        title = re.search(r"<!--title:\s*(.*?)-->", text).group(1).strip()
        body, box = toc(link_places(fill(text)), f"p{n}")
        parts.append((n, title, body, box))
    n_idx = (parts[-1][0] + 1) if parts else 1
    body, box = toc(index_html(), f"p{n_idx}")
    parts.append((n_idx, "Index: Pokémon and items", body, box))
    head = open(os.path.join(pdir, "head.html"), encoding="utf-8").read()
    nav = "".join(f'<li><a href="#part-{n}">Part {n}</a>: {esc(t)}</li>' for n, t, _, _ in parts)
    sections = "".join(f'<section class="part" id="part-{n}"><div class="crumb">Part {n}</div><h1 class="ph">{esc(t)}</h1>{box}{body}'
                       f'<p class="back"><a href="#top">Back to the parts list</a></p></section>' for n, t, body, box in parts)
    icons_css = "".join(f".{c}{{background-image:url(data:image/png;base64,{b})}}" for c, b in ICONS.items())
    page = (head.replace("/*CSS*/", CSS + icons_css).replace("<!--PARTS-->", f'<ol class="parts">{nav}</ol>')
            + sections + open(os.path.join(pdir, "foot.html"), encoding="utf-8").read())
    with open(out, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(page)
    print(f"{len(parts)} parts, {len(ICONS)} icons, {len(page) // 1024} KB -> {out}")


if __name__ == "__main__":
    build(sys.argv[1], sys.argv[2], [int(a) for a in sys.argv[3:]] or None)
