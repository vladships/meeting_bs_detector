# Meeting BS Detector - Usage Guide

## Table of Contents
- [Installation](#installation)
- [Web Interface](#web-interface)
- [Command Line](#command-line)
- [Configuration](#configuration)
- [Examples](#examples)
- [Customization](#customization)

## Installation

### Quick Setup
```bash
# Clone repository
git clone <repo-url>
cd meeting_bs_detector

# Run setup script
./setup.sh

# Or manual setup:
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python -m spacy download en_core_web_sm
```

### Optional: Speaker Diarization
For speaker identification, you need a Hugging Face token:

1. Create account at https://huggingface.co
2. Get token from https://huggingface.co/settings/tokens
3. Accept terms at https://huggingface.co/pyannote/speaker-diarization-3.1
4. Set environment variable:
   ```bash
   export HF_TOKEN='your-token-here'
   ```

## Web Interface

### Start Server
```bash
source venv/bin/activate
python app.py
```

Then open http://localhost:8000 in your browser.

### Features
- 📁 Upload audio files (MP3, WAV, M4A, etc.)
- 📝 Paste text transcripts
- 👥 Specify number of speakers
- 🕵️ Anonymous mode
- 📊 Interactive results
- 📄 Download PDF reports

### API Endpoints

#### Analyze Audio
```bash
curl -X POST http://localhost:8000/analyze \
  -F "file=@meeting.mp3" \
  -F "participant_count=5" \
  -F "anonymous=false"
```

#### Analyze Text
```bash
curl -X POST http://localhost:8000/analyze-text \
  -F "text=Meeting transcript here..." \
  -F "participant_count=5"
```

## Command Line

### Basic Usage
```bash
# Analyze audio file
python analyze.py meeting.mp3

# Analyze text file
python analyze.py transcript.txt --text

# With options
python analyze.py meeting.mp3 \
  --speakers 5 \
  --participants 8 \
  --anonymous \
  -o report.pdf
```

### Options

| Option | Description | Default |
|--------|-------------|---------|
| `--text` | Analyze text file instead of audio | False |
| `--speakers N` | Expected number of speakers | Auto-detect |
| `--participants N` | Total participants (for cost calc) | 5 |
| `--duration N` | Meeting duration in minutes | Auto-estimate |
| `--anonymous` | Anonymize speaker names | False |
| `-o FILE` | Output file path | Auto-generated |
| `--pdf-only` | Generate only PDF (no console output) | False |
| `--no-pdf` | Skip PDF generation | False |
| `--model SIZE` | Whisper model (tiny/base/small/medium/large) | base |
| `--hf-token TOKEN` | Hugging Face token | $HF_TOKEN |

### Examples

#### Audio Analysis
```bash
# Basic analysis
python analyze.py meeting.mp3

# With 5 speakers, 10 participants
python analyze.py meeting.mp3 --speakers 5 --participants 10

# Generate PDF only
python analyze.py meeting.mp3 --pdf-only -o report.pdf

# Anonymous mode (remove names)
python analyze.py meeting.mp3 --anonymous

# Use better model
python analyze.py meeting.mp3 --model small
```

#### Text Analysis
```bash
# Analyze text transcript
python analyze.py transcript.txt --text

# With duration
python analyze.py transcript.txt --text --duration 45

# Save to file
python analyze.py transcript.txt --text -o analysis.txt
```

## Configuration

### Environment Variables

Create a `.env` file:
```bash
cp .env.example .env
```

Edit `.env`:
```env
# Hugging Face token for speaker diarization
HF_TOKEN=your_token_here

# Average hourly rate for cost calculations
HOURLY_RATE=75

# Whisper model size
WHISPER_MODEL=base
```

### Buzzword Customization

Edit `bs_detector/buzzwords.json` to add company-specific buzzwords:

```json
{
  "corporate": {
    "high": [
      "synergy",
      "your-company-buzzword"
    ]
  }
}
```

## Examples

### Test with Sample Transcript
```bash
python analyze.py examples/sample_transcript.txt --text
```

Expected output:
```
BS Score: 85/100
Email Score: 94/100
Total Buzzwords: 25+
```

### Python API Usage

```python
from analysis.analyzer import MeetingAnalyzer
from reports.generator import ReportGenerator

# Create analyzer
analyzer = MeetingAnalyzer(whisper_model="base")

# Analyze audio
analysis = analyzer.analyze_audio(
    "meeting.mp3",
    num_speakers=5,
    participant_count=8
)

# Generate report
report_gen = ReportGenerator()
report = report_gen.generate_report(analysis, anonymous=False)
print(report)

# Export PDF
from reports.pdf_export import PDFExporter
pdf_exporter = PDFExporter()
pdf_exporter.export(analysis, "report.pdf")
```

### Text-Only Analysis

```python
# Analyze transcript without audio
text = """
Let's circle back on the synergies and leverage our core competencies...
"""

analysis = analyzer.analyze_text(
    text,
    duration_minutes=30,
    participant_count=5
)
```

## Understanding the Metrics

### BS Score (0-100)
Higher = more BS. Based on buzzword density and severity.
- **0-30**: Clean, professional communication
- **30-60**: Moderate jargon
- **60-80**: Heavy corporate speak
- **80-100**: Maximum BS detected

### Email Score (0-100)
Higher = should've been an email.
- **90-100**: Definitely an email
- **70-90**: Probably an email
- **50-70**: Meeting was borderline
- **0-50**: Meeting was necessary

### Talk-to-Action Ratio
Words spoken per action item identified.
- **< 200:1**: Good
- **200-500:1**: Moderate
- **500-1000:1**: High
- **> 1000:1**: Extremely high

### Speaker Metrics
- **Talk Time %**: Percentage of meeting they spoke
- **Contribution Score**: Inverse of BS score (higher = better)
- **Buzzwords/min**: Rate of corporate jargon usage

## Troubleshooting

### Whisper not loading
```bash
pip install openai-whisper torch torchaudio
```

### spaCy model missing
```bash
python -m spacy download en_core_web_sm
```

### Speaker diarization not working
- Ensure HF_TOKEN is set
- Accept terms at https://huggingface.co/pyannote/speaker-diarization-3.1
- Install: `pip install pyannote.audio`

### Out of memory
- Use smaller Whisper model: `--model tiny`
- Process shorter audio segments
- Close other applications

### PDF generation fails
```bash
pip install fpdf2 matplotlib seaborn
```

## Tips

1. **Audio Quality**: Better quality = better transcription
2. **Speaker Count**: Providing accurate count improves diarization
3. **Model Selection**:
   - `tiny`: Fastest, least accurate
   - `base`: Good balance (recommended)
   - `small`: Better accuracy
   - `medium/large`: Best accuracy, slower

4. **Anonymous Mode**: Great for sharing results without naming individuals

5. **Custom Buzzwords**: Add your company's favorite jargon to the detector

## Support

For issues, feature requests, or questions:
- GitHub Issues: [link]
- Documentation: [link]
- Examples: Check the `examples/` directory
