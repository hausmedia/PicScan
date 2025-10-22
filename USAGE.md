# PicScan - Detailed Usage Guide

Complete guide for generating Annabel's Bat Mitzvah montage.

## Prerequisites

### 1. Install ffmpeg

**Ubuntu/Debian:**
```bash
sudo apt-get update
sudo apt-get install ffmpeg
```

**macOS:**
```bash
brew install ffmpeg
```

**Verify installation:**
```bash
ffmpeg -version
```

### 2. Install Python Dependencies

```bash
pip install -r requirements.txt
```

## Quick Start

### Complete Pipeline (One Command)

```bash
python3 montage_generator.py \
  --media ./media \
  --song1 here_comes_the_sun.mp3 \
  --song2 chalkdust_torture.mp3 \
  --output annabel_montage.mp4
```

This will:
1. Analyze all photos/videos in `./media`
2. Select optimal 228 photos + 8 video clips
3. Generate 9:25 montage with Ken Burns effects
4. Sync with both songs
5. Export high-quality MP4

## Step-by-Step Workflow

### Step 1: Organize Your Media

Create a directory and upload all photos/videos:

```bash
mkdir -p media
# Upload ~1090 photos and 20 videos to this directory
```

### Step 2: Analyze Media

Analyze all photos to extract EXIF data, timestamps, and quality scores:

```bash
python3 media_analyzer.py media/
```

This creates `media_analysis.json` with:
- Photo timestamps (from EXIF data)
- Resolution and megapixels
- Quality scores
- Chronological organization

**Review the analysis:**
```bash
cat media_analysis.json | python3 -m json.tool | less
```

### Step 3: Select Photos

Intelligently select 225-230 photos with chronological variety:

```bash
python3 photo_selector.py \
  --input media_analysis.json \
  --count 228 \
  --videos 8 \
  --output montage_selection.json
```

**Options:**
- `--count`: Number of photos (default: 228)
- `--videos`: Number of video clips (default: 8)
- Use `--videos 0` to exclude videos entirely

**Review selection:**
```bash
cat montage_selection.json | python3 -m json.tool | less
```

### Step 4: Prepare Music Files

You need two songs:

1. **"Here Comes the Sun"** by The Beatles (3:05)
2. **"Chalkdust Torture"** by Phish - Live at Clifford Ball (full track)
   - The script will automatically start at 0:39 and play for 6:20

Place them in the project directory:
```bash
cp ~/Music/here_comes_the_sun.mp3 ./
cp ~/Music/chalkdust_torture.mp3 ./
```

### Step 5: Generate Montage

Create the final video:

```bash
python3 ffmpeg_generator.py \
  --input montage_selection.json \
  --song1 here_comes_the_sun.mp3 \
  --song2 chalkdust_torture.mp3 \
  --output annabel_montage.mp4 \
  --codec h264 \
  --quality high
```

**Codec Options:**
- `h264` (default): Universal compatibility, smaller files
- `prores`: Professional quality, larger files (for editing)

**Quality Options:**
- `high`: CRF 18, ~8-12 GB final file
- `medium`: CRF 23, ~4-6 GB final file
- `low`: CRF 28, ~2-3 GB final file

## Advanced Options

### Custom Photo Selection

Edit `photo_selector.py` to adjust:
- Chronological distribution (more baby photos, etc.)
- Quality score weighting
- Video clip placement

### Custom Timing

Modify duration per photo:
- Song 1 section: Default 2.5-3.0 seconds (emotional)
- Song 2 section: Default 2.0-2.2 seconds (energetic)

Edit in `photo_selector.py`, method `_create_timeline()`:
```python
duration = 3.0  # Adjust this value
```

### Ken Burns Effects

Customize zoom/pan effects in `ffmpeg_generator.py`:
- Zoom intensity
- Pan speed
- Effect selection probability

## Output Files

After running, you'll have:

1. **`annabel_montage.mp4`** - Final video
2. **`annabel_montage_markers.txt`** - Timestamp markers for Premiere
3. **`media_analysis.json`** - Media metadata
4. **`montage_selection.json`** - Selected photos/videos with timing

## Importing to Premiere Pro

1. Import `annabel_montage.mp4`
2. Import `annabel_montage_markers.txt` as markers
3. Fine-tune transitions, color grading, etc.
4. Re-export

## Troubleshooting

### "ffmpeg: command not found"

Install ffmpeg (see Prerequisites above).

### "No module named 'exifread'"

Install Python dependencies:
```bash
pip install -r requirements.txt
```

### Low quality output

- Use `--quality high` for better quality
- Use `--codec prores` for professional editing quality
- Ensure source photos are high resolution

### Photos in wrong order

- Check EXIF data in `media_analysis.json`
- Some photos may lack EXIF timestamps
- Manually edit timestamps if needed

### Music not syncing

- Verify song files are MP3 format
- Check song durations match config:
  - Song 1: 3:05 (185 seconds)
  - Song 2: 6:20 (380 seconds) starting at 0:39

## Performance Tips

### Speed up generation

- Use `--quality medium` for faster encoding
- Use `--codec h264` (ProRes is slower)
- Reduce `--fps` to 24 for faster rendering

### Reduce memory usage

Process in batches by editing timeline in `montage_selection.json`.

## Configuration Reference

### montage_generator.py

```
usage: montage_generator.py [-h] [--media MEDIA] [--song1 SONG1] [--song2 SONG2]
                            [--photo-count N] [--video-count N] [--no-videos]
                            [-o OUTPUT] [--codec {h264,prores}]
                            [--quality {high,medium,low}] [--resolution RES]
                            [--fps FPS] [--analyze-only] [--skip-analysis]
                            [--skip-selection]
```

### Project Structure

```
PicScan/
├── README.md                  # Overview
├── USAGE.md                   # This file
├── requirements.txt           # Python dependencies
├── montage_generator.py       # Main orchestrator
├── media_analyzer.py          # EXIF/metadata extraction
├── photo_selector.py          # Intelligent selection
├── ffmpeg_generator.py        # Video generation
├── media/                     # Your photos/videos
├── media_analysis.json        # Generated: media metadata
├── montage_selection.json     # Generated: selected media
└── annabel_montage.mp4        # Generated: final video
```

## Tips for Best Results

1. **High-res photos**: Use original, high-resolution images
2. **Chronological variety**: The algorithm samples from all eras
3. **Review selection**: Check `montage_selection.json` before generating
4. **Test first**: Run with `--quality medium` for quick preview
5. **Final export**: Use `--quality high` or `--codec prores` for final version

## Support

For issues or questions:
- Check this guide
- Review `media_analysis.json` and `montage_selection.json`
- Check ffmpeg error messages
- Verify all dependencies are installed

Mazel tov! 🎉
