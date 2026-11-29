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

# ==================== HEADER BANNER WITH AI ILLUSTRATION ====================
st.markdown("""
<div style="background: linear-gradient(135deg, #0F172A 0%, #1E3A8A 55%, #059669 100%); padding: 24px 30px; border-radius: 18px; color: white; display: flex; align-items: center; justify-content: space-between; margin-bottom: 18px; box-shadow: 0 10px 25px rgba(15, 23, 42, 0.25);">
  <div>
    <div style="display: inline-block; background: rgba(16, 185, 129, 0.2); border: 1px solid #34D399; color: #6EE7B7; padding: 3px 10px; border-radius: 20px; font-size: 11px; font-weight: bold; margin-bottom: 8px;">⚡ NEXT-GEN AI WEALTH ENGINE</div>
    <h1 style="margin: 0; font-size: 28px; color: white; letter-spacing: -0.5px;">🌍 ApexWealth & SmartMoney AI</h1>
    <p style="margin: 6px 0 0 0; font-size: 14px; color: #E2E8F0;">5-Slot AI Budgeting • Health Score • USD Millionaire Simulator • Live Global Markets</p>
  </div>
  <svg width="110" height="75" viewBox="0 0 120 80" fill="none" xmlns="http://w3.org">
    <circle cx="60" cy="40" r="36" fill="url(#glow)" opacity="0.35"/>
    <rect x="16" y="44" width="14" height="26" rx="4" fill="#60A5FA"/>
    <rect x="38" y="32" width="14" height="38" rx="4" fill="#34D399"/>
    <rect x="60" y="20" width="14" height="50" rx="4" fill="#FBBF24"/>
    <rect x="82" y="8" width="14" height="62" rx="4" fill="#F472B6"/>
    <path d="M18 36 L44 24 L66 14 L92 4" stroke="#FFFFFF" stroke-width="3.5" stroke-linecap="round"/>
    <circle cx="92" cy="4" r="4.5" fill="#FBBF24"/>
    <defs>
      <radialGradient id="glow" cx="0" cy="0" r="1" gradientUnits="userSpaceOnUse" gradientTransform="translate(60 40) scale(36)">
        <stop stop-color="#34D399"/>
        <stop offset="1" stop-color="#0F172A" stop-opacity="0"/>
      </radialGradient>
    </defs>
  </svg>
</div>
""", unsafe_allow_html=True)

# ==================== SIDEBAR ====================
st.sidebar.markdown("""
<div style="text-align: center; padding: 12px; background: linear-gradient(135deg, #0F172A, #1E293B); border-radius: 14px; color: white; margin-bottom: 12px; border: 1px solid #334155;">
  <div style="font-size: 26px;">💎</div>
  <div style="font-weight: bold; font-size: 15px; letter-spacing: 0.5px;">APEXWEALTH CLOUD</div>
  <div style="font-size: 11px; color: #34D399;">10/10 Visual Commercial Edition</div>
</div>
""", unsafe_allow_html=True)

user_id = st.sidebar.text_input("🔑 Account Email / Username", value="david@apexwealth.app").strip().lower()

if supabase and st.sidebar.button("☁️ Load Saved Cloud Plan", use_container_width=True):
    try:
        res = supabase.table("user_plans").select("plan_data").eq("user_id", user_id).execute()
        if res.data:
            saved = res.data[0]["plan_data"]
            st.session_state.custom_cash = float(saved.get("total_cash", 25000.0))
            st.session_state.loaded_slots = saved.get("slots", None)
            st.sidebar.success("✅ Loaded from cloud!")
        else:
            st.sidebar.warning("No saved plan found for this ID yet.")
    except Exception as e:
        st.sidebar.error(f"Cloud sync error: {e}")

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
    tier_badge = "🚀"
    tier_color = "#3B82F6"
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
    tier_badge = "🛡️"
    tier_color = "#10B981"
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
    tier_badge = "👑"
    tier_color = "#F59E0B"
    default_presets = [
        ("Tech & Global Equities", "Business & Investing", total_cash * 0.45),
        ("Commercial Real Estate", "Business & Investing", total_cash * 0.25),
        ("Sovereign Dollar Bonds", "Savings & Safety", total_cash * 0.15),
        ("Family Office Expenses", "Essential Needs", total_cash * 0.05),
        ("Luxury Travel / Gaming Setup", "Impulse / Fun Wants", total_cash * 0.10)
    ]
    ai_rules = {"Business & Investing": 0.70, "Savings & Safety": 0.20, "Essential Needs": 0.05, "Impulse / Fun Wants": 0.05}

presets = st.session_state.get("loaded_slots") or default_presets

st.sidebar.markdown(f"""
<div style="background: #0F172A; border-left: 4px solid {tier_color}; padding: 12px; border-radius: 10px; color: white; margin-top: 10px;">
  <div style="font-size: 22px;">{tier_badge}</div>
  <div style="font-size: 12px; color: #94A3B8;">ACTIVE AI TIER</div>
  <div style="font-weight: bold; font-size: 14px; color: {tier_color};">{stage}</div>
  <div style="font-size: 12px; color: #CBD5E1; margin-top: 4px;">USD Power: <b>${usd_eq:,.2f}</b></div>
</div>
""", unsafe_allow_html=True)

# ==================== TABS ====================
tab1, tab2, tab3, tab4 = st.tabs([
    "🧠 5-Slot AI & Health Score",
    "🚀 USD Millionaire Simulator",
    "🎯 Smart Goal Vault",
    "📡 Live Markets & Pro Rebalancer"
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
            st.success(f"☁️ Saved permanently for **{user_id}**! Load it anytime from any device.")

    df = pd.DataFrame(slot_data)
    planned = df["Your Amount"].sum()
    leftover = total_cash - planned

    invest_save_pct = (df[df["Category"].isin(["Business & Investing", "Savings & Safety"])]["Your Amount"].sum() / total_cash) * 100
    fun_pct = (df[df["Category"] == "Impulse / Fun Wants"]["Your Amount"].sum() / total_cash) * 100
    score = int(max(10, min(100, 50 + (invest_save_pct * 0.8) - (max(0, fun_pct - 15) * 1.5) - (25 if planned > total_cash else 0))))

    badge_bg = "#064E3B" if score >= 75 else "#1E293B"
