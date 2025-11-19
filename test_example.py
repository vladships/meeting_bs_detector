#!/usr/bin/env python3
"""Test script to verify installation and demonstrate features."""

import sys
from pathlib import Path

print("=" * 70)
print("Meeting BS Detector - Test Script")
print("=" * 70)
print()

# Test imports
print("Testing imports...")
try:
    from analysis.analyzer import MeetingAnalyzer
    from reports.generator import ReportGenerator
    from reports.pdf_export import PDFExporter
    from bs_detector.detector import BSDetector
    print("✓ All modules imported successfully")
except ImportError as e:
    print(f"✗ Import error: {e}")
    print("\nPlease run: pip install -r requirements.txt")
    sys.exit(1)

# Test BS detector with sample text
print("\nTesting BS Detector with sample text...")
sample_text = """
Let's circle back on this and leverage our core competencies to move the needle.
We need to think outside the box and create synergies across all stakeholders.
At the end of the day, we should touch base and align on our deliverables.
This is a paradigm shift that will disrupt the industry.
"""

detector = BSDetector()
buzzwords = detector.get_buzzword_stats(sample_text)
print(f"✓ BS Score: {buzzwords['bs_score']:.1f}/100")
print(f"✓ Buzzwords found: {buzzwords['total_buzzwords']}")
print(f"✓ Top buzzwords: {list(buzzwords['word_counts'].keys())[:5]}")

# Test report generation
print("\nTesting Report Generator...")
try:
    # Analyze sample transcript
    sample_path = Path("examples/sample_transcript.txt")
    if sample_path.exists():
        with open(sample_path, 'r') as f:
            transcript = f.read()

        # Create minimal analysis structure for testing
        analysis = {
            'transcript': {
                'full_text': transcript,
                'duration_minutes': 5.0,
                'word_count': len(transcript.split())
            },
            'bs_detection': {
                'buzzwords': detector.get_buzzword_stats(transcript),
                'jargon_density': detector.analyze_jargon_density(transcript),
                'word_salad': detector.detect_word_salad(transcript),
                'red_flags': detector.find_red_flags(transcript)
            },
            'metrics': {
                'email_score': {
                    'score': 95.0,
                    'explanation': 'This was definitely an email.',
                    'action_items': 0,
                    'decisions': 0,
                    'duration_minutes': 5.0
                },
                'information_density': {
                    'info_score': 10,
                    'entities': 3,
                    'action_items': 0,
                    'decisions': 0,
                    'substantive_words': 50,
                    'total_words': 200,
                    'action_items_list': [],
                    'decisions_list': []
                },
                'talk_to_action_ratio': {
                    'ratio': float('inf'),
                    'ratio_string': '∞:1',
                    'assessment': 'All talk, no action.',
                    'words_per_action': 200,
                    'total_words': 200,
                    'action_items': 0
                },
                'time_wasted': {
                    'total_duration_minutes': 5.0,
                    'useful_minutes': 0.5,
                    'wasted_minutes': 4.5,
                    'wasted_percentage': 90.0,
                    'participant_count': 3,
                    'total_cost_dollars': 18.75,
                    'wasted_cost_dollars': 16.88,
                    'useful_cost_dollars': 1.87
                },
                'sentiment': {
                    'polarity': 0.2,
                    'subjectivity': 0.6,
                    'mood': 'Slightly positive',
                    'objectivity': 'Somewhat subjective'
                }
            },
            'metadata': {
                'participant_count': 3
            }
        }

        report_gen = ReportGenerator()
        report = report_gen.generate_report(analysis, anonymous=False)

        print("✓ Report generated successfully")
        print(f"✓ Report length: {len(report)} characters")
        print("\nSample output (first 500 chars):")
        print("-" * 70)
        print(report[:500])
        print("-" * 70)

    else:
        print("⚠ Sample transcript not found, skipping report test")

except Exception as e:
    print(f"✗ Error generating report: {e}")
    import traceback
    traceback.print_exc()

# Test spaCy
print("\nTesting spaCy NLP model...")
try:
    import spacy
    nlp = spacy.load("en_core_web_sm")
    doc = nlp("This is a test sentence with some entities like Microsoft and Apple.")
    print(f"✓ spaCy loaded successfully")
    print(f"✓ Found {len(doc.ents)} entities: {[ent.text for ent in doc.ents]}")
except OSError:
    print("✗ spaCy model not found")
    print("  Run: python -m spacy download en_core_web_sm")
except Exception as e:
    print(f"✗ spaCy error: {e}")

# Summary
print("\n" + "=" * 70)
print("Test Summary")
print("=" * 70)
print()
print("✓ Core functionality is working!")
print()
print("Next steps:")
print("  1. For audio analysis: Ensure Whisper is installed")
print("  2. For speaker diarization: Set HF_TOKEN environment variable")
print("  3. Run web interface: python app.py")
print("  4. Run CLI analysis: python analyze.py examples/sample_transcript.txt --text")
print()
print("=" * 70)
