"""Giọng nói → lõi: chuẩn hoá mã đơn từ transcript (Ngày 26)."""
from __future__ import annotations

import re

WORD2DIGIT = {"không": "0", "linh": "0", "một": "1", "mốt": "1", "hai": "2", "ba": "3", "bốn": "4",
              "tư": "4", "năm": "5", "lăm": "5", "sáu": "6", "bảy": "7", "bẩy": "7", "tám": "8", "chín": "9"}
FILLERS = {"à", "ừ", "ờ", "thì", "là", "số"}
_WRITTEN = re.compile(r"\b(dh)[\s\-]?(\d{3})\b", re.I)


def parse(transcript: str) -> dict:
    """Trả slot theo hợp đồng giong_noi (docs/CONTRACTS.md)."""
    out = {"order_id": None, "confidence": 0.0, "evidence": "", "ask_back": True}
    low = transcript.lower()
    candidates: list[tuple[int, str, float, str]] = []
    for match in _WRITTEN.finditer(transcript):
        candidates.append((match.start(), f"DH-{match.group(2)}", 0.95, match.group(0)))
    for marker in re.finditer(r"đê hát", low):
        digits: list[str] = []
        end = marker.end()
        for token in re.finditer(r"[^\s,.!?]+", low[marker.end():]):
            tok = token.group(0)
            if tok in FILLERS:                 # bỏ từ đệm
                end = marker.end() + token.end()
                continue
            if tok in WORD2DIGIT:
                digits.append(WORD2DIGIT[tok])
                end = marker.end() + token.end()
            else:
                break
            if len(digits) == 3:
                candidates.append((marker.start(), "DH-" + "".join(digits), 0.8, transcript[marker.start():end]))
                break
    if candidates:
        _, order_id, confidence, evidence = max(candidates, key=lambda candidate: candidate[0])
        out.update(order_id=order_id, confidence=confidence, evidence=evidence, ask_back=False)
    return out
