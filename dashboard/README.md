# KAN vs HAR Volatility dashboard

ECON 5371 term-project dashboard, built with [Quarto](https://quarto.org) and deployed with GitHub Pages.
It shows the data (raw and transformed series), the estimation results and the forecasts and main
findings of the paper *Testing Whether Kolmogorov-Arnold Networks Improve on the HAR Model of Realized
Volatility*.
It has its own look (IBM Plex, petrol accent) and is kept separate from the personal website.

## Layout

Organized by the three questions of the paper. The layout is responsive and fills the window at any
size: on desktops and ultrawides the data and forecast row fills one screen and the question rows share the
next; below 1100 px wide the cards stack in one column (Q2 and Q3 side by side on tablets), and every chart
resizes with its card.

- **Top**: the question and four headline numbers
- **Data**: log RV, RV and session returns per market, summary statistics, HAR fit
- **Forecasts**: the five models against realized log RV
- **Q1**: QLIKE gap to leverage HAR, QLIKE tables, results without spring 2020
- **Q2**: whether KAN uncertainty warns of later losses
- **Q3**: risk-forecast blow-up days by model

## Project structure

```
.
├── _quarto.yml          # Project configuration
├── _brand.yml           # Name and logo
├── index.qmd            # All dashboard pages
├── functions.py         # Helpers used by index.qmd, with quick sanity checks
├── theme-light.scss     # Colors, fonts and the responsive layout
├── _includes/           # Fonts (head.html) and the chart label fix and chart resizing (scripts.html)
├── images/              # Favicon
├── files/               # Paper PDF
├── data/                # Small CSV files read by index.qmd
└── requirements.txt     # Python packages needed to render
```

## Data

`data/` is written by the last cell of `code/kan_har_volatility.ipynb` (Dashboard data) in the repository.
It reads the saved runs only and trains nothing. Series are weekly means to keep the
public files small. The tables are copied unchanged from the runs that feed the paper.

- Futures: VOLARE, https://volare.unime.it, accessed 30 October 2026
- Cryptocurrencies: Binance, https://data.binance.vision, accessed 30 October 2026

## Run

```bash
pip install -r requirements.txt
quarto preview          # live preview
quarto render           # output in _site/
quarto publish gh-pages # publish to GitHub Pages
```
