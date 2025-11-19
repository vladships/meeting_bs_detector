"""Whisper-based transcription engine."""

import whisper
import torch
from pathlib import Path
from typing import Dict, List, Optional
import warnings

warnings.filterwarnings("ignore", category=FutureWarning)


class WhisperTranscriber:
    """Transcribe audio using OpenAI Whisper."""

    def __init__(self, model_size: str = "base"):
        """Initialize Whisper transcriber.

        Args:
            model_size: Whisper model size (tiny, base, small, medium, large)
                       Recommended: 'base' for speed, 'small' for accuracy
        """
        self.model_size = model_size
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        print(f"Loading Whisper {model_size} model on {self.device}...")
        self.model = whisper.load_model(model_size, device=self.device)
        print("Model loaded successfully!")

    def transcribe(self, audio_path: str, language: str = "en") -> Dict:
        """Transcribe audio file.

        Args:
            audio_path: Path to audio file
            language: Language code (default: en)

        Returns:
            Transcription result with segments and metadata
        """
        print(f"Transcribing {audio_path}...")

        result = self.model.transcribe(
            audio_path,
            language=language,
            task="transcribe",
            verbose=False,
            word_timestamps=True  # Get word-level timestamps
        )

        return {
            'text': result['text'],
            'segments': result['segments'],
            'language': result['language'],
            'duration': result.get('segments', [{}])[-1].get('end', 0) if result.get('segments') else 0
        }

    def transcribe_with_timestamps(self, audio_path: str) -> List[Dict]:
        """Transcribe with detailed word-level timestamps.

        Args:
            audio_path: Path to audio file

        Returns:
            List of segments with word timestamps
        """
        result = self.transcribe(audio_path)

        segments_with_words = []
        for segment in result['segments']:
            segment_data = {
                'start': segment['start'],
                'end': segment['end'],
                'text': segment['text'],
                'words': []
            }

            if 'words' in segment:
                for word in segment['words']:
                    segment_data['words'].append({
                        'word': word.get('word', ''),
                        'start': word.get('start', 0),
                        'end': word.get('end', 0)
                    })

            segments_with_words.append(segment_data)

        return segments_with_words

    def get_text_by_timerange(self, segments: List[Dict],
                             start_time: float, end_time: float) -> str:
        """Extract text from specific time range.

        Args:
            segments: Transcription segments
            start_time: Start time in seconds
            end_time: End time in seconds

        Returns:
            Text in time range
        """
        text_parts = []

        for segment in segments:
            seg_start = segment['start']
            seg_end = segment['end']

            # Check if segment overlaps with time range
            if seg_start <= end_time and seg_end >= start_time:
                text_parts.append(segment['text'])

        return ' '.join(text_parts)

    @staticmethod
    def format_timestamp(seconds: float) -> str:
        """Format seconds to HH:MM:SS.

        Args:
            seconds: Time in seconds

        Returns:
            Formatted timestamp string
        """
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        return f"{hours:02d}:{minutes:02d}:{secs:02d}"

    def export_transcript(self, segments: List[Dict], output_path: str,
                         format: str = "txt") -> None:
        """Export transcript to file.

        Args:
            segments: Transcription segments
            output_path: Output file path
            format: Export format (txt, srt, vtt)
        """
        if format == "txt":
            self._export_txt(segments, output_path)
        elif format == "srt":
            self._export_srt(segments, output_path)
        elif format == "vtt":
            self._export_vtt(segments, output_path)
        else:
            raise ValueError(f"Unsupported format: {format}")

    def _export_txt(self, segments: List[Dict], output_path: str) -> None:
        """Export as plain text with timestamps."""
        with open(output_path, 'w', encoding='utf-8') as f:
            for segment in segments:
                timestamp = self.format_timestamp(segment['start'])
                f.write(f"[{timestamp}] {segment['text']}\n")

    def _export_srt(self, segments: List[Dict], output_path: str) -> None:
        """Export as SRT subtitle format."""
        with open(output_path, 'w', encoding='utf-8') as f:
            for i, segment in enumerate(segments, 1):
                start = self._format_srt_time(segment['start'])
                end = self._format_srt_time(segment['end'])
                f.write(f"{i}\n")
                f.write(f"{start} --> {end}\n")
                f.write(f"{segment['text'].strip()}\n\n")

    def _export_vtt(self, segments: List[Dict], output_path: str) -> None:
        """Export as WebVTT format."""
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write("WEBVTT\n\n")
            for segment in segments:
                start = self._format_vtt_time(segment['start'])
                end = self._format_vtt_time(segment['end'])
                f.write(f"{start} --> {end}\n")
                f.write(f"{segment['text'].strip()}\n\n")

    @staticmethod
    def _format_srt_time(seconds: float) -> str:
        """Format time for SRT (HH:MM:SS,mmm)."""
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        millis = int((seconds % 1) * 1000)
        return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"

    @staticmethod
    def _format_vtt_time(seconds: float) -> str:
        """Format time for WebVTT (HH:MM:SS.mmm)."""
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        millis = int((seconds % 1) * 1000)
        return f"{hours:02d}:{minutes:02d}:{secs:02d}.{millis:03d}"
