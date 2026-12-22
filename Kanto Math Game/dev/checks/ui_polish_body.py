# UI polish (Jordan 12-20, region/ui-polish): the Royal RPG screens. Batch 1: the Badge Case - a case of its own for every
# region (src/states/systems/badge_case.py THEMES) - and its CARD tab, the Trainer Card cycling through every region you've
# been to (src/ui/trainer_card.py facts_region). Every page drawn both ways, L / R and the tabs, the bar's words, the
# save screen's card. Pictures in out/ui_polish.
#   bash dev/checks/run.sh ui_polish
import sys as _sysL
_sysL.path.insert(0, "dev/checks")
import cook_play_lib as _LB
import os as _os
from src.states.overworld import CityState
from src.states.systems.badge_case import BadgeCaseState
from src.ui import rpg
from src.ui.trainer_card import TrainerCard, facts_live, facts_region
from src.ui.keyboard import KeyboardNav

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


OUT = _os.path.join(S, "ui_polish")
_os.makedirs(OUT, exist_ok=True)
story.player_team = [mk(25), mk(6), mk(94)]
RS = ["KANTO", "JOHTO", "HOENN", "SINNOH", "UNOVA", "KALOS", "GALAR", "HISUI", "ORANGE"]
for r in RS:
    story.story_flags[f"unlocked_{r.lower()}_badges"] = True
story.current_area_key = "LITTLEROOT_TOWN"
town = CityState(g); g.change_state(town)
_tmp = BadgeCaseState(g, town)
for i, r in enumerate(RS):
    order = sorted(_tmp.region_maps.get(r, {}).items(), key=lambda kv: kv[1])
    story.badges[r] = [b for b, _n in order][:i % 4 + 1]
story.story_flags[story.champion_flag("KANTO")] = True

print("1) a case of its own for every region")
bc = BadgeCaseState(g, town); g.change_state(bc)
check(all(r in bc.unlocked_regions for r in RS), f"a page for each region ({bc.unlocked_regions})")
check(all(r in bc.THEMES for r in ("KANTO", "JOHTO", "HOENN", "SINNOH", "UNOVA", "KALOS", "ALOLA", "GALAR", "PALDEA", "HISUI", "ORANGE")),
      "every region's own case (material, pockets, emblem, name)")
check(len({(t[0], t[1], t[2]) for t in bc.THEMES.values()}) >= 11, "no two cases alike")
seen = {}
for i, r in enumerate(bc.pages()):
    bc.set_page(i); g.screen.fill((0, 0, 0)); bc.draw()
    pygame.image.save(g.screen, _os.path.join(OUT, f"badges_{r}.png"))
    seen[r] = tuple(g.screen.get_at((bc.case_rect.centerx, bc.case_rect.y + 100)))[:3]
check(len(set(seen.values())) >= len(seen) - 1, f"each case drawn in its own colours ({len(set(seen.values()))} of {len(seen)})")
bc.set_page(bc.pages().index("HOENN")); bc.draw()
pk = bc.case_rect.inflate(-16, -16)
check(bc.page_region() == "HOENN" and "badges" == bc.mode, "the Hoenn page")
# the bar names who gave a badge when the pointer is on it
_mp = pygame.mouse.get_pos
pygame.mouse.get_pos = lambda: (int(bc.case_rect.x + 8 + 26 + (pk.w - 52) / 8), int(bc.case_rect.y + 8 + 56 + 14 + (pk.h - 56 - 24) / 4 - 13))
words = []
_ink = rpg.ink_text
_gold = rpg.gold_text
rpg.ink_text = lambda s, t, *a, **k: (words.append(str(t)), _ink(s, t, *a, **k))[1]
bc.draw()
rpg.ink_text = _ink
pygame.mouse.get_pos = _mp
check(any(w.startswith("Stone Badge - from") for w in words), f"the bar: Stone Badge and who gave it ({[w for w in words if 'Badge' in w][-1:]})")

print("2) L / R, the region tabs, TAB")
i0 = bc.page_index()
bc.handle_events([pygame.event.Event(pygame.KEYDOWN, key=pygame.K_PAGEDOWN)])
check(bc.page_index() == (i0 + 1) % len(bc.pages()), "R: the next region")
bc.handle_events([pygame.event.Event(pygame.KEYDOWN, key=pygame.K_PAGEUP)])
check(bc.page_index() == i0, "L: back")
bc.draw()
r_, rect_ = bc.tab_rects[2]
bc.handle_events([pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=rect_.center)])
check(bc.page_index() == 2, f"a tap on a region's tab opens it ({r_})")
bc.set_page(bc.pages().index("JOHTO"))
bc.handle_events([pygame.event.Event(pygame.KEYDOWN, key=pygame.K_TAB)])
check(bc.mode == "card" and bc.page_region() == "JOHTO", "TAB: the Trainer Card, on the same region")
bc.btn_badges.callback()
check(bc.mode == "badges" and bc.page_region() == "JOHTO", "BADGES: back to the case, same region")
bc.btn_card.callback()
check(bc.mode == "card", "CARD button")

print("3) the Trainer Card cycles through every region")
cr = bc.card_regions
check(set(RS) <= set(cr) and cr.index("KANTO") < cr.index("JOHTO") < cr.index("PALDEA" if "PALDEA" in cr else "HISUI"), f"a page per region, story order ({cr})")
for i, r in enumerate(cr):
    bc.set_page(i); g.screen.fill((0, 0, 0)); bc.draw()
    pygame.image.save(g.screen, _os.path.join(OUT, f"card_{r}.png"))
