# Jarvis – Embedded Linux Voice Assistant

## Overview
A Python voice assistant running on Debian 13 ARM64.

## Features
- Hey Jarvis wake-word detection
- Microphone audio capture
- Voice activity and silence detection
- Speech-to-text using Whisper.cpp
- Spoken responses using Speech Dispatcher
- Basic conversational commands
- Time and date responses

## Technologies
- Python 3.13
- Debian Linux 13 ARM64
- OpenWakeWord
- Whisper.cpp
- NumPy
- SoundDevice
- SciPy

## Run
source ~/audio-venv/bin/activate
python ~/jarvis-assistant.py

Say "Hey Jarvis" followed by your command.
Press Ctrl+C to exit.

## Status
Wake-word detection, microphone capture, speech recognition, and spoken responses are integrated. Further command testing remains.
