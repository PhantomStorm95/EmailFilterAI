import base64
import os.path
from email.header import decode_header
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
import joblib
import pandas as pd
from datetime import datetime, timedelta
from collections import defaultdict

# === GMAIL AUTH ===
SCOPES = ['https://www.googleapis.com/auth/gmail.readonly']

def get_service():
    creds = None
    if os.path.exists('token.json'):
        creds = Credentials.from_authorized_user_file('token.json', SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file('credentials.json', SCOPES)
            creds = flow.run_local_server(port=0)
        with open('token.json', 'w') as token:
            token.write(creds.to_json())
    return build('gmail', 'v1', credentials=creds)

# === HELPERS ===
def clean_text(text):
    return text.replace('\r', ' ').replace('\n', ' ').strip()

def extract_email_date(headers):
    date_str = next((h['value'] for h in headers if h['name'].lower() == 'date'), None)
    try:
        return pd.to_datetime(date_str)
    except Exception:
        return datetime.now()

# === FETCH LINKEDIN EMAILS OVER LAST N DAYS ===
def get_linkedin_emails(days=28):
    service = get_service()
    date_after = (datetime.now() - timedelta(days=days)).strftime('%Y/%m/%d')
    query = f'from:linkedin.com after:{date_after}'

    emails = []
    next_page_token = None

    while True:
        response = service.users().messages().list(
            userId='me',
            q=query,
            pageToken=next_page_token
        ).execute()

        messages = response.get('messages', [])
        for msg in messages:
            msg_data = service.users().messages().get(userId='me', id=msg['id'], format='full').execute()
            headers = msg_data['payload']['headers']
            subject = next((h['value'] for h in headers if h['name'] == 'Subject'), '(No Subject)')
            sender = next((h['value'] for h in headers if h['name'] == 'From'), '(Unknown Sender)')
            email_date = extract_email_date(headers)

            try:
                parts = msg_data['payload'].get('parts', [])
                body_data = ''
                for part in parts:
                    if part['mimeType'] == 'text/plain':
                        data = part['body'].get('data')
                        if data:
                            body_data = base64.urlsafe_b64decode(data).decode('utf-8', errors='ignore')
                            break
                body = clean_text(body_data)
            except:
                body = '(No Body)'

            emails.append({
                'from': sender,
                'subject': subject,
                'body': body,
                'date': email_date
            })

        next_page_token = response.get('nextPageToken')
        if not next_page_token:
            break

    return emails

# === LOAD MODEL ===
model = joblib.load('email_model.pkl')

def predict_emails(emails):
    predictions = []
    for email in emails:
        text = f"{email['subject']} {email['from']} {email['body']}"
        score = model.predict([text])[0]  # regression score

        # Adjust thresholds for regression output (you may need to tweak these)
        if score >= 0.75:
            level = "Very Relevant"
        elif score >= 0.50:
            level = "Relevant"
        elif score >= 0.25:
            level = "Mostly Irrelevant"
        else:
            level = "Irrelevant/Scam"

        predictions.append({
            "date": email['date'].strftime('%Y-%m-%d'),
            "score": round(score, 3),
            "category": level,
            "subject": email['subject']
        })
    return predictions


# === WEEKLY SUMMARY ===
def summarize_weekly(predictions):
    weekly = defaultdict(lambda: {
        "email_count": 0,
        "avg_score": 0.0,
        "Very Relevant": 0,
        "Relevant": 0,
        "Mostly Irrelevant": 0,
        "Irrelevant/Scam": 0
    })

    for pred in predictions:
        week_key = f"{datetime.strptime(pred['date'], '%Y-%m-%d').isocalendar()[0]}-" \
                   f"{datetime.strptime(pred['date'], '%Y-%m-%d').isocalendar()[1]}"
        weekly[week_key]["email_count"] += 1
        weekly[week_key][pred["category"]] += 1
        weekly[week_key]["avg_score"] += pred["score"]

    for week in weekly:
        weekly[week]["avg_score"] /= weekly[week]["email_count"]

    return [{"week": week, **data} for week, data in sorted(weekly.items())]

# === MAIN ===
if __name__ == "__main__":
    emails = get_linkedin_emails(days=28)
    predictions = predict_emails(emails)

    pd.DataFrame(predictions).to_csv("linkedin_email_predictions.csv", index=False)
    pd.DataFrame(summarize_weekly(predictions)).to_csv("linkedin_weekly_summary.csv", index=False)

    print("✅ Predictions saved to linkedin_email_predictions.csv")
    print("✅ Weekly summary saved to linkedin_weekly_summary.csv")
