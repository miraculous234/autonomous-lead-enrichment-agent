
import json
from pathlib import Path


def save_cost_report(usage_records, output_dir="outputs"):
    """Save token usage and optional cost estimates."""

    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    total_prompt = sum(
        item["prompt_tokens"] for item in usage_records
    )

    total_completion = sum(
        item["completion_tokens"] for item in usage_records
    )

    report = {
        "companies": usage_records,
        "total_prompt_tokens": total_prompt,
        "total_completion_tokens": total_completion,
        "total_tokens": total_prompt + total_completion,
        "estimated_cost_usd": None,
        "cost_note": (
            "Configure verified model pricing before estimating cost."
        )
    }

    with open(
        output_path / "cost_report.json",
        "w",
        encoding="utf-8"
    ) as file:
        json.dump(report, file, indent=4)

    return report
