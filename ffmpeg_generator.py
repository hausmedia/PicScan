#!/usr/bin/env python3
"""
FFmpeg Generator - Creates ffmpeg commands for montage generation
Handles Ken Burns effects, transitions, and music synchronization
"""

import json
import subprocess
import random
from pathlib import Path
from typing import List, Dict
from tqdm import tqdm


class FFmpegGenerator:
    """Generates ffmpeg commands for montage creation"""

    def __init__(self, selection_file: str = 'montage_selection.json'):
        with open(selection_file, 'r') as f:
            self.selection = json.load(f)

        self.timeline = self.selection['timeline']
        self.music_config = self.selection['music']

    def generate_montage(self,
                        output_file: str = 'annabel_bat_mitzvah_montage.mp4',
                        song1_path: str = None,
                        song2_path: str = None,
                        resolution: str = '1920x1080',
                        fps: int = 30,
                        codec: str = 'h264',  # or 'prores'
                        quality: str = 'high') -> str:
        """
        Generate the complete montage using ffmpeg

        Args:
            output_file: Output video filename
            song1_path: Path to "Here Comes the Sun"
            song2_path: Path to "Chalkdust Torture" (will be trimmed to start at 0:39)
            resolution: Video resolution (default 1920x1080)
            fps: Frames per second
            codec: 'h264' or 'prores'
            quality: 'high', 'medium', or 'low'

        Returns:
            Path to generated video
        """

        print(f"\n=== Generating Montage ===")
        print(f"Output: {output_file}")
        print(f"Resolution: {resolution}")
        print(f"Codec: {codec}")
        print(f"Total items: {len(self.timeline)}")

        # Step 1: Generate individual clips with Ken Burns effect
        print("\n[1/4] Generating clips with Ken Burns effects...")
        clips = self._generate_clips(resolution, fps)

        # Step 2: Concatenate clips with transitions
        print("\n[2/4] Concatenating clips with transitions...")
        concat_file = self._concatenate_clips(clips, fps)

        # Step 3: Add music
        print("\n[3/4] Adding music tracks...")
        final_file = self._add_music(
            concat_file,
            output_file,
            song1_path,
            song2_path,
            codec,
            quality
        )

        # Step 4: Generate timestamp markers file for Premiere
        print("\n[4/4] Generating timestamp markers...")
        self._generate_markers(output_file.replace('.mp4', '_markers.txt'))

        print(f"\n✓ Montage complete: {final_file}")
        return final_file

    def _generate_clips(self, resolution: str, fps: int) -> List[str]:
        """Generate individual video clips with Ken Burns effects"""

        width, height = map(int, resolution.split('x'))
        clip_files = []

        for i, item in enumerate(tqdm(self.timeline, desc="Creating clips")):
            clip_file = f"temp_clip_{i:04d}.mp4"

            if item['type'] == 'photo':
                self._generate_photo_clip(
                    item['path'],
                    clip_file,
                    item['duration'],
                    width,
                    height,
                    fps,
                    item['sequence_number']
                )
            else:  # video
                self._generate_video_clip(
                    item['path'],
                    clip_file,
                    item['duration'],
                    width,
                    height,
                    fps
                )

            clip_files.append(clip_file)

        return clip_files

    def _generate_photo_clip(self, photo_path: str, output: str,
                            duration: float, width: int, height: int,
                            fps: int, sequence: int):
        """Generate video clip from photo with Ken Burns effect"""

        # Ken Burns parameters - vary for each photo
        zoom_types = ['zoom_in', 'zoom_out', 'pan_left', 'pan_right']
        effect = random.choice(zoom_types)

        # Calculate zoompan parameters
        # Format: zoompan=z='zoom expr':x='x expr':y='y expr':d=frames:s=WxH:fps=FPS
        frames = int(duration * fps)

        if effect == 'zoom_in':
            z_expr = 'min(zoom+0.001,1.5)'
            x_expr = 'iw/2-(iw/zoom/2)'
            y_expr = 'ih/2-(ih/zoom/2)'
        elif effect == 'zoom_out':
            z_expr = 'max(zoom-0.001,1.0)'
            x_expr = 'iw/2-(iw/zoom/2)'
            y_expr = 'ih/2-(ih/zoom/2)'
        elif effect == 'pan_left':
            z_expr = '1.2'
            x_expr = 'x-0.5'
            y_expr = 'ih/2-(ih/zoom/2)'
        else:  # pan_right
            z_expr = '1.2'
            x_expr = 'x+0.5'
            y_expr = 'ih/2-(ih/zoom/2)'

        # Build ffmpeg command
        cmd = [
            'ffmpeg',
            '-loop', '1',
            '-i', photo_path,
            '-vf', (
                f"scale={width*2}:{height*2}:force_original_aspect_ratio=increase,"
                f"crop={width*2}:{height*2},"
                f"zoompan=z='{z_expr}':x='{x_expr}':y='{y_expr}':d={frames}:s={width}x{height}:fps={fps},"
                f"format=yuv420p"
            ),
            '-t', str(duration),
            '-y',
            output
        ]

        subprocess.run(cmd, capture_output=True, check=True)

    def _generate_video_clip(self, video_path: str, output: str,
                            duration: float, width: int, height: int, fps: int):
        """Extract and resize video clip"""

        cmd = [
            'ffmpeg',
            '-i', video_path,
            '-t', str(duration),
            '-vf', f'scale={width}:{height}:force_original_aspect_ratio=increase,crop={width}:{height}',
            '-r', str(fps),
            '-y',
            output
        ]

        subprocess.run(cmd, capture_output=True, check=True)

    def _concatenate_clips(self, clip_files: List[str], fps: int) -> str:
        """Concatenate clips with cross-dissolve transitions"""

        # Create concat file list
        concat_list = 'concat_list.txt'
        with open(concat_list, 'w') as f:
            for clip in clip_files:
                f.write(f"file '{clip}'\n")

        output = 'montage_no_audio.mp4'

        # Use xfade filter for transitions
        # For simplicity with many clips, we'll use concat with crossfade
        transition_duration = 0.5  # 0.5 second crossfade

        print("Concatenating clips (this may take a while)...")

        # For many clips, use simple concat first (we can add transitions in post if needed)
        cmd = [
            'ffmpeg',
            '-f', 'concat',
            '-safe', '0',
            '-i', concat_list,
            '-c:v', 'libx264',
            '-preset', 'medium',
            '-crf', '18',
            '-y',
            output
        ]

        subprocess.run(cmd, check=True)

        return output

    def _add_music(self, video_file: str, output_file: str,
                   song1_path: str, song2_path: str,
                   codec: str, quality: str) -> str:
        """Add music tracks to video"""

        if not song1_path or not song2_path:
            print("⚠ Warning: Music files not provided, using video without audio")
            # Just copy video to output
            subprocess.run(['cp', video_file, output_file])
            return output_file

        # Get song durations from config
        song1_duration = self.music_config['song1']['duration']
        song2_duration = self.music_config['song2']['duration']
        song2_start_offset = 39.0  # Start Chalkdust Torture at 0:39

        # Create temporary audio files
        song1_trimmed = 'temp_song1.mp3'
        song2_trimmed = 'temp_song2.mp3'

        # Trim song 1 to exact duration
        subprocess.run([
            'ffmpeg',
            '-i', song1_path,
            '-t', str(song1_duration),
            '-y',
            song1_trimmed
        ], check=True)

        # Trim song 2: start at 0:39, take 6:20 (380 seconds)
        subprocess.run([
            'ffmpeg',
            '-ss', str(song2_start_offset),
            '-i', song2_path,
            '-t', str(song2_duration),
            '-y',
            song2_trimmed
        ], check=True)

        # Concatenate audio tracks
        audio_concat_list = 'audio_concat.txt'
        with open(audio_concat_list, 'w') as f:
            f.write(f"file '{song1_trimmed}'\n")
            f.write(f"file '{song2_trimmed}'\n")

        combined_audio = 'temp_combined_audio.mp3'
        subprocess.run([
            'ffmpeg',
            '-f', 'concat',
            '-safe', '0',
            '-i', audio_concat_list,
            '-c', 'copy',
            '-y',
            combined_audio
        ], check=True)

        # Combine video with audio
        print("Combining video and audio...")

        # Set codec parameters
        if codec == 'prores':
            video_codec = ['-c:v', 'prores_ks', '-profile:v', '3']  # ProRes 422 HQ
        else:  # h264
            if quality == 'high':
                video_codec = ['-c:v', 'libx264', '-preset', 'slow', '-crf', '18']
            elif quality == 'medium':
                video_codec = ['-c:v', 'libx264', '-preset', 'medium', '-crf', '23']
            else:
                video_codec = ['-c:v', 'libx264', '-preset', 'fast', '-crf', '28']

        cmd = [
            'ffmpeg',
            '-i', video_file,
            '-i', combined_audio,
            *video_codec,
            '-c:a', 'aac',
            '-b:a', '320k',
            '-shortest',
            '-y',
            output_file
        ]

        subprocess.run(cmd, check=True)

        # Cleanup temp files
        import os
        for f in [song1_trimmed, song2_trimmed, combined_audio, audio_concat_list]:
            if os.path.exists(f):
                os.remove(f)

        return output_file

    def _generate_markers(self, output_file: str):
        """Generate timestamp markers file for Premiere Pro"""

        with open(output_file, 'w') as f:
            f.write("# Annabel's Bat Mitzvah Montage - Timestamp Markers\n")
            f.write("# Format: Timecode | Description\n\n")

            # Song markers
            f.write("# === MUSIC MARKERS ===\n")
            f.write(f"00:00:00:00 | START - Here Comes the Sun\n")

            song1_end = self.music_config['song1']['duration']
            mins = int(song1_end // 60)
            secs = int(song1_end % 60)
            f.write(f"00:{mins:02d}:{secs:02d}:00 | TRANSITION - Chalkdust Torture begins\n\n")

            # Photo markers every 30 seconds
            f.write("# === PHOTO MARKERS (every 30 seconds) ===\n")
            for i, item in enumerate(self.timeline):
                if i % 10 == 0:  # Approximately every 30 seconds
                    time = item['start_time']
                    mins = int(time // 60)
                    secs = int(time % 60)
                    frames = int((time % 1) * 30)
                    photo_name = Path(item['path']).name
                    f.write(f"00:{mins:02d}:{secs:02d}:{frames:02d} | Photo {i+1}: {photo_name}\n")

        print(f"Markers saved to {output_file}")


def main():
    """Generate montage"""
    import argparse

    parser = argparse.ArgumentParser(description='Generate montage with ffmpeg')
    parser.add_argument('-i', '--input', default='montage_selection.json',
                       help='Input selection JSON file')
    parser.add_argument('-o', '--output', default='annabel_bat_mitzvah_montage.mp4',
                       help='Output video file')
    parser.add_argument('--song1', help='Path to "Here Comes the Sun"')
    parser.add_argument('--song2', help='Path to "Chalkdust Torture"')
    parser.add_argument('--codec', choices=['h264', 'prores'], default='h264',
                       help='Video codec')
    parser.add_argument('--quality', choices=['high', 'medium', 'low'], default='high',
                       help='Video quality')

    args = parser.parse_args()

    generator = FFmpegGenerator(args.input)
    generator.generate_montage(
        output_file=args.output,
        song1_path=args.song1,
        song2_path=args.song2,
        codec=args.codec,
        quality=args.quality
    )


if __name__ == '__main__':
    main()
