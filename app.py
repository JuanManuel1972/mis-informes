import sqlite3
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Financial Reports", layout="wide")
st.title("📊 Accounting & Financial Reports")
st.caption(
    "Automated Accounting Pipeline: Microsoft Access → SQLite → Python &"
    " Streamlit"
)

# 1. Connect to SQLite database
conn = sqlite3.connect("datos.db")
df_balance = pd.read_sql("SELECT * FROM [BalanceSheet]", conn)
df_resultados = pd.read_sql("SELECT * FROM [IncomeStatement]", conn)
df_comprobacion = pd.read_sql("SELECT * FROM [TrialBalance]", conn)
conn.close()

# 2. Calculate Key Performance Indicators (KPIs) dynamically
total_assets = df_balance[df_balance["AccountType"] == "Asset"][
    "AccountBalance"
].sum()
total_liab_equity = df_balance[
    df_balance["AccountType"].isin(["Liability", "Equity"])
]["AccountBalance"].sum()
total_revenue = df_resultados[df_resultados["AccountType"] == "Revenue"][
    "AccountBalance"
].sum()
net_profit = df_resultados["NetImpact"].sum()

# 3. Top summary metric cards
col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Assets", f"€{total_assets:,.2f}")
col2.metric("Liabilities & Equity", f"€{total_liab_equity:,.2f}")
col3.metric("Total Revenue", f"€{total_revenue:,.2f}")
col4.metric("Net Profit / (Loss)", f"€{net_profit:,.2f}")

st.divider()

# 4. Three tabs with tables and interactive charts
tab1, tab2, tab3 = st.tabs(
    ["Balance Sheet", "Income Statement", "Trial Balance"]
)

with tab1:
  st.subheader("Balance Sheet")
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
  resumen_balance = df_balance.groupby("AccountType", as_index=False)[
      "AccountBalance"
  ].sum()
  st.bar_chart(resumen_balance, x="AccountType", y="AccountBalance")

with tab2:
  st.subheader("Income Statement")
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
  st.bar_chart(df_resultados, x="AccountName", y="AccountBalance")

with tab3:
  st.subheader("Trial Balance")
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
  total_debit = df_comprobacion["DebitBalance"].sum()
  total_credit = df_comprobacion["CreditBalance"].sum()
  c1, c2 = st.columns(2)
  c1.info(f"**Total Debits:** €{total_debit:,.2f}")
  c2.success(f"**Total Credits:** €{total_credit:,.2f}")

  st.subheader("Debits vs. Credits by Account")
  df_activas = df_comprobacion[
      (df_comprobacion["DebitBalance"] > 0)
      | (df_comprobacion["CreditBalance"] > 0)
  ]
  st.bar_chart(df_activas, x="AccountName", y=["DebitBalance", "CreditBalance"])