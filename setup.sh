#!/bin/bash

echo "================================================"
echo "Hospital Readmission Prediction System Setup"
echo "================================================"
echo ""

# Check Python version
echo "Checking Python version..."
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "Python version: $python_version"
echo ""

# Install dependencies
echo "Installing dependencies..."
pip install -r requirements.txt --break-system-packages || pip install -r requirements.txt
echo ""

# Create necessary directories
echo "Creating directories..."
mkdir -p models
mkdir -p data/streams
echo "✓ Directories created"
echo ""

# Train initial model
echo "Training initial ML model..."
python3 readmission_predictor.py
echo ""

echo "================================================"
echo "Setup Complete!"
echo "================================================"
echo ""
echo "Next steps:"
echo "1. Start the continuous pipeline:"
echo "   python3 data_pipeline.py"
echo ""
echo "2. Open the dashboard:"
echo "   Open dashboard.html in your browser"
echo "   OR run: python3 -m http.server 8000"
echo "   Then visit: http://localhost:8000/dashboard.html"
echo ""
echo "For more information, see README.md"
echo ""
