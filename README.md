# Testing Whether Kolmogorov-Arnold Networks Improve on the HAR Model of Realized Volatility

Code, data instructions and outputs for the ECON 5371 term paper by Damian Lorenzo Gallegos Espinoza (The University of Texas at El Paso, 2026).

The paper asks whether a Kolmogorov-Arnold network (KAN) forecasts daily realized variance (RV) better than the heterogeneous autoregressive (HAR) model. It studies five futures markets and eight cryptocurrencies through three questions.

| Question | Data | Answer |
|---|---|---|
| Q1. Does the KAN forecast better than HAR? | five VOLARE futures, 2015 to 2026 | No. It beats leverage HAR in 1 of 5 markets, and the crude-oil loss comes from spring 2020. |
| Q2. Does KAN uncertainty warn of failure? | the same futures, RV and the Garman-Klass range | No. The pre-registered warning test fails on both measures. |
| Q3. Are the KAN's risk forecasts stable? | eight Binance coins, plus the futures | Only with a bounded last hidden layer. |

The paper is in [`paper/paper.pdf`](paper/paper.pdf) and the dashboard in [`dashboard/`](dashboard/).

## Folder map

```
.
├── README.md
├── requirements.txt            Python packages and the versions used for the paper
├── code/
│   └── kan_har_volatility.ipynb  the only notebook: data, models, tests, tables, figures, dashboard data
├── data/
│   ├── raw/                    downloads, saved unchanged (filled by the notebook, VOLARE by hand)
│   │   └── volare/             put the VOLARE futures file here (see below)
│   └── clean/                  daily tables and model inputs built from data/raw
│       └── frozen_settings.json  network settings tuned on the S&P 500 and used in the paper
├── output/                     one folder per run: log, environment, members and result files
├── paper/
│   ├── main.tex, references.bib
│   ├── figures/                the seven paper figures
│   ├── tables/                 LaTeX tables written by the notebook
│   └── paper.pdf
└── dashboard/                  Quarto dashboard (GitHub Pages)
```

## Data

| Source | What | URL | Accessed |
|---|---|---|---|
| VOLARE (Cipollini et al., 2026, arXiv:2602.19732) | daily realized measures from 5-minute returns of the E-mini S&P 500 (ES), gold (GC), crude oil (CL), natural gas (NG) and corn (C) futures | https://volare.unime.it | 30 October 2026 |
| Binance public data | 5-minute spot bars of BTC, ETH, LTC, ADA, XRP, TRX, BNB and ETC against USDT | https://data.binance.vision | 30 October 2026 |
| Yahoo Finance through yfinance | daily S&P 500 index (^GSPC), used only to tune the networks | https://finance.yahoo.com/quote/%5EGSPC/history/ | 28 October 2026 |

The notebook downloads the Binance and Yahoo data itself. VOLARE requires a free registration, so its file is not in this repository.

1. Register at https://volare.unime.it and download the Futures Variances file.
2. Put `realized_variance_futures.csv` and its `README.txt` unchanged in `data/raw/volare/`.
3. The notebook prints whether the file matches the one behind the paper (SHA-256 `492e52142ec08cdbdc6501fb96fe665b756c9bc2fe80d8d8eb02a0f3a9bedcae`). A revised file from VOLARE can change the numbers.

Adjusted Yahoo prices can change when the source revises them, so a new S&P 500 download may differ from the one used for the paper. For this reason the tuned settings are included in `data/clean/frozen_settings.json`, and the notebook uses them instead of tuning again.

## Software

The paper was run in Google Colab on a Tesla T4 GPU with Python 3.13.16 and

| Package | Version |
|---|---|
| numpy | 2.4.6 |
| pandas | 2.2.3 |
| scipy | 1.16.3 |
| statsmodels | 0.15.0 |
| arch | 9.0.0 |
| torch | 2.14.1 (CUDA 13.0) |
| yfinance | 0.2.66 |
| requests | 2.32.4 |
| matplotlib | Colab default |

Colab has all of them except arch and yfinance, which the setup cell installs. Every run folder in `output/` records the exact versions, the GPU and the configuration of its run.

## How to run

1. Open `code/kan_har_volatility.ipynb` in Google Colab (File, Open notebook, GitHub, paste the repository URL).
2. Choose a GPU runtime (Runtime, Change runtime type, T4 GPU).
3. Run the setup cell. It mounts Google Drive and copies this repository to `MyDrive/kan-har-volatility`, so that results survive a runtime reset.
4. Put the VOLARE file in `MyDrive/kan-har-volatility/data/raw/volare/` (see Data).
5. Run all cells in order. The run order is

| Order | Cell | Paper output |
|---|---|---|
| 1 | Setup, imports, configuration, functions | |
| 2 | S&P 500 download, features, tuning (skipped, settings included) | Appendix A |
| 3 | Binance data of the eight coins | Table 2 |
| 4 | VOLARE data, futures training, accuracy and warning tests | Tables 2, 5, 7, Figures 3, 4 |
| 5 | Risk networks on the futures | Q3 tail accuracy |
| 6 | Bounded design on crypto and futures | Table 8, Figure 6 |
| 7 | Warning repeat on the Garman-Klass range | Tables 3, 7, Figure 5 |
| 8 | Log RV properties, crude-oil diagnosis, residual test | Tables 4, 6, 9, 10, Figures 2, 3 |
| 9 | Paper tables and figures | `paper/tables/`, `paper/figures/` |
| 10 | Dashboard data | `dashboard/data/` |

The training cells take many hours on a T4 GPU. Each finished unit is saved at once, so if Colab disconnects, run the setup cell and then all cells again. Finished work is skipped. The last three cells train nothing and finish in about a minute.

Network training on a GPU is not bit-for-bit deterministic, so a fresh run can differ from the paper in the last digits. The seeds and every setting are fixed in the configuration cell.

## Outputs

`paper/tables/` and `paper/figures/` hold the tables and figures as they appear in the paper. Every run folder in `output/` holds `log.txt` (everything the cell printed), `environment_*.json` and `summary/run_summary.json`. The trained members are large and are not part of the repository, so `output/` stays empty here until the notebook is run.

## Citation

Gallegos-Espinoza, D. L. (2026). Testing Whether Kolmogorov-Arnold Networks Improve on the HAR Model of Realized Volatility. ECON 5371 term paper, The University of Texas at El Paso.
