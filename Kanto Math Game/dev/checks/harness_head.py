import os, sys
S = sys.argv[1]
import atexit as _atexit_mem
def _peak_mem_note():   # (Checks 12-14: the suite's peak memory, for run.sh / run_par.sh's "MB" and out/timings.tsv - so the
    try:                #  heavy ones can be found and trimmed; Windows' peak working set, else the peak resident size)
        import psutil
        _mi = psutil.Process().memory_info()
        _mb = getattr(_mi, "peak_wset", 0) // 2**20
        if not _mb:
            import resource
            _mb = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024
        print(f"(peak memory: {_mb} MB)", flush=True)
    except Exception:
        pass
_atexit_mem.register(_peak_mem_note)
if os.environ.get("CHECKS_MEMTRACE"):   # (CHECKS_MEMTRACE=1 bash dev/checks/run.sh -v <suite>: each time memory climbs another
    import threading as _th_mem, traceback as _tb_mem   #  250 MB, the suite's line it was on - to find what a heavy suite keeps)
    def _memtrace():
        import time, psutil
        _p, _main, _top = psutil.Process(), _th_mem.main_thread().ident, 0
        while True:
            _m = _p.memory_info().rss // 2**20
            if _m > _top + 250:
                _top = _m
                _fr = sys._current_frames().get(_main)
                _st = [f"{os.path.basename(x.filename)}:{x.lineno}" for x in _tb_mem.extract_stack(_fr)][-4:] if _fr else []
                import gc as _gcm
                _live = {}
                for _o in _gcm.get_objects():
                    _n = type(_o).__name__
                    if _n in ("DungeonState", "WalkTownState", "CityState", "PlayState", "Scene"):
                        _live[_n] = _live.get(_n, 0) + 1
                print(f"(memtrace {_m} MB at {' < '.join(reversed(_st))}; alive {_live})", flush=True)
            time.sleep(0.2)
    _th_mem.Thread(target=_memtrace, daemon=True).start()
os.environ["SDL_VIDEODRIVER"] = "dummy"; os.environ["SDL_AUDIODRIVER"] = "dummy"
sys.path.insert(0, os.getcwd())
import pygame
pygame.display.init(); pygame.display.set_mode((1280, 720))
from src.core.data import DataManager
DataManager.save = lambda self, *a, **k: None
DataManager.wipe_data = lambda self, *a, **k: self.data.update({"pokedex": {}, "story": {}})
pygame.display.Info = lambda: type("I", (), {"current_w": 1280, "current_h": 720})()
import src.core.game as gm
from src.pokemon.data import Pokemon
from src.states.menus import RegionSelectionState
from src.states.battle import WildBattleState
from src.states.systems import PokeMartState, BagState

g = gm.Game()
g.intro_scenes = False   # (the professor's opening talk is played by its own check, not every suite's new game)
g.quick_scenes = True    # (long timed scenes, the Hall of Fame, run fast-forwarded in the checks)
g.always_bite = True     # (12-13: every cast bites in the checks - a cast can come up empty in the game, 25 / 50 / 75 in 100;
#                          field_abilities tests the odds)
g.weather_fx = False     # (12-02: the day's rain / snow / sun drawn over the map is off in the checks - by the real date it made
#                          pixel-exact map checks flaky (sinnoh_maps' Cycling Road); weather_snow turns it on)
g.start_new_game(); g.player_name, g.player_character = "ASH", "red"
rs = RegionSelectionState(g); rs.selected_idx = rs.regions.index("HOENN"); rs.confirm_selection()
g.current_state.input_name = "GARY"; g.current_state.confirm_selection(); g.current_state.on_confirm()
st = g.current_state
if not hasattr(st, "load_starters"):  # Hoenn starts at home (Route 101's starter): pick it straight away
    from src.states.menus import StarterSelectionState
    st = StarterSelectionState(g, starter_ids=g.story_manager.get_region_start("HOENN")["starters"], region="HOENN")
