import sounddevice as sd
from faster_whisper import WhisperModel
from pathlib import Path

model_path = Path(__file__).parent / "VoiceDeps" / "models" / "base.en"

model = WhisperModel(
    str(model_path),
    device="cpu",
    compute_type="int8",
    local_files_only=True
)



def listen():
    duration = 5
    sample_rate = 16000

    print("Listening...")

    audio = sd.rec(
        int(duration * sample_rate),
        samplerate=sample_rate,
        channels=1,
        dtype="float32"
    )

    sd.wait()

    print("Processing...")
    segments, info = model.transcribe(
        audio.flatten(),
        language="en",
        beam_size=3,
        vad_filter=True
    )

    text = ""

    for segment in segments:
        text += segment.text

    return text.strip()

if __name__ == "__main__":
    question = listen()
    print(f"You said: {question}")