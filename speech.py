from piper_tts import PiperVoice, SynthesisConfig
from pathlib import Path
import wave
import winsound


model_path = Path(
    r"D:\productive shit\Project mimir\VoiceDeps\models\en_GB-vctk-medium.onnx"
)
print(model_path.is_file())

voice = PiperVoice.load(str(model_path))

voice.config.espeak_voice = "en-gb-scotland"

config = SynthesisConfig(
    speaker_id=5,
    length_scale=1.08
)

def speak(text):
    with wave.open("answer.wav", "wb") as audio_file:
        voice.synthesize_wav(
            text,
            audio_file,
            config
        )

    winsound.PlaySound(
        "answer.wav",
        winsound.SND_FILENAME
    )

    
if __name__ == "__main__":
    speak("Aye, brother. What knowledge do you seek?")

    