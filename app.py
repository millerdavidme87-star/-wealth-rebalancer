import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import yfinance as yf
from datetime import datetime, timedelta
from supabase import create_client

st.set_page_config(page_title="ApexWealth & SmartMoney", page_icon="🌍", layout="wide")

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
<div style="background: linear-gradient(135deg, #0F172A 0%, #1E3A8A 60%, #10B981 100%); padding: 22px 28px; border-radius: 16px; color: white; display: flex; align-items: center; justify-content: space-between; margin-bottom: 18px;">
  <div>
    <h1 style="margin: 0; font-size: 26px; color: white;">🌍 ApexWealth & SmartMoney AI</h1>
    <p style="margin: 6px 0 0 0; font-size: 14px; color: #E2E8F0;">Cloud-Synced 5-Slot Budgeting • Health Score • Wealth Simulator • Live Markets</p>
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

# ==================== SIDEBAR ====================
st.sidebar.markdown("""
<div style="text-align: center; padding: 10px; background: #1E293B; border-radius: 12px; color: white; margin-bottom: 10px;">
  <div style="font-size: 24px;">💎</div>
  <div style="font-weight: bold; font-size: 15px;">APEXWEALTH CLOUD</div>
  <div style="font-size: 11px; color: #94A3B8;">10/10 Commercial Edition</div>
</div>
""", unsafe_allow_html=True)

user_id = st.sidebar.text_input("🔑 Account Email / Username", value="david@apexwealth.app").strip().lower()

if supabase and st.sidebar.button("☁️ Load Saved Cloud Plan", use_container_width=True):
    res = supabase.table("user_plans").select("plan_data").eq("user_id", user_id).execute()
    if res.data:
        saved = res.data[0]["plan_data"]
        st.session_state.custom_cash = float(saved.get("total_cash", 25000.0))
        st.session_state.loaded_slots = saved.get("slots", None)
        st.sidebar.success("✅ Loaded from cloud!")
    else:
        st.sidebar.warning("No saved plan found for this ID yet.")

currencies = {
    "NGN (₦)": ("₦", live_rates["NGN"]),
    "USD ($)": ("$", 1.0),
    "GBP (£)": ("£", live_rates["GBP"]),
    "EUR (€)": ("€", live_rates["EUR"]),
    "CAD (C$)": ("C$", live_rates["CAD"]),
    "ZAR (R)": ("R", live_rates["ZAR"])
}
symbol, rate = currencies[st.sidebar.selectbox("Currency", list(currencies.keys()))]
if symbol != "$":
    st.sidebar.caption(f"📡 Live Rate: $1 = {symbol}{rate:,.2f}")

if "custom_cash" not in st.session_state:
    st.session_state.custom_cash = 25000.0 if symbol == "₦" else 100.0

q_vals = [5000, 25000, 500000, 10000000] if symbol == "₦" else [100, 1000, 50000, 1000000]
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
    default_presets = [
        ("Small Business / Hustle", "Business & Investing", total_cash * 0.35),
        ("Emergency Savings", "Savings & Safety", total_cash * 0.15),
        ("Food, Transport & Data", "Essential Needs", total_cash * 0.25),
        ("Gaming / Sneakers / Outing", "Impulse / Fun Wants", total_cash * 0.25),
        ("Coding / Skill Course", "Business & Investing", 0.0)
    ]
    ai_rules = {"Business & Investing": 0.45, "Savings & Safety": 0.15, "Essential Needs": 0.25, "Impulse / Fun Wants": 0.15}
elif usd_eq < 5000:
    stage = "Middle-Income / Growing Earner"
    default_presets = [
        ("Rent & Utility Bills", "Essential Needs", total_cash * 0.35),
        ("Treasury Bills / Mutual Funds", "Business & Investing", total_cash * 0.20),
        ("Emergency Buffer", "Savings & Safety", total_cash * 0.15),
        ("Family Support", "Essential Needs", total_cash * 0.15),
        ("Gaming / Lifestyle Upgrade", "Impulse / Fun Wants", total_cash * 0.15)
    ]
    ai_rules = {"Business & Investing": 0.30, "Savings & Safety": 0.15, "Essential Needs": 0.45, "Impulse / Fun Wants": 0.10}
