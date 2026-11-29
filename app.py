import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import yfinance as yf
from datetime import datetime, timedelta
from supabase import create_client

st.set_page_config(page_title="ApexWealth & SmartMoney AI", page_icon="🌍", layout="wide")

@st.cache_resource
def init_db():
    try:
        return create_client(st.secrets["SUPABASE_URL"], st.secrets["SUPABASE_KEY"])
    except Exception:
        return None

supabase = init_db()

@st.cache_data(ttl=3600)
def get_live_rates():
    rates = {"NGN": 1550.0, "GBP": 0.78, "EUR": 0.92, "CAD": 1.38, "ZAR": 18.0}
    for code in rates:
        try:
            d = yf.Ticker(f"{code}=X").history(period="1d")
            if not d.empty:
                rates[code] = float(d["Close"].iloc[-1])
        except Exception:
            pass
    return rates

live_rates = get_live_rates()

# ==================== HEADER BANNER ====================
st.markdown("""
<div style="background:linear-gradient(135deg,#0F172A 0%,#1E3A8A 55%,#059669 100%);padding:22px 28px;border-radius:16px;color:white;display:flex;align-items:center;justify-content:space-between;margin-bottom:18px;">
  <div>
    <div style="background:rgba(16,185,129,0.2);border:1px solid #34D399;color:#6EE7B7;padding:2px 10px;border-radius:20px;font-size:11px;font-weight:bold;display:inline-block;margin-bottom:6px;">⚡ NEXT-GEN AI WEALTH ENGINE</div>
    <h1 style="margin:0;font-size:26px;color:white;">🌍 ApexWealth & SmartMoney AI</h1>
    <p style="margin:6px 0 0 0;font-size:14px;color:#E2E8F0;">5-Slot AI Budgeting • Health Score • USD Millionaire Simulator • Live Global Markets</p>
  </div>
  <svg width="100" height="70" viewBox="0 0 120 80" fill="none" xmlns="http://w3.org">
    <rect x="14" y="44" width="14" height="26" rx="4" fill="#60A5FA"/>
    <rect x="36" y="32" width="14" height="38" rx="4" fill="#34D399"/>
    <rect x="58" y="20" width="14" height="50" rx="4" fill="#FBBF24"/>
    <rect x="80" y="8" width="14" height="62" rx="4" fill="#F472B6"/>
    <path d="M18 36 L44 24 L66 14 L92 4" stroke="#FFFFFF" stroke-width="3.5" stroke-linecap="round"/>
    <circle cx="92" cy="4" r="4.5" fill="#FBBF24"/>
  </svg>
</div>
""", unsafe_allow_html=True)

# ==================== SIDEBAR ====================
st.sidebar.markdown("""
<div style="text-align:center;padding:12px;background:#0F172A;border-radius:12px;color:white;margin-bottom:12px;border:1px solid #334155;">
  <div style="font-size:24px;">💎</div>
  <div style="font-weight:bold;font-size:15px;">APEXWEALTH CLOUD</div>
  <div style="font-size:11px;color:#34D399;">10/10 Commercial Edition</div>
</div>
""", unsafe_allow_html=True)

user_id = st.sidebar.text_input("🔑 Account Email / Username", value="david@apexwealth.app").strip().lower()

if supabase and st.sidebar.button("☁️ Load Saved Cloud Plan", use_container_width=True):
    try:
        res = supabase.table("user_plans").select("plan_data").eq("user_id", user_id).execute()
        if res.data:
            saved = res.data[0].get("plan_data", {})
            st.session_state.custom_cash = float(saved.get("total_cash", 25000.0))
            st.session_state.loaded_slots = saved.get("slots", None)
            st.sidebar.success("✅ Loaded from cloud!")
        else:
            st.sidebar.warning("No saved plan found for this ID yet.")
    except Exception as e:
        st.sidebar.error(f"Cloud sync error: {e}")

