# Spotify Popularity Analysis – Data Science Project

## Overview
This project analyzes Spotify song popularity using multiple data sources
to explore relationships between audio features, global chart performance,
and YouTube engagement.

## Data Sources
- Spotify Songs Dataset (Kaggle)
- Universal Spotify Charts (Kaggle)
- Spotify & YouTube Dataset (Kaggle)

## Phase 1 – Data Acquisition & Storage
1. Load raw CSV datasets
2. Persist raw data in DuckDB
3. Clean and normalize data
4. Create processed tables
5. Join datasets into an analysis-ready table

## How to Run Phase 1
```bash
pip install -r requirements.txt
python src/ingest_data.py

## Phase 2 – Data Analysis & Visualization

All analysis is performed by querying the DuckDB database created in Phase 1.
No direct access to raw CSV files is used.

Analyses include:
- Audio features vs popularity
- Country-level popularity trends
- Spotify vs YouTube engagement
- Explicit contente vs popularity

Run:
jupyter notebook notebooks/02_analysis_visualization.ipynb
