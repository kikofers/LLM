import json
from typing import Any, List, Dict, Tuple, Optional


def _strip_code_fences(text: str) -> str:
    t = text.strip()
    if "```" not in t:
        return t
    parts = t.split("```")

    candidates = []
    for p in parts:
        p2 = p.strip()
        if not p2:
            continue
        if p2.lower().startswith("json"):
            p2 = p2[4:].strip()
        candidates.append(p2)
    return max(candidates, key=len) if candidates else t


def _extract_first_json_array(text: str) -> Optional[str]:
    s = text
    start = s.find("[")
    if start == -1:
        return None

    in_str = False
    esc = False
    depth = 0
    for i in range(start, len(s)):
        ch = s[i]
        if in_str:
            if esc:
                esc = False
            elif ch == "\\":
                esc = True
            elif ch == '"':
                in_str = False
            continue
        else:
            if ch == '"':
                in_str = True
                continue
            if ch == "[":
                depth += 1
            elif ch == "]":
                depth -= 1
                if depth == 0:
                    return s[start : i + 1]
    return None


def parse_model_outputs(raw_text: str) -> Tuple[List[Dict[str, Any]], Optional[str]]:
    if not raw_text or not raw_text.strip():
        return [], "empty_response"

    t = _strip_code_fences(raw_text)

    try:
        obj = json.loads(t)
        if isinstance(obj, list):
            return obj, None
        return [], "json_not_array"
    except Exception:
        pass

    arr = _extract_first_json_array(t)
    if arr is None:
        return [], "no_json_array_found"

    try:
        obj = json.loads(arr)
        if isinstance(obj, list):
            return obj, None
        return [], "extracted_json_not_array"
    except Exception:
        return [], "json_parse_failed"
