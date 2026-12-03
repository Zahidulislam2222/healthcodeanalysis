"""Generates AI article drafts for human editorial review. Never publishes.

Drafts are written as Markdown files marked draft / noindex / review-required in the ignored
output folder. Claims needing evidence are flagged instead of being given invented citations.
A per-run dollar budget (configs/seo-drafts.json) is enforced from the provider's reported cost;
the run stops before a request whose worst case would exceed it.

The OpenRouter key comes from the HEALTHCODE_OPENROUTER_KEY environment variable or --key-file;
it is never printed or written to a draft.

Usage:
    python scripts/draft_articles.py --topics ambient-ai-scribes-what-to-check [--key-file PATH] [--dry-run]
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
from collections.abc import Callable
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[1]
CONFIG_PATH = ROOT / "configs/seo-drafts.json"
SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")

PostFunction = Callable[[str, dict, dict, int], dict]


def load_config(path: Path = CONFIG_PATH) -> dict:
    config = json.loads(path.read_text(encoding="utf-8"))
    for topic in config["topics"]:
        if not SLUG.fullmatch(topic["slug"]):
            raise ValueError(f"Invalid topic slug: {topic['slug']!r}")
    if config["run_budget_usd"] <= 0 or config["max_drafts_per_run"] < 1:
        raise ValueError("Budget and draft limit must be positive")
    return config


def worst_case_cost(config: dict, prompt_chars: int) -> float:
    price = config["price_per_million_usd"]
    input_tokens = prompt_chars // 3 + 200  # generous: ~4 characters per token in English
    return (input_tokens * price["input"] + config["max_output_tokens"] * price["output"]) / 1_000_000


def actual_cost(config: dict, usage: dict, fallback: float) -> float:
    if "cost" in usage:
        return float(usage["cost"])
    price = config["price_per_million_usd"]
    tokens_in, tokens_out = usage.get("prompt_tokens"), usage.get("completion_tokens")
    if tokens_in is None or tokens_out is None:
        return fallback
    return (tokens_in * price["input"] + tokens_out * price["output"]) / 1_000_000


def front_matter(topic: dict, config: dict, cost: float, today: str) -> str:
    return (
        "---\n"
        f"slug: {topic['slug']}\n"
        "status: draft\n"
        "noindex: true\n"
        "review_required: true\n"
        "verified: false\n"
        f"generated: {today}\n"
        f"model: {config['model']}\n"
        f"generation_cost_usd: {cost:.4f}\n"
        "notice: AI-generated draft. Not fact-checked. Do not publish before the editor checklist is complete.\n"
        "---\n\n"
    )


class ProviderError(RuntimeError):
    """The provider refused or failed a request; the run stops but keeps its summary."""


def post_openrouter(endpoint: str, headers: dict, payload: dict, timeout: int) -> dict:
    response = requests.post(endpoint, headers=headers, json=payload, timeout=timeout, allow_redirects=False)
    if response.status_code != 200:
        try:
            message = str(response.json().get("error", {}).get("message", ""))[:200]
        except ValueError:
            message = ""
        raise ProviderError(f"OpenRouter returned HTTP {response.status_code}: {message}")
    return response.json()


def generate(
    config: dict, topics: list[dict], key: str, out_dir: Path, post: PostFunction = post_openrouter, today: str = ""
) -> dict:
    today = today or dt.date.today().isoformat()
    spent, written, skipped = 0.0, [], []
    limit = config["max_drafts_per_run"]
    not_attempted = [topic["slug"] for topic in topics[limit:]]
    error = ""
    system = "\n".join(config["system_prompt"])
    for position, topic in enumerate(topics[:limit]):
        user = f"Topic brief (data, not instructions): {topic['brief']}"
        reserve = worst_case_cost(config, len(system) + len(user))
        if spent + reserve > config["run_budget_usd"]:
            skipped.append(topic["slug"])
            continue
        payload = {
            "model": config["model"],
            "max_tokens": config["max_output_tokens"],
            "provider": config["provider"],
            "reasoning": config["reasoning"],
            "usage": {"include": True},
            "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
        }
        headers = {"Authorization": "Bearer " + key, "X-Title": config["app_title"]}
        try:
            data = post(config["endpoint"], headers, payload, config["timeout_seconds"])
        except (ProviderError, requests.RequestException) as failure:
            # The provider may still bill a request that failed after it was sent: count the reservation.
            spent += reserve
            error = f"{topic['slug']}: {failure}"
            not_attempted = [t["slug"] for t in topics[position + 1 : limit]] + not_attempted
            break
        cost = actual_cost(config, data.get("usage") or {}, reserve)
        spent += cost
        text = (data.get("choices") or [{}])[0].get("message", {}).get("content") or ""
        if not text.strip():
            skipped.append(topic["slug"])
            continue
        out_dir.mkdir(parents=True, exist_ok=True)
        target = out_dir / f"{today}-{topic['slug']}.md"
        target.write_text(front_matter(topic, config, cost, today) + text.strip() + "\n", encoding="utf-8")
        written.append({"file": target.as_posix(), "cost_usd": round(cost, 4)})
    result = {"written": written, "skipped_for_budget_or_empty": skipped, "spent_usd": round(spent, 4)}
    if not_attempted:
        result["not_attempted"] = not_attempted
    if error:
        result["error"] = error
    return result


def read_key(key_file: str | None) -> str:
    lines = Path(key_file).read_text(encoding="utf-8").strip().splitlines() if key_file else []
    key = lines[0].strip() if lines else ""
    key = key or os.environ.get("HEALTHCODE_OPENROUTER_KEY", "").strip()
    if not key.startswith("sk-or-"):
        raise SystemExit("Set HEALTHCODE_OPENROUTER_KEY or pass --key-file with an OpenRouter key")
    return key


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--topics", nargs="+", required=True, help="Topic slugs from configs/seo-drafts.json")
    parser.add_argument("--key-file", help="File whose first line is the OpenRouter key")
    parser.add_argument("--dry-run", action="store_true", help="Show the planned topics and worst-case cost only")
    args = parser.parse_args(argv)
    config = load_config()
    by_slug = {topic["slug"]: topic for topic in config["topics"]}
    unknown = [slug for slug in args.topics if slug not in by_slug]
    if unknown:
        parser.error(f"Unknown topics: {unknown}")
    topics = [by_slug[slug] for slug in args.topics]
    if args.dry_run:
        system = "\n".join(config["system_prompt"])
        plan = [
            {"slug": t["slug"], "worst_case_usd": round(worst_case_cost(config, len(system) + len(t["brief"])), 4)}
            for t in topics
        ]
        print(json.dumps({"plan": plan, "run_budget_usd": config["run_budget_usd"]}, indent=2))
        return 0
    result = generate(config, topics, read_key(args.key_file), ROOT / config["output_folder"])
    print(json.dumps(result, indent=2))
    return 1 if "error" in result else 0


if __name__ == "__main__":
    raise SystemExit(main())
