import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import yfinance as yf

st.set_page_config(page_title="ApexWealth & SmartMoney", page_icon="🌍", layout="wide")

st.markdown("""
<div style="background: linear-gradient(135deg, #0F172A 0%, #1E3A8A 60%, #10B981 100%); padding: 24px 30px; border-radius: 16px; color: white; display: flex; align-items: center; justify-content: space-between; margin-bottom: 20px;">
  <div>
    <h1 style="margin: 0; font-size: 28px; color: white;">🌍 ApexWealth & SmartMoney AI</h1>
    <p style="margin: 6px 0 0 0; font-size: 15px; color: #E2E8F0;">Smart spending, mistake prevention & global wealth growth—built for <b>₦1,000 to ₦100,000,000+</b>.</p>
  </div>
  <svg width="90" height="65" viewBox="0 0 100 70" fill="none" xmlns="http://w3.org">
    <rect x="8" y="38" width="14" height="24" rx="3" fill="#60A5FA"/>
    <rect x="30" y="26" width="14" height="36" rx="3" fill="#34D399"/>
    <rect x="52" y="16" width="14" height="46" rx="3" fill="#FBBF24"/>
    <rect x="74" y="6" width="14" height="56" rx="3" fill="#F87171"/>
    <path d="M12 32 L36 20 L58 12 L82 4" stroke="white" stroke-width="3" stroke-linecap="round"/>
  </svg>
</div>
""", unsafe_allow_html=True)

st.sidebar.markdown("""
<div style="text-align: center; padding: 12px; background: #1E293B; border-radius: 12px; color: white; margin-bottom: 12px;">
  <div style="font-size: 28px;">💎</div>
  <div style="font-weight: bold; font-size: 16px;">APEXWEALTH AI</div>
  <div style="font-size: 11px; color: #94A3B8;">Smart Money Engine</div>
</div>
""", unsafe_allow_html=True)

user_name = st.sidebar.text_input("Your Name / Portfolio", value="David")
currencies = {
    "NGN (₦)": ("₦", 1500), "USD ($)": ("$", 1), "GBP (£)": ("£", 0.78),
    "EUR (€)": ("€", 0.92), "CAD (C$)": ("C$", 1.38), "ZAR (R)": ("R", 18.0)
}
symbol, rate = currencies[st.sidebar.selectbox("Currency", list(currencies.keys()))]

st.sidebar.markdown("**⚡ Quick Amount Presets:**")
if "custom_cash" not in st.session_state:
    st.session_state.custom_cash = 25000.0 if symbol == "₦" else 100.0

q_vals = [5000, 25000, 500000, 10000000] if symbol == "₦" else [100, 1000, 50000, 1000000]
qb1, qb2 = st.sidebar.columns(2)
if qb1.button(f"{symbol}{q_vals[0]:,}", use_container_width=True): st.session_state.custom_cash = float(q_vals[0])
if qb2.button(f"{symbol}{q_vals[1]:,}", use_container_width=True): st.session_state.custom_cash = float(q_vals[1])
if qb1.button(f"{symbol}{q_vals[2]:,}", use_container_width=True): st.session_state.custom_cash = float(q_vals[2])
if qb2.button(f"{symbol}{q_vals[3]:,}", use_container_width=True): st.session_state.custom_cash = float(q_vals[3])

total_cash = st.sidebar.number_input(
    f"Exact Amount ({symbol})", min_value=1.0, value=float(st.session_state.custom_cash),
    step=100.0 if symbol == "₦" else 10.0, format="%.2f"
)
st.session_state.custom_cash = total_cash

usd_eq = total_cash / rate
if usd_eq < 200:
    stage = "Starter / Hustle Builder"
    presets = [
        ("Small Business / Hustle", "Business & Investing", total_cash * 0.35),
        ("Emergency Savings", "Savings & Safety", total_cash * 0.15),
        ("Food, Transport & Data", "Essential Needs", total_cash * 0.25),
        ("Gaming / Sneakers / Outing", "Impulse / Fun Wants", total_cash * 0.25),
        ("Coding / Skill Course", "Business & Investing", 0.0)
    ]
    ai_rules = {"Business & Investing": 0.45, "Savings & Safety": 0.15, "Essential Needs": 0.25, "Impulse / Fun Wants": 0.15}
