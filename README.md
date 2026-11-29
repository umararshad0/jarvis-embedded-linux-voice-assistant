# Jarvis – Embedded Linux Voice Assistant

A Python-based voice assistant designed for embedded Linux, combining local wake-word detection, speech recognition, and spoken responses.

## Problem & Solution

- **Problem:** Embedded Linux voice assistants require reliable coordination between microphone capture, wake-word detection, speech recognition, and audio playback.
- **Approach:** Jarvis combines OpenWakeWord, SoundDevice, Whisper.cpp, and Speech Dispatcher to create a local voice interaction pipeline.
- **Outcome:** The assistant can detect its wake word, capture spoken commands, transcribe speech, respond to supported commands, and play spoken responses.

## Screenshots

Screenshots will be added after the physical Rockchip RK3562 hardware validation.

## Architecture Diagram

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
    Router --> Response[Response generation]
    Response --> TTS[Speech Dispatcher / eSpeak NG]
    TTS --> Audio[PipeWire / ALSA]
    Audio --> Speaker[Speaker]
```

### Architecture Notes

1. **Audio capture:** SoundDevice captures microphone audio through PortAudio.
2. **Wake-word detection:** OpenWakeWord processes audio to detect the Hey Jarvis wake word.
3. **Audio processing:** Audio is resampled to the format required by the wake-word model and speech recognition pipeline.
4. **Command recording:** The assistant records the user's command and uses silence detection to determine when speech has finished.
5. **Speech recognition:** Whisper.cpp converts recorded audio into text.
6. **Command processing:** The assistant matches recognized text against supported commands.
7. **Text-to-speech:** Speech Dispatcher with eSpeak NG generates spoken responses.
8. **Audio playback:** PipeWire and ALSA deliver the generated speech to the audio output device.

## Project Details

### Features

- Local Hey Jarvis wake-word detection.
- Microphone capture using SoundDevice.
- Audio resampling from 44.1 kHz to 16 kHz.
- Voice activity and silence detection.
- Command recording with pre-roll audio.
- Speech recognition using Whisper.cpp.
- Local command processing.
- Spoken responses using Speech Dispatcher and eSpeak NG.
- Time and date responses.
- Audio callback overflow monitoring.
- Python audio queue drop diagnostics in the standalone wake-word detector.

### Technologies

| Technology | Purpose |
|---|---|
| Python 3.13 | Application logic |
| Debian 13 ARM64 | Linux environment |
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

### Project Structure

```text
jarvis-embedded-linux-voice-assistant/
├── jarvis-assistant.py
├── wake-word-detection.py
├── voice-detection-working.py
├── README.md
└── .gitignore
```

### Requirements

- Debian-based Linux environment.
- Python 3.13.
- Working microphone and audio output.
- OpenWakeWord and its Hey Jarvis model.
- Whisper.cpp executable and speech recognition model.
- Speech Dispatcher with the eSpeak NG output module.
- PipeWire or a compatible audio backend.
- SoundDevice, NumPy, and SciPy Python packages.

### Run Locally

Clone the repository:

```bash
git clone https://github.com/umararshad0/jarvis-embedded-linux-voice-assistant.git
cd jarvis-embedded-linux-voice-assistant
```

Create and activate a Python virtual environment:

```bash
python3 -m venv ~/audio-venv
source ~/audio-venv/bin/activate
```

Install the Python dependencies:

```bash
pip install numpy scipy sounddevice openwakeword
```

Install the required Linux audio packages if they are not already installed:

```bash
sudo apt install speech-dispatcher speech-dispatcher-espeak-ng pipewire pipewire-pulse wireplumber alsa-utils libportaudio2
```

Install and configure Whisper.cpp separately, including its executable and speech recognition model.

Before running, verify the paths and microphone device index configured in `jarvis-assistant.py`:

- `WHISPER_CLI`
- `WHISPER_MODEL`
- `MODEL_PATH`
- `DEVICE`

Start the assistant:

```bash
source ~/audio-venv/bin/activate
python jarvis-assistant.py
```

Say:

```text
Hey Jarvis
```

Then speak your command. The assistant records until silence is detected and processes the command.

Press `Ctrl+C` to exit.

### Standalone Audio Tests

Run the wake-word detector independently:

```bash
python wake-word-detection.py
```

Run the voice activity detection test:

```bash
python voice-detection-working.py
```

These scripts are useful for investigating microphone capture, audio levels, wake-word scores, and audio processing behavior.

### Current Project Status

- Wake-word detection successfully tested in the Debian 13 ARM64 VM.
- Microphone capture and speech transcription successfully tested.
- Speech Dispatcher and eSpeak NG playback confirmed working.
- PipeWire-to-ALSA playback verified.
- Smooth spoken responses confirmed during VM testing.
- Multiple assistant interaction cycles completed.
- Python syntax checks passed.
- Audio overflow monitoring and queue-drop diagnostics implemented.

**Hardware validation is pending.** The current successful tests were performed in an ARM64 virtual machine under UTM/QEMU, not on the physical Rockchip RK3562 board.

### Planned Improvements

- Validate microphone and speaker operation on the physical RK3562 board.
- Tune wake-word sensitivity for the actual microphone.
- Improve command recognition and response handling.
- Expand conversational command capabilities.
- Perform extended audio stability testing.
- Optimize CPU and memory usage for embedded hardware.
- Configure automatic startup on system boot.

### Limitations

- The current command processor supports a limited set of predefined commands.
- Live weather and general-purpose conversational responses are not implemented.
- The Whisper model currently configured is an English model.
- Audio device indices and hardware-specific settings may differ between systems.
- Physical RK3562 compatibility has not yet been established.

## Author

**Umar Arshad**

GitHub: https://github.com/umararshad0
