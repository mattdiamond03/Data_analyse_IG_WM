# -*- coding: utf-8 -*-
"""warmtemeters samenvoegen.ipynb

Created in google Colab.
"""

import pandas as pd
import glob
import os

# Get all CSV files that start with 'warmtemeter_' in the /content/ directory
csv_files = glob.glob('/content/warmtemeter_*.csv')

# Define the full set of original column names as provided by the user
original_column_names = [
    'ts_utc', 'epoch_s', 'adminId', 'EBoiler', 'HeatPumpPowerWInst',
    'HeatPumpWhCum', 'HeatingWaterEnergyJCum', 'HeatingWaterFlowTempInst',
    'WPUCoolingWaterEnergyJCum', 'WPUHeatingWaterEnergyJCum', 'WPUHeatingWaterFlowTempInst'
]

# Define the columns that the user explicitly wants in the final DataFrame, in their desired order
desired_final_columns_data = [
    'ts_utc', 'HeatPumpWhCum', 'WPUHeatingWaterEnergyJCum', 'HeatingWaterEnergyJCum'
]

combined_df_list = []

for file_path in csv_files:
    # Extract address from filename (e.g., 'Steenenbaak_78' from 'warmtemeter_Steenenbaak_78.csv')
    file_name = os.path.basename(file_path)
    address = file_name.replace('warmtemeter_', '').replace('.csv', '')

    # Load the CSV file, skipping lines starting with '#' and the first data row (skiprows=1).
    # Assign the user-provided 'original_column_names' to the actual data columns.
    # `on_bad_lines='skip'` is used to handle any malformed rows gracefully.
    df = pd.read_csv(file_path, comment='#', header=None, names=original_column_names, skiprows=1, on_bad_lines='skip')

    # Select and reorder the desired columns from the loaded DataFrame
    df = df[desired_final_columns_data].copy()

    # Add the 'adress' column at the beginning
    df.insert(0, 'adress', address)

    combined_df_list.append(df)

# Concatenate all dataframes into a single one
final_df = pd.concat(combined_df_list, ignore_index=True)

# Convert 'ts_utc' to datetime, coercing errors to NaT (Not a Time)
# Specify the format to ensure consistent and correct parsing
final_df['ts_utc'] = pd.to_datetime(final_df['ts_utc'], format='%Y-%m-%dT%H:%M:%SZ', errors='coerce')

# Convert the energy columns to numeric, coercing errors to NaN
for col in ['HeatPumpWhCum', 'WPUHeatingWaterEnergyJCum', 'HeatingWaterEnergyJCum']:
    final_df[col] = pd.to_numeric(final_df[col], errors='coerce')

# Display the first 5 rows of the combined DataFrame
display(final_df.head())

# Display information about the combined DataFrame
print(final_df.info())
