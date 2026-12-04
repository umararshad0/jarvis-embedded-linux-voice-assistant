from collections import deque
import logging
import shutil
import sounddevice as sd
import numpy as np
import queue
import threading
import time
import datetime
import subprocess
import tempfile
import os

from scipy.signal import resample_poly
from scipy.io.wavfile import write
from openwakeword.model import Model


from config import (
    CAPTURE_RATE,
    MODEL_RATE,
    CAPTURE_BLOCK,
    FRAME_SIZE,
    DEVICE,
    THRESHOLD,
    GAIN,
    COOLDOWN_SECONDS,
    MAX_COMMAND_SECONDS,
    SILENCE_SECONDS,
    MIN_COMMAND_SECONDS,
    SILENCE_THRESHOLD,
    PRE_ROLL_SECONDS,
    WHISPER_CLI,
    WHISPER_MODEL,
    MODEL_PATH,
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)

logger = logging.getLogger(__name__)


def validate_dependencies():
    """Check required files and executables before starting Jarvis."""

    required_files = {
        "Wake-word model": MODEL_PATH,
        "Whisper executable": WHISPER_CLI,
        "Whisper model": WHISPER_MODEL,
    }

    missing_files = []

    for name, path in required_files.items():
        if not os.path.isfile(path):
            missing_files.append(f"{name}: {path}")

    required_commands = ["spd-say"]

    missing_commands = [
        command
        for command in required_commands
        if shutil.which(command) is None
    ]

    if missing_files or missing_commands:
        logger.error("Jarvis startup failed: missing dependencies.")

        for item in missing_files:
            logger.error("Missing file: %s", item)

        for command in missing_commands:
            logger.error("Missing command: %s", command)

        logger.error("Please install or configure the missing dependencies.")
        return False

    logger.info("Dependency validation passed.")
    return True

# Shared resources
audio_queue = queue.Queue(maxsize=20)
stop_event = threading.Event()
listening_for_command = threading.Event()

overflow_count = 0
command_thread = None


# Validate dependencies before loading the model

if not validate_dependencies():
    raise SystemExit(1)

# Load wake-word model

logger.info("Loading Hey Jarvis model...")

try:
    model = Model(
        wakeword_model_paths=[MODEL_PATH]
    )
except Exception as error:
    logger.exception("Failed to load wake-word model.")
    raise SystemExit(1)

logger.info("Wake-word model loaded!")


def respond_to_command(command):

    text = command.lower().strip()

    if any(word in text for word in ["hello", "hi jarvis", "hey jarvis"]):
        response = "Hello! How can I help you?"

    elif "how are you" in text:
        response = "I'm doing great. Thanks for asking!"

    elif "your name" in text or "who are you" in text:
        response = "I am Jarvis, your personal assistant."

    elif "time" in text:
        response = "The time is " + datetime.datetime.now().strftime("%I:%M %p")

    elif "weather" in text:
        response = "I cannot check live weather yet."

    elif "date" in text or "today" in text:
        response = "Today is " + datetime.datetime.now().strftime("%A, %B %d, %Y")

    elif any(phrase in text for phrase in ["working perfectly", "working fine", "working great", "you are working"]):
        response = "Thank you! I'm glad I could help."

    elif any(phrase in text for phrase in ["listen to my voice", "can you hear me", "hear my voice"]):
        response = "Yes, I can hear you clearly. Your microphone and speech recognition are working."

    elif any(phrase in text for phrase in ["anything you would like to say", "anything you would like to say to me", "anything to say to me", "anything you want to say", "is there anything to say", "say something to me"]):
        response = "I would like to remind you that every great project starts with one small step. Keep learning and building!"

    elif "help" in text:
        response = "You can ask me the time, date, weather, or say hello."

    else:
        response = "Sorry, I don't know how to answer that yet."

    print("\nJarvis:", response)
    subprocess.run(["spd-say", response], check=False, timeout=20)


