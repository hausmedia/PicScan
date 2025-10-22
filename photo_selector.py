#!/usr/bin/env python3
"""
Photo Selector - Intelligently selects photos for montage
Ensures chronological variety, quality, and proper pacing
"""

import json
from datetime import datetime
from typing import List, Dict
from pathlib import Path
import random


class PhotoSelector:
    """Selects optimal photos for montage based on criteria"""

    def __init__(self, analysis_file: str = 'media_analysis.json'):
        with open(analysis_file, 'r') as f:
            self.data = json.load(f)

        self.photos = self.data['photos']
        self.videos = self.data['videos']

    def select_photos(self, target_count: int = 228,
                     song1_duration: float = 185.0,  # 3:05
                     song2_duration: float = 380.0,  # 6:20
                     include_videos: bool = True,
                     video_count: int = 8) -> Dict:
        """
        Select photos for montage with intelligent distribution

        Args:
            target_count: Number of photos to select (~225-230)
            song1_duration: Duration of first song in seconds
            song2_duration: Duration of second song in seconds
            include_videos: Whether to include video clips
            video_count: Number of video clips to include

        Returns:
            Dict with selected photos, videos, and timing info
        """

        print(f"\n=== Photo Selection ===")
        print(f"Total available: {len(self.photos)} photos, {len(self.videos)} videos")
        print(f"Target selection: {target_count} photos, {video_count} videos")

        # Adjust photo count if including videos
        if include_videos and self.videos:
            actual_video_count = min(video_count, len(self.videos))
            target_photo_count = target_count - actual_video_count
        else:
            target_photo_count = target_count
            actual_video_count = 0

        # Group photos by time periods (eras)
        eras = self._group_by_eras(self.photos, num_eras=10)

        # Select photos from each era proportionally
        selected_photos = self._select_from_eras(eras, target_photo_count)

        # Select videos if requested
        selected_videos = []
        if include_videos and self.videos:
            selected_videos = self._select_videos(actual_video_count)

        # Calculate timing for each photo/video
        total_duration = song1_duration + song2_duration  # 565 seconds
        song1_end = song1_duration

        timeline = self._create_timeline(
            selected_photos,
            selected_videos,
            total_duration,
            song1_end
        )

        print(f"\n=== Selection Complete ===")
        print(f"Selected: {len(selected_photos)} photos, {len(selected_videos)} videos")
        print(f"Total duration: {total_duration:.1f}s ({total_duration/60:.2f} minutes)")

        return {
            'photos': selected_photos,
            'videos': selected_videos,
            'timeline': timeline,
            'music': {
                'song1': {'name': 'Here Comes the Sun', 'duration': song1_duration, 'end_time': song1_end},
                'song2': {'name': 'Chalkdust Torture', 'duration': song2_duration, 'start_time': song1_end}
            },
            'stats': {
                'total_items': len(timeline),
                'total_duration': total_duration,
                'avg_duration_per_item': total_duration / len(timeline) if timeline else 0
            }
        }

    def _group_by_eras(self, photos: List[Dict], num_eras: int = 10) -> List[List[Dict]]:
        """Group photos into chronological eras"""

        # Filter photos with valid timestamps
        photos_with_time = [p for p in photos if p['timestamp']]

        if not photos_with_time:
            return [photos]  # Return all as one era if no timestamps

        # Parse timestamps
        for photo in photos_with_time:
            try:
                photo['datetime'] = datetime.strptime(photo['timestamp'], '%Y:%m:%d %H:%M:%S')
            except:
                # Try alternative format
                try:
                    photo['datetime'] = datetime.strptime(photo['timestamp'][:19], '%Y:%m:%d %H:%M:%S')
                except:
                    photo['datetime'] = None

        photos_with_datetime = [p for p in photos_with_time if p.get('datetime')]

        if not photos_with_datetime:
            return [photos]

        # Sort by datetime
        photos_with_datetime.sort(key=lambda x: x['datetime'])

        # Divide into eras
        era_size = len(photos_with_datetime) // num_eras
        eras = []

        for i in range(num_eras):
            start_idx = i * era_size
            end_idx = start_idx + era_size if i < num_eras - 1 else len(photos_with_datetime)
            era = photos_with_datetime[start_idx:end_idx]
            if era:
                eras.append(era)

        print(f"Grouped {len(photos_with_datetime)} photos into {len(eras)} eras")
        for i, era in enumerate(eras):
            if era:
                print(f"  Era {i+1}: {len(era)} photos "
                      f"({era[0]['timestamp'][:10]} to {era[-1]['timestamp'][:10]})")

        return eras

    def _select_from_eras(self, eras: List[List[Dict]], target_count: int) -> List[Dict]:
        """Select photos from each era proportionally"""

        if not eras or not any(eras):
            return []

        selected = []

        # Calculate photos per era
        photos_per_era = target_count // len(eras)
        remainder = target_count % len(eras)

        for i, era in enumerate(eras):
            # Add extra photo to first N eras to account for remainder
            count_for_era = photos_per_era + (1 if i < remainder else 0)

            # Sort era by quality score
            era_sorted = sorted(era, key=lambda x: x.get('quality_score', 0), reverse=True)

            # Take top quality photos from this era
            # Add some randomness to avoid being too robotic
            if len(era_sorted) > count_for_era * 1.5:
                # If we have plenty of photos, take from top 50% by quality
                pool_size = int(len(era_sorted) * 0.5)
                pool = era_sorted[:pool_size]
                selected_from_era = random.sample(pool, min(count_for_era, len(pool)))
            else:
                # Take the best we have
                selected_from_era = era_sorted[:count_for_era]

            selected.extend(selected_from_era)

        # Sort final selection chronologically
        selected.sort(key=lambda x: x.get('datetime', datetime.min))

        return selected

    def _select_videos(self, count: int) -> List[Dict]:
        """Select video clips to intersperse in montage"""

        if count >= len(self.videos):
            return self.videos

        # Select videos evenly spaced through timeline
        videos_sorted = sorted(self.videos, key=lambda x: x['timestamp'])

        indices = [int(i * len(videos_sorted) / count) for i in range(count)]
        selected = [videos_sorted[i] for i in indices]

        return selected

    def _create_timeline(self, photos: List[Dict], videos: List[Dict],
                        total_duration: float, song1_end: float) -> List[Dict]:
        """Create timeline with timing for each photo/video"""

        # Combine and sort chronologically
        all_items = []

        for photo in photos:
            all_items.append({
                'type': 'photo',
                'path': photo['path'],
                'timestamp': photo['timestamp'],
                'datetime': photo.get('datetime'),
                'quality_score': photo.get('quality_score'),
                'width': photo.get('width'),
                'height': photo.get('height')
            })

        for video in videos:
            all_items.append({
                'type': 'video',
                'path': video['path'],
                'timestamp': video['timestamp'],
                'datetime': video.get('datetime')
            })

        # Sort by datetime/timestamp
        all_items.sort(key=lambda x: x.get('datetime') or datetime.min)

        # Assign durations based on position in montage
        timeline = []
        current_time = 0.0

        for i, item in enumerate(all_items):
            # Determine duration based on song section and content type
            if current_time < song1_end:
                # Song 1: "Here Comes the Sun" - slower, more emotional
                if item['type'] == 'photo':
                    duration = 3.0 if item.get('quality_score', 0) > 75 else 2.5
                else:
                    duration = 3.5  # Videos slightly longer in emotional section
            else:
                # Song 2: "Chalkdust Torture" - faster, more energetic
                if item['type'] == 'photo':
                    duration = 2.2
                else:
                    duration = 2.0  # Shorter video clips in energetic section

            timeline.append({
                **item,
                'start_time': current_time,
                'duration': duration,
                'end_time': current_time + duration,
                'sequence_number': i + 1
            })

            current_time += duration

        # Adjust last item to exactly hit total duration
        if timeline:
            last_item = timeline[-1]
            time_diff = total_duration - current_time
            last_item['duration'] += time_diff
            last_item['end_time'] = total_duration

        return timeline

    def save_selection(self, selection: Dict, output_file: str = 'montage_selection.json'):
        """Save selection to JSON file"""

        with open(output_file, 'w') as f:
            json.dump(selection, f, indent=2, default=str)

        print(f"\nSelection saved to {output_file}")

        return output_file


def main():
    """Run photo selection"""
    import argparse

    parser = argparse.ArgumentParser(description='Select photos for montage')
    parser.add_argument('-i', '--input', default='media_analysis.json',
                       help='Input analysis JSON file')
    parser.add_argument('-o', '--output', default='montage_selection.json',
                       help='Output selection JSON file')
    parser.add_argument('-n', '--count', type=int, default=228,
                       help='Number of photos to select')
    parser.add_argument('-v', '--videos', type=int, default=8,
                       help='Number of video clips to include')

    args = parser.parse_args()

    selector = PhotoSelector(args.input)
    selection = selector.select_photos(
        target_count=args.count,
        video_count=args.videos
    )
    selector.save_selection(selection, args.output)


if __name__ == '__main__':
    main()
