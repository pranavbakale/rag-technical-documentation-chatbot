# from __future__ import annotations
# import os
# import glob
# import logging
# from typing import List, Tuple, Optional, Dict, Any

# from .vectorstore import VectorStore
# from .llm import generate

# logger = logging.getLogger(__name__)

# def _load_local_docs(dirpath: str) -> List[dict]:
#     """Load .txt/.md into [{text, source, title}]"""
#     if not os.path.isdir(dirpath):
#         return []
#     docs: List[dict] = []
#     for p in glob.glob(os.path.join(dirpath, "*")):
#         pl = p.lower()
#         if pl.endswith((".txt", ".md")):
#             try:
#                 with open(p, "r", encoding="utf-8", errors="ignore") as f:
#                     t = f.read().strip()
#                 if t:
#                     docs.append({"text": t, "source": f"file:{os.path.basename(p)}", "title": os.path.basename(p)})
#             except Exception as e:
#                 logger.warning("Failed to read %s: %s", p, e)
#     return docs

# HYDE_PROMPT = """Generate a detailed, factual paragraph that could answer the following question:
# Question: {q}
# Answer:
# """

# ANSWER_PROMPT = """You are an AI assistant. Use the following retrieved information
# to answer the question. If the answer cannot be found in the sources,
# say so politely. Cite relevant chunks when possible.

# Question:
# {q}

# Context:
# {context}

# Answer:
# """

# class RAGPipeline:
#     def __init__(self, base_docs: Optional[List[dict]] = None):
#         docs = list(base_docs or [])
#         local_dir = os.path.join(os.path.dirname(__file__), "data")
#         local_docs = _load_local_docs(local_dir)
#         if local_docs:
#             logger.info("Loaded %d local documents from %s", len(local_docs), local_dir)
#             docs.extend(local_docs)

#         self.vs = VectorStore(corpus=docs)
#         self.vs.build()

#     # ingestion
#     def add_docs(self, docs: List[dict]) -> int:
#         """Add docs [{'text', 'source', 'title'}] and rebuild index."""
#         clean = []
#         for d in docs or []:
#             if not isinstance(d, dict): 
#                 continue
#             t = (d.get("text") or "").strip()
#             if not t:
#                 continue
#             clean.append({"text": t, "source": d.get("source", "unknown"), "title": d.get("title", "Untitled")})
#         if not clean:
#             return 0
#         self.vs.add_documents(clean, rebuild=True)
#         return len(clean)

#     def reindex(self) -> None:
#         self.vs.build()

#     def retrieve(self, query: str, k: int = 4) -> List[Tuple[int, str, float]]:
#         if self.vs.is_empty():
#             return []
#         return self.vs.query(query, k=k)

#     def ask(self, question: str, k: int = 4):
#         hyde_text = generate(HYDE_PROMPT.format(q=question), temperature=0.2)
#         hits = self.retrieve(hyde_text, k=k)
#         if not hits:
#             msg = ("I apologize, but I cannot answer your question because "
#                    "no relevant information was found in the provided sources.")
#             return msg, hyde_text, []

#         # Build context + cites (with titles)
#         context_parts = []
#         cites = []
#         for i, (idx, text, score) in enumerate(hits, 1):
#             # fetch metadata
#             item = self.vs.corpus[idx]
#             source = item.get("source") if isinstance(item, dict) else None
#             title = item.get("title") if isinstance(item, dict) else None
#             label = title or source or f"doc#{idx}"
#             context_parts.append(f"[{i}] {label}\n{text}")
#             cites.append(label)
#         context = "\n\n".join(context_parts)

#         final_answer = generate(ANSWER_PROMPT.format(q=question, context=context), temperature=0.3)
#         return final_answer, hyde_text, cites














from __future__ import annotations
import os
import glob
import logging
from typing import List, Tuple, Optional, Dict

from .vectorstore import VectorStore
from .llm import generate

logger = logging.getLogger(__name__)

