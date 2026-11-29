from __future__ import annotations

import asyncio
import time


class Overloaded(Exception):
    def __init__(self, waited_s: float):
        super().__init__(f"no free slot after {waited_s:.1f} s")
        self.waited_s = waited_s


class Admission:
    def __init__(self, limit: int, max_wait_s: float = 10.0):
        self.limit, self.max_wait_s = limit, max_wait_s
        self._sem = asyncio.Semaphore(limit) if limit > 0 else None
        self.running = 0                                    # turns being processed (for /metrics)
        self.waiting = 0                                    # turns in line

    async def acquire(self) -> float:
        """Wait for a slot; returns the seconds waited. Raises Overloaded after max_wait_s. limit <= 0: no limit."""
        t0 = time.perf_counter()
        if self._sem is not None:
            self.waiting += 1
            task = asyncio.ensure_future(self._sem.acquire())
            try:
                done, _ = await asyncio.wait({task}, timeout=self.max_wait_s)
                if not done:
                    task.cancel()
                    try:
                        await task                          # it may have got the slot at the same moment
                    except asyncio.CancelledError:
                        pass
                    else:
                        self._sem.release()                 # it did: give the slot back
                    raise Overloaded(time.perf_counter() - t0)
            except asyncio.CancelledError:                  # the client went away while waiting
                if task.done() and not task.cancelled():
                    self._sem.release()
                else:
                    task.cancel()
                raise
            finally:
                self.waiting -= 1
        self.running += 1
        return time.perf_counter() - t0

    def release(self) -> None:
        self.running -= 1
        if self._sem is not None:
            self._sem.release()
