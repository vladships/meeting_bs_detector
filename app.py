"""Main application entry point - FastAPI web server."""

import os
import sys
from pathlib import Path
from typing import Optional
import json
import asyncio

from fastapi import FastAPI, File, UploadFile, Form, HTTPException
from fastapi.responses import HTMLResponse, FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

# Add current directory to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from analysis.analyzer import MeetingAnalyzer
from reports.generator import ReportGenerator
from reports.pdf_export import PDFExporter

# Create app
app = FastAPI(title="Meeting BS Detector", version="1.0.0")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files
static_dir = Path(__file__).parent / "web" / "static"
static_dir.mkdir(parents=True, exist_ok=True)
app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")

# Create upload and output directories
UPLOAD_DIR = Path("uploads")
OUTPUT_DIR = Path("outputs")
UPLOAD_DIR.mkdir(exist_ok=True)
OUTPUT_DIR.mkdir(exist_ok=True)

# Global analyzer (initialized on first use)
analyzer = None
report_generator = ReportGenerator()
pdf_exporter = PDFExporter()


def get_analyzer():
    """Get or create analyzer instance."""
    global analyzer
    if analyzer is None:
        hf_token = os.getenv("HF_TOKEN")
        analyzer = MeetingAnalyzer(whisper_model="base", hf_token=hf_token)
    return analyzer


@app.get("/", response_class=HTMLResponse)
async def home():
    """Serve home page."""
    html_path = Path(__file__).parent / "web" / "templates" / "index.html"

    if html_path.exists():
        with open(html_path, 'r') as f:
            return HTMLResponse(content=f.read())
    else:
        return HTMLResponse(content="""
        <html>
            <head><title>Meeting BS Detector</title></head>
            <body>
                <h1>Meeting BS Detector API</h1>
                <p>Use POST /analyze to upload and analyze audio files</p>
                <p>Documentation: <a href="/docs">/docs</a></p>
            </body>
        </html>
        """)


@app.post("/analyze")
async def analyze_meeting(
    file: UploadFile = File(...),
    num_speakers: Optional[int] = Form(None),
    participant_count: int = Form(5),
    anonymous: bool = Form(False)
):
    """Analyze uploaded audio file.

    Args:
        file: Audio file
        num_speakers: Expected number of speakers
        participant_count: Total participants for cost calculation
        anonymous: Anonymize speaker names

    Returns:
        Analysis results
    """
    try:
        # Save uploaded file
        file_path = UPLOAD_DIR / file.filename
        with open(file_path, 'wb') as f:
            content = await file.read()
            f.write(content)

        print(f"File uploaded: {file_path}")

        # Analyze
        analyzer_instance = get_analyzer()
        analysis = analyzer_instance.analyze_audio(
            str(file_path),
            num_speakers=num_speakers,
            participant_count=participant_count
        )

        # Generate report
        text_report = report_generator.generate_report(analysis, anonymous)

        # Generate PDF
        pdf_path = OUTPUT_DIR / f"{file.filename}_report.pdf"
        pdf_exporter.export(analysis, str(pdf_path), anonymous)

        # Save JSON
        json_path = OUTPUT_DIR / f"{file.filename}_analysis.json"
        with open(json_path, 'w') as f:
            # Make analysis JSON serializable
            json_safe = _make_json_safe(analysis)
            json.dump(json_safe, f, indent=2)

        return {
            'success': True,
            'text_report': text_report,
            'pdf_url': f"/download/{pdf_path.name}",
            'json_url': f"/download/{json_path.name}",
            'summary': {
                'duration_minutes': analysis['transcript']['duration_minutes'],
                'bs_score': analysis['bs_detection']['buzzwords']['bs_score'],
                'email_score': analysis['metrics']['email_score']['score'],
                'buzzwords_found': analysis['bs_detection']['buzzwords']['total_buzzwords'],
                'action_items': analysis['metrics']['information_density']['action_items'],
                'wasted_cost': analysis['metrics']['time_wasted']['wasted_cost_dollars']
            }
        }

    except Exception as e:
        print(f"Error analyzing file: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/analyze-text")
async def analyze_text(
    text: str = Form(...),
    duration_minutes: Optional[float] = Form(None),
    participant_count: int = Form(5),
    anonymous: bool = Form(False)
):
    """Analyze text transcript.

    Args:
        text: Meeting transcript
        duration_minutes: Optional duration
        participant_count: Number of participants
        anonymous: Anonymize speakers

    Returns:
        Analysis results
    """
    try:
        analyzer_instance = get_analyzer()
        analysis = analyzer_instance.analyze_text(
            text,
            duration_minutes=duration_minutes,
            participant_count=participant_count
        )

        # Generate report
        text_report = report_generator.generate_report(analysis, anonymous)

        return {
            'success': True,
            'text_report': text_report,
            'summary': {
                'duration_minutes': analysis['transcript']['duration_minutes'],
                'bs_score': analysis['bs_detection']['buzzwords']['bs_score'],
                'email_score': analysis['metrics']['email_score']['score'],
                'buzzwords_found': analysis['bs_detection']['buzzwords']['total_buzzwords'],
                'action_items': analysis['metrics']['information_density']['action_items'],
                'wasted_cost': analysis['metrics']['time_wasted']['wasted_cost_dollars']
            }
        }

    except Exception as e:
        print(f"Error analyzing text: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/download/{filename}")
async def download_file(filename: str):
    """Download generated report file.

    Args:
        filename: File name

    Returns:
        File download
    """
    file_path = OUTPUT_DIR / filename

    if not file_path.exists():
        raise HTTPException(status_code=404, detail="File not found")

    return FileResponse(
        path=str(file_path),
        filename=filename,
        media_type='application/octet-stream'
    )


@app.get("/health")
async def health():
    """Health check endpoint."""
    return {"status": "healthy", "version": "1.0.0"}


def _make_json_safe(obj):
    """Convert object to JSON-serializable format."""
    if isinstance(obj, dict):
        return {k: _make_json_safe(v) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [_make_json_safe(item) for item in obj]
    elif isinstance(obj, (str, int, float, bool, type(None))):
        return obj
    else:
        return str(obj)


if __name__ == "__main__":
    print("""
    ╔══════════════════════════════════════════════════════════════╗
    ║                                                              ║
    ║         🎭 MEETING BS DETECTOR - WEB INTERFACE 🎭            ║
    ║                                                              ║
    ╚══════════════════════════════════════════════════════════════╝
    """)

    print("Starting server...")
    print("Open http://localhost:8000 in your browser")
    print("API docs: http://localhost:8000/docs")
    print("\nPress Ctrl+C to stop\n")

    uvicorn.run(app, host="0.0.0.0", port=8000, log_level="info")
