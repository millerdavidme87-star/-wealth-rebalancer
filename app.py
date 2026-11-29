import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime

# 1. Page Configuration
st.set_page_config(
    page_title="ApexWealth & SmartMoney | AI Financial Advisor",
    page_icon="🌍",
    layout="wide"
)

def format_money(val, symbol):
    if abs(val) >= 1_000_000_000:
        return f"{symbol}{val / 1_000_000_000:,.2f}B"
    elif abs(val) >= 1_000_000:
        return f"{symbol}{val / 1_000_000:,.2f}M"
    else:
        return f"{symbol}{val:,.2f}"
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# 1. Page Configuration
st.set_page_config(
    page_title="ApexWealth & SmartMoney | AI Financial Advisor",
    page_icon="🌍",
    layout="wide"
)

def format_money(val, symbol):
    if abs(val) >= 1_000_000_000:
        return f"{symbol}{val / 1_000_000_000:,.2f}B"
    elif abs(val) >= 1_000_000:
        return f"{symbol}{val / 1_000_000:,.2f}M"
    else:
        return f"{symbol}{val:,.2f}"

# 2. Header
st.title("🌍 ApexWealth & SmartMoney: AI Financial Advisor")
st.markdown("Built for **everyone**—from ₦25,000 side-hustlers and middle-income earners to multi-millionaire investors.")
st.divider()

# 3. Sidebar: Life Stage, Currency & Total Cash
st.sidebar.header("⚙️ Step 1: Your Profile & Currency")
user_name = st.sidebar.text_input("Your Name / Portfolio", value="David")

currencies = {
    "NGN (₦) - Nigerian Naira": {"symbol": "₦", "rate": 1500},
    "USD ($) - US Dollar": {"symbol": "$", "rate": 1},
    "GBP (£) - British Pound": {"symbol": "£", "rate": 0.78},
    "EUR (€) - Euro": {"symbol": "€", "rate": 0.92},
    "CAD (C$) - Canadian Dollar": {"symbol": "C$", "rate": 1.38},
    "ZAR (R) - South African Rand": {"symbol": "R", "rate": 18.0}
}

selected_curr = st.sidebar.selectbox("Currency", list(currencies.keys()))
symbol = currencies[selected_curr]["symbol"]
rate = currencies[selected_curr]["rate"]

life_tier = st.sidebar.selectbox(
    "Select Your Financial Stage",
    [
        "Starter / Everyday Hustler (e.g., ₦25,000)",
        "Middle-Income / Growing Earner (e.g., ₦500,000)",
        "ApexWealth Millionaire / High-Net-Worth (₦10M+ / $1M+)"
    ]
)

if "Starter" in life_tier:
    default_cash = round((25000 / 1500) * rate, 2)
    step_cash = round((1000 / 1500) * rate, 2)
elif "Middle-Income" in life_tier:
    default_cash = round((500000 / 1500) * rate, 2)
    step_cash = round((10000 / 1500) * rate, 2)
else:
    default_cash = float(1000000 * rate)
    step_cash = float(50000 * rate)

total_cash = st.sidebar.number_input(
    f"Total Money Available ({symbol})",
    min_value=10.0,
    value=float(default_cash),
    step=max(1.0, float(step_cash)),
    format="%.2f"
)

# 4. Main Navigation Tabs
tab1, tab2 = st.tabs([
    "🧠 5-Slot Real-Life AI Planner (For Everyone)",
    "📈 ApexWealth Pro Rebalancer (For Millionaires & Investors)"
])

