# Europe's Transfer Market, 1992–2022

Final Individual Project · Data Visualization · Summer 2026
**Author:** Aaryan

A data story built from ~177,000 real Transfermarkt transfer records across nine major European
football leagues (1992/93–2022/23), delivered three ways: an analysis notebook, a slide
presentation, and an interactive dashboard.

## What's in this repo

```
data/           Raw per-league CSVs + prepare_data.py (cleans & combines them) + the combined dataset
notebook/       analysis.ipynb — prelim EDA + 12 analytical questions, each with a Plotly visual
                 and a written insight. analysis.html is a ready-to-view export.
dashboard/      app.py — interactive multi-tab Streamlit dashboard (deploy instructions below)
presentation/   transfer_market_deck.pptx / .pdf — slide deck summarizing the story
```

## Dataset

- **Source:** scraped from [Transfermarkt](https://www.transfermarkt.com), published as CSVs at
  [github.com/ewenme/transfers](https://github.com/ewenme/transfers).
- **Coverage:** Premier League, EFL Championship, 1. Bundesliga, Serie A, Ligue 1, La Liga,
  Eredivisie, Liga Nos, Russian Premier Liga — 1992/93 to 2022/23.
- **Size:** 177,396 transfer records, 13 raw columns → cleaned into position groups, fee types,
  and ISO-3 country codes (see `data/prepare_data.py`).

To regenerate the cleaned dataset from the raw CSVs:
```bash
cd data
python prepare_data.py
```

## Running the notebook

```bash
pip install pandas numpy plotly nbformat jupyter
cd notebook
jupyter notebook analysis.ipynb
```
Or just open `notebook/analysis.html` in any browser — no setup required.

## Running the dashboard locally

```bash
cd dashboard
pip install -r requirements.txt
streamlit run app.py
```

## Deploying the dashboard (GitHub + Streamlit Community Cloud)

1. **Create a public GitHub repo** (use a *new* repo for this final project, not your classwork
   repo) and push everything in this folder to it:
   ```bash
   git init
   git add .
   git commit -m "Final project: Europe's transfer market, 1992-2022"
   git branch -M main
   git remote add origin https://github.com/<your-username>/<your-repo-name>.git
   git push -u origin main
   ```
2. Go to **[share.streamlit.io](https://share.streamlit.io)** and sign in with GitHub.
3. Click **"New app"**, choose your new repo and the `main` branch.
4. Set **Main file path** to `dashboard/app.py`.
5. Click **Deploy**. Streamlit Cloud will automatically find `dashboard/requirements.txt`.
6. Once live, copy the app's URL — you'll need it for:
   - the placeholder in `presentation/transfer_market_deck.pptx` (slide 14 and slide 15), and
   - your final submission message.

## Notes on data quality

Only ~19% of transfer records have a disclosed monetary fee — the rest are loans, free
transfers, loan-returns, or fees clubs never disclosed. This is a genuine feature of transfer
market data, not missing data. Every euro-denominated question in the notebook and dashboard
filters to disclosed-fee transfers only; volume-based questions (e.g. loan reliance) use the
full dataset. See the "Data Quality" section of the notebook for details.
