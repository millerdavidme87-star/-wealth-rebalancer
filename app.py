import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import yfinance as yf
from datetime import datetime, timedelta

st.set_page_config(page_title="ApexWealth & SmartMoney", page_icon="🌍", layout="wide")

@st.cache_data(ttl=3600)
def get_live_rates():
    rates = {"NGN": 1550.0, "GBP": 0.78, "EUR": 0.92, "CAD": 1.38, "ZAR": 18.0}
    for code in rates:
        try:
            d = yf.Ticker(f"{code}=X").history(period="1d")
            if not d.empty: rates[code] = float(d["Close"].iloc[-1])
        except Exception:
            pass
    return rates

live_rates = get_live_rates()

st.markdown("""
<div style="background: linear-gradient(135deg, #0F172A 0%, #1E3A8A 60%, #10B981 100%); padding: 22px 28px; border-radius: 16px; color: white; display: flex; align-items: center; justify-content: space-between; margin-bottom: 18px;">
  <div>
    <h1 style="margin: 0; font-size: 26px; color: white;">🌍 ApexWealth & SmartMoney AI</h1>
    <p style="margin: 6px 0 0 0; font-size: 14px; color: #E2E8F0;">5-Slot AI Budgeting • Health Score • Compound Wealth Simulator • Live Markets</p>
  </div>
  <svg width="85" height="60" viewBox="0 0 100 70" fill="none" xmlns="http://w3.org">
    <rect x="8" y="38" width="14" height="24" rx="3" fill="#60A5FA"/>
    <rect x="30" y="26" width="14" height="36" rx="3" fill="#34D399"/>
    <rect x="52" y="16" width="14" height="46" rx="3" fill="#FBBF24"/>
    <rect x="74" y="6" width="14" height="56" rx="3" fill="#F87171"/>
    <path d="M12 32 L36 20 L58 12 L82 4" stroke="white" stroke-width="3" stroke-linecap="round"/>
  </svg>
</div>
""", unsafe_allow_html=True)

st.sidebar.markdown("""
<div style="text-align: center; padding: 10px; background: #1E293B; border-radius: 12px; color: white; margin-bottom: 10px;">
  <div style="font-size: 24px;">💎</div>
  <div style="font-weight: bold; font-size: 15px;">APEXWEALTH AI</div>
  <div style="font-size: 11px; color: #94A3B8;">All-In-One Wealth Engine</div>
</div>
""", unsafe_allow_html=True)

user_name = st.sidebar.text_input("Your Name / Portfolio", value="David")
currencies = {
    "NGN (₦)": ("₦", live_rates["NGN"]), "USD ($)": ("$", 1.0),
    "GBP (£)": ("£", live_rates["GBP"]), "EUR (€)": ("€", live_rates["EUR"]),
    "CAD (C$)": ("C$", live_rates["CAD"]), "ZAR (R)": ("R", live_rates["ZAR"])
}
symbol, rate = currencies[st.sidebar.selectbox("Currency", list(currencies.keys()))]
if symbol != "$":
    st.sidebar.caption(f"📡 Live Rate: $1 = {symbol}{rate:,.2f}")

if "custom_cash" not in st.session_state:
    st.session_state.custom_cash = 25000.0 if symbol == "₦" else 100.0

q_vals = [5000, 25000, 500000, 10000000] if symbol == "₦" else [50, 500, 10000, 1000000]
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
    presets = [("Small Business / Hustle", "Business & Investing", total_cash * 0.35), ("Emergency Savings", "Savings & Safety", total_cash * 0.15), ("Food, Transport & Data", "Essential Needs", total_cash * 0.25), ("Gaming / Sneakers / Outing", "Impulse / Fun Wants", total_cash * 0.25), ("Coding / Skill Course", "Business & Investing", 0.0)]
    ai_rules = {"Business & Investing": 0.45, "Savings & Safety": 0.15, "Essential Needs": 0.25, "Impulse / Fun Wants": 0.15}
elif usd_eq < 5000:
    stage = "Middle-Income / Growing Earner"
    presets = [("Rent & Utility Bills", "Essential Needs", total_cash * 0.35), ("Treasury Bills / Mutual Funds", "Business & Investing", total_cash * 0.20), ("Emergency Buffer", "Savings & Safety", total_cash * 0.15), ("Family Support", "Essential Needs", total_cash * 0.15), ("Gaming / Lifestyle Upgrade", "Impulse / Fun Wants", total_cash * 0.15)]
    ai_rules = {"Business & Investing": 0.30, "Savings & Safety": 0.15, "Essential Needs": 0.45, "Impulse / Fun Wants": 0.10}
else:
    stage = "High-Net-Worth / Millionaire Tier"
    presets = [("Tech & Global Equities", "Business & Investing", total_cash * 0.45), ("Commercial Real Estate", "Business & Investing", total_cash * 0.25), ("Sovereign Dollar Bonds", "Savings & Safety", total_cash * 0.15), ("Family Office Expenses", "Essential Needs", total_cash * 0.05), ("Luxury Travel / Gaming Setup", "Impulse / Fun Wants", total_cash * 0.10)]
    ai_rules = {"Business & Investing": 0.70, "Savings & Safety": 0.20, "Essential Needs": 0.05, "Impulse / Fun Wants": 0.05}

st.sidebar.info(f"**AI Mode:** {stage}")

