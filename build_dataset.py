import os.path
import base64
import json
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from bs4 import BeautifulSoup

SCOPES = ['https://www.googleapis.com/auth/gmail.readonly']

def get_service():
    creds = None
    if os.path.exists('token.json'):
        creds = Credentials.from_authorized_user_file('token.json', SCOPES)
    if not creds or not creds.valid:
        raise Exception("Please authorize Gmail access first.")
    return build('gmail', 'v1', credentials=creds)

def extract_email_details(service, max_emails=100):
    messages = service.users().messages().list(
        userId='me',
        labelIds=['INBOX'],
        q='category:primary',
        maxResults=max_emails
    ).execute().get('messages', [])

    emails = []
    for msg in messages:
        msg_data = service.users().messages().get(userId='me', id=msg['id'], format='full').execute()
        headers = msg_data['payload']['headers']
        subject = next((h['value'] for h in headers if h['name'] == 'Subject'), '')
        sender = next((h['value'] for h in headers if h['name'] == 'From'), '')
        
        # Try to extract plain text body
        body = ''
        try:
            parts = msg_data['payload'].get('parts', [])
            for part in parts:
                if part['mimeType'] == 'text/plain':
                    data = part['body']['data']
                    decoded = base64.urlsafe_b64decode(data).decode('utf-8')
                    body += decoded
        except Exception:
            body = msg_data.get('snippet', '')

        email = {
            'subject': subject,
            'from': sender,
            'body': body,
            'label': None  # Label manually later
        }
        emails.append(email)
    
    return emails

def main():
    service = get_service()
    emails = extract_email_details(service, max_emails=100)
    
    with open('emails.json', 'w', encoding='utf-8') as f:
        json.dump(emails, f, indent=2)

    print(f"Saved {len(emails)} emails to emails.json. Ready for labeling!")

if __name__ == '__main__':
    main()
