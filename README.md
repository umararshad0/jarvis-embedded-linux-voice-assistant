# Jarvis — Embedded Linux Voice Assistant

A Python-based voice assistant designed for embedded Linux environments, integrating local wake-word detection, microphone capture, speech recognition, command processing, and text-to-speech output.

## Problem Statement

Building a voice assistant for embedded Linux requires coordinating several independent components, including microphone input, audio processing, wake-word detection, speech recognition, command interpretation, and audio playback.

These components must work together reliably despite differences in audio devices, sample rates, processing requirements, and Linux audio backends.

## Solution

Jarvis implements a modular voice interaction pipeline using OpenWakeWord, SoundDevice, Whisper.cpp, and Speech Dispatcher.

The application continuously monitors microphone input for its activation phrase. When "Hey Jarvis" is detected, it records the user's command, processes the audio, transcribes the speech, routes the recognized text to the response handler, and generates a spoken response.

The implementation separates configuration, command handling, and the main audio workflow to keep the application maintainable and easier to extend.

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

### Architecture Components

| Component | Responsibility |
|---|---|
| SoundDevice / PortAudio | Captures microphone audio |
| Audio processing | Resamples audio from 44.1 kHz to 16 kHz |
| OpenWakeWord | Detects the "Hey Jarvis" activation phrase |
| Command recording | Captures the user's spoken command |
| Silence detection | Determines when command recording should stop |
| Whisper.cpp | Converts recorded speech into text |
| Command router | Passes recognized text to the response handler |
| `responses.py` | Interprets commands and generates responses |
| Speech Dispatcher / eSpeak NG | Converts response text into speech |
| PipeWire / ALSA | Provides the Linux audio output path |

## Features

### Voice Activation and Audio Capture

- Local "Hey Jarvis" wake-word detection.
- Microphone capture through SoundDevice and PortAudio.
- Audio resampling from 44.1 kHz to 16 kHz.
- Voice activity and silence detection.
- Command recording with pre-roll audio.
- Audio callback overflow monitoring.
- Audio queue-drop diagnostics.

### Speech Recognition

- Whisper.cpp integration for speech-to-text processing.
- Temporary WAV audio generation.
- Recognized text passed to the command-processing module.

### Command Processing and Voice Output

- Centralized command response handling.
- Separate response module.
- Time and date responses.
- Spoken output through Speech Dispatcher and eSpeak NG.
- Repeated voice interaction cycles.

### Configuration and Testing

- Centralized application configuration.
- Configurable audio devices and sample rates.
- Configurable Whisper.cpp executable and model paths.
- Automated configuration and response tests.

## Screenshots

### Project setup
| Environment | Project structure |
|---|---|
| ![Project environment](screenshots/01-jarvis-project-environment.png) | ![Project structure](screenshots/02-jarvis-project-structure.png) |

### Code
| Configuration | Core assistant |
|---|---|
| ![Configuration](screenshots/03-jarvis-configuration.png) | ![Core assistant](screenshots/04-jarvis-core-assistant.png) |

| Voice detection | Wake-word detection |
|---|---|
| ![Voice detection](screenshots/05-jarvis-voice-detection.png) | ![Wake-word detection](screenshots/06-jarvis-wake-word-detection.png) |

| Response engine | Dependency verification |
|---|---|
| ![Response engine](screenshots/07-jarvis-response-engine.png) | ![Dependency verification](screenshots/10-jarvis-dependency-verification.png) |

### Testing
| Automated tests | Test results |
|---|---|
| ![Automated tests](screenshots/08-jarvis-automated-tests.png) | ![Test results](screenshots/09-jarvis-test-results.png) |

| Git version control | "Hey Jarvis" command test |
|---|---|
| ![Git version control](screenshots/11-jarvis-git-version-control.png) | ![Hey Jarvis command test](screenshots/12-hey-jarvis-command-test.png) |

## Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.13 | Application logic |
| Debian 13 ARM64 | Development and testing environment |
| OpenWakeWord | Local wake-word detection |
| Whisper.cpp | Speech recognition |
| SoundDevice | Microphone capture |
| PortAudio | Audio input interface |
| NumPy | Audio processing |
| SciPy | Audio resampling |
| Speech Dispatcher | Text-to-speech interface |
| eSpeak NG | Speech synthesis |
| PipeWire | Linux audio server |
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
├── screenshots/
├── tests/
│   ├── test_config.py
│   └── test_responses.py
├── README.md
└── .gitignore
```

### Application Modules

**`jarvis-assistant.py`**

Main application entry point. Coordinates microphone capture, wake-word detection, command recording, audio processing, and Whisper.cpp transcription.

**`config.py`**

Centralizes application configuration, including audio settings, recording parameters, Whisper.cpp paths, and OpenWakeWord model configuration.

**`responses.py`**

Handles recognized commands and generates the corresponding response text for speech output.

**`wake-word-detection.py`**

Standalone script for testing wake-word detection independently of the complete assistant workflow.

**`voice-detection-working.py`**

Standalone audio and voice activity detection test script.

**`tests/`**

Contains automated tests covering configuration validation and command response handling.

## Requirements

- Debian-based Linux ARM64 environment
- Python 3.13 or compatible version
- Microphone and speaker
- OpenWakeWord and the configured Hey Jarvis model
- Whisper.cpp executable and English speech recognition model
- Speech Dispatcher
- eSpeak NG
- PipeWire or a compatible Linux audio backend

## Installation

### 1. Clone the Repository

```bash
git clone https://github.com/umararshad0/jarvis-embedded-linux-voice-assistant.git
cd jarvis-embedded-linux-voice-assistant
```

### 2. Create a Virtual Environment

```bash
python3 -m venv ~/audio-venv
source ~/audio-venv/bin/activate
```

### 3. Install Python Dependencies

```bash
pip install numpy scipy sounddevice openwakeword
```

Install pytest for automated testing:

```bash
pip install pytest
```

### 4. Install Linux Audio Dependencies

```bash
sudo apt update
sudo apt install speech-dispatcher speech-dispatcher-espeak-ng pipewire pipewire-pulse wireplumber alsa-utils libportaudio2
```

### 5. Configure Whisper.cpp

Install and build Whisper.cpp separately.

Download an appropriate English speech recognition model and configure the executable and model paths in `config.py`.

The Whisper.cpp installation and model files are managed separately from the Python dependencies.

## Configuration

Update `config.py` to match the target Linux environment.

| Setting | Description |
|---|---|
| `DEVICE` | Microphone device index |
| `CAPTURE_RATE` | Audio capture sample rate |
| `MODEL_RATE` | Wake-word model sample rate |
| `WHISPER_CLI` | Whisper.cpp executable path |
| `WHISPER_MODEL` | Whisper speech recognition model path |
| `MODEL_PATH` | OpenWakeWord model path |

The default paths are specific to the development environment. Review and update them before running the assistant on another machine.

## Running the Assistant

Activate the virtual environment:

```bash
source ~/audio-venv/bin/activate
```

Start Jarvis:

```bash
python jarvis-assistant.py
```

Once the application starts, say:

```text
Hey Jarvis
```

The assistant detects the activation phrase, records the command, transcribes the speech, processes the recognized text, and generates a spoken response.

Press `Ctrl+C` to stop the application.

## Standalone Audio Tests

The audio components can be tested independently.

Run the wake-word detection script:

```bash
python wake-word-detection.py
```

Run the voice detection script:

```bash
python voice-detection-working.py
```

These scripts help isolate audio input and detection behavior when troubleshooting the complete assistant.

## Automated Testing

Run the test suite:

```bash
python3 -m pytest tests/ -v
```

The automated tests cover:

- Configuration validation
- Command response handling

These tests validate the corresponding application modules; they do not replace end-to-end testing with a physical microphone, speaker, and target hardware.

## Automatic Startup with systemd

Jarvis supports automatic startup through a systemd user service on Debian-based Linux systems.

### Install the service

Make sure the project and Python virtual environment are installed in the expected locations:

- Project: `~/jarvis-embedded-linux-voice-assistant`
- Virtual environment: `~/audio-venv`

Create the systemd user service directory:

```bash
mkdir -p ~/.config/systemd/user
```

Copy the service file:

```bash
cp systemd/jarvis.service ~/.config/systemd/user/
```

Reload the systemd user manager:

```bash
systemctl --user daemon-reload
```

Enable and start Jarvis:

```bash
systemctl --user enable --now jarvis.service
```

### Manage the service

Check service status:

```bash
systemctl --user status jarvis.service
```

Stop Jarvis:

```bash
systemctl --user stop jarvis.service
```

Restart Jarvis:

```bash
systemctl --user restart jarvis.service
```

Disable automatic startup:

```bash
systemctl --user disable jarvis.service
```

View application logs:

```bash
journalctl --user -u jarvis.service -f
```

### Start automatically after system boot

To allow the user service manager to start without an interactive login, enable lingering:

```bash
sudo loginctl enable-linger "$USER"
```

### Notes

- The service runs under the normal Linux user account to support user-session audio access.
- PipeWire, the microphone, and the speaker must be available for audio operation.
- Whisper.cpp and OpenWakeWord model paths are configured through environment variables in the service file.
- Audio device configuration may need adjustment for different hardware.
- Automatic startup must be validated on the target Rockchip RK3562 device before it can be considered hardware-tested.


## Project Status

**VM validation: completed** | **Physical hardware validation: pending**

The application has been tested in a Debian 13 ARM64 virtual machine using UTM/QEMU.

### Implemented and Tested

- Local wake-word detection
- Microphone capture and audio processing
- Audio resampling
- Whisper.cpp transcription integration
- Speech Dispatcher and eSpeak NG spoken responses
- Repeated assistant interaction cycles
- Automated configuration tests
- Automated command response tests

### Hardware Validation

Physical validation on Rockchip RK3562 hardware is still pending.

The virtual machine results demonstrate operation in the Debian ARM64 software environment, but they do not establish full compatibility or performance on the physical RK3562 platform.

## Limitations

- Command responses are based on predefined commands.
- Live weather information and general conversational responses are not implemented.
- The current Whisper model is English-focused.
- Microphone device indices depend on the hardware environment.
- Memory and CPU optimization for the physical target remain to be evaluated.
- Physical RK3562 compatibility has not yet been confirmed.

## Future Improvements

- Validate the application on physical Rockchip RK3562 hardware.
- Improve wake-word detection sensitivity.
- Expand command recognition and response handling.
- Perform extended stability and reliability tests.
- Optimize CPU and memory consumption.
- Add automatic application startup support.
- Improve audio device detection and configuration.
- Expand language support.

## Project Outcome

Jarvis integrates wake-word detection, audio capture, speech recognition, command processing, and spoken responses into a modular embedded Linux voice assistant.

The project establishes a complete local voice interaction pipeline and provides a foundation for further hardware validation, performance optimization, and additional voice-controlled functionality.

## Author

**Umar Arshad**

[GitHub](https://github.com/umararshad0)

## Path overrides

Set `JARVIS_WHISPER_CLI`, `JARVIS_WHISPER_MODEL` or `JARVIS_MODEL_PATH` to use different file locations without editing `config.py`.
