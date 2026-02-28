import yfinance as yf
import pandas as pd
import numpy as np

def get_stock_data(symbol):
    df = yf.download(symbol, period="1y")
    df = df[['Close']]
    return df

def calculate_metrics(df):
    df['Return'] = df['Close'].pct_change()
    mean_return = df['Return'].mean() * 252  # annualisé
    volatility = df['Return'].std() * np.sqrt(252)
    return {"return": mean_return, "volatility": volatility}