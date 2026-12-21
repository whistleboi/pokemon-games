# What's new in the Journal (Jordan 12-20): the little book left of the map, its slip, J, and Feats collected by a click.
#   bash dev/checks/run.sh journal_news      (pictures: news_*.png in the checks' out folder)
import os
from src.states.overworld import CityState, PlayState
from src.states.systems.journal import JournalState
from src.world import feats, journal_news as JN

fails = 0
OUT = "dev/checks/out"
os.makedirs(OUT, exist_ok=True)


def check(c, m):
    global fails
    print(("   ok  " if c else "   FAIL ") + m)
    fails += not c


g.dungeon_routes = True; g.walk_towns = True; g.live3d_headless = True
story.day_night = False
flags = story.story_flags
clock = [100000]
pygame.time.get_ticks = lambda: clock[0]


def run(n, ms=33):
    for _ in range(n):
        clock[0] += ms
        g.current_state.update(); g.current_state.draw()


def shot(name):
    pygame.image.save(g.screen, os.path.join(OUT, f"news_{name}.png"))


def go(area, region, town=True):
    story.starting_region = region
    story.current_area_key, story.last_area_key = area, None
    flags["visited_" + area] = True
    g.walk_town_pos = g.walk_town_room = None
    g.change_state((CityState if town else PlayState)(g))
    run(12)
    return g.current_state


def click(st, pos):
    st.handle_events([pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=pos)])


def key(st, k):
    st.handle_events([pygame.event.Event(pygame.KEYDOWN, key=k, unicode="", mod=0)])


def back(jn):
    while g.ui_manager.elements and type(g.ui_manager.elements[-1]).__name__ == "ClassicDialogueBox":
        g.ui_manager.elements.pop()
    jn.go_back()
    run(3)
    return g.current_state


print("A Feat reached waits for you")
story.feat_counts = {}
money, potions = story.money, story.inventory.get("SUPER_POTION", 0)
town = go("VIRIDIAN_CITY", "KANTO")
for tab in ("STORY", "SIDE", "FAME"):
    JN.looked(g, tab)
for f, i in feats.ready(story):   # (whatever the save had reached already)
    feats.collect(story, f, i)
g._journal_slips = []
run(2, 2100)
check(JN.rect(town) is None, f"nothing new: no marker ({JN.news(g)})")
money, potions = story.money, story.inventory.get("SUPER_POTION", 0)
feats.note(story, "steps", 5000)
check(not any("Feat" in l for l in story.catch_milestones()), "a town or a catch pays no Feat by itself")
check(story.inventory.get("SUPER_POTION", 0) == potions and not flags.get("feat_kanto_steps_1"), "5,000 steps: nothing handed over yet")
run(1, 2100); run(14)
r = JN.rect(town)
check(r is not None and any(n[0] == "feat" and n[1] == "steps:0" for n in JN.news(g)), f"the marker's up ({JN.news(g)})")
slip = JN._slip(town)
check(slip is not None and slip[0][0] == "feat" and slip[1] == 1, f"its slip slides out ({slip})")
shot("town_slip")
menu = [b.rect for b in town.hud_buttons if b.visible and b.rect.w]
mm = town._minimap_rect()
check(r.right <= 296 and not any(r.colliderect(m) for m in menu) and not r.colliderect(mm) and not r.colliderect(pygame.Rect(16, 126, 264, 106)),
      f"in the left band, clear of MENU, the card and the small map ({r}, menu {menu}, map {mm})")
run(1, 6000); run(2)
check(JN._slip(town) is None and JN.rect(town) is not None, "the slip goes, the marker stays")
shot("town_marker")

print("A click on it opens the Journal at the Feat; COLLECT hands it over")
click(town, r.center)
jn = g.current_state
check(isinstance(jn, JournalState) and jn.tab == "FEATS" and jn._row()["feat"]["id"] == "steps", f"FEATS, at Walker ({jn.tab}, {jn._row()['title']})")
check(jn.btn_guide.visible and jn.btn_guide.text == "COLLECT", "the seal says COLLECT")
run(12); shot("collect")
check(story.inventory.get("SUPER_POTION", 0) == potions, "looking isn't collecting")
jn.btn_guide.callback()
check(story.inventory.get("SUPER_POTION", 0) >= potions + 5 and flags.get("feat_kanto_steps_1"), "a click: the Super Potions are yours, its flag set")
check(any("Walker" in str(getattr(b, "lines", getattr(b, "dialogues", ""))) or type(b).__name__ == "ClassicDialogueBox" for b in g.ui_manager.elements), "and it says so")
run(12); shot("collected")
got = story.inventory.get("SUPER_POTION", 0)
check(not jn._ready() and not jn.btn_guide.visible, "nothing left to collect")
f = next(x for x in feats.feats(g, "KANTO") if x["id"] == "steps")
check(feats.collect(story, f, 0) == [] and story.inventory.get("SUPER_POTION", 0) == got, "never twice")
town = back(jn)
check(JN.rect(town) is None, f"back on the map: the marker's gone ({JN.news(g)})")

