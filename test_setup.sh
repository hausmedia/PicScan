#!/bin/bash
# Test setup script - verifies all dependencies are installed

echo "======================================"
echo "PicScan Setup Test"
echo "======================================"
echo ""

# Check Python
echo "[1/3] Checking Python..."
if command -v python3 &> /dev/null; then
    PYTHON_VERSION=$(python3 --version)
    echo "✓ $PYTHON_VERSION"
else
    echo "✗ Python 3 not found"
    echo "  Install: apt-get install python3"
    exit 1
fi
echo ""

# Check ffmpeg
echo "[2/3] Checking ffmpeg..."
if command -v ffmpeg &> /dev/null; then
    FFMPEG_VERSION=$(ffmpeg -version | head -n1)
    echo "✓ $FFMPEG_VERSION"
else
    echo "✗ ffmpeg not found"
    echo "  Install: apt-get install ffmpeg"
    echo "  Or download from https://ffmpeg.org/download.html"
    exit 1
fi
echo ""

# Check Python packages
echo "[3/3] Checking Python packages..."
MISSING_PACKAGES=()

for package in Pillow exifread requests tqdm dateutil; do
    if python3 -c "import $package" 2>/dev/null; then
        echo "✓ $package"
    else
        echo "✗ $package missing"
        MISSING_PACKAGES+=($package)
    fi
done

if [ ${#MISSING_PACKAGES[@]} -gt 0 ]; then
    echo ""
    echo "Missing packages detected."
    echo "Install with: pip install -r requirements.txt"
    exit 1
fi

echo ""
echo "======================================"
echo "✓ All dependencies installed!"
echo "======================================"
echo ""
echo "Ready to generate montage."
echo "See USAGE.md for instructions."
