"""Run the classifier over all tickets concurrently, with caching and a circuit breaker."""
import hashlib
import threading
import time
from concurrent.futures import ThreadPoolExecutor

from . import config as C
from .router import decide


class Breaker:
    """After N consecutive failures stop calling the LLM; tickets go straight to humans."""

    def __init__(self):
        self.fails, self.lock = 0, threading.Lock()

    def ok(self):
        with self.lock:
            self.fails = 0

    def fail(self):
        with self.lock:
            self.fails += 1

    @property
    def open(self):
        return self.fails >= C.BREAKER_LIMIT


def run(tickets, clf, workers=C.WORKERS):
    breaker, cache, lock = Breaker(), {}, threading.Lock()

    def handle(t):
        t0 = time.time()
        row = {"id": t.id, "subject": t.subject, "flags": sorted(t.flags),
               "result": None, "error": None, "cached": False}
        if "too_short" in t.flags or breaker.open:           # don't waste a call
            row["error"] = None if "too_short" in t.flags else "llm_circuit_open"
        else:
            key = hashlib.sha1(t.text.encode()).hexdigest()
            with lock:
                hit = cache.get(key)
            if hit:
                row["result"], row["cached"] = hit, True
            else:
                try:
                    row["result"] = clf.classify(t)
                    breaker.ok()
                    with lock:
                        cache[key] = row["result"]
                except Exception as e:
                    breaker.fail()
                    row["error"] = str(e)[:60]
        d = decide(t, row["result"], row["error"])
        row.update(needs_review=d.needs_review, reasons=d.reasons,
                   latency=time.time() - t0)
        return row

    with ThreadPoolExecutor(workers) as ex:
        return list(ex.map(handle, tickets))        # preserves input order
