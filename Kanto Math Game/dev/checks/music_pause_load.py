"""The music paused and resumed over and over while short sound effects end on 30 other channels: music_pause's worker, in a
process of its own as a freeze can't be caught from inside. Prints "done <pauses> <effects ended>"; frozen, it dies with a traceback.
  python dev/checks/music_pause_load.py safe|raw <seconds>      (from the game folder; raw: pygame's own calls, which freeze)"""
import array
import faulthandler
import os
import sys
import time

os.environ["SDL_VIDEODRIVER"] = "dummy"; os.environ["SDL_AUDIODRIVER"] = "dummy"
sys.path.insert(0, os.getcwd())
import pygame
from src.core import music as M

how, secs = sys.argv[1], float(sys.argv[2])
mus = pygame.mixer.music
pause, resume = (mus.pause, mus.unpause) if how == "raw" else (M.pause_music, M.unpause_music)
pygame.mixer.init(44100, -16, 2, 512); pygame.display.init(); pygame.mixer.set_num_channels(32)
snd = pygame.mixer.Sound(buffer=array.array("h", [0] * 600))
folder = "assets/audio/music/kanto/"
mus.load(folder + sorted(f for f in os.listdir(folder) if f.endswith(".mp3"))[0]); mus.play(-1)
chans = [pygame.mixer.Channel(i) for i in range(30)]
end, n, ended = time.time() + secs, 0, -len(chans)
while time.time() < end:
    faulthandler.dump_traceback_later(8, exit=True)   # (8 s for a moment's work: frozen)
    for _ in range(50):
        pause(); resume(); n += 1
        for c in chans:
            if not c.get_busy():
                c.play(snd); ended += 1
faulthandler.cancel_dump_traceback_later()
print("done", n, ended)
