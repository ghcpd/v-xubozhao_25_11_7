#!/bin/bash
# Setup script for dependency upgrade testing environment

set -e

echo "🔧 Setting up dependency upgrade testing environment..."

# Check if Python is available
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3 first."
    exit 1
fi

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "🔌 Activating virtual environment..."
source venv/bin/activate || . venv/bin/activate

# Upgrade pip
echo "⬆️  Upgrading pip..."
pip install --upgrade pip setuptools wheel

# Install dependency analysis tools
echo "📥 Installing dependency analysis tools..."
pip install pip-audit safety pip-check pip-review pipdeptree

# Install current dependencies (for baseline)
echo "📥 Installing current dependencies from requirements.txt..."
pip install -r requirements.txt

echo "✅ Setup complete!"
echo ""
echo "Available tools:"
echo "  - pip-audit: Security vulnerability scanning"
echo "  - safety: Security vulnerability checking"
echo "  - pip-check: Check for outdated packages"
echo "  - pip-review: Interactive dependency updates"
echo "  - pipdeptree: Dependency tree visualization"

