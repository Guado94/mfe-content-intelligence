import duckdb

DB_PATH = "db/imdb.duckdb"

def run(con, name, sql):
    print(f"[BUILD] {name}...")
    con.execute(sql)
    count = con.execute(f"SELECT COUNT(*) FROM {name}").fetchone()[0]
    print(f"[OK] {name} → {count:,} righe")

con = duckdb.connect(DB_PATH)

# Silver 1: serie TV pulite con rating
run(con, "silver_tv_series", """
    CREATE OR REPLACE TABLE silver_tv_series AS
    SELECT
        b.tconst,
        b.primaryTitle                          AS title,
        TRY_CAST(b.startYear AS INT)            AS start_year,
        TRY_CAST(b.endYear AS INT)              AS end_year,
        TRY_CAST(b.runtimeMinutes AS INT)       AS runtime_min,
        SPLIT_PART(b.genres, ',', 1)            AS primary_genre,
        b.genres,
        r.averageRating                         AS rating,
        r.numVotes                              AS votes
    FROM bronze_title_basics b
    JOIN bronze_title_ratings r ON b.tconst = r.tconst
    WHERE b.titleType = 'tvSeries'
      AND r.numVotes > 1000
      AND b.startYear IS NOT NULL
      AND b.genres IS NOT NULL
""")

# Silver 2: episodi con rating
run(con, "silver_episodes", """
    CREATE OR REPLACE TABLE silver_episodes AS
    SELECT
        e.tconst                                AS episode_id,
        e.parentTconst                          AS series_id,
        TRY_CAST(e.seasonNumber AS INT)         AS season,
        TRY_CAST(e.episodeNumber AS INT)        AS episode,
        r.averageRating                         AS rating,
        r.numVotes                              AS votes
    FROM bronze_title_episode e
    JOIN bronze_title_ratings r ON e.tconst = r.tconst
    WHERE e.seasonNumber IS NOT NULL
      AND e.episodeNumber IS NOT NULL
      AND r.numVotes > 100
""")

con.close()
print("\n✅ Silver layer completato!")