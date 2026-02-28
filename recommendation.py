def get_recommendation(metrics):
    if metrics['return'] > 0.1 and metrics['volatility'] < 0.2:
        return "Acheter"
    elif metrics['volatility'] > 0.3:
        return "Prudence"
    else:
        return "Conserver"