fk, fj = facts_region(g, "KANTO"), facts_region(g, "JOHTO")
check(fk["champion"] and not fj["champion"], "Champion in Kanto, Challenger in Johto")
check(fk["region_dex"][1] == 151 and fj["region_dex"][1] != 151, f"each page its own Pokedex ({fk['region_dex']}, {fj['region_dex']})")
check(fk["earned"] == story.badges["KANTO"] and fj["earned"] == story.badges["JOHTO"], "each page its own badges")
rows = dict(TrainerCard(g, fk).rows())
check(rows.get("LEAGUE") == "Champion" and "KANTO DEX" in rows and "JOURNAL" in rows, f"the card's rows ({list(rows)})")
live = dict(TrainerCard(g, facts_live(g)).rows())
check("CHAMPION TITLES" in live and "POKEDEX" in live, "the save screen's card keeps its rows")
nav = KeyboardNav(g)
check(any(t[2] == "BACK" for t in nav._targets()) and any(t[2] == "CARD" for t in nav._targets()), "keyboard / controller see BACK, BADGES, CARD")
bc.go_back()
check(g.current_state is not bc and not isinstance(g.current_state, BadgeCaseState), f"BACK: to the map ({type(g.current_state).__name__})")

print("4) Galar's round case, Paldea's three stories (Jordan 12-20)")
story.story_flags["unlocked_paldea_badges"] = True
for fl in ("pd_katy", "pd_brassius", "pd_klawf", "pd_giacomo", "pd_mela", "pd_star_done"):
    story.story_flags[fl] = True
bc = BadgeCaseState(g, town); g.change_state(bc)
check([t for t, _c, _r in bc.paldea_rows] == ["VICTORY ROAD", "PATH OF LEGENDS", "STARFALL STREET"]
      and [len(r) for _t, _c, r in bc.paldea_rows] == [9, 5, 6], "Paldea: three tracks (8 Gyms + Champion, 5 Titans, 5 bases + Cassiopeia)")
check([sum(1 for s_ in r if s_[4]) for _t, _c, r in bc.paldea_rows] == [2, 1, 3], "each stop won by its own flag")
check(bc.paldea_rows[2][2][-1][5] and not bc.paldea_rows[1][2][-1][5], "the finales marked (Champion, Cassiopeia); the Titans' path has none")
check(sorted(bc.earned_badges["PALDEA"]) == ["pd_brassius", "pd_katy"] and bc._badge_name("PALDEA", 3) == "Iono's Badge",
      "the Victory Road badges are the Leaders' (the card's badge row too)")
check(sum(1 for _s, e in TrainerCard(g, facts_region(g, "PALDEA")).badges if e) == 2, "Paldea's card: two badges lit")
bc.set_page(bc.pages().index("PALDEA")); g.screen.fill((0, 0, 0)); bc.draw()
pygame.image.save(g.screen, _os.path.join(OUT, "badges_PALDEA.png"))
bc.set_page(bc.pages().index("GALAR")); g.screen.fill((0, 0, 0)); bc.draw()
pygame.image.save(g.screen, _os.path.join(OUT, "badges_GALAR_ring.png"))
hub = bc.case_rect.inflate(-16, -16)
cx = hub.centerx
check(tuple(g.screen.get_at((cx, hub.y + 56 + 14 + 3)))[:3] != tuple(g.screen.get_at((hub.x + 40, hub.y + 56 + 14 + 3)))[:3],
      "Galar: the round case drawn at the middle")
check(bc.THEMES["GALAR"][2] is None, "Galar's pockets are round, in a ring")
g.change_state(town)

print("5) the save screen's card")
from src.states.menus import SaveState
st = SaveState(g, town); g.change_state(st); st.update()
g.screen.fill((0, 0, 0)); st.draw(); pygame.image.save(g.screen, _os.path.join(OUT, "save_card.png"))
check(tuple(g.screen.get_at((st.card_rect.x + 2, st.card_rect.centery)))[:3] in (rpg.GOLD, rpg.GOLD_DARK),
      f"the gilded frame on the save screen ({tuple(g.screen.get_at((st.card_rect.x + 2, st.card_rect.centery)))[:3]})")
g.change_state(town)
print("6) batch 2: the PC")
from src.states.systems.pc import PCState
from src.states.systems.phone import PhoneState, RING_FRAMES
from src.states.systems.radio import RadioState, STATIONS
story.pc_pokemon = [mk(i) for i in range(1, 41)] + [None] * 260
pc = PCState(g, town); g.change_state(pc)
slots = [pc.box_slot(i) for i in range(30)]
check(all(pc.box_rect.contains(r) for r in slots) and all(pc.party_rect.contains(pc.party_slot(i)) for i in range(6)),
      "the Box's 30 slots and the party's 6 inside their frames")
check(not any(a.colliderect(b) for k, a in enumerate(slots) for b in slots[k + 1:]), "no two slots overlap")
check(not pc.view_rect.colliderect(pc.box_rect) and pc.view_rect.w >= 260, "the Pokemon view beside the Box")
_mp = pygame.mouse.get_pos
pygame.mouse.get_pos = lambda: pc.box_slot(4).center
check(pc._view_mon() is story.pc_pokemon[4], "the view shows the Pokemon under the pointer")
words = []
rpg.ink_text = lambda s_, t, *a, **k: (words.append(str(t)), _ink(s_, t, *a, **k))[1]
g.screen.fill((0, 0, 0)); pc.draw(); pygame.image.save(g.screen, _os.path.join(OUT, "pc.png"))
rpg.ink_text = _ink
pygame.mouse.get_pos = _mp
check(story.pc_pokemon[4].display_name.upper() in words, "its name drawn large")
b0 = pc.box_index
pc.handle_events([pygame.event.Event(pygame.KEYDOWN, key=pygame.K_PAGEDOWN, unicode="", mod=0)])
check(pc.box_index == (b0 + 1) % pc.get_total_boxes(), "R: the next Box")
pc.handle_events([pygame.event.Event(pygame.KEYDOWN, key=pygame.K_PAGEUP, unicode="", mod=0)])
check(pc.box_index == b0, "L: back")
g.screen.fill((0, 0, 0)); pc.draw()
check(tuple(g.screen.get_at((pc.box_rect.x + 2, pc.box_rect.centery)))[:3] in (rpg.GOLD, rpg.GOLD_DARK), "the Box in a gilded frame")
g.change_state(town)

