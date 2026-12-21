"""The P*DA (Orre batch 8d; Jordan 11-21: "all four tabs"): in Orre the Journal is Wes's and Michael's P*DA - its own look
and four tabs: JOURNAL (the missions, as everywhere), MAIL (every e-mail so far), SNAG LIST (each Shadow Pokemon: where,
snagged, purified) and SPOT MONITOR (each Poke Spot's tray and visitor: src/world/poke_snacks.py).
The mail is read from story flags (MAIL below: each arrives when its flag is set), so nothing has to post it."""
import pygame

ACCENT = (52, 120, 196)
TABS = [("journal", "JOURNAL"), ("mail", "MAIL"), ("snag", "SNAG LIST"), ("monitor", "MONITOR"), ("memo", "MEMO")]
MEMO_FLAG = "xd_strategy_memo"   # (XD's Strategy Memo, from the Pre Gym - Orre canon gaps G5, 12-13: the tab shows once you have it)


def tabs(game):
    """The P*DA's tabs this save has (the Strategy Memo only once it's given)."""
    have = game.story_manager.story_flags.get(MEMO_FLAG)
    return [(k, label) for k, label in TABS if k != "memo" or have]
# (flag - or a tuple of flags, all set - from, subject, body) in the order they come in the story. G5 (12-13): the games'
# own mails added where our story has the moment (Bulbapedia's walkthroughs; the words are ours)
MAIL = [
    ("orre_kids_grid", "Megg", "You're in the Kids Grid!", "Megg here. Your P*DA number's in our address book now. We'll send anything we hear."),
    ("orre_beluh_tablet", "Mt. Battle", "Mt. Battle is under attack!", "A Cipher Admin is storming Mt. Battle and beating every trainer on the mountain. Anyone who can, please come!"),
    ("orre_got_jail_key", "Duking", "Caught them", "I caught two of Miror B.'s peons sneaking round Pyrite. They're in the cells at the sheriff's. One's got a key on her belt."),
    ("orre_part2", "Professor Krane", "Please come", "It's been five years, and I need your help. Please come to the Pokemon HQ Lab at once."),   # (the time skip, story rework S1)
    ("xd_krane_taken", "Lily", "The Professor...", "Cipher took Professor Krane! Come back to the lab as soon as you can."),
    ("xd_nett_rom", "Nett", "Poke Spots", "Duking found places in the desert where wild Pokemon gather. Try the Rock Poke Spot off the Desert Trail."),
    ("xd_spot_oasis", "Duking", "Snacks", "Leave Poke Snacks on a spot's tray and something will come to eat. Your P*DA's Spot Monitor will tell you."),
    ("xd_pregym_freed", "Justy", "The Pre Gym's open", "Phenac's Pre Gym is open again, all thanks to you. Drop by for a battle whenever you like!"),
    ("xd_pregym_freed", "Secc", "Someone's waiting", "A man who ran away from Cipher is hiding at the Outskirt Stand. He wants to talk to you - and only you."),
    ("xd_hordel", "Secc", "Snagem is back", "Hordel says Team Snagem has crawled back into its old hideout out in the desert. He's marked it on your map."),
    (("visited_SNAGEM_HIDEOUT", "orre_part2"), "Mayor Trest", "Realgam Colosseum", "Realgam Tower's Colosseum is open again! Strong trainers are lining up. Come and test yourself."),
    ("xd_gorigan_beaten", "Professor Krane", "Thank you", "Cipher's lair is broken, thanks to you. Come by the lab - there is something I must show you."),
    ("xd_greevil_beaten", "Eagun", "Meet me", "{player_name}! Meet me outside the HQ Lab. Bring your best team."),
    ("xd_beluh_mail", "Beluh", "Please come", "Please come to Agate Village. Something is wrong with some of our Pokemon."),
    ("xd_bonsly_fled", "Acri", "A novel!", "I've decided: I'm writing a novel, and you're the hero! Tell me everything about your adventures, please!"),   # (G5b: the ringtone that scared Bonsly)
    ("xd_le_analyzer", "Dr. Kaminko", "Chobin!", "My assistant Chobin handed out my old translators in Gateon and Phenac! Use the Cry Analyzer on them."),
    ("xd_le_vc5", "Megg", "My Shroomish!", "My Shroomish has gone completely quiet since someone gave it a translator. Can you help?"),
    ("col_post_nett", "Nett", "A tip", "A kid in Pyrite says Cail battled someone with a Shadow Pokemon. He hides behind a bookcase."),
    ("col_post_nett2", "Nett", "Gurks", "Gurks on the Junk Shop's balcony knows things about Shadow Pokemon. Ask him."),
    ("col_gonzap_post", "Gonzap", "Deep down", "That D-Disk goes in the floating platform in The Under. Tell me what's down there."),
]