st.load_starters(); st.selected_idx = 2; st.complete_selection()
story = g.story_manager
type(story).day_night = False   # (Checks 12-14: every suite sees the outdoor maps as drawn, whatever the hour - Systems 2's day_light darkens them by the real clock; on the class so a new game or a loaded save keeps it. A suite that tests the light sets story.day_night = True, as day_light does)
story._migrate_hoenn_start()  # the suites start past the opening (Pokedex in hand), like older saves
story.story_flags["received_pokedex_kanto"] = story.story_flags["received_pokedex_sinnoh"] = True  # (and past Kanto's, Oak's Parcel)
for _r in story.RIVAL_CHOICES:  # every region's rival already picked (no rival screen in the suites)
    story.assign_region_rival(_r)["chosen"] = True
mk = lambda pid: Pokemon(g.loader.fetch_specific(pid), g.assets, size_mult=2.5)


def drive(b, frames=800):
    seen = []
    for _ in range(frames):
        if b.dialogue_box.visible:
            for line in b.dialogue_box.text_lines:
                if not seen or seen[-1] != line:
                    seen.append(line)
            b.dialogue_box.is_finished = True
        if b.phase == "MESSAGE" and b.dialogue_box.callback:
            cb = b.dialogue_box.callback; b.dialogue_box.callback = None; cb()
        b.feedback_timer = 0
        b.update()
        if b.phase == "MENU" and not b.turn_actions and not b.dialogue_box.visible:
            break
    return seen


def battle(area, player_id, foe_id):
    story.current_area_key = area
    story.player_team = [mk(player_id)]
    b = WildBattleState(g, mk(foe_id), area)
    g.change_state(b)
    return b



# Most suites jump between regions with one test save: give it one shared storage (linked).
_store = story._store()
story.linked_regions = set(g.loader.area_data.get("REGION_START", {}))
story.region_stores[story.LINKED] = _store

# Ambush spots (src/world/ambush.py, 11-24) appear by the real clock, so on a busy PC they turn up after fewer frames and a
# suite's step can walk into a surprise wild battle (the side-by-side flakes, 11-29). Off in every suite; the ambush suite
# turns them back on (ambush._checks_tick is the real one).
import src.world.ambush as _ambush_mod
_ambush_mod._checks_tick = _ambush_mod.tick
_ambush_mod.tick = lambda ds, rng=None: None

# Memory (Checks 12-14, the hub's ask): a walked map's flat picture (_floor_surf) is 30-120 MB, and a suite that keeps each
# place's state in a variable of its own (_r29 = kanto(...)) kept every one - dungeon_johto peaked past 4 GB. When a new
# walked map opens, the ones you left let theirs go; the game makes it again if one is drawn later (_floor_stale). And the
# states left behind sit in reference cycles: a collection once memory has grown 400 MB since the last (as dungeon_kanto did).
import weakref as _wr_mem, gc as _gc_mem
def _rss_mem():
    try:
        import psutil
        return psutil.Process().memory_info().rss // 2**20
    except Exception:
        return None
_gc_floor = [None]
from src.states.overworld.dungeon import DungeonState as _DS_mem
_ds_left = _wr_mem.WeakSet()
_ds_init0 = _DS_mem.__init__
def _ds_init_mem(self, *a, **k):
    for _o in list(_ds_left):
        if _o is not g.current_state and _o.__dict__.get("_floor_surf") is not None:
            _o._floor_surf = None
            _o.__dict__.pop("_floor_chunk", None)
    _m = _rss_mem()
    if _m is not None and (_gc_floor[0] is None or _m > _gc_floor[0] + 400):
        _gc_mem.collect()
        _gc_floor[0] = _rss_mem()
    _ds_init0(self, *a, **k)
    _ds_left.add(self)
if not os.environ.get("CHECKS_NO_MEMTRIM"):   # (CHECKS_NO_MEMTRIM=1: without it, to compare)
    _DS_mem.__init__ = _ds_init_mem