tab1, tab2, tab3, tab4 = st.tabs(["🧠 5-Slot AI & Health Score", "📈 Wealth Growth Simulator", "🎯 Goal Countdown", "📡 Live Market & Rebalancer"])

with tab1:
    cats = ["Business & Investing", "Savings & Safety", "Essential Needs", "Impulse / Fun Wants"]
    slot_data = []
    for i in range(5):
        c1, c2, c3 = st.columns([2.2, 1.8, 1.5])
        name = c1.text_input(f"Item {i+1}", value=presets[i][0], key=f"n_{i}_{total_cash}_{symbol}")
        cat = c2.selectbox(f"Category {i+1}", cats, index=cats.index(presets[i][1]), key=f"c_{i}_{total_cash}_{symbol}")
        amt = c3.number_input(f"Amount {i+1} ({symbol})", 0.0, value=round(float(presets[i][2]), 2), step=10.0, key=f"a_{i}_{total_cash}_{symbol}")
        slot_data.append({"Item": name, "Category": cat, "Your Amount": amt})

    df = pd.DataFrame(slot_data)
    planned = df["Your Amount"].sum()
    leftover = total_cash - planned

    # Calculate Financial Health Score (0-100)
    invest_save_pct = (df[df["Category"].isin(["Business & Investing", "Savings & Safety"])]["Your Amount"].sum() / total_cash) * 100
    fun_pct = (df[df["Category"] == "Impulse / Fun Wants"]["Your Amount"].sum() / total_cash) * 100
    score = int(max(10, min(100, 50 + (invest_save_pct * 0.8) - (max(0, fun_pct - 15) * 1.5) - (25 if planned > total_cash else 0))))

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("💰 Available Cash", f"{symbol}{total_cash:,.2f}")
    m2.metric("🧾 Total Planned", f"{symbol}{planned:,.2f}")
    m3.metric("🏦 Balance Left", f"{symbol}{leftover:,.2f}")
    m4.metric("🏆 Money Health Score", f"{score} / 100", "Strong!" if score >= 75 else "Needs Work")

    if planned > total_cash:
        st.error(f"🚨 Overspending Alert! You planned {symbol}{abs(leftover):,.2f} more than you have.")

    for cat in cats:
        sub = df[df["Category"] == cat]
        df.loc[sub.index, "AI Recommended"] = round((total_cash * ai_rules[cat]) / len(sub), 2) if len(sub) > 0 else 0.0
    df["Diff"] = df["AI Recommended"] - df["Your Amount"]

    ch1, ch2 = st.columns(2)
    with ch1:
        st.plotly_chart(px.pie(df, values="Your Amount", names="Item", hole=0.45, title="📊 Your 5-Slot Breakdown"), use_container_width=True)
    with ch2:
        fig = go.Figure([go.Bar(name="Your Plan", x=df["Item"], y=df["Your Amount"], marker_color="#EF4444"), go.Bar(name="AI Recommended", x=df["Item"], y=df["AI Recommended"], marker_color="#10B981")])
        fig.update_layout(barmode="group", title="🤖 Your Plan vs. AI Recommendation")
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

    out_df = pd.DataFrame({"Slot": df["Item"], "Category": df["Category"], "Your Plan": df["Your Amount"].apply(lambda x: f"{symbol}{x:,.2f}"), "AI Recommended": df["AI Recommended"].apply(lambda x: f"{symbol}{x:,.2f}"), "AI Verdict": verdicts})
    st.dataframe(out_df, use_container_width=True, hide_index=True)
    st.download_button("📥 Download My AI Plan (CSV)", out_df.to_csv(index=False).encode("utf-8"), f"{user_name}_Plan.csv", "text/csv", type="primary")

with tab2:
    st.subheader("📈 Compound Wealth Simulator (Why Investing Beats Idle Cash)")
    sc1, sc2, sc3 = st.columns(3)
    start_amt = sc1.number_input(f"Starting Investment ({symbol})", 0.0, value=float(total_cash), step=100.0)
    monthly_add = sc2.number_input(f"Monthly Addition ({symbol})", 0.0, value=round(float(total_cash * 0.2), 2), step=50.0)
    years = sc3.slider("Years to Grow", 1, 15, 5)

    months = list(range(0, years * 12 + 1))
    idle_cash, safe_save, high_growth = [], [], []
    v_idle, v_safe, v_grow = start_amt, start_amt, start_amt
    for m in months:
        idle_cash.append(v_idle)
        safe_save.append(v_safe)
        high_growth.append(v_grow)
        v_idle += monthly_add
        v_safe = (v_safe + monthly_add) * (1 + 0.14 / 12)
        v_grow = (v_grow + monthly_add) * (1 + 0.24 / 12)

    g1, g2, g3 = st.columns(3)
    g1.metric("Idle Cash (0% Growth)", f"{symbol}{idle_cash[-1]:,.2f}")
    g2.metric("Treasury / Savings (~14%/yr)", f"{symbol}{safe_save[-1]:,.2f}", f"+{symbol}{safe_save[-1]-idle_cash[-1]:,.2f}")
    g3.metric("Business / Tech Stocks (~24%/yr)", f"{symbol}{high_growth[-1]:,.2f}", f"+{symbol}{high_growth[-1]-idle_cash[-1]:,.2f}")

