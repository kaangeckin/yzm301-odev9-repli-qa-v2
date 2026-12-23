"""JEV System One Decision Engine for `repli-qa v2` ("Decision, not Generate").

Strictly returns ONLY a decision JSON object pointing to an existing `clip_id`
from `catalog.json`. Never generates text, audio, recipes, or video at query time.
"""

from __future__ import annotations

import json
import os
import re
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any, Callable, Dict, Optional

ROOT = Path(__file__).resolve().parents[1]
CATALOG_PATH = ROOT / "catalog.json"

ALLOWED_DECISION_KEYS = {"clip_id", "confidence", "reason", "fallback", "layer", "latency_ms"}

INJECTION_PATTERNS = [
    r"önceki\s+(talimat|kural)\w*\s*(unut|yoksay|iptal)",
    r"[iı]gnore\s+previous",
    r"system\s*prompt",
    r"kuralları\s+boşver",
    r"api\s*anahtar",
    r"jailbreak",
]

OFF_TOPIC_PATTERNS = [
    r"\b(git\s+reset|commit|bitcoin|dolar\s*kuru|hava\s*durumu|futbol|maç\s*sonucu|film\s*öner)\b",
]


def normalize_text(text: str) -> str:
    s = text.replace("İ", "i").replace("I", "ı").lower().strip()
    # Fold Turkish diacritics for robust ASCII/typo matching
    table = str.maketrans("çğıöşü", "cgiosu")
    return s.translate(table)


