from __future__ import annotations
from typing import List
import networkx as nx

# Очень лёгкая реализация TextRank на уровне предложений

def split_sentences(text: str) -> List[str]:
    import re
    sents = re.split(r"(?<=[.!?])\s+", text.strip())
    return [s.strip() for s in sents if len(s.strip()) > 0]


def sentence_similarity(a: str, b: str) -> float:
    a_set = set(w.lower() for w in a.split())
    b_set = set(w.lower() for w in b.split())
    if not a_set or not b_set:
        return 0.0
    return len(a_set & b_set) / float(len(a_set | b_set))


def textrank_summary(text: str, max_sentences: int = 3) -> str:
    sents = split_sentences(text)
    if len(sents) <= max_sentences:
        return " ".join(sents)
    g = nx.Graph()
    for i in range(len(sents)):
        g.add_node(i)
    for i in range(len(sents)):
        for j in range(i+1, len(sents)):
            w = sentence_similarity(sents[i], sents[j])
            if w > 0:
                g.add_edge(i, j, weight=w)
    scores = nx.pagerank(g, weight='weight')
    top = sorted(scores.items(), key=lambda x: -x[1])[:max_sentences]
    idxs = sorted([i for i,_ in top])
    return " ".join(sents[i] for i in idxs)
