#!/usr/bin/env python3
"""
Sarvam AI Indian Speech-to-English Text Backend Engine & API Server
-------------------------------------------------------------------
This file wraps main.py to allow running via 'python "speech to text.py"'.
"""

from main import (
    SarvamSpeechTranslator,
    SUPPORTED_INDIAN_LANGUAGES,
    app,
    main
)

if __name__ == "__main__":
    main()
