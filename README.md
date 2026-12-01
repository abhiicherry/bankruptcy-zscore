# Bankruptcy Risk Analyzer (Altman Z-Score)

A real-time financial analysis tool that evaluates the bankruptcy risk of publicly listed companies using the Altman Z-score model. The system fetches live financial data and provides an interpretable risk classification for investors and analysts.



---

## Features

* **Altman Z-Score Calculation**
  Implements the Altman Z-score model for bankruptcy prediction

*  **Risk Classification**

  * 🟢 Safe Zone (Z > 3)
  * 🟡 Grey Zone (1.8 < Z < 3)
  * 🔴 Distress Zone (Z < 1.8)

* **Real-Time Analysis**
  data backed analysis

* **Options Chain**
  Browse calls and puts by expiration date using yfinance option data

*  **Interpretation Layer**
  Provides meaningful insights instead of raw numbers

---

##  Tech Stack

* Python
* yfinance
* Pandas / NumPy



##  How It Works

The system calculates the Altman Z-score using key financial ratios derived from company financial statements:

Z = 1.2X1 + 1.4X2 + 3.3X3 + 0.6X4 + 1.0X5

Where:

* X1 = Working Capital / Total Assets
* X2 = Retained Earnings / Total Assets
* X3 = EBIT / Total Assets
* X4 = Market Value of Equity / Total Liabilities
* X5 = Sales / Total Assets

---

##  Input

* Stock ticker (e.g., AAPL, TSLA, RELIANCE.NS)

---

##  Output

* Z-score value
* Risk classification (Safe / Grey / Distress)
* Basic financial interpretation
* Available options expirations and call/put contract details when supported by the ticker

Options quotes are provided by yfinance and may be delayed or unavailable for some tickers.

---

##  Use Cases

* Retail investors evaluating company stability
* Financial analysis and research
* Educational tool for understanding bankruptcy models
* Fintech applications

---

## ⚡ Installation

```bash
git clone https://github.com/your-username/bankruptcy-risk-analyzer.git
cd bankruptcy-risk-analyzer
pip install -r requirements.txt
```

---

##  Usage

```bash
python app.py
```

Then input a stock ticker to get analysis.

For Vercel deployments, keep the project root set to this repository root and redeploy after pushing changes. `pyproject.toml` explicitly configures `app:app` as the FastAPI entrypoint so API requests are routed to the Python function.

---

##  Example

Input:

```
AAPL
```

Output:

```
Z-Score: 3.25  
Status: SAFE  
```

---

## 🔮 Future Improvements

*  Historical Z-score trends
*  Multi-company comparison
*  Web dashboard
*  Visualization charts
*  Integration with other financial models

---

##  Contributing

Contributions are welcome! Feel free to fork this repo and submit a pull request.

---

##  License

This project is open-source and available under the MIT License.

---

##  Author

Built with a focus on combining financial analysis and software engineering to create real-world fintech tools.