currencies = {
    "NGN (₦)": ("₦", live_rates.get("NGN", 1550.0)),
    "USD ($)": ("$", 1.0),
    "GBP (£)": ("£", live_rates.get("GBP", 0.78)),
    "EUR (€)": ("€", live_rates.get("EUR", 0.92)),
    "CAD (C$)": ("C$", live_rates.get("CAD", 1.38)),
    "ZAR (R)": ("R", live_rates.get("ZAR", 18.0))
}
symbol, rate = currencies[st.sidebar.selectbox("Currency", list(currencies.keys()))]
if symbol != "$":
    st.sidebar.caption(f"📡 Live Rate: $1 = {symbol}{rate:,.2f}")

if "custom_cash" not in st.session_state:
    st.session_state.custom_cash = 25000.0 if symbol == "₦" else 100.0

q_vals = (5000, 25000, 500000, 10000000) if symbol == "₦" else (100, 1000, 50000, 1000000)
qb1, qb2 = st.sidebar.columns(2)
if qb1.button(f"{symbol}{q_vals[0]:,}", use_container_width=True):
    st.session_state.custom_cash = float(q_vals[0])
    st.session_state.loaded_slots = None
if qb2.button(f"{symbol}{q_vals[1]:,}", use_container_width=True):
    st.session_state.custom_cash = float(q_vals[1])
    st.session_state.loaded_slots = None
if qb1.button(f"{symbol}{q_vals[2]:,}", use_container_width=True):
    st.session_state.custom_cash = float(q_vals[2])
    st.session_state.loaded_slots = None
if qb2.button(f"{symbol}{q_vals[3]:,}", use_container_width=True):
    st.session_state.custom_cash = float(q_vals[3])
    st.session_state.loaded_slots = None

total_cash = st.sidebar.number_input(
    f"Exact Amount ({symbol})",
    min_value=1.0,
    value=float(st.session_state.custom_cash),
    step=100.0 if symbol == "₦" else 10.0,
    format="%.2f"
)
st.session_state.custom_cash = total_cash

usd_eq = total_cash / rate
if usd_eq < 200:
    stage = "Starter / Hustle Builder"
    tier_badge, tier_color = "🚀", "#3B82F6"
    default_presets = (
        ("Small Business / Hustle", "Business & Investing", total_cash * 0.35),
        ("Emergency Savings", "Savings & Safety", total_cash * 0.15),
        ("Food, Transport & Data", "Essential Needs", total_cash * 0.25),
        ("Gaming / Sneakers / Outing", "Impulse / Fun Wants", total_cash * 0.25),
        ("Coding / Skill Course", "Business & Investing", 0.0)
    )
    ai_rules = {"Business & Investing": 0.45, "Savings & Safety": 0.15, "Essential Needs": 0.25, "Impulse / Fun Wants": 0.15}
    invest_ideas = (
        ("💻 Digital Skill / Mini Importation", "Use your hustle slot to learn Python/design or flip high-demand items locally."),
        ("📈 Fractional US Stocks ($5+)", "Invest small amounts into S&P 500 ETFs or tech giants via Bamboo or Trove."),
        ("🏦 High-Yield PiggyVest / Cowrywise", "Lock your emergency savings away so you earn daily interest and avoid impulse spending.")
    )
elif usd_eq < 5000:
    stage = "Middle-Income / Growing Earner"
    tier_badge, tier_color = "🛡️", "#10B981"
    default_presets = (
        ("Rent & Utility Bills", "Essential Needs", total_cash * 0.35),
        ("Treasury Bills / Mutual Funds", "Business & Investing", total_cash * 0.20),
        ("Emergency Buffer", "Savings & Safety", total_cash * 0.15),
        ("Family Support", "Essential Needs", total_cash * 0.15),
        ("Gaming / Lifestyle Upgrade", "Impulse / Fun Wants", total_cash * 0.15)
    )
    ai_rules = {"Business & Investing": 0.30, "Savings & Safety": 0.15, "Essential Needs": 0.45, "Impulse / Fun Wants": 0.10}
    invest_ideas = (
        ("🇺🇸 Dollar Mutual Funds & Eurobonds", "Protect your purchasing power against inflation using Risevest or FBNQuest USD funds."),
        ("📊 S&P 500 & Nasdaq Index ETFs", "Own the top 500 US companies automatically without guessing individual stocks."),
        ("🏛️ Nigerian Treasury Bills / FGN Bonds", "Keep your safety buffer in government-backed fixed income with guaranteed yields.")
    )
