from __future__ import annotations

import csv
import json
from collections import defaultdict
from pathlib import Path


WEBSITE_DIR = Path(__file__).resolve().parent
ROOT = WEBSITE_DIR.parent
DATA_DIR = WEBSITE_DIR / "data"
CODE_EXPORT_DIR = WEBSITE_DIR / "code"
CSV_EXPORT_DIR = WEBSITE_DIR / "csv"


def read_csv(name: str) -> list[dict[str, str]]:
    path = ROOT / name
    with path.open("r", encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def read_notebook(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def maybe_float(value: str) -> float | None:
    if value is None or value == "":
        return None
    try:
        return float(value)
    except ValueError:
        return None


def summarize_mean(rows: list[dict[str, str]], group_key: str, metric_keys: list[str]) -> list[dict[str, float | str | None]]:
    buckets: dict[str, list[dict[str, str]]] = defaultdict(list)
    for row in rows:
        buckets[row[group_key]].append(row)

    summary: list[dict[str, float | str | None]] = []
    for bucket_name in sorted(buckets):
        bucket = buckets[bucket_name]
        item: dict[str, float | str | None] = {group_key: bucket_name, "count": len(bucket)}
        for metric in metric_keys:
            values = [maybe_float(row.get(metric, "")) for row in bucket]
            values = [value for value in values if value is not None]
            item[metric] = round(sum(values) / len(values), 3) if values else None
        summary.append(item)
    return summary


def build_facts(rows: list[dict[str, str]]) -> dict:
    grouped: dict[str, list[dict[str, str]]] = defaultdict(list)
    for row in rows:
        grouped[row["topic"]].append(row)

    topics = []
    for topic in sorted(grouped):
        topic_rows = sorted(grouped[topic], key=lambda item: item["fact_id"])
        topics.append(
            {
                "topic": topic,
                "count": len(topic_rows),
                "items": topic_rows,
            }
        )

    return {
        "all": rows,
        "topics": topics,
    }


def build_stories(story_rows: list[dict[str, str]], fact_rows: list[dict[str, str]]) -> dict:
    facts_by_id = {row["fact_id"]: row for row in fact_rows}
    by_condition: dict[str, list[dict[str, str]]] = defaultdict(list)

    enriched_rows = []
    for row in story_rows:
        fact = facts_by_id.get(row["fact_id"], {})
        enriched = {
            **row,
            "topic": fact.get("topic", ""),
            "district": fact.get("district", ""),
            "year": fact.get("year", ""),
            "fact_text": fact.get("fact_text", ""),
        }
        by_condition[row["condition"]].append(enriched)
        enriched_rows.append(enriched)

    conditions = []
    preferred_order = ["baseline", "child", "older", "easy_read"]
    for condition in preferred_order:
        if condition in by_condition:
            conditions.append(
                {
                    "condition": condition,
                    "count": len(by_condition[condition]),
                    "items": sorted(by_condition[condition], key=lambda item: item["fact_id"]),
                }
            )

    for condition in sorted(by_condition):
        if condition not in preferred_order:
            conditions.append(
                {
                    "condition": condition,
                    "count": len(by_condition[condition]),
                    "items": sorted(by_condition[condition], key=lambda item: item["fact_id"]),
                }
            )

    return {
        "all": enriched_rows,
        "conditions": conditions,
    }


def build_metrics(files: dict[str, list[dict[str, str]]]) -> dict:
    vcs_rows = files["vcs_scores_en.csv"]
    metrics_sections = [
        {
            "id": "vcs-summary",
            "title": "VCS Summary by Condition",
            "description": "Mean Accessibility, Information Preservation, and VCS values grouped by story condition.",
            "kind": "summary",
            "rows": summarize_mean(vcs_rows, "condition", ["A", "IP", "VCS"]),
        },
        {
            "id": "vcs-detailed",
            "title": "Detailed VCS Scores",
            "description": "Per-story VCS outputs with accessibility and information-preservation components.",
            "kind": "table",
            "rows": vcs_rows,
        },
        {
            "id": "statistical-tests",
            "title": "Statistical Tests",
            "description": "Paired tests comparing baseline against adapted conditions across the main metrics.",
            "kind": "table",
            "rows": files["statistical_tests_en.csv"],
        },
        {
            "id": "controlled-perturbation",
            "title": "Controlled Perturbation Results",
            "description": "Validation examples that contrast faithful and distorted stories.",
            "kind": "table",
            "rows": files["controlled_perturbation_results_en.csv"],
        },
        {
            "id": "multi-profile-controlled",
            "title": "Multi-profile Controlled Perturbation",
            "description": "Controlled perturbation results evaluated for each vulnerability profile.",
            "kind": "table",
            "rows": files["multi_profile_controlled_perturbation_results_en.csv"],
        },
        {
            "id": "ablation",
            "title": "Ablation Study",
            "description": "Comparison between full VCS and reduced variants.",
            "kind": "table",
            "rows": files["ablation_results_en.csv"],
        },
        {
            "id": "sensitivity",
            "title": "Sensitivity Analysis",
            "description": "Story perturbations with increasing severity and their score changes.",
            "kind": "table",
            "rows": files["sensitivity_results_en.csv"],
        },
    ]
    return {"sections": metrics_sections}


def copy_csv_exports(file_names: list[str]) -> list[dict[str, str]]:
    exports = []
    for file_name in file_names:
        source_path = ROOT / file_name
        target_path = CSV_EXPORT_DIR / file_name
        target_path.write_text(source_path.read_text(encoding="utf-8"), encoding="utf-8")
        exports.append(
            {
                "file": file_name,
                "relativePath": f"./csv/{file_name}",
            }
        )
    return exports


def build_code(notebook_paths: list[Path]) -> dict:
    notebooks = []
    for path in sorted(notebook_paths):
        notebook = read_notebook(path)
        title = ""
        for cell in notebook.get("cells", []):
            if cell.get("cell_type") == "markdown":
                text = "".join(cell.get("source", [])).strip()
                if text.startswith("#"):
                    title = text.lstrip("#").strip().splitlines()[0]
                    break
        exported_path = CODE_EXPORT_DIR / path.name
        exported_path.write_text(path.read_text(encoding="utf-8"), encoding="utf-8")
        notebooks.append(
            {
                "file": path.name,
                "title": title or path.stem,
                "relativePath": f"./code/{path.name}",
            }
        )
    return {"notebooks": notebooks}


def main() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    CODE_EXPORT_DIR.mkdir(parents=True, exist_ok=True)
    CSV_EXPORT_DIR.mkdir(parents=True, exist_ok=True)

    csv_file_names = [
        "facts_dataset_en.csv",
        "generated_stories_en.csv",
        "vcs_scores_en.csv",
        "statistical_tests_en.csv",
        "controlled_perturbation_results_en.csv",
        "multi_profile_controlled_perturbation_results_en.csv",
        "ablation_results_en.csv",
        "sensitivity_results_en.csv",
    ]

    csv_files = {name: read_csv(name) for name in csv_file_names}
    csv_exports = copy_csv_exports(csv_file_names)

    site_data = {
        "meta": {
            "title": "Civic Data Storytelling Supplementary Material",
            "description": "Interactive supplementary website for facts, stories, metrics, and code.",
        },
        "downloads": {
            "facts": [item for item in csv_exports if item["file"] == "facts_dataset_en.csv"],
            "stories": [item for item in csv_exports if item["file"] == "generated_stories_en.csv"],
            "metrics": [
                item
                for item in csv_exports
                if item["file"]
                in {
                    "vcs_scores_en.csv",
                    "statistical_tests_en.csv",
                    "controlled_perturbation_results_en.csv",
                    "multi_profile_controlled_perturbation_results_en.csv",
                    "ablation_results_en.csv",
                    "sensitivity_results_en.csv",
                }
            ],
        },
        "facts": build_facts(csv_files["facts_dataset_en.csv"]),
        "stories": build_stories(csv_files["generated_stories_en.csv"], csv_files["facts_dataset_en.csv"]),
        "metrics": build_metrics(csv_files),
        "code": build_code(list((ROOT / "code").glob("*.ipynb"))),
    }

    json_output_path = DATA_DIR / "site-data.json"
    json_output_path.write_text(json.dumps(site_data, ensure_ascii=False, indent=2), encoding="utf-8")

    js_output_path = DATA_DIR / "site-data.js"
    js_output_path.write_text(
        "window.SITE_DATA = " + json.dumps(site_data, ensure_ascii=False, indent=2) + ";\n",
        encoding="utf-8",
    )

    print(f"Saved {json_output_path}")
    print(f"Saved {js_output_path}")


if __name__ == "__main__":
    main()
