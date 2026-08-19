# -*- coding: utf-8 -*-
"""
van interval naar dagbasis.ipynb

Created in google colab
"""

import pandas as pd
from google.colab import drive
import os

# ==========================================================
# Upload bestand
# ==========================================================
filename = "/content/warmtemeters_gecombineerd.csv"

print(f"Bestand geladen: {filename}")

# ==========================================================
# Bestand inlezen
# ==========================================================
if filename.lower().endswith(".csv"):
    df = pd.read_csv(filename, comment='#', sep=',', encoding='utf-8-sig')

elif filename.lower().endswith((".xlsx", ".xls")):
    df = pd.read_excel(filename)

else:
    raise ValueError("Alleen CSV en Excel bestanden worden ondersteund.")

# ==========================================================
# Kolomnamen opschonen
# ==========================================================
df.columns = df.columns.str.strip()

# Convert relevant columns to numeric, coercing errors to NaN
for col in [
    "HeatPumpWhCum",
    "WPUHeatingWaterEnergyJCum",
    "HeatingWaterEnergyJCum",
    "EBoiler",
    "HeatPumpPowerWInst",
    "HeatingWaterFlowTempInst",
    "WPUCoolingWaterEnergyJCum",
    "WPUHeatingWaterFlowTempInst",
    "HeatingWaterRetTempInst",
    "HeatingWaterVolumeM3Cum",
    "epoch_s"
]:
    if col in df.columns:
        df[col] = pd.to_numeric(df[col], errors='coerce')

# Eerste kolom bevat het adres
# Aangepast: Gebruik 'adminId' als de adreskolom in plaats van de eerste kolom.
ADDRESS_COLUMN = 'adres'

# ==========================================================
# Timestamp verwerken
# ==========================================================

# Convert timestamps; invalid values (e.g. comment lines) become NaT
df["ts_utc"] = pd.to_datetime(
    df["ts_utc"],
    utc=True,
    errors="coerce"
)

# Remove rows with invalid timestamps
invalid_rows = df["ts_utc"].isna().sum()
if invalid_rows > 0:
    print(f"Verwijderd: {invalid_rows} rijen met ongeldige timestamp.")

df = df.dropna(subset=["ts_utc"]).copy()

# Convert to local time
df["timestamp"] = df["ts_utc"].dt.tz_convert("Europe/Amsterdam")
df["date"] = df["timestamp"].dt.date

# Sorteren
df = df.sort_values([ADDRESS_COLUMN, "timestamp"])

# ==========================================================
# Laatste meting van iedere dag per woning
# ==========================================================
daily = (
    df.groupby([ADDRESS_COLUMN, "date"])
      .last()
      .reset_index()
)

# ==========================================================
# Dagtotalen berekenen
# ==========================================================

# Elektriciteit warmtepomp (Wh -> kWh)
daily["Electricity_kWh"] = (
    daily.groupby(ADDRESS_COLUMN)["HeatPumpWhCum"].diff() / 1000
)

# Warmte warmtepomp (J -> kWh)
daily["HeatPumpHeat_kWh"] = (
    daily.groupby(ADDRESS_COLUMN)["WPUHeatingWaterEnergyJCum"].diff() / 3_600_000
)

# Warmte cv-ketel (J -> kWh)
daily["BoilerHeat_kWh"] = (
    daily.groupby(ADDRESS_COLUMN)["HeatingWaterEnergyJCum"].diff() / 3_600_000
)

# COP
daily["COP"] = (
    daily["HeatPumpHeat_kWh"] /
    daily["Electricity_kWh"]
)

# Eerste dag van iedere woning verwijderen
daily = daily.dropna(
    subset=[
        "Electricity_kWh",
        "HeatPumpHeat_kWh",
        "BoilerHeat_kWh"
    ]
)

# Afronden
daily["Electricity_kWh"] = daily["Electricity_kWh"].round(5)
daily["HeatPumpHeat_kWh"] = daily["HeatPumpHeat_kWh"].round(5)
daily["BoilerHeat_kWh"] = daily["BoilerHeat_kWh"].round(5)
daily["COP"] = daily["COP"].round(2)

# ==========================================================
# Resultaat
# ==========================================================
result = daily[
    [
        ADDRESS_COLUMN,
        "date",
        "Electricity_kWh",
        "HeatPumpHeat_kWh",
        "BoilerHeat_kWh",
        "COP"
    ]
]

# ==========================================================
# Excel opslaan
# ==========================================================
output_file = "Dagtotalen_Warmtepomp.xlsx"

with pd.ExcelWriter(output_file, engine="openpyxl") as writer:
    result.to_excel(
        writer,
        sheet_name="Dagtotalen",
        index=False
    )

print("\n===================================")
print("Berekening voltooid")
print("===================================")
print(f"Aantal woningen : {result[ADDRESS_COLUMN].nunique()}")
print(f"Aantal records  : {len(result)}")
print("===================================\n")

display(result.head(20))

# ==========================================================
# Download Excel
# ==========================================================
files.download(output_file)


