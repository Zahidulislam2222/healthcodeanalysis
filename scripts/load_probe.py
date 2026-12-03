"""Closed-loop HTTP load probe for a local or private staging copy of the site.

Runs fixed-duration steps at increasing concurrency and reports throughput, latency percentiles
and status counts per step as JSON. It refuses any target that is not a loopback or private
(RFC 1918 / unique-local) IP address or localhost, so it cannot be pointed at the shared live
host by mistake. Results describe the machine that ran them, not production capacity.

Usage:
    python scripts/load_probe.py --base http://127.0.0.1:8890 --paths / /reviews/ \
        --steps 1 5 10 25 --seconds 20 [--bypass-cache] [--output result.json]
"""

from __future__ import annotations

import argparse
import ipaddress
import json
import statistics
import threading
import time
import uuid
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urlsplit

import requests


def require_private_target(base: str) -> str:
    """Return the normalized base URL, or raise ValueError for public or malformed targets."""
    parts = urlsplit(base)
    if parts.scheme not in {"http", "https"} or not parts.hostname:
        raise ValueError("Base URL must be http(s)://host[:port]")
    host = parts.hostname
    if host != "localhost":
        try:
            address = ipaddress.ip_address(host)
        except ValueError as error:
            raise ValueError("Use an IP literal or localhost so the target cannot resolve to a public host") from error
        if not (address.is_loopback or address.is_private) or address.is_link_local:
            raise ValueError(f"Refusing non-private target {host}")
    if parts.path not in {"", "/"} or parts.query or parts.fragment:
        raise ValueError("Base URL must not carry a path, query or fragment")
    return f"{parts.scheme}://{parts.netloc}"


def percentile(values: list[float], fraction: float) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    index = min(len(ordered) - 1, max(0, round(fraction * (len(ordered) - 1))))
    return ordered[index]


def run_step(base: str, paths: list[str], concurrency: int, seconds: float, bypass_cache: bool, timeout: float):
    deadline = time.perf_counter() + seconds
    lock = threading.Lock()
    latencies: list[float] = []
    statuses: dict[str, int] = {}
    cache: dict[str, int] = {}

    def worker(offset: int) -> None:
        session = requests.Session()
        count = offset
        while time.perf_counter() < deadline:
            path = paths[count % len(paths)]
            count += 1
            params = {"probe": uuid.uuid4().hex} if bypass_cache else None
            started = time.perf_counter()
            try:
                response = session.get(base + path, params=params, timeout=timeout, allow_redirects=False)
                key = str(response.status_code)
                cache_state = response.headers.get("X-HealthCode-Cache", "none")
            except requests.RequestException as error:
                key = type(error).__name__
                cache_state = "error"
            elapsed = time.perf_counter() - started
            with lock:
                latencies.append(elapsed)
                statuses[key] = statuses.get(key, 0) + 1
                cache[cache_state] = cache.get(cache_state, 0) + 1

    step_start = time.perf_counter()
    with ThreadPoolExecutor(max_workers=concurrency) as pool:
        for offset in range(concurrency):
            pool.submit(worker, offset)
    wall = time.perf_counter() - step_start
    total = len(latencies)
    ok = statuses.get("200", 0)
    return {
        "concurrency": concurrency,
        "seconds": round(wall, 2),
        "requests": total,
        "requests_per_second": round(total / wall, 1) if wall else 0.0,
        "success_ratio": round(ok / total, 4) if total else 0.0,
        "latency_ms": {
            "p50": round(percentile(latencies, 0.50) * 1000, 1),
            "p95": round(percentile(latencies, 0.95) * 1000, 1),
            "p99": round(percentile(latencies, 0.99) * 1000, 1),
            "mean": round(statistics.fmean(latencies) * 1000, 1) if latencies else 0.0,
        },
        "statuses": statuses,
        "cache": cache,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--base", required=True, help="Loopback or private-IP origin, e.g. http://127.0.0.1:8890")
    parser.add_argument("--paths", nargs="+", default=["/"], help="Same-origin paths to cycle through")
    parser.add_argument("--steps", nargs="+", type=int, default=[1, 5, 10, 25], help="Concurrency per step")
    parser.add_argument("--seconds", type=float, default=20.0, help="Duration of each step")
    parser.add_argument("--timeout", type=float, default=10.0, help="Per-request timeout in seconds")
    parser.add_argument("--bypass-cache", action="store_true", help="Add a unique query so every request reaches PHP")
    parser.add_argument("--output", help="Write the JSON result here as well as to stdout")
    args = parser.parse_args(argv)

    base = require_private_target(args.base)
    for path in args.paths:
        if not path.startswith("/") or path.startswith("//"):
            parser.error(f"Path must be same-origin and start with a single '/': {path!r}")
    if any(step < 1 or step > 500 for step in args.steps) or not 1 <= args.seconds <= 600:
        parser.error("Steps must be 1-500 workers and each step 1-600 seconds")

    result = {
        "target": base,
        "paths": args.paths,
        "bypass_cache": args.bypass_cache,
        "started_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "steps": [
            run_step(base, args.paths, step, args.seconds, args.bypass_cache, args.timeout) for step in args.steps
        ],
    }
    text = json.dumps(result, indent=2)
    print(text)
    if args.output:
        with open(args.output, "w", encoding="utf-8") as handle:
            handle.write(text + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
