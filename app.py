import streamlit as st
import yfinance as yf
import numpy as np

st.title("📊 DCF Valuation App (Yahoo Finance)")

# --- User Input: Stock Symbol ---
ticker_symbol = st.text_input("Enter Stock Symbol (e.g., AAPL):", "AAPL")

# Fetch data
if ticker_symbol:
    ticker = yf.Ticker(ticker_symbol)
    info = ticker.info

    # --- Default Data from Yahoo ---
    try:
        revenue = info.get("totalRevenue", 1e9)
        debt = info.get("totalDebt", 0)
        cash = info.get("totalCash", 0)
        shares_outstanding = info.get("sharesOutstanding", 1e8)
    except:
        st.warning("Error fetching data. Using fallback values.")
        revenue = 1e9
        debt = 0
        cash = 0
        shares_outstanding = 1e8

    st.subheader("📥 Inputs (Editable)")

    # --- Editable Inputs ---
    revenue = st.number_input("Current Revenue", value=float(revenue))
    debt = st.number_input("Total Debt", value=float(debt))
    cash = st.number_input("Cash & Equivalents", value=float(cash))
    shares_outstanding = st.number_input("Shares Outstanding", value=float(shares_outstanding))

    growth_rate = st.slider("Annual Revenue Growth Rate (%)", 0.0, 30.0, 5.0) / 100
    ebit_margin = st.slider("EBIT Margin (%)", 0.0, 50.0, 15.0) / 100
    tax_rate = st.slider("Tax Rate (%)", 0.0, 50.0, 21.0) / 100
    reinvestment_rate = st.slider("Reinvestment Rate (%)", 0.0, 100.0, 50.0) / 100
    wacc = st.slider("WACC / Discount Rate (%)", 1.0, 20.0, 10.0) / 100
    terminal_growth = st.slider("Terminal Growth Rate (%)", 0.0, 5.0, 2.0) / 100

    years = st.slider("Projection Years", 3, 10, 5)

    # --- DCF Calculation ---
    revenues = []
    fcf_list = []

    current_revenue = revenue

    for year in range(years):
        current_revenue *= (1 + growth_rate)
        revenues.append(current_revenue)

        ebit = current_revenue * ebit_margin
        nopat = ebit * (1 - tax_rate)
        reinvestment = nopat * reinvestment_rate
        fcf = nopat - reinvestment

        fcf_list.append(fcf)

    # Discount FCFs
    discounted_fcf = [
        fcf / ((1 + wacc) ** (i + 1)) for i, fcf in enumerate(fcf_list)
    ]

    # Terminal Value
    terminal_value = (
        fcf_list[-1] * (1 + terminal_growth)
    ) / (wacc - terminal_growth)

    discounted_terminal = terminal_value / ((1 + wacc) ** years)

    enterprise_value = sum(discounted_fcf) + discounted_terminal
    equity_value = enterprise_value - debt + cash
    intrinsic_value = equity_value / shares_outstanding

    # --- Output ---
    st.subheader("📈 Results")

    st.metric("Enterprise Value", f"${enterprise_value:,.0f}")
    st.metric("Equity Value", f"${equity_value:,.0f}")
    st.metric("Intrinsic Value per Share", f"${intrinsic_value:.2f}")

    st.subheader("📊 Cash Flow Projection")
    st.line_chart(fcf_list)
