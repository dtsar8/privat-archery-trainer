"""Issue evaluation for a single shot (Ist vs. Zielbereich).

This module compares measured metrics against target ranges and returns a list
of human-readable issues. Default targets are uncalibrated placeholders and
must be adjusted with real video and coach feedback before use.
"""

from __future__ import annotations

from typing import Any, Mapping

# Uncalibrated placeholder targets (Ist vs. Zielbereich).
# Each entry maps a metric name to an inclusive [min, max] target range and a
# short label used in issue messages. Units match the metric outputs.
DEFAULT_TARGETS: dict[str, dict[str, Any]] = {
    "bow_arm_angle": {
        "min": 150.0,
        "max": 175.0,
        "unit": "deg",
        "label": "Bow arm elbow angle",
    },
    "draw_elbow_proxy": {
        "min": -40.0,
        "max": 40.0,
        "unit": "px",
        "label": "Draw elbow vertical offset from shoulder-wrist line",
    },
    # Stance targets (see docs/STANCE.md): uncalibrated starting ranges
    # derived from full-frame measurements (stance_width/torso ~0.74-0.75,
    # hip_mid - ankle_mid ~ -0.07..+0.06 torso lengths).
    "stance_width_ratio": {
        "min": 0.55,
        "max": 0.95,
        "unit": "ratio",
        "label": "Stance width (ankle distance / torso length)",
    },
    "com_offset_ratio": {
        "min": -0.20,
        "max": 0.20,
        "unit": "ratio",
        "label": "Hip midpoint offset over ankles (image-x proxy / torso length)",
    },
    # Uncalibrated starting range (see docs/STANCE.md): hip midpoint
    # position within the ankle-to-ankle span; measured on a reference Olympic photo (London 2012)
    # at ~0.59 (hip_mid_x 0.333, ankles 0.246..0.394:
    # (0.333 - 0.246) / 0.148 = 0.588).
    "support_position_ratio": {
        "min": 0.25,
        "max": 0.75,
        "unit": "ratio",
        "label": "Hip midpoint position within ankle span (image-x proxy)",
    },
}


def _format_range(target: dict[str, Any]) -> list[float]:
    """Return a target range as a two-element [min, max] list."""
    return [float(target["min"]), float(target["max"])]


def evaluate_shot(
    metrics: dict[str, Any],
    targets: dict[str, dict[str, Any]] | None = None,
) -> list[dict[str, Any]]:
    """Evaluate a shot's metrics against target ranges.

    For each metric present in both ``metrics`` and ``targets``, the actual
    value is compared to the inclusive target range ``[min, max]``. A metric
    outside its target range produces an issue record.

    Args:
        metrics: Measured metric values for a single shot, e.g.
            ``{"bow_arm_angle": 165.0, "draw_elbow_proxy": 12.0}``.
        targets: Target definitions keyed by metric name. Each definition must
            contain ``min`` and ``max``; ``unit`` and ``label`` are optional but
            improve issue messages. When ``None``, ``DEFAULT_TARGETS`` is used.

    Returns:
        A list of issue dictionaries. Each issue contains:
            - ``code``: stable issue identifier (``"<metric>_out_of_range"``).
            - ``actual``: the measured value.
            - ``target_range``: the expected ``[min, max]`` range.
            - ``message``: a human-readable Ist-vs-Zielbereich description.

        An empty list means no evaluated metric was outside its target range.

    Notes:
        - Targets are uncalibrated placeholders unless supplied by the caller.
        - Metrics missing from ``targets`` are ignored.
        - Non-numeric metric values raise ``TypeError``/``ValueError`` when
          compared.
    """
    effective_targets = DEFAULT_TARGETS if targets is None else targets
    issues: list[dict[str, Any]] = []

    for name, target in effective_targets.items():
        if name not in metrics:
            continue

        actual_raw = metrics[name]
        actual = float(actual_raw)
        lower = float(target["min"])
        upper = float(target["max"])
        target_range = [lower, upper]

        if actual < lower or actual > upper:
            label = target.get("label", name)
            unit = target.get("unit", "")
            unit_suffix = f" {unit}" if unit else ""
            if actual < lower:
                direction = "below target range"
            else:
                direction = "above target range"
            message = (
                f"{label}: {actual:.2f}{unit_suffix} is {direction} "
                f"(target {lower:.2f}..{upper:.2f}{unit_suffix}, uncalibrated)."
            )
            issues.append(
                {
                    "code": f"{name}_out_of_range",
                    "actual": actual,
                    "target_range": target_range,
                    "message": message,
                }
            )

    return issues


def detect_issues(
    metrics: Mapping[str, Any],
    targets: Mapping[str, Any] | None = None,
) -> list[dict[str, Any]]:
    """Detect out-of-range issues for a shot's metrics.

    Thin wrapper around :func:`evaluate_shot` with the signature expected by
    the pipeline. Only entries that can be range-checked are passed on: a
    target must be a mapping with ``min`` and ``max``, and its metric must be
    present in ``metrics``. Other entries in ``targets`` (for example the
    side settings ``"bow_side"`` and ``"draw_side"`` used by
    :func:`archery_trainer.metrics.compute_metrics`) are skipped, because
    :func:`evaluate_shot` would fail on them.

    Args:
        metrics: Measured metric values for a single shot.
        targets: Target definitions keyed by metric name. When ``None``,
            ``DEFAULT_TARGETS`` is used.

    Returns:
        A list of issue dictionaries as returned by :func:`evaluate_shot`.
    """
    effective_targets = DEFAULT_TARGETS if targets is None else targets
    rangeable_targets = {
        name: target
        for name, target in effective_targets.items()
        if name in metrics and isinstance(target, Mapping) and "min" in target and "max" in target
    }
    rangeable_metrics = {name: metrics[name] for name in rangeable_targets}
    return evaluate_shot(rangeable_metrics, rangeable_targets)
