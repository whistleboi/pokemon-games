# [REF: Systems - work beside the game loop, in its spare time]
"""Threads working ahead (the seamless world's next areas, a scene's files, the next battles' Pokemon) share Python with the
game loop: each time the loop let go of it - drawing, waiting on the Journal's search - a thread working beside it could
keep it up to 5 ms, several times a frame (12-18, Jordan "cut pauses": the steps over a seamless edge, and the frames
after, ran 40-90 ms).

busy(True) as a frame starts, busy(False) as it ends and the loop sleeps till the next. A thread that calls polite() first
pauses at each Python function it enters while a frame is being worked out, up to PAUSE_MAX, and then goes on for SLACK
before pausing again: it never stops for good, and never holds up the loop waiting on a lock it keeps."""
import sys
import threading
import time

PAUSE_MAX = 0.02   # (s a thread waits for the frame to end)
SLACK = 0.002      # (s it then works before waiting again)

_IDLE = threading.Event()
_IDLE.set()
_RUSH = [False]   # (rush(): the threads working ahead are what the loop waits on - they go flat out)
_FREE = threading.local()


def busy(on):
    """The game loop: a frame is being worked out (True), or it sleeps till the next (False)."""
    if on:
        _IDLE.clear()
    else:
        _IDLE.set()


def rush(on):
    """The game loop is waiting on the threads' work (a step over a seamless edge held till the next area is in): they don't
    pause for its frames meanwhile."""
    _RUSH[0] = bool(on)


def _pace(frame, event, arg):
    if _IDLE.is_set() or _RUSH[0] or event not in ("call", "c_call"):   # (a C call too: numpy's loops)
        return
    now = time.perf_counter()
    if now < getattr(_FREE, "until", 0.0):
        return
    _IDLE.wait(PAUSE_MAX)
    _FREE.until = time.perf_counter() + SLACK


def polite():
    """This thread works in the game loop's spare time (see the module's note)."""
    sys.setprofile(_pace)


def spawn(fn):
    """fn() on a polite thread of its own."""
    def run():
        polite()
        fn()
    t = threading.Thread(target=run, daemon=True)
    t.start()
    return t
