#  MFE Content Intelligence

Analisi della performance dei contenuti televisivi basata sui dati pubblici IMDB.
Progetto dimostrativo di una mini Data Platform con architettura Medallion (Bronze → Silver → Gold).

##  Architettura

Sorgente: IMDB Public Datasets (12M+ titoli, aggiornamento giornaliero)
↓
Bronze Layer  → dati raw caricati as-is in DuckDB
↓
Silver Layer  → pulizia, typing, join tra tabelle
↓
Gold Layer    → KPI aggregati pronti per il business
↓
Notebook      → visualizzazioni e insight


## KPI prodotti

- **Genre Performance** → rating medio e volume per genere TV
- **Decade Trend** → evoluzione della qualità per genere dal 1980 ad oggi
- **Season Drop-off** → il rating cala con le stagioni? (spoiler: sì)

##  Stack

| Layer | Tecnologia |
|---|---|
| Storage | DuckDB (lakehouse locale) |
| Ingestion | Python (urllib, gzip) |
| Transform | Python + SQL |
| Visualization | Jupyter, Matplotlib, Seaborn |

##  Come eseguire

```bash
# 1. Installa dipendenze
pip install duckdb pandas jupyter matplotlib seaborn

# 2. Esegui la pipeline in sequenza
python pipeline/01_ingest.py   # ~5 min, scarica ~700MB da IMDB
python pipeline/02_silver.py
python pipeline/03_gold.py

# 3. Apri il notebook
jupyter notebook notebooks/analysis.ipynb
```

##  Struttura

├── pipeline/
│   ├── 01_ingest.py   # Bronze: download + load raw data
│   ├── 02_silver.py   # Silver: cleaning, typing, join
│   └── 03_gold.py     # Gold: KPI aggregations
├── notebooks/
│   └── analysis.ipynb # Visualizzazioni
├── data/              # File TSV IMDB (gitignored)
├── db/                # DuckDB database (gitignored)
└── README.md

## Note

`data/` e `db/` sono esclusi dal repo (file troppo grandi).
Rieseguire `01_ingest.py` per ricostruire il database da zero.