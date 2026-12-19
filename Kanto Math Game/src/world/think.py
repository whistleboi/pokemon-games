# [REF: Systems - long searches without a freeze]
"""Long work a few milliseconds a frame (12-17: the Journal's way over a whole-area map takes up to 2 s at once).

A Job runs a plain function bit by bit: run(ms) lets it work that long, then it waits inside tick() till the next run.
It has a thread of its own only so that it can stop in the middle: the game stands still while it works and it stands still
while the game runs, never both at once. So the function needs no changes but a tick() in its long loops; outside a Job
tick() does nothing, and the same function still answers at once."""
import gc
import threading
from itertools import islice
from time import perf_counter

_JOB = None    # (the job at work this moment; None while the game runs)
_BEGUN = 0.0
_GC = [False, False]   # (Python's garbage collector held back by us; a job ran this frame)


_IDLE = []   # (threads whose job is done, waiting for the next: 12-18, Jordan "cut pauses" - one started for each look took
#               its turn to start, often on the step over a seamless edge)


class _Carrier(threading.Thread):
    def __init__(self):
        super().__init__(daemon=True)
        self.job, self.wake = None, threading.Semaphore(0)

    def run(self):
        while True:
            self.wake.acquire()
            job, self.job = self.job, None
            try:
                job._work()
            finally:
                job = None   # (nothing of it kept while this thread waits)
                _IDLE.append(self)


def _carrier(job):
    """A thread to carry job: one left idle by an earlier job, else a new one."""
    try:
        c = _IDLE.pop()
    except IndexError:
        c = _Carrier()
        c.start()
    c.job = job
    c.wake.release()
    return c


class _Stop(BaseException):
    """A job nobody wants any more ends where it stands."""


class Job:
    def __init__(self, fn):
        self.fn, self.value, self.error = fn, None, None
        self.ready = False   # (its answer is there)
        self.done = False    # (and its big tables put away)
        self._off, self._until, self._spent = False, 0.0, []
        self._go, self._back = threading.Semaphore(0), threading.Semaphore(0)
        self._thread = _carrier(self)

    def _work(self):
        self._go.acquire()
        try:
            if not self._off:
                self.value = self.fn()
                self.ready = True
                while self._spent:   # (hundreds of thousands of tiles: letting go of them all at once is a hitch of its own)
                    big = self._spent.pop()
                    take = big.popitem if isinstance(big, dict) else big.pop
                    while big:
                        for _ in range(min(512, len(big))):
                            take()
                        tick()
        except _Stop:
            pass
        except BaseException as e:
            self.error = e
        self.fn = None
        self._spent = []
        self.done = True
        self._back.release()

    def run(self, ms=None):
        """Work for about ms milliseconds (None: to the end). True once the answer is there."""
        global _JOB
        if not self.done:
            if gc.isenabled():   # (it looks through a search's hundreds of thousands of tiles again and again, up to a third of a
                gc.disable()     #  second at a time; none of them are its business. Back on when the job's done, or left standing)
                _GC[0] = True
            _GC[1] = True
            self._until = perf_counter() + ms / 1000.0 if ms is not None else float("inf")
            was, _JOB = _JOB, self
            self._go.release()
            self._back.acquire()
            _JOB = was
            if self.done:
                _collect_again()
        if self.error is not None:
            e, self.error = self.error, None
            raise e
        return self.ready or self.done

    def stop(self):
        """No longer wanted."""
        if not self.done:
            self._off = True
            self.run()


def _collect_again():
    if _GC[0]:
        _GC[0] = False
        gc.enable()


def frame_begun():
    global _BEGUN
    _BEGUN = perf_counter()


def spare(least, most, frame=12.5):
    """The ms a job may take now: what this frame has left of its time (its drawing goes on after)."""
    gone = (perf_counter() - _BEGUN) * 1000
    return max(least, min(most, frame - gone)) if gone < 1000 else least


def frame_over():
    """The game's loop, once a frame: no job worked in it (a battle began, a menu opened): garbage is collected again."""
    if not _GC[1]:
        _collect_again()
    _GC[1] = False


def due():
    """Has the job at work had its time this frame?"""
    return _JOB is not None and perf_counter() > _JOB._until


def tick():
    """Called inside long loops: a job whose time is up waits here for its next frame."""
    j = _JOB
    if j is None or perf_counter() <= j._until or threading.current_thread() is not j._thread:
        return
    j._back.release()
    j._go.acquire()
    if j._off:
        raise _Stop()


def each(things, every=1024):
    """for x in things, with a tick now and then."""
    if _JOB is None:
        yield from things
        return
    things = iter(things)
    while True:
        some = list(islice(things, every))
        if not some:
            return
        yield from some
        tick()


def spent(big):
    """A big dict or set the caller is nearly done with: a job lets go of it bit by bit. Returns it."""
    if _JOB is not None and threading.current_thread() is _JOB._thread:
        _JOB._spent.append(big)
    return big
