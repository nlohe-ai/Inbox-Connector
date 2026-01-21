"""Configuration management for the Inbox Connector application."""

import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class Config:
    """Application configuration."""

    # Anthropic API
    ANTHROPIC_API_KEY = os.getenv('ANTHROPIC_API_KEY')
    CLASSIFICATION_MODEL = os.getenv('CLASSIFICATION_MODEL', 'claude-3-5-sonnet-20241022')

    # Flask
    SECRET_KEY = os.getenv('FLASK_SECRET_KEY', 'dev-secret-key-change-in-production')

    # Gmail API
    GMAIL_SCOPES = ['https://www.googleapis.com/auth/gmail.readonly']
    GMAIL_CREDENTIALS_FILE = 'credentials.json'
    GMAIL_TOKEN_FILE = 'token.json'

    # Processing settings
    MAX_EMAILS_TO_PROCESS = int(os.getenv('MAX_EMAILS_TO_PROCESS', '50'))

    # Export settings
    EXPORT_DIR = 'exports'

    @staticmethod
    def validate():
        """Validate that required configuration is present."""
        errors = []

        if not Config.ANTHROPIC_API_KEY:
            errors.append("ANTHROPIC_API_KEY not set in .env file")

        if not os.path.exists(Config.GMAIL_CREDENTIALS_FILE):
            errors.append(f"{Config.GMAIL_CREDENTIALS_FILE} not found. Download from Google Cloud Console.")

        return errors


# Ensure export directory exists
os.makedirs(Config.EXPORT_DIR, exist_ok=True)
