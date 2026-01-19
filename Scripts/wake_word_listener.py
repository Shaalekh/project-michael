import pvporcupine
import pyaudio
import struct
import sys
import json
import time
import paho.mqtt.client as mqtt
from playsound import playsound
from pathlib import Path

# Configuration
ACCESS_KEY = 'bMk/RKN4Jk6p4eS1rJTv2R6Y/ySslz+sfBlkVGtDsExnh0NoIHe9kQ=='  # Porcupine Access Key
WAKE_WORD = 'Michael'  # wake word

#MQTT Configuration
MQTT_BROKER = 'localhost'
MQTT_PORT = 1883
MQTT_TOPIC = 'porcupine/wakeword'

BASE_DIR = Path(__file__).resolve().parent
MODEL_DIR = BASE_DIR.parent / "WakeWordFile" / "Michael_en_windows_v4_0_0"
KEYWORD_PATH = MODEL_DIR / "Michael_en_windows_v4_0_0.ppn"
AUDIO_PATH = BASE_DIR.parent / "AudioFile" / "ElevenLabs_Text_to_Speech_audio.mp3"

def main():
    # Initialize MQTT client
    client = mqtt.Client()
    client.connect(MQTT_BROKER, MQTT_PORT, 60)
    client.loop_start()

    # Initialize Porcupine
    porcupine = pvporcupine.create(
        access_key=ACCESS_KEY,
        keyword_paths=[str(KEYWORD_PATH)],
    )

    pa = pyaudio.PyAudio()

    audio_stream = pa.open(
        rate=porcupine.sample_rate,
        channels=1,
        format=pyaudio.paInt16,
        input=True,
        frames_per_buffer=porcupine.frame_length
    )

    print(f"Listening for wake word '{WAKE_WORD}'...")

    try:
        while True:
            pcm = audio_stream.read(porcupine.frame_length, exception_on_overflow=False)
            pcm = struct.unpack_from("h" * porcupine.frame_length, pcm)

            result = porcupine.process(pcm)
            if result >= 0:
                print(f"Wake word '{WAKE_WORD}' detected!")
                # Publish MQTT message
                #use of json module to convert payload into json format
                payload = json.dumps({"wake_word": WAKE_WORD, "timestamp": time.time()})
                client.publish(MQTT_TOPIC, payload)
                time.sleep(0.2)
                print("Yes Sir?")
                playsound(str(AUDIO_PATH))

    except KeyboardInterrupt:
        print("Stopping...")
    finally:
        audio_stream.close()
        pa.terminate()
        porcupine.delete()
        client.loop_stop()
        client.disconnect()

if __name__ == '__main__':
    main()
