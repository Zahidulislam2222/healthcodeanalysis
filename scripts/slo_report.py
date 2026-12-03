"""Turn the Uptime probe workflow's run history into a rolling SLI report.

Every scheduled run is one sample. Success ratio = successful runs / completed runs. Missing samples
(GitHub delays, paused schedules, disabled Actions) are reported separately as monitoring gaps and
never counted as uptime. Usage:
    python scripts/slo_report.py --repo OWNER/NAME [--days 30] [--target 0.99]
Set GITHUB_TOKEN to avoid the unauthenticated API rate limit.
"""

from __future__ import annotations

import argparse
import json
import os
from datetime import UTC, datetime, timedelta

import requests

API = "https://api.github.com"
WORKFLOW_FILE = "uptime.yml"
EXPECTED_PER_HOUR = 4


def runs(repo: str, since: datetime, token: str | None) -> list[dict]:
    headers = {"Accept": "application/vnd.github+json"}
    if token:
        headers["Authorization"] = "Bearer " + token
    found: list[dict] = []
    page = 1
    while True:
        response = requests.get(
            f"{API}/repos/{repo}/actions/workflows/{WORKFLOW_FILE}/runs",
            params={"event": "schedule", "per_page": 100, "page": page, "created": f">={since:%Y-%m-%dT%H:%M:%SZ}"},
            headers=headers,
            timeout=30,
        )
        response.raise_for_status()
        batch = response.json().get("workflow_runs", [])
        found += batch
        if len(batch) < 100:
            return found
        page += 1


def report(samples: list[dict], days: int, target: float) -> dict:
    completed = [run for run in samples if run.get("status") == "completed" and run.get("conclusion") != "skipped"]
    success = sum(1 for run in completed if run.get("conclusion") == "success")
    expected = days * 24 * EXPECTED_PER_HOUR
    ratio = success / len(completed) if completed else None
    return {
        "window_days": days,
        "samples_completed": len(completed),
        "samples_successful": success,
        "samples_expected": expected,
        "monitoring_coverage": round(len(completed) / expected, 4),
        "success_ratio": None if ratio is None else round(ratio, 5),
        "target": target,
        "meets_target": None if ratio is None else ratio >= target,
        "note": "Single probe location (GitHub-hosted runners). Gaps are not counted as uptime.",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", required=True)
    parser.add_argument("--days", type=int, default=30)
    parser.add_argument("--target", type=float, default=0.99)
    args = parser.parse_args()
    since = datetime.now(UTC) - timedelta(days=args.days)
    print(json.dumps(report(runs(args.repo, since, os.environ.get("GITHUB_TOKEN")), args.days, args.target), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