# ==============================================================================
# TAB 1: 5-SLOT REAL-LIFE AI PLANNER (STARTER, MEDIUM & RICH)
# ==============================================================================
with tab1:
    st.subheader(f"Enter Any 5 Things You Are Facing Right Now ({symbol}{total_cash:,.2f})")
    st.caption("Type literally anything into the 5 slots below—whether it's a business idea, PS5, rent, family support, stocks, or real estate.")

    if "Starter" in life_tier:
        presets = [
            ("Small Business / Side Hustle", "Business & Investing", total_cash * 0.35),
            ("Emergency Savings", "Savings & Safety", total_cash * 0.15),
            ("Food, Transport & Data", "Essential Needs", total_cash * 0.25),
            ("PS5 / Sneakers / Outing", "Impulse / Fun Wants", total_cash * 0.25),
            ("Skill / Coding Course", "Business & Investing", 0.0),
        ]
        ai_rules = {"Business & Investing": 0.45, "Savings & Safety": 0.15, "Essential Needs": 0.25, "Impulse / Fun Wants": 0.15}
    elif "Middle-Income" in life_tier:
        presets = [
            ("Rent & Utility Bills", "Essential Needs", total_cash * 0.35),
            ("Treasury Bills / Mutual Funds", "Business & Investing", total_cash * 0.20),
            ("Emergency & Health Buffer", "Savings & Safety", total_cash * 0.15),
            ("Family Support & Obligations", "Essential Needs", total_cash * 0.15),
            ("New Phone / Lifestyle Upgrade", "Impulse / Fun Wants", total_cash * 0.15),
        ]
        ai_rules = {"Business & Investing": 0.30, "Savings & Safety": 0.15, "Essential Needs": 0.45, "Impulse / Fun Wants": 0.10}
    else:
        presets = [
            ("Tech & Global Equities", "Business & Investing", total_cash * 0.45),
            ("Commercial Real Estate", "Business & Investing", total_cash * 0.25),
            ("Sovereign Bonds / Dollar Reserve", "Savings & Safety", total_cash * 0.15),
            ("Private Family Office Expenses", "Essential Needs", total_cash * 0.05),
            ("Luxury Cars / Travel / Yachts", "Impulse / Fun Wants", total_cash * 0.10),
        ]
        ai_rules = {"Business & Investing": 0.70, "Savings & Safety": 0.20, "Essential Needs": 0.05, "Impulse / Fun Wants": 0.05}

    categories = ["Business & Investing", "Savings & Safety", "Essential Needs", "Impulse / Fun Wants"]

    slot_data = []
    cols_header = st.columns([2, 2, 1.5])
    cols_header[0].markdown("**Slot Item (Type Anything)**")
    cols_header[1].markdown("**Category**")
    cols_header[2].markdown(f"**Your Planned Amount ({symbol})**")

    for i in range(5):
        c1, c2, c3 = st.columns([2, 2, 1.5])
        item_name = c1.text_input(f"Slot {i+1} Name", value=presets[i][0], key=f"name_{i}_{life_tier}", label_visibility="collapsed")
        item_cat = c2.selectbox(
            f"Slot {i+1} Category",
            categories,
            index=categories.index(presets[i][1]),
            key=f"cat_{i}_{life_tier}",
            label_visibility="collapsed"
        )
        item_amt = c3.number_input(
            f"Slot {i+1} Amount",
            min_value=0.0,
            value=float(presets[i][2]),
            step=max(1.0, float(step_cash)),
            key=f"amt_{i}_{life_tier}",
            label_visibility="collapsed"
        )
        slot_data.append({"Slot": f"Slot {i+1}: {item_name}", "Item": item_name, "Category": item_cat, "Your Amount": item_amt})

    df_slots = pd.DataFrame(slot_data)
    total_planned = df_slots["Your Amount"].sum()
    leftover = total_cash - total_planned

    st.divider()

    m1, m2, m3 = st.columns(3)
    m1.metric("Available Cash", format_money(total_cash, symbol))
    m2.metric("Total Planned Across 5 Slots", format_money(total_planned, symbol))
    m3.metric("Unallocated / Balance", format_money(leftover, symbol), delta=f"{leftover:,.2f}")

    if total_planned > total_cash:
        st.error(f"🚨 **Mistake Alert {user_name}!** Your 5 slots add up to {symbol}{total_planned:,.2f}, which is {symbol}{abs(leftover):,.2f} MORE than you have!")

    for cat in categories:
        cat_items = df_slots[df_slots["Category"] == cat]
        count_in_cat = len(cat_items)
        ideal_cat_budget = total_cash * ai_rules[cat]
        per_slot_ideal = (ideal_cat_budget / count_in_cat) if count_in_cat > 0 else 0.0
        for idx in cat_items.index:
            df_slots.loc[idx, "AI Recommended"] = round(per_slot_ideal, 2)

    df_slots["Difference"] = df_slots["AI Recommended"] - df_slots["Your Amount"]

    ch1, ch2 = st.columns(2)

    with ch1:
        st.subheader("📊 Chart 1: Your 5-Slot Plan")
        fig_user = px.pie(
            df_slots,
            values="Your Amount",
            names="Item",
            hole=0.45,
            color_discrete_sequence=px.colors.qualitative.Pastel
        )
        fig_user.update_traces(textposition="inside", textinfo="percent+label")
        fig_user.update_layout(showlegend=False, margin=dict(t=20, b=20, l=20, r=20))
        st.plotly_chart(fig_user, use_container_width=True)

    with ch2:
        st.subheader("🤖 Chart 2: What AI Says You Should Invest In")
        fig_ai = go.Figure(data=[
            go.Bar(name="Your Plan", x=df_slots["Item"], y=df_slots["Your Amount"], marker_color="#EF4444"),
            go.Bar(name="AI Recommended", x=df_slots["Item"], y=df_slots["AI Recommended"], marker_color="#10B981")
        ])
        fig_ai.update_layout(
            barmode="group",
            yaxis_title=f"Amount ({symbol})",
            margin=dict(t=20, b=20, l=20, r=20),
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
        )
        st.plotly_chart(fig_ai, use_container_width=True)

    st.subheader("📋 AI Mistake-Prevention & Investment Verdict")
    verdicts = []
    for _, row in df_slots.iterrows():
        diff = row["Difference"]
        if row["Category"] == "Impulse / Fun Wants" and diff < -100:
            v = f"🛑 CUT SPENDING: Reduce by {symbol}{abs(diff):,.2f} (Don't let wants trap your growth)"
        elif row["Category"] in ["Business & Investing", "Savings & Safety"] and diff > 100:
            v = f"🚀 INVEST MORE: Add {symbol}{diff:,.2f} here to grow your wealth faster"
        elif abs(diff) <= 100:
            v = "✅ SMART MOVE: Right on target"
        elif diff > 100:
            v = f"🟢 SAFE: You have {symbol}{diff:,.2f} room left"
        else:
            v = f"⚠️ WATCH OUT: {symbol}{abs(diff):,.2f} above AI safety limit"
        verdicts.append(v)

    summary_table = pd.DataFrame({
        "Your 5 Real-Life Slots": df_slots["Item"],
        "Category": df_slots["Category"],
        "Your Plan": df_slots["Your Amount"].apply(lambda x: f"{symbol}{x:,.2f}"),
        "AI Recommended": df_slots["AI Recommended"].apply(lambda x: f"{symbol}{x:,.2f}"),
        "AI Action Advice": verdicts
    })
    st.dataframe(summary_table, use_container_width=True, hide_index=True)

    csv_plan = summary_table.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="📥 Download My 5-Slot AI Plan (CSV)",
        data=csv_plan,
        file_name=f"{user_name}_AI_Money_Plan.csv",
        mime="text/csv",
        type="primary"
    )

