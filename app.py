from __future__ import annotations

from pathlib import Path
import math
import pandas as pd
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
import yfinance as yf

app = FastAPI(title="Financial Valuation & Date Charts")


def compute_metrics(d: dict) -> dict:
    market_cap = d["Share Price"] * d["Shares Outstanding"]
    ev = market_cap + d["Total Debt"] - d["Cash Equivalents"]
    ev_ebitda = ev / d["EBITDA"] if d["EBITDA"] else 0

    # Free Cash Flow = Operating Cash Flow - CapEx
    fcf = d["Operating Cash Flow"] - d["Capital Expenditures"]

    # Effective tax rate = Tax Expense / EBT
    ebt = d["EBIT"] - d["Interest Expense"]
    tax_rate = (d["Tax Expense"] / ebt) if ebt > 0 else 0.25
    tax_rate = max(0.0, min(tax_rate, 0.5))
    nopat = d["EBIT"] * (1 - tax_rate)

    book_equity = d["Total Assets"] - d["Total Liabilities"]
    invested_capital = d["Total Debt"] + book_equity - d["Cash Equivalents"]
    roic = (nopat / invested_capital) * 100 if invested_capital > 0 else 0

    roe = (d["Net Income"] / book_equity) * 100 if book_equity > 0 else 0

    ta = d["Total Assets"]
    z_score = (
        (
            1.2 * (d["Working Capital"] / ta)
            + 1.4 * (d["Retained Earnings"] / ta)
            + 3.3 * (d["EBIT"] / ta)
            + 0.6 * (market_cap / d["Total Liabilities"])
            + 1.0 * (d["Revenue"] / ta)
        )
        if ta > 0 and d["Total Liabilities"] > 0
        else 0
    )

    return {
        "Market Cap": round(market_cap, 2),
        "Enterprise Value": round(ev, 2),
        "EV / EBITDA": round(ev_ebitda, 2),
        "Free Cash Flow": round(fcf, 2),
        "NOPAT": round(nopat, 2),
        "ROIC (%)": round(roic, 2),
        "ROE (%)": round(roe, 2),
        "Altman Z-Score": round(z_score, 2),
        "Health Verdict": (
            "Distress Zone (< 1.8)"
            if z_score < 1.8
            else "Gray Zone (1.8 - 3.0)" if z_score < 3.0 else "Safe Zone (>= 3.0)"
        ),
        "Valuation Verdict": (
            "Undervalued (< 10x)" if 0 < ev_ebitda < 10 else "Fair / Expensive (>= 10x)"
        ),
    }


