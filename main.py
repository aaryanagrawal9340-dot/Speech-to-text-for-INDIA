#!/usr/bin/env python3
"""
Sarvam AI Indian Speech-to-English Text Backend Engine & API Server
-------------------------------------------------------------------
Translates speech spoken in any Indian language directly into English text
using Sarvam AI's Saaras Speech Recognition and Translation API.

Supported Indian Languages:
- Hindi, Bengali, Tamil, Telugu, Marathi, Gujarati, Kannada, Malayalam,
  Punjabi, Odia, Assamese, Maithili, Santali, Kashmiri, Nepali, Konkani,
  Dogri, Sindhi, Manipuri, Bodo, Sanskrit, Urdu.
"""

import os
import sys
import json
import logging
import argparse
from typing import Optional, Dict, Any

import requests
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Setup Logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)
logger = logging.getLogger("SarvamSpeechBackend")

# Constants
SARVAM_BASE_URL = "https://api.sarvam.ai"
SARVAM_STT_ENDPOINT = f"{SARVAM_BASE_URL}/speech-to-text"
SARVAM_STT_LEGACY_ENDPOINT = f"{SARVAM_BASE_URL}/speech-to-text-translate"

SUPPORTED_INDIAN_LANGUAGES = [
    {"code": "hi-IN", "name": "Hindi", "native": "हिन्दी"},
    {"code": "bn-IN", "name": "Bengali", "native": "বাংলা"},
    {"code": "ta-IN", "name": "Tamil", "native": "தமிழ்"},
    {"code": "te-IN", "name": "Telugu", "native": "తెలుగు"},
    {"code": "mr-IN", "name": "Marathi", "native": "मराठी"},
    {"code": "gu-IN", "name": "Gujarati", "native": "ગુજરાતી"},
    {"code": "kn-IN", "name": "Kannada", "native": "ಕನ್ನಡ"},
    {"code": "ml-IN", "name": "Malayalam", "native": "മലയാളം"},
    {"code": "pa-IN", "name": "Punjabi", "native": "ਪੰਜਾਬੀ"},
    {"code": "or-IN", "name": "Odia", "native": "ଓଡ଼ିଆ"},
    {"code": "as-IN", "name": "Assamese", "native": "অসমীয়া"},
    {"code": "ur-IN", "name": "Urdu", "native": "اردو"},
    {"code": "ks-IN", "name": "Kashmiri", "native": "کأشُر"},
    {"code": "ne-IN", "name": "Nepali", "native": "नेपाली"},
    {"code": "kok-IN", "name": "Konkani", "native": "कोंकणी"},
    {"code": "doi-IN", "name": "Dogri", "native": "डोगरी"},
    {"code": "sd-IN", "name": "Sindhi", "native": "सिन्धी"},
    {"code": "mni-IN", "name": "Manipuri", "native": "মৈতৈলোन्"},
    {"code": "brx-IN", "name": "Bodo", "native": "बर'"},
    {"code": "sa-IN", "name": "Sanskrit", "native": "संस्कृतम्"},
    {"code": "mai-IN", "name": "Maithili", "native": "मैथिली"},
    {"code": "sat-IN", "name": "Santali", "native": "ᱥᱟᱱᱛᱟᱲᱤ"}
]


