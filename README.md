# Jarvis – Embedded Linux Voice Assistant

A Python-based voice assistant designed for embedded Linux, combining local wake-word detection, speech recognition, command processing, and spoken responses.

## Problem & Solution

- **Problem:** Embedded Linux voice assistants require reliable coordination between microphone capture, wake-word detection, speech recognition, and audio playback.
- **Approach:** Jarvis combines OpenWakeWord, SoundDevice, Whisper.cpp, and Speech Dispatcher to create a local voice interaction pipeline.
- **Outcome:** The assistant detects its wake word, records spoken commands, transcribes speech, generates responses, and plays them through the audio output device.

## Architecture

```mermaid
flowchart TD
    User[User speaks] --> Mic[Microphone]
    Mic --> Capture[SoundDevice / PortAudio]
    Capture --> Resample[Audio resampling]
    Resample --> Wake[OpenWakeWord]
    Wake -->|Hey Jarvis detected| Listen[Command recording]
    Listen --> VAD[Silence detection]
    VAD --> WAV[Temporary WAV audio]
    WAV --> Whisper[Whisper.cpp]
    Whisper --> Transcript[Recognized text]
    Transcript --> Router[Command processing]
    Router --> Responses[responses.py]
    Responses --> TTS[Speech Dispatcher / eSpeak NG]
    TTS --> Audio[PipeWire / ALSA]
    Audio --> Speaker[Speaker]
```
### Architecture Notes

- **Audio capture:** SoundDevice captures microphone input.
- **Wake-word detection:** OpenWakeWord listens for the Hey Jarvis activation phrase.
- **Speech processing:** Audio is recorded, processed, and transcribed using Whisper.cpp.
- **Command handling:** `responses.py` interprets recognized commands.
- **Voice output:** Speech Dispatcher and eSpeak NG generate spoken responses.

The application uses separate configuration and response modules to keep its main workflow organized.

## Features

- Local Hey Jarvis wake-word detection.
- Microphone capture using SoundDevice.
- Audio resampling from 44.1 kHz to 16 kHz.
- Voice activity and silence detection.
- Command recording with pre-roll audio.
- Speech recognition using Whisper.cpp.
- Centralized application configuration.
- Separate command response handling.
- Spoken responses using Speech Dispatcher and eSpeak NG.
- Time and date responses.
- Audio callback overflow monitoring.
- Audio queue-drop diagnostics.
- Automated configuration and response tests.

## Technologies

| Technology | Purpose |
|---|---|
| Python 3.13 | Application logic |
| Debian 13 ARM64 | Target Linux environment |
| OpenWakeWord | Wake-word detection |
| Whisper.cpp | Speech recognition |
| SoundDevice | Microphone capture |
| PortAudio | Audio input interface |
| NumPy | Audio processing |
| SciPy | Audio resampling |
| Speech Dispatcher | Text-to-speech interface |
| eSpeak NG | Speech synthesis |
| PipeWire | Audio server |
| ALSA | Linux audio interface |
| pytest | Automated testing |

## Project Structure

```text
jarvis-embedded-linux-voice-assistant/
├── config.py
├── jarvis-assistant.py
├── responses.py
├── wake-word-detection.py
├── voice-detection-working.py
├── tests/
│   ├── test_config.py
│   └── test_responses.py
├── README.md
└── .gitignore
```

### Main Modules

- **jarvis-assistant.py:** Main assistant application, microphone capture, wake-word detection, recording, and transcription workflow.
- **config.py:** Central configuration for audio, recording, Whisper.cpp, and OpenWakeWord.
- **responses.py:** Handles recognized commands and generates spoken responses.
- **wake-word-detection.py:** Standalone wake-word detection script.
- **voice-detection-working.py:** Standalone voice activity detection test.
- **tests/:** Automated tests for configuration and command response handling.

## Requirements

- Debian-based Linux ARM64 environment (development and testing).
- Python 3.13 or compatible version.
- Microphone and speaker.
- OpenWakeWord with the Hey Jarvis model.
- Whisper.cpp executable and English model.
- Speech Dispatcher and eSpeak NG.
- PipeWire or a compatible audio backend.

## Installation

Clone the repository:

```bash
git clone https://github.com/umararshad0/jarvis-embedded-linux-voice-assistant.git
cd jarvis-embedded-linux-voice-assistant
```

Create and activate a virtual environment:

```bash
python3 -m venv ~/audio-venv
source ~/audio-venv/bin/activate
```

Install Python dependencies:

```bash
pip install numpy scipy sounddevice openwakeword
```

Install Linux audio dependencies:

```bash
sudo apt install speech-dispatcher speech-dispatcher-espeak-ng pipewire pipewire-pulse wireplumber alsa-utils libportaudio2
```

Install and configure Whisper.cpp separately.

## Configuration

Edit `config.py` to match your environment.

Important settings:

| Setting | Description |
|---|---|
| `DEVICE` | Microphone device index |
| `CAPTURE_RATE` | Audio capture sample rate |
| `MODEL_RATE` | Wake-word model sample rate |
| `WHISPER_CLI` | Whisper.cpp executable path |
| `WHISPER_MODEL` | Whisper model path |
| `MODEL_PATH` | OpenWakeWord model path |

The default paths are specific to the development environment. Update them before running the application.

## Running the Assistant

Start the application:

```bash
python jarvis-assistant.py
```

Say "Hey Jarvis" to activate the assistant.

Press `Ctrl+C` to stop it.

## Running Automated Tests

Install pytest:

```bash
pip install pytest
```

Run the test suite:

```bash
python3 -m pytest tests/ -v
```

The automated tests cover configuration validation and command response handling.

## Standalone Audio Tests

Run the standalone scripts:

```bash
python wake-word-detection.py
python voice-detection-working.py
```

## Project Status

The application has been tested in a Debian 13 ARM64 virtual machine using UTM/QEMU.

Implemented and tested components include:

- Wake-word detection.
- Microphone capture and audio processing.
- Whisper.cpp transcription integration.
- Speech Dispatcher/eSpeak NG spoken responses.
- Repeated assistant interaction cycles.
- Automated configuration and response tests.

Physical Rockchip RK3562 hardware validation is still pending.

## Limitations

- Command responses are based on predefined commands.
- Live weather information and general conversational responses are not implemented.
- The current Whisper model is English-focused.
- Microphone device indices depend on the hardware environment.
- Physical RK3562 compatibility has not yet been confirmed.

## Planned Improvements

- Validate operation on physical Rockchip hardware.
- Improve wake-word sensitivity.
- Expand command recognition and responses.
- Perform longer stability tests.
- Optimize CPU and memory usage.
- Add automatic startup support.

## Author

**Umar Arshad**

GitHub: https://github.com/umararshad0