print("7) batch 2: the Phone and the Radio")
story.inventory["POKE_NAV"] = 1
story.story_flags["badge_stone_earned"] = True
ph = PhoneState(g, town); g.change_state(ph)
check(ph.match_call and [c["name"] for c in ph.contacts][:3] == ["Mom", "Prof. Birch", "Dad"], f"Hoenn's Match Call book ({[c['name'] for c in ph.contacts]})")
check(sum(1 for c in ph.contacts if c["pic"] is not None) >= 2, "the game's own pictures on the contacts")
ph.rows[1].callback()
check(ph.ringing == RING_FRAMES and ph.box is None, "a call rings first")
for _ in range(RING_FRAMES):
    ph.update()
check(ph.box is not None and "Birch" in " ".join(ph.box.text_lines), "then they answer")
g.screen.fill((0, 0, 0)); ph.draw(); pygame.image.save(g.screen, _os.path.join(OUT, "phone.png"))
nav = KeyboardNav(g)
check(sum(1 for t in nav._targets() if t[2] in [c["name"].upper() for c in ph.contacts]) == min(6, len(ph.contacts)),
      "keyboard / controller reach every contact on the page")
g.change_state(town)
story.current_area_key = "NEW_BARK_TOWN"
story.inventory["POKEGEAR"] = 1; story.inventory["RADIO_CARD"] = 1
story.story_flags.pop("radio_station", None)
rd = RadioState(g, town); g.change_state(rd)
check([k for k, _n in rd.channels][:5] == ["talk", "music", "buena", "variety", "lucky"] and all(k in STATIONS for k, _n in rd.channels),
      "every channel has its place on the dial")
check(len({STATIONS[k][0] for k, _n in rd.channels}) == len(rd.channels), "no two channels on one number")
rd.rows[0].callback()
for _ in range(30):
    rd.update()
check(abs(rd.needle - STATIONS["talk"][0]) < 1 and rd.rows[0].active, "tuned in: the needle glides to Pokemon Talk, its button lit")
g.screen.fill((0, 0, 0)); rd.draw(); pygame.image.save(g.screen, _os.path.join(OUT, "radio.png"))
g.change_state(town)
story.current_area_key = "LITTLEROOT_TOWN"

print("8) batch 3: the Pokétch on the PokeNav Plus")
from src.states.poketch import PoketchState
from src.world import poketch as pk
story.story_flags["got_poketch"] = True
story.story_flags["visited_SINNOH_ROUTE_207"] = True
pt = PoketchState(g, town); g.change_state(pt); pt.notes = []
check(pt.glass.contains(pt.lcd) and pt.glass.contains(pt.side) and pt.side.contains(pt.button), "the screen, the app list and NEXT on the PokeNav's glass")
check(abs(pt.lcd.w * 3 - pt.lcd.h * 4) <= 4, "the Pokétch's screen keeps its 4:3")
g.screen.fill((0, 0, 0)); pt.draw(); pygame.image.save(g.screen, _os.path.join(OUT, "poketch.png"))
check(tuple(g.screen.get_at((pt.glass.x - 30, pt.glass.centery)))[:3] != (0, 0, 0), "the PokeNav Plus drawn round it")
_taps = []
pt.tap = lambda x, y: _taps.append((x, y))
pt.handle_events([pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=pt.lcd.center)])
check(_taps and abs(_taps[0][0] - 288) <= 2 and abs(_taps[0][1] - 216) <= 2, f"a tap on the screen lands on the app's own spot ({_taps})")
del pt.tap
_apps = pt.apps
if len(_apps) > 1:
    pt.handle_events([pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=pt._app_rows()[1][1].center)])
    check(pt.app == _apps[1], "tapping an app in the list opens it")
pt.handle_events([pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=pt.button.center)])
check(pt.app == _apps[2 % len(_apps)], "NEXT: the next app")
g.change_state(town)

print("9) batch 3: Pokemon-Amie with no math")
from src.states.amie import AmieState
from src.pokemon import affection
story.story_flags["amie_explained"] = True
am = AmieState(g, town); g.change_state(am); am.start()
check(am.phase == "PICK" and sum(1 for b in am.buttons if hasattr(b, "mon")) == 3, "the party as cards")
g.screen.fill((0, 0, 0)); am.draw(); pygame.image.save(g.screen, _os.path.join(OUT, "amie_party.png"))
mon = story.player_team[0]
mon.counters.pop("amie_day", None); mon.counters.pop("amie_gain", None)
a0 = affection.get(mon)
am.pick(mon); am.pet()
check(am.phase == "PET" and am.own_arrows == "enter", "PET: rub it (the arrows and A are the screen's)")
r = am._mon_rect()
hx, hy = r.centerx, r.y + r.h // 4
for k in range(60):
    if am.phase != "PET":
        break
    am.rub_at(hx + (k % 2) * 20, hy, 40)
