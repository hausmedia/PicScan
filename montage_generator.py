#!/usr/bin/env python3
"""
Bat Mitzvah Montage Generator - Main orchestrator
Runs complete pipeline: analyze, select, generate
"""

import sys
import argparse
from pathlib import Path

from media_analyzer import MediaAnalyzer
from photo_selector import PhotoSelector
from ffmpeg_generator import FFmpegGenerator


def main():
    """Main entry point for montage generation"""

    parser = argparse.ArgumentParser(
        description="Generate Annabel's Bat Mitzvah Montage",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Run complete pipeline
  python3 montage_generator.py --media ./photos --song1 here_comes_the_sun.mp3 --song2 chalkdust.mp3

  # Just analyze media
  python3 montage_generator.py --media ./photos --analyze-only

  # Generate from existing analysis
  python3 montage_generator.py --song1 song1.mp3 --song2 song2.mp3 --skip-analysis

Music Requirements:
  - Song 1: "Here Comes the Sun" by The Beatles (3:05 duration)
  - Song 2: "Chalkdust Torture" by Phish (starts at 0:39, plays for 6:20)

Output:
  - High-quality video montage (1920x1080, 9:25 duration)
  - ~225-230 photos with Ken Burns effects
  - Cross-dissolve transitions
  - Timestamp markers for Premiere Pro
        """
    )

    # Input options
    parser.add_argument('--media', type=str, default='./media',
                       help='Directory containing photos and videos (default: ./media)')
    parser.add_argument('--song1', type=str,
                       help='Path to "Here Comes the Sun" MP3')
    parser.add_argument('--song2', type=str,
                       help='Path to "Chalkdust Torture" MP3')

    # Selection options
    parser.add_argument('--photo-count', type=int, default=228,
                       help='Number of photos to select (default: 228)')
    parser.add_argument('--video-count', type=int, default=8,
                       help='Number of video clips to include (default: 8)')
    parser.add_argument('--no-videos', action='store_true',
                       help='Exclude video clips from montage')

    # Output options
    parser.add_argument('-o', '--output', type=str, default='annabel_bat_mitzvah_montage.mp4',
                       help='Output video filename (default: annabel_bat_mitzvah_montage.mp4)')
    parser.add_argument('--codec', choices=['h264', 'prores'], default='h264',
                       help='Video codec (default: h264)')
    parser.add_argument('--quality', choices=['high', 'medium', 'low'], default='high',
                       help='Video quality (default: high)')
    parser.add_argument('--resolution', type=str, default='1920x1080',
                       help='Video resolution (default: 1920x1080)')
    parser.add_argument('--fps', type=int, default=30,
                       help='Frames per second (default: 30)')

    # Pipeline control
    parser.add_argument('--analyze-only', action='store_true',
                       help='Only analyze media, don\'t generate montage')
    parser.add_argument('--skip-analysis', action='store_true',
                       help='Skip analysis, use existing media_analysis.json')
    parser.add_argument('--skip-selection', action='store_true',
                       help='Skip selection, use existing montage_selection.json')

    args = parser.parse_args()

    print("=" * 70)
    print("ANNABEL'S BAT MITZVAH MONTAGE GENERATOR")
    print("=" * 70)

    # Step 1: Analyze media
    analysis_file = 'media_analysis.json'

    if not args.skip_analysis:
        print("\n" + "=" * 70)
        print("STEP 1: ANALYZING MEDIA")
        print("=" * 70)

        if not Path(args.media).exists():
            print(f"Error: Media directory not found: {args.media}")
            print("Please specify the directory containing photos and videos.")
            sys.exit(1)

        analyzer = MediaAnalyzer(args.media)
        analyzer.analyze_all()
        analyzer.save_analysis(analysis_file)

        if args.analyze_only:
            print("\n✓ Analysis complete. Review media_analysis.json")
            return

    elif not Path(analysis_file).exists():
        print(f"Error: {analysis_file} not found. Run without --skip-analysis first.")
        sys.exit(1)

    # Step 2: Select photos
    selection_file = 'montage_selection.json'

    if not args.skip_selection:
        print("\n" + "=" * 70)
        print("STEP 2: SELECTING PHOTOS")
        print("=" * 70)

        selector = PhotoSelector(analysis_file)
        selection = selector.select_photos(
            target_count=args.photo_count,
            video_count=0 if args.no_videos else args.video_count,
            include_videos=not args.no_videos
        )
        selector.save_selection(selection, selection_file)

    elif not Path(selection_file).exists():
        print(f"Error: {selection_file} not found. Run without --skip-selection first.")
        sys.exit(1)

    # Step 3: Generate montage
    print("\n" + "=" * 70)
    print("STEP 3: GENERATING MONTAGE")
    print("=" * 70)

    if not args.song1 or not args.song2:
        print("\n⚠ WARNING: Music files not specified!")
        print("The montage will be created without audio.")
        print("To add music, provide --song1 and --song2 arguments.")
        response = input("\nContinue without music? [y/N]: ")
        if response.lower() != 'y':
            print("Cancelled. Please provide music files and try again.")
            sys.exit(0)

    generator = FFmpegGenerator(selection_file)
    output_path = generator.generate_montage(
        output_file=args.output,
        song1_path=args.song1,
        song2_path=args.song2,
        resolution=args.resolution,
        fps=args.fps,
        codec=args.codec,
        quality=args.quality
    )

    # Done!
    print("\n" + "=" * 70)
    print("✓ MONTAGE COMPLETE!")
    print("=" * 70)
    print(f"\nOutput file: {output_path}")
    print(f"Markers file: {args.output.replace('.mp4', '_markers.txt')}")
    print("\nNext steps:")
    print("1. Review the montage")
    print("2. Import into Premiere Pro if needed")
    print("3. Use markers file for fine-tuning")
    print("\nMazel tov on Annabel's Bat Mitzvah! 🎉")


if __name__ == '__main__':
    main()