def fetch_from_yfinance(ticker: str) -> tuple[dict, list[dict]]:
    stock = yf.Ticker(ticker)
    info = stock.info or {}
    fin = stock.financials
    bs = stock.balance_sheet
    cf = stock.cashflow

    if fin is None or fin.empty or bs is None or bs.empty:
        raise ValueError(f"No financial statements found for {ticker}")

    def val(df, keys, default=0.0):
        for k in keys:
            if k in df.index:
                v = df.loc[k].iloc[0]
                if pd.notna(v):
                    return float(v)
        return default

    # Scale raw values to Millions for clean display
    scale = 1e6
    curr_assets = val(bs, ["Current Assets", "Total Current Assets"]) / scale
    curr_liab = val(bs, ["Current Liabilities", "Total Current Liabilities"]) / scale

    market_data = {
        "Company": info.get("shortName", ticker.upper()),
        "Sector": info.get("sector", "N/A"),
        "Share Price": float(
            info.get("currentPrice") or info.get("regularMarketPrice") or 0
        ),
        "Shares Outstanding": float(info.get("sharesOutstanding") or 0) / scale,
        "Revenue": val(fin, ["Total Revenue", "Operating Revenue"]) / scale,
        "EBIT": val(fin, ["EBIT", "Operating Income"]) / scale,
        "EBITDA": val(fin, ["EBITDA", "Normalized EBITDA"]) / scale,
        "Interest Expense": abs(
            val(fin, ["Interest Expense", "Net Interest Income"])
        )
        / scale,
        "Tax Expense": val(fin, ["Tax Provision", "Income Tax Expense"]) / scale,
        "Net Income": val(
            fin, ["Net Income", "Net Income Common Stockholders"]
        )
        / scale,
        "Total Assets": val(bs, ["Total Assets"]) / scale,
        "Total Liabilities": val(
            bs, ["Total Liabilities Net Minority Interest", "Total Liabilities"]
        )
        / scale,
        "Total Debt": val(bs, ["Total Debt"]) / scale,
        "Cash Equivalents": val(
            bs,
            [
                "Cash And Cash Equivalents",
                "Cash Cash Equivalents And Short Term Investments",
            ],
        )
        / scale,
        "Retained Earnings": val(bs, ["Retained Earnings"]) / scale,
        "Working Capital": curr_assets - curr_liab,
        "Operating Cash Flow": val(
            cf, ["Operating Cash Flow", "Total Cash From Operating Activities"]
        )
        / scale,
        "Capital Expenditures": abs(
            val(cf, ["Capital Expenditure", "Capital Expenditures"])
        )
        / scale,
    }

    # Historical 1Y price data for date graph
    hist = stock.history(period="1y", interval="1d").reset_index()
    history_series = []
    if not hist.empty:
        hist["MA50"] = hist["Close"].rolling(50).mean()
        for _, row in hist.iterrows():
            history_series.append({
                "date": row["Date"].strftime("%Y-%m-%d"),
                "close": round(float(row["Close"]), 2),
                "ma50": round(float(row["MA50"]), 2)
                if pd.notna(row["MA50"])
                else None,
                "volume": int(row["Volume"]),
            })

    return market_data, history_series


def _get_html_path() -> Path | None:
    base_dir = Path(__file__).resolve().parent
    for candidate in (
        base_dir / "index.html",
        base_dir / "public" / "index.html",
        base_dir.parent / "public" / "index.html",
        base_dir.parent / "index.html",
    ):
        if candidate.exists():
            return candidate
    return None


def _option_records(frame: pd.DataFrame) -> list[dict]:
    columns = [
        "contractSymbol",
        "strike",
        "lastPrice",
        "bid",
        "ask",
        "change",
        "percentChange",
        "volume",
        "openInterest",
        "impliedVolatility",
        "inTheMoney",
    ]
    records = []
    for row in frame[columns].to_dict(orient="records"):
        clean_row = {}
        for key, value in row.items():
            if pd.isna(value):
                clean_row[key] = None
                continue
            if hasattr(value, "item"):
                value = value.item()
            if isinstance(value, float) and not math.isfinite(value):
                value = None
            clean_row[key] = value
        records.append(clean_row)
    return records


@app.get("/", response_class=HTMLResponse)
def home():
    html_file = _get_html_path()
    if not html_file:
        raise HTTPException(status_code=404, detail="index.html not found")
    return html_file.read_text(encoding="utf-8")


@app.get("/api/analyze/{ticker}")
def analyze_ticker(ticker: str):
    try:
        raw_data, history = fetch_from_yfinance(ticker)
        metrics = compute_metrics(raw_data)
        return {
            "ticker": ticker.upper(),
            "raw_data_millions": {
                k: round(v, 2) if isinstance(v, float) else v
                for k, v in raw_data.items()
            },
            "metrics": metrics,
            "history": history,
            "source_code": Path(__file__).read_text(encoding="utf-8"),
        }
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@app.get("/api/options/{ticker}/expirations")
def option_expirations(ticker: str):
    try:
        expirations = list(yf.Ticker(ticker).options)
        return {"ticker": ticker.upper(), "expirations": expirations}
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@app.get("/api/options/{ticker}/chain/{expiration}")
def option_chain(ticker: str, expiration: str):
    try:
        stock = yf.Ticker(ticker)
        if expiration not in stock.options:
            raise HTTPException(
                status_code=404,
                detail=f"No options are available for {ticker.upper()} on {expiration}",
            )
        chain = stock.option_chain(expiration)
        return {
            "ticker": ticker.upper(),
            "expiration": expiration,
            "calls": _option_records(chain.calls),
            "puts": _option_records(chain.puts),
        }
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))