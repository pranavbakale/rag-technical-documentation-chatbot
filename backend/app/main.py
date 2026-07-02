# # app/main.py
# from pathlib import Path
# import os
# import logging

# from dotenv import load_dotenv

# # Load .env from project root (robust even when cwd varies)
# ENV_PATH = Path(__file__).resolve().parents[1] / ".env"
# load_dotenv(dotenv_path=ENV_PATH, override=True)

# from fastapi import FastAPI, Request
# from fastapi.middleware.cors import CORSMiddleware
# from fastapi.responses import JSONResponse

# from .ingest import load_texts, chunk_text
# from .rag_pipeline import RAGPipeline
# from .types import AskRequest, AskResponse

# app = FastAPI(title="SupportAI (Ollama/Gemini)")

# # CORS (wide-open for local dev; tighten in prod)
# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=["*"],  # e.g., ["http://localhost:3000"]
#     allow_methods=["*"],
#     allow_headers=["*"],
# )

# # Log key env toggles at startup
# logger = logging.getLogger("uvicorn.error")
# logger.info(
#     "ENV: PROVIDER=%s USE_RERANKER=%s RERANK_MODEL=%s",
#     os.getenv("PROVIDER"), os.getenv("USE_RERANKER"), os.getenv("RERANK_MODEL")
# )

# # Return JSON on any unhandled exception (helps curl|json.tool)
# @app.middleware("http")
# async def error_wrapper(request: Request, call_next):
#     try:
#         return await call_next(request)
#     except Exception as e:
#         logging.exception("Unhandled exception in request")
#         return JSONResponse(
#             status_code=500,
#             content={"error": "internal_server_error", "detail": str(e)},
#         )

# # Build corpus at startup
# docs_raw = load_texts()
# chunked = []
# for doc_id, text in docs_raw:
#     for i, chunk in enumerate(chunk_text(text)):
#         chunked.append((f"{doc_id}#chunk{i+1}", chunk))

# pipe = RAGPipeline(chunked)

# @app.post("/ask", response_model=AskResponse)
# def ask(req: AskRequest):
#     answer, expanded, cites = pipe.ask(req.question, k=req.k)
#     return AskResponse(answer=answer, expanded_query=expanded, cites=cites)

# @app.get("/health")
# def health():
#     return {"status": "ok"}









from __future__ import annotations
import logging
from typing import List, Optional
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from .rag_pipeline import RAGPipeline
from .ingest import normalize_docs_from_uploads

logger = logging.getLogger(__name__)

app = FastAPI(title="RAG Backend (React UI)")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173", "*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

rag = RAGPipeline()

class AskRequest(BaseModel):
    question: str
    k: int = 4

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/stats")
def stats():
    return {"docs": rag.vs.size(), "empty_index": rag.vs.is_empty()}

@app.get("/knowledgebase")
def list_docs():
    return {"docs": rag.list_docs()}

@app.delete("/knowledgebase/{idx}")
def delete_doc(idx: int):
    ok = rag.remove_doc(idx)
    if not ok:
        raise HTTPException(status_code=404, detail="Document not found")
    return {"removed": True, "remaining": rag.vs.size()}

@app.post("/docs/clear")
def clear_docs():
    rag.clear_docs()
    return {"cleared": True, "remaining": rag.vs.size()}

@app.post("/ask")
def ask(req: AskRequest):
    answer, expanded, cites = rag.ask(req.question, k=req.k)
    return {"answer": answer, "expanded": expanded, "cites": cites}

@app.post("/ingest")
async def ingest(
    files: Optional[List[UploadFile]] = File(default=None),
    texts: Optional[List[str]] = Form(default=None),
    urls: Optional[List[str]] = Form(default=None),
):
    file_blobs = []
    if files:
        for f in files:
            raw = await f.read()
            file_blobs.append({"filename": f.filename or "upload", "raw": raw})
            await f.close()

    docs = normalize_docs_from_uploads(file_blobs, texts or [], urls or [])
    added = rag.add_docs(docs)
    preview = [d.get("title") for d in docs[:5]]
    return {"added": added, "preview": preview}
