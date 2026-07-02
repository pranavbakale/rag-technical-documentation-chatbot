# from __future__ import annotations
# import logging
# from typing import List, Sequence, Tuple, Any, Optional, Dict
# import numpy as np
# from .embeddings import embed_texts, embed_query, DEFAULT_EMB_DIM

# logger = logging.getLogger(__name__)

# def _get_text_and_meta(item: Any) -> tuple[str, Dict[str, Any]]:
#     if isinstance(item, str):
#         return item.strip(), {}
#     if isinstance(item, dict):
#         text = (item.get("text") or "").strip()
#         meta = {k: v for k, v in item.items() if k != "text"}
#         return text, meta
#     t = getattr(item, "text", "")
#     return (t.strip() if isinstance(t, str) else ""), {}

# def _extract_texts(corpus: Sequence[Any]) -> List[str]:
#     out: List[str] = []
#     for c in corpus or []:
#         t, _ = _get_text_and_meta(c)
#         if t:
#             out.append(t)
#     return out

# def _cosine_similarity(a: np.ndarray, b: np.ndarray, eps: float = 1e-12) -> np.ndarray:
#     def _norm(x: np.ndarray) -> np.ndarray:
#         n = np.linalg.norm(x, axis=1, keepdims=True) + eps
#         return x / n
#     return _norm(a) @ _norm(b).T

# class VectorStore:
#     def __init__(self, corpus: Optional[Sequence[Any]] = None, emb_dim: int = DEFAULT_EMB_DIM):
#         self.corpus: List[Any] = list(corpus) if corpus is not None else []
#         self.emb_dim = int(emb_dim)
#         self.E: np.ndarray = np.zeros((0, self.emb_dim), dtype="float32")
#         self.ids: List[int] = []

#     # ----- mutations -----
#     def add_documents(self, docs: Sequence[Any], rebuild: bool = True) -> None:
#         if not docs:
#             return
#         self.corpus.extend(docs)
#         if rebuild:
#             self.build()

#     def add_texts(self, texts: Sequence[str], rebuild: bool = True) -> None:
#         docs = [{"text": t} for t in texts if isinstance(t, str) and t.strip()]
#         self.add_documents(docs, rebuild=rebuild)

#     def clear(self) -> None:
#         self.corpus = []
#         self.E = np.zeros((0, self.emb_dim), dtype="float32")
#         self.ids = []

#     # ----- index -----
#     def build(self) -> None:
#         texts = _extract_texts(self.corpus)
#         if not texts:
#             logger.warning("VectorStore.build: no texts found; index will be empty.")
#             self.E = np.zeros((0, self.emb_dim), dtype="float32")
#             self.ids = []
#             return
#         E = embed_texts(texts)
#         if E.size == 0:
#             logger.warning("VectorStore.build: embeddings empty; index will be empty.")
#             self.E = np.zeros((0, self.emb_dim), dtype="float32")
#             self.ids = []
#             return
#         if E.shape[1] != self.emb_dim:
#             logger.info("VectorStore: adjusting emb_dim from %d to %d", self.emb_dim, E.shape[1])
#             self.emb_dim = int(E.shape[1])
#         self.E = E.astype("float32", copy=False)
#         self.ids = list(range(len(texts)))

#     def is_empty(self) -> bool:
#         return self.E.shape[0] == 0

#     def size(self) -> int:
#         return len(self.corpus)

#     # ----- search -----
#     def search(
#         self,
#         query: str,
#         top_k: Optional[int] = None,
#         *,
#         k: Optional[int] = None,
#         return_scores: bool = False,
#         return_text: bool = False,
#         return_meta: bool = False,
#     ):
#         kk = k if k is not None else top_k
#         kk = 4 if kk is None else int(kk)

#         if self.is_empty():
#             return []

#         q = embed_query(query)
#         if q.shape[1] != self.E.shape[1]:
#             D = self.E.shape[1]
#             qq = np.zeros((1, D), dtype="float32")
#             m = min(D, q.shape[1])
#             qq[:, :m] = q[:, :m]
#             q = qq

#         sims = _cosine_similarity(q, self.E)[0]
#         N = sims.shape[0]
#         k_eff = max(0, min(kk, N))
#         if k_eff == 0:
#             return []

#         idx = np.argpartition(-sims, k_eff - 1)[:k_eff]
#         idx_sorted = idx[np.argsort(-sims[idx])]

#         if not return_text and not return_scores and not return_meta:
#             return [self.ids[i] for i in idx_sorted]

#         out = []
#         for i in idx_sorted:
#             item = self.corpus[self.ids[i]]
#             text, meta = _get_text_and_meta(item)
#             tup = []
#             # always id first
#             tup.append(self.ids[i])
#             if return_text:
#                 tup.append(text)
#             if return_meta:
#                 tup.append(meta)
#             if return_scores:
#                 tup.append(float(sims[i]))
#             out.append(tuple(tup))
#         return out

#     # common helpers
#     def top_k(self, query: str, k: int = 4):
#         return self.search(query, k=k)

#     def top_k_with_scores(self, query: str, k: int = 4):
#         return self.search(query, k=k, return_scores=True)

#     def query(self, query: str, k: int = 4):
#         # (id, text, score)
#         return self.search(query, k=k, return_text=True, return_scores=True)














