"""Metric validation utilities for PDP v2 MVP."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional


@dataclass
class ThresholdResult:
    metric: str
    observed: float
    target: float
    comparator: str
    passed: bool
    source: str


@dataclass
class ValidationReport:
    passed: bool
    status: str
    thresholds_checked: List[ThresholdResult]


class PDPMetricsValidator:
    """Validates run metrics against thresholds from committed target config."""

    def __init__(self, targets_path: Optional[Path] = None):
        base_dir = Path(__file__).resolve().parents[1]
        self.targets_path = targets_path or (base_dir / "config" / "targets.yaml")
        self.enhancements_path = base_dir / "config" / "enhancement_status.yaml"
        self.targets = self._load_json_yaml(self.targets_path)

    @staticmethod
    def _load_json_yaml(path: Path) -> Dict[str, Any]:
        raw = path.read_text(encoding="utf-8").strip()
        return json.loads(raw)

    def evaluate(self, run_metrics: Dict[str, float]) -> ValidationReport:
        """Evaluate runtime metrics against min/max targets from the config."""
        checks: List[ThresholdResult] = []

        for metric_cfg in self.targets.get("validation_metrics", []):
            name = metric_cfg["name"]
            comparator = metric_cfg["comparator"]
            target = float(metric_cfg["target"])
            observed = float(run_metrics.get(name, 0.0))

            if comparator == "min":
                passed = observed >= target
                cmp_symbol = ">="
            elif comparator == "max":
                passed = observed <= target
                cmp_symbol = "<="
            else:
                passed = False
                cmp_symbol = "?"

            checks.append(
                ThresholdResult(
                    metric=name,
                    observed=observed,
                    target=target,
                    comparator=cmp_symbol,
                    passed=passed,
                    source=str(metric_cfg.get("source", "targets.yaml")),
                )
            )

        overall = all(item.passed for item in checks)
        return ValidationReport(
            passed=overall,
            status="pass" if overall else "fail",
            thresholds_checked=checks,
        )

    def get_optimization_targets(self) -> Dict[str, float]:
        return {
            key: float(value)
            for key, value in self.targets.get("optimization_targets", {}).items()
        }

    def get_constants(self) -> Dict[str, float]:
        return {
            key: float(value)
            for key, value in self.targets.get("constants", {}).items()
        }

    def get_enhancement_status(self) -> List[Dict[str, str]]:
        data = self._load_json_yaml(self.enhancements_path)
        return [dict(item) for item in data.get("enhancements", [])]
