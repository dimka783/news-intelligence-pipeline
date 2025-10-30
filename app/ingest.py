from __future__ import annotations
from dataclasses import dataclass
from typing import List, Optional
import feedparser
import requests

@dataclass
class RawDoc:
    url: str
    title: Optional[str] = None
    source: Optional[str] = None
    html: Optional[str] = None


def fetch_rss(rss_urls: List[str]) -> List[RawDoc]:
    out: List[RawDoc] = []
    for r in rss_urls:
        feed = feedparser.parse(r)
        for e in feed.entries:
            url = getattr(e, 'link', None)
            title = getattr(e, 'title', None)
            source = feed.feed.get('title') if getattr(feed, 'feed', None) else None
            if url:
                out.append(RawDoc(url=url, title=title, source=source))
    return out


def fetch_urls(urls: List[str]) -> List[RawDoc]:
    out: List[RawDoc] = []
    for u in urls:
        try:
            resp = requests.get(u, timeout=20, headers={"User-Agent": "news-intel/1.0"})
            if resp.status_code == 200:
                out.append(RawDoc(url=u, html=resp.text))
        except Exception:
            pass
    return out
