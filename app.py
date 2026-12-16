# ==============================================================================
# LIBRARY IMPORTS
# ==============================================================================
import sqlite3  # Connects to and queries the local SQLite database
import pandas as pd  # Handles data manipulation, filtering, and aggregation
import plotly.express as px  # Generates interactive financial charts and graphs
import streamlit as st  # Builds and renders the web dashboard interface

# ==============================================================================
# PAGE CONFIGURATION & HEADER
# ==============================================================================
# Configure browser tab title and set a wide layout to maximize screen space
st.set_page_config(page_title="Financial Reports", layout="wide")

# Render main dashboard title and data pipeline subtitle
st.title("📊 Accounting & Financial Reports")
st.caption(
    "Automated Accounting Pipeline: Microsoft Access → SQLite → Python &"
    " Streamlit"
)

# ==============================================================================
# 1. DATA EXTRACTION (ETL - EXTRACT)
# ==============================================================================
# Establish connection to the local SQLite database exported from MS Access
conn = sqlite3.connect("datos.db")

# Load pre-aggregated financial views/tables into Pandas DataFrames
df_balance = pd.read_sql("SELECT * FROM [BalanceSheet]", conn)
df_resultados = pd.read_sql("SELECT * FROM [IncomeStatement]", conn)
df_comprobacion = pd.read_sql("SELECT * FROM [TrialBalance]", conn)

# Close the database connection immediately to free up system resources
conn.close()

# ==============================================================================
# 2. FINANCIAL KPI CALCULATIONS (ETL - TRANSFORM)
# ==============================================================================
# Filter and sum total Assets from the Balance Sheet
total_assets = df_balance[df_balance["AccountType"] == "Asset"][
    "AccountBalance"
].sum()

# Filter and sum Liabilities and Equity to verify the accounting equation
total_liab_equity = df_balance[
    df_balance["AccountType"].isin(["Liability", "Equity"])
]["AccountBalance"].sum()

# Calculate total operating Revenue from the Income Statement
total_revenue = df_resultados[df_resultados["AccountType"] == "Revenue"][
    "AccountBalance"
].sum()

# Compute bottom-line Net Profit or Loss across all income/expense accounts
net_profit = df_resultados["NetImpact"].sum()

# ==============================================================================
# 3. EXECUTIVE KPI SUMMARY CARDS (ETL - LOAD)
# ==============================================================================
# Create a 4-column grid to display high-level financial metrics formatted in Euros (€)
col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Assets", f"€{total_assets:,.2f}")
col2.metric("Liabilities & Equity", f"€{total_liab_equity:,.2f}")
col3.metric("Total Revenue", f"€{total_revenue:,.2f}")
col4.metric("Net Profit / (Loss)", f"€{net_profit:,.2f}")

st.divider()

# ==============================================================================
# 4. INTERACTIVE FINANCIAL STATEMENTS & VISUALIZATIONS
# ==============================================================================
# Organize the core accounting reports into three navigable tabs
tab1, tab2, tab3 = st.tabs(
    ["Balance Sheet", "Income Statement", "Trial Balance"]
)

# ------------------------------------------------------------------------------
# TAB 1: BALANCE SHEET
# ------------------------------------------------------------------------------
with tab1:
  st.subheader("Balance Sheet")

  # Render interactive data table with custom column headers and Euro currency formatting
  st.dataframe(
      df_balance,
      use_container_width=True,
      hide_index=True,
      column_config={
          "AccountCode": st.column_config.TextColumn("Account Code"),
          "AccountName": st.column_config.TextColumn("Account Name"),
          "AccountType": st.column_config.TextColumn("Account Type"),
          "AccountBalance": st.column_config.NumberColumn(
              "Balance", format="€ %,.2f"
          ),
      },
  )

  st.subheader("Accounting Equation Overview")

  # Interactive radio selector allowing users to switch visualization styles dynamically
  tipo_grafico_1 = st.radio(
      "Select chart style:",
      ["Bar Chart", "Pie Chart", "Donut Chart"],
      horizontal=True,
      key="chart_bs",  # Unique widget key to prevent Streamlit state conflicts
  )

  # Group balances by Account Type (Asset, Liability, Equity) for macro comparison
  resumen_balance = df_balance.groupby("AccountType", as_index=False)[
      "AccountBalance"
  ].sum()

  # Render the selected Plotly visualization
  if tipo_grafico_1 == "Bar Chart":
    fig1 = px.bar(
        resumen_balance,
        x="AccountType",
        y="AccountBalance",
        color="AccountType",
        text_auto=",.2f",
    )
  elif tipo_grafico_1 == "Pie Chart":
    fig1 = px.pie(
        resumen_balance, names="AccountType", values="AccountBalance", hole=0
    )
  else:
    fig1 = px.pie(
        resumen_balance, names="AccountType", values="AccountBalance", hole=0.45
    )

  st.plotly_chart(fig1, use_container_width=True)

