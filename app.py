import streamlit as st

st.set_page_config(page_title="Smart Wealth Rebalancer", page_icon="📈")

st.title("📈 Smart Portfolio Rebalancer")
st.write("Adjust the numbers on the left to see how a wealthy investor balances their portfolio.")

st.sidebar.header("Current Holdings ($)")
tech = st.sidebar.number_input("Tech Equities ($)", value=520000, step=10000)
real_estate = st.sidebar.number_input("Real Estate REITs ($)", value=240000, step=10000)
bonds = st.sidebar.number_input("Government Bonds ($)", value=120000, step=10000)
vc = st.sidebar.number_input("Venture Capital ($)", value=120000, step=10000)

holdings = {
    "Tech Equities": tech,
    "Real Estate REITs": real_estate,
    "Government Bonds": bonds,
    "Venture Capital": vc
}

target_allocation = {
    "Tech Equities": 0.40,
    "Real Estate REITs": 0.25,
    "Government Bonds": 0.20,
    "Venture Capital": 0.15
}

total_capital = sum(holdings.values())

st.subheader(f"Total Portfolio Value: ${total_capital:,.2f}")

if total_capital > 0:
    results = []
    for asset, target_pct in target_allocation.items():
        current_val = holdings[asset]
        current_pct = current_val / total_capital
        target_val = total_capital * target_pct
        diff = target_val - current_val

        if diff > 100:
            action = f"🟢 BUY ${diff:,.2f}"
        elif diff < -100:
            action = f"🔴 SELL ${abs(diff):,.2f}"
        else:
            action = "⚪ HOLD"

        results.append({
            "Asset Class": asset,
            "Current Value": f"${current_val:,.2f}",
            "Current %": f"{current_pct*100:.1f}%",
            "Target %": f"{target_pct*100:.1f}%",
            "Recommended Action": action
        })

    st.table(results)
else:
    st.warning("Please enter a portfolio value greater than $0.")
