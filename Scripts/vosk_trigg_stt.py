import pyaudio
import vosk
import json
import paho.mqtt.client as mqtt
import time
from pathlib import Path

# Path to the Vosk model (resolved relative to this script)
BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = BASE_DIR.parent / "VoskModel" / "vosk-model-small-en-us-0.15"
MQTT_BROKER = "localhost"
MQTT_TOPIC_TRIGGER = "voice/record"  # Topic to trigger recording
MQTT_TOPIC_OUTPUT = "speech/transcription"  # Topic to publish transcription

# Initialize Vosk recognizer with the model
model = vosk.Model(str(MODEL_PATH))
recognizer = vosk.KaldiRecognizer(model, 16000)

# Initialize PyAudio
p = pyaudio.PyAudio()

# Function to record for 5 seconds and send transcription
def record_for_seconds(seconds=5):
    stream = p.open(format=pyaudio.paInt16,
                    channels=1,
                    rate=16000,
                    input=True,
                    frames_per_buffer=8000)
    time.sleep(1)
    print("Recording...")
    start_time = time.time()

    while time.time() - start_time < seconds:
        data = stream.read(8000)
        if recognizer.AcceptWaveform(data):
            result = recognizer.Result()
            text = json.loads(result).get('text', '')
            if text:
                print(f"Transcription: {text}")
                mqtt_client.publish(MQTT_TOPIC_OUTPUT, text)  # Publish result to MQTT

    stream.stop_stream()
    stream.close()
    print("Recording finished.")

# MQTT callback for receiving the trigger message
def on_message(client, userdata, message):
    payload = message.payload.decode()
    if payload == "computer":
        record_for_seconds(5)

# MQTT client setup
mqtt_client = mqtt.Client()

# Connect to the MQTT broker
mqtt_client.on_message = on_message
mqtt_client.connect(MQTT_BROKER, 1883, 60)
mqtt_client.subscribe(MQTT_TOPIC_TRIGGER)

# Start MQTT loop
mqtt_client.loop_start()

print("Waiting for recording trigger...")

# Keep the script running
try:
    while True:
        pass
except KeyboardInterrupt:
    p.terminate()
    mqtt_client.loop_stop()
