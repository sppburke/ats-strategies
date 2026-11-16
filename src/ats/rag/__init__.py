"""Retrieval over the archive: SQLite FTS5 (BM25) + local embeddings, fused and optionally reranked.

Everything runs on this machine. No text from the archive is sent anywhere to build or query the
index; only ``ats ask`` sends the retrieved passages to Claude, and only when you run it.
"""

DEFAULT_EMBED_MODEL = "BAAI/bge-small-en-v1.5"
DEFAULT_RERANK_MODEL = "Xenova/ms-marco-MiniLM-L-6-v2"
INDEX_FILENAME = "ats.db"
# Whether `ats search` / `ats ask` / the MCP tool rerank by default (see rag/eval/results.json).
DEFAULT_RERANK = False
SCHEMA_VERSION = 4

# Asymmetric retrieval prefix recommended by the BGE authors for short queries against passages.
QUERY_PREFIXES = {
    "BAAI/bge-small-en-v1.5": "Represent this sentence for searching relevant passages: ",
    "BAAI/bge-base-en-v1.5": "Represent this sentence for searching relevant passages: ",
    "BAAI/bge-large-en-v1.5": "Represent this sentence for searching relevant passages: ",
}
