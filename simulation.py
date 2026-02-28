import yfinance as yf
import numpy as np
import pandas as pd

def monte_carlo_simulation(symbol, num_simulations=500, days=252):
    df = yf.download(symbol, period="1y")
    S0 = df['Close'][-1]
    returns = df['Close'].pct_change().dropna()
    mu = returns.mean()
    sigma = returns.std()

    simulations = pd.DataFrame()
    for i in range(num_simulations):
        prices = [S0]
        for _ in range(days):
            price = prices[-1] * np.exp(np.random.normal(mu, sigma))
            prices.append(price)
        simulations[i] = prices
    return simulations