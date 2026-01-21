#!/bin/bash

# Inbox Connector Setup Script

echo "================================================"
echo "  Inbox Connector - AI Email Classifier Setup  "
echo "================================================"
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.8 or higher."
    exit 1
fi

echo "✓ Python 3 found: $(python3 --version)"
echo ""

# Create virtual environment
echo "Creating virtual environment..."
python3 -m venv venv

if [ $? -eq 0 ]; then
    echo "✓ Virtual environment created"
else
    echo "❌ Failed to create virtual environment"
    exit 1
fi

# Activate virtual environment
echo ""
echo "Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo ""
echo "Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

if [ $? -eq 0 ]; then
    echo "✓ Dependencies installed successfully"
else
    echo "❌ Failed to install dependencies"
    exit 1
fi

# Create .env file if it doesn't exist
if [ ! -f .env ]; then
    echo ""
    echo "Creating .env file from template..."
    cp .env.example .env
    echo "✓ .env file created"
    echo ""
    echo "⚠️  IMPORTANT: Edit .env and add your ANTHROPIC_API_KEY"
else
    echo ""
    echo "✓ .env file already exists"
fi

# Check for credentials.json
if [ ! -f credentials.json ]; then
    echo ""
    echo "⚠️  WARNING: credentials.json not found"
    echo "   You need to download this from Google Cloud Console"
    echo "   See README.md for instructions"
fi

echo ""
echo "================================================"
echo "  Setup Complete!"
echo "================================================"
echo ""
echo "Next steps:"
echo "1. Add your ANTHROPIC_API_KEY to .env file"
echo "2. Download credentials.json from Google Cloud Console"
echo "3. Run: python app.py"
echo "4. Open http://localhost:5000 in your browser"
echo ""
