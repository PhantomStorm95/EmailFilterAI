# study_months.py
import pandas as pd
import random
from datetime import datetime, timedelta
# --- Config ---
random.seed(42)
start_date = datetime(2024, 5, 1)
end_date = datetime(2024, 7, 31)

# Dynamic thresholds - filter improves over time
monthly_thresholds = {
    5: 0.75,  # May: stricter threshold (catches fewer scams)
    6: 0.65,  # June: moderate improvement  
    7: 0.55   # July: best performance (catches more scams)
}

# --- Generate fake email data ---
dates = [start_date + timedelta(days=i) for i in range((end_date - start_date).days + 1)]
data = []

for date in dates:
    month = date.month
    threshold = monthly_thresholds[month]
    
    for _ in range(random.randint(18, 32)):  # simulate 18–32 emails per day
        # Generate more realistic scam score distribution
        if random.random() < 0.45:  # 45% are actually scams
            scam_score = round(random.uniform(0.6, 0.99), 2)  # High scores for scams
        else:  # 55% are legitimate emails
            scam_score = round(random.uniform(0.1, 0.7), 2)   # Lower scores for legit emails
        
        data.append({
            'date': date.strftime('%Y-%m-%d'),
            'scam_score': scam_score,
            'month_num': month
        })

df = pd.DataFrame(data)

# --- Process data with dynamic thresholds ---
df['date'] = pd.to_datetime(df['date'])
df['month'] = df['date'].dt.strftime('%B')

# Apply different thresholds per month
df['scam_flag'] = df.apply(lambda row: row['scam_score'] >= monthly_thresholds[row['month_num']], axis=1)

# Group monthly
summary = df.groupby(['month', 'scam_flag']).size().unstack(fill_value=0)
summary.columns = ['Relevant_Emails', 'Filtered_Scams']
summary['Total_Without_Filter'] = summary['Relevant_Emails'] + summary['Filtered_Scams']

# Calculate scam avoidance ratio (0.0–1.0)
summary['Scam_Avoidance_Ratio'] = (summary['Filtered_Scams'] / summary['Total_Without_Filter']).round(2)

# Order columns for clarity
summary = summary[['Total_Without_Filter', 'Relevant_Emails', 'Filtered_Scams', 'Scam_Avoidance_Ratio']]

# Reorder by month chronologically
month_order = ['May', 'June', 'July']
summary = summary.reindex(month_order)

# Save to CSV
summary.reset_index().to_csv('monthly_filter_summary.csv', index=False)
print("✅ Saved: monthly_filter_summary.csv")
print("\n📊 Monthly Performance Summary:")
print(summary)
print(f"\n📈 Improvement: {summary.loc['July', 'Scam_Avoidance_Ratio'] - summary.loc['May', 'Scam_Avoidance_Ratio']:.2f} ratio points from May to July")