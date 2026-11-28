import sounddevice as sd
import numpy as np
import time

SAMPLE_RATE = 16000
CHANNELS = 1
BLOCK_SIZE = 320
NOISE_MULTIPLIER = 2.5
MIN_THRESHOLD = 0.008

noise_floor = 0.0
speech_active = False
speech_frames = 0
silence_frames = 0

def audio_callback(indata, frames, time_info, status):
    global noise_floor, speech_active
    global speech_frames, silence_frames

    if status:
        print("Audio status:", status)

    audio = indata.astype(np.float32) / 32768.0
    rms = np.sqrt(np.mean(audio ** 2))

    threshold = max(MIN_THRESHOLD, noise_floor * NOISE_MULTIPLIER)

    if not speech_active:
        noise_floor = 0.95 * noise_floor + 0.05 * rms

    if rms > threshold:
        silence_frames = 0
        speech_frames += 1

        if not speech_active and speech_frames >= 3:
            speech_active = True
            print("Speech started")

    else:
        speech_frames = 0

        if speech_active:
            silence_frames += 1

            if silence_frames >= 15:
                speech_active = False
                silence_frames = 0
                print("Speech ended")

print("Voice Activity Detection started. Speak into your microphone!")

try:
    with sd.InputStream(
        samplerate=SAMPLE_RATE,
        channels=CHANNELS,
        dtype="int16",
        blocksize=BLOCK_SIZE,
        device=0,
        callback=audio_callback
    ):
        sd.sleep(15000)

except KeyboardInterrupt:
    print("Detection stopped.")

print("VAD test finished.")
