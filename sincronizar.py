# ==============================================================================
# LIBRARY IMPORTS
# ==============================================================================
import sqlite3  # Built-in Python library to create and manage SQLite databases
import subprocess  # Allows Python to execute terminal/system commands (like Git)
import pandas as pd  # Data analysis library used here to read CSVs and write to SQL

# ==============================================================================
# 1. DATA MAPPING CONFIGURATION (ETL - EXTRACT SETUP)
# ==============================================================================
# Define a Python dictionary mapping target SQLite table names (keys)
# to their corresponding source CSV files exported from MS Access (values).
archivos = {
    "BalanceSheet": "BalanceSheet.csv",
    "IncomeStatement": "IncomeStatement.csv",
    "TrialBalance": "TrialBalance.csv",
}

# ==============================================================================
# 2. CSV EXTRACTION & SQLITE DATABASE LOADING (ETL - TRANSFORM & LOAD)
# ==============================================================================
# Open a connection to 'datos.db' (creates the file automatically if it doesn't exist)
conn_sqlite = sqlite3.connect("datos.db")

# Iterate through each key-value pair in the 'archivos' dictionary
for nombre_tabla, archivo_csv in archivos.items():
  # Read the CSV file into a Pandas DataFrame.
  # Note: 'latin-1' encoding prevents character errors with accents or special symbols (€, ñ, etc.)
  df = pd.read_csv(archivo_csv, encoding="latin-1")

  # Write the DataFrame directly into a SQLite table:
  # - if_exists="replace": Drops the old table and recreates it with fresh data
  # - index=False: Prevents Pandas from saving row numbers (0, 1, 2...) as an extra column
  df.to_sql(nombre_tabla, conn_sqlite, if_exists="replace", index=False)

# Close the database connection to save changes cleanly and release file locks
conn_sqlite.close()

# ==============================================================================
# 3. AUTOMATED VERSION CONTROL & CLOUD DEPLOYMENT (CI/CD PIPELINE)
# ==============================================================================
# Use subprocess.run() to automate Git commands directly from Python,
# pushing the updated database to GitHub to trigger live dashboard updates.

# Stage the updated SQLite database file for commit
subprocess.run(["git", "add", "datos.db"])

# Create a snapshot (commit) of the staged database with a descriptive message
subprocess.run(["git", "commit", "-m", "Actualizacion de datos"])

# Push the committed changes from the local repository to the remote GitHub repository
subprocess.run(["git", "push"])

# Confirm successful execution in the console
print("¡Sincronización completada con éxito!")
