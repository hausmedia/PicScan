#!/usr/bin/env python3
"""
Media Analyzer - Extracts metadata from photos and videos
Analyzes EXIF data, timestamps, resolution, and quality metrics
"""

import os
import json
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional
import exifread
from PIL import Image
from tqdm import tqdm


class MediaAnalyzer:
    """Analyzes photos and videos for montage selection"""

    PHOTO_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.heic', '.heif', '.tiff', '.tif'}
    VIDEO_EXTENSIONS = {'.mp4', '.mov', '.avi', '.m4v', '.mkv', '.mts'}

    def __init__(self, media_dir: str):
        self.media_dir = Path(media_dir)
        self.photos = []
        self.videos = []

    def analyze_all(self) -> Dict:
        """Analyze all media files in directory"""
        print(f"Scanning media directory: {self.media_dir}")

        all_files = list(self.media_dir.rglob('*'))
        media_files = [f for f in all_files if f.suffix.lower() in
                      self.PHOTO_EXTENSIONS | self.VIDEO_EXTENSIONS]

        print(f"Found {len(media_files)} media files")

        for file_path in tqdm(media_files, desc="Analyzing media"):
            if file_path.suffix.lower() in self.PHOTO_EXTENSIONS:
                photo_data = self._analyze_photo(file_path)
                if photo_data:
                    self.photos.append(photo_data)
            elif file_path.suffix.lower() in self.VIDEO_EXTENSIONS:
                video_data = self._analyze_video(file_path)
                if video_data:
                    self.videos.append(video_data)

        # Sort by timestamp
        self.photos.sort(key=lambda x: x['timestamp'] or '9999')
        self.videos.sort(key=lambda x: x['timestamp'] or '9999')

        return {
            'photos': self.photos,
            'videos': self.videos,
            'stats': {
                'total_photos': len(self.photos),
                'total_videos': len(self.videos),
                'date_range': self._get_date_range()
            }
        }

    def _analyze_photo(self, file_path: Path) -> Optional[Dict]:
        """Extract metadata from a single photo"""
        try:
            # Get file stats
            stat = file_path.stat()

            # Try to get EXIF data
            exif_data = {}
            timestamp = None

            try:
                with open(file_path, 'rb') as f:
                    tags = exifread.process_file(f, details=False)

                    # Extract timestamp
                    for tag_name in ['EXIF DateTimeOriginal', 'EXIF DateTimeDigitized',
                                    'Image DateTime']:
                        if tag_name in tags:
                            try:
                                timestamp = str(tags[tag_name])
                                break
                            except:
                                pass

                    # Extract other useful data
                    if 'Image Make' in tags:
                        exif_data['camera_make'] = str(tags['Image Make'])
                    if 'Image Model' in tags:
                        exif_data['camera_model'] = str(tags['Image Model'])
                    if 'EXIF ISOSpeedRatings' in tags:
                        exif_data['iso'] = str(tags['EXIF ISOSpeedRatings'])
            except:
                pass

            # Get image dimensions
            width, height = None, None
            try:
                with Image.open(file_path) as img:
                    width, height = img.size
            except:
                pass

            # If no EXIF timestamp, use file modification time
            if not timestamp:
                timestamp = datetime.fromtimestamp(stat.st_mtime).strftime('%Y:%m:%d %H:%M:%S')

            # Calculate quality score (0-100)
            quality_score = self._calculate_photo_quality(
                file_size=stat.st_size,
                width=width,
                height=height
            )

            return {
                'path': str(file_path),
                'filename': file_path.name,
                'type': 'photo',
                'timestamp': timestamp,
                'width': width,
                'height': height,
                'megapixels': (width * height / 1_000_000) if width and height else None,
                'file_size_mb': stat.st_size / (1024 * 1024),
                'quality_score': quality_score,
                'exif': exif_data
            }
        except Exception as e:
            print(f"Error analyzing {file_path}: {e}")
            return None

    def _analyze_video(self, file_path: Path) -> Optional[Dict]:
        """Extract metadata from a single video"""
        try:
            stat = file_path.stat()

            # Use file modification time as timestamp
            timestamp = datetime.fromtimestamp(stat.st_mtime).strftime('%Y:%m:%d %H:%M:%S')

            return {
                'path': str(file_path),
                'filename': file_path.name,
                'type': 'video',
                'timestamp': timestamp,
                'file_size_mb': stat.st_size / (1024 * 1024)
            }
        except Exception as e:
            print(f"Error analyzing {file_path}: {e}")
            return None

    def _calculate_photo_quality(self, file_size: int, width: Optional[int],
                                 height: Optional[int]) -> float:
        """Calculate quality score based on resolution and file size"""
        score = 50.0  # Base score

        # Resolution score (0-30 points)
        if width and height:
            megapixels = (width * height) / 1_000_000
            if megapixels >= 12:
                score += 30
            elif megapixels >= 8:
                score += 25
            elif megapixels >= 5:
                score += 20
            elif megapixels >= 3:
                score += 15
            else:
                score += 10

        # File size score (0-20 points)
        file_size_mb = file_size / (1024 * 1024)
        if file_size_mb >= 5:
            score += 20
        elif file_size_mb >= 3:
            score += 15
        elif file_size_mb >= 1:
            score += 10
        else:
            score += 5

        return min(score, 100.0)

    def _get_date_range(self) -> Dict:
        """Get earliest and latest timestamps"""
        all_timestamps = [p['timestamp'] for p in self.photos if p['timestamp']]

        if not all_timestamps:
            return {'earliest': None, 'latest': None}

        return {
            'earliest': min(all_timestamps),
            'latest': max(all_timestamps)
        }

    def save_analysis(self, output_file: str = 'media_analysis.json'):
        """Save analysis to JSON file"""
        data = {
            'photos': self.photos,
            'videos': self.videos,
            'stats': {
                'total_photos': len(self.photos),
                'total_videos': len(self.videos),
                'date_range': self._get_date_range()
            }
        }

        with open(output_file, 'w') as f:
            json.dump(data, f, indent=2)

        print(f"\nAnalysis saved to {output_file}")
        print(f"Total photos: {len(self.photos)}")
        print(f"Total videos: {len(self.videos)}")
        print(f"Date range: {data['stats']['date_range']['earliest']} to {data['stats']['date_range']['latest']}")

        return data


def main():
    """Run media analysis"""
    import argparse

    parser = argparse.ArgumentParser(description='Analyze media files for montage')
    parser.add_argument('media_dir', help='Directory containing photos and videos')
    parser.add_argument('-o', '--output', default='media_analysis.json',
                       help='Output JSON file (default: media_analysis.json)')

    args = parser.parse_args()

    analyzer = MediaAnalyzer(args.media_dir)
    analyzer.analyze_all()
    analyzer.save_analysis(args.output)


if __name__ == '__main__':
    main()