elif usd_eq < 5000:
    stage = "Middle-Income / Growing Earner"
    presets = [
        ("Rent & Utility Bills", "Essential Needs", total_cash * 0.35),
        ("Treasury Bills / Mutual Funds", "Business & Investing", total_cash * 0.20),
        ("Emergency Buffer", "Savings & Safety", total_cash * 0.15),
        ("Family Support", "Essential Needs", total_cash * 0.15),
        ("Gaming / Lifestyle Upgrade", "Impulse / Fun Wants", total_cash * 0.15)
    ]
    ai_rules = {"Business & Investing": 0.30, "Savings & Safety": 0.15, "Essential Needs": 0.45, "Impulse / Fun Wants": 0.10}
else:
    stage = "High-Net-Worth / Millionaire Tier"
    presets = [
        ("Tech & Global Equities", "Business & Investing", total_cash * 0.45),
        ("Commercial Real Estate", "Business & Investing", total_cash * 0.25),
        ("Sovereign Dollar Bonds", "Savings & Safety", total_cash * 0.15),
        ("Family Office Expenses", "Essential Needs", total_cash * 0.05),
        ("Luxury Travel / Gaming Setup", "Impulse / Fun Wants", total_cash * 0.10)
    ]
    ai_rules = {"Business & Investing": 0.70, "Savings & Safety": 0.20, "Essential Needs": 0.05, "Impulse / Fun Wants": 0.05}

st.sidebar.info(f"**AI Mode:** {stage}")

tab1, tab2 = st.tabs(["🧠 5-Slot Real-Life AI Planner", "📈 Live Market & Millionaire Rebalancer"])

with tab1:
    vc1, vc2, vc3, vc4 = st.columns(4)
    vc1.info("🚀 **Business & Investing**\n\nGrows your future wealth")
    vc2.success("🛡️ **Savings & Safety**\n\nProtects against emergencies")
    vc3.warning("🏠 **Essential Needs**\n\nFood, rent, transport & bills")
    vc4.error("🎮 **Impulse / Fun Wants**\n\nGaming, outings & lifestyle")

    st.subheader(f"Enter Any 5 Things You Are Facing ({symbol}{total_cash:,.2f})")
    cats = ["Business & Investing", "Savings & Safety", "Essential Needs", "Impulse / Fun Wants"]
    slot_data = []

    for i in range(5):
        c1, c2, c3 = st.columns([2, 2, 1.5])
        name = c1.text_input(f"Item {i+1}", value=presets[i][0], key=f"n_{i}_{total_cash}_{symbol}")
        cat = c2.selectbox(f"Category {i+1}", cats, index=cats.index(presets[i][1]), key=f"c_{i}_{total_cash}_{symbol}")
        amt = c3.number_input(f"Amount {i+1} ({symbol})", 0.0, value=round(float(presets[i][2]), 2), step=10.0, key=f"a_{i}_{total_cash}_{symbol}")
        slot_data.append({"Item": name, "Category": cat, "Your Amount": amt})

    df = pd.DataFrame(slot_data)
    planned = df["Your Amount"].sum()
    leftover = total_cash - planned

    m1, m2, m3 = st.columns(3)
    m1.metric("💰 Available Cash", f"{symbol}{total_cash:,.2f}")
    m2.metric("🧾 Total Planned", f"{symbol}{planned:,.2f}")
    m3.metric("🏦 Balance Left", f"{symbol}{leftover:,.2f}")

    if planned > total_cash:
        st.error(f"🚨 Overspending Alert! You planned {symbol}{abs(leftover):,.2f} more than you have.")

    for cat in cats:
        sub = df[df["Category"] == cat]
        ideal = (total_cash * ai_rules[cat]) / len(sub) if len(sub) > 0 else 0.0
        df.loc[sub.index, "AI Recommended"] = round(ideal, 2)

    df["Diff"] = df["AI Recommended"] - df["Your Amount"]

    ch1, ch2 = st.columns(2)
    with ch1:
        st.plotly_chart(px.pie(df, values="Your Amount", names="Item", hole=0.45, title="📊 Your 5-Slot Plan"), use_container_width=True)
    with ch2:
        fig = go.Figure([
            go.Bar(name="Your Plan", x=df["Item"], y=df["Your Amount"], marker_color="#EF4444"),
            go.Bar(name="AI Recommended", x=df["Item"], y=df["AI Recommended"], marker_color="#10B981")
        ])
        fig.update_layout(barmode="group", title="🤖 What AI Says You Should Invest In")
        st.plotly_chart(fig, use_container_width=True)

    verdicts = []
    thresh = max(1.0, total_cash * 0.01)
    for _, r in df.iterrows():
        if r["Category"] == "Impulse / Fun Wants" and r["Diff"] < -thresh:
            verdicts.append(f"🛑 CUT SPENDING by {symbol}{abs(r['Diff']):,.2f}")
        elif r["Category"] in ["Business & Investing", "Savings & Safety"] and r["Diff"] > thresh:
            verdicts.append(f"🚀 INVEST {symbol}{r['Diff']:,.2f} MORE")
        elif abs(r["Diff"]) <= thresh:
            verdicts.append("✅ ON TARGET")
        else:
            verdicts.append(f"🟢 SAFE ({symbol}{abs(r['Diff']):,.2f} buffer)")

    out_df = pd.DataFrame({
        "Real-Life Slot": df["Item"], "Category": df["Category"],
        "Your Plan": df["Your Amount"].apply(lambda x: f"{symbol}{x:,.2f}"),
        "AI Recommended": df["AI Recommended"].apply(lambda x: f"{symbol}{x:,.2f}"),
        "AI Verdict": verdicts
    })
    st.dataframe(out_df, use_container_width=True, hide_index=True)
    st.download_button("📥 Download My AI Plan (CSV)", out_df.to_csv(index=False).encode("utf-8"), f"{user_name}_Plan.csv", "text/csv", type="primary")

