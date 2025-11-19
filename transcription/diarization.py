"""Speaker diarization for identifying who said what."""

from typing import Dict, List, Optional
import warnings
import torch

warnings.filterwarnings("ignore", category=FutureWarning)


class SpeakerDiarizer:
    """Identify and separate speakers in audio."""

    def __init__(self, auth_token: Optional[str] = None):
        """Initialize speaker diarizer.

        Args:
            auth_token: Hugging Face auth token for pyannote models
                       Get from: https://huggingface.co/settings/tokens
        """
        self.auth_token = auth_token
        self.pipeline = None

        if auth_token:
            try:
                from pyannote.audio import Pipeline
                self.pipeline = Pipeline.from_pretrained(
                    "pyannote/speaker-diarization-3.1",
                    use_auth_token=auth_token
                )

                # Move to GPU if available
                if torch.cuda.is_available():
                    self.pipeline.to(torch.device("cuda"))

                print("Speaker diarization loaded successfully!")
            except Exception as e:
                print(f"Warning: Could not load diarization pipeline: {e}")
                print("Speaker diarization will be disabled.")
        else:
            print("Warning: No Hugging Face token provided.")
            print("Speaker diarization will be disabled.")
            print("Get token from: https://huggingface.co/settings/tokens")

    def diarize(self, audio_path: str, num_speakers: Optional[int] = None) -> Dict:
        """Perform speaker diarization on audio file.

        Args:
            audio_path: Path to audio file
            num_speakers: Number of speakers (if known)

        Returns:
            Diarization results with speaker segments
        """
        if not self.pipeline:
            return {
                'error': 'Speaker diarization not available',
                'speakers': [],
                'segments': []
            }

        print(f"Running speaker diarization on {audio_path}...")

        # Run diarization
        diarization = self.pipeline(
            audio_path,
            num_speakers=num_speakers
        )

        # Extract speaker segments
        segments = []
        speakers = set()

        for turn, _, speaker in diarization.itertracks(yield_label=True):
            segments.append({
                'speaker': speaker,
                'start': turn.start,
                'end': turn.end,
                'duration': turn.end - turn.start
            })
            speakers.add(speaker)

        return {
            'speakers': sorted(list(speakers)),
            'segments': segments,
            'num_speakers': len(speakers)
        }

    def assign_speakers_to_transcript(self,
                                      transcript_segments: List[Dict],
                                      diarization_segments: List[Dict]) -> List[Dict]:
        """Assign speakers to transcript segments.

        Args:
            transcript_segments: Whisper transcription segments
            diarization_segments: Speaker diarization segments

        Returns:
            Transcript segments with speaker labels
        """
        labeled_segments = []

        for trans_seg in transcript_segments:
            trans_start = trans_seg['start']
            trans_end = trans_seg['end']
            trans_mid = (trans_start + trans_end) / 2

            # Find overlapping speaker
            speaker = self._find_speaker_at_time(
                trans_mid, diarization_segments
            )

            labeled_segments.append({
                **trans_seg,
                'speaker': speaker
            })

        return labeled_segments

    def _find_speaker_at_time(self, time: float,
                              diarization_segments: List[Dict]) -> str:
        """Find which speaker is talking at a given time.

        Args:
            time: Time in seconds
            diarization_segments: Speaker segments

        Returns:
            Speaker label
        """
        for seg in diarization_segments:
            if seg['start'] <= time <= seg['end']:
                return seg['speaker']

        # If no exact match, find closest
        closest = min(
            diarization_segments,
            key=lambda s: min(abs(s['start'] - time), abs(s['end'] - time)),
            default=None
        )

        return closest['speaker'] if closest else 'UNKNOWN'

    def get_speaker_stats(self, labeled_segments: List[Dict]) -> Dict:
        """Calculate speaking time statistics for each speaker.

        Args:
            labeled_segments: Transcript segments with speaker labels

        Returns:
            Speaker statistics
        """
        speaker_stats = {}

        for segment in labeled_segments:
            speaker = segment.get('speaker', 'UNKNOWN')
            duration = segment['end'] - segment['start']
            text = segment['text']
            word_count = len(text.split())

            if speaker not in speaker_stats:
                speaker_stats[speaker] = {
                    'total_time': 0,
                    'total_words': 0,
                    'segment_count': 0,
                    'segments': []
                }

            speaker_stats[speaker]['total_time'] += duration
            speaker_stats[speaker]['total_words'] += word_count
            speaker_stats[speaker]['segment_count'] += 1
            speaker_stats[speaker]['segments'].append(segment)

        # Calculate percentages and rates
        total_time = sum(stats['total_time'] for stats in speaker_stats.values())

        for speaker, stats in speaker_stats.items():
            stats['time_percentage'] = (stats['total_time'] / total_time * 100) if total_time > 0 else 0
            stats['words_per_minute'] = (stats['total_words'] / (stats['total_time'] / 60)) if stats['total_time'] > 0 else 0

        return speaker_stats

    def detect_interruptions(self, labeled_segments: List[Dict],
                            threshold: float = 0.5) -> Dict:
        """Detect speaker interruptions.

        Args:
            labeled_segments: Transcript segments with speakers
            threshold: Time gap threshold for interruption (seconds)

        Returns:
            Interruption statistics
        """
        interruptions = []
        speaker_interruption_count = {}

        for i in range(len(labeled_segments) - 1):
            current = labeled_segments[i]
            next_seg = labeled_segments[i + 1]

            # Check if speakers changed
            if current['speaker'] != next_seg['speaker']:
                # Check if next speaker started before current finished
                gap = next_seg['start'] - current['end']

                if gap < threshold:
                    interruptions.append({
                        'time': current['end'],
                        'interrupted': current['speaker'],
                        'interrupter': next_seg['speaker'],
                        'gap': gap
                    })

                    # Count interruptions by speaker
                    interrupter = next_seg['speaker']
                    speaker_interruption_count[interrupter] = \
                        speaker_interruption_count.get(interrupter, 0) + 1

        return {
            'total_interruptions': len(interruptions),
            'interruptions': interruptions,
            'interruptions_by_speaker': speaker_interruption_count
        }


def create_speaker_transcript(labeled_segments: List[Dict],
                             speaker_names: Optional[Dict[str, str]] = None) -> str:
    """Create a formatted transcript with speaker labels.

    Args:
        labeled_segments: Segments with speaker labels
        speaker_names: Optional mapping of speaker IDs to names

    Returns:
        Formatted transcript string
    """
    transcript_lines = []
    current_speaker = None

    for segment in labeled_segments:
        speaker_id = segment.get('speaker', 'UNKNOWN')
        speaker = speaker_names.get(speaker_id, speaker_id) if speaker_names else speaker_id
        text = segment['text'].strip()

        if speaker != current_speaker:
            # New speaker
            if transcript_lines:  # Add blank line between speakers
                transcript_lines.append("")
            transcript_lines.append(f"{speaker}:")
            current_speaker = speaker

        transcript_lines.append(f"  {text}")

    return "\n".join(transcript_lines)
