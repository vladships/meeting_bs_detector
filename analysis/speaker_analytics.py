"""Speaker analytics - who talks vs who contributes."""

from typing import Dict, List
from collections import defaultdict


class SpeakerAnalytics:
    """Analyze individual speaker contributions and patterns."""

    def __init__(self, bs_detector):
        """Initialize speaker analytics.

        Args:
            bs_detector: BSDetector instance
        """
        self.bs_detector = bs_detector

    def analyze_speakers(self, labeled_segments: List[Dict],
                        full_text: str) -> Dict:
        """Analyze speaker contributions and patterns.

        Args:
            labeled_segments: Transcript segments with speaker labels
            full_text: Full transcript text

        Returns:
            Speaker analytics
        """
        # Get basic speaker stats
        speaker_stats = self._calculate_basic_stats(labeled_segments)

        # Calculate contribution quality
        speaker_stats = self._calculate_contribution_quality(
            speaker_stats, labeled_segments
        )

        # Detect interruptions
        interruptions = self._detect_interruptions(labeled_segments)

        # Find talk hogs and quiet folks
        talk_distribution = self._analyze_talk_distribution(speaker_stats)

        # Detect word salad by speaker
        word_salad_by_speaker = self._detect_speaker_word_salad(labeled_segments)

        return {
            'speaker_stats': speaker_stats,
            'interruptions': interruptions,
            'talk_distribution': talk_distribution,
            'word_salad': word_salad_by_speaker
        }

    def _calculate_basic_stats(self, segments: List[Dict]) -> Dict:
        """Calculate basic speaking statistics.

        Args:
            segments: Labeled segments

        Returns:
            Basic stats per speaker
        """
        stats = defaultdict(lambda: {
            'total_time': 0,
            'total_words': 0,
            'segment_count': 0,
            'texts': []
        })

        for segment in segments:
            speaker = segment.get('speaker', 'UNKNOWN')
            duration = segment['end'] - segment['start']
            text = segment['text']
            words = text.split()

            stats[speaker]['total_time'] += duration
            stats[speaker]['total_words'] += len(words)
            stats[speaker]['segment_count'] += 1
            stats[speaker]['texts'].append(text)

        # Calculate percentages
        total_time = sum(s['total_time'] for s in stats.values())
        total_words = sum(s['total_words'] for s in stats.values())

        for speaker, data in stats.items():
            data['time_percentage'] = (data['total_time'] / total_time * 100) if total_time > 0 else 0
            data['word_percentage'] = (data['total_words'] / total_words * 100) if total_words > 0 else 0
            data['words_per_minute'] = (data['total_words'] / (data['total_time'] / 60)) if data['total_time'] > 0 else 0

        return dict(stats)

    def _calculate_contribution_quality(self, speaker_stats: Dict,
                                        segments: List[Dict]) -> Dict:
        """Calculate quality of each speaker's contributions.

        Args:
            speaker_stats: Basic speaker statistics
            segments: Labeled segments

        Returns:
            Updated speaker stats with quality metrics
        """
        for speaker, stats in speaker_stats.items():
            # Combine all text from this speaker
            speaker_text = ' '.join(stats['texts'])

            # Analyze their text
            buzzwords = self.bs_detector.get_buzzword_stats(speaker_text)
            jargon = self.bs_detector.analyze_jargon_density(speaker_text)

            # Calculate contribution score (inverse of BS score)
            # Higher score = better contribution
            bs_score = buzzwords['bs_score']
            contribution_score = max(0, 100 - bs_score)

            stats['buzzword_count'] = buzzwords['total_buzzwords']
            stats['bs_score'] = bs_score
            stats['contribution_score'] = contribution_score
            stats['jargon_density'] = jargon['density_percentage']

            # Calculate buzzwords per minute
            speaking_minutes = stats['total_time'] / 60
            stats['buzzwords_per_minute'] = buzzwords['total_buzzwords'] / max(speaking_minutes, 0.1)

        return speaker_stats

    def _detect_interruptions(self, segments: List[Dict]) -> Dict:
        """Detect when speakers interrupt each other.

        Args:
            segments: Labeled segments

        Returns:
            Interruption statistics
        """
        interruptions = []
        interruption_count = defaultdict(int)
        interrupted_count = defaultdict(int)

        for i in range(len(segments) - 1):
            current = segments[i]
            next_seg = segments[i + 1]

            current_speaker = current.get('speaker', 'UNKNOWN')
            next_speaker = next_seg.get('speaker', 'UNKNOWN')

            # Different speakers
            if current_speaker != next_speaker:
                gap = next_seg['start'] - current['end']

                # Interruption if gap is very small or negative
                if gap < 0.5:
                    interruptions.append({
                        'time': current['end'],
                        'interrupted': current_speaker,
                        'interrupter': next_speaker,
                        'gap': gap
                    })

                    interruption_count[next_speaker] += 1
                    interrupted_count[current_speaker] += 1

        return {
            'total': len(interruptions),
            'interruptions': interruptions,
            'by_interrupter': dict(interruption_count),
            'by_interrupted': dict(interrupted_count)
        }

    def _analyze_talk_distribution(self, speaker_stats: Dict) -> Dict:
        """Analyze how talk time is distributed.

        Args:
            speaker_stats: Speaker statistics

        Returns:
            Talk distribution analysis
        """
        speakers = list(speaker_stats.items())

        # Sort by talk time
        by_time = sorted(speakers,
                        key=lambda x: x[1]['time_percentage'],
                        reverse=True)

        # Sort by contribution quality
        by_contribution = sorted(speakers,
                                key=lambda x: x[1].get('contribution_score', 0),
                                reverse=True)

        # Find talk hogs (high talk time, low contribution)
        talk_hogs = []
        for speaker, stats in speakers:
            if (stats['time_percentage'] > 30 and
                stats.get('contribution_score', 100) < 50):
                talk_hogs.append(speaker)

        # Find top contributors (high contribution, reasonable talk time)
        top_contributors = []
        for speaker, stats in speakers:
            if stats.get('contribution_score', 0) > 70:
                top_contributors.append(speaker)

        return {
            'by_talk_time': [(s[0], s[1]['time_percentage']) for s in by_time],
            'by_contribution': [(s[0], s[1].get('contribution_score', 0)) for s in by_contribution],
            'talk_hogs': talk_hogs,
            'top_contributors': top_contributors
        }

    def _detect_speaker_word_salad(self, segments: List[Dict]) -> Dict:
        """Detect word salad by speaker.

        Args:
            segments: Labeled segments

        Returns:
            Word salad detection per speaker
        """
        speaker_texts = defaultdict(str)

        for segment in segments:
            speaker = segment.get('speaker', 'UNKNOWN')
            speaker_texts[speaker] += ' ' + segment['text']

        word_salad_results = {}

        for speaker, text in speaker_texts.items():
            word_salad = self.bs_detector.detect_word_salad(text)
            word_salad_results[speaker] = word_salad

        return word_salad_results

    def get_speaker_report_data(self, speaker_stats: Dict,
                               speaker_names: Dict[str, str] = None) -> List[Dict]:
        """Get formatted data for speaker report.

        Args:
            speaker_stats: Speaker statistics
            speaker_names: Optional name mapping

        Returns:
            List of speaker report entries
        """
        report_data = []

        for speaker_id, stats in speaker_stats.items():
            name = speaker_names.get(speaker_id, speaker_id) if speaker_names else speaker_id

            report_data.append({
                'name': name,
                'talk_percentage': stats['time_percentage'],
                'contribution_score': stats.get('contribution_score', 0),
                'buzzword_count': stats.get('buzzword_count', 0),
                'buzzwords_per_minute': stats.get('buzzwords_per_minute', 0),
                'jargon_density': stats.get('jargon_density', 0),
                'bs_score': stats.get('bs_score', 0)
            })

        return sorted(report_data,
                     key=lambda x: x['talk_percentage'],
                     reverse=True)