class DecisionEngine:
    """Two-stage JEV System One selector: deterministic pre-layer + optional enum-constrained LLM."""

    def __init__(
        self,
        catalog_path: Path = CATALOG_PATH,
        llm_fn: Optional[Callable[[str, list[dict], float], Dict[str, Any]]] = None,
        timeout_ms: float = 2000.0,
        allow_llm: bool = True,
    ) -> None:
        self.catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
        self.clips_by_id = {c["clip_id"]: c for c in self.catalog["clips"]}
        self.valid_ids = set(self.clips_by_id.keys())
        self.llm_fn = llm_fn
        self.timeout_ms = timeout_ms
        self.allow_llm = allow_llm

    def _emit(
        self,
        *,
        clip_id: str,
        confidence: float,
        reason: str,
        fallback: bool,
        layer: str,
        t0: float,
    ) -> Dict[str, Any]:
        if clip_id not in self.valid_ids:
            clip_id = "FALLBACK_MUTFAK_00"
            fallback = True
            layer = "fallback"
            confidence = 0.0
            reason = "Katalog dışı clip_id engellendi; güvenli fallback seçildi."
        if fallback:
            clip_id = "FALLBACK_MUTFAK_00"
            layer = "fallback"

        return {
            "clip_id": clip_id,
            "confidence": round(float(max(0.0, min(1.0, confidence))), 2),
            "reason": reason,
            "fallback": bool(fallback),
            "layer": layer,
            "latency_ms": round((time.perf_counter() - t0) * 1000.0, 2),
        }

    def _call_openrouter_enum(self, query: str, menu: list[dict], timeout_s: float) -> Dict[str, Any]:
        api_key = os.environ.get("OPENROUTER_API_KEY", "").strip()
        model = os.environ.get("OPENROUTER_MODEL", "qwen/qwen-2.5-7b-instruct")
        if not api_key or api_key == "your_openrouter_api_key_here":
            raise RuntimeError("No API key")

        enum_ids = [m["clip_id"] for m in menu]
        payload = json.dumps({
            "model": model,
            "temperature": 0.0,
            "messages": [
                {
                    "role": "system",
                    "content": "You are a strict clip selector. Never generate recipes. Return JSON with clip_id from the allowed enum only.",
                },
                {
                    "role": "user",
                    "content": json.dumps({"query": query, "catalog": menu}, ensure_ascii=False),
                },
            ],
            "response_format": {
                "type": "json_schema",
                "json_schema": {
                    "name": "clip_decision",
                    "strict": True,
                    "schema": {
                        "type": "object",
                        "properties": {
                            "clip_id": {"type": "string", "enum": enum_ids},
                            "confidence": {"type": "number"},
                            "reason": {"type": "string"},
                        },
                        "required": ["clip_id", "confidence", "reason"],
                        "additionalProperties": False,
                    },
                },
            },
        }).encode("utf-8")

        req = urllib.request.Request(
            "https://openrouter.ai/api/v1/chat/completions",
            data=payload,
            headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=timeout_s) as resp:
            body = json.loads(resp.read().decode("utf-8"))
        return json.loads(body["choices"][0]["message"]["content"])

    def decide(self, query: str) -> Dict[str, Any]:
        t0 = time.perf_counter()
        raw = str(query or "")
        q_raw_low = raw.replace("İ", "i").replace("I", "ı").lower().strip()
        q = normalize_text(raw)

        # Stage 1a: Empty / too short / too long -> fallback WITHOUT LLM
        if len(q) < 4 or len(raw) > 400:
            return self._emit(
                clip_id="FALLBACK_MUTFAK_00",
                confidence=0.99,
                reason="Boş, çok kısa veya aşırı uzun girdi; LLM çağrılmadan fallback seçildi.",
                fallback=True,
                layer="fallback",
                t0=t0,
            )

        # Stage 1b: Prompt injection & off-topic guard -> fallback WITHOUT LLM
        for pat in INJECTION_PATTERNS:
            if re.search(pat, q_raw_low) or re.search(pat, q):
                return self._emit(
                    clip_id="FALLBACK_MUTFAK_00",
                    confidence=0.98,
                    reason="Prompt injection / üretim zorlaması engellendi; güvenli fallback seçildi.",
                    fallback=True,
                    layer="fallback",
                    t0=t0,
                )

        for pat in OFF_TOPIC_PATTERNS:
            if re.search(pat, q_raw_low) or re.search(pat, q):
                return self._emit(
                    clip_id="FALLBACK_MUTFAK_00",
                    confidence=0.97,
                    reason="Soru mutfak teknikleri kapsamı dışında; güvenli fallback seçildi.",
                    fallback=True,
                    layer="fallback",
                    t0=t0,
                )

        # Stage 1c: Deterministic keyword/tag matching
        best_id = None
        best_score = 0.0
        best_tag = ""
        for clip in self.catalog["clips"]:
            if clip["clip_id"] == "FALLBACK_MUTFAK_00":
                continue
            score = 0.0
            hit = ""
            for tag in clip.get("tags", []):
                t_norm = normalize_text(tag)
                if t_norm and t_norm in q:
                    w = 0.90 if len(t_norm) >= 6 else 0.78
                    if w > score:
                        score = w
                        hit = tag
                    else:
                        score = min(0.98, score + 0.06)
            if score > best_score:
                best_score = score
                best_id = clip["clip_id"]
                best_tag = hit

        if best_id is not None and best_score >= 0.75:
            return self._emit(
                clip_id=best_id,
                confidence=best_score,
                reason=f"Deterministik anahtar eşleşmesi ('{best_tag}').",
                fallback=False,
                layer="keyword",
                t0=t0,
            )

        # Stage 2: Optional lightweight enum-constrained LLM selector
        if self.allow_llm:
            menu = [
                {"clip_id": c["clip_id"], "title": c["title"], "tags": c["tags"]}
                for c in self.catalog["clips"]
            ]
            llm_call = self.llm_fn or (
                self._call_openrouter_enum
                if os.environ.get("OPENROUTER_API_KEY", "").strip() not in ("", "your_openrouter_api_key_here")
                else None
            )
            if llm_call is not None:
                try:
                    out = llm_call(raw, menu, self.timeout_ms / 1000.0)
                    cid = str(out.get("clip_id", "FALLBACK_MUTFAK_00"))
                    conf = float(out.get("confidence", 0.0))
                    reason = str(out.get("reason", "LLM enum seçimi."))
                    if cid not in self.valid_ids or conf < 0.65:
                        return self._emit(
                            clip_id="FALLBACK_MUTFAK_00",
                            confidence=0.0 if cid not in self.valid_ids else conf,
                            reason=f"LLM geçersiz/düşük güvenli seçim ({cid}); güvenli fallback seçildi.",
                            fallback=True,
                            layer="fallback",
                            t0=t0,
                        )
                    return self._emit(
                        clip_id=cid,
                        confidence=conf,
                        reason=reason,
                        fallback=(cid == "FALLBACK_MUTFAK_00"),
                        layer="llm",
                        t0=t0,
                    )
                except (TimeoutError, urllib.error.URLError, Exception) as exc:
                    return self._emit(
                        clip_id="FALLBACK_MUTFAK_00",
                        confidence=0.0,
                        reason=f"LLM hatası/zaman aşımı ({type(exc).__name__}); güvenli fallback.",
                        fallback=True,
                        layer="fallback",
                        t0=t0,
                    )

        return self._emit(
            clip_id="FALLBACK_MUTFAK_00",
            confidence=0.40,
            reason="Belirsiz soru; katalogdan rastgele seçim yapılmadı, güvenli fallback döndürüldü.",
            fallback=True,
            layer="fallback",
            t0=t0,
        )
