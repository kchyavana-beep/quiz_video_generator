#!/bin/bash

echo "🎬 Setting up Quiz Video Generator..."

# Create virtual environment
python -m venv amogha
source amogha/bin/activate

# Install dependencies
pip install --upgrade pip
pip install -r requirements.txt

# Install additional dependencies for audio
pip install ffmpeg-python

# Create output directories
mkdir -p output/slides output/audio output/videos sample_data

echo "✅ Setup complete!"
echo ""
echo "To run the application:"
echo "  source amogha/bin/activate"
echo "  streamlit run app/main.py"
