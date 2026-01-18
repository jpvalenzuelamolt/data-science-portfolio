import duckdb
import pandas as pd
from pathlib import Path

# -----------------------------
# Path Sources
# -----------------------------
BASE_PATH = Path(r"C:\Users\jpval\OneDrive\Escritorio\Python\DSF midterm")
DB_PATH = BASE_PATH / "database" / "spotify.duckdb"

FILES = {
    "spotify_songs": BASE_PATH / "30000_spotify_songs.csv",
    "spotify_charts": BASE_PATH / "universal_top_spotify_songs.csv",
    "spotify_youtube": BASE_PATH / "Spotify_Youtube.csv",
    "countries": BASE_PATH / "countries_iso3166b.csv"
}

# -----------------------------
# Connect to DuckDB
# -----------------------------
con = duckdb.connect(DB_PATH)

# -----------------------------
# Load RAW data
# -----------------------------
spotify_songs_raw = pd.read_csv(FILES["spotify_songs"])
spotify_charts_raw = pd.read_csv(FILES["spotify_charts"])
spotify_youtube_raw = pd.read_csv(FILES["spotify_youtube"])
countries_raw = pd.read_csv(FILES["countries"], encoding='latin-1')
# or try: encoding='ISO-8859-1'
# or try: encoding='cp1252'


con.execute("DROP TABLE IF EXISTS raw_spotify_songs")
con.execute("DROP TABLE IF EXISTS raw_spotify_charts")
con.execute("DROP TABLE IF EXISTS raw_spotify_youtube")
con.execute("DROP TABLE IF EXISTS raw_countries")

con.register("df_songs_raw", spotify_songs_raw)
con.register("df_charts_raw", spotify_charts_raw)
con.register("df_youtube_raw", spotify_youtube_raw)
con.register("df_countries_raw", countries_raw)

con.execute("CREATE TABLE raw_spotify_songs AS SELECT * FROM df_songs_raw")
con.execute("CREATE TABLE raw_spotify_charts AS SELECT * FROM df_charts_raw")
con.execute("CREATE TABLE raw_spotify_youtube AS SELECT * FROM df_youtube_raw")
con.execute("CREATE TABLE raw_countries AS SELECT * FROM df_countries_raw")

# -----------------------------
# CLEAN & TRANSFORM
# -----------------------------

# ---- Countries Table ----
con.execute("""
CREATE OR REPLACE TABLE countries AS
SELECT
    UPPER(iso2) AS iso2,
    iso3,
    country_common AS country
FROM raw_countries
WHERE iso2 IS NOT NULL
""")

# ---- Songs table ----
con.execute("""
CREATE OR REPLACE TABLE songs AS
SELECT
    track_id,
    track_name,
    track_artist AS artist_name,
    playlist_genre,
    playlist_subgenre,
    danceability,
    energy,
    loudness,
    speechiness,
    acousticness,
    instrumentalness,
    liveness,
    valence,
    tempo,
    track_popularity AS popularity
FROM raw_spotify_songs
WHERE track_name IS NOT NULL
  AND artist_name IS NOT NULL
""")

# ---- Charts table ----
con.execute("""
CREATE OR REPLACE TABLE charts AS
SELECT
    r.spotify_id,
    r.name AS track_name,
    r.artists AS artist_name,
    r.country AS iso2,
    c.country AS country,
    r.daily_rank,
    is_explicit,
    STRPTIME(r.snapshot_date, '%m/%d/%Y')::DATE AS snapshot_date
FROM raw_spotify_charts r
LEFT JOIN countries c
    ON UPPER(r.country) = c.iso2
WHERE r.name IS NOT NULL
""")

# ---- YouTube metrics Table ----
con.execute("""
CREATE OR REPLACE TABLE youtube_metrics AS
SELECT
    Track AS track_name,
    Artist AS artist,
    views,
    likes,
    comments,
    stream
FROM raw_spotify_youtube
WHERE track_name IS NOT NULL
""")

# -------------------------------------
# JOIN TABLES AND CREATING VIEWS
# -------------------------------------
con.execute("""
CREATE OR REPLACE TABLE song_popularity_joined AS
SELECT
    s.track_name,
    s.artist_name,
    s.danceability,
    s.energy,
    s.tempo,
    s.valence,
    s.popularity AS spotify_popularity,
    s.playlist_genre,
    y.views AS youtube_views,
    y.likes AS youtube_likes,
    c.country,
    c.daily_rank,
    c.snapshot_date
FROM songs s
LEFT JOIN youtube_metrics y
    ON LOWER(s.track_name) = LOWER(y.track_name)
LEFT JOIN charts c
    ON LOWER(s.track_name) = LOWER(c.track_name)
""")

con.execute("""
CREATE OR REPLACE VIEW genre_popularity_country_time AS
SELECT
    country,
    playlist_genre,
    DATE_TRUNC('month', snapshot_date) AS month,
    COUNT(*) AS appearances
FROM song_popularity_joined
WHERE playlist_genre IS NOT NULL
  AND country IS NOT NULL
GROUP BY
    country,
    playlist_genre,
    month;
""")

con.execute("""CREATE OR REPLACE VIEW explicit_popularity_analysis AS
SELECT
    s.track_name,
    s.artist_name,
    c.is_explicit,
    s.popularity AS spotify_popularity,
    COUNT(c.snapshot_date) AS chart_appearances
FROM songs s
LEFT JOIN charts c
    ON LOWER(s.track_name) = LOWER(c.track_name)
GROUP BY
    s.track_name,
    s.artist_name,
    c.is_explicit,
    s.popularity;
""")


print("Phase 1 completed: Data ingested, cleaned, and stored in DuckDB. Check the new database created with Dbeaver.")
con.close()
