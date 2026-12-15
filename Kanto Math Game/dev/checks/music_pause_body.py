# The music paused and resumed without freezing the game (12-12, seen once in 25 runs of kalos_played): pygame's own
# music.pause() / unpause() lock up for good when a sound effect ends at that moment, so the game goes through
# src/core/music.py's pause_music / unpause_music. A fanfare still pauses the music and lets it carry on; leaving the app
# (Android) holds everything, and coming back mid-fanfare leaves the music waiting for the fanfare's end.
#   bash dev/checks/run.sh music_pause
import glob, re, subprocess
from src.core import music as MU
fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


print("1) nothing else calls pygame's own pause")
bad = []
for f in ["main.py"] + glob.glob("src/**/*.py", recursive=True):
    for i, line in enumerate(open(f, encoding="utf-8"), 1):
        if re.search(r"music\.(un)?pause\(", line.split("#")[0]):
            bad.append(f"{f}:{i}")
check(not bad, f"no direct pygame.mixer.music.pause() / unpause() in the game {bad or ''}")

print("2) under load, in a process of its own (pygame's own calls freeze here within a second)")
try:
    r = subprocess.run([sys.executable, "dev/checks/music_pause_load.py", "safe", "6"], capture_output=True, text=True, timeout=60)
    got = re.search(r"done (\d+) (\d+)", r.stdout)
    check(bool(got) and int(got[1]) > 1000 and int(got[2]) > 100, f"paused and resumed while effects end: {got[0] if got else r.stderr[-300:]}")
except subprocess.TimeoutExpired:
    check(False, "paused and resumed while effects end: frozen")

print("3) in game: a fanfare over Village Bridge's layered music")
mx = pygame.mixer
if not mx.get_init():
    print("   (no sound device here: part 3 skipped)")
else:
    story = g.story_manager
    story.enter_region("UNOVA"); story.current_area_key = "VILLAGE_BRIDGE"
    m = g.music
    m.play("town", force=True)
    loads = []
    real = m._load_play
    m._load_play = lambda *a, **k: (loads.append(a), real(*a, **k))
    effect = mx.Sound(buffer=bytes(44100 * 4 * 30))   # (a long effect, playing through it all)
    fx = effect.play()
    heard = []   # (the channels let go on by each pause: a paused channel still counts as busy)
    Chan = mx.Channel

    class Spy:
        def __init__(self, i): self.i, self.c = i, Chan(i)
        def unpause(self): heard.append(self.i); self.c.unpause()

    def spied(call):
        heard.clear(); mx.Channel = Spy
        try:
            call()
        finally:
            mx.Channel = Chan
        return set(heard)

    every, layers = set(range(mx.get_num_channels())), set(m.layer_ids)
    check(len(layers) == 4 and mx.music.get_busy(), f"the music and its four layers on ({sorted(layers)})")
    on = spied(lambda: m.jingle("pokemon_caught"))
    check(m.jingle_channel is not None and not mx.music.get_busy(), "a fanfare: the music paused")
    check(on == every - layers, "  - its layers with it, other effects going on")
    m.update()
    check(not mx.music.get_busy(), "  - and it waits for the fanfare")
    m.go_away()
    check(spied(m.come_back) == every - layers and not mx.music.get_busy(), "the app left and come back to mid-fanfare: the music still waits")
    m.jingle_channel.stop()
    check(spied(m.update) == every and mx.music.get_busy() and m.jingle_channel is None, "the fanfare over: the music and its layers on again")
    check(spied(m.go_away) == set() and not mx.music.get_busy(), "the app left: everything held")
    check(spied(m.come_back) == every and mx.music.get_busy(), "  - back: everything on again")
    check(not loads, "never loaded again: it goes on from where it stopped")
    check(fx.get_busy(), "the long effect was never cut off")
    fx.stop()
print(f"##### {len(fails)} failures")
