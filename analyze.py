#!/usr/bin/env python3
"""Command-line interface for Meeting BS Detector."""

import argparse
import sys
import os
from pathlib import Path

from analysis.analyzer import MeetingAnalyzer
from reports.generator import ReportGenerator
from reports.pdf_export import PDFExporter


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="Analyze meetings for corporate BS",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Analyze audio file
  python analyze.py meeting.mp3

  # With speaker count and participants
  python analyze.py meeting.mp3 --speakers 5 --participants 8

  # Generate only PDF
  python analyze.py meeting.mp3 --pdf-only -o report.pdf

  # Anonymous mode
  python analyze.py meeting.mp3 --anonymous

  # Text analysis
  python analyze.py --text transcript.txt
        """
    )

    # Input
    parser.add_argument(
        'input',
        nargs='?',
        help='Audio file or text file to analyze'
    )

    # Options
    parser.add_argument(
        '--text',
        action='store_true',
        help='Analyze text file instead of audio'
    )

    parser.add_argument(
        '--speakers',
        type=int,
        help='Expected number of speakers (for audio)'
    )

    parser.add_argument(
        '--participants',
        type=int,
        default=5,
        help='Total participants for cost calculation (default: 5)'
    )

    parser.add_argument(
        '--duration',
        type=float,
        help='Meeting duration in minutes (for text analysis)'
    )

    parser.add_argument(
        '--anonymous',
        action='store_true',
        help='Anonymize speaker names in report'
    )

    parser.add_argument(
        '-o', '--output',
        help='Output file path (default: auto-generated)'
    )

    parser.add_argument(
        '--pdf-only',
        action='store_true',
        help='Generate only PDF report (skip text)'
    )

    parser.add_argument(
        '--no-pdf',
        action='store_true',
        help='Skip PDF generation'
    )

    parser.add_argument(
        '--model',
        default='base',
        choices=['tiny', 'base', 'small', 'medium', 'large'],
        help='Whisper model size (default: base)'
    )

    parser.add_argument(
        '--hf-token',
        help='Hugging Face token for speaker diarization'
    )

    args = parser.parse_args()

    # Validate input
    if not args.input:
        parser.print_help()
        sys.exit(1)

    input_path = Path(args.input)
    if not input_path.exists():
        print(f"Error: File not found: {args.input}")
        sys.exit(1)

    # Get HF token
    hf_token = args.hf_token or os.getenv('HF_TOKEN')

    # Create analyzer
    print("Initializing analyzer...")
    analyzer = MeetingAnalyzer(whisper_model=args.model, hf_token=hf_token)

    try:
        # Analyze
        if args.text:
            print(f"Analyzing text file: {args.input}")
            with open(input_path, 'r', encoding='utf-8') as f:
                text = f.read()

            analysis = analyzer.analyze_text(
                text,
                duration_minutes=args.duration,
                participant_count=args.participants
            )
        else:
            print(f"Analyzing audio file: {args.input}")
            analysis = analyzer.analyze_audio(
                str(input_path),
                num_speakers=args.speakers,
                participant_count=args.participants
            )

        # Generate reports
        report_gen = ReportGenerator()
        pdf_exporter = PDFExporter()

        # Text report
        if not args.pdf_only:
            text_report = report_gen.generate_report(analysis, args.anonymous)
            print("\n" + "=" * 70)
            print(text_report)
            print("=" * 70)

            # Save text report
            if args.output:
                output_path = Path(args.output)
                if output_path.suffix != '.pdf':
                    with open(output_path, 'w', encoding='utf-8') as f:
                        f.write(text_report)
                    print(f"\n✓ Text report saved to: {output_path}")

        # PDF report
        if not args.no_pdf:
            if args.output and Path(args.output).suffix == '.pdf':
                pdf_path = args.output
            else:
                pdf_path = f"outputs/{input_path.stem}_report.pdf"

            Path("outputs").mkdir(exist_ok=True)

            pdf_exporter.export(analysis, pdf_path, args.anonymous)
            print(f"✓ PDF report saved to: {pdf_path}")

        print("\n✨ Analysis complete!")

    except KeyboardInterrupt:
        print("\n\nAnalysis interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
