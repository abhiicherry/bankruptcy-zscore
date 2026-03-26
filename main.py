
import numpy as np


Market_Data ={"Share Price": 10, "Shares Outstanding": 10, "Interest Expense": 400,"Revenue": 15000, "EBIT": 2500, "EBITDA": 3000, "Net Income": 1500, "Net Income": 1500, "Tax Expense": 600, "Total Assets": 20000, "Total Debt": 8000, "Total Liabilities": 12000, "Cash Equivalents": 2000, "Retained Earnings": -500, "Cash Flow from Financing": 1000, "Free Cash Flow": 1500, "Working Capital": 2000, "Price to Earnings Ratio": 6.67, "Operating Cash Flow": 2800, "Capital Expenditures": 800, "Return on Assets": 7.5} ; 

def calculate_intrinsic_value(market_data):
   
    fcf = market_data["Free Cash Flow"]
    capex = market_data["Capital Expenditures"]

    intrinsic_value = fcf - capex
    
    return intrinsic_value
intrinsic_value = calculate_intrinsic_value(Market_Data)

def Enterprise_Value(market_data):

    share_price = market_data["Share Price"]
    shares_outstanding = market_data["Shares Outstanding"]  
    market_cap = share_price * shares_outstanding
    total_debt = market_data["Total Debt"]
    cash= market_data["Cash Equivalents"]

    enterprise_value = market_cap + total_debt - cash

    return enterprise_value
enterprise_value = Enterprise_Value(Market_Data)

EV_Calculation= enterprise_value / Market_Data["EBITDA"]

def Return_on_Invested_Capital(Market_Data):
    ebit = Market_Data["EBIT"]
    Tax_Rate = Market_Data["Tax Expense"] / Market_Data["EBITDA"] - Market_Data["Interest Expense"] / Market_Data["EBITDA"]

    NOPAT = ebit * (1 - Tax_Rate)
    return NOPAT
NOPAT = Return_on_Invested_Capital(Market_Data)


def return_on_equity(market_data):

    Net_Profit_Margin = market_data["Net Income"] / market_data["Revenue"] 
    assert_turnover = market_data["Revenue"] / market_data["Total Assets"]
    equity_multiplier = market_data["Total Assets"] / (market_data["Total Assets"] - market_data["Total Liabilities"])

    roe = Net_Profit_Margin * assert_turnover * equity_multiplier
    return roe
ROE = return_on_equity(Market_Data)

def altzman(market_data):
    working_capital = market_data["Working Capital"]
    retained_earnings = market_data["Retained Earnings"]
    ebit = market_data["EBIT"]
    market_value_equity = market_data["Share Price"] * market_data["Shares Outstanding"]
    total_assets = market_data["Total Assets"]

    z_score = (1.2 * (working_capital / total_assets)) + (1.4 * (retained_earnings / total_assets)) + (3.3 * (ebit / total_assets)) + (0.6 * (market_value_equity / total_assets))
    
    return z_score
Z_Score = altzman(Market_Data)

Roic = NOPAT / Market_Data["Total Assets"] - Market_Data["Total Liabilities"] if (Market_Data["Total Assets"] - Market_Data["Total Liabilities"]) != 0 else 0
print(f"Return on Invested Capital (ROIC): {Roic}")
print(f"Intrinsic Value: {intrinsic_value}")
print(f"Enterprise Value: {enterprise_value}")      
print(f"EV/EBITDA: {EV_Calculation}")
print(f"Return on Invested Capital (NOPAT): {NOPAT}")
print(f"Return on Equity (ROE): {ROE}")


if Z_Score < 1.8:
    print("The company is in financial distress and may be at risk of bankruptcy.")
elif 1.8 <= Z_Score < 3.0:
    print("The company is in a gray area and may be at risk of financial distress.")
else:    print(f"The company is financially healthy and has a low risk of bankruptcy.")

if return_on_equity(Market_Data) > 15:
    print(f"The company has a strong return on equity of {ROE}%, indicating efficient use of shareholders' equity.")
else:   print(f"The company has a weak return on equity of {ROE}%, indicating inefficient use of shareholders' equity.")

if EV_Calculation < 10:
    print(f"The company is undervalued with an EV/EBITDA ratio of {EV_Calculation}, suggesting it may be a good investment opportunity.")
else:   print(f"The company is overvalued with an EV/EBITDA ratio of {EV_Calculation}, suggesting it may not be a good investment opportunity.")