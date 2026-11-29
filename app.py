import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(page_title="ApexWealth & SmartMoney", page_icon="🌍", layout="wide")

st.title("🌍 ApexWealth & SmartMoney: AI Financial Advisor")
st.markdown("Built for **everyone**—from ₦25,000 side-hustlers and middle-income earners to multi-millionaire investors.")
st.divider()

st.sidebar.header("⚙️ Step 1: Your Profile & Currency")
user_name = st.sidebar.text_input("Your Name / Portfolio", value="David")

currencies = {
    "NGN (₦)": ("₦", 1500),
    "USD ($)": ("$", 1),
    "GBP (£)": ("£", 0.78),
    "EUR (€)": ("€", 0.92),
    "CAD (C$)": ("C$", 1.38),
    "ZAR (R)": ("R", 18.0)
}
curr_choice = st.sidebar.selectbox("Currency", list(currencies.keys()))
symbol, rate = currencies[curr_choice]

life_tier = st.sidebar.selectbox(
    "Select Financial Stage",
    ["Starter (₦25,000)", "Middle-Income (₦500,000)", "Millionaire / HNI (₦10M+ / $1M+)"]
)

if "Starter" in life_tier:
    def_cash, step_cash = round((25000 / 1500) * rate, 2), round((1000 / 1500) * rate, 2)
elif "Middle" in life_tier:
    def_cash, step_cash = round((500000 / 1500) * rate, 2), round((10000 / 1500) * rate, 2)
else:
    def_cash, step_cash = float(1000000 * rate), float(50000 * rate)

total_cash = st.sidebar.number_input(
    f"Total Money Available ({symbol})", min_value=10.0, value=float(def_cash), step=max(1.0, float(step_cash))
)

tab1, tab2 = st.tabs(["🧠 5-Slot Real-Life AI Planner", "📈 ApexWealth Pro Rebalancer"])

with tab1:
    st.subheader(f"Enter Any 5 Things You Are Facing ({symbol}{total_cash:,.2f})")
    if "Starter" in life_tier:
        presets = [
            ("Small Business / Hustle", "Business & Investing", total_cash * 0.35),
            ("Emergency Savings", "Savings & Safety", total_cash * 0.15),
            ("Food, Transport & Data", "Essential Needs", total_cash * 0.25),
            ("PS5 / Sneakers / Outing", "Impulse / Fun Wants", total_cash * 0.25),
            ("Coding / Skill Course", "Business & Investing", 0.0)
        ]
        ai_rules = {"Business & Investing": 0.45, "Savings & Safety": 0.15, "Essential Needs": 0.25, "Impulse / Fun Wants": 0.15}
    elif "Middle" in life_tier:
        presets = [
            ("Rent & Utility Bills", "Essential Needs", total_cash * 0.35),
            ("Treasury Bills / Mutual Funds", "Business & Investing", total_cash * 0.20),
            ("Emergency Buffer", "Savings & Safety", total_cash * 0.15),
            ("Family Support", "Essential Needs", total_cash * 0.15),
            ("Lifestyle / Phone Upgrade", "Impulse / Fun Wants", total_cash * 0.15)
        ]
        ai_rules = {"Business & Investing": 0.30, "Savings & Safety": 0.15, "Essential Needs": 0.45, "Impulse / Fun Wants": 0.10}
    else:
        presets = [
            ("Tech & Global Equities", "Business & Investing", total_cash * 0.45),
            ("Commercial Real Estate", "Business & Investing", total_cash * 0.25),
            ("Sovereign Dollar Bonds", "Savings & Safety", total_cash * 0.15),
            ("Family Office Expenses", "Essential Needs", total_cash * 0.05),
            ("Luxury Cars / Travel", "Impulse / Fun Wants", total_cash * 0.10)
        ]
        ai_rules = {"Business & Investing": 0.70, "Savings & Safety": 0.20, "Essential Needs": 0.05, "Impulse / Fun Wants": 0.05}

    cats = ["Business & Investing", "Savings & Safety", "Essential Needs", "Impulse / Fun Wants"]
    slot_data = []

    for i in range(5):
        c1, c2, c3 = st.columns([3, 2, 2])
        name = c1.text_input(f"Item {i+1}", value=presets[i][0], key=f"n_{i}_{life_tier}")
        cat = c2.selectbox(f"Category {i+1}", cats, index=cats.index(presets[i][1]), key=f"c_{i}_{life_tier}")
        amt = c3.number_input(f"Amount {i+1} ({symbol})", min_value=0.0, value=float(presets[i][2]), step=max(1.0, float(step_cash)), key=f"a_{i}_{life_tier}")
        slot_data.append({"Item": name, "Category": cat, "Your Amount": amt})

    df = pd.DataFrame(slot_data)
    planned = df["Your Amount"].sum()
    leftover = total_cash - planned

    m1, m2, m3 = st.columns(3)
    m1.metric("Available Cash", f"{symbol}{total_cash:,.2f}")
    m2.metric("Total Planned", f"{symbol}{planned:,.2f}")
    m3.metric("Balance Left", f"{symbol}{leftover:,.2f}")

    if planned > total_cash:
        st.error(f"🚨 Overspending Alert! You planned {symbol}{abs(leftover):,.2f} more than you have.")

    for cat in cats:
        sub = df[df["Category"] == cat]
        ideal = (total_cash * ai_rules[cat]) / len(sub) if len(sub) > 0 else 0.0
        df.loc[sub.index, "AI Recommended"] = round(ideal, 2)

    df["Diff"] = df["AI Recommended"] - df["Your Amount"]

    ch1, ch2 = st.columns(2)
    with ch1:
        st.plotly_chart(px.pie(df, values="Your Amount", names="Item", hole=0.4, title="Your 5-Slot Plan"), use_container_width=True)
    with ch2:
        fig = go.Figure([
            go.Bar(name="Your Plan", x=df["Item"], y=df["Your Amount"], marker_color="#EF4444"),
            go.Bar(name="AI Recommended", x=df["Item"], y=df["AI Recommended"], marker_color="#10B981")
        ])
        fig.update_layout(barmode="group", title="What AI Says You Should Invest In")
        st.plotly_chart(fig, use_container_width=True)

    verdicts = []
    for _, r in df.iterrows():
        if r["Category"] == "Impulse / Fun Wants" and r["Diff"] < -100:
            verdicts.append(f"🛑 CUT SPENDING by {symbol}{abs(r['Diff']):,.2f}")
        elif r["Category"] in ["Business & Investing", "Savings & Safety"] and r["Diff"] > 100:
            verdicts.append(f"🚀 INVEST {symbol}{r['Diff']:,.2f} MORE")
        elif abs(r["Diff"]) <= 100:
            verdicts.append("✅ ON TARGET")
        else:
            verdicts.append(f"🟢 SAFE ({symbol}{abs(r['Diff']):,.2f} buffer)")

    out_df = pd.DataFrame({
        "Real-Life Slot": df["Item"],
        "Category": df["Category"],
        "Your Plan": df["Your Amount"].apply(lambda x: f"{symbol}{x:,.2f}"),
        "AI Recommended": df["AI Recommended"].apply(lambda x: f"{symbol}{x:,.2f}"),
        "AI Verdict": verdicts
    })
    st.dataframe(out_df, use_container_width=True, hide_index=True)
    st.download_button("📥 Download My AI Plan (CSV)", out_df.to_csv(index=False).encode("utf-8"), f"{user_name}_Plan.csv", "text/csv")

