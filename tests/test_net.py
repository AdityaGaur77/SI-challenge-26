"""Shared retry helper (src/net.py) and its use by daily_log. Hermetic: urlopen is monkeypatched
and sleep is injected, so there is no network and no real waiting."""
import sys
from pathlib import Path
from urllib.error import URLError

import pytest

SRC = Path(__file__).resolve().parents[1] / "src"
sys.path.insert(0, str(SRC))
import net  # noqa: E402
import daily_log as dl  # noqa: E402


class _Resp:
    def __init__(self, url):
        self.url = url


def _flaky_urlopen(monkeypatch, failures):
    """urlopen that raises OSError `failures` times, then returns a stub response. Records calls."""
    calls = []

    def fake(req, timeout=None):
        calls.append(req)
        if len(calls) <= failures:
            raise OSError("WinError 10054 (simulated reset)")
        return _Resp(req.full_url)

    monkeypatch.setattr(net.urllib.request, "urlopen", fake)
    return calls


def test_retry_succeeds_after_one_failure_without_sleeping(monkeypatch):
    calls = _flaky_urlopen(monkeypatch, failures=1)
    slept = []
    resp = net.open_with_retry("https://example.test/x", attempts=3, sleep=slept.append)
    assert len(calls) == 2                      # one failure, then success
    assert resp.url == "https://example.test/x"
    assert slept == [5]                         # one backoff, injected (no real sleep)
    assert calls[0].get_header("User-agent") == net.UA


def test_raises_urlerror_after_all_attempts_with_bounded_backoff(monkeypatch):
    calls = _flaky_urlopen(monkeypatch, failures=99)
    slept = []
    with pytest.raises(URLError, match="after 3 attempts"):
        net.open_with_retry("https://example.test/x", attempts=3, sleep=slept.append)
    assert len(calls) == 3
    assert slept == [5, 10]                     # no sleep after the final attempt


def test_rejects_zero_attempts():
    with pytest.raises(ValueError):
        net.open_with_retry("https://example.test/x", attempts=0)


def test_daily_log_wrapper_delegates_to_shared_helper(monkeypatch):
    calls = _flaky_urlopen(monkeypatch, failures=0)
    resp = dl._open_with_retry("https://example.test/y")
    assert len(calls) == 1
    assert resp.url == "https://example.test/y"