from __future__ import annotations
import logging
from typing import List, Sequence, Tuple, Any, Optional, Dict
import numpy as np
from .embeddings import embed_texts, embed_query, DEFAULT_EMB_DIM

logger = logging.getLogger(__name__)

def _get_text_and_meta(item: Any) -> tuple[str, Dict[str, Any]]:
    if isinstance(item, str):
        return item.strip(), {}
    if isinstance(item, dict):
        text = (item.get("text") or "").strip()
        meta = {k: v for k, v in item.items() if k != "text"}
        return text, meta
    t = getattr(item, "text", "")
    return (t.strip() if isinstance(t, str) else ""), {}

def _extract_texts(corpus: Sequence[Any]) -> List[str]:
    out: List[str] = []
    for c in corpus or []:
        t, _ = _get_text_and_meta(c)
        if t:
            out.append(t)
    return out

def _cosine_similarity(a: np.ndarray, b: np.ndarray, eps: float = 1e-12) -> np.ndarray:
    def _norm(x: np.ndarray) -> np.ndarray:
        n = np.linalg.norm(x, axis=1, keepdims=True) + eps
        return x / n
    return _norm(a) @ _norm(b).T

class VectorStore:
    def __init__(self, corpus: Optional[Sequence[Any]] = None, emb_dim: int = DEFAULT_EMB_DIM):
        self.corpus: List[Any] = list(corpus) if corpus is not None else []
        self.emb_dim = int(emb_dim)
        self.E: np.ndarray = np.zeros((0, self.emb_dim), dtype="float32")
        self.ids: List[int] = []

    # ----- mutations -----
    def add_documents(self, docs: Sequence[Any], rebuild: bool = True) -> None:
        if not docs:
            return
        self.corpus.extend(docs)
        if rebuild:
            self.build()

    def add_texts(self, texts: Sequence[str], rebuild: bool = True) -> None:
        docs = [{"text": t} for t in texts if isinstance(t, str) and t.strip()]
        self.add_documents(docs, rebuild=rebuild)

    def clear(self) -> None:
        self.corpus = []
        self.E = np.zeros((0, self.emb_dim), dtype="float32")
        self.ids = []

    def remove_indices(self, indices: List[int]) -> int:
        """Remove docs by current indices. Returns count removed."""
        if not indices:
            return 0
        keep = {i for i in range(len(self.corpus)) if i not in set(indices)}
        new_corpus = [self.corpus[i] for i in sorted(keep)]
        removed = len(self.corpus) - len(new_corpus)
        self.corpus = new_corpus
        self.build()  # rebuild E/ids to match
        return removed

    # ----- index -----
    def build(self) -> None:
        texts = _extract_texts(self.corpus)
        if not texts:
            logger.warning("VectorStore.build: no texts found; index will be empty.")
            self.E = np.zeros((0, self.emb_dim), dtype="float32")
            self.ids = []
            return
        E = embed_texts(texts)
        if E.size == 0:
            logger.warning("VectorStore.build: embeddings empty; index will be empty.")
            self.E = np.zeros((0, self.emb_dim), dtype="float32")
            self.ids = []
            return
        if E.shape[1] != self.emb_dim:
            logger.info("VectorStore: adjusting emb_dim from %d to %d", self.emb_dim, E.shape[1])
            self.emb_dim = int(E.shape[1])
        self.E = E.astype("float32", copy=False)
        self.ids = list(range(len(texts)))

    def is_empty(self) -> bool:
        return self.E.shape[0] == 0

    def size(self) -> int:
        return len(self.corpus)

    # ----- search -----
    def search(
        self,
        query: str,
        top_k: Optional[int] = None,
        *,
        k: Optional[int] = None,
        return_scores: bool = False,
        return_text: bool = False,
        return_meta: bool = False,
    ):
        kk = k if k is not None else top_k
        kk = 4 if kk is None else int(kk)

        if self.is_empty():
            return []

        q = embed_query(query)
        if q.shape[1] != self.E.shape[1]:
            D = self.E.shape[1]
            qq = np.zeros((1, D), dtype="float32")
            m = min(D, q.shape[1])
            qq[:, :m] = q[:, :m]
            q = qq

        sims = _cosine_similarity(q, self.E)[0]
        N = sims.shape[0]
        k_eff = max(0, min(kk, N))
        if k_eff == 0:
            return []

        idx = np.argpartition(-sims, k_eff - 1)[:k_eff]
        idx_sorted = idx[np.argsort(-sims[idx])]

        if not return_text and not return_scores and not return_meta:
            return [self.ids[i] for i in idx_sorted]

        out = []
        for i in idx_sorted:
            item = self.corpus[self.ids[i]]
            text, meta = _get_text_and_meta(item)
            tup = []
            tup.append(self.ids[i])         # id
            if return_text:
                tup.append(text)            # text
            if return_meta:
                tup.append(meta)            # meta dict
            if return_scores:
                tup.append(float(sims[i]))  # score
            out.append(tuple(tup))
        return out

    # common helpers
    def top_k(self, query: str, k: int = 4):
        return self.search(query, k=k)

    def top_k_with_scores(self, query: str, k: int = 4):
        return self.search(query, k=k, return_scores=True)

    def query(self, query: str, k: int = 4):
        # (id, text, score)
        return self.search(query, k=k, return_text=True, return_scores=True)
