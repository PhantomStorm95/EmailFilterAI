# timeSaved.py
import pandas as pd

# --- CONFIG ---
# Average time in minutes to manually check an email
AVG_MIN_PER_EMAIL = 0.5  # 30 seconds per email

# --- LOAD DATA ---
df = pd.read_csv('monthly_filter_summary.csv')

# Check required columns
required_cols = ['month', 'Total_Without_Filter', 'Relevant_Emails']
for col in required_cols:
    if col not in df.columns:
        raise ValueError(f"Missing required column: {col}")

# --- CALCULATE TIME SPENT ---
df['Time_Without_Filter_Hours'] = (df['Total_Without_Filter'] * AVG_MIN_PER_EMAIL / 60).round(2)
df['Time_With_Filter_Hours'] = (df['Relevant_Emails'] * AVG_MIN_PER_EMAIL / 60).round(2)
df['Time_Saved_Hours'] = (df['Time_Without_Filter_Hours'] - df['Time_With_Filter_Hours']).round(2)

# --- SELECT OUTPUT FOR GRAPH ---
output_df = df[['month', 'Time_Without_Filter_Hours', 'Time_With_Filter_Hours', 'Time_Saved_Hours']]

# --- SAVE CSV ---
output_file = 'time_saved_summary.csv'
output_df.to_csv(output_file, index=False)

print(f"✅ Data saved to: {output_file}")
print(output_df)
