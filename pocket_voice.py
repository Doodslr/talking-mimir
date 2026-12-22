import sherpa_onnx as sh
import sounddevice as sd
import numpy as np

from pathlib import Path
from faster_whisper.audio import decode_audio

base_dir = Path(__file__).parent

model_dir = (
    base_dir
    / "VoiceDeps"
    / "models"
    / "sherpa-onnx-pocket-tts-int8-2026-01-26"
)

voice_dir = base_dir / "voices"

pocket_config = sh.OfflineTtsPocketModelConfig(
    lm_flow=str(model_dir / "lm_flow.int8.onnx"),
    lm_main=str(model_dir / "lm_main.int8.onnx"),
    encoder=str(model_dir / "encoder.onnx"),
    decoder=str(model_dir / "decoder.int8.onnx"),
    text_conditioner=str(model_dir / "text_conditioner.onnx"),
    vocab_json=str(model_dir / "vocab.json"),
    token_scores_json=str(model_dir / "token_scores.json")
)

model_config = sh.OfflineTtsModelConfig(
    pocket=pocket_config,
    num_threads=4,
    provider="cpu"
)

config = sh.OfflineTtsConfig(model=model_config)

if not config.validate():
    raise RuntimeError("Pocket TTS configuration is invalid.")

tts = sh.OfflineTts(config)

def speak(text, emotion="neutral"):

   # voice_path = voice_dir / f"{emotion}.wav"
    voice_path = voice_dir / "neutral.wav"

    print(f"Emotion: {emotion}")

    reference = decode_audio(
        str(voice_path),
        sampling_rate=24000
    )

    gen_config = sh.GenerationConfig()

    gen_config.reference_audio = reference
    gen_config.reference_sample_rate = 24000
    gen_config.num_steps = 10

    gen_config.extra = {
        "max_reference_audio_len": "15",
       
        "seed": "42"
    }

    audio = tts.generate(text, gen_config)

    samples = np.asarray(audio.samples, dtype=np.float32)

    sd.play(samples, audio.sample_rate)
    sd.wait()

    sd.play(samples, audio.sample_rate)
    sd.wait()


if __name__ == "__main__":
    emotion = input("Select emotion: ")
    text = input("Enter something to say: ")

    speak(text, emotion.strip().lower())