# ==============================================================================
# TAB 2: APEXWEALTH PRO REBALANCER (FOR MILLIONAIRES & INSTITUTIONAL PORTFOLIOS)
# ==============================================================================
with tab2:
    st.subheader(f"📈 ApexWealth Institutional Rebalancer ({symbol})")

# 2. Header
st.title("🌍 ApexWealth & SmartMoney: AI Financial Advisor")
st.markdown("Built for **everyone**—from ₦25,000 side-hustlers and middle-income earners to multi-millionaire investors.")
st.divider()

# 3. Sidebar: Life Stage, Currency & Total Cash
st.sidebar.header("⚙️ Step 1: Your Profile & Currency")
user_name = st.sidebar.text_input("Your Name / Portfolio", value="David")

currencies = {
    "NGN (₦) - Nigerian Naira": {"symbol": "₦", "rate": 1500},
    "USD ($) - US Dollar": {"symbol": "$", "rate": 1},
    "GBP (£) - British Pound": {"symbol": "£", "rate": 0.78},
    "EUR (€) - Euro": {"symbol": "€", "rate": 0.92},
    "CAD (C$) - Canadian Dollar": {"symbol": "C$", "rate": 1.38},
    "ZAR (R) - South African Rand": {"symbol": "R", "rate": 18.0}
}

selected_curr = st.sidebar.selectbox("Currency", list(currencies.keys()))
symbol = currencies[selected_curr]["symbol"]
rate = currencies[selected_curr]["rate"]

life_tier = st.sidebar.selectbox(
    "Select Your Financial Stage",
    [
        "Starter / Everyday Hustler (e.g., ₦25,000)",
        "Middle-Income / Growing Earner (e.g., ₦500,000)",
        "ApexWealth Millionaire / High-Net-Worth (₦10M+ / $1M+)"
    ]
)

# Set realistic default cash based on chosen stage & currency
if "Starter" in life_tier:
    default_cash = round((25000 / 1500) * rate, 2)
    step_cash = round((1000 / 1500) * rate, 2)
