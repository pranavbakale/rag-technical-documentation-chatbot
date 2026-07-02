from __future__ import annotations
import os
import logging
from typing import Iterable, List, Optional
import numpy as np

logger = logging.getLogger(__name__)

PROVIDER = os.getenv("PROVIDER", "gemini").lower()
EMB_MODEL_GEMINI = os.getenv("EMB_MODEL_GEMINI", "gemini-embedding-001")
DEFAULT_EMB_DIM = 768

_genai = None
def _get_genai():
    global _genai
    if _genai is not None:
        return _genai
    try:
        import google.generativeai as genai  # type: ignore
    except Exception as e:
        raise RuntimeError("google-generativeai is not installed. pip install google-generativeai") from e
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY not set in environment.")
    genai.configure(api_key=api_key)
    _genai = genai
    return _genai

def _gemini_embed_one(text: str, model: str) -> Optional[np.ndarray]:
    if not text or not isinstance(text, str):
        return None
    try:
        genai = _get_genai()
        resp = genai.embed_content(model=model, content=text, task_type="semantic_similarity")
        emb = None
        if isinstance(resp, dict):
            if "embedding" in resp:
                e = resp["embedding"]
                emb = e.get("values") if isinstance(e, dict) else e
        if emb is None:
            logger.warning("Unexpected embedding payload keys=%s", list(resp.keys()) if isinstance(resp, dict) else type(resp))
            return None
        return np.asarray(emb, dtype="float32")
    except Exception as e:
        logger.exception("Gemini embed failed: %s", e)
        return None

def _detect_dim(vecs: List[np.ndarray]) -> int:
    for v in vecs:
        if isinstance(v, np.ndarray) and v.ndim == 1 and v.size > 0:
            return int(v.size)
    return DEFAULT_EMB_DIM

def embed_texts(texts: Iterable[str]) -> np.ndarray:
    clean: List[str] = []
    for t in texts or []:
        if isinstance(t, str):
            tt = t.strip()
            if tt:
                clean.append(tt)
    if not clean:
        return np.zeros((0, DEFAULT_EMB_DIM), dtype="float32")

    if PROVIDER == "gemini":
        model = EMB_MODEL_GEMINI
        vecs: List[np.ndarray] = []
        for t in clean:
            v = _gemini_embed_one(t, model=model)
            if v is None:
                v = np.zeros((DEFAULT_EMB_DIM,), dtype="float32")
            vecs.append(v)
        dim = _detect_dim(vecs)
        fixed = []
        for v in vecs:
            if v.size != dim:
                vv = np.zeros((dim,), dtype="float32")
                vv[: min(dim, v.size)] = v[: min(dim, v.size)]
                fixed.append(vv)
            else:
                fixed.append(v)
        return np.vstack([v.reshape(1, -1) for v in fixed]).astype("float32")

    raise RuntimeError(f"Unsupported PROVIDER for embeddings: {PROVIDER!r}")

def embed_query(text: str) -> np.ndarray:
    if not isinstance(text, str) or not text.strip():
        return np.zeros((1, DEFAULT_EMB_DIM), dtype="float32")
    E = embed_texts([text])
    if E.ndim == 2 and E.shape[0] == 1:
        return E
    if E.size == 0:
        return np.zeros((1, DEFAULT_EMB_DIM), dtype="float32")
    return E[:1].astype("float32")