with tab2:
    st.subheader(f"📈 ApexWealth Institutional Rebalancer ({symbol})")
    strat = st.selectbox("Wealth Strategy", ["Balanced (40/25/20/15)", "Conservative (20/30/45/5)", "Aggressive (55/15/5/25)"])
    if "Conservative" in strat:
        targets = {"Tech Equities": 0.20, "Real Estate": 0.30, "Sovereign Bonds": 0.45, "Venture Capital": 0.05}
    elif "Aggressive" in strat:
        targets = {"Tech Equities": 0.55, "Real Estate": 0.15, "Sovereign Bonds": 0.05, "Venture Capital": 0.25}
    else:
        targets = {"Tech Equities": 0.40, "Real Estate": 0.25, "Sovereign Bonds": 0.20, "Venture Capital": 0.15}

    c1, c2, c3, c4 = st.columns(4)
    w_tech = c1.number_input(f"Tech Equities ({symbol})", 0.0, value=float(total_cash * 0.52), step=max(10.0, float(step_cash)))
    w_re = c2.number_input(f"Real Estate ({symbol})", 0.0, value=float(total_cash * 0.24), step=max(10.0, float(step_cash)))
    w_bonds = c3.number_input(f"Bonds ({symbol})", 0.0, value=float(total_cash * 0.12), step=max(10.0, float(step_cash)))
    w_vc = c4.number_input(f"Venture Capital ({symbol})", 0.0, value=float(total_cash * 0.12), step=max(10.0, float(step_cash)))

    holdings = {"Tech Equities": w_tech, "Real Estate": w_re, "Sovereign Bonds": w_bonds, "Venture Capital": w_vc}
    aum = sum(holdings.values())
    if aum > 0:
        rows = []
        for asset, tp in targets.items():
            cv = holdings[asset]
            diff = (aum * tp) - cv
            act = f"🟢 BUY {symbol}{diff:,.2f}" if diff > (100 * rate) else (f"🔴 SELL {symbol}{abs(diff):,.2f}" if diff < -(100 * rate) else "⚪ HOLD")
            rows.append({"Asset": asset, "Current": f"{symbol}{cv:,.2f}", "Current %": round((cv / aum) * 100, 1), "Target %": round(tp * 100, 1), "Action": act})
        rdf = pd.DataFrame(rows)
        st.dataframe(rdf, use_container_width=True, hide_index=True)
        fig2 = go.Figure([
            go.Bar(name="Current %", x=rdf["Asset"], y=rdf["Current %"], marker_color="#3B82F6"),
            go.Bar(name="Target %", x=rdf["Asset"], y=rdf["Target %"], marker_color="#10B981")
        ])
        fig2.update_layout(barmode="group", title="Portfolio Rebalance Comparison (%)")
        st.plotly_chart(fig2, use_container_width=True)