else:
    stage = "High-Net-Worth / Millionaire Tier"
    tier_badge, tier_color = "👑", "#F59E0B"
    default_presets = (
        ("Tech & Global Equities", "Business & Investing", total_cash * 0.45),
        ("Commercial Real Estate", "Business & Investing", total_cash * 0.25),
        ("Sovereign Dollar Bonds", "Savings & Safety", total_cash * 0.15),
        ("Family Office Expenses", "Essential Needs", total_cash * 0.05),
        ("Luxury Travel / Gaming Setup", "Impulse / Fun Wants", total_cash * 0.10)
    )
    ai_rules = {"Business & Investing": 0.70, "Savings & Safety": 0.20, "Essential Needs": 0.05, "Impulse / Fun Wants": 0.05}
    invest_ideas = (
        ("🌐 Global AI & Semiconductor Equities", "Allocate to global leaders (NVDA, MSFT, AAPL) and broad MSCI World ETFs."),
        ("🏢 Commercial Real Estate & REITs", "Generate quarterly rental cash flow in USD and prime urban hubs."),
        ("🛡️ Sovereign Dollar Eurobonds", "Preserve multi-million capital in low-risk USD fixed-income instruments.")
    )

presets = st.session_state.get("loaded_slots") or default_presets

st.sidebar.markdown(f"""
<div style="background:#0F172A;border-left:4px solid {tier_color};padding:12px;border-radius:10px;color:white;margin-top:10px;">
  <div style="font-size:22px;">{tier_badge}</div>
  <div style="font-size:11px;color:#94A3B8;">ACTIVE AI TIER</div>
  <div style="font-weight:bold;font-size:14px;color:{tier_color};">{stage}</div>
  <div style="font-size:12px;color:#CBD5E1;margin-top:4px;">USD Power: <b>${usd_eq:,.2f}</b></div>
</div>
""", unsafe_allow_html=True)
# ==================== 4 TABS ====================
tab1, tab2, tab3, tab4 = st.tabs((
    "🧠 5-Slot AI & Health Score",
    "🚀 Freedom & Millionaire Simulator",
    "🎯 Smart Goal & Streak Vault",
    "📡 Live Global Markets & Pro AI Rebalancer"
))

