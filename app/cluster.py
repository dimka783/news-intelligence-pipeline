from __future__ import annotations
from dataclasses import dataclass
from typing import List, Dict, Any
import numpy as np
from sklearn.decomposition import TruncatedSVD
from sklearn.metrics.pairwise import cosine_distances
from sklearn.cluster import DBSCAN

from .nlp import build_tfidf, top_terms_for_doc

@dataclass
class Clustered:
    labels: List[int]
    clusters: Dict[int, Dict[str, Any]]  # label -> {"docs": [...], "keywords": [...]} 


def cluster_texts(titles: List[str], texts: List[str], svd_k: int = 200, eps: float = 0.7, min_cluster: int = 2) -> Clustered:
    vec, X = build_tfidf(texts)
    Z = X
    if svd_k and svd_k > 0 and Z.shape[1] > svd_k:
        svd = TruncatedSVD(n_components=svd_k, random_state=42)
        Z = svd.fit_transform(X)
    # расстояния = 1 - cos_sim, поэтому eps 0.6–0.8 обычно ок
    D = cosine_distances(Z)
    db = DBSCAN(eps=eps, min_samples=min_cluster, metric="precomputed")
    labels = db.fit_predict(D)

    clusters: Dict[int, Dict[str, Any]] = {}
    for i, lab in enumerate(labels):
        if lab == -1:
            continue
        clusters.setdefault(lab, {"docs": [], "keywords": set()})
        clusters[lab]["docs"].append({"idx": i, "title": titles[i]})
        # для лейбла кластера возьмём топ-термы каждого документа
        kws = top_terms_for_doc(vec, X[i], k=5)
        clusters[lab]["keywords"].update(kws)

    for lab in list(clusters.keys()):
        clusters[lab]["keywords"] = sorted(list(clusters[lab]["keywords"]))[:8]

    return Clustered(labels=list(labels), clusters=clusters)
