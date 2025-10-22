# PicScan - Bat Mitzvah Montage Generator

Automated video montage creator using ffmpeg for Annabel's Bat Mitzvah celebration.

## Features

- Intelligent photo selection from 1000+ images
- Chronological sampling across all eras of life
- EXIF data analysis for timestamps and quality
- Ken Burns effect (zooms/pans) for dynamic movement
- Cross-dissolve transitions
- Dual-song synchronization
- High-quality ProRes/H.264 export
- Timestamp markers for easy editing in Premiere Pro

## Requirements

### System Dependencies

**ffmpeg** (required) - Install with:
```bash
# Ubuntu/Debian
sudo apt-get install ffmpeg

# macOS
brew install ffmpeg

# Or download static build from https://ffmpeg.org/download.html
```

### Python Dependencies

```bash
pip install -r requirements.txt
```

## Usage

### Quick Start

```bash
python3 montage_generator.py
```

The script will:
1. Download media from Dropbox
2. Analyze all photos/videos (EXIF, quality, faces)
3. Select optimal 225-230 photos
4. Generate 9:25 montage with music sync
5. Export final video

### Configuration

Edit the script to customize:
- Photo selection criteria
- Transition timing
- Ken Burns intensity
- Music timing
- Export quality

## Music Timing

- **0:00 - 3:05**: "Here Comes the Sun" by The Beatles (sweet, nostalgic)
- **3:05 - 9:25**: "Chalkdust Torture" by Phish (energetic, playful, starts at 0:39)

## Output

- **Format**: ProRes 422 or H.264 (high bitrate)
- **Resolution**: 1920x1080
- **Duration**: 9 minutes 25 seconds
- **Photos**: ~225-230 images @ 2.5s average
- **Transitions**: Cross-dissolve + Ken Burns effects