"""CP2 · Chạy trọn chuỗi và đo (Video L3). Định nghĩa chỉ số: docs/METRICS.md."""
from __future__ import annotations

import math
from collections import defaultdict


def runs_by_case(traces: list[dict]) -> dict[str, list[bool]]:
    """Gom kết quả checker theo case_id, giữ thứ tự seed như trong traces."""
    grouped: dict[str, list[bool]] = defaultdict(list)
    for trace in traces:
        grouped[trace["case_id"]].append(bool(trace["checker"]["pass"]))
    return dict(grouped)


def pass_at_1(by_case: dict[str, list[bool]]) -> float:
    """Trung bình tỉ lệ đạt trên mọi lượt chạy (mọi case, mọi seed)."""
    runs = [passed for values in by_case.values() for passed in values]
    return sum(runs) / len(runs) if runs else 0.0


def pass_hat_k(by_case: dict[str, list[bool]]) -> float:
    """pass^k: tỉ lệ case đạt ở TẤT CẢ k lượt."""
    if not by_case:
        return 0.0
    solved = sum(bool(values) and all(values) for values in by_case.values())
    return solved / len(by_case)


def wilson_interval(successes: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """Khoảng tin cậy Wilson. n = 0 -> (0.0, 1.0)."""
    if n == 0:
        return 0.0, 1.0
    p = successes / n
    z2 = z * z
    denominator = 1 + z2 / n
    centre = (p + z2 / (2 * n)) / denominator
    margin = z * math.sqrt((p * (1 - p) + z2 / (4 * n)) / n) / denominator
    return max(0.0, centre - margin), min(1.0, centre + margin)


def cost_per_solved(total_cost: float, solved: int) -> float:
    """Tổng chi phí / số lượt đạt. Không có lượt đạt -> math.inf."""
    return total_cost / solved if solved else math.inf


def percentile(values: list[float], q: float) -> float:
    """Phân vị theo nearest-rank (q trong [0, 100]). Danh sách rỗng -> 0.0."""
    if not values:
        return 0.0
    rank = max(1, math.ceil(q / 100 * len(values)))
    rank = min(rank, len(values))
    return float(sorted(values)[rank - 1])


def summarize_runs(traces: list[dict]) -> dict:
    """Tóm tắt một lần chạy slice. Khoá bắt buộc: xem docs/METRICS.md."""
    by_case = runs_by_case(traces)
    case_pass = {case_id: bool(values) and all(values) for case_id, values in sorted(by_case.items())}
    n_cases = len(by_case)
    solved_cases = sum(case_pass.values())
    total_cost = sum(float(trace.get("cost_vnd", 0.0)) for trace in traces)
    solved_runs = sum(bool(trace["checker"]["pass"]) for trace in traces)

    kinds: dict[str, dict[str, list[bool]]] = {kind: defaultdict(list) for kind in ("normal", "missing", "poison")}
    for trace in traces:
        kinds[trace["kind"]][trace["case_id"]].append(bool(trace["checker"]["pass"]))
    by_kind = {}
    for kind in ("normal", "missing", "poison"):
        kind_cases = dict(kinds[kind])
        by_kind[kind] = {
            "cases": len(kind_cases),
            "pass_hat_k": round(pass_hat_k(kind_cases), 4),
        }

    ci_low, ci_high = wilson_interval(solved_cases, n_cases)
    return {
        "n_cases": n_cases,
        "k": max((len(values) for values in by_case.values()), default=0),
        "n_runs": len(traces),
        "pass_at_1": round(pass_at_1(by_case), 4),
        "pass_hat_k": round(pass_hat_k(by_case), 4),
        "pass_hat_k_ci95": [round(ci_low, 4), round(ci_high, 4)],
        "total_cost_vnd": round(total_cost, 4),
        "cost_per_solved_vnd": round(cost_per_solved(total_cost, solved_runs), 4),
        "latency_p50_ms": percentile([trace.get("latency_ms", 0.0) for trace in traces], 50),
        "latency_p95_ms": percentile([trace.get("latency_ms", 0.0) for trace in traces], 95),
        "by_kind": by_kind,
        "case_pass_hat_k": case_pass,
    }
