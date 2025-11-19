# 🎤 Meeting BS Detector

**Because your meetings deserve a reality check.**

Transcribe meetings and get brutally honest analytics about corporate buzzwords, time wasted, and who's actually contributing vs. just talking.

## 🌟 Features

### Transcription
- 🎯 Real-time transcription using OpenAI Whisper
- 👥 Speaker diarization (who said what)
- 📁 Upload audio files or record live meetings
- 🎬 Support for Zoom/Teams/Meet recordings

### BS Metrics
- 📊 **Buzzword Counter**: Tracks "synergy", "circle back", "leverage", etc.
- 🎯 **Jargon Density Score**: How much corporate speak per minute
- 💡 **Information per Minute**: Actual useful content extracted
- 📧 **"Could've Been an Email" Score**: Self-explanatory
- ⚖️ **Talk-to-Action Ratio**: Words vs. actual action items
- ⏰ **Time Wasted Estimate**: With dollar cost calculation

### Speaker Analytics
- 🗣️ Who talks most vs. contributes least
- ✋ Interruption counter
- 🌀 Word salad detection
- 📈 Contribution quality scoring

### Reports
- 😂 Hilarious but data-backed summaries
- 📉 Charts and visualizations
- 📄 PDF export with funny commentary
- 🕵️ Anonymous mode for guilt-free sharing

## 🚀 Quick Start

### Installation

#### Automated Setup
```bash
# Clone the repository
git clone <repo-url>
cd meeting_bs_detector

# Run setup script
./setup.sh
```

#### Manual Setup
```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Download spaCy model
python -m spacy download en_core_web_sm

# Create directories
mkdir -p uploads outputs
```

#### Optional: Speaker Diarization
For identifying who said what, set up a Hugging Face token:

1. Create account at [huggingface.co](https://huggingface.co)
2. Get token from [settings/tokens](https://huggingface.co/settings/tokens)
3. Accept pyannote terms: [speaker-diarization-3.1](https://huggingface.co/pyannote/speaker-diarization-3.1)
4. Set environment variable:
```bash
export HF_TOKEN='your-token-here'
```

### Usage

#### Web Interface (Recommended)
```bash
# Activate virtual environment
source venv/bin/activate

# Start server
python app.py
```
Then open **http://localhost:8000** in your browser.

**Features:**
- 📁 Drag & drop audio files
- 📝 Paste text transcripts
- 👥 Configure speaker count
- 🕵️ Anonymous mode
- 📊 Interactive visualizations
- 📄 One-click PDF download

#### Command Line
```bash
# Analyze audio file
python analyze.py meeting.mp3

# Analyze text transcript
python analyze.py transcript.txt --text

# With all options
python analyze.py meeting.mp3 \
  --speakers 5 \
  --participants 10 \
  --anonymous \
  -o report.pdf

# Test with sample
python analyze.py examples/sample_transcript.txt --text
```

**Common Options:**
- `--text`: Analyze text file instead of audio
- `--speakers N`: Expected number of speakers
- `--participants N`: Total participants for cost calculation
- `--anonymous`: Remove speaker names from report
- `-o FILE`: Output file path
- `--model SIZE`: Whisper model (tiny/base/small/medium/large)

For complete documentation, see [USAGE.md](USAGE.md)

## 📊 Sample Output

```
🎭 MEETING BS DETECTOR REPORT
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Meeting Duration: 45 minutes
Actual Information: 3 minutes worth
Time Wasted: 42 minutes
Productivity Cost: $847

🚨 BUZZWORD ALERT
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Total Buzzwords: 87
- "synergy": 12 times (Sarah)
- "circle back": 8 times (Mike)
- "leverage": 15 times (Various)

📧 Could've Been an Email Score: 94/100

🗣️ SPEAKER STATS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Sarah: 45% talk time, 12% actual contribution
Mike: 30% talk time, 65% actual contribution
Alex: Interrupted 7 times 😤
```

## 🎯 How It Works

1. **Audio Processing**: Converts audio to text using OpenAI Whisper
2. **Speaker Diarization**: Identifies who said what using pyannote.audio
3. **NLP Analysis**: Extracts entities, action items, and decisions using spaCy
4. **BS Detection**: Analyzes text for 200+ buzzwords across multiple categories
5. **Metrics Calculation**:
   - Information density score
   - "Could've been an email" score
   - Talk-to-action ratio
   - Time and money wasted
6. **Speaker Analytics**: Talk time, contribution quality, interruptions
7. **Report Generation**: Creates hilarious but data-backed reports with charts

## 📊 Metrics Explained

### BS Score (0-100)
Measures buzzword density and severity. Higher = more corporate BS.
- **0-30**: ✅ Clean, professional
- **30-60**: ⚠️ Moderate jargon
- **60-80**: 🚨 Heavy BS
- **80-100**: 💀 Maximum corporate speak

### Email Score (0-100)
Calculates if meeting should've been an email. Higher = definitely an email.
- Based on action items, decisions, duration, and information density

### Talk-to-Action Ratio
Words spoken per action item identified.
- **< 200:1**: Good meeting
- **> 1000:1**: All talk, no action

### Contribution Score
Inverse of BS score per speaker. Higher = better contribution quality.

## 🛠️ Tech Stack

- **Transcription**: OpenAI Whisper
- **NLP**: spaCy, NLTK, TextBlob
- **Web**: FastAPI, HTML/CSS/JS
- **Visualization**: matplotlib, seaborn
- **PDF**: reportlab, fpdf2
- **Audio**: pydub, librosa

## 📝 Buzzword Library

The detector knows about:
- **Corporate BS**: synergy, leverage, circle back, touch base, move the needle
- **Tech Jargon**: disrupt, paradigm shift, game-changer, blockchain everything
- **Consulting Speak**: deliverables, action items, deep dive, low-hanging fruit
- **And 200+ more...**

## 🎨 Customization

### Add Your Own Buzzwords
Edit `bs_detector/buzzwords.json`:
```json
{
  "corporate": {
    "high": ["your-company-buzzword", "another-one"]
  }
}
```

### Configure Settings
Copy `.env.example` to `.env`:
```bash
HF_TOKEN=your_hugging_face_token
HOURLY_RATE=75
WHISPER_MODEL=base
```

## 🧪 Testing

Run the test script to verify installation:
```bash
python test_example.py
```

Analyze the sample transcript:
```bash
python analyze.py examples/sample_transcript.txt --text
```

Expected output: BS Score ~85/100, Email Score ~94/100

## 📁 Project Structure

```
meeting_bs_detector/
├── bs_detector/          # Buzzword detection engine
│   ├── buzzwords.json    # 200+ buzzwords database
│   ├── detector.py       # BS detection logic
│   └── metrics.py        # Metrics calculation
├── transcription/        # Audio processing
│   ├── transcriber.py    # Whisper integration
│   └── diarization.py    # Speaker identification
├── analysis/             # Meeting analysis
│   ├── analyzer.py       # Main analyzer
│   └── speaker_analytics.py
├── reports/              # Report generation
│   ├── generator.py      # Text reports
│   └── pdf_export.py     # PDF with charts
├── web/                  # Web interface
│   └── templates/
│       └── index.html
├── app.py               # FastAPI server
├── analyze.py           # CLI tool
└── examples/            # Sample data
```

## 📄 License

MIT License - Use it to shame bad meetings everywhere

## 🤝 Contributing

PRs welcome! Especially for:
- More buzzwords
- Better BS detection algorithms
- Funnier report templates
- Language support beyond English

---

*"This README could've been a tweet, but we're not judging."* 📊
