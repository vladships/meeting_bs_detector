#!/bin/bash
# Setup script for Meeting BS Detector

echo "=========================================="
echo "Meeting BS Detector - Setup"
echo "=========================================="
echo ""

# Check Python version
echo "Checking Python version..."
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "Found Python $python_version"

# Create virtual environment
echo ""
echo "Creating virtual environment..."
python3 -m venv venv

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo ""
echo "Upgrading pip..."
pip install --upgrade pip

# Install requirements
echo ""
echo "Installing dependencies..."
pip install -r requirements.txt

# Download spaCy model
echo ""
echo "Downloading spaCy English model..."
python -m spacy download en_core_web_sm

# Create directories
echo ""
echo "Creating directories..."
mkdir -p uploads outputs outputs/charts web/static

# Check for Hugging Face token
echo ""
echo "=========================================="
echo "Setup Complete!"
echo "=========================================="
echo ""
echo "Optional: For speaker diarization, you need a Hugging Face token:"
echo "1. Create account at https://huggingface.co"
echo "2. Get token from https://huggingface.co/settings/tokens"
echo "3. Accept pyannote terms: https://huggingface.co/pyannote/speaker-diarization-3.1"
echo "4. Set token: export HF_TOKEN='your-token-here'"
echo ""
echo "To start the web interface:"
echo "  source venv/bin/activate"
echo "  python app.py"
echo ""
echo "To analyze from command line:"
echo "  source venv/bin/activate"
echo "  python analyze.py meeting.mp3"
echo ""