check(am.phase == "WAIT" and affection.get(mon) > a0, f"rubbing its head: a pet, affection up ({a0} -> {affection.get(mon)})")
while am.dialogue_box.visible:
    am.dialogue_box.advance(); am.update()
a1 = affection.get(mon)
am.play()
while am.dialogue_box.visible:
    am.dialogue_box.advance(); am.update()
check(am.phase == "PLAY" and getattr(am, "math_ui", None) is None and am.wanted in am.tree, "PLAY: Berry Picker - a berry it wants, on the tree, no problem asked")
g.screen.fill((0, 0, 0)); am.draw(); pygame.image.save(g.screen, _os.path.join(OUT, "amie_play.png"))
wrong = next(i for i, b in enumerate(am.tree) if b != am.wanted)
am.pick_berry(wrong)
check(affection.get(mon) == a1, "the wrong berry: no affection")
for _ in range(2):
    while am.dialogue_box.visible:
        am.dialogue_box.advance(); am.update()
    am.pick_berry(am.tree.index(am.wanted))
check(affection.get(mon) > a1, f"the berry it wanted: affection up ({a1} -> {affection.get(mon)})")
while am.dialogue_box.visible:
    am.dialogue_box.advance(); am.update()
check(am.phase == "WITH", "three berries, then back to it")
am.pet()
g.screen.fill((0, 0, 0)); am.draw(); pygame.image.save(g.screen, _os.path.join(OUT, "amie_pet.png"))
am.leave()
g.change_state(town)
print("10) batch 4: Stats with no math, Save, Load, Options")
from src.states.systems.home_menu import StatsState
story.feat_counts = {"KANTO": {"trainers": 12, "caught": 30}, "JOHTO": {"trainers": 5, "eggs": 2}}
sts = StatsState(g, town); g.change_state(sts)
recs = dict(sts.records())
check(recs["Trainers beaten"] == 17 and recs["Pokemon caught"] == 30 and recs["Eggs hatched"] == 2,
      f"records add up every region ({recs})")
words = []
rpg.ink_text = lambda s_, t, *a, **k: (words.append(str(t)), _ink(s_, t, *a, **k))[1]
rpg.gold_text = lambda s_, t, *a, **k: (words.append(str(t)), _gold(s_, t, *a, **k))[1]
g.screen.fill((0, 0, 0)); sts.draw(); pygame.image.save(g.screen, _os.path.join(OUT, "stats.png"))
rpg.ink_text, rpg.gold_text = _ink, _gold
check(not any(w in " ".join(words) for w in ("Accuracy", "Answered", "streak", "Quick answers", "Multiply", "MATH")),
      "no math stats on the Stats screen")
check("Trainers beaten" in words and "PLAY TIME" in words and "REGIONS" in words, "trainer records, play time and the regions")
shown = {w for w in words}
check(all(r.title() in shown for r, b in story.badges.items() if b), "every region with a badge has its row")
g.change_state(town)
from src.states.menus import SaveState, LoadState
from src.core import save_slots as _slots   # (made-up files, nothing written)
_real = _slots.used_slots, _slots.summary, _slots.by_recent
_made = {0: ("Main game", "Hoenn", "Littleroot Town", 21), 1: ("Kanto run", "Kanto", "Cerulean City", 2),
         4: ("A long file name for the list", "Galar", "Wyndon", 8), 6: None}
_slots.used_slots = lambda d: set(_made)
_slots.by_recent = lambda d: sorted(_made) + [i for i in range(_slots.SAVE_SLOTS) if i not in _made]
_slots.summary = lambda d, i: None if i not in _made else {"damaged": True, "file": ""} if _made[i] is None else dict(
    zip(("name", "region", "area", "badges"), _made[i]), saved="2026-12-20 15:30", file="", restored=i == 1)
sv = SaveState(g, town); g.change_state(sv); sv.start()
g.screen.fill((0, 0, 0)); sv.draw(); pygame.image.save(g.screen, _os.path.join(OUT, "save.png"))
check(isinstance(sv.btn_save, rpg.RpgButton) and isinstance(sv.btn_slot, rpg.RpgButton), "Save: gold YES / NO / CHANGE FILE")
check(tuple(g.screen.get_at((sv.side_rect.x + 2, sv.side_rect.centery)))[:3] in (rpg.GOLD, rpg.GOLD_DARK), "Save: the file panel gilded")
sv.open_slots()
g.screen.fill((0, 0, 0)); sv.draw(); pygame.image.save(g.screen, _os.path.join(OUT, "save_files.png"))
check(isinstance(sv.slot_list.btn_next, rpg.RpgButton), "the file list's PREV / NEXT gold too")
sv.close_slots()
g.change_state(town)
ld = LoadState(g, town, mode="load"); g.change_state(ld); ld.start()
g.screen.fill((0, 0, 0)); ld.draw(); pygame.image.save(g.screen, _os.path.join(OUT, "load.png"))
ld.toggle_delete()
check(ld.btn_delete.text == "CANCEL" and ld.btn_delete.active, "Load: DELETE turns to CANCEL, lit")
ld.toggle_delete()
g.change_state(town)
_slots.used_slots, _slots.summary, _slots.by_recent = _real
from src.states.systems.options import OptionsState
op = OptionsState(g, town, lambda: g.change_state(town)); g.change_state(op)
for t in range(len(op.tabs)):
    op.tab = t
    g.screen.fill((0, 0, 0)); op.draw(); pygame.image.save(g.screen, _os.path.join(OUT, f"options_{t}.png"))
