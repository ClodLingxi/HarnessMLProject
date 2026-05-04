from __future__ import annotations

import hashlib
import json
import shutil
from datetime import UTC, datetime
from pathlib import Path
from typing import Any


def utc_now() -> str:
    return datetime.now(UTC).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def sha256_file(path: Path) -> str | None:
    if not path.exists() or not path.is_file():
        return None
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def append_jsonl(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(payload, sort_keys=True) + "\n")


def load_json_if_exists(path: Path) -> dict[str, Any] | None:
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def relative_to_project(project_root: Path, path: Path) -> str:
    resolved = path.resolve()
    try:
        return str(resolved.relative_to(project_root.resolve()))
    except ValueError:
        return str(resolved)


def record_final_output(
    project_root: Path,
    artifact_path: Path,
    output_summary: dict[str, Any],
    model_path: Path | None = None,
    submission_artifact_paths: list[Path] | None = None,
) -> dict[str, Any]:
    reports = project_root / "reports"
    metrics_path = reports / "local_test_metrics.json"
    artifact_sha256 = sha256_file(artifact_path)
    snapshot_path = _snapshot_artifact(project_root, artifact_path, artifact_sha256)
    submission_artifacts = [
        _artifact_record(project_root, path)
        for path in (submission_artifact_paths or [])
    ]
    record = {
        "record_type": "final_output",
        "generated_at_utc": utc_now(),
        "canonical_artifact_path": relative_to_project(project_root, artifact_path),
        "canonical_artifact_sha256": artifact_sha256,
        "artifact_path": relative_to_project(project_root, artifact_path),
        "artifact_sha256": artifact_sha256,
        "artifact_snapshot_path": (
            relative_to_project(project_root, snapshot_path) if snapshot_path else None
        ),
        "submission_artifacts": submission_artifacts,
        "primary_submission_artifact_path": (
            submission_artifacts[0]["artifact_path"] if submission_artifacts else None
        ),
        "model_path": relative_to_project(project_root, model_path) if model_path else None,
        "model_sha256": sha256_file(model_path) if model_path else None,
        "offline_metrics_path": relative_to_project(project_root, metrics_path),
        "offline_metrics": load_json_if_exists(metrics_path),
        "output_summary": output_summary,
        "online_score_status": "pending_feedback",
    }
    write_json(reports / "final_output_manifest.json", record)
    append_jsonl(reports / "final_output_history.jsonl", record)
    write_final_output_local_test_audit(project_root, record)
    return record


def write_final_output_local_test_audit(
    project_root: Path,
    final_output_record: dict[str, Any],
) -> dict[str, Any]:
    reports = project_root / "reports"
    metrics_path = reports / "local_test_metrics.json"
    metrics = load_json_if_exists(metrics_path)
    primary_metric_name, primary_metric_value = _infer_primary_metric(metrics)
    row = {
        "record_type": "final_output_local_test_link",
        "generated_at_utc": final_output_record.get("generated_at_utc"),
        "final_output": {
            "manifest_path": "reports/final_output_manifest.json",
            "history_path": "reports/final_output_history.jsonl",
            "canonical_artifact_path": final_output_record.get("canonical_artifact_path"),
            "canonical_artifact_sha256": final_output_record.get("canonical_artifact_sha256"),
            "primary_submission_artifact_path": final_output_record.get("primary_submission_artifact_path"),
            "submission_artifacts": final_output_record.get("submission_artifacts", []),
            "model_path": final_output_record.get("model_path"),
            "model_sha256": final_output_record.get("model_sha256"),
        },
        "local_test": {
            "metrics_path": relative_to_project(project_root, metrics_path),
            "metrics_sha256": sha256_file(metrics_path),
            "primary_metric_name": primary_metric_name,
            "primary_metric_value": primary_metric_value,
            "metrics": metrics,
        },
        "alignment": {
            "status": "pending_online_feedback",
            "online_score_path": "reports/latest_online_score.json",
            "notes": "Use this row to compare the submitted final_output artifact with the local_test metric snapshot.",
        },
    }
    table = load_json_if_exists(reports / "final_output_local_test_audit.json") or {}
    rows = table.get("rows")
    if not isinstance(rows, list):
        rows = []
    rows.append(row)
    table = {
        "schema_version": "harness.final_output_local_test_audit.v1",
        "audit_status": "generated",
        "updated_at_utc": utc_now(),
        "rows": rows,
    }
    write_json(reports / "final_output_local_test_audit.json", table)
    return table


