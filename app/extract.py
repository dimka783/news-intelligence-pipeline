from __future__ import annotations
from typing import Optional
import trafilatura

from .ingest import RawDoc


def extract_text(doc: RawDoc) -> Optional[str]:
    # Если HTML уже есть — используем его, иначе пусть trafilatura сама скачает
    if doc.html:
        res = trafilatura.extract(doc.html, include_formatting=False, favor_recall=True)
    else:
        res = trafilatura.fetch_url(doc.url)
        if res:
            res = trafilatura.extract(res, include_formatting=False, favor_recall=True)
    return res
