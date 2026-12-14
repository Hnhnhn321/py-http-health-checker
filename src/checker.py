"""Concurrent HTTP health checker using Python standard library."""

import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass


@dataclass(frozen=True)
class HealthResult:
    url: str
    ok: bool
    status_code: int | None
    latency_ms: float
    error: str | None = None


def check_url(url: str, timeout: float = 3.0) -> HealthResult:
    """Perform a single HTTP GET health check."""
    start = time.perf_counter()
    req = urllib.request.Request(url, method="GET")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            elapsed = round((time.perf_counter() - start) * 1000, 2)
            code = int(resp.status)
            return HealthResult(url=url, ok=200 <= code < 400, status_code=code, latency_ms=elapsed)
    except urllib.error.HTTPError as exc:
        elapsed = round((time.perf_counter() - start) * 1000, 2)
        return HealthResult(url=url, ok=False, status_code=exc.code, latency_ms=elapsed, error=str(exc))
    except Exception as exc:
        elapsed = round((time.perf_counter() - start) * 1000, 2)
        return HealthResult(url=url, ok=False, status_code=None, latency_ms=elapsed, error=str(exc))


def check_many(urls: list[str], workers: int = 5, timeout: float = 3.0) -> list[HealthResult]:
    """Check multiple URLs concurrently while preserving input order."""
    with ThreadPoolExecutor(max_workers=max(1, workers)) as pool:
        return list(pool.map(lambda u: check_url(u, timeout=timeout), urls))
