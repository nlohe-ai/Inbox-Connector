"""Flask web application for the Inbox Connector."""

import os
import json
import csv
from datetime import datetime
from flask import Flask, render_template, request, jsonify, send_file
from flask_cors import CORS

from config import Config
from gmail_client import GmailClient
from classifier import EmailClassifier


app = Flask(__name__)
app.config['SECRET_KEY'] = Config.SECRET_KEY
CORS(app)

# Global state
gmail_client = None
classifier = None


@app.route('/')
def index():
    """Render the main page."""
    # Check configuration
    config_errors = Config.validate()

    return render_template('index.html', config_errors=config_errors)


@app.route('/api/authenticate', methods=['POST'])
def authenticate():
    """Authenticate with Gmail API."""
    global gmail_client

    try:
        gmail_client = GmailClient()
        success = gmail_client.authenticate()

        if success:
            user_email = gmail_client.get_user_email()
            return jsonify({
                'success': True,
                'email': user_email,
                'message': 'Successfully authenticated with Gmail'
            })
        else:
            return jsonify({
                'success': False,
                'message': 'Failed to authenticate with Gmail'
            }), 400

    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Authentication error: {str(e)}'
        }), 500


@app.route('/api/fetch-emails', methods=['POST'])
def fetch_emails():
    """Fetch emails from Gmail."""
    global gmail_client

    if not gmail_client:
        return jsonify({
            'success': False,
            'message': 'Not authenticated. Please authenticate first.'
        }), 401

    try:
        data = request.json
        max_emails = min(int(data.get('max_emails', 50)), Config.MAX_EMAILS_TO_PROCESS)
        days_back = int(data.get('days_back', 7))

        emails = gmail_client.fetch_recent_emails(max_results=max_emails, days_back=days_back)

        return jsonify({
            'success': True,
            'count': len(emails),
            'emails': emails,
            'message': f'Fetched {len(emails)} emails'
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error fetching emails: {str(e)}'
        }), 500


@app.route('/api/classify', methods=['POST'])
def classify_emails():
    """Classify emails using Claude API."""
    global classifier

    try:
        data = request.json
        emails = data.get('emails', [])

        if not emails:
            return jsonify({
                'success': False,
                'message': 'No emails provided for classification'
            }), 400

        # Initialize classifier
        if not classifier:
            classifier = EmailClassifier()

        # Classify emails
        classified_emails = classifier.classify_batch(emails)

        # Generate summary
        summary = classifier.get_classification_summary(classified_emails)

        return jsonify({
            'success': True,
            'classified_emails': classified_emails,
            'summary': summary,
            'message': f'Classified {len(classified_emails)} emails'
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Classification error: {str(e)}'
        }), 500


@app.route('/api/export/json', methods=['POST'])
def export_json():
    """Export classified emails as JSON."""
    try:
        data = request.json
        classified_emails = data.get('classified_emails', [])

        if not classified_emails:
            return jsonify({
                'success': False,
                'message': 'No classified emails to export'
            }), 400

        # Generate filename
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f'email_classification_{timestamp}.json'
        filepath = os.path.join(Config.EXPORT_DIR, filename)

        # Write JSON file
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(classified_emails, f, indent=2, ensure_ascii=False)

        return send_file(
            filepath,
            as_attachment=True,
            download_name=filename,
            mimetype='application/json'
        )

    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Export error: {str(e)}'
        }), 500


@app.route('/api/export/csv', methods=['POST'])
def export_csv():
    """Export classified emails as CSV."""
    try:
        data = request.json
        classified_emails = data.get('classified_emails', [])

        if not classified_emails:
            return jsonify({
                'success': False,
                'message': 'No classified emails to export'
            }), 400

        # Generate filename
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f'email_classification_{timestamp}.csv'
        filepath = os.path.join(Config.EXPORT_DIR, filename)

        # Write CSV file
        with open(filepath, 'w', newline='', encoding='utf-8') as f:
            fieldnames = ['subject', 'from', 'date', 'category', 'reasoning', 'confidence']
            writer = csv.DictWriter(f, fieldnames=fieldnames)

            writer.writeheader()
            for email in classified_emails:
                writer.writerow({
                    'subject': email.get('subject', ''),
                    'from': email.get('from', ''),
                    'date': email.get('date', ''),
                    'category': email.get('category', ''),
                    'reasoning': email.get('reasoning', ''),
                    'confidence': email.get('confidence', '')
                })

        return send_file(
            filepath,
            as_attachment=True,
            download_name=filename,
            mimetype='text/csv'
        )

    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Export error: {str(e)}'
        }), 500


@app.route('/api/status', methods=['GET'])
def status():
    """Get application status."""
    config_errors = Config.validate()

    return jsonify({
        'authenticated': gmail_client is not None,
        'classifier_ready': classifier is not None,
        'config_valid': len(config_errors) == 0,
        'config_errors': config_errors
    })


if __name__ == '__main__':
    print("Starting Inbox Connector...")
    print(f"Visit http://localhost:5000 in your browser")
    app.run(debug=True, host='0.0.0.0', port=5000)
