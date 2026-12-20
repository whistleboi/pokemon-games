# UI polish (Jordan 12-20, region/ui-polish): the Royal RPG screens. Batch 1: the Badge Case - a case of its own for every
# region (src/states/systems/badge_case.py THEMES) - and its CARD tab, the Trainer Card cycling through every region you've
# been to (src/ui/trainer_card.py facts_region). Every page drawn both ways, L / R and the tabs, the bar's words, the
# save screen's card. Pictures in out/ui_polish.
#   bash dev/checks/run.sh ui_polish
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
print(f"##### {len(fails)} failures")