def _load_local_docs(dirpath: str) -> List[dict]:
    """Load .txt/.md into [{text, source, title}]"""
    if not os.path.isdir(dirpath):
        return []
    docs: List[dict] = []
    for p in glob.glob(os.path.join(dirpath, "*")):
        pl = p.lower()
        if pl.endswith((".txt", ".md")):
            try:
                with open(p, "r", encoding="utf-8", errors="ignore") as f:
                    t = f.read().strip()
                if t:
                    docs.append({"text": t, "source": f"file:{os.path.basename(p)}", "title": os.path.basename(p)})
            except Exception as e:
                logger.warning("Failed to read %s: %s", p, e)
    return docs

HYDE_PROMPT = """Generate a detailed, factual paragraph that could answer the following question:
Question: {q}
Answer:
"""

ANSWER_PROMPT = """You are an AI assistant. Use the following retrieved information
to answer the question. If the answer cannot be found in the sources,
say so politely. Cite relevant chunks when possible.

Question:
{q}

Context:
{context}

Answer:
"""

class RAGPipeline:
    def __init__(self, base_docs: Optional[List[dict]] = None):
        docs = list(base_docs or [])
        local_dir = os.path.join(os.path.dirname(__file__), "data")
        local_docs = _load_local_docs(local_dir)
        if local_docs:
            logger.info("Loaded %d local documents from %s", len(local_docs), local_dir)
            docs.extend(local_docs)

        self.vs = VectorStore(corpus=docs)
        self.vs.build()

    # ingestion
    def add_docs(self, docs: List[dict]) -> int:
        """Add docs [{'text','source','title'}] and rebuild index."""
        clean = []
        for d in docs or []:
            if not isinstance(d, dict):
                continue
            t = (d.get("text") or "").strip()
            if not t:
                continue
            clean.append({
                "text": t,
                "source": d.get("source", "unknown"),
                "title": d.get("title", "Untitled")
            })
        if not clean:
            return 0
        self.vs.add_documents(clean, rebuild=True)
        return len(clean)

    def reindex(self) -> None:
        self.vs.build()

    def list_docs(self) -> List[Dict]:
        """Return [{id, title, source, chars}] for UI listing."""
        out = []
        for i, item in enumerate(self.vs.corpus):
            if isinstance(item, dict):
                text = (item.get("text") or "")
                out.append({
                    "id": i,
                    "title": item.get("title") or f"doc#{i}",
                    "source": item.get("source") or "",
                    "chars": len(text)
                })
            else:
                s = str(item)
                out.append({"id": i, "title": f"doc#{i}", "source": "", "chars": len(s)})
        return out

    def remove_doc(self, idx: int) -> bool:
        if not (0 <= idx < len(self.vs.corpus)):
            return False
        removed = self.vs.remove_indices([idx])
        return removed > 0

    def clear_docs(self) -> None:
        self.vs.clear()

    def retrieve(self, query: str, k: int = 4) -> List[Tuple[int, str, float]]:
        if self.vs.is_empty():
            return []
        return self.vs.query(query, k=k)

    def ask(self, question: str, k: int = 4):
        hyde_text = generate(HYDE_PROMPT.format(q=question), temperature=0.2)
        hits = self.retrieve(hyde_text, k=k)
        if not hits:
            msg = ("I apologize, but I cannot answer your question because "
                   "no relevant information was found in the provided sources.")
            return msg, hyde_text, []

        context_parts = []
        cites = []
        for i, (idx, text, score) in enumerate(hits, 1):
            item = self.vs.corpus[idx]
            label = None
            if isinstance(item, dict):
                label = item.get("title") or item.get("source")
            label = label or f"doc#{idx}"
            context_parts.append(f"[{i}] {label}\n{text}")
            # For the UI, if we have a URL-like source, include it later
            cites.append(label)
        context = "\n\n".join(context_parts)

        final_answer = generate(ANSWER_PROMPT.format(q=question, context=context), temperature=0.3)
        return final_answer, hyde_text, cites
