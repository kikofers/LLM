import json
import time
from pathlib import Path
from typing import Any, Dict, List, Tuple, Optional

from openai import OpenAI

from config import BASE_URL, MODEL_NAME, API_KEY, TEMPERATURE, MAX_TOKENS


def _safe_model_dump(obj: Any) -> Dict[str, Any]:
    if hasattr(obj, "model_dump"):
        return obj.model_dump()
    try:
        return json.loads(str(obj))
    except Exception:
        return {"repr": repr(obj)}

class LMStudioClient:
    def __init__(self):
        self.client = OpenAI(base_url=BASE_URL, api_key=API_KEY)

    def chat(
        self,
        system_prompt: str,
        user_payload: Dict[str, Any],
        max_tokens: int = MAX_TOKENS,
        temperature: float = TEMPERATURE,
        debug: bool = False,
    ) -> Tuple[str, str, float, Dict[str, Any]]:

        user_text = json.dumps(user_payload, ensure_ascii=False)

        t0 = time.perf_counter()
        resp = self.client.chat.completions.create(
            model=MODEL_NAME,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_text},
            ],
            temperature=temperature,
            max_tokens=max_tokens,
        )
        choice0 = resp.choices[0]
        msg = choice0.message

        if debug:
            print("finish_reason:", getattr(choice0, "finish_reason", None))
            print("content length:", len(getattr(msg, "content", "") or ""))
            print("has reasoning attr:", hasattr(msg, "reasoning"))
            if hasattr(msg, "reasoning"):
                r = getattr(msg, "reasoning")
                print("reasoning type:", type(r))
                print("reasoning length:", len(r or ""))
                print("reasoning head:", (r or "")[:200])

        dt = time.perf_counter() - t0

        choice0 = resp.choices[0]
        msg = choice0.message

        content = (getattr(msg, "content", None) or "")
        finish_reason = (getattr(choice0, "finish_reason", None) or "")

        reasoning = ""
        if hasattr(msg, "reasoning"):
            reasoning = getattr(msg, "reasoning") or ""

        return content, finish_reason, dt, _safe_model_dump(resp), reasoning

    def call_with_prompt(
        self,
        model_name: str,
        system_prompt: str,
        user_payload: dict,
        temperature: float,
        max_tokens: int,
        use_structured_output: bool = False,
        response_format: dict | None = None,
    ):
        import time, json
        t0 = time.perf_counter()
        resp = self.client.chat.completions.create(
            model=model_name,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": json.dumps(user_payload, ensure_ascii=False)},
            ],
            temperature=temperature,
            max_tokens=max_tokens,
            **({"response_format": response_format} if (use_structured_output and response_format) else {}),
        )
        dt = time.perf_counter() - t0
        raw = resp.choices[0].message.content or ""
        finish_reason = getattr(resp.choices[0], "finish_reason", None)
        return raw, int(dt * 1000), finish_reason

    def call_anagram(
        self,
        system_prompt: str,
        user_payload: dict,
        temperature: float = TEMPERATURE,
        max_tokens: int = MAX_TOKENS,
    ) -> Tuple[str, str, int]:

        t0 = time.perf_counter()
        resp = self.client.chat.completions.create(
            model=MODEL_NAME,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": json.dumps(user_payload, ensure_ascii=False)},
            ],
            temperature=temperature,
            max_tokens=max_tokens,
        )
        dt_ms = int((time.perf_counter() - t0) * 1000)
        
        raw_content = resp.choices[0].message.content or ""
        finish_reason = getattr(resp.choices[0], "finish_reason", None) or ""
        
        return raw_content, finish_reason, dt_ms

    @staticmethod
    def dump_failure(out_dir: Path, round_id: int, payload: Dict[str, Any], full_resp: Dict[str, Any]) -> None:
        out_dir.mkdir(parents=True, exist_ok=True)
        p = out_dir / f"failure_round_{round_id}.json"
        with open(p, "w", encoding="utf-8") as f:
            json.dump({"round_id": round_id, "payload": payload, "response": full_resp}, f, ensure_ascii=False, indent=2)