def transcribe_command():

    global overflow_count

    print("\nJarvis: Listening... Speak now.")

    temp_path = None

    try:

        pre_roll_blocks = max(1, int(PRE_ROLL_SECONDS * MODEL_RATE / 1600))
        pre_roll = deque(maxlen=pre_roll_blocks)
        chunks = []
        start_time = time.monotonic()
        last_speech_time = start_time
        speech_started = False

        with sd.InputStream(
            device=DEVICE,
            samplerate=MODEL_RATE,
            channels=1,
            dtype="int16",
            blocksize=1600,
            latency="high"
        ) as stream:

            while not stop_event.is_set():

                audio, overflowed = stream.read(1600)

                if overflowed:
                    overflow_count += 1
                    logger.warning("Audio input overflow detected.")
                audio = audio.flatten()
                if not speech_started:
                    pre_roll.append(audio.copy())
                else:
                    chunks.append(audio.copy())

                rms = float(
                    np.sqrt(
                        np.mean(audio.astype(np.float32) ** 2)
                    )
                )

                current_time = time.monotonic()
                elapsed = current_time - start_time

                print(f"\rMic level: {rms:.0f}  ", end="", flush=True)
                if rms >= SILENCE_THRESHOLD:

                    if not speech_started:
                        chunks.extend(pre_roll)
                        pre_roll.clear()
                    speech_started = True
                    last_speech_time = current_time

                if speech_started:

                    silence_duration = (
                        current_time - last_speech_time
                    )

                    if (
                        elapsed >= MIN_COMMAND_SECONDS
                        and silence_duration >= SILENCE_SECONDS
                    ):
                        break

                if elapsed >= MAX_COMMAND_SECONDS:
                    break

        if not speech_started:
            print("Jarvis: I didn't hear a command.")
            return

        command_audio = np.concatenate(chunks)

        with tempfile.NamedTemporaryFile(
            suffix=".wav",
            delete=False
        ) as temp_file:

            temp_path = temp_file.name

        write(temp_path, MODEL_RATE, command_audio)

        print("Jarvis: Processing your speech...")

        result = subprocess.run(
            [
                WHISPER_CLI,
                "-m", WHISPER_MODEL,
                "-f", temp_path,
                "-t", "4",
                "-nt",
                "-np"
            ],
            capture_output=True,
            text=True,
            timeout=30
        )


        if result.returncode == 0:
            transcript = result.stdout.strip()

            print("\nYou said:")
            print(transcript if transcript else "[No transcription]")

            normalized = transcript.strip().lower()

            if normalized and normalized != "[blank_audio]":
                respond_to_command(transcript)
            else:
                logger.warning("No clear command detected in transcription.")

        else:
            logger.error(
                "Whisper failed with exit code %s: %s",
                result.returncode,
                result.stderr.strip(),
            )

    except Exception:
        logger.exception("Command processing failed.")
    finally:
        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)
        listening_for_command.clear()
        print("\nJarvis: Say Hey Jarvis to speak again.")


def audio_callback(indata, frames, time_info, status):

    global overflow_count

    if status and status.input_overflow:
        overflow_count += 1

    if listening_for_command.is_set() or stop_event.is_set():
        return

    try:
        audio_queue.put_nowait(indata[:, 0].copy())

    except queue.Full:
        pass


def inference_worker():

    buffer = np.array([], dtype=np.int16)
    last_detection_time = 0.0

    while not stop_event.is_set():

        if listening_for_command.is_set():

            buffer = np.array([], dtype=np.int16)

            try:
                audio_queue.get_nowait()
            except queue.Empty:
                pass

            time.sleep(0.02)
            continue

        try:
            audio = audio_queue.get(timeout=0.1)

        except queue.Empty:
            continue

        resampled = resample_poly(audio, 160, 441)

        amplified = resampled.astype(np.float32) * GAIN

        amplified = np.clip(
            amplified, -32768, 32767
        ).astype(np.int16)

        buffer = np.concatenate((buffer, amplified))

        while len(buffer) >= FRAME_SIZE:

            if listening_for_command.is_set():
                buffer = np.array([], dtype=np.int16)
                break

            frame = buffer[:FRAME_SIZE]
            buffer = buffer[FRAME_SIZE:]

            predictions = model.predict(frame)

            for name, score in predictions.items():

                current_time = time.monotonic()

                if (
                    score >= THRESHOLD
                    and current_time - last_detection_time
                    >= COOLDOWN_SECONDS
                ):

                    if listening_for_command.is_set():
                        break

                    print(
                        f"\nHEY JARVIS DETECTED! "
                        f"Score: {score:.3f}"
                    )

                    last_detection_time = current_time

                    listening_for_command.set()
                    buffer = np.array([], dtype=np.int16)

                    audio_queue.queue.clear()

                    break


def main():

    global command_thread

    worker = threading.Thread(
        target=inference_worker,
        daemon=False
    )

    worker.start()

    print("\n================================")
    print("       JARVIS ASSISTANT")
    print("================================")
    print("Say: Hey Jarvis")
    print("Then speak your command.")
    print("Recording stops after silence.")
    print("Press Ctrl+C to exit.\n")

    try:

        with sd.InputStream(
            device=DEVICE,
            samplerate=CAPTURE_RATE,
            channels=1,
            dtype="int16",
            blocksize=CAPTURE_BLOCK,
            latency="high",
            callback=audio_callback
        ):

            while not stop_event.is_set():

                if (
                    listening_for_command.is_set()
                    and (
                        command_thread is None
                        or not command_thread.is_alive()
                    )
                ):

                    command_thread = threading.Thread(
                        target=transcribe_command,
                        daemon=False
                    )

                    command_thread.start()

                sd.sleep(100)

    except KeyboardInterrupt:

        print("\nStopping Jarvis...")

    finally:

        stop_event.set()

        if command_thread and command_thread.is_alive():
            command_thread.join()

        worker.join()

        logger.info("Total input overflows: %d", overflow_count)
        logger.info("Jarvis stopped.")

if __name__ == "__main__":
    main()