with tab1:
    cats = ("Business & Investing", "Savings & Safety", "Essential Needs", "Impulse / Fun Wants")
    slot_data = list()
    for i in range(5):
        c1, c2, c3 = st.columns((2, 1.5, 1.5))
        name = c1.text_input(f"Item {i+1}", value=presets[i][0], key=f"n_{i}_{total_cash}_{symbol}")
        cat = c2.selectbox(f"Category {i+1}", cats, index=cats.index(presets[i][1]), key=f"c_{i}_{total_cash}_{symbol}")
        amt = c3.number_input(f"Amount {i+1} ({symbol})", 0.0, value=round(float(presets[i][2]), 2), step=10.0, key=f"a_{i}_{total_cash}_{symbol}")
        slot_data.append({"Item": name, "Category": cat, "Your Amount": amt})

    if supabase:
        if st.button("💾 Save My 5-Slot Plan to Cloud", type="primary"):
            payload = {"total_cash": total_cash, "slots": list((s["Item"], s["Category"], s["Your Amount"]) for s in slot_data)}
            supabase.table("user_plans").upsert({"user_id": user_id, "plan_data": payload}).execute()
            st.success(f"☁️ Saved permanently for **{user_id}**!")

    df = pd.DataFrame(slot_data)
    planned = df["Your Amount"].sum()
    leftover = total_cash - planned
    invest_save_pct = (df.loc[df["Category"].isin(("Business & Investing", "Savings & Safety")), "Your Amount"].sum() / total_cash) * 100
    fun_pct = (df.loc[df["Category"] == "Impulse / Fun Wants", "Your Amount"].sum() / total_cash) * 100
    score = int(max(10, min(100, 50 + (invest_save_pct * 0.8) - (max(0, fun_pct - 15) * 1.5) - (25 if planned > total_cash else 0))))

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("💰 Available Cash", f"{symbol}{total_cash:,.2f}")
    m2.metric("🧾 Total Planned", f"{symbol}{planned:,.2f}")
    m3.metric("🏦 Balance Left", f"{symbol}{leftover:,.2f}")
    m4.metric("🏆 Money Health Score", f"{score} / 100", "Strong!" if score >= 75 else "Needs Balance")

    st.subheader(f"💡 AI Where-To-Invest Guide ({stage})")
    ic1, ic2, ic3 = st.columns(3)
    ic1.success(f"**{invest_ideas[0][0]}**\n\n{invest_ideas[0][1]}")
    ic2.info(f"**{invest_ideas[1][0]}**\n\n{invest_ideas[1][1]}")
    ic3.warning(f"**{invest_ideas[2][0]}**\n\n{invest_ideas[2][1]}")

    ch1, ch2 = st.columns(2)
    with ch1:
        st.plotly_chart(px.pie(df, values="Your Amount", names="Category", title="Your Spending Breakdown", hole=0.45), use_container_width=True)
    with ch2:
        cat_summary = df.groupby("Category")["Your Amount"].sum().reindex(cats, fill_value=0).reset_index()
        cat_summary["AI Recommended"] = cat_summary["Category"].map(lambda c: total_cash * ai_rules[c])
        fig_bar = go.Figure(data=list((
            go.Bar(name="Your Plan", x=cat_summary["Category"], y=cat_summary["Your Amount"], marker_color="#3B82F6"),
            go.Bar(name="AI Target", x=cat_summary["Category"], y=cat_summary["AI Recommended"], marker_color="#10B981")
        )))
        fig_bar.update_layout(title="Your Plan vs. AI Target", barmode="group")
        st.plotly_chart(fig_bar, use_container_width=True)

with tab2:
    st.subheader("🚀 Freedom & Millionaire Simulator ($100K & $1M Path)")
    default_monthly_usd = float(df.loc[df["Category"] == "Business & Investing", "Your Amount"].sum()) / rate
    s1, s2, s3, s4 = st.columns(4)
    user_age = s1.number_input("Your Age", 10, 80, 15)
    start_usd = s2.number_input("Starting ($ USD)", 0.0, value=round(usd_eq, 2), step=50.0)
    monthly_usd = s3.number_input("Monthly Invest ($ USD)", 0.0, value=max(10.0, round(default_monthly_usd, 2)), step=25.0)
    years = s4.slider("Years to Grow", 1, 40, 15)
    annual_rate = st.slider("Annual Return (%)", 2.0, 25.0, 12.0, 0.5)

    timeline = list()
    bal, contributed, age_100k, age_1m = start_usd, start_usd, None, None
    monthly_rate = (annual_rate / 100) / 12
    for m in range(0, years * 12 + 1):
        yr = m // 12
        if age_100k is None and bal >= 100000:
            age_100k = user_age + yr
        if age_1m is None and bal >= 1000000:
            age_1m = user_age + yr
        if m % 12 == 0:
            timeline.append({"Age": f"Age {user_age + yr}", "ApexWealth ($)": round(bal, 2), "Idle Cash ($)": round(contributed, 2)})
        bal = bal * (1 + monthly_rate) + monthly_usd
        contributed += monthly_usd

    sim_df = pd.DataFrame(timeline)
    final_usd = sim_df["ApexWealth ($)"].iloc[-1]
    k1, k2, k3 = st.columns(3)
    k1.metric(f"💎 Projected (Age {user_age + years})", f"${final_usd:,.2f}")
    k2.metric(f"🌍 Local Value ({symbol})", f"{symbol}{final_usd * rate:,.0f}")
    k3.metric("🎯 % to $1,000,000 USD", f"{min(100.0, (final_usd / 1000000) * 100):.1f}%")

    fig_sim = go.Figure()
    fig_sim.add_trace(go.Scatter(x=sim_df["Age"], y=sim_df["ApexWealth ($)"], mode="lines+markers", name="ApexWealth ($)", fill="tozeroy", line=dict(color="#10B981", width=3)))
    fig_sim.add_trace(go.Scatter(x=sim_df["Age"], y=sim_df["Idle Cash ($)"], mode="lines", name="Idle Cash ($)", line=dict(color="#F87171", dash="dash")))
    fig_sim.update_layout(title="Your Compound Path to $100K & $1,000,000 USD")
    st.plotly_chart(fig_sim, use_container_width=True)