elif "Middle-Income" in life_tier:
    default_cash = round((500000 / 1500) * rate, 2)
    step_cash = round((10000 / 1500) * rate, 2)
else:
    default_cash = float(1000000 * rate)
    step_cash = float(50000 * rate)

total_cash = st.sidebar.number_input(
    f"Total Money Available ({symbol})",
    min_value=10.0,
    value=float(default_cash),
    step=max(1.0, float(step_cash)),
    format="%.2f"
)

# 4. Main Navigation Tabs
tab1, tab2 = st.tabs([
    "🧠 5-Slot Real-Life AI Planner (For Everyone)",
    "📈 ApexWealth Pro Rebalancer (For Millionaires & Investors)"
])

# ==============================================================================
# TAB 1: 5-SLOT REAL-LIFE AI PLANNER (STARTER, MEDIUM & RICH)
# ==============================================================================
with tab1:
    st.subheader(f"Enter Any 5 Things You Are Facing Right Now ({symbol}{total_cash:,.2f})")
    st.caption("Type literally anything into the 5 slots below—whether it's a business idea, PS5, rent, family support, stocks, or real estate.")

    # Pre-fill realistic real-life struggles based on the user's selected tier
    if "Starter" in life_tier:
        presets = [
            ("Small Business / Side Hustle", "Business & Investing", total_cash * 0.35),
            ("Emergency Savings", "Savings & Safety", total_cash * 0.15),
            ("Food, Transport & Data", "Essential Needs", total_cash * 0.25),
            ("PS5 / Sneakers / Outing", "Impulse / Fun Wants", total_cash * 0.25),
            ("Skill / Coding Course", "Business & Investing", 0.0),
        ]
        ai_rules = {"Business & Investing": 0.45, "Savings & Safety": 0.15, "Essential Needs": 0.25, "Impulse / Fun Wants": 0.15}
    elif "Middle-Income" in life_tier:
        presets = [
            ("Rent & Utility Bills", "Essential Needs", total_cash * 0.35),
            ("Treasury Bills / Mutual Funds", "Business & Investing", total_cash * 0.20),
            ("Emergency & Health Buffer", "Savings & Safety", total_cash * 0.15),
            ("Family Support & Obligations", "Essential Needs", total_cash * 0.15),
            ("New Phone / Lifestyle Upgrade", "Impulse / Fun Wants", total_cash * 0.15),
        ]
        ai_rules = {"Business & Investing": 0.30, "Savings & Safety": 0.15, "Essential Needs": 0.45, "Impulse / Fun Wants": 0.10}
    else:
        presets = [
            ("Tech & Global Equities", "Business & Investing", total_cash * 0.45),
            ("Commercial Real Estate", "Business & Investing", total_cash * 0.25),
            ("Sovereign Bonds / Dollar Reserve", "Savings & Safety", total_cash * 0.15),
            ("Private Family Office Expenses", "Essential Needs", total_cash * 0.05),
            ("Luxury Cars / Travel / Yachts", "Impulse / Fun Wants", total_cash * 0.10),
        ]
        ai_rules = {"Business & Investing": 0.70, "Savings & Safety": 0.20, "Essential Needs": 0.05, "Impulse / Fun Wants": 0.05}

    categories = ["Business & Investing", "Savings & Safety", "Essential Needs", "Impulse / Fun Wants"]

    # Render the 5 Custom Slots cleanly
    slot_data = []
    cols_header = st.columns([3, 2, 2])
    cols_header[0].markdown("**Slot Item (Type Anything)**")
    cols_header[1].markdown("**Category**")
    cols_header[2].markdown(f"**Your Planned Amount ({symbol})**")

    for i in range(5):
        c1, c2, c3 = st.columns([3, 2, 2])
        item_name = c1.text_input(f"Slot {i+1} Name", value=presets[i][0], key=f"name_{i}_{life_tier}", label_visibility="collapsed")
        item_cat = c2.selectbox(
            f"Slot {i+1} Category",
            categories,
            index=categories.index(presets[i][1]),
            key=f"cat_{i}_{life_tier}",
            label_visibility="collapsed"
        )
        item_amt = c3.number_input(
            f"Slot {i+1} Amount",
            min_value=0.0,
            value=float(presets[i][2]),
            step=max(1.0, float(step_cash)),
            key=f"amt_{i}_{life_tier}",
            label_visibility="collapsed"
        )
        slot_data.append({"Slot": f"Slot {i+1}: {item_name}", "Item": item_name, "Category": item_cat, "Your Amount": item_amt})

    df_slots = pd.DataFrame(slot_data)
    total_planned = df_slots["Your Amount"].sum()
    leftover = total_cash - total_planned

    st.divider()

    # KPI Summary
    m1, m2, m3 = st.columns(3)
    m1.metric("Available Cash", format_money(total_cash, symbol))
    m2.metric("Total Planned Across 5 Slots", format_money(total_planned, symbol))
    m3.metric("Unallocated / Balance", format_money(leftover, symbol), delta=f"{leftover:,.2f}")

    if total_planned > total_cash:
        st.error(f"🚨 **Mistake Alert {user_name}!** Your 5 slots add up to {symbol}{total_planned:,.2f}, which is {symbol}{abs(leftover):,.2f} MORE than you have!")

    # AI Calculation: Generate Optimal Recommendation across the 5 Slots
    ai_recommended_amounts = []
    for cat in categories:
        cat_items = df_slots[df_slots["Category"] == cat]
        count_in_cat = len(cat_items)
        ideal_cat_budget = total_cash * ai_rules[cat]
        per_slot_ideal = (ideal_cat_budget / count_in_cat) if count_in_cat > 0 else 0.0
        for idx in cat_items.index:
            df_slots.loc[idx, "AI Recommended"] = round(per_slot_ideal, 2)

    df_slots["Difference"] = df_slots["AI Recommended"] - df_slots["Your Amount"]

    # Two Side-by-Side Interactive Charts
    ch1, ch2 = st.columns(2)

    with ch1:
        st.subheader("📊 Chart 1: Your 5-Slot Plan")
        fig_user = px.pie(
            df_slots,
            values="Your Amount",
            names="Item",
            hole=0.45,
            color_discrete_sequence=px.colors.qualitative.Pastel
        )
        fig_user.update_traces(textposition="inside", textinfo="percent+label")
        fig_user.update_layout(showlegend=False, margin=dict(t=20, b=20, l=20, r=20))
        st.plotly_chart(fig_user, use_container_width=True)

    with ch2:
        st.subheader("🤖 Chart 2: What AI Says You Should Invest In")
        fig_ai = go.Figure(data=[
            go.Bar(name="Your Plan", x=df_slots["Item"], y=df_slots["Your Amount"], marker_color="#EF4444"),
            go.Bar(name="AI Recommended", x=df_slots["Item"], y=df_slots["AI Recommended"], marker_color="#10B981")
        ])
        fig_ai.update_layout(
            barmode="group",
            yaxis_title=f"Amount ({symbol})",
            margin=dict(t=20, b=20, l=20, r=20),
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
        )
        st.plotly_chart(fig_ai, use_container_width=True)

    # AI Mistake-Prevention Table
    st.subheader("📋 AI Mistake-Prevention & Investment Verdict")
    verdicts = []
    for _, row in df_slots.iterrows():
        diff = row["Difference"]
        if row["Category"] == "Impulse / Fun Wants" and diff < -100:
            v = f"🛑 CUT SPENDING: Reduce by {symbol}{abs(diff):,.2f} (Don't let wants trap your growth)"
        elif row["Category"] in ["Business & Investing", "Savings & Safety"] and diff > 100:
            v = f"🚀 INVEST MORE: Add {symbol}{diff:,.2f} here to grow your wealth faster"
        elif abs(diff) <= 100:
            v = "✅ SMART MOVE: Right on target"
        elif diff > 100:
            v = f"🟢 SAFE: You have {symbol}{diff:,.2f} room left"
        else:
            v = f"⚠️ WATCH OUT: {symbol}{abs(diff):,.2f} above AI safety limit"
        verdicts.append(v)

    summary_table = pd.DataFrame({
        "Your 5 Real-Life Slots": df_slots["Item"],
        "Category": df_slots["Category"],
        "Your Plan": df_slots["Your Amount"].apply(lambda x: f"{symbol}{x:,.2f}"),
        "AI Recommended": df_slots["AI Recommended"].apply(lambda x: f"{symbol}{x:,.2f}"),
        "AI Action Advice": verdicts
    })
    st.dataframe(summary_table, use_container_width=True, hide_index=True)

    # Download CSV
    csv_plan = summary_table.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="📥 Download My 5-Slot AI Plan (CSV)",
        data=csv_plan,
