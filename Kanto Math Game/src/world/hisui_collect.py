"""Hisui's things to find on the maps (Legends: Arceus; Hisui batch 9, hisui-2, 12-02): Vessa's wisps and the Unown.

The spots: area data "HISUI_COLLECT" (dev/builders/hisui_areas.py, from kanto_handoff/hisui_rom_tools/plcollect.py: the
file's MKRG_ID_001-107 + MKRG_ID_LAST and UNNN_ID_001-028, placed on our maps).

Wisps (PLA's request #22, "Eerie Apparitions in the Night" - script sub_033): Vessa, at night in Jubilife, gives you the Odd Keystone
(hi_odd_keystone); then the wisps show (one person per spot), each touched once ("hi_wisp_<n>"). Vessa gives a prize
every 20 (our pick: a Star Piece each, PLA's own list isn't in the text) and, with all 107, sends you to the Shrouded
Ruins at night; there she adds the last one (hi_wisps_sealed) and Spiritomb comes for you (Lv. 50, our pick).
Unown (PLA's Unown search, Laventon's script sub_029 - no request number): a spot each, 28 forms (UNNN_ID_001-026 = A-Z, 027 = !, 028 = ?); walking up meets that Unown
on the map, once ("hi_unown_<letter>"). Laventon's Unown Notes come with the first one; all 28 met: his prize.

Conditions "world:hisui_collect:<arg>": "wisp:<n>" (that wisp to find now), "wisps:<count>" (at least that many found),
"unown:<letter>" (that Unown still there), "unown_all" (all 28 met).
Events {"world": "hisui_collect", ...}: "wisp": n; "vessa": true (her prizes); "seal": true; "spiritomb": true, "at";
"unown": letter, "at": [x, y].
"""
import random

ALL = 107
FORMS = {"!": "exclamation", "?": "question"}
SPIRITOMB_LV = 50


def data(game):
    return game.loader.area_data.get("HISUI_COLLECT") or {}


def found(story):
    return sum(1 for k, v in story.story_flags.items() if v and k.startswith("hi_wisp_") and k[8:].isdigit())


def unown_met(story):
    return sum(1 for k, v in story.story_flags.items() if v and k.startswith("hi_unown_") and len(k) == 10)


def condition(story, arg):
    f = story.story_flags
    if arg.startswith("wisp:"):
        return bool(f.get("hi_odd_keystone")) and not f.get("hi_wisp_" + arg[5:])
    if arg.startswith("wisps:"):
        return found(story) >= int(arg[6:])
    if arg.startswith("unown:"):
        return not f.get("hi_unown_" + arg[6:])
    if arg == "unown_all":
        return unown_met(story) >= 28
    return False


def _meet(state, sid, level, form=None, at=None):
    from src.pokemon.data import Pokemon
    from src.dungeon.core import Mover
    game = state.game
    raw = game.loader.fetch_specific(int(sid), form=form) if form else game.loader.fetch_specific(int(sid))
    p = Pokemon(raw, game.assets, size_mult=3.125)
    p.level = int(level)
    p.current_hp = p.get_max_hp()
    if not hasattr(state, "_meet_wild"):
        return False
    x, y = at or (0, 0)
    m = Mover("wild", int(x), int(y) + 1, p)
    state.run.floor.movers.append(m)
    if hasattr(state, "_sync_figures"):
        state._sync_figures()
    state._meet_wild(m)
    return True


def event(state, ev, lines, show):
    game = state.game
    story = game.story_manager
    f = story.story_flags
    out = [s.replace("{player_name}", game.player_name) for s in (lines or [])]
    if ev.get("wisp"):
        n = str(ev["wisp"])
        if f.get("hi_wisp_" + n):
            return show(out + ["Nothing is here now."])
        f["hi_wisp_" + n] = True
        c = found(story)
        tail = (["That's all %d! Better tell Vessa." % ALL] if c >= ALL else [])
        return show(out + ["The wisp was drawn into the Odd Keystone! (%d of %d)" % (c, ALL)] + tail)
    if ev.get("vessa"):
        c = found(story)
        paid = int(f.get("hi_vessa_paid") or 0)
        due = c // 20 - paid
        if due > 0:
            story.add_item("STAR_PIECE", due)
            f["hi_vessa_paid"] = paid + due
            out.append("Vessa: %d wisps already! Here - for you. {player_name} received %d Star Piece%s!"
                       % (c, due, "" if due == 1 else "s"))
        if c >= ALL:
            f["hi_wisps_all"] = True
            out.append("Vessa: Every last one! We'll seal it at the Shrouded Ruins, in the Crimson Mirelands - at night,"
                       " like when we met. Don't forget!")
        elif not due:
            out.append("Vessa: %d of %d so far. They're everywhere in Hisui - even in the village!" % (c, ALL))
        return show([s.replace("{player_name}", game.player_name) for s in out])
    if ev.get("seal"):
        if not f.get("hi_wisps_sealed"):
            f["hi_wisps_sealed"] = True
            story.add_item("EXP_CANDY_L", 3)
            out += ["Vessa: A confession... there are 108 wisps. I kept the last one. Close your eyes...",
                    "The Odd Keystone glows - and disappears without a trace...",
                    "Vessa: All that gathering was my last bit of mischief. Thanks for playing along... Don't forget me.",
                    "%s received 3 Exp. Candies!" % game.player_name, "You sense the presence of a strange Pokemon..."]
        return show(out)
    if ev.get("spiritomb"):   # (the strange presence where Vessa stood: Spiritomb, once)
        f["hi_spiritomb_met"] = True
        if not _meet(state, 442, SPIRITOMB_LV, at=ev.get("at")):
            return show(out + ["A Spiritomb!"])
        return
    if ev.get("unown"):
        letter = str(ev["unown"])
        if f.get("hi_unown_" + letter):
            return show(out + ["Nothing is here now."])
        f["hi_unown_" + letter] = True
        first = not f.get("hi_unown_notes")
        f["hi_unown_notes"] = True
        lv = random.Random().randint(25, 35)
        if not _meet(state, 201, lv, form=FORMS.get(letter, letter), at=ev.get("at")):
            return show(out + ["An Unown! (%s)" % letter.upper()] + (["(Unown Notes were added to your Pokedex!)"] if first else []))