with tab3:
    st.subheader("🎯 Smart Goal & Streak Vault")
    g1, g2, g3 = st.columns(3)
    goal_name = g1.text_input("Target Goal", value="First $10,000 Startup & Tech Fund")
    goal_target = g2.number_input(f"Goal Target ({symbol})", 1.0, value=float(total_cash * 5), step=100.0)
    monthly_save_rate = g3.number_input(f"Monthly Save ({symbol}/mo)", 1.0, value=max(10.0, float(df.loc[df["Category"].isin(("Business & Investing", "Savings & Safety")), "Your Amount"].sum())), step=50.0)
    current_saved = float(df.loc[df["Category"].isin(("Business & Investing", "Savings & Safety")), "Your Amount"].sum())
    remaining = max(0.0, goal_target - current_saved)
    st.progress(min(1.0, current_saved / goal_target), text=f"{min(100.0, (current_saved / goal_target) * 100):.1f}% Funded")
    if remaining > 0:
        months_needed = remaining / monthly_save_rate
        target_date = datetime.now() + timedelta(days=int(months_needed * 30.4))
        c_a, c_b, c_c = st.columns(3)
        c_a.metric("📉 Still Needed", f"{symbol}{remaining:,.2f}")
        c_b.metric("⏳ Months Needed", f"{months_needed:.1f}")
        c_c.metric("📅 Target Hit Date", target_date.strftime("%b %d, %Y"))

with tab4:
    st.subheader("📡 Live Global Markets & Pro AI Rebalancer")
    tickers = ("NVDA", "AAPL", "MSFT", "SPY", "BTC-USD")
    cols = st.columns(len(tickers))
    for idx, t in enumerate(tickers):
        try:
            hist = yf.Ticker(t).history(period="5d")
            if len(hist) >= 2:
                p, prev = float(hist["Close"].iloc[-1]), float(hist["Close"].iloc[-2])
                cols[idx].metric(t, f"${p:,.2f}", f"{((p - prev) / prev) * 100:+.2f}%")
        except Exception:
            cols[idx].metric(t, "N/A")

    custom_ticker = st.text_input("🔍 Search Ticker (e.g. TSLA, AMZN, ETH-USD)", value="NVDA").strip().upper()
    if custom_ticker:
        c_hist = yf.Ticker(custom_ticker).history(period="1mo")
        if not c_hist.empty:
            st.plotly_chart(px.area(c_hist, x=c_hist.index, y="Close", title=f"{custom_ticker} — 30-Day Chart ($ USD)"), use_container_width=True)

    rebalance_rows = list()
    for c in cats:
        actual = float(df.loc[df["Category"] == c, "Your Amount"].sum())
        ideal = round(total_cash * ai_rules[c], 2)
        diff = ideal - actual
        action = "✅ On Target" if abs(diff) < 1 else (f"➕ Add {symbol}{diff:,.2f}" if diff > 0 else f"➖ Trim {symbol}{abs(diff):,.2f}")
        rebalance_rows.append({"Category": c, f"Current ({symbol})": round(actual, 2), f"AI Ideal ({symbol})": ideal, "Action": action})
    st.dataframe(pd.DataFrame(rebalance_rows), use_container_width=True, hide_index=True)
