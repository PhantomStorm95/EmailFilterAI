import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime, timedelta
import matplotlib.dates as mdates

# === CONFIGURATION ===
CSV_FILE = 'email_predictions_log.csv'
SENDER_FILTER = 'linkedin.com'
THRESHOLD = 0.25
EXPORT_FILE = 'weekly_accuracy_output.csv'
PLOT_FILE = 'weekly_accuracy_plot.png'

# === LOAD DATA ===
df = pd.read_csv(CSV_FILE)
df['date'] = pd.to_datetime(df['date'])

# Filter to last 28 days
cutoff = datetime.now() - timedelta(days=28)
df = df[df['date'] >= cutoff]

# Filter by sender
df = df[df['sender'].str.contains(SENDER_FILTER, case=False, na=False)]

# Compute accuracy per day
df['is_accurate'] = df['scam_score'] < THRESHOLD
df['date_only'] = df['date'].dt.date
accuracy_by_day = df.groupby('date_only')['is_accurate'].mean().reset_index()
accuracy_by_day.columns = ['Date', 'Accuracy']
accuracy_by_day['Date'] = pd.to_datetime(accuracy_by_day['Date'])

# Export CSV
accuracy_by_day.to_csv(EXPORT_FILE, index=False)

# === PLOT ===
plt.figure(figsize=(12, 6))

# Scatter plot with color representing accuracy
scatter = plt.scatter(
    accuracy_by_day['Date'],
    accuracy_by_day['Accuracy'],
    c=accuracy_by_day['Accuracy'],
    cmap='viridis',
    edgecolor='black',
    s=100,
    alpha=0.85
)

# Annotate high and low points
for idx, row in accuracy_by_day.iterrows():
    if row['Accuracy'] < 0.20 or row['Accuracy'] > 0.90:
        label = f"{row['Accuracy']:.2f}"
        plt.annotate(label, (row['Date'], row['Accuracy']),
                     textcoords="offset points", xytext=(0, 8), ha='center', fontsize=8, color='black')

# Plot formatting
plt.colorbar(scatter, label='Model Accuracy')
plt.title('📈 Accuracy of AI Email Filter on LinkedIn Emails (Past 4 Weeks)', fontsize=14)
plt.xlabel('Date')
plt.ylabel('Accuracy')
plt.ylim(0, 1.05)
plt.grid(True, linestyle='--', alpha=0.6)

# Date formatting
plt.gca().xaxis.set_major_formatter(mdates.DateFormatter('%b %d'))
plt.gca().xaxis.set_major_locator(mdates.DayLocator(interval=3))  # Show every 3rd day
plt.xticks(rotation=45)

plt.tight_layout()
plt.savefig(PLOT_FILE)
plt.show()

print(f"\n✅ Plot saved as: {PLOT_FILE}")
print(f"✅ Accuracy data saved as: {EXPORT_FILE}")
