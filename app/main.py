import argparse
import json
from typing import List, Dict, Any

from .ingest import fetch_rss, fetch_urls, RawDoc
from .extract import extract_text
from .cluster import cluster_texts
from .report import build_report


def cmd_fetch(args, state: Dict[str, Any]):
    docs: List[RawDoc] = []
    if args.rss:
        docs += fetch_rss([s.strip() for s in args.rss.split(',') if s.strip()])
    if args.url:
        docs += fetch_urls([s.strip() for s in args.url.split(',') if s.strip()])
    out = []
    for d in docs:
        text = extract_text(d)
        if not text:
            continue
        out.append({"url": d.url, "title": d.title, "source": d.source, "text": text})
    state['docs'] = out
    if args.out_json:
        with open(args.out_json, 'w', encoding='utf-8') as f:
            json.dump(out, f, ensure_ascii=False, indent=2)
    print(f"Fetched: {len(out)} docs")


def cmd_cluster(args, state: Dict[str, Any]):
    if args.in_json:
        state['docs'] = json.load(open(args.in_json, 'r', encoding='utf-8'))
    docs = state.get('docs') or []
    titles = [d.get('title') or d.get('url') for d in docs]
    texts = [d['text'] for d in docs]
    res = cluster_texts(titles, texts, svd_k=args.svd, eps=args.eps, min_cluster=args.min_cluster)
    state['clusters'] = res.clusters
    if args.out_json:
        with open(args.out_json, 'w', encoding='utf-8') as f:
            json.dump({"clusters": res.clusters, "labels": res.labels}, f, ensure_ascii=False, indent=2)
    print(f"Clusters: {len(res.clusters)}")


def cmd_report(args, state: Dict[str, Any]):
    docs = state.get('docs') or []
    clusters = state.get('clusters') or {}
    build_report(docs, clusters, out=args.out)
    print(f"Report -> {args.out}")


def main():
    p = argparse.ArgumentParser(description='News Intelligence Pipeline')
    sub = p.add_subparsers(dest='cmd1', required=True)

    f = sub.add_parser('fetch')
    f.add_argument('--rss')
    f.add_argument('--url')
    f.add_argument('--out-json')

    c = sub.add_parser('cluster')
    c.add_argument('--svd', type=int, default=200)
    c.add_argument('--eps', type=float, default=0.7)
    c.add_argument('--min-cluster', type=int, default=2)
    c.add_argument('--in-json')
    c.add_argument('--out-json')

    r = sub.add_parser('report')
    r.add_argument('--out', default='report.html')

    # Позволим конвейер: fetch ... cluster ... report ...
    # Разберём аргументы вручную
    import sys
    argv = sys.argv[1:]
    state: Dict[str, Any] = {}

    # Простая FSM: пробегаем подкоманды по порядку
    i = 0
    while i < len(argv):
        cmd = argv[i]
        if cmd == 'fetch':
            # collect args until next subcmd or end
            j = i + 1
            while j < len(argv) and argv[j] not in ('cluster','report'):
                j += 1
            args = f.parse_args(argv[i+1:j])
            cmd_fetch(args, state)
            i = j
        elif cmd == 'cluster':
            j = i + 1
            while j < len(argv) and argv[j] not in ('fetch','report'):
                j += 1
            args = c.parse_args(argv[i+1:j])
            cmd_cluster(args, state)
            i = j
        elif cmd == 'report':
            j = i + 1
            while j < len(argv) and argv[j] not in ('fetch','cluster'):
                j += 1
            args = r.parse_args(argv[i+1:j])
            cmd_report(args, state)
            i = j
        else:
            raise SystemExit(f"Unknown subcommand: {cmd}")

if __name__ == '__main__':
    main()
