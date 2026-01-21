"""Gmail API client for fetching emails."""

import os
import base64
from datetime import datetime, timedelta
from typing import List, Dict, Optional

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

from config import Config


class GmailClient:
    """Client for interacting with Gmail API."""

    def __init__(self):
        """Initialize Gmail client."""
        self.service = None
        self.creds = None

    def authenticate(self) -> bool:
        """
        Authenticate with Gmail API using OAuth2.

        Returns:
            bool: True if authentication successful, False otherwise
        """
        try:
            # Check if token.json exists (previously authenticated)
            if os.path.exists(Config.GMAIL_TOKEN_FILE):
                self.creds = Credentials.from_authorized_user_file(
                    Config.GMAIL_TOKEN_FILE, Config.GMAIL_SCOPES
                )

            # If credentials are invalid or don't exist, authenticate
            if not self.creds or not self.creds.valid:
                if self.creds and self.creds.expired and self.creds.refresh_token:
                    self.creds.refresh(Request())
                else:
                    flow = InstalledAppFlow.from_client_secrets_file(
                        Config.GMAIL_CREDENTIALS_FILE, Config.GMAIL_SCOPES
                    )
                    self.creds = flow.run_local_server(port=0)

                # Save credentials for next run
                with open(Config.GMAIL_TOKEN_FILE, 'w') as token:
                    token.write(self.creds.to_json())

            # Build the Gmail service
            self.service = build('gmail', 'v1', credentials=self.creds)
            return True

        except Exception as e:
            print(f"Authentication error: {e}")
            return False

    def fetch_recent_emails(self, max_results: int = 50, days_back: int = 7) -> List[Dict]:
        """
        Fetch recent emails from Gmail inbox.

        Args:
            max_results: Maximum number of emails to fetch
            days_back: Number of days to look back

        Returns:
            List of email dictionaries with subject, sender, body, date, etc.
        """
        if not self.service:
            raise Exception("Gmail service not initialized. Call authenticate() first.")

        try:
            # Calculate date for query
            date_filter = (datetime.now() - timedelta(days=days_back)).strftime('%Y/%m/%d')
            query = f'after:{date_filter}'

            # Get list of messages
            results = self.service.users().messages().list(
                userId='me',
                q=query,
                maxResults=max_results
            ).execute()

            messages = results.get('messages', [])

            if not messages:
                return []

            # Fetch full message details
            emails = []
            for msg in messages:
                email_data = self._get_message_details(msg['id'])
                if email_data:
                    emails.append(email_data)

            return emails

        except HttpError as error:
            print(f'An error occurred: {error}')
            return []

    def _get_message_details(self, msg_id: str) -> Optional[Dict]:
        """
        Get detailed information about a specific message.

        Args:
            msg_id: Gmail message ID

        Returns:
            Dictionary with email details
        """
        try:
            message = self.service.users().messages().get(
                userId='me',
                id=msg_id,
                format='full'
            ).execute()

            # Extract headers
            headers = message['payload'].get('headers', [])
            subject = self._get_header(headers, 'Subject')
            from_email = self._get_header(headers, 'From')
            to_email = self._get_header(headers, 'To')
            date = self._get_header(headers, 'Date')

            # Extract body
            body = self._get_message_body(message['payload'])

            # Get snippet (preview)
            snippet = message.get('snippet', '')

            return {
                'id': msg_id,
                'subject': subject or '(No Subject)',
                'from': from_email or 'Unknown',
                'to': to_email or '',
                'date': date or '',
                'snippet': snippet,
                'body': body[:5000] if body else snippet,  # Limit body size for API calls
            }

        except HttpError as error:
            print(f'Error fetching message {msg_id}: {error}')
            return None

    @staticmethod
    def _get_header(headers: List[Dict], name: str) -> Optional[str]:
        """Extract header value by name."""
        for header in headers:
            if header['name'].lower() == name.lower():
                return header['value']
        return None

    def _get_message_body(self, payload: Dict) -> str:
        """
        Extract message body from payload.

        Args:
            payload: Message payload from Gmail API

        Returns:
            Decoded message body
        """
        body = ""

        if 'parts' in payload:
            # Multipart message
            for part in payload['parts']:
                if part['mimeType'] == 'text/plain':
                    data = part['body'].get('data', '')
                    if data:
                        body = base64.urlsafe_b64decode(data).decode('utf-8', errors='ignore')
                        break
                elif part['mimeType'] == 'text/html' and not body:
                    # Fallback to HTML if no plain text
                    data = part['body'].get('data', '')
                    if data:
                        body = base64.urlsafe_b64decode(data).decode('utf-8', errors='ignore')
        else:
            # Single part message
            data = payload['body'].get('data', '')
            if data:
                body = base64.urlsafe_b64decode(data).decode('utf-8', errors='ignore')

        return body

    def get_user_email(self) -> Optional[str]:
        """
        Get the authenticated user's email address.

        Returns:
            User's email address or None
        """
        if not self.service:
            return None

        try:
            profile = self.service.users().getProfile(userId='me').execute()
            return profile.get('emailAddress')
        except HttpError as error:
            print(f'Error getting user profile: {error}')
            return None
