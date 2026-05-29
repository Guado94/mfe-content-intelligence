import duckdb

DB_PATH = "db/imdb.duckdb"

def run(con, name, sql):
    print(f"[BUILD] {name}...")
    con.execute(sql)
    count = con.execute(f"SELECT COUNT(*) FROM {name}").fetchone()[0]
    print(f"[OK] {name} → {count:,} righe")

con = duckdb.connect(DB_PATH)

# Gold 1: performance per genere (quante serie, rating medio, voti totali)
run(con, "gold_genre_performance", """
    CREATE OR REPLACE TABLE gold_genre_performance AS
    SELECT
        primary_genre                       AS genre,
        COUNT(*)                            AS total_series,
        ROUND(AVG(rating), 2)               AS avg_rating,
        ROUND(AVG(votes), 0)                AS avg_votes,
        MAX(rating)                         AS best_rating,
        SUM(votes)                          AS total_votes
    FROM silver_tv_series
    WHERE primary_genre IS NOT NULL
    GROUP BY primary_genre
    HAVING COUNT(*) >= 20
    ORDER BY avg_rating DESC
""")

# Gold 2: trend delle serie per decennio
run(con, "gold_decade_trend", """
    CREATE OR REPLACE TABLE gold_decade_trend AS
    SELECT
        (start_year // 10 * 10)             AS decade,
        primary_genre                       AS genre,
        COUNT(*)                            AS total_series,
        ROUND(AVG(rating), 2)               AS avg_rating
    FROM silver_tv_series
    WHERE start_year BETWEEN 1980 AND 2024
      AND primary_genre IN (
            SELECT primary_genre
            FROM silver_tv_series
            GROUP BY primary_genre
            HAVING COUNT(*) >= 50
      )
    GROUP BY decade, primary_genre
    ORDER BY decade, genre
""")

# Gold 3: drop-off rating tra stagioni (le serie perdono qualità?)
run(con, "gold_season_dropoff", """
    CREATE OR REPLACE TABLE gold_season_dropoff AS
    SELECT
        season,
        COUNT(DISTINCT series_id)           AS num_series,
        ROUND(AVG(rating), 2)               AS avg_rating,
        ROUND(AVG(votes), 0)                AS avg_votes
    FROM silver_episodes
    WHERE season BETWEEN 1 AND 10
      AND rating IS NOT NULL
    GROUP BY season
    ORDER BY season
""")

con.close()
print("\n✅ Gold layer completato!")