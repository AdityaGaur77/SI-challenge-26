"""Shared HTTP fetch with bounded retry, used by the live log (daily_log.py) and the live tab
(app.py). Transient resets happen (seen as WinError 10054 on 2026-11-14), so a failed request is
retried with a short, bounded backoff. Failure is still loud: after the last attempt it raises
URLError — no fake data is ever returned."""
import time
import urllib.request
from urllib.error import URLError

from config import UA


def open_with_retry(url, attempts=4, sleep=None, ua=None, timeout=60):
    """Return an open response for `url`, retrying on any exception.

    Backoff is 5 s, 10 s, 15 s, ... between attempts (none after the last). `sleep` is injectable
    so tests run without real waiting; None means time.sleep, looked up at call time.
    """
    if attempts < 1:
        raise ValueError("attempts must be >= 1")
    do_sleep = sleep or time.sleep
    last = None
    for i in range(attempts):
        try:
            return urllib.request.urlopen(
                urllib.request.Request(url, headers={"User-Agent": ua or UA}), timeout=timeout)
        except Exception as e:  # noqa: BLE001 — any transport error is retryable here
            last = e
            if i < attempts - 1:
                do_sleep(5 * (i + 1))
    raise URLError(f"after {attempts} attempts: {last}")
