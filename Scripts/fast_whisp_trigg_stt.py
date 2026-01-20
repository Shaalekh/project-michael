import sounddevice as sd
import numpy as np
from scipy.io.wavfile import write
from faster_whisper import WhisperModel
import json
import paho.mqtt.client as mqtt

# ---------------- CONFIG ----------------
SAMPLE_RATE = 16000      # Whisper expects 16kHz
RECORD_SECONDS = 5
AUDIO_FILE = "input.wav"
MODEL_SIZE = "base"    # tiny | base | small | medium | large-v3

# MQTT Configuration
MQTT_BROKER = "localhost"
MQTT_TOPIC_TRIGGER = "voice/record"  # Topic to trigger recording
MQTT_TOPIC_OUTPUT = "speech/transcription"  # Topic to publish transcription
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
    final_text = text.strip()
    print(final_text)
    print("-" * 40)
    return final_text

# ---------------- MQTT TRIGGER SETUP ----------------
# On receiving the trigger payload "computer" on MQTT_TOPIC_TRIGGER,
# record for 5 seconds, transcribe, and publish to MQTT_TOPIC_OUTPUT.

def on_message(client, userdata, message):
    try:
        payload = message.payload.decode()
    except Exception:
        payload = ""

    if payload == "computer":
        record_audio()
        text = transcribe_audio()
        if text:
            client.publish(MQTT_TOPIC_OUTPUT, text)


mqtt_client = mqtt.Client()
mqtt_client.on_message = on_message
mqtt_client.connect(MQTT_BROKER, 1883, 60)
mqtt_client.subscribe(MQTT_TOPIC_TRIGGER)

mqtt_client.loop_start()
print("Waiting for recording trigger via MQTT...")

try:
    while True:
        pass
except KeyboardInterrupt:
    mqtt_client.loop_stop()
