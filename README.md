# Inbox Connector - AI Email Classifier

An intelligent email classification system that uses Claude AI to automatically categorize your Gmail emails into Professional, Personal, and Commercial categories.

## Features

- **AI-Powered Classification**: Uses Claude API (Anthropic) for intelligent email categorization
- **Gmail Integration**: Securely connects to your Gmail account via OAuth2
- **Web Interface**: User-friendly Flask web application
- **Export Options**: Download classified emails as CSV or JSON
- **Customizable Categories**:
  - **Professional**: Job hunting and work-related emails (Corda, Adams Street)
  - **Personal**: Personal communications
  - **Commercial**: Marketing emails and receipts

## Prerequisites

- Python 3.8 or higher
- A Google Cloud Project with Gmail API enabled
- An Anthropic API key

## Setup Instructions

### 1. Clone the Repository

```bash
git clone <repository-url>
cd Inbox-Connector
```

### 2. Create Virtual Environment

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Set Up Gmail API

#### Step 4.1: Create a Google Cloud Project

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select an existing one
3. Enable the Gmail API:
   - Navigate to "APIs & Services" > "Library"
   - Search for "Gmail API"
   - Click "Enable"

#### Step 4.2: Create OAuth Credentials

1. Go to "APIs & Services" > "Credentials"
2. Click "Create Credentials" > "OAuth client ID"
3. Configure the OAuth consent screen if prompted:
   - User Type: External
   - Add your email as a test user
   - Scopes: Select Gmail read-only scope
4. For Application type, choose "Desktop app"
5. Download the credentials JSON file
6. Rename it to `credentials.json` and place it in the project root directory

### 5. Set Up Anthropic API

1. Get your API key from [Anthropic Console](https://console.anthropic.com/)
2. Copy `.env.example` to `.env`:
   ```bash
   cp .env.example .env
   ```
3. Edit `.env` and add your Anthropic API key:
   ```
   ANTHROPIC_API_KEY=your_actual_api_key_here
   ```

### 6. Run the Application

```bash
python app.py
```

The application will start on `http://localhost:5000`

## Usage

1. **Open your browser** and navigate to `http://localhost:5000`

2. **Authenticate with Gmail**:
   - Click "Authenticate with Gmail"
   - Sign in with your Google account
   - Grant the necessary permissions
   - The app will create a `token.json` file for future sessions

3. **Fetch Emails**:
   - Set the number of emails to fetch (max 100)
   - Set how many days back to search
   - Click "Fetch Emails"

4. **Classify Emails**:
   - Click "Classify with AI"
   - Wait for Claude to analyze and categorize each email
   - View the summary statistics

5. **Export Results**:
   - Click "Export as CSV" or "Export as JSON"
   - Files will be saved to the `exports/` directory

## Project Structure

```
Inbox-Connector/
├── app.py                 # Flask web application
├── gmail_client.py        # Gmail API integration
├── classifier.py          # Claude AI classifier
├── config.py              # Configuration management
├── requirements.txt       # Python dependencies
├── .env                   # Environment variables (create from .env.example)
├── .env.example          # Environment variables template
├── credentials.json       # Gmail OAuth credentials (download from Google)
├── token.json            # Gmail OAuth token (auto-generated)
├── templates/
│   └── index.html        # Web interface
├── static/               # Static files (CSS, JS)
└── exports/              # Exported classification results
```

## Configuration

Edit `.env` to customize:

- `ANTHROPIC_API_KEY`: Your Claude API key
- `MAX_EMAILS_TO_PROCESS`: Maximum emails to process (default: 50)
- `CLASSIFICATION_MODEL`: Claude model to use (default: claude-3-5-sonnet-20241022)

## Classification Categories

The AI classifies emails into three categories:

### Professional
- Job hunting emails (applications, interviews, offers)
- Work-related communications from Corda or Adams Street
- Professional networking

### Personal
- Personal communications with friends and family
- Personal appointments and events
- Non-work related personal matters

### Commercial
- Marketing emails and newsletters
- Promotional content
- Receipts and transaction confirmations
- Commercial services

## Security Notes

- **Never commit** `credentials.json`, `token.json`, or `.env` to version control
- The `.gitignore` file is configured to exclude these files
- Keep your API keys secure and never share them
- The application only requests read-only access to your Gmail

## Troubleshooting

### "ANTHROPIC_API_KEY not set"
- Make sure you created `.env` from `.env.example`
- Verify your API key is correct

### "credentials.json not found"
- Download OAuth credentials from Google Cloud Console
- Place the file in the project root directory

### Authentication fails
- Delete `token.json` and try authenticating again
- Ensure your Google account is added as a test user in OAuth consent screen

### Classification errors
- Check your Anthropic API key is valid
- Ensure you have API credits available
- Check your internet connection

## API Costs

This application uses the Claude API which has associated costs:
- Check [Anthropic Pricing](https://www.anthropic.com/pricing) for current rates
- Monitor your usage in the Anthropic Console
- Each email classification makes one API call
- Consider starting with a small number of emails to test

## License

MIT License

## Support

For issues or questions:
- Check the troubleshooting section above
- Review the [Gmail API documentation](https://developers.google.com/gmail/api)
- Review the [Anthropic API documentation](https://docs.anthropic.com/)
