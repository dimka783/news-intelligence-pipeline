from __future__ import annotations
from dataclasses import dataclass
from typing import List, Tuple
import re
from sklearn.feature_extraction.text import TfidfVectorizer

WORD_RE = re.compile(r"[\w\-']+")

@dataclass
class Corpus:
    urls: List[str]
    titles: List[str]
    texts: List[str]


def tokenize(text: str) -> List[str]:
    return WORD_RE.findall(text.lower())


def build_tfidf(texts: List[str], max_features: int = 50000) -> Tuple[TfidfVectorizer, any]:
    vec = TfidfVectorizer(tokenizer=tokenize, ngram_range=(1,2), max_features=max_features, min_df=2)
    X = vec.fit_transform(texts)
    return vec, X


def top_terms_for_doc(vec: TfidfVectorizer, X_row, k: int = 8) -> List[str]:
    import numpy as np
    row = X_row.toarray().ravel()
    idx = np.argsort(-row)[:k]
    inv = {v:k for k,v in vec.vocabulary_.items()}
    return [inv[i] for i in idx if row[i] > 0]
