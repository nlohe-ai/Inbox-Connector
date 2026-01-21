"""Email classifier using Claude API."""

from typing import Dict, List
from anthropic import Anthropic
from config import Config


class EmailClassifier:
    """Classifies emails using Claude API."""

    CATEGORIES = {
        'Professional': 'Emails related to job hunting or work at Corda or Adams Street',
        'Personal': 'Personal communications with friends, family, or personal matters',
        'Commercial': 'Marketing emails, promotional content, or receipts from commercial transactions'
    }

    def __init__(self):
        """Initialize the classifier with Claude API."""
        if not Config.ANTHROPIC_API_KEY:
            raise ValueError("ANTHROPIC_API_KEY not configured")

        self.client = Anthropic(api_key=Config.ANTHROPIC_API_KEY)
        self.model = Config.CLASSIFICATION_MODEL

    def classify_email(self, email: Dict) -> Dict:
        """
        Classify a single email into Professional, Personal, or Commercial.

        Args:
            email: Dictionary containing email data (subject, from, body, etc.)

        Returns:
            Dictionary with original email data plus classification and reasoning
        """
        # Prepare email content for classification
        email_content = self._format_email_for_classification(email)

        # Create prompt for Claude
        prompt = self._create_classification_prompt(email_content)

        try:
            # Call Claude API
            message = self.client.messages.create(
                model=self.model,
                max_tokens=500,
                temperature=0,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )

            # Parse response
            response_text = message.content[0].text
            category, reasoning = self._parse_classification_response(response_text)

            return {
                **email,
                'category': category,
                'reasoning': reasoning,
                'confidence': 'high' if category else 'low'
            }

        except Exception as e:
            print(f"Error classifying email {email.get('id', 'unknown')}: {e}")
            return {
                **email,
                'category': 'Error',
                'reasoning': f'Classification failed: {str(e)}',
                'confidence': 'low'
            }

    def classify_batch(self, emails: List[Dict], progress_callback=None) -> List[Dict]:
        """
        Classify multiple emails.

        Args:
            emails: List of email dictionaries
            progress_callback: Optional callback function to report progress

        Returns:
            List of classified emails
        """
        classified_emails = []
        total = len(emails)

        for idx, email in enumerate(emails, 1):
            classified = self.classify_email(email)
            classified_emails.append(classified)

            if progress_callback:
                progress_callback(idx, total)

        return classified_emails

    def _format_email_for_classification(self, email: Dict) -> str:
        """Format email data for classification."""
        return f"""
Subject: {email.get('subject', 'N/A')}
From: {email.get('from', 'N/A')}
Date: {email.get('date', 'N/A')}

Body Preview:
{email.get('body', email.get('snippet', 'N/A'))[:2000]}
        """.strip()

    def _create_classification_prompt(self, email_content: str) -> str:
        """Create the classification prompt for Claude."""
        categories_desc = "\n".join([
            f"- **{cat}**: {desc}"
            for cat, desc in self.CATEGORIES.items()
        ])

        return f"""You are an email classification assistant. Your task is to classify the following email into exactly ONE of these categories:

{categories_desc}

Important context:
- Corda and Adams Street are the user's employers/work-related organizations
- Job hunting emails should be classified as Professional
- Receipts and marketing emails from commercial entities should be classified as Commercial
- Personal communications should be classified as Personal

Email to classify:
{email_content}

Respond in the following format:
Category: [Professional|Personal|Commercial]
Reasoning: [Brief explanation of why this email belongs to this category]

Your response:"""

    def _parse_classification_response(self, response: str) -> tuple:
        """
        Parse Claude's response to extract category and reasoning.

        Returns:
            Tuple of (category, reasoning)
        """
        try:
            lines = response.strip().split('\n')
            category = None
            reasoning = None

            for line in lines:
                if line.startswith('Category:'):
                    category = line.replace('Category:', '').strip()
                elif line.startswith('Reasoning:'):
                    reasoning = line.replace('Reasoning:', '').strip()

            # Validate category
            if category not in self.CATEGORIES:
                # Try to find a valid category in the response
                for valid_cat in self.CATEGORIES:
                    if valid_cat.lower() in response.lower():
                        category = valid_cat
                        break

            if not category:
                category = 'Unknown'
                reasoning = f'Could not determine category. Response: {response}'

            if not reasoning:
                reasoning = 'No reasoning provided'

            return category, reasoning

        except Exception as e:
            return 'Error', f'Failed to parse response: {str(e)}'

    def get_classification_summary(self, classified_emails: List[Dict]) -> Dict:
        """
        Generate a summary of classifications.

        Args:
            classified_emails: List of classified email dictionaries

        Returns:
            Summary statistics
        """
        summary = {
            'total': len(classified_emails),
            'by_category': {cat: 0 for cat in self.CATEGORIES},
            'errors': 0
        }

        for email in classified_emails:
            category = email.get('category', 'Unknown')
            if category in summary['by_category']:
                summary['by_category'][category] += 1
            elif category == 'Error':
                summary['errors'] += 1
            else:
                summary['by_category']['Unknown'] = summary['by_category'].get('Unknown', 0) + 1

        return summary
