# News Intelligence Pipeline (Clustering + Summaries + API)

**Профессиональный умный проект** для журналистики/аналитики: собирает тексты новостей (RSS/URL), извлекает контент,
кластеризует похожие материалы по темам (TF‑IDF + cosine + DBSCAN), делает авто‑заголовки/теги и строит HTML‑отчёт.
Есть **CLI** и **FastAPI API** для интеграции.

## ✨ Возможности
- Источники: RSS‑ленты и прямые URL (извлечение статьи через `trafilatura`)
- Очистка и нормализация текста (язык‑агностично; отдельные фильтры для ru/en)
- Векторизация TF‑IDF, LSA (TruncatedSVD), кластеризация **DBSCAN** по косинусной близости
- Лейблирование кластеров top‑термами, авто‑теги (n‑grams из TF‑IDF), короткие резюме (TextRank на `networkx`)
- Экспорт статического **HTML‑отчёта** (по темам: ключевые слова, топ‑цитаты, список материалов)
- **FastAPI**: загрузка URL, построение кластеров, отдача JSON и HTML отчёта

## 🚀 Быстрый старт
```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# Быстрый прогон: RSS CoinDesk + CoinTelegraph
python -m app.main fetch --rss https://www.coindesk.com/arc/outboundfeeds/rss/,https://cointelegraph.com/rss   cluster --min-cluster 2 --eps 0.7   report --out report.html
```

## 🧪 Примеры CLI
```bash
# 1) fetch (RSS + URL)  ->  2) cluster  ->  3) report
python -m app.main fetch --rss <rss1,rss2> --url <u1,u2> \
  cluster --eps 0.7 --min-cluster 2 --svd 200 \
  report --out report.html

# Только кластеризация уже собранных данных
python -m app.main cluster --svd 200 --eps 0.7 --min-cluster 2 --in-json data.json --out-json clusters.json
```

## 🌐 API (FastAPI)
```bash
uvicorn app.api:app --reload --port 8000
# POST /ingest {"rss": [...], "urls": [...]} -> сохранит корпус
# POST /cluster {"svd": 200, "eps": 0.7, "min_cluster": 2} -> кластера JSON
# GET  /report.html -> последний отчёт
```

## 🔧 Параметры кластеризации (подбирайте под корпус)
- `--svd`: размерность LSA (0 — без снижения размерности); 150–300 обычно достаточно
- `--eps`: порог DBSCAN в **косинусном пространстве** (используем 1 - cosine_similarity)
- `--min-cluster`: минимальный размер кластера (2–3)

## 🧩 Архитектура
- `ingest.py` — загрузка RSS и отдельных URL
- `extract.py` — извлечение текста (trafilatura)
- `nlp.py` — предобработка, токенизация, TF‑IDF, ключевые фразы
- `cluster.py` — векторизация, кластеризация, лейблирование кластеров
- `summarize.py` — TextRank резюме
- `report.py` — генерация HTML
- `api.py` — FastAPI
- `main.py` — CLI конвейер (subcommands)

## ⚠️ Заметки
- Проект не требует внешних ключей. Для больших корпусов потребуется больше RAM/времени.
- TextRank использует граф предложений — для очень больших статей ограничивается верхней границей токенов.

## 📄 Лицензия
MIT
