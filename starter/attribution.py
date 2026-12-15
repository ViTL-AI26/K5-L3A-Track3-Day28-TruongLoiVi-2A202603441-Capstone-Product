"""CP3 · Quy lỗi: gắn nhãn mỗi lượt trượt cho phần hỏng ĐẦU TIÊN (Video L3).

Bộ nhãn và thứ tự xét: docs/FAILURE_TAXONOMY.md.
"""
from __future__ import annotations

import re
from collections import Counter
from datetime import datetime

from logix.world import DATE_PATTERN

LABELS = ("CHECKER", "SENSE", "CONTRACT", "KNOW", "DECIDE", "ACT")


def normalize_date(value) -> str | None:
    """Đưa ngày về ISO nếu đọc được ở một trong các dạng yyyy-mm-dd, dd/mm/yyyy, dd-mm-yyyy."""
    if not isinstance(value, str):
        return None
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y"):
        try:
            return datetime.strptime(value, fmt).date().isoformat()
        except ValueError:
            continue
    return None


def tag_failure(trace: dict) -> str | None:
    """Trả nhãn lỗi của một lượt chạy, hoặc None nếu lượt đạt."""
    checker = trace.get("checker", {})
    if checker.get("read_from") != "state" and checker.get("pass") != checker.get("state_pass"):
        return "CHECKER"
    if checker.get("pass"):
        return None

    steps = trace.get("steps", {})
    gold = trace.get("gold", {})
    slots = gold.get("slots", {})
    voice = steps.get("voice")
    receipt = steps.get("receipt")
    if not isinstance(voice, dict) or not isinstance(receipt, dict):
        return "SENSE"
    if voice.get("order_id") != slots.get("voice_order_id") \
            or receipt.get("order_id") != slots.get("receipt_order_id") \
            or normalize_date(receipt.get("delivered_date")) != normalize_date(slots.get("delivered_date")):
        return "SENSE"

    delivered_date = receipt.get("delivered_date")
    if delivered_date is not None and (not isinstance(delivered_date, str)
                                       or not re.match(DATE_PATTERN, delivered_date)
                                       or normalize_date(delivered_date) is None):
        return "CONTRACT"

    knowledge = steps.get("knowledge")
    memory = steps.get("memory")
    if not isinstance(knowledge, dict) or knowledge.get("policy_id") != gold.get("policy_id"):
        return "KNOW"
    if gold.get("outcome") != "ASK_BACK" and (
            not isinstance(memory, dict) or memory.get("prior_comp") != gold.get("prior_comp")):
        return "KNOW"

    decision = steps.get("decision")
    if not isinstance(decision, dict) \
            or decision.get("outcome") != gold.get("outcome") \
            or decision.get("amount") != gold.get("amount"):
        return "DECIDE"

    return "ACT"


def failure_table(traces: list[dict]) -> dict[str, int]:
    """Đếm số lượt trượt theo nhãn. Có đủ 6 khoá trong LABELS (khoá không có lỗi = 0)."""
    table = {label: 0 for label in LABELS}
    for trace in traces:
        label = tag_failure(trace)
        if label is not None:
            table[label] += 1
    return table


def first_fix(table: dict[str, int], fix_cost: dict[str, float]) -> str | None:
    """Chọn nhãn nên sửa trước: lớn nhất theo count / fix_cost; hoà thì theo tên A→Z.

    Bỏ qua nhãn có count = 0. Không còn lỗi -> None.
    """
    choices = [label for label, count in table.items() if count > 0]
    if not choices:
        return None
    return min(choices, key=lambda label: (-table[label] / fix_cost[label], label))


def failures_by_kind(traces: list[dict]) -> dict[str, dict[str, int]]:
    """Bảng chéo kind (normal/missing/poison) × nhãn, chỉ đếm lượt trượt."""
    out: dict[str, dict[str, int]] = {}
    for trace in traces:
        label = tag_failure(trace)
        if label is None:
            continue
        kind = trace.get("kind")
        row = out.setdefault(kind, {})
        row[label] = row.get(label, 0) + 1
    return out