class SarvamSpeechTranslator:
    """
    Client class for interacting with Sarvam AI Speech-to-Text & Translation API.
    """

    def __init__(self, api_key: Optional[str] = None):
        self._custom_api_key = api_key

    def get_api_key(self) -> Optional[str]:
        """Fetch the API key dynamically from environment or .env file."""
        if self._custom_api_key:
            return self._custom_api_key
        load_dotenv(override=True)
        return os.getenv("SARVAM_API_KEY")

    def is_configured(self) -> bool:
        """Check if a valid API key is present."""
        key = self.get_api_key()
        return bool(key and key.strip() and key != "your_sarvam_api_key_here" and key != "paste_your_actual_sarvam_subscription_key_here")

    def translate_speech(
        self,
        file_path: str,
        model: str = "saaras:v3",
        prompt: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Translates speech in an audio file to English text.

        :param file_path: Path to the audio file (WAV, MP3, M4A, FLAC, OGG, WEBM).
        :param model: Sarvam Saaras model version ('saaras:v3', 'saaras:v4', etc.).
        :param prompt: Optional context or terminology prompt to assist transcription.
        :return: Dictionary containing status, transcript, and metadata.
        """
        if not self.is_configured():
            raise ValueError(
                "Sarvam API key is missing. Please set SARVAM_API_KEY in your .env file."
            )

        if not os.path.exists(file_path):
            raise FileNotFoundError(f"Audio file not found: {file_path}")

        filename = os.path.basename(file_path)
        with open(file_path, "rb") as f:
            file_bytes = f.read()

        return self.translate_speech_bytes(
            file_bytes=file_bytes,
            filename=filename,
            model=model,
            prompt=prompt
        )

    def translate_speech_bytes(
        self,
        file_bytes: bytes,
        filename: str = "audio.wav",
        model: str = "saaras:v3",
        prompt: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Translates speech from raw audio bytes into English text.

        :param file_bytes: Binary audio content.
        :param filename: Name of the file with extension.
        :param model: Sarvam model name.
        :param prompt: Optional context prompt.
        :return: Standardized response dictionary.
        """
        api_key = self.get_api_key()
        if not self.is_configured() or not api_key:
            raise ValueError(
                "Sarvam API key is missing. Please set SARVAM_API_KEY in your environment."
            )

        headers = {
            "api-subscription-key": api_key
        }

        # First attempt: Modern /speech-to-text endpoint with mode="translate"
        files = {
            "file": (filename, file_bytes, "audio/wav")
        }
        data = {
            "model": model,
            "mode": "translate"
        }
        if prompt:
            data["prompt"] = prompt

        try:
            logger.info(f"Sending audio '{filename}' ({len(file_bytes)} bytes) to Sarvam AI...")
            response = requests.post(
                SARVAM_STT_ENDPOINT,
                headers=headers,
                files=files,
                data=data,
                timeout=60
            )

            # Fallback to legacy endpoint if /speech-to-text mode parameter isn't accepted
            if response.status_code in (400, 404):
                logger.info("Attempting fallback to /speech-to-text-translate endpoint...")
                files_fallback = {"file": (filename, file_bytes, "audio/wav")}
                data_fallback = {}
                if prompt:
                    data_fallback["prompt"] = prompt

                response = requests.post(
                    SARVAM_STT_LEGACY_ENDPOINT,
                    headers=headers,
                    files=files_fallback,
                    data=data_fallback,
                    timeout=60
                )

            if response.status_code != 200:
                error_detail = response.text
                try:
                    error_json = response.json()
                    error_detail = error_json.get("message") or error_json.get("error") or response.text
                except Exception:
                    pass
                raise Exception(f"Sarvam AI API Error (Status {response.status_code}): {error_detail}")

            result_json = response.json()
            logger.info(f"Sarvam AI Response received successfully: {result_json}")

            # Parse transcript and detected language
            transcript = result_json.get("transcript") or result_json.get("text") or result_json.get("translated_text", "")
            language_code = result_json.get("language_code") or result_json.get("detected_language", "Auto-detected Indian Language")

            # Resolve readable language name if code is returned
            language_name = language_code
            for lang in SUPPORTED_INDIAN_LANGUAGES:
                if lang["code"].lower() in str(language_code).lower() or lang["name"].lower() in str(language_code).lower():
                    language_name = lang["name"]
                    break

            return {
                "status": "success",
                "transcript": transcript,
                "detected_language_code": language_code,
                "detected_language": language_name,
                "model_used": model,
                "file_name": filename,
                "file_size_bytes": len(file_bytes),
                "raw_response": result_json
            }

        except requests.exceptions.RequestException as e:
            logger.error(f"Network error calling Sarvam API: {e}")
            raise Exception(f"Failed to connect to Sarvam AI API: {str(e)}")


# FastAPI Backend Application Setup
try:
    from fastapi import FastAPI, UploadFile, File, Form, HTTPException
    from fastapi.responses import HTMLResponse, JSONResponse
    from fastapi.middleware.cors import CORSMiddleware
    FASTAPI_AVAILABLE = True
except ImportError:
    FASTAPI_AVAILABLE = False

app = None

if FASTAPI_AVAILABLE:
    app = FastAPI(
        title="Sarvam AI Indian Speech-to-English Backend",
        description="API Backend for converting spoken audio in any Indian language into English text using Sarvam AI.",
        version="1.0.0"
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    translator = SarvamSpeechTranslator()

    @app.get("/health")
    def health_check():
        return {
            "status": "healthy",
            "service": "Sarvam Indian Speech-to-English Backend",
            "api_key_configured": translator.is_configured(),
            "supported_languages_count": len(SUPPORTED_INDIAN_LANGUAGES)
        }

    @app.get("/api/languages")
    def get_supported_languages():
        return {
            "status": "success",
            "count": len(SUPPORTED_INDIAN_LANGUAGES),
            "languages": SUPPORTED_INDIAN_LANGUAGES
        }

    @app.post("/api/translate-audio")
    async def translate_audio_endpoint(
        file: UploadFile = File(...),
        model: str = Form("saaras:v3"),
        prompt: Optional[str] = Form(None)
    ):
        if not translator.is_configured():
            raise HTTPException(
                status_code=400,
                detail="Sarvam API key is not configured on server. Please set SARVAM_API_KEY in .env file."
            )

        if not file.filename:
            raise HTTPException(status_code=400, detail="No file provided")

        try:
            file_bytes = await file.read()
            if len(file_bytes) == 0:
                raise HTTPException(status_code=400, detail="Uploaded file is empty")

            result = translator.translate_speech_bytes(
                file_bytes=file_bytes,
                filename=file.filename,
                model=model,
                prompt=prompt
            )
            return JSONResponse(content=result)

        except Exception as e:
            logger.error(f"Error during speech translation endpoint: {e}")
            raise HTTPException(status_code=500, detail=str(e))

    @app.get("/", response_class=HTMLResponse)
    def serve_interactive_ui():
        api_status = translator.is_configured()
        status_badge_color = "#10b981" if api_status else "#f59e0b"
        status_badge_text = "API Key Configured" if api_status else "API Key Required in .env"

        html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Sarvam AI - Indian Speech to English Translator</title>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700&display=swap" rel="stylesheet">
    <style>
        :root {{
            --bg-gradient: linear-gradient(135deg, #0f172a 0%, #1e1b4b 50%, #0f172a 100%);
            --card-bg: rgba(30, 41, 59, 0.7);
            --card-border: rgba(255, 255, 255, 0.1);
            --primary: #6366f1;
            --primary-hover: #4f46e5;
            --accent: #f43f5e;
            --text-main: #f8fafc;
            --text-muted: #94a3b8;
        }}
        
        * {{
            box-sizing: border-box;
            margin: 0;
            padding: 0;
            font-family: 'Outfit', sans-serif;
        }}

        body {{
            background: var(--bg-gradient);
            color: var(--text-main);
            min-height: 100vh;
            display: flex;
            flex-direction: column;
            align-items: center;
            padding: 2rem 1rem;
        }}

        .container {{
            max-width: 900px;
            width: 100%;
        }}

        header {{
            text-align: center;
            margin-bottom: 2.5rem;
        }}

        .badge {{
            display: inline-flex;
            align-items: center;
            gap: 0.5rem;
            padding: 0.4rem 1rem;
            border-radius: 9999px;
            font-size: 0.875rem;
            font-weight: 500;
            background: rgba(255, 255, 255, 0.05);
            border: 1px solid var(--card-border);
            margin-bottom: 1rem;
        }}

        .dot {{
            width: 8px;
            height: 8px;
            border-radius: 50%;
            background-color: {status_badge_color};
            box-shadow: 0 0 10px {status_badge_color};
        }}

        h1 {{
            font-size: 2.5rem;
            font-weight: 700;
            background: linear-gradient(to right, #818cf8, #c084fc, #f43f5e);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            margin-bottom: 0.5rem;
        }}

        p.subtitle {{
            color: var(--text-muted);
            font-size: 1.1rem;
        }}

        .grid {{
            display: grid;
            grid-template-columns: 1fr;
            gap: 1.5rem;
        }}

        @media (min-width: 768px) {{
            .grid {{
                grid-template-columns: 1fr 1fr;
            }}
        }}

        .card {{
            background: var(--card-bg);
            backdrop-filter: blur(16px);
            -webkit-backdrop-filter: blur(16px);
            border: 1px solid var(--card-border);
            border-radius: 1.25rem;
            padding: 1.75rem;
            box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.3);
        }}

        .card-title {{
            font-size: 1.25rem;
            font-weight: 600;
            margin-bottom: 1.25rem;
            display: flex;
            align-items: center;
            gap: 0.5rem;
        }}

        .upload-area {{
            border: 2px dashed var(--card-border);
            border-radius: 1rem;
            padding: 2rem 1rem;
            text-align: center;
            cursor: pointer;
            transition: all 0.3s ease;
            background: rgba(255, 255, 255, 0.02);
        }}

        .upload-area:hover, .upload-area.dragover {{
            border-color: var(--primary);
            background: rgba(99, 102, 241, 0.05);
        }}

        .upload-icon {{
            font-size: 2.5rem;
            margin-bottom: 0.75rem;
            color: var(--primary);
        }}

        input[type="file"] {{
            display: none;
        }}

        .controls {{
            margin-top: 1.25rem;
            display: flex;
            flex-direction: column;
            gap: 1rem;
        }}

        .btn {{
            background: var(--primary);
            color: white;
            border: none;
            padding: 0.85rem 1.5rem;
            border-radius: 0.75rem;
            font-size: 1rem;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.2s ease;
            display: flex;
            align-items: center;
            justify-content: center;
            gap: 0.5rem;
            width: 100%;
        }}

        .btn:hover {{
            background: var(--primary-hover);
            transform: translateY(-1px);
        }}

        .btn:disabled {{
            opacity: 0.5;
            cursor: not-allowed;
            transform: none;
        }}

        .btn-mic {{
            background: rgba(244, 63, 94, 0.15);
            color: var(--accent);
            border: 1px solid rgba(244, 63, 94, 0.3);
        }}

        .btn-mic:hover {{
            background: rgba(244, 63, 94, 0.25);
        }}

        .btn-mic.recording {{
            background: var(--accent);
            color: white;
            animation: pulse 1.5s infinite;
        }}

        @keyframes pulse {{
            0% {{ box-shadow: 0 0 0 0 rgba(244, 63, 94, 0.7); }}
            70% {{ box-shadow: 0 0 0 15px rgba(244, 63, 94, 0); }}
            100% {{ box-shadow: 0 0 0 0 rgba(244, 63, 94, 0); }}
        }}

        .output-box {{
            min-height: 180px;
            background: rgba(15, 23, 42, 0.6);
            border: 1px solid var(--card-border);
            border-radius: 0.75rem;
            padding: 1rem;
            font-size: 1.1rem;
            line-height: 1.6;
            color: #e2e8f0;
            white-space: pre-wrap;
            position: relative;
        }}

        .copy-btn {{
            position: absolute;
            top: 0.5rem;
            right: 0.5rem;
            background: rgba(255, 255, 255, 0.1);
            border: none;
            color: var(--text-muted);
            padding: 0.3rem 0.6rem;
            border-radius: 0.4rem;
            font-size: 0.75rem;
            cursor: pointer;
        }}

        .copy-btn:hover {{
            color: white;
            background: rgba(255, 255, 255, 0.2);
        }}

        .meta-info {{
            display: flex;
            gap: 1rem;
            margin-top: 1rem;
            font-size: 0.85rem;
            color: var(--text-muted);
        }}

        .meta-tag {{
            background: rgba(255, 255, 255, 0.05);
            padding: 0.25rem 0.6rem;
            border-radius: 0.35rem;
        }}

        .lang-chips {{
            display: flex;
            flex-wrap: wrap;
            gap: 0.4rem;
            margin-top: 1.5rem;
        }}

        .chip {{
            background: rgba(255, 255, 255, 0.05);
            border: 1px solid var(--card-border);
            padding: 0.25rem 0.6rem;
            border-radius: 9999px;
            font-size: 0.75rem;
            color: var(--text-muted);
        }}

        .spinner {{
            width: 20px;
            height: 20px;
            border: 3px solid rgba(255,255,255,0.3);
            border-radius: 50%;
            border-top-color: white;
            animation: spin 0.8s linear infinite;
            display: inline-block;
        }}

        @keyframes spin {{
            to {{ transform: rotate(360deg); }}
        }}
    </style>
</head>
<body>
    <div class="container">
        <header>
            <div class="badge">
                <span class="dot"></span>
                <span>{status_badge_text}</span>
            </div>
            <h1>Sarvam AI Speech to English</h1>
            <p class="subtitle">Translate spoken Indian languages (Hindi, Tamil, Telugu, Marathi, etc.) into clear English text</p>
        </header>

        <div class="grid">
            <div class="card">
                <div class="card-title">🎙️ Audio Input</div>
                
                <div class="upload-area" id="dropArea" onclick="document.getElementById('audioInput').click()">
                    <div class="upload-icon">📁</div>
                    <p id="uploadPrompt"><strong>Click to upload</strong> or drag audio file here</p>
                    <p style="font-size: 0.8rem; color: var(--text-muted); margin-top: 0.4rem;">WAV, MP3, M4A, OGG, WEBM supported</p>
                    <input type="file" id="audioInput" accept="audio/*">
                </div>

                <div class="controls">
                    <button class="btn btn-mic" id="recordBtn" onclick="toggleRecord()">
                        <span id="micIcon">🎤</span> <span id="recordText">Record Indian Speech from Microphone</span>
                    </button>

                    <button class="btn" id="translateBtn" onclick="submitTranslation()" disabled>
                        <span>✨ Translate to English Text</span>
                    </button>
                </div>

                <audio id="audioPreview" controls style="width: 100%; margin-top: 1.25rem; display: none;"></audio>
            </div>

            <div class="card">
                <div class="card-title">📝 English Translation Output</div>
                <div class="output-box" id="outputBox">
                    <button class="copy-btn" onclick="copyResult()">Copy</button>
                    <span id="placeholderText" style="color: var(--text-muted); font-style: italic;">
                        Translated English text will appear here after processing your audio...
                    </span>
                </div>

                <div class="meta-info" id="metaInfo" style="display: none;">
                    <span class="meta-tag" id="metaLang">Language: Auto-detected</span>
                    <span class="meta-tag" id="metaModel">Model: saaras:v3</span>
                </div>

                <div style="margin-top: 1.5rem;">
                    <p style="font-size: 0.85rem; color: var(--text-muted); margin-bottom: 0.5rem;">Supported Indian Languages:</p>
                    <div class="lang-chips">
                        <span class="chip">Hindi (हिन्दी)</span>
                        <span class="chip">Bengali (বাংলা)</span>
                        <span class="chip">Tamil (தமிழ்)</span>
                        <span class="chip">Telugu (తెలుగు)</span>
                        <span class="chip">Marathi (मराठी)</span>
                        <span class="chip">Gujarati (ગુજરાતી)</span>
                        <span class="chip">Kannada (ಕನ್ನಡ)</span>
                        <span class="chip">Malayalam (മലയാളം)</span>
                        <span class="chip">Punjabi (ਪੰਜਾਬੀ)</span>
                        <span class="chip">+13 More</span>
                    </div>
                </div>
            </div>
        </div>
    </div>

    <script>
        let selectedFile = null;
        let mediaRecorder = null;
        let audioChunks = [];
        let isRecording = false;

        const dropArea = document.getElementById('dropArea');
        const audioInput = document.getElementById('audioInput');
        const uploadPrompt = document.getElementById('uploadPrompt');
        const translateBtn = document.getElementById('translateBtn');
        const audioPreview = document.getElementById('audioPreview');
        const outputBox = document.getElementById('outputBox');
        const placeholderText = document.getElementById('placeholderText');
        const metaInfo = document.getElementById('metaInfo');
        const recordBtn = document.getElementById('recordBtn');
        const recordText = document.getElementById('recordText');

        ['dragenter', 'dragover', 'dragleave', 'drop'].forEach(eventName => {{
            dropArea.addEventListener(eventName, preventDefaults, false);
        }});

        function preventDefaults(e) {{
            e.preventDefault();
            e.stopPropagation();
        }}

        ['dragenter', 'dragover'].forEach(eventName => {{
            dropArea.classList.add('dragover');
        }});

        ['dragleave', 'drop'].forEach(eventName => {{
            dropArea.classList.remove('dragover');
        }});

        dropArea.addEventListener('drop', (e) => {{
            const dt = e.dataTransfer;
            const files = dt.files;
            if (files.length > 0) {{
                handleFile(files[0]);
            }}
        }});

        audioInput.addEventListener('change', (e) => {{
            if (e.target.files.length > 0) {{
                handleFile(e.target.files[0]);
            }}
        }});

        function handleFile(file) {{
            selectedFile = file;
            uploadPrompt.innerHTML = `<strong>Selected:</strong> ${{file.name}} (${{(file.size/1024/1024).toFixed(2)}} MB)`;
            translateBtn.disabled = false;
            
            const url = URL.createObjectURL(file);
            audioPreview.src = url;
            audioPreview.style.display = 'block';
        }}

        async function toggleRecord() {{
            if (!isRecording) {{
                try {{
                    const stream = await navigator.mediaDevices.getUserMedia({{ audio: true }});
                    mediaRecorder = new MediaRecorder(stream);
                    audioChunks = [];
                    
                    mediaRecorder.ondataavailable = (event) => {{
                        if (event.data.size > 0) audioChunks.push(event.data);
                    }};

                    mediaRecorder.onstop = () => {{
                        const audioBlob = new Blob(audioChunks, {{ type: 'audio/wav' }});
                        selectedFile = new File([audioBlob], "microphone_recording.wav", {{ type: 'audio/wav' }});
                        uploadPrompt.innerHTML = `<strong>Microphone Recording Ready</strong> (${{(audioBlob.size/1024).toFixed(1)}} KB)`;
                        translateBtn.disabled = false;
                        
                        const url = URL.createObjectURL(audioBlob);
                        audioPreview.src = url;
                        audioPreview.style.display = 'block';
                    }};

                    mediaRecorder.start();
                    isRecording = true;
                    recordBtn.classList.add('recording');
                    recordText.innerText = "Recording... Click to Stop";
                }} catch (err) {{
                    alert("Microphone access error: " + err.message);
                }}
            }} else {{
                mediaRecorder.stop();
                mediaRecorder.stream.getTracks().forEach(track => track.stop());
                isRecording = false;
                recordBtn.classList.remove('recording');
                recordText.innerText = "Record Indian Speech from Microphone";
            }}
        }}

        async function submitTranslation() {{
            if (!selectedFile) return;

            translateBtn.disabled = true;
            translateBtn.innerHTML = `<span class="spinner"></span> Processing audio with Sarvam AI...`;
            placeholderText.innerText = "Translating Indian speech to English text...";
            placeholderText.style.color = "#94a3b8";

            const formData = new FormData();
            formData.append("file", selectedFile);
            formData.append("model", "saaras:v3");

            try {{
                const res = await fetch("/api/translate-audio", {{
                    method: "POST",
                    body: formData
                }});

                const data = await res.json();

                if (res.ok && data.status === "success") {{
                    outputBox.innerHTML = `<button class="copy-btn" onclick="copyResult()">Copy</button><span style="color:#f8fafc">${{data.transcript}}</span>`;
                    document.getElementById('metaLang').innerText = `Detected Language: ${{data.detected_language || 'Indian Language'}}`;
                    document.getElementById('metaModel').innerText = `Model: ${{data.model_used || 'saaras:v3'}}`;
                    metaInfo.style.display = 'flex';
                }} else {{
                    const err = data.detail || data.message || "Failed to translate audio.";
                    outputBox.innerHTML = `<button class="copy-btn" onclick="copyResult()">Copy</button><span style="color:#f43f5e">❌ Error: ${{err}}</span>`;
                }}
            }} catch (err) {{
                outputBox.innerHTML = `<button class="copy-btn" onclick="copyResult()">Copy</button><span style="color:#f43f5e">❌ Connection Error: ${{err.message}}</span>`;
            }} finally {{
                translateBtn.disabled = false;
                translateBtn.innerHTML = `✨ Translate to English Text`;
            }}
        }}

        function copyResult() {{
            const text = outputBox.innerText.replace('Copy', '').trim();
            if (text && !text.startsWith('Translated English text')) {{
                navigator.clipboard.writeText(text);
                alert("English transcript copied to clipboard!");
            }}
        }}
    </script>
</body>
</html>
"""
        return HTMLResponse(content=html_content)


def main():
    parser = argparse.ArgumentParser(
        description="Sarvam AI Speech-to-English Backend & CLI Tool"
    )
    parser.add_argument(
        "--file", "-f",
        type=str,
        help="Path to an Indian speech audio file to translate into English text."
    )
    parser.add_argument(
        "--model", "-m",
        type=str,
        default="saaras:v3",
        help="Sarvam AI model version (default: saaras:v3)"
    )
    parser.add_argument(
        "--prompt", "-p",
        type=str,
        default=None,
        help="Optional prompt or vocabulary hint for translation context."
    )
    parser.add_argument(
        "--serve", "-s",
        action="store_true",
        help="Run as a FastAPI backend web server."
    )
    parser.add_argument(
        "--host",
        type=str,
        default=os.getenv("HOST", "0.0.0.0"),
        help="Server host address (default: 0.0.0.0)"
    )
    parser.add_argument(
        "--port",
        type=int,
        default=int(os.getenv("PORT", 8000)),
        help="Server port number (default: 8000)"
    )

    args = parser.parse_args()

    if args.file:
        translator = SarvamSpeechTranslator()
        print(f"\n--- Sarvam AI Speech-to-English Translator ---")
        print(f"File: {args.file}")
        print(f"Model: {args.model}")
        
        try:
            result = translator.translate_speech(
                file_path=args.file,
                model=args.model,
                prompt=args.prompt
            )
            print("\n✅ Translation Successful!")
            print(f"Detected Language : {result.get('detected_language')}")
            print(f"English Transcript : {result.get('transcript')}\n")
        except Exception as e:
            print(f"\n❌ Error during translation: {e}\n")
            sys.exit(1)

    else:
        if not FASTAPI_AVAILABLE:
            print("FastAPI / Uvicorn is required for web server mode.")
            print("Please install requirements: pip install -r requirements.txt")
            sys.exit(1)

        import uvicorn
        print(f"\n🚀 Starting Sarvam AI Speech-to-English Backend Server...")
        print(f"📍 Server running at: http://{args.host}:{args.port}")
        print(f"📖 Interactive API Docs available at: http://{args.host}:{args.port}/docs\n")
        
        uvicorn.run(app, host=args.host, port=args.port)


if __name__ == "__main__":
    main()