def _infer_primary_metric(metrics: dict[str, Any] | None) -> tuple[str | None, Any]:
    if not isinstance(metrics, dict):
        return None, None
    explicit_name = metrics.get("primary_metric")
    if isinstance(explicit_name, str):
        explicit_value = metrics.get(explicit_name)
        if isinstance(explicit_value, (int, float)) and not isinstance(explicit_value, bool):
            return explicit_name, explicit_value
    preferred_keys = (
        "average_daily_profit",
        "score",
        "accuracy",
        "auc",
        "mae",
        "rmse",
        "loss",
        "metric",
    )
    for key in preferred_keys:
        value = metrics.get(key)
        if isinstance(value, (int, float, str)) and not isinstance(value, bool):
            return key, value
    for key, value in metrics.items():
        if isinstance(value, (int, float)) and not isinstance(value, bool):
            return str(key), value
    return None, None


def _artifact_record(project_root: Path, artifact_path: Path) -> dict[str, Any]:
    artifact_sha256 = sha256_file(artifact_path)
    snapshot_path = _snapshot_artifact(project_root, artifact_path, artifact_sha256)
    return {
        "artifact_path": relative_to_project(project_root, artifact_path),
        "artifact_sha256": artifact_sha256,
        "artifact_snapshot_path": (
            relative_to_project(project_root, snapshot_path) if snapshot_path else None
        ),
    }


def _snapshot_artifact(project_root: Path, artifact_path: Path, artifact_sha256: str | None) -> Path | None:
    if not artifact_sha256 or not artifact_path.exists() or not artifact_path.is_file():
        return None
    timestamp = utc_now().replace(":", "").replace("-", "")
    suffix = artifact_path.suffix
    snapshot_name = f"{artifact_path.stem}_{timestamp}_{artifact_sha256[:8]}{suffix}"
    snapshot_path = project_root / "reports" / "artifacts" / snapshot_name
    snapshot_path.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(artifact_path, snapshot_path)
    return snapshot_path


def record_online_score(
    project_root: Path,
    artifact_path: Path,
    metric_name: str,
    score: float,
    platform: str | None = None,
    notes: str | None = None,
) -> dict[str, Any]:
    reports = project_root / "reports"
    record = {
        "record_type": "online_score",
        "recorded_at_utc": utc_now(),
        "artifact_path": relative_to_project(project_root, artifact_path),
        "artifact_sha256": sha256_file(artifact_path),
        "metric_name": metric_name,
        "score": score,
        "platform": platform,
        "notes": notes,
    }
    write_json(reports / "latest_online_score.json", record)
    append_jsonl(reports / "online_scores.jsonl", record)
    update_final_output_local_test_audit_with_online_score(project_root, record)
    return record


def update_final_output_local_test_audit_with_online_score(
    project_root: Path,
    online_score_record: dict[str, Any],
) -> dict[str, Any] | None:
    audit_path = project_root / "reports" / "final_output_local_test_audit.json"
    table = load_json_if_exists(audit_path)
    if not isinstance(table, dict):
        return None
    rows = table.get("rows")
    if not isinstance(rows, list):
        return None
    target_hash = online_score_record.get("artifact_sha256")
    target_path = online_score_record.get("artifact_path")
    for row in rows:
        if not isinstance(row, dict):
            continue
        final_output = row.get("final_output")
        if not isinstance(final_output, dict):
            continue
        known_hashes = {
            final_output.get("canonical_artifact_sha256"),
            final_output.get("artifact_sha256"),
        }
        known_paths = {
            final_output.get("canonical_artifact_path"),
            final_output.get("artifact_path"),
            final_output.get("primary_submission_artifact_path"),
        }
        for artifact in final_output.get("submission_artifacts", []) or []:
            if isinstance(artifact, dict):
                known_hashes.add(artifact.get("artifact_sha256"))
                known_paths.add(artifact.get("artifact_path"))
        if (target_hash and target_hash in known_hashes) or (target_path and target_path in known_paths):
            alignment = row.setdefault("alignment", {})
            alignment["status"] = "online_feedback_recorded"
            alignment["online_score"] = online_score_record
            alignment["online_score_path"] = "reports/latest_online_score.json"
    table["updated_at_utc"] = utc_now()
    write_json(audit_path, table)
    return table
