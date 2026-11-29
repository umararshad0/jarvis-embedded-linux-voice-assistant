import sounddevice as sd
import numpy as np
import queue
import threading
import time

from scipy.signal import resample_poly
from openwakeword.model import Model


# Audio configuration
CAPTURE_RATE = 44100
MODEL_RATE = 16000

CAPTURE_BLOCK = 8820
FRAME_SIZE = 1280

DEVICE = 6
THRESHOLD = 0.20
GAIN = 2.0

# Prevent repeated detections for the same spoken phrase
COOLDOWN_SECONDS = 2.0

MODEL_PATH = (
    "/home/umar/audio-venv/lib/python3.13/"
    "site-packages/openwakeword/resources/models/"
    "hey_jarvis_v0.1.onnx"
)


# Shared resources
audio_queue = queue.Queue(maxsize=20)
stop_event = threading.Event()
overflow_count = 0
queue_drop_count = 0


# Load wake-word model
print("Loading Hey Jarvis model...")

model = Model(
    wakeword_model_paths=[MODEL_PATH]
)

print("Model loaded successfully!")


# Audio callback
def audio_callback(indata, frames, time_info, status):
    global overflow_count

    if status and status.input_overflow:
        overflow_count += 1

    try:
        audio_queue.put_nowait(indata[:, 0].copy())
    except queue.Full:
        global queue_drop_count
        queue_drop_count += 1


# Inference worker
def inference_worker():
    buffer = np.array([], dtype=np.int16)
    last_detection_time = 0.0

    while not stop_event.is_set() or not audio_queue.empty():

        try:
            audio = audio_queue.get(timeout=0.1)

            rms = float(
                np.sqrt(
                    np.mean(audio.astype(np.float32) ** 2)
                )
            )

            peak = int(
                np.max(np.abs(audio.astype(np.int32)))
            )

            print(f"Audio RMS: {rms:.2f} | Peak: {peak}")

        except queue.Empty:
            continue

        # Resample from 44100 Hz to 16000 Hz
        resampled = resample_poly(audio, 160, 441)

        # Apply controlled amplification
        amplified = resampled.astype(np.float32) * GAIN

        # Prevent clipping
        amplified = np.clip(
            amplified, -32768, 32767
        ).astype(np.int16)

        buffer = np.concatenate((buffer, amplified))

        # Process complete 1280-sample frames
        while len(buffer) >= FRAME_SIZE:

            frame = buffer[:FRAME_SIZE]
            buffer = buffer[FRAME_SIZE:]

            predictions = model.predict(frame)

            for name, score in predictions.items():

                print(
                    f"Model score: {name} = {score:.3f}"
                )

                current_time = time.monotonic()

                if (
                    score >= THRESHOLD
                    and current_time - last_detection_time
                    >= COOLDOWN_SECONDS
                ):
                    print(
                        f"WAKE WORD DETECTED: {name} "
                        f"| Score: {score:.3f}"
                    )

                    last_detection_time = current_time


# Main program
def main():

    worker = threading.Thread(
        target=inference_worker,
        daemon=True
    )

    worker.start()

    print("\nHey Jarvis detection started!")
    print("Say 'Hey Jarvis'")
    print("Press Ctrl+C to stop.\n")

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
            while True:
                sd.sleep(1000)

    except KeyboardInterrupt:
        print("\nStopping wake-word detection...")

    finally:
        stop_event.set()
        worker.join()

        print("Input overflows:", overflow_count)
        print("Python queue drops:", queue_drop_count)
        print("Wake-word detection stopped.")


if __name__ == "__main__":
    main()