else:
    stage = "High-Net-Worth / Millionaire Tier"
    default_presets = [
        ("Tech & Global Equities", "Business & Investing", total_cash * 0.45),
        ("Commercial Real Estate", "Business & Investing", total_cash * 0.25),
        ("Sovereign Dollar Bonds", "Savings & Safety", total_cash * 0.15),
        ("Family Office Expenses", "Essential Needs", total_cash * 0.05),
        ("Luxury Travel / Gaming Setup", "Impulse / Fun Wants", total_cash * 0.10)
    ]
    ai_rules = {"Business & Investing": 0.70, "Savings & Safety": 0.20, "Essential Needs": 0.05, "Impulse / Fun Wants": 0.05}

presets = st.session_state.get("loaded_slots") or default_presets
st.sidebar.info(f"**AI Mode:** {stage}")

# ==================== TABS ====================
tab1, tab2, tab3, tab4 = st.tabs([
    "🧠 5-Slot AI & Health Score",
    "📈 Wealth Growth Simulator",
    "🎯 Goal Countdown",
    "📡 Live Market & Rebalancer"
])

# -------------------- TAB 1: 5-SLOT AI & HEALTH SCORE --------------------
with tab1:
    cats = ["Business & Investing", "Savings & Safety", "Essential Needs", "Impulse / Fun Wants"]
    slot_data = []
    for i in range(5):
        c1, c2, c3 = st.columns([2, 1.5, 1.5])
        name = c1.text_input(f"Item {i+1}", value=presets[i][0], key=f"n_{i}_{total_cash}_{symbol}")
        cat = c2.selectbox(f"Category {i+1}", cats, index=cats.index(presets[i][1]), key=f"c_{i}_{total_cash}_{symbol}")
        amt = c3.number_input(f"Amount {i+1} ({symbol})", 0.0, value=round(float(presets[i][2]), 2), step=10.0, key=f"a_{i}_{total_cash}_{symbol}")
        slot_data.append({"Item": name, "Category": cat, "Your Amount": amt})

    if supabase:
        if st.button("💾 Save My 5-Slot Plan to Cloud", type="primary"):
            payload = {"total_cash": total_cash, "slots": [(s["Item"], s["Category"], s["Your Amount"]) for s in slot_data]}
            supabase.table("user_plans").upsert({"user_id": user_id, "plan_data": payload}).execute()
            st.success(f"☁️ Saved permanently for **{user_id}**! You can load it anytime from any device.")

    df = pd.DataFrame(slot_data)
    planned = df["Your Amount"].sum()
    leftover = total_cash - planned

    invest_save_pct = (df[df["Category"].isin(["Business & Investing", "Savings & Safety"])]["Your Amount"].sum() / total_cash) * 100
    fun_pct = (df[df["Category"] == "Impulse / Fun Wants"]["Your Amount"].sum() / total_cash) * 100
    score = int(max(10, min(100, 50 + (invest_save_pct * 0.8) - (max(0, fun_pct - 15) * 1.5) - (25 if planned > total_cash else 0))))

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("💰 Available Cash", f"{symbol}{total_cash:,.2f}")
    m2.metric("🧾 Total Planned", f"{symbol}{planned:,.2f}")
    m3.metric("🏦 Balance Left", f"{symbol}{leftover:,.2f}")
    m4.metric("🏆 Money Health Score", f"{score} / 100", "Strong!" if score >= 75 else "Needs Balance")

    if planned > total_cash:
        st.error(f"⚠️ Over budget by {symbol}{planned - total_cash:,.2f}! Reduce one of your slots.")
    elif leftover > 0:
        st.info(f"💡 You still have {symbol}{leftover:,.2f} unassigned. Consider putting it into **Business & Investing** or **Savings & Safety**.")

    st.divider()
    ch1, ch2 = st.columns(2)
    with ch1:
        fig_pie = px.pie(df, values="Your Amount", names="Category", title="Your Spending Breakdown", hole=0.45)
        st.plotly_chart(fig_pie, use_container_width=True)
    with ch2:
        cat_summary = df.groupby("Category")["Your Amount"].sum().reindex(cats, fill_value=0).reset_index()
        cat_summary["AI Recommended"] = cat_summary["Category"].map(lambda c: total_cash * ai_rules[c])
        fig_bar = go.Figure(data=[
            go.Bar(name="Your Plan", x=cat_summary["Category"], y=cat_summary["Your Amount"], marker_color="#3B82F6"),
            go.Bar(name="AI Target", x=cat_summary["Category"], y=cat_summary["AI Recommended"], marker_color="#10B981")
        ])
        fig_bar.update_layout(title=f"Your Plan vs. AI Target ({stage})", barmode="group")
        st.plotly_chart(fig_bar, use_container_width=True)

# -------------------- TAB 2: WEALTH GROWTH SIMULATOR --------------------
