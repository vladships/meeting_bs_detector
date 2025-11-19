"""Main BS detection engine."""

import json
import re
from pathlib import Path
from typing import Dict, List, Tuple
from collections import Counter, defaultdict


class BSDetector:
    """Detects corporate BS, buzzwords, and jargon in text."""

    def __init__(self, buzzwords_path: str = None):
        """Initialize the BS detector with buzzword library.

        Args:
            buzzwords_path: Path to buzzwords JSON file. If None, uses default.
        """
        if buzzwords_path is None:
            buzzwords_path = Path(__file__).parent / "buzzwords.json"

        with open(buzzwords_path, 'r') as f:
            self.buzzwords = json.load(f)

        # Flatten buzzwords for easy matching
        self.all_buzzwords = self._flatten_buzzwords()

        # Severity weights
        self.severity_weights = {
            'high': 3.0,
            'medium': 2.0,
            'low': 1.0
        }

    def _flatten_buzzwords(self) -> Dict[str, Tuple[str, str]]:
        """Flatten buzzword library into searchable format.

        Returns:
            Dict mapping buzzword to (category, severity)
        """
        flattened = {}

        for category, content in self.buzzwords.items():
            if category in ['filler_phrases', 'red_flags']:
                # These don't have severity levels
                for phrase in content:
                    flattened[phrase.lower()] = (category, 'high')
            else:
                # Categories with severity levels
                for severity, phrases in content.items():
                    for phrase in phrases:
                        flattened[phrase.lower()] = (category, severity)

        return flattened

    def detect_buzzwords(self, text: str) -> List[Dict]:
        """Detect all buzzwords in text.

        Args:
            text: Text to analyze

        Returns:
            List of detected buzzwords with metadata
        """
        text_lower = text.lower()
        detected = []

        # Sort by length (descending) to match longer phrases first
        sorted_buzzwords = sorted(self.all_buzzwords.items(),
                                 key=lambda x: len(x[0]),
                                 reverse=True)

        for buzzword, (category, severity) in sorted_buzzwords:
            # Use word boundaries for accurate matching
            pattern = r'\b' + re.escape(buzzword) + r'\b'
            matches = list(re.finditer(pattern, text_lower))

            for match in matches:
                detected.append({
                    'word': buzzword,
                    'category': category,
                    'severity': severity,
                    'position': match.start(),
                    'context': self._get_context(text, match.start(), match.end())
                })

        return detected

    def _get_context(self, text: str, start: int, end: int, window: int = 50) -> str:
        """Get context around a buzzword.

        Args:
            text: Full text
            start: Start position of buzzword
            end: End position of buzzword
            window: Characters to include before/after

        Returns:
            Context string
        """
        context_start = max(0, start - window)
        context_end = min(len(text), end + window)

        return text[context_start:context_end].strip()

    def calculate_bs_score(self, text: str) -> float:
        """Calculate overall BS score for text.

        Args:
            text: Text to analyze

        Returns:
            BS score (0-100, higher is worse)
        """
        detected = self.detect_buzzwords(text)

        if not text.strip():
            return 0.0

        # Calculate weighted BS score
        word_count = len(text.split())
        if word_count == 0:
            return 0.0

        total_severity = sum(
            self.severity_weights.get(item['severity'], 1.0)
            for item in detected
        )

        # Normalize to 0-100 scale
        # More than 1 high-severity buzzword per 20 words = high BS
        raw_score = (total_severity / word_count) * 2000

        return min(100.0, raw_score)

    def get_buzzword_stats(self, text: str) -> Dict:
        """Get comprehensive buzzword statistics.

        Args:
            text: Text to analyze

        Returns:
            Dictionary of statistics
        """
        detected = self.detect_buzzwords(text)

        # Count by word
        word_counts = Counter(item['word'] for item in detected)

        # Count by category
        category_counts = Counter(item['category'] for item in detected)

        # Count by severity
        severity_counts = Counter(item['severity'] for item in detected)

        return {
            'total_buzzwords': len(detected),
            'unique_buzzwords': len(word_counts),
            'word_counts': dict(word_counts.most_common(20)),
            'category_counts': dict(category_counts),
            'severity_counts': dict(severity_counts),
            'bs_score': self.calculate_bs_score(text),
            'all_detections': detected
        }

    def analyze_jargon_density(self, text: str) -> Dict:
        """Calculate jargon density metrics.

        Args:
            text: Text to analyze

        Returns:
            Jargon density metrics
        """
        words = text.split()
        word_count = len(words)
        detected = self.detect_buzzwords(text)

        if word_count == 0:
            return {
                'jargon_words': 0,
                'total_words': 0,
                'density_percentage': 0.0,
                'jargon_per_minute': 0.0
            }

        # Estimate speaking rate (150 words per minute average)
        estimated_minutes = word_count / 150

        return {
            'jargon_words': len(detected),
            'total_words': word_count,
            'density_percentage': (len(detected) / word_count) * 100,
            'jargon_per_minute': len(detected) / max(estimated_minutes, 0.1)
        }

    def detect_word_salad(self, text: str, threshold: float = 0.3) -> Dict:
        """Detect word salad (high buzzword density without substance).

        Args:
            text: Text to analyze
            threshold: Jargon density threshold for word salad

        Returns:
            Word salad detection results
        """
        jargon = self.analyze_jargon_density(text)
        bs_score = self.calculate_bs_score(text)

        # Word salad indicators:
        # 1. High jargon density
        # 2. High BS score
        # 3. Lots of filler phrases

        detected = self.detect_buzzwords(text)
        filler_count = sum(1 for item in detected
                          if item['category'] == 'filler_phrases')

        is_word_salad = (
            jargon['density_percentage'] > threshold * 100 or
            bs_score > 60 or
            filler_count > len(text.split()) * 0.1
        )

        return {
            'is_word_salad': is_word_salad,
            'confidence': min(100, bs_score + jargon['density_percentage']),
            'jargon_density': jargon['density_percentage'],
            'bs_score': bs_score,
            'filler_phrase_count': filler_count
        }

    def find_red_flags(self, text: str) -> List[Dict]:
        """Find red flag phrases that indicate problematic communication.

        Args:
            text: Text to analyze

        Returns:
            List of red flags found
        """
        red_flags = []
        text_lower = text.lower()

        for phrase in self.buzzwords.get('red_flags', []):
            pattern = r'\b' + re.escape(phrase.lower()) + r'\b'
            matches = list(re.finditer(pattern, text_lower))

            for match in matches:
                red_flags.append({
                    'phrase': phrase,
                    'position': match.start(),
                    'context': self._get_context(text, match.start(), match.end()),
                    'warning': self._get_red_flag_warning(phrase)
                })

        return red_flags

    def _get_red_flag_warning(self, phrase: str) -> str:
        """Get warning message for red flag phrase.

        Args:
            phrase: Red flag phrase

        Returns:
            Warning message
        """
        warnings = {
            "we've always done it this way": "Resistance to change detected",
            "that's not how we do things here": "Innovation blocker detected",
            "it's on my radar": "Likely means 'I'll forget about this'",
            "let's take this offline": "Avoiding the real discussion",
            "let's put a pin in that": "This will never be discussed again",
            "we're in the weeds": "Someone is uncomfortable with details",
            "drinking from the firehose": "Poor onboarding or communication",
            "boiling the ocean": "Unrealistic scope detected"
        }

        return warnings.get(phrase.lower(), "Problematic phrase detected")
