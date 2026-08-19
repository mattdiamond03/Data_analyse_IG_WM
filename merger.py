# -*- coding: utf-8 -*-
"""
merger.ipynb
"""

import pandas as pd

# ==========================================================
# Read the CSV files
# ==========================================================
intergas = pd.read_csv(
    "/content/Export Intergasdata warmtemeters.csv",
    sep=";",
    encoding="utf-8-sig"
)

dagtotalen = pd.read_csv(
    "/content/Dagtotalen_Warmtepomp.csv",
    sep=";", # Changed separator from comma to semicolon
    encoding="utf-8-sig"
)

# ==========================================================
# Clean column names
# ==========================================================
intergas.columns = intergas.columns.str.strip()
dagtotalen.columns = dagtotalen.columns.str.strip()

# ==========================================================
# Convert dates
# ==========================================================
intergas["extract_date"] = pd.to_datetime(intergas["extract_date"]).dt.date
dagtotalen["date"] = pd.to_datetime(dagtotalen["date"]).dt.date

# ==========================================================
# Select only the required columns
# ==========================================================
intergas = intergas[[
    "address",
    "extract_date",
    "electricity_usage_heatpump",
    "total_heat_flow_from_heatpump_to_system",
    "average_boiler_heat_flow_influx", "temperature_setpoint_changes",
    "min_temperature_setpoint",	"max_temperature_setpoint",
    "average_temperature_setpoint",	"min_room_temperature",
    "max_room_temperature",	"average_room_temperature"
]]

dagtotalen = dagtotalen[[
    "adres",
    "date",
    "Electricity_kWh",
    "HeatPumpHeat_kWh",
    "BoilerHeat_kWh",
    "COP"
]]

# ==========================================================
# Merge on address + date
# ==========================================================
merged = pd.merge(
    dagtotalen,
    intergas,
    left_on=["adres", "date"],
    right_on=["address", "extract_date"],
    how="inner"      # use "left" if you want to keep all dagtotalen rows
)

# ==========================================================
# Create the requested output
# ==========================================================
result = merged[[
    "adres",
    "date",
    "Electricity_kWh",
    "electricity_usage_heatpump",
    "HeatPumpHeat_kWh",
    "total_heat_flow_from_heatpump_to_system",
    "BoilerHeat_kWh",
    "average_boiler_heat_flow_influx",
    "COP",
    "temperature_setpoint_changes",
    "min_temperature_setpoint",	"max_temperature_setpoint",
    "average_temperature_setpoint",	"min_room_temperature",
    "max_room_temperature",	"average_room_temperature"
]]

result.columns = [
    "adres",
    "date",
    "Electricity_kWh_dagtotaal",
    "electricity_usage_heatpump",
    "HeatPumpHeat_kWh_dagtotaal",
    "total_heat_flow_from_heatpump_to_system",
    "BoilerHeat_kWh_dagtotaal",
    "average_boiler_heat_flow_influx",
    "COP_dagtotaal", "temperature_setpoint_changes",
    "min_temperature_setpoint",	"max_temperature_setpoint",
    "average_temperature_setpoint",	"min_room_temperature",
    "max_room_temperature",	"average_room_temperature"
]

# ==========================================================
# Save
# ==========================================================
result.to_csv(
    "merged_warmtepomp.csv",
    sep=";",
    index=False,
    encoding="utf-8-sig"
)

print("Done!")
print(f"{len(result)} rows written to merged_warmtepomp.csv")

