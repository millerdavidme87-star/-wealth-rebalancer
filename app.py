import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime

# 1. Page Configuration
st.set_page_config(
    page_title="ApexWealth | Global Portfolio Rebalancer",
    page_icon="🌍",
    layout="wide"
)

# Helper function to format large numbers cleanly
def format_large(val, symbol):
    if abs(val) >= 1_000_000_000:
        return f"{symbol}{val / 1_000_000_000:,.2f}B"
    elif abs(val) >= 1_000_000:
        return f"{symbol}{val / 1_000_000:,.2f}M"
    else:
        return f"{symbol}{val:,.2f}"

# 2. Header
st.title("🌍 ApexWealth: Global Portfolio Rebalancer")
st.markdown("Institutional-grade multi-currency asset allocation and downloadable execution reports.")
st.divider()

# 3. Sidebar Settings: Client Name, Currency & Scale
st.sidebar.header("👤 Client & Currency")
client_name = st.sidebar.text_input("Investor / Portfolio Name", value="Aliko Ventures")

currencies = {
    "NGN (₦) - Nigerian Naira": {"symbol": "₦", "rate": 1500},
    "USD ($) - US Dollar": {"symbol": "$", "rate": 1},
    "GBP (£) - British Pound": {"symbol": "£", "rate": 0.78},
    "EUR (€) - Euro": {"symbol": "€", "rate": 0.92},
    "CAD (C$) - Canadian Dollar": {"symbol": "C$", "rate": 1.38},
    "AED (د.إ) - UAE Dirham": {"symbol": "AED ", "rate": 3.67},
    "ZAR (R) - South African Rand": {"symbol": "R", "rate": 18.0},
    "JPY (¥) - Japanese Yen": {"symbol": "¥", "rate": 150}
}

selected_currency = st.sidebar.selectbox("Select Currency", list(currencies.keys()))
symbol = currencies[selected_currency]["symbol"]
rate = currencies[selected_currency]["rate"]

portfolio_tier = st.sidebar.selectbox(
    "Investor Portfolio Tier",
    [
        "High-Net-Worth ($1M+ Tier)",
        "Ultra-High-Net-Worth ($10M+ Tier)",
        "Institutional / Family Office ($100M+ Tier)"
    ]
)

tier_multiplier = 1
if "10M+" in portfolio_tier:
    tier_multiplier = 10
elif "100M+" in portfolio_tier:
    tier_multiplier = 100

scale = rate * tier_multiplier

# 4. Risk Profile Selection
risk_profile = st.sidebar.selectbox(
    "Investment Strategy",
    ["Balanced Growth", "Conservative Wealth Preservation", "Aggressive Tech & VC"]
)

profiles = {
    "Balanced Growth": {
        "Tech & Global Equities": 0.40,
        "Commercial Real Estate": 0.25,
        "Sovereign & Treasury Bonds": 0.20,
        "Venture Capital & Private Equity": 0.15
    },
    "Conservative Wealth Preservation": {
        "Tech & Global Equities": 0.20,
        "Commercial Real Estate": 0.30,
        "Sovereign & Treasury Bonds": 0.45,
        "Venture Capital & Private Equity": 0.05
    },
    "Aggressive Tech & VC": {
        "Tech & Global Equities": 0.55,
        "Commercial Real Estate": 0.15,
        "Sovereign & Treasury Bonds": 0.05,
        "Venture Capital & Private Equity": 0.25
    }
}

target_allocation = profiles[risk_profile]

# 5. Sidebar Holdings Inputs
st.sidebar.header(f"💰 Current Holdings ({symbol})")
step_amount = float(10000 * scale)

tech = st.sidebar.number_input(
    f"Tech & Global Equities ({symbol})",
    min_value=0.0,
    value=float(520000 * scale),
    step=step_amount,
    format="%.2f"
)
real_estate = st.sidebar.number_input(
    f"Commercial Real Estate ({symbol})",
    min_value=0.0,
    value=float(240000 * scale),
    step=step_amount,
    format="%.2f"
)
bonds = st.sidebar.number_input(
    f"Sovereign & Treasury Bonds ({symbol})",
    min_value=0.0,
    value=float(120000 * scale),
    step=step_amount,
    format="%.2f"
)
vc = st.sidebar.number_input(
    f"Venture Capital & Private Equity ({symbol})",
    min_value=0.0,
    value=float(120000 * scale),
    step=step_amount,
    format="%.2f"
)

