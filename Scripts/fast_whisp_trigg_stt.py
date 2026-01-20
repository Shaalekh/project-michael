import sounddevice as sd
import numpy as np
from scipy.io.wavfile import write
from faster_whisper import WhisperModel

# ---------------- CONFIG ----------------
SAMPLE_RATE = 16000      # Whisper expects 16kHz
RECORD_SECONDS = 5
AUDIO_FILE = "input.wav"
MODEL_SIZE = "base"    # tiny | base | small | medium | large-v3
# ----------------------------------------

print("Loading Faster-Whisper model...")
model = WhisperModel(
    MODEL_SIZE,
    device="cpu",        # change to "cuda" if GPU available
    compute_type="int8"  # use "float16" for GPU
)
print("Model loaded. Program is ready.\n")

def record_audio():
    print("Recording...")
    audio = sd.rec(
        int(RECORD_SECONDS * SAMPLE_RATE),
        samplerate=SAMPLE_RATE,
        channels=1,
        dtype=np.int16
    )
    sd.wait()
    write(AUDIO_FILE, SAMPLE_RATE, audio)
    print("Recording finished.")

def transcribe_audio():
    print("Transcribing...")
    segments, info = model.transcribe(
        AUDIO_FILE,
        language="en",
        beam_size=5
    )

    text = ""
    for segment in segments:
        text += segment.text + " "

    print("Transcription:")
    print(text.strip())
    print("-" * 40)

# ---------------- MAIN LOOP ----------------
while True:
    input("Press ENTER to record (Ctrl+C to exit)...")
    record_audio()
    transcribe_audio()