def mail(game):
    flags = game.story_manager.story_flags
    from src.states.overworld.common import _fill_names   # (the player by their own name, Jordan 11-24)
    return [(frm, sub, _fill_names(game, body)) for f, frm, sub, body in MAIL
            if all(flags.get(x) for x in (f if isinstance(f, tuple) else (f,)))]


def snag_list(game):
    """[(name, where, trainer, status)] for every Shadow Pokemon in Orre's lists."""
    ad = game.loader.area_data
    flags = game.story_manager.story_flags
    fm = ad.get("FORM_MAP", {})
    out = []
    for key, area in (ad.get("STORY_PROGRESSION") or {}).items():
        if not isinstance(area, dict) or str(area.get("region")).upper() != "ORRE":
            continue
        for e in area.get("shadow_pool") or []:
            base = (fm.get(str(e.get("id"))) or {}).get("id")
            status = ("PURIFIED" if flags.get(f"purified_line_{base}") else "SNAGGED") if flags.get(e.get("flag")) else "-"
            out.append((e.get("name", "?").replace("Shadow ", ""), area.get("route_name", key), e.get("trainer", ""), status))
    return out


def memo(game):
    """The Strategy Memo: every Orre Pokedex species you've seen, its types and what it's weak to."""
    ad = game.loader.area_data
    seen = {int(x) for x in game.data.data.get("seen_pokemon", [])}
    dex = game.story_manager.get_region_start("ORRE").get("dex_list") or []   # (REGION_START.ORRE)
    from src.pokemon.mechanics import TypeAdvantage
    chart = TypeAdvantage(ad.get("TYPE_CHART", {}))
    every = list(ad.get("TYPE_CHART", {}))
    out = []
    for pid in dex:
        if int(pid) not in seen:
            continue
        try:
            d = game.loader.fetch_specific(int(pid))
        except Exception:
            continue
        types = [str(t).upper() for t in (d.get("types") or [])]
        weak = [t for t in every if t != "SHADOW" and chart.get_multiplier(t, types) > 1]
        out.append((str(d.get("name", pid)).upper(), "/".join(types), weak))
    return out


def monitor(game):
    from src.world import poke_snacks
    t = poke_snacks.trays(game.story_manager)
    out = []
    for spot, name in poke_snacks.SPOTS.items():
        v = t[spot]["visitor"]
        state = "Quiet." if not v else f"{poke_snacks.beeps(v)} Something's eating!"
        out.append((name.replace("the ", "").title(), t[spot]["tray"], state))
    return out


def rows(game, tab):
    if tab == "mail":
        return [(f"{frm}: {sub}", body) for frm, sub, body in reversed(mail(game))] or [("No mail yet.", "")]
    if tab == "snag":
        lst = snag_list(game)
        done = sum(1 for r in lst if r[3] != "-")
        return [(f"Snagged {done} of {len(lst)}", "")] + [(f"{n}  -  {s if s != '-' else 'not snagged yet'}", f"{w}: {t}") for n, w, t, s in lst]
    if tab == "memo":
        m = memo(game)
        return [(f"Strategy Memo: {len(m)} seen", "")] + [(f"{n}  -  {t}", "Weak to: " + (", ".join(w) or "nothing")) for n, t, w in m]
    if tab == "monitor":
        return [(f"{n}: {k} snack{'s' if k != 1 else ''} on the tray", st) for n, k, st in monitor(game)]
    return []


def draw(state, screen, rect, scroll):
    """A tab's rows in rect (a title, and up to two lines under it), from scroll."""
    from src.ui import rpg
    from src.ui.dialogue import wrap_text
    f = state.game.assets.fonts
    rpg.gilded_frame(screen, rect, ACCENT)
    rs = rows(state.game, state.tab)
    y, shown = rect.y + 18, 0
    foot = rect.bottom - (68 if len(rs) > 9 or scroll else 16)   # (a long list: UP and DOWN under it)
    for title, body in rs[scroll:]:
        lines = wrap_text(body, f["caption"], rect.w - 100)[:2] if body else []
        h = 38 + 23 * len(lines) + (4 if lines else 0)
        if y + h > foot:
            break
        r = pygame.Rect(rect.x + 18, y, rect.w - 36, h)
        done = "PURIFIED" in title or "SNAGGED" in title
        rpg.inset(screen, r, fill=rpg.LEATHER_DARK, line=rpg.GOLD_DARK)
        rpg.corner_gem(screen, r.x + 22, r.y + 19, rpg.GOLD if done else ACCENT, 6)
        rpg.ink_text(screen, title, f["label"], r.x + 42, r.y + 19)
        for k, line in enumerate(lines):
            rpg.ink_text(screen, line, f["caption"], r.x + 42, r.y + 46 + k * 23, color=rpg.INK_DIM)
        y = r.bottom + 8
        shown += 1
    return len(rs), shown
