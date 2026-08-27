# 🎙️ Sarvam AI Indian Speech-to-English Translator Backend

[![Python Version](https://img.shields.io/badge/python-3.8%2B-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.100%2B-009688.svg)](https://fastapi.tiangolo.com/)
[![Sarvam AI](https://img.shields.io/badge/Powered%20By-Sarvam%20AI-6366f1.svg)](https://sarvam.ai/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

A production-ready Python backend and REST API engine powered by **Sarvam AI (`saaras:v3`)** to transcribe and translate spoken audio in **any Indian language** directly into clear English text.

---

## ✨ Features

- 🇮🇳 **Multi-Lingual Support**: Translates speech spoken in 22+ official Indian languages into English.
- ⚡ **FastAPI REST Service**: Production-grade async backend API endpoints with CORS enabled.
- 🎙️ **Embedded Web Application**: Built-in glassmorphism UI supporting live microphone recording and audio file drag-and-drop.
- 💻 **CLI Utility**: Command-line tool for local file transcription and automated scripts.
- 🔑 **Dynamic Key Management**: Automatically reloads `.env` configuration without requiring server restarts.

---

## 🗣️ Supported Languages

The backend automatically detects and translates speech from:

| Language | Script / Native | Language Code |
| :--- | :--- | :--- |
| **Hindi** | हिन्दी | `hi-IN` |
| **Bengali** | বাংলা | `bn-IN` |
| **Tamil** | தமிழ் | `ta-IN` |
| **Telugu** | తెలుగు | `te-IN` |
| **Marathi** | मराठी | `mr-IN` |
| **Gujarati** | ગુજરાતી | `gu-IN` |
| **Kannada** | ಕನ್ನಡ | `kn-IN` |
| **Malayalam** | മലയാളം | `ml-IN` |
| **Punjabi** | ਪੰਜਾਬੀ | `pa-IN` |
| **Odia** | ଓଡ଼ିଆ | `or-IN` |
| **Assamese** | অসমীয়া | `as-IN` |
| **Urdu / Kashmiri / Nepali / Konkani / Dogri / Sindhi / Manipuri / Bodo / Sanskrit / Maithili / Santali** |

---

## 🚀 Quick Start

### 1. Clone the Repository
```bash
git clone https://github.com/your-username/sarvam-speech-to-english.git
cd sarvam-speech-to-english
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Setup Environment Variables
Copy `.env.example` to `.env`:
```bash
cp .env.example .env
```
Open `.env` and add your **Sarvam AI API Subscription Key** (get one free at [dashboard.sarvam.ai](https://dashboard.sarvam.ai/)):
```env
SARVAM_API_KEY=sk_your_actual_sarvam_api_key
HOST=0.0.0.0
PORT=8000
```

---

## 💻 Usage

### Option A: Run as Backend Web Server & UI
```bash
python main.py --serve --port 8000
```
- **Web App UI**: Open [http://localhost:8000](http://localhost:8000)
- **Interactive OpenAPI Specs**: Open [http://localhost:8000/docs](http://localhost:8000/docs)

### Option B: Run via CLI
```bash
python main.py --file /path/to/speech.wav
```

---

## 📡 API Endpoints

### 1. Translate Audio
`POST /api/translate-audio`

**Request**: `multipart/form-data`
- `file`: Audio file (`.wav`, `.mp3`, `.m4a`, `.ogg`, `.flac`, `.webm`)
- `model`: (Optional) `saaras:v3` (default)
- `prompt`: (Optional) Context vocabulary prompt

**Response**:
```json
{
  "status": "success",
  "transcript": "Hello, how are you today?",
  "detected_language": "Hindi",
  "detected_language_code": "hi-IN",
  "model_used": "saaras:v3",
  "file_name": "sample.wav",
  "file_size_bytes": 1048576
}
```

### 2. Supported Languages
`GET /api/languages`

### 3. Health Check
`GET /health`

---

## 🛡️ License

Distributed under the MIT License. See `LICENSE` for details.
