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
_RUSH = [False, None]   # (rush(): the threads working ahead are what the loop waits on - they go flat out; [1] the
#                          area the loop waits on: threads tagged for another stand aside meanwhile)
_CALM = threading.Event()   # (set while not rushed)
_CALM.set()
_FREE = threading.local()


def busy(on):
    """The game loop: a frame is being worked out (True), or it sleeps till the next (False)."""
    if on:
        _IDLE.clear()
    else:
        _IDLE.set()


def wait(ev, timeout):
    """The game loop sleeps on ev (a worker's work it needs) for up to timeout: threads aren't held back meanwhile, the frame
    being idle while it waits. True if ev was set."""
    was = not _IDLE.is_set()
    _IDLE.set()
    try:
        if timeout >= 0.017:
            return ev.wait(timeout)
        end = time.perf_counter() + timeout   # (Windows wakes a timed wait on its own 15 ms tick: one of 5 ms ran to 15 and
        while not ev.is_set():                #  made the frames on the way to a seam 40 ms; short sleeps keep time, 12-20)
            if time.perf_counter() >= end:
                return False
            time.sleep(0.0005)
        return True
    finally:
        if was:
            _IDLE.clear()


def rush(on, keep=None):
    """The game loop is waiting on the threads' work (a step over a seamless edge held till area keep is in): they don't
    pause for its frames meanwhile - bar those tagged for something else (tag()), which wait till it's over."""
    _RUSH[0], _RUSH[1] = bool(on), frozenset(keep if isinstance(keep, (set, frozenset, tuple, list)) else (keep,))
    if on:
        _CALM.clear()
    else:
        _CALM.set()


def tag(what):
    """What this thread's work is for now (an area's name, or anything else), for rush(); None: untagged - it never waits."""
    _FREE.tag = what


def _importing(frame):
    """This thread is in the middle of an import: it holds that module's lock, and the game loop may want the same one."""
    while frame is not None:
        if frame.f_code.co_filename == "<frozen importlib._bootstrap>":
            return True
        frame = frame.f_back
    return False


def _pace(frame, event, arg):
    if _RUSH[0]:
        t = getattr(_FREE, "tag", None)
        if t is not None and t not in _RUSH[1] and event in ("call", "c_call"):   # (another area's work: aside till the held
            #                                                                           step is over - a C call too: a loop of
            #                                                                           builtins makes no Python calls, 12-19)
            if not _CALM.is_set() and not _importing(frame):
                _CALM.wait(PAUSE_MAX)
        return
    if _IDLE.is_set() or event not in ("call", "c_call"):   # (a C call too: numpy's loops)
        return
    now = time.perf_counter()
    if now < getattr(_FREE, "until", 0.0):
        return
    if not _importing(frame):   # (paused in one, it held the loop up too: 50-60 ms, Hisui's first steps - 12-20)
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