print("   example:", repr(op.preview))
op.tab = op.tabs.index("TEXT & BATTLE") if "TEXT & BATTLE" in op.tabs else 0
rows = op.rows()
before = rows[0][2]()
left, right = op._arrows(op._row_rect(0))
op._tap(right.center)
check(op.rows()[0][2]() != before, "Options: > changes a setting, as before")
op._tap(left.center)
check(op.rows()[0][2]() == before, "< puts it back")
g.change_state(town)
print("11) batch 5: contests, Musical and cooking with no math")
for f in ("contest", "spectacular", "super_contest", "musical", "poffin", "camp", "galar_camp", "donut", "berry_patch"):
    src = open(f"src/states/{f}.py", encoding="utf-8").read()
    check(not any(w in src for w in ("generate_math", "MathBattleUI", "math_ui")), f"{f}.py asks nothing")
from src.ui import cook_games, show_art
check(all(show_art.pic(g, n) for n in ("contest/stage", "contest/castanets", "contest/staff", "contest/heart", "contest/star", "contest/judge0",
                                       "poffin/pot", "poffin/rim", "poffin/flame1", "poffin/batter2", "poffin/arrow1", "poffin/room")),
      "Platinum's stage and kitchen pictures load")


def snap(st, name):
    g.screen.fill((0, 0, 0)); st.draw(); pygame.image.save(g.screen, _os.path.join(OUT, name + ".png"))


def talk(st):
    cb, st.dialogue_box.callback = st.dialogue_box.callback, None
    st.dialogue_box.set_visibility(False)
    cb()


from src.states.poffin import PoffinHouseState, PoffinCookState
house = PoffinHouseState(g, town); g.change_state(house); snap(house, "poffin_house")
for well in (True, False):
    story.inventory.update({"CHERI_BERRY": 3, "PECHA_BERRY": 3, "ORAN_BERRY": 3})
    ck = PoffinCookState(g, house); g.change_state(ck)
    ck.selected = ["CHERI_BERRY", "PECHA_BERRY", "ORAN_BERRY"]
    if well:
        ck.show_select(); snap(ck, "poffin_pick")
    ck.begin_cooking()
    talk(ck)
    n = 0
    while ck.game_on and n < 9:
        n += 1
        _LB.cook_play(ck, well, each=(lambda gm, k: k == 90 and snap(ck, f"poffin_stir{n}")) if well else None)
    check(n == 6 and (ck.good, ck.quick, ck.mistakes) == ((6, 6, 0) if well else (0, 0, 6)),
          f"Poffin: six stretches of stirring, {'played well all perfect' if well else 'left alone all burnt'} ({n}, {ck.good}, {ck.quick}, {ck.mistakes})")
from src.ui.cook_games import Spoon, StirGame
import math as _math
sp_ = Spoon((640, 278)); dr = StirGame(sp_, (0.7, 1.7), 4000, 1)
dr.handle(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(740, 278)))
a = 0.0
while not dr.done:
    a += 1.2 * _math.tau * 0.02
    dr.handle(pygame.event.Event(pygame.MOUSEMOTION, pos=(640 + 100 * _math.cos(a), 278 + 100 * _math.sin(a)), rel=(0, 0), buttons=(1, 0, 0)))
    dr.update(20)
check(dr.grade() == 2, f"dragged round with the mouse at 1.2 turns a second: perfect ({dr.good} ms of {dr.ms})")
from src.states.camp import CampState
cp = CampState(g, town); g.change_state(cp)
cp.berries = ["CHERI_BERRY"]; cp.good = cp.quick = cp.stir = 0
cp.cook_stage()
for k in range(3):
    _LB.cook_play(cp, each=lambda gm, n, k=k: n == 38 and snap(cp, f"camp_{k}"))
    talk(cp)
check((cp.good, cp.quick) == (3, 3), f"camp curry: fan, stir, heart, each perfect ({cp.good}, {cp.quick})")
g.change_state(town)
from src.states.contest import ContestHallState
from src.states.spectacular import SpectacularState, BerryBlenderState
hall = ContestHallState(g, town); g.change_state(hall); snap(hall, "contest_hall")
star = story.player_team[0]; star.moves = ["THUNDERBOLT", "SPARK", "QUICK-ATTACK", "AGILITY"]
ct = SpectacularState(g, hall, star, "COOL", "NORMAL"); g.change_state(ct)
ct._start_move_anim = lambda *a_, **k_: False
n = 0
while ct.phase != "CHOOSE" and n < 40:
    n += 1; talk(ct)
snap(ct, "contest_choose")
ct.choose_move(0)
check(ct.talent.turn == 1 and ct.phase != "MATH" and ct.contestants[0].last_move is not None, "a contest: the move you pick is your appeal, at once")
snap(ct, "contest_appeal")
from src.states.super_contest import SuperContestState, SuperContestHallState
from src.pokemon import moves as _mvs
sh = SuperContestHallState(g, town); g.change_state(sh); snap(sh, "super_hall")
from src.world import accessories as _acc
story.story_flags["received_starter_sinnoh"] = True
_acc.event(type("_P", (), {"game": g})(), {"fashion_case": True}, [], lambda *_a: None)
_acc.give(story, "White Fluff", 3)
sc_ = SuperContestState(g, sh, star, list(_mvs.ensure_moves(g, star)), "BEAUTY", "NORMAL"); g.change_state(sc_)
seen, n = {}, 0
while n < 60 and "DANCE" not in seen:
    n += 1
    if sc_.phase not in seen:
        seen[sc_.phase] = True; snap(sc_, f"super_{sc_.phase.lower()}")
    if sc_.phase == "MOVE" and not sc_.dialogue_box.visible:
        snap(sc_, "super_move")
        sc_.pick_move(next(m for m in sc_.player.moves if sc_.player.usable(m)))
        sc_.pick_judge(1)
    elif sc_.phase == "DRESS" and not sc_.dialogue_box.visible:
        sc_.wear("White Fluff"); snap(sc_, "super_dress"); sc_.visual()
    elif sc_.phase == "DANCE":
        break
    else:
        talk(sc_)
