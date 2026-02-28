from finance_data import get_stock_data, calculate_metrics
import pandas as pd

def analyze_portfolio(portfolio):
    results = []
    for symbol, weight in portfolio.items():
        df = get_stock_data(symbol)
        metrics = calculate_metrics(df)
        results.append({
            "Action": symbol,
            "Poids": weight,
            "Rendement": metrics['return']*100,
            "Risque": metrics['volatility']*100
        })
    return pd.DataFrame(results)