import urllib.request
import gzip
import shutil
import os
import duckdb

# --- Config ---
DATA_DIR = "data"
DB_PATH = "db/imdb.duckdb"

FILES = {
    "title.basics": "https://datasets.imdbws.com/title.basics.tsv.gz",
    "title.ratings": "https://datasets.imdbws.com/title.ratings.tsv.gz",
    "title.episode": "https://datasets.imdbws.com/title.episode.tsv.gz",
}

def download_and_extract(name, url):
    gz_path = os.path.join(DATA_DIR, f"{name}.tsv.gz")
    tsv_path = os.path.join(DATA_DIR, f"{name}.tsv")
    if os.path.exists(tsv_path):
        print(f"[SKIP] {name} già presente")
        return tsv_path
    print(f"[DOWNLOAD] {name}...")
    urllib.request.urlretrieve(url, gz_path)
    print(f"[EXTRACT] {name}...")
    with gzip.open(gz_path, 'rb') as f_in:
        with open(tsv_path, 'wb') as f_out:
            shutil.copyfileobj(f_in, f_out)
    os.remove(gz_path)
    print(f"[OK] {name}")
    return tsv_path

def load_to_bronze(con, name):
    tsv_path = os.path.join(DATA_DIR, f"{name}.tsv")
    table_name = f"bronze_{name.replace('.', '_')}"
    print(f"[LOAD] {table_name}...")
    con.execute(f"""
        CREATE OR REPLACE TABLE {table_name} AS
        SELECT * FROM read_csv('{tsv_path}',
            delim='\\t',
            header=true,
            nullstr='\\N',
            quote='')
    """)
    count = con.execute(f"SELECT COUNT(*) FROM {table_name}").fetchone()[0]
    print(f"[OK] {table_name} → {count:,} righe")

if __name__ == "__main__":
    os.makedirs(DATA_DIR, exist_ok=True)
    os.makedirs("db", exist_ok=True)

    for name, url in FILES.items():
        download_and_extract(name, url)

    con = duckdb.connect(DB_PATH)
    for name in FILES:
        load_to_bronze(con, name)
    con.close()
    print("\n✅ Bronze layer completato!")