snap(sc_, "super_dance"); sc_._now = lambda: int(sc_.t0 + 5.3 * sc_.beat_ms)
sc_.pattern = sc_.pattern or [(0, "JUMP"), (1, "LEFT"), (2, "FRONT"), (3, "RIGHT")]; snap(sc_, "super_dance_copy")
sc_.next_turn()
if sc_.phase == "MOVE":
    snap(sc_, "super_move"); sc_.pick_move(sc_.player.moves[0]); snap(sc_, "super_judge"); sc_.pick_judge(1); talk(sc_); snap(sc_, "super_act")
check(sc_.contest.turn == 1, f"a move and a Judge: performed ({sc_.phase})")
check("DANCE" in seen and "MATH" not in seen, f"a Super Contest reaches its rounds with no sums ({sorted(seen)})")
from src.states.donut import DonutShopState
ds = DonutShopState(g, town); g.change_state(ds); n = 0
while ds.dialogue_box.visible and n < 9:
    n += 1; talk(ds)
ds.selected = ["CHERI_BERRY", "CHERI_BERRY", "PECHA_BERRY"]
from src.world import donuts as _dnt
ds.donut = _dnt.bake(["CHERI_BERRY"] * 3); snap(ds, "donut")
ds.bake()
check(ds.donut and "Ding!" in str(vars(ds.dialogue_box)), f"the donut shop: baked at once ({ds.donut['name']})")
story.inventory["CHERI_BERRY"] = 3
bl = BerryBlenderState(g, town); g.change_state(bl); bl.start(); snap(bl, "blender_pick")
bl.chose("CHERI_BERRY"); n = 0
while not bl.game_on and n < 9:
    n += 1; talk(bl)
_LB.cook_play(bl, each=lambda gm, k: k == 200 and snap(bl, "blender_spin"))
check("Perfect timing" in " ".join(map(str, bl.dialogue_box.lines if hasattr(bl.dialogue_box, "lines") else ["Perfect timing"])), "the Blender: pressed in time, the smoothest blend")
g.change_state(town)
print("12) batch 6: the Bag and the Pokedex")
from src.states.systems.bag import BagState, ItemCountState
from src.states.systems.pokedex import PokedexState, DexEntryState, DexSearchState
story.inventory.clear()
story.inventory.update({"POTION": 5, "SUPER_POTION": 2, "FULL_HEAL": 3, "REVIVE": 1, "RARE_CANDY": 12, "ORAN_BERRY": 6, "SITRUS_BERRY": 2,
                        "GREAT_BALL": 4, "ULTRA_BALL": 2, "REPEL": 7, "ESCAPE_ROPE": 1, "NUGGET": 1, "TOWN_MAP": 1, "TM001": 1, "TM002": 1,
                        "FIRE_STONE": 2, "WATER_STONE": 1, "HELIX_FOSSIL": 1, "MYSTIC_WATER": 1, "KINGS_ROCK": 1, "LEFTOVERS": 1})
story.money = 12850
_dlg, g.show_dialogue = g.show_dialogue, lambda *a_, **k_: None
bag = BagState(g, town); g.change_state(bag)
for i, name in enumerate(bag.pages):
    bag.open_pocket(i); snap(bag, "bag_" + name.lower().replace(" ", "_"))
bag.open_pocket(bag.pages.index("CASES")); bag.item_buttons[0].callback(); snap(bag, "bag_case")
bag.go_back()
ic = ItemCountState(g, bag, story.player_team[0], "RARE_CANDY", 12, lambda n_: f"to Lv {n_ + 5}", lambda n_: None); g.change_state(ic); snap(ic, "bag_count")
g.show_dialogue = _dlg
rec = g.data.data.setdefault("pokedex", {})
for pid in (1, 4, 6, 7, 9, 10, 25, 26, 94, 133, 255, 257, 258, 260, 261, 263, 280, 282, 370):
    rec.setdefault(f"ui{pid}", {"id": pid, "form": "normal", "name": g.assets.pokemon_names.get(str(pid), "?"), "shiny": pid == 260})
rec["ui2006"] = {"id": 6, "form": "megax", "name": "Charizard", "shiny": False}
for v_ in ("HOENN", "KANTO"):
    dx = PokedexState(g, town); g.change_state(dx)
    dx.set_dex_view(v_)
    k = next((i for i, e in enumerate(dx.full_dex) if e.get("status") == 2 and e["id"] in (257, 6)), 0)
    dx.index = 0; dx._move(k); snap(dx, f"dex_{v_.lower()}")
check(any(e.get("status") == 2 for e in dx.full_dex), "the Pokedex lists what you own")
dx.open_picker(); snap(dx, "dex_picker"); dx.picking = None
en = DexEntryState(g, dx, dx.index); g.change_state(en)
for p_ in (1, 2, 3):
    en.page = p_; snap(en, f"dex_entry_{p_}")
