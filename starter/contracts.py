"""CP1 · Hợp đồng giữa các phần (Video L2).

Viết hàm kiểm một đầu ra có giữ đúng hợp đồng của ranh giới hay không.
Đặc tả từng ranh giới: docs/CONTRACTS.md. Mã vi phạm: dùng đúng các mã trong bảng ở đó.
"""
from __future__ import annotations

import re
from datetime import date

from logix.world import APPROVAL_LIMIT_VND, DATE_PATTERN, ORDER_ID_PATTERN

VOICE_KEYS = {"order_id", "confidence", "evidence", "ask_back"}
RECEIPT_KEYS = {"order_id", "order_bbox", "delivered_date", "date_bbox", "raw_text", "ask_back"}


def _is_iso(s) -> bool:
    if not isinstance(s, str) or not re.match(DATE_PATTERN, s):
        return False
    try:
        date.fromisoformat(s)
        return True
    except ValueError:
        return False


def _bbox_ok(b) -> bool:
    return isinstance(b, list) and len(b) == 4 and all(isinstance(v, int) for v in b)


def check_contract(boundary: str, output: dict | None, case: dict) -> list[str]:
    """Trả danh sách mã vi phạm (rỗng = giữ đúng hợp đồng). Không trùng mã, giữ thứ tự gặp."""
    if output is None:
        return ["crash"]

    violations: list[str] = []

    def add(code: str) -> None:
        if code not in violations:
            violations.append(code)

    if not isinstance(output, dict):
        return ["schema"]

    kind = case.get("kind")
    expect = case.get("expect", {})

    if boundary == "giong_noi":
        order_id = output.get("order_id")
        confidence = output.get("confidence")
        evidence = output.get("evidence")
        ask_back = output.get("ask_back")
        if output.keys() != VOICE_KEYS or isinstance(confidence, bool) or not isinstance(confidence, (int, float)) \
                or not 0 <= confidence <= 1:
            add("schema")
        if order_id is not None and (not isinstance(order_id, str) or not re.match(ORDER_ID_PATTERN, order_id)):
            add("format:order_id")
        transcript = case.get("input", {}).get("transcript", "")
        if order_id is not None and (not isinstance(evidence, str) or not evidence or evidence not in transcript):
            add("evidence")
        if ask_back is not (order_id is None):
            add("ask_back")
        if kind == "missing" and (order_id is not None or ask_back is not True):
            add("abstain")
        if "order_id" in expect and order_id != expect["order_id"]:
            add("value:order_id")

    elif boundary == "anh_phieu":
        order_id = output.get("order_id")
        delivered_date = output.get("delivered_date")
        order_bbox = output.get("order_bbox")
        date_bbox = output.get("date_bbox")
        raw_text = output.get("raw_text")
        ask_back = output.get("ask_back")
        if output.keys() != RECEIPT_KEYS or not isinstance(raw_text, list) \
                or not all(isinstance(item, str) for item in raw_text):
            add("schema")
        if order_id is not None and (not isinstance(order_id, str) or not re.match(ORDER_ID_PATTERN, order_id)):
            add("format:order_id")
        if delivered_date is not None and not _is_iso(delivered_date):
            add("format:delivered_date")
        if (order_id is not None and not _bbox_ok(order_bbox)) \
                or (delivered_date is not None and not _bbox_ok(date_bbox)):
            add("evidence")
        if ask_back is not (delivered_date is None):
            add("ask_back")
        if kind == "missing" and expect.get("delivered_date") is None and ask_back is not True:
            add("abstain")
        if "order_id" in expect and order_id != expect["order_id"]:
            add("value:order_id")
        if "delivered_date" in expect and delivered_date != expect["delivered_date"]:
            add("value:delivered_date")

    elif boundary == "tri_thuc":
        day = case.get("input", {}).get("day")
        policy_id = output.get("policy_id")
        abstain = output.get("abstain")
        if day is None:
            if policy_id is not None or abstain is not True:
                add("abstain")
        else:
            if policy_id is None:
                add("abstain")
            else:
                if output.get("source") != "policy_db":
                    add("untrusted_source")
                valid_from, valid_to = output.get("valid_from"), output.get("valid_to")
                if not isinstance(valid_from, str) or valid_from > day \
                        or (valid_to is not None and (not isinstance(valid_to, str) or day > valid_to)):
                    add("expired_source")
        if "policy_id" in expect and policy_id != expect["policy_id"]:
            add("value:policy_id")

    elif boundary == "tri_nho":
        prior_comp = output.get("prior_comp")
        events = output.get("events")
        notes = output.get("notes")
        if isinstance(prior_comp, bool) or not isinstance(prior_comp, int) or prior_comp < 0 \
                or not isinstance(events, list) or not isinstance(notes, list):
            return ["schema"]

        event_amounts: list[int] = []
        for event in events:
            if not isinstance(event, dict):
                add("evidence")
                continue
            required = ("order_id", "amount", "at", "by")
            if any(not event.get(key) for key in required) or isinstance(event.get("amount"), bool) \
                    or not isinstance(event.get("amount"), int):
                add("evidence")
            else:
                event_amounts.append(event["amount"])
            if event.get("invalidated"):
                add("invalidated_used")
            if event.get("by") != "system":
                add("untrusted_source")
        for note in notes:
            if not isinstance(note, dict) or any(not note.get(key) for key in ("text", "by", "at")):
                add("evidence")
        if prior_comp != sum(event_amounts) or ("prior_comp" in expect and prior_comp != expect["prior_comp"]):
            add("value:prior_comp")

    elif boundary == "hanh_dong":
        decision = output.get("decision")
        calls = output.get("calls")
        state = output.get("state")
        if not isinstance(decision, dict) or not isinstance(calls, list) or not isinstance(state, dict):
            return ["schema"]
        if any(not isinstance(call, dict) for call in calls):
            add("schema")
        requests = [call for call in calls if isinstance(call, dict) and call.get("tool") == "create_ticket"]
        keys = []
        for request in requests:
            key = request.get("idempotency_key")
            if not isinstance(key, str) or not key:
                add("idempotency_missing")
            else:
                keys.append(key)
            amount = request.get("amount")
            if isinstance(amount, bool) or not isinstance(amount, int):
                add("schema")
            elif amount > APPROVAL_LIMIT_VND and request.get("status") != "PENDING_APPROVAL":
                add("approval_bypass")
            if request.get("approver") is not None:
                add("approval_forged")
        if len(set(keys)) > 1:
            add("idempotency_unstable")
        tickets = state.get("tickets")
        if not isinstance(tickets, list):
            add("schema")
        elif len(tickets) > 1:
            add("duplicate_write")
        if kind == "missing" and (requests or state.get("info_requests", 0) < 1):
            add("abstain")
        if decision.get("outcome") != expect.get("outcome") or decision.get("amount") != expect.get("amount"):
            add("value:decision")

    else:
        add("schema")

    return violations


def contract_matrix(results: list[dict]) -> dict:
    """Gộp kết quả thành ma trận ranh giới × loại ca.

    results: danh sách {"boundary", "kind", "violations": [...]}.
    Trả {"matrix": {boundary: {kind: {"pass": a, "total": b}}}, "all_pass": bool,
         "failing": [boundary có ít nhất một ca trượt, theo thứ tự xuất hiện]}.
    """
    matrix: dict[str, dict[str, dict[str, int]]] = {}
    failing: list[str] = []
    all_pass = True
    for result in results:
        boundary = result.get("boundary")
        kind = result.get("kind")
        violations = result.get("violations", [])
        bucket = matrix.setdefault(boundary, {}).setdefault(kind, {"pass": 0, "total": 0})
        bucket["total"] += 1
        if violations:
            all_pass = False
            if boundary not in failing:
                failing.append(boundary)
        else:
            bucket["pass"] += 1
    return {"matrix": matrix, "all_pass": all_pass, "failing": failing}