holdings = {
    "Tech & Global Equities": tech,
    "Commercial Real Estate": real_estate,
    "Sovereign & Treasury Bonds": bonds,
    "Venture Capital & Private Equity": vc
}

total_capital = sum(holdings.values())

# 6. Dashboard Output
if total_capital > 0:
    rows = []
    threshold = 100 * scale
    trades_count = 0

    for asset, target_pct in target_allocation.items():
        current_val = holdings[asset]
        current_pct = current_val / total_capital
        target_val = total_capital * target_pct
        diff = target_val - current_val

        if diff > threshold:
            action = f"BUY {symbol}{diff:,.2f}"
            display_action = f"🟢 {action}"
            trades_count += 1
        elif diff < -threshold:
            action = f"SELL {symbol}{abs(diff):,.2f}"
            display_action = f"🔴 {action}"
            trades_count += 1
        else:
            action = "HOLD"
            display_action = "⚪ HOLD"

        rows.append({
            "Asset Class": asset,
            "Current Value": current_val,
            "Current %": round(current_pct * 100, 1),
            "Target %": round(target_pct * 100, 1),
            "Target Value": target_val,
            "Clean Action": action,
            "Recommended Action": display_action
        })

    df = pd.DataFrame(rows)

    # Top KPI Metrics
    col1, col2, col3 = st.columns(3)
    col1.metric("Total Assets Under Management", format_large(total_capital, symbol), f"{symbol}{total_capital:,.2f}")
    col2.metric("Active Strategy", risk_profile)
    col3.metric("Rebalance Orders", f"{trades_count} Pending Trades")

    st.divider()

    # Interactive Charts
    c1, c2 = st.columns(2)

    with c1:
        st.subheader("Portfolio Asset Distribution")
        fig_pie = px.pie(
            df,
            values="Current Value",
            names="Asset Class",
            hole=0.45,
            color_discrete_sequence=px.colors.qualitative.Bold
        )
        fig_pie.update_traces(textposition="inside", textinfo="percent+label")
        fig_pie.update_layout(showlegend=False, margin=dict(t=20, b=20, l=20, r=20))
        st.plotly_chart(fig_pie, use_container_width=True)

    with c2:
        st.subheader("Current vs. Target Allocation (%)")
        fig_bar = go.Figure(data=[
            go.Bar(name="Current %", x=df["Asset Class"], y=df["Current %"], marker_color="#2563EB"),
            go.Bar(name="Target %", x=df["Asset Class"], y=df["Target %"], marker_color="#10B981")
        ])
        fig_bar.update_layout(
            barmode="group",
            yaxis_title="Allocation (%)",
            margin=dict(t=20, b=20, l=20, r=20),
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
        )
        st.plotly_chart(fig_bar, use_container_width=True)

    st.divider()

    # Execution Table
    st.subheader(f"📋 Institutional Execution Ledger — {client_name}")
    display_df = pd.DataFrame({
        "Asset Class": df["Asset Class"],
        "Current Value": df["Current Value"].apply(lambda x: f"{symbol}{x:,.2f}"),
        "Current %": df["Current %"].apply(lambda x: f"{x:.1f}%"),
        "Target %": df["Target %"].apply(lambda x: f"{x:.1f}%"),
        "Target Value": df["Target Value"].apply(lambda x: f"{symbol}{x:,.2f}"),
        "Recommended Action": df["Recommended Action"]
    })
    st.dataframe(display_df, use_container_width=True, hide_index=True)

    # Pro Feature: Downloadable CSV Report
    export_df = pd.DataFrame({
        "Client Name": [client_name] * len(df),
        "Date": [datetime.now().strftime("%Y-%m-%d")] * len(df),
        "Strategy": [risk_profile] * len(df),
        "Asset Class": df["Asset Class"],
        "Current Value": df["Current Value"].apply(lambda x: f"{symbol}{x:,.2f}"),
        "Current Allocation (%)": df["Current %"],
        "Target Allocation (%)": df["Target %"],
        "Target Value": df["Target Value"].apply(lambda x: f"{symbol}{x:,.2f}"),
        "Execution Order": df["Clean Action"]
    })

    csv_data = export_df.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="📥 Download Official Rebalance Report (CSV / Excel)",
        data=csv_data,
        file_name=f"{client_name.replace(' ', '_')}_Rebalance_Report.csv",
        mime="text/csv",
        type="primary"
    )

else:
    st.warning(f"Enter a portfolio value above {symbol}0 in the sidebar to generate your rebalance plan.")