# ------------------------------------------------------------------------------
# TAB 2: INCOME STATEMENT (PROFIT & LOSS)
# ------------------------------------------------------------------------------
with tab2:
  st.subheader("Income Statement")

  # Display detailed Revenue and Expense accounts along with their Net Impact
  st.dataframe(
      df_resultados,
      use_container_width=True,
      hide_index=True,
      column_config={
          "AccountCode": st.column_config.TextColumn("Account Code"),
          "AccountName": st.column_config.TextColumn("Account Name"),
          "AccountType": st.column_config.TextColumn("Account Type"),
          "AccountBalance": st.column_config.NumberColumn(
              "Balance", format="€ %,.2f"
          ),
          "NetImpact": st.column_config.NumberColumn(
              "Net Impact", format="€ %,.2f"
          ),
      },
  )

  st.subheader("Revenue & Expenses Breakdown")

  # Interactive chart switcher for Income Statement account distribution
  tipo_grafico_2 = st.radio(
      "Select chart style:",
      ["Bar Chart", "Pie Chart", "Donut Chart"],
      horizontal=True,
      key="chart_is",
  )

  if tipo_grafico_2 == "Bar Chart":
    fig2 = px.bar(
        df_resultados,
        x="AccountName",
        y="AccountBalance",
        color="AccountType",
        text_auto=",.2f",
    )
  elif tipo_grafico_2 == "Pie Chart":
    fig2 = px.pie(
        df_resultados, names="AccountName", values="AccountBalance", hole=0
    )
  else:
    fig2 = px.pie(
        df_resultados, names="AccountName", values="AccountBalance", hole=0.45
    )

  st.plotly_chart(fig2, use_container_width=True)

# ------------------------------------------------------------------------------
# TAB 3: TRIAL BALANCE & DOUBLE-ENTRY VERIFICATION
# ------------------------------------------------------------------------------
with tab3:
  st.subheader("Trial Balance")

  # Display all ledger accounts with separate Debit and Credit columns
  st.dataframe(
      df_comprobacion,
      use_container_width=True,
      hide_index=True,
      column_config={
          "AccountCode": st.column_config.TextColumn("Account Code"),
          "AccountName": st.column_config.TextColumn("Account Name"),
          "AccountType": st.column_config.TextColumn("Account Type"),
          "DebitBalance": st.column_config.NumberColumn(
              "Debit", format="€ %,.2f"
          ),
          "CreditBalance": st.column_config.NumberColumn(
              "Credit", format="€ %,.2f"
          ),
      },
  )

  # Calculate total Debits and Credits to verify double-entry accounting accuracy
  total_debit = df_comprobacion["DebitBalance"].sum()
  total_credit = df_comprobacion["CreditBalance"].sum()

  # Display visual verification banners for Debit/Credit parity
  c1, c2 = st.columns(2)
  c1.info(f"**Total Debits:** €{total_debit:,.2f}")
  c2.success(f"**Total Credits:** €{total_credit:,.2f}")

  st.subheader("Debits vs. Credits by Account")

  # Interactive chart switcher comparing vertical vs. horizontal grouped bars
  tipo_grafico_3 = st.radio(
      "Select chart style:",
      ["Grouped Bar Chart", "Horizontal Bar Chart"],
      horizontal=True,
      key="chart_tb",
  )

  # Filter out zero-balance accounts to keep the visual comparison clean and readable
  df_activas = df_comprobacion[
      (df_comprobacion["DebitBalance"] > 0)
      | (df_comprobacion["CreditBalance"] > 0)
  ]

  if tipo_grafico_3 == "Grouped Bar Chart":
    fig3 = px.bar(
        df_activas,
        x="AccountName",
        y=["DebitBalance", "CreditBalance"],
        barmode="group",
    )
  else:
    fig3 = px.bar(
        df_activas,
        y="AccountName",
        x=["DebitBalance", "CreditBalance"],
        orientation="h",
        barmode="group",
    )

  st.plotly_chart(fig3, use_container_width=True)
