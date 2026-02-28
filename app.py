import streamlit as st
import yfinance as yf
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import datetime

# -----------------------------
# Configuration Streamlit
# -----------------------------
st.set_page_config(page_title="Copilote Invest", layout="wide", page_icon="📊")

# -----------------------------
# CSS personnalisé (inchangé)
# -----------------------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@700;900&family=DM+Sans:wght@300;400;500;600&display=swap');

/* Base */
html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
    background: linear-gradient(145deg, #f5f7fc 0%, #e9eef4 100%);
    color: #0a1a3a;
}

h1, h2, h3 {
    font-family: 'Playfair Display', serif;
    font-weight: 900;
    color: #0a1a3a;
}

/* Métriques */
div[data-testid="metric-container"] {
    background: white;
    border-radius: 20px;
    padding: 1.5rem 1rem;
    box-shadow: 0 10px 25px -8px rgba(10,26,58,0.1);
    border-bottom: 4px solid #c9a84c;
    transition: transform 0.2s ease, box-shadow 0.2s ease;
}
div[data-testid="metric-container"]:hover {
    transform: translateY(-4px);
    box-shadow: 0 20px 30px -10px rgba(10,26,58,0.15);
}

/* Boutons */
.stButton > button {
    background: linear-gradient(135deg, #0a1a3a, #1a2d5a);
    color: #c9a84c;
    border: none;
    border-radius: 40px;
    font-weight: 600;
    padding: 0.6rem 2rem;
    box-shadow: 0 8px 18px -6px #0a1a3a40;
    transition: all 0.2s;
}
.stButton > button:hover {
    background: linear-gradient(135deg, #c9a84c, #e0c36b);
    color: #0a1a3a;
    transform: scale(1.02);
}

/* Inputs */
.stTextInput > div > div > input {
    border-radius: 30px;
    border: 1px solid #d0d9e8;
    padding: 0.75rem 1.5rem;
    box-shadow: inset 0 2px 5px #00000008;
}

/* Tabs */
.stTabs [data-baseweb="tab-list"] {
    gap: 8px;
}
.stTabs [data-baseweb="tab"] {
    background: white;
    border-radius: 40px;
    padding: 0.5rem 1.8rem;
    font-weight: 600;
    font-size: 0.8rem;
    letter-spacing: 1px;
    color: #5a6b8c;
    border: 1px solid #d8e0ec;
}
.stTabs [aria-selected="true"] {
    background: #0a1a3a;
    color: #c9a84c;
    border-color: #0a1a3a;
}
</style>
""", unsafe_allow_html=True)

# -----------------------------
# En-tête de la plateforme
# -----------------------------
col_logo, col_date = st.columns([3, 1])
with col_logo:
    st.markdown("""
    <div style="margin-bottom: -1rem;">
        <span style="font-size:0.6rem;letter-spacing:6px;color:#c9a84c;font-weight:600;">ANALYSE BOURSIÈRE TEMPS RÉEL</span>
        <h1 style="font-size:3rem;">Copilote <span style="color:#c9a84c;">Invest</span></h1>
    </div>
    """, unsafe_allow_html=True)
with col_date:
    now = datetime.datetime.now()
 

st.markdown("---")

# -----------------------------
# Initialisation session state
# -----------------------------
if "portfolio" not in st.session_state:
    st.session_state.portfolio = []  # liste de (symbol, weight)

# -----------------------------
# Sidebar de configuration
# -----------------------------
with st.sidebar:
    st.image("favicon.png", width=60)  # Remplacez par le nom de votre fichier

    st.markdown("## Paramètres")
    
    # Dictionnaire des noms d'entreprises
    company_names = {
        "AAPL": "Apple Inc.",
        "MSFT": "Microsoft Corporation",
        "GOOGL": "Alphabet Inc. (Google)",
        "AMZN": "Amazon.com Inc.",
        "TSLA": "Tesla Inc.",
        "META": "Meta Platforms Inc.",
        "NVDA": "NVIDIA Corporation",
        "JPM": "JPMorgan Chase & Co.",
        "V": "Visa Inc.",
        "JNJ": "Johnson & Johnson"
    }
    default_symbols = list(company_names.keys())
    symbol_options = default_symbols + ["Autre..."]

    # Fonction de formatage pour afficher le nom
    def format_symbol(sym):
        if sym == "Autre...":
            return "🔍 Autre symbole..."
        return f"{sym} – {company_names.get(sym, '')}"

    symbol_option = st.selectbox(
        "Choisir un symbole",
        options=symbol_options,
        format_func=format_symbol,
        index=0
    )

    if symbol_option == "Autre...":
        symbol = st.text_input("Saisir un symbole personnalisé", value="AAPL").upper()
    else:
        symbol = symbol_option

    col_per1, col_per2 = st.columns(2)
    with col_per1:
        period = st.selectbox("Période", ["1mo", "3mo", "6mo", "1y", "2y", "5y"], index=3)
    with col_per2:
        interval = st.selectbox("Intervalle", ["1d", "1wk", "1mo"], index=0)
    
    st.markdown("---")
    st.markdown("### Mon portefeuille")
    if st.button("➕ Ajouter l'action au portefeuille"):
        if symbol not in [s for s,_ in st.session_state.portfolio]:
            st.session_state.portfolio.append((symbol, 0.0))
    for i, (sym, w) in enumerate(st.session_state.portfolio):
        col_s, col_w, col_del = st.columns([2,2,1])
        with col_s:
            st.write(sym)
        with col_w:
            st.session_state.portfolio[i] = (sym, st.slider("", 0, 100, int(w*100), key=f"w_{sym}")/100)
        with col_del:
            if st.button("🗑️", key=f"del_{sym}"):
                st.session_state.portfolio.pop(i)
                st.rerun()
    if st.session_state.portfolio:
        total_weight = sum(w for _,w in st.session_state.portfolio)
        if total_weight != 1.0:
            st.warning(f"Poids total : {total_weight*100:.1f}% (doit être 100%)")

# -----------------------------
# Récupération des données (avec cache)
# -----------------------------
@st.cache_data(ttl=600)
def load_data(symbol, period, interval):
    ticker = yf.Ticker(symbol)
    hist = ticker.history(period=period, interval=interval)
    info = ticker.info
    return hist, info

with st.spinner("Chargement des données..."):
    data, info = load_data(symbol, period, interval)
if data.empty:
    st.error("Données non disponibles pour ce symbole.")
    st.stop()

prix_actuel = data['Close'].iloc[-1]
variation = data['Close'].pct_change().iloc[-1] * 100
rendement_annuel = (data['Close'].iloc[-1] / data['Close'].iloc[0] - 1) * 100
volatilite = data['Close'].pct_change().std() * (252**0.5) * 100

# -----------------------------
# Métriques enrichies
# -----------------------------
st.markdown("### 📊 Vue d'ensemble")
col1, col2, col3, col4, col5 = st.columns(5)
with col1:
    st.metric("Prix actuel", f"${prix_actuel:.2f}", f"{variation:+.2f}%")
with col2:
    st.metric("Rendement (période)", f"{rendement_annuel:.2f}%")
with col3:
    st.metric("Volatilité (an.)", f"{volatilite:.2f}%")
with col4:
    pe = info.get('trailingPE', 'N/A')
    st.metric("P/E", pe if pe == 'N/A' else f"{pe:.2f}")
with col5:
    mcap = info.get('marketCap', 'N/A')
    if mcap != 'N/A':
        mcap_str = f"${mcap/1e9:.2f}Md" if mcap > 1e9 else f"${mcap/1e6:.2f}M"
    else:
        mcap_str = 'N/A'
    st.metric("Cap. boursière", mcap_str)

# Deuxième ligne de métriques
col6, col7, col8, col9, col10 = st.columns(5)
with col6:
    div_yield = info.get('dividendYield', 0)
    if div_yield:
        st.metric("Dividende", f"{div_yield*100:.2f}%")
    else:
        st.metric("Dividende", "N/A")
with col7:
    high52 = info.get('fiftyTwoWeekHigh', 'N/A')
    st.metric("+52 sem.", f"${high52:.2f}" if high52!='N/A' else 'N/A')
with col8:
    low52 = info.get('fiftyTwoWeekLow', 'N/A')
    st.metric("-52 sem.", f"${low52:.2f}" if low52!='N/A' else 'N/A')
with col9:
    beta = info.get('beta', 'N/A')
    st.metric("Beta", f"{beta:.2f}" if beta!='N/A' else 'N/A')
with col10:
    volume = info.get('volume', 'N/A')
    st.metric("Volume", f"{volume/1e6:.1f}M" if volume!='N/A' else 'N/A')

st.markdown("---")

# -----------------------------
# Onglets (sans chatbot)
# -----------------------------
tab1, tab2, tab3, tab4 = st.tabs(["📈 Graphique avancé", "📑 Données fondamentales", "📰 Actualités & Sentiment", "📁 Portefeuille"])

# ---------- Onglet 1 : Graphique interactif ----------
with tab1:
    st.subheader("Analyse technique")
    ma_short = st.slider("Moyenne mobile courte (jours)", 5, 50, 20)
    ma_long = st.slider("Moyenne mobile longue (jours)", 20, 200, 50)
    
    fig = make_subplots(rows=3, cols=1, shared_xaxes=True, 
                         vertical_spacing=0.03, row_heights=[0.6, 0.2, 0.2],
                         subplot_titles=(f"Cours {symbol}", "Volume", "Performance cumulée"))
    
    # Chandeliers
    fig.add_trace(go.Candlestick(x=data.index,
                                  open=data['Open'],
                                  high=data['High'],
                                  low=data['Low'],
                                  close=data['Close'],
                                  name='OHLC'), row=1, col=1)
    
    # Moyennes mobiles
    data['MA_short'] = data['Close'].rolling(window=ma_short).mean()
    data['MA_long'] = data['Close'].rolling(window=ma_long).mean()
    fig.add_trace(go.Scatter(x=data.index, y=data['MA_short'], line=dict(color='#c9a84c', width=1.5), name=f'MM {ma_short}'), row=1, col=1)
    fig.add_trace(go.Scatter(x=data.index, y=data['MA_long'], line=dict(color='#0a1a3a', width=1.5, dash='dash'), name=f'MM {ma_long}'), row=1, col=1)
    
    # Volume
    colors = ['#2ecc71' if data['Close'].iloc[i] >= data['Open'].iloc[i] else '#e74c3c' for i in range(len(data))]
    fig.add_trace(go.Bar(x=data.index, y=data['Volume'], name='Volume', marker_color=colors), row=2, col=1)
    
    # Performance cumulée
    perf = (data['Close'] / data['Close'].iloc[0] - 1) * 100
    fig.add_trace(go.Scatter(x=data.index, y=perf, fill='tozeroy', line=dict(color='#1f77b4'), name='Performance %'), row=3, col=1)
    
    fig.update_layout(height=700, showlegend=False, template='plotly_white', 
                      hovermode='x unified', margin=dict(l=50,r=20,b=50,t=50))
    fig.update_xaxes(rangeslider_visible=False)
    st.plotly_chart(fig, use_container_width=True)

# ---------- Onglet 2 : Données fondamentales ----------
with tab2:
    st.subheader("Résultats financiers")
    fundamentals = {
        "Bénéfice par action (EPS)": info.get('trailingEps', 'N/A'),
        "Ratio cours/bénéfice (P/E)": info.get('trailingPE', 'N/A'),
        "Ratio PEG": info.get('pegRatio', 'N/A'),
        "Croissance du bénéfice (YoY)": info.get('earningsQuarterlyGrowth', 'N/A'),
        "Marge brute": info.get('grossMargins', 'N/A'),
        "Marge opérationnelle": info.get('operatingMargins', 'N/A'),
        "Endettement / Fonds propres": info.get('debtToEquity', 'N/A'),
        "Retour sur capitaux propres (ROE)": info.get('returnOnEquity', 'N/A'),
    }
    df_fund = pd.DataFrame(list(fundamentals.items()), columns=['Indicateur', 'Valeur'])
    st.dataframe(df_fund, use_container_width=True, hide_index=True)

# ---------- Onglet 3 : Actualités & Sentiment (simulé) ----------
with tab3:
    st.subheader("Dernières actualités")
    news_data = [
        {"titre": f"{symbol} dépasse les attentes au T4", "source": "Bloomberg", "date": "2025-02-20", "sentiment": "positif"},
        {"titre": f"Nouveau produit révolutionnaire chez {symbol}", "source": "Reuters", "date": "2025-02-18", "sentiment": "positif"},
        {"titre": f"Les analystes relèvent leur objectif de cours", "source": "WSJ", "date": "2025-02-15", "sentiment": "neutre"},
    ]
    for news in news_data:
        col_n1, col_n2 = st.columns([0.1, 0.9])
        with col_n1:
            emoji = "🟢" if news['sentiment'] == 'positif' else "🟡" if news['sentiment']=='neutre' else "🔴"
            st.markdown(f"### {emoji}")
        with col_n2:
            st.markdown(f"**{news['titre']}**  \n{news['source']} • {news['date']}")
        st.markdown("---")

# ---------- Onglet 4 : Portefeuille ----------
with tab4:
    st.subheader("Répartition du portefeuille")
    if not st.session_state.portfolio:
        st.info("Ajoutez des actions depuis la barre latérale.")
    else:
        capital_total = 100000  # exemple
        data_pf = []
        for sym, w in st.session_state.portfolio:
            try:
                ticker_pf = yf.Ticker(sym)
                price = ticker_pf.history(period="1d")['Close'].iloc[-1]
            except:
                price = 0
            amount = capital_total * w
            data_pf.append({"Symbole": sym, "Poids": f"{w*100:.1f}%", "Montant (€)": f"{amount:,.0f}", "Prix": f"${price:.2f}"})
        
        df_pf = pd.DataFrame(data_pf)
        st.dataframe(df_pf, use_container_width=True, hide_index=True)
        
        # Camembert
        fig_pie = go.Figure(data=[go.Pie(labels=[s for s,_ in st.session_state.portfolio],
                                          values=[w for _,w in st.session_state.portfolio],
                                          hole=0.4,
                                          marker_colors=['#0a1a3a', '#c9a84c', '#4a6fa5', '#e0c36b'])])
        fig_pie.update_layout(height=400, showlegend=True, margin=dict(l=20,r=20,t=30,b=20))
        st.plotly_chart(fig_pie, use_container_width=True)

# -----------------------------
# Pied de page
# -----------------------------
st.markdown("---")