print("Several tiers, saved, one click each")
feats.note(story, "steps", 100000)
feats.reach(story)
n = len(feats.ready(story))
check(n >= 2, f"{n} tiers waiting")
import json
saved = json.loads(json.dumps(flags))
check(saved["feats_ready"]["KANTO"] == flags["feats_ready"]["KANTO"], "they keep in the save")
jn = JournalState(g, town, "FEATS"); g.change_state(jn); run(1)
check(jn._ready(), "FEATS opens at one with a reward waiting")
k = 0
while jn._ready() and k < 40:
    jn.btn_guide.callback(); k += 1
check(k == n and not feats.ready(story), f"{k} clicks collect all {n}, moving on by itself")
town = back(jn)

print("New chapters and errands")
story.notified_missions = [m for m in story.notified_missions if m != "s_magikarp"]
acts = [m for m in story.get_all_journal_entries() if m["status"] == "ACTIVE"]
m = acts[0]
story.notified_missions = [x for x in story.notified_missions if x != m["id"]]
g.__dict__.pop("_journal_news", None); g.__dict__.pop("_journal_known", None)
run(3)
check(any(n[1] == m["id"] for n in JN.news(g)), f"{m['text']}: on the marker")
key(town, pygame.K_j)
jn = g.current_state
check(isinstance(jn, JournalState) and jn.tab == ("STORY" if m["type"] == "MAIN" else "SIDE") and jn._mission()["id"] == m["id"], f"J opens it at the mission ({jn.tab})")
check(m["id"] in jn.fresh and jn._row()["kind"] != "arc", "its own row, marked new")
run(12); shot("mission")
town = back(jn)
check(not any(n[1] == m["id"] for n in JN.news(g)), "read: gone from the marker")
key(town, pygame.K_j)
check(isinstance(g.current_state, JournalState), "J opens the Journal with nothing new too")
town = back(g.current_state)

print("An older save isn't flooded")
flags.pop("journal_seen"); story.notified_missions = []
real = story.get_all_journal_entries
story.get_all_journal_entries = lambda: real() + [{"id": "zz_done", "type": "SIDE", "text": "x", "status": "COMPLETED"}]
check(not [n for n in JN.look(g) if n[0] != "feat"], "all it has open counts as seen")
story.notified_missions = ["zz"] + [e["id"] for e in real()]
story.get_all_journal_entries = lambda: real() + [{"id": "zz_two", "type": "SIDE", "text": "Lost Doll", "status": "COMPLETED"}]
check(("done", "zz_two", "Lost Doll") in JN.look(g), "an errand finished since is news")
del story.get_all_journal_entries
JN.looked(g, "SIDE")

print("A route, and other regions' maps")
for area, region, is_town in (("VIRIDIAN_FOREST", "KANTO", False), ("PALDEA_MESAGOZA", "PALDEA", True), ("NIMBASA_CITY", "UNOVA", True)):
    if area not in g.loader.area_data.get("STORY_PROGRESSION", {}):
        print("   --  no", area); continue
    flags.update(unova_version="BLACK_2", paldea_version="SCARLET")
    st = go(area, region, is_town)
    g._journal_slips = []
    f = feats.feats(g, region)[0]   # (its first Feat, just reached)
    flags.pop(feats.tier_flag(region, f, 0), None)
    wait = feats._waiting(story, region)
    wait[:] = [x for x in wait if x != feats.tier_flag(region, f, 0)]
    g.__dict__.pop("_journal_news", None); g.__dict__.pop("_journal_known", None); run(1); g._journal_slips = []; g._journal_slip_t = None
    wait.append(feats.tier_flag(region, f, 0))
    run(1, 2100); run(14)
    r = JN.rect(st)
    check(r is not None and JN._slip(st) is not None, f"{area}: marker and slip ({type(st).__name__})")
    shot(area.lower())
    from src.states.overworld.dungeon import FRAME_LEFT
    check(r is None or r.right <= FRAME_LEFT, f"{area}: in the left band")
    if r:
        while getattr(st, "npc_active", False):   # (Paldea's "It's Winter": read first)
            st.npc_dialogue.advance(); st.npc_dialogue.advance(); run(1)
        click(st, r.center)
        check(isinstance(g.current_state, JournalState) and g.current_state._ready(), f"{area}: a click opens it at a reward")
        back(g.current_state)

print("Orre's P*DA")
orre = next(k for k, v in g.loader.area_data["STORY_PROGRESSION"].items() if "PHENAC" in k)
town = go(orre, "ORRE")
feats.note(story, "steps", 200000)
f0 = feats.reach(story)
if not f0:
    f = feats.feats(g, "ORRE")[0]
    flags.pop(feats.tier_flag("ORRE", f, 0), None)
    feats._waiting(story, "ORRE").append(feats.tier_flag("ORRE", f, 0))
jn = JournalState(g, town, "FEATS"); g.change_state(jn); run(3)
print("   --  Orre reached:", [(x[0]["id"], x[1]) for x in f0])
check(jn.pda and (not feats.ready(story) or jn.btn_guide.text == "COLLECT" and jn.btn_guide.visible), "COLLECT on the P*DA")
shot("pda")
if jn._ready():
    n = len(feats.ready(story))
    jn.btn_guide.callback()
    check(len(feats.ready(story)) == n - 1, "one collected")
jn.set_tab("mail"); run(2)
check(not any(n[0] == "mail" for n in JN.look(g)), "MAIL read")

print(f"##### {fails} failures")
