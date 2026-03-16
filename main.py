import base64
import os.path
from email.header import decode_header
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
import joblib

# If modifying these scopes, delete the file token.json.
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

def clean_text(text):
    return text.replace('\r', ' ').replace('\n', ' ').strip()

def get_latest_emails(n=10):
    service = get_service()
    #results = service.users().messages().list(userId='me', labelIds=['INBOX'], maxResults=n).execute()
    results = service.users().messages().list(userId='me', q='category:primary', maxResults=n).execute()
    messages = results.get('messages', [])

    emails = []
    for msg in messages:
        msg_data = service.users().messages().get(userId='me', id=msg['id'], format='full').execute()
        headers = msg_data['payload']['headers']
        subject = next((h['value'] for h in headers if h['name'] == 'Subject'), '(No Subject)')
        sender = next((h['value'] for h in headers if h['name'] == 'From'), '(Unknown Sender)')

        # Decode email body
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
            'body': body
        })

    return emails

def predict_emails():
    model = joblib.load('email_model.pkl')
    emails = get_latest_emails(10)

    print("\n--- Predictions for Latest Emails ---\n")
    for i, email in enumerate(emails, 1):
        combined_text = f"{email['subject']} {email['from']} {email['body']}"
        score = model.predict([combined_text])[0]
        # level = (
        #     "Likely not a scam" if score < 0.25 else
        #     "Might not be a scam" if score < 0.5 else
        #     "Possibly a scam" if score < 0.75 else
        #     "Likely a scam"
        # )
        level = (
            "Likely a scam and irrelevant" if score < 0.25 else
            "Possibly a scam and mostly irrelevant" if score < 0.5 else
            "Safe and relevant" if score < 0.75 else
            "Safe and very relevant"
        )
        print(f"--- Email {i} ---")
        print(f"From   : {email['from']}")
        print(f"Subject: {email['subject']}")
        print(f"Prediction: {level} ({score:.2f})")
        print()

if __name__ == "__main__":
    predict_emails()