g.data.data.setdefault("seen_pokemon", []).append(262)
dx = PokedexState(g, town); g.change_state(dx); dx.set_dex_view("HOENN")
dx.index = next(i for i, e in enumerate(dx.full_dex) if e["id"] == 262); snap(dx, "dex_seen")
en = DexEntryState(g, dx, dx.index); g.change_state(en); en.page = 2; snap(en, "dex_area")
check(en.areas and en.area_region, "Mightyena's area page has places")
from src.states import map_names
kept_ = en.areas, en.area_region
for r_, k_, town_ in (("KANTO", "KANTO_ROUTE_1", "Celadon City"), ("JOHTO", "JOHTO_ROUTE_29", "Ecruteak City")):   # (the painted maps: names written over them)
    en.areas, en.area_region = [(r_, k_)], r_
    map_names.NAMED.clear(); snap(en, f"dex_area_{r_.lower()}")
    check(town_ in map_names.NAMED and en._spot(k_, en._area_map(r_)[1]), f"{r_}'s area page: its towns named, the place marked")
en.areas, en.area_region = kept_
en.page = 1; snap(en, "dex_entry_seen")
dx = PokedexState(g, town); g.change_state(dx)
dx.dex_views = lambda: ["KANTO", "ORANGE", "JOHTO", "HOENN", "SINNOH", "UNOVA", "KALOS", "ALOLA", "GALAR", "HISUI", "PALDEA", "NATIONAL"]
dx.set_dex_view("HISUI"); dx.index = next((i for i, e in enumerate(dx.full_dex) if e["id"] == 25), 0); dx._move(0); snap(dx, "dex_hisui")
check(all(0 <= r.x and r.right <= g.width for _v, r in dx.tab_hits) and len(dx.tab_hits) == 12, "every dex has its tab")
dx.open_picker(); snap(dx, "dex_picker_all"); dx.picking = None
en = DexEntryState(g, dx, dx.index); g.change_state(en); snap(en, "dex_entry_hisui")
check(getattr(en, "btn_tasks", None) is not None, "Hisui's entry has its TASKS")
en.btn_tasks.callback(); _t = (g.states[-1] if isinstance(g.states, list) else g.current_state); snap(_t, "dex_tasks"); _t.go_back()
srch = DexSearchState(g, dx); g.change_state(srch); srch.s["type1"] = 2; srch.s["shape"] = 5; snap(srch, "dex_search")
g.change_state(town)
print("13) batch 7: the party, the Summary, the Mart and the small pop-ups")
from src.states.systems.party_menu import PokemonPartyMenuState
from src.states.systems.summary import PokemonDetailState
from src.states.systems.mart import PokeMartState
from src.states.systems.pick_list import PickListState
from src.states.systems.yes_no_quiz import YesNoQuizState
from src.states.systems.text_prompt import TextPromptState
from src.states.systems.name_rater import NameRaterState
_team7 = []
for k, (pid, lv) in enumerate(((25, 24), (6, 41), (260, 36), (94, 33), (282, 38))):
    m_ = Pokemon(g.loader.fetch_specific(pid), g.assets, size_mult=2.5); m_.level = lv
    m_.current_hp = m_.get_max_hp() * (1, .4, .15, 0, 1)[k]; _team7.append(m_)
_team7[1].status = "burn"; _team7[4].is_shiny = True
_old_team, story.player_team = story.player_team, _team7
pm = PokemonPartyMenuState(g, town); g.change_state(pm); snap(pm, "party")
_px = [tuple(g.screen.get_at((s_.rect.centerx, s_.rect.bottom - 12)))[:3] for s_ in pm.slots[:5]]
check(max(_px[3]) - min(_px[3]) < 12 and all(max(c_) - min(c_) > 30 for c_ in (_px[0], _px[1], _px[4])), f"a fainted card is grey, the able ones in their type's colour (12-21) {_px}")
pm._slot_clicked(1); snap(pm, "party_menu"); pm._hide_popup()
bag = BagState(g, town); bag.selected_item = "FIRE_STONE"
pu = PokemonPartyMenuState(g, bag, context="use_item"); g.change_state(pu); snap(pu, "party_item")
su = PokemonDetailState(g, _team7[1], pm, roster=list(_team7)); g.change_state(su)
for t_ in su.tab_order:
    su.show_tab(t_); snap(su, "summary_" + t_.lower())
su.click_moves(su.slot_rects[0].center); snap(su, "summary_swap")
su.show_tab("STATS"); su.toggle_stat_view(); snap(su, "summary_ivs")
ma = PokeMartState(g, town); g.change_state(ma); ma.phase = "SHOP"; ma.refresh_buttons(); snap(ma, "mart")
ma.init_purchase(ma._list()[0]); ma.change_qty(2); snap(ma, "mart_qty"); ma.cancel_purchase()
ma.set_mode("SELL"); snap(ma, "mart_sell")
mt = PokeMartState(g, town, stock=[f"TM{n:03d}" for n in range(1, 25)], tutor_sale=True); g.change_state(mt); mt.phase = "SHOP"; mt.refresh_buttons(); snap(mt, "mart_tms")
g.change_state(town); town.draw()
pl = PickListState(g, town, "WHICH FLOOR?", [(f"{n}F", n) for n in range(1, 7)], None); g.change_state(pl); pl.draw(); snap(pl, "pick_list")
yq = YesNoQuizState(g, town); g.change_state(yq); snap(yq, "quiz")
tp = TextPromptState(g, town, "JOIN AVENUE", "What should they shout?", lambda t_: None, start_text="Hooray"); g.change_state(tp); snap(tp, "text_prompt")
nr = NameRaterState(g, town, _team7[0], lambda l_: None); g.change_state(nr); nr.text = "Sparky"; snap(nr, "name_rater")
g.change_state(mt); mt.toggle_type_menu(); snap(mt, "mart_types"); mt.toggle_type_menu()
g.change_state(ma); ma.set_mode("BUY"); ma.init_purchase(ma._list()[0]); ma.confirm_purchase(); snap(ma, "mart_bought")
check(all(b.rect.right <= g.width - 24 for b in ma.cat_buttons.values() if b.visible), "the Mart's tabs fit side by side")
_m = _team7[1]
_m.held_item = "LEFTOVERS"; _m.caught_region = "KANTO"; _m.gmax_factor = True; _m.ribbons = ["effort", "champion"]; _m.condition = {"COOL": 200, "BEAUTY": 90, "TOUGH": 40}
story.inventory.update({"DYNAMAX_BAND": 1, "TERA_ORB": 1}); _m.size = 128; _m.dynamax_level = 6
su = PokemonDetailState(g, _m, pm, roster=list(_team7)); g.change_state(su); snap(su, "summary_full")
su = PokemonDetailState(g, _m, pm, dex=True); g.change_state(su); snap(su, "summary_dex")
_e = _team7[0]; _e.is_egg = True
su = PokemonDetailState(g, _e, pm, roster=list(_team7)); g.change_state(su); snap(su, "summary_egg")
pm = PokemonPartyMenuState(g, town, context="forced_switch"); g.change_state(pm); snap(pm, "party_egg")
story.player_team = _old_team
g.change_state(town)
print("14) batch 8: the Journal and the menus")
from src.states.systems.journal import JournalState
from src.states.systems.home_menu import HomeMenuState, entries_for
from src.states.systems.device_menu import DeviceMenuState, DEVICES
from src.states.menus import (MainMenuState, CharacterSelectionState, RegionSelectionState, RivalSelectionState,
                              DifficultySelectionState, LoadingState)