with tab2:
    st.subheader("📡 Live Global Market Feed")
    tickers = {"🍎 Apple (AAPL)": "AAPL", "🟢 Nvidia (NVDA)": "NVDA", "🇺🇸 S&P 500 (SPY)": "SPY", "₿ Bitcoin (BTC)": "BTC-USD"}
    m_cols = st.columns(4)
    for idx, (label, sym) in enumerate(tickers.items()):
        try:
            hist = yf.Ticker(sym).history(period="2d")
            if len(hist) >= 2:
                cp, pp = hist["Close"].iloc[-1], hist["Close"].iloc[-2]
                m_cols[idx].metric(label, f"${cp:,.2f}", f"{((cp - pp) / pp) * 100:+.2f}%")
            elif len(hist) == 1:
                m_cols[idx].metric(label, f"${hist['Close'].iloc[-1]:,.2f}")
            else:
                m_cols[idx].metric(label, "Market Closed")
        except Exception:
            m_cols[idx].metric(label, "Loading...")

    st.divider()
    st.subheader(f"📈 ApexWealth Institutional Rebalancer ({symbol})")
    strat = st.selectbox("Wealth Strategy", ["Balanced (40/25/20/15)", "Conservative (20/30/45/5)", "Aggressive (55/15/5/25)"])
    if "Conservative" in strat:
        targets = {"Tech Equities": 0.20, "Real Estate": 0.30, "Sovereign Bonds": 0.45, "Venture Capital": 0.05}
    elif "Aggressive" in strat:
        targets = {"Tech Equities": 0.55, "Real Estate": 0.15, "Sovereign Bonds": 0.05, "Venture Capital": 0.25}
    else:
        targets = {"Tech Equities": 0.40, "Real Estate": 0.25, "Sovereign Bonds": 0.20, "Venture Capital": 0.15}

    c1, c2, c3, c4 = st.columns(4)
    w_tech = c1.number_input(f"Tech Equities ({symbol})", 0.0, value=round(float(total_cash * 0.52), 2), step=10.0)
