from __future__ import annotations
from fastapi import FastAPI
from pydantic import BaseModel
from typing import List, Optional

from .ingest import fetch_rss, fetch_urls, RawDoc
from .extract import extract_text
from .cluster import cluster_texts
from .report import build_report

app = FastAPI(title="News Intelligence API")

# In-memory storage (демо)
DOCS: List[dict] = []
CLUSTERS = {}

class IngestBody(BaseModel):
    rss: Optional[List[str]] = None
    urls: Optional[List[str]] = None

@app.post("/ingest")
def ingest(body: IngestBody):
    global DOCS
    docs: List[RawDoc] = []
    if body.rss:
        docs += fetch_rss(body.rss)
    if body.urls:
        docs += fetch_urls(body.urls)
    out = []
    for d in docs:
        text = extract_text(d)
        if not text:
            continue
        out.append({"url": d.url, "title": d.title, "source": d.source, "text": text})
    DOCS = out
    return {"count": len(DOCS)}

class ClusterBody(BaseModel):
    svd: int = 200
    eps: float = 0.7
    min_cluster: int = 2

@app.post("/cluster")
def cluster(body: ClusterBody):
    global CLUSTERS
    titles = [d.get('title') or d.get('url') for d in DOCS]
    texts = [d['text'] for d in DOCS]
    res = cluster_texts(titles, texts, svd_k=body.svd, eps=body.eps, min_cluster=body.min_cluster)
    CLUSTERS = res.clusters
    return {"clusters": CLUSTERS, "labels": res.labels}

@app.get("/report.html")
def report():
    build_report(DOCS, CLUSTERS, out="report.html")
    return {"ok": True}
