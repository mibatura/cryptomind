# CryptoMind

CryptoMind is a Streamlit-based analytical monitoring system for the cryptocurrency market.
It combines hourly Binance market data, engineered technical features, a CatBoost classification model,
news context, an LLM-based analytical brief, prediction history, and explainability tools in one interface.

## Main idea

The system is designed for **analytical monitoring and short-term scenario assessment**.
It is **not** a trading-signal service and does **not** provide investment advice.

## Supported assets

- BTCUSDT
- ETHUSDT
- SOLUSDT
- TONUSDT
- XRPUSDT

## Main capabilities

- Binance hourly market data loading and refresh
- Feature engineering for cryptocurrency time series
- CatBoost-based 24-hour direction assessment
- Rolling backtest with threshold selection
- Pair-specific model config storage
- Prediction history with later outcome validation
- Explainability block for model interpretation
- General market news and ticker-specific news
- LLM analytical brief based on model + technical context + news
- Light / dark theme
- Ukrainian / English UI
- Mobile-adapted interface

## Project structure

```text
CryptoMind/
├── src/
│   ├── app.py
│   ├── config.py
│   ├── data_loader.py
│   ├── features.py
│   ├── train.py
│   ├── predict.py
│   ├── backtest_catboost.py
│   ├── news_client.py
│   ├── llm_client.py
│   ├── prediction_history.py
│   ├── feature_explainability.py
│   ├── ui_components.py
│   └── ui/
│       ├── __init__.py
│       ├── theme.py
│       ├── header.py
│       ├── controls.py
│       ├── charts.py
│       ├── cards.py
│       ├── news.py
│       ├── model.py
│       └── i18n.py
├── data/
│   ├── raw/
│   ├── features/
│   ├── backtests/
│   └── predictions/
├── models/
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## Installation

### 1. Create and activate a virtual environment

Windows PowerShell:

```bash
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure environment variables

Create a `.env` file in the project root based on `.env.example`.

Example:

```env
NEWSAPI_KEY=your_newsapi_key
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-3.1-flash-lite
```

## Running the project

### Run the web application

```bash
streamlit run src/app.py
```

### Update market data

```bash
python src/data_loader.py
```

### Build features

```bash
python src/features.py
```

### Run backtest

```bash
python src/backtest_catboost.py --symbol ALL
```

### Train models

```bash
python src/train.py --symbol ALL
```

### Run a console prediction

```bash
python src/predict.py --symbol BTCUSDT
```

## Notes about storage

The project currently uses file-based storage:

- market data in CSV files
- model artifacts in `models/`
- prediction history in `data/predictions/prediction_history.csv`

This is enough for a diploma project and a demo deployment.
If you later need durable multi-user storage or guaranteed persistence after redeploys,
you can migrate history and runtime data to a database or external storage.

## Recommended GitHub repo contents

Keep the repository focused on the runnable product:

- `src/`
- `models/`
- `data/` (only what is needed to run the app)
- `README.md`
- `requirements.txt`
- `.gitignore`
- `.env.example`

Move or exclude from the main repo:

- temporary files
- notebook checkpoints
- local experiment dumps
- personal diploma drafts and unrelated study materials
- oversized archive folders that are not required to run the app

A good approach is to keep such materials in:

- `archive/experiments/`
- `archive/thesis_materials/`

or outside the public repo entirely.

## Deployment recommendation

The easiest first deployment path is **Streamlit Community Cloud**.
For deployment, keep secrets out of the repository and set them in the hosting platform.

## Disclaimer

CryptoMind is an analytical monitoring system.
It should not be interpreted as financial, trading, or investment advice.
