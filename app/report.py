from __future__ import annotations
from typing import List, Dict, Any
from datetime import datetime
from pathlib import Path
from .summarize import textrank_summary

HTML_TPL = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1"/>
<title>News Intelligence Report</title>
<style>
body{font-family:system-ui,-apple-system,Segoe UI,Roboto,Arial,sans-serif;margin:32px;}
h1{font-size:28px;margin:0 0 16px}
.cluster{border:1px solid #eee;border-radius:12px;padding:16px;margin:16px 0}
.badge{display:inline-block;background:#f2f2f2;padding:4px 8px;border-radius:999px;margin-right:6px;font-size:12px}
.title{font-weight:600}
ul{padding-left:20px}
</style>
</head>
<body>
<h1>News Intelligence Report</h1>
<p>Generated: {ts}</p>
{content}
</body>
</html>"""


def build_report(docs: List[Dict[str, Any]], clusters: Dict[int, Dict[str, Any]], out: str) -> None:
    # docs[i] = {url, title, text}
    blocks = []
    for lab, payload in sorted(clusters.items(), key=lambda kv: -len(kv[1]['docs'])):
        kws = payload['keywords']
        doc_idxs = [d['idx'] for d in payload['docs']]
        texts = [docs[i]['text'] for i in doc_idxs if docs[i].get('text')]
        summary = textrank_summary("\n".join(texts), max_sentences=3) if texts else ""
        lis = "\n".join([f"<li><span class='title'>{docs[i]['title'] or docs[i]['url']}</span><br><a href='{docs[i]['url']}' target='_blank'>{docs[i]['url']}</a></li>" for i in doc_idxs])
        badges = " ".join([f"<span class='badge'>{k}</span>" for k in kws])
        blocks.append(f"<div class='cluster'><div>{badges}</div><p>{summary}</p><ul>{lis}</ul></div>")
    html = HTML_TPL.format(ts=datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC'), content="\n".join(blocks) or "<p>No clusters.</p>")
    Path(out).write_text(html, encoding='utf-8')
