"""Admission control (services/rag/admission.py): slots, waiting, 503 after the wait, no leaked slots."""
import asyncio

import pytest

from services.rag.admission import Admission, Overloaded


def run(coro):
    return asyncio.run(coro)


def test_waits_for_a_slot_then_gets_it():
    async def go():
        a = Admission(limit=1, max_wait_s=2)
        await a.acquire()
        waiter = asyncio.create_task(a.acquire())
        await asyncio.sleep(0.2)
        state = (a.running, a.waiting)                       # one running, one in line
        a.release()
        waited = await waiter
        a.release()
        return state, waited, (a.running, a.waiting)
    state, waited, after = run(go())
    assert state == (1, 1) and 0.15 < waited < 1.0 and after == (0, 0)


def test_refuses_after_max_wait_and_does_not_leak_the_slot():
    async def go():
        a = Admission(limit=1, max_wait_s=0.2)
        await a.acquire()
        with pytest.raises(Overloaded):
            await a.acquire()
        a.release()
        await asyncio.wait_for(a.acquire(), 0.5)             # the slot is free again
        a.release()
        return a.running, a.waiting
    assert run(go()) == (0, 0)


def test_cancelled_waiter_gives_nothing_away():
    async def go():
        a = Admission(limit=1, max_wait_s=5)
        await a.acquire()
        waiter = asyncio.create_task(a.acquire())
        await asyncio.sleep(0.1)
        waiter.cancel()                                      # the client disconnected while waiting
        with pytest.raises(asyncio.CancelledError):
            await waiter
        a.release()
        await asyncio.wait_for(a.acquire(), 0.5)
        a.release()
        return a.running, a.waiting
    assert run(go()) == (0, 0)


def test_no_limit():
    async def go():
        a = Admission(limit=0)
        for _ in range(100):
            await a.acquire()
        return a.running
    assert run(go()) == 100
