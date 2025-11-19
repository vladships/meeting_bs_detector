"""Main meeting analyzer that coordinates all analysis."""

from typing import Dict, List, Optional
from pathlib import Path

from bs_detector.detector import BSDetector
from bs_detector.metrics import calculate_bs_metrics
from transcription.transcriber import WhisperTranscriber
from transcription.diarization import SpeakerDiarizer
from .speaker_analytics import SpeakerAnalytics


class MeetingAnalyzer:
    """Analyze meetings for BS, buzzwords, and productivity metrics."""

    def __init__(self,
                 whisper_model: str = "base",
                 hf_token: Optional[str] = None):
        """Initialize meeting analyzer.

        Args:
            whisper_model: Whisper model size
            hf_token: Hugging Face token for speaker diarization
        """
        self.transcriber = WhisperTranscriber(whisper_model)
        self.diarizer = SpeakerDiarizer(hf_token)
        self.bs_detector = BSDetector()
        self.speaker_analytics = SpeakerAnalytics(self.bs_detector)

    def analyze_audio(self,
                     audio_path: str,
                     num_speakers: Optional[int] = None,
                     participant_count: int = 5,
                     speaker_names: Optional[Dict[str, str]] = None) -> Dict:
        """Analyze audio file for meeting BS.

        Args:
            audio_path: Path to audio file
            num_speakers: Expected number of speakers
            participant_count: Total participants (for cost calculation)
            speaker_names: Optional speaker ID to name mapping

        Returns:
            Complete analysis results
        """
        print("=" * 60)
        print("🎤 MEETING BS DETECTOR - ANALYSIS STARTING")
        print("=" * 60)

        # Step 1: Transcribe
        print("\n[1/5] Transcribing audio...")
        transcript_result = self.transcriber.transcribe(audio_path)
        full_text = transcript_result['text']
        segments = transcript_result['segments']
        duration_minutes = transcript_result['duration'] / 60

        print(f"✓ Transcribed {duration_minutes:.1f} minutes of audio")
        print(f"✓ {len(full_text.split())} words detected")

        # Step 2: Speaker diarization
        print("\n[2/5] Identifying speakers...")
        diarization_result = self.diarizer.diarize(audio_path, num_speakers)

        if 'error' not in diarization_result:
            labeled_segments = self.diarizer.assign_speakers_to_transcript(
                segments, diarization_result['segments']
            )
            print(f"✓ Identified {diarization_result['num_speakers']} speakers")
        else:
            labeled_segments = segments
            for seg in labeled_segments:
                seg['speaker'] = 'SPEAKER_1'
            print("⚠ Speaker diarization unavailable, using single speaker")

        # Step 3: BS Detection
        print("\n[3/5] Detecting corporate BS...")
        buzzword_stats = self.bs_detector.get_buzzword_stats(full_text)
        jargon_density = self.bs_detector.analyze_jargon_density(full_text)
        word_salad = self.bs_detector.detect_word_salad(full_text)
        red_flags = self.bs_detector.find_red_flags(full_text)

        print(f"✓ Found {buzzword_stats['total_buzzwords']} buzzwords")
        print(f"✓ BS Score: {buzzword_stats['bs_score']:.1f}/100")
        print(f"✓ Jargon Density: {jargon_density['density_percentage']:.1f}%")

        # Step 4: Calculate metrics
        print("\n[4/5] Calculating BS metrics...")
        bs_metrics = calculate_bs_metrics(full_text, duration_minutes,
                                         participant_count)

        print(f"✓ Email Score: {bs_metrics['email_score']['score']}/100")
        print(f"✓ Action Items: {bs_metrics['information_density']['action_items']}")
        print(f"✓ Time Wasted: ${bs_metrics['time_wasted']['wasted_cost_dollars']:.2f}")

        # Step 5: Speaker analytics
        print("\n[5/5] Analyzing speaker contributions...")
        speaker_analysis = self.speaker_analytics.analyze_speakers(
            labeled_segments, full_text
        )

        print(f"✓ Analyzed {len(speaker_analysis['speaker_stats'])} speakers")

        print("\n" + "=" * 60)
        print("✅ ANALYSIS COMPLETE!")
        print("=" * 60)

        return {
            'transcript': {
                'full_text': full_text,
                'segments': labeled_segments,
                'duration_minutes': duration_minutes,
                'word_count': len(full_text.split())
            },
            'speakers': {
                'diarization': diarization_result,
                'analytics': speaker_analysis,
                'names': speaker_names or {}
            },
            'bs_detection': {
                'buzzwords': buzzword_stats,
                'jargon_density': jargon_density,
                'word_salad': word_salad,
                'red_flags': red_flags
            },
            'metrics': bs_metrics,
            'metadata': {
                'audio_path': audio_path,
                'participant_count': participant_count
            }
        }

    def analyze_text(self,
                    text: str,
                    duration_minutes: float = None,
                    participant_count: int = 5) -> Dict:
        """Analyze text transcript (no audio).

        Args:
            text: Meeting transcript text
            duration_minutes: Optional duration estimate
            participant_count: Number of participants

        Returns:
            Analysis results (without speaker diarization)
        """
        # Estimate duration if not provided
        if duration_minutes is None:
            word_count = len(text.split())
            duration_minutes = word_count / 150  # 150 words per minute average

        print("Analyzing text transcript...")

        # BS Detection
        buzzword_stats = self.bs_detector.get_buzzword_stats(text)
        jargon_density = self.bs_detector.analyze_jargon_density(text)
        word_salad = self.bs_detector.detect_word_salad(text)
        red_flags = self.bs_detector.find_red_flags(text)

        # Metrics
        bs_metrics = calculate_bs_metrics(text, duration_minutes, participant_count)

        return {
            'transcript': {
                'full_text': text,
                'duration_minutes': duration_minutes,
                'word_count': len(text.split())
            },
            'bs_detection': {
                'buzzwords': buzzword_stats,
                'jargon_density': jargon_density,
                'word_salad': word_salad,
                'red_flags': red_flags
            },
            'metrics': bs_metrics,
            'metadata': {
                'participant_count': participant_count
            }
        }