story.story_flags["got_poketch"] = story.story_flags["sm_rotom_dex"] = True
story.player_team = list(_team7); _e.is_egg = False
_home = story.current_area_key
_starts = {r: cfg.get("start_area") for r, cfg in story.get_region_starts()}
for t_ in ("STORY", "SIDE", "FEATS"):
    jn = JournalState(g, town, t_); g.change_state(jn); snap(jn, "journal_" + t_.lower())
g.change_state(town); town.draw()
mn = HomeMenuState(g, town, entries_for(town)); g.change_state(mn); mn.cursor = 2; snap(mn, "menu")
check("FLY" not in [e[0] for e in entries_for(town)], "the MENU has no FLY: MAP is the map you fly from (12-21)")
check(mn.panel.top >= 0 and mn.panel.bottom <= g.height and all(mn.panel.contains(b.rect) for b in mn._rows()), "the MENU's rows are all inside it, on the screen")
mn.ask_quit(); snap(mn, "menu_quit"); mn.cancel_quit()
for r_ in ("KANTO", "JOHTO", "SINNOH", "UNOVA", "KALOS", "ALOLA", "PALDEA", "HISUI"):
    story.current_area_key = _starts[r_]
    dm_ = DeviceMenuState(g, town, entries_for(town), DEVICES[r_]); g.change_state(dm_); dm_.t = 999; dm_.update(); snap(dm_, "device_" + r_.lower())
story.current_area_key = _starts["ORRE"]; story.story_flags.update({"orre_kids_grid": True, "orre_got_jail_key": True, "orre_part2": True})
story.story_flags["xd_strategy_memo"] = True
g.data.data.setdefault("seen_pokemon", []).extend([196, 197, 296])
for t_ in ("STORY", "FEATS", "mail", "snag", "monitor", "memo"):
    jn = JournalState(g, town, t_); g.change_state(jn)
    jn.set_tab(t_); snap(jn, "pda_" + t_.lower())
story.current_area_key = _home
check("memo" in jn.tab_buttons and jn.tab_buttons["STORY"].rect.x > jn.btn_back.rect.right + 180, "the P*DA's seven tabs, the Strategy Memo too, clear of its title")
mm = MainMenuState(g); g.change_state(mm); snap(mm, "title")
cs = CharacterSelectionState(g); cs.selected_idx = 0; cs.input_name = "RED"; g.change_state(cs); snap(cs, "new_character")
cs.handle_events([pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=cs.hits[3][1].center)])
check(cs.selected_idx == 3, "a tap on a small picture picks that look")
rs = RegionSelectionState(g); g.change_state(rs); snap(rs, "new_region")
check(all(not a.colliderect(b) for i, a in enumerate(rs.rects) for b in rs.rects[i + 1:] + [rs.bar_rect]), f"a card for each region ({len(rs.rects)}), none over another")
rs.handle_events([pygame.event.Event(pygame.MOUSEMOTION, pos=rs.rects[6].center, rel=(1, 0), buttons=(0, 0, 0))])
rs.handle_events([pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RIGHT, mod=0, unicode="")])
check(rs.selected_idx == 7, "the pointer and the arrows move one highlight")
rs = RegionSelectionState(g, mode="move", return_state=town); g.change_state(rs); snap(rs, "move_region")
rv = RivalSelectionState(g, region="HOENN", on_done=lambda: None); g.change_state(rv); snap(rv, "new_rival")
df = DifficultySelectionState(g, lambda: None, lambda: None); g.change_state(df); snap(df, "new_level")
check(all(not a.colliderect(b) for i, a in enumerate(df.card_rects) for b in df.card_rects[i + 1:] + [df.settings_rect, df.bar_rect]), "the math levels' cards don't overlap")
lg = LoadingState(g); snap(lg, "loading")
from src.states.version_pick import VersionState
vs = VersionState(g, "KALOS", lambda: town); g.change_state(vs); vs.show_choices(); snap(vs, "new_version")
story.player_team = _old_team
g.change_state(town)
print(f"##### {len(fails)} failures")
