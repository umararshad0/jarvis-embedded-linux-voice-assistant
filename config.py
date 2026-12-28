"""Central configuration for Jarvis Voice Assistant."""

import os

# Audio configuration
CAPTURE_RATE = 44100
MODEL_RATE = 16000
CAPTURE_BLOCK = 8820
FRAME_SIZE = 1280
DEVICE = 6
THRESHOLD = 0.20
GAIN = 2.0
COOLDOWN_SECONDS = 3.0

# Recording configuration
MAX_COMMAND_SECONDS = 10
SILENCE_SECONDS = 2.0
MIN_COMMAND_SECONDS = 0.5
SILENCE_THRESHOLD = 35
PRE_ROLL_SECONDS = 0.5

# Whisper configuration
WHISPER_CLI = os.environ.get("JARVIS_WHISPER_CLI", "/home/umar/whisper.cpp/build/bin/whisper-cli")
WHISPER_MODEL = os.environ.get("JARVIS_WHISPER_MODEL", "/home/umar/whisper.cpp/models/ggml-base.en.bin")

# OpenWakeWord model configuration
MODEL_PATH = os.environ.get("JARVIS_MODEL_PATH", (
    "/home/umar/audio-venv/lib/python3.13/"
    "site-packages/openwakeword/resources/models/"
    "hey_jarvis_v0.1.onnx"
))
