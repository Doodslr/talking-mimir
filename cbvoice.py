from pathlib import Path
from time import perf_counter

import torch
import sounddevice as sd
import soundfile as sf
from chatterbox.tts_turbo import ChatterboxTurboTTS
from huggingface_hub import snapshot_download


base_dir = Path(__file__).resolve().parent
reference = base_dir / "voices" / "excited.wav"
device = "cuda" if torch.cuda.is_available() else "cpu"


@torch.inference_mode()
def load_voice():
    print(f"[Voice] Loading cached Chatterbox Turbo on {device}...", flush=True)
    start = perf_counter()
    if not reference.is_file():
        raise FileNotFoundError(f"Missing voice recording: {reference}")
    if sf.info(reference).duration <= 5:
        raise ValueError("Chatterbox Turbo needs a neutral.wav longer than 5 seconds.")

    # Use the weights downloaded by setup_chatterbox.py without a network check.
    folder = snapshot_download(
    "ResembleAI/chatterbox-turbo",
    local_files_only=True,
    allow_patterns=["*.safetensors", "*.json", "*.txt", "*.pt", "*.model"],
)
    model = ChatterboxTurboTTS.from_local(folder, device=device)
    print(f"[Voice] Model loaded in {perf_counter() - start:.1f}s. Preparing neutral.wav...", flush=True)

    # Reuse the same reference for each line until the program exits.
    model.prepare_conditionals(str(reference), exaggeration=0.0)
    print(f"[Voice] Ready in {perf_counter() - start:.1f}s total.", flush=True)
    return model


model = load_voice()


@torch.inference_mode()
def speak(text, save_to=None):
    text = text.strip()
    if not text:
        return

    start = perf_counter()
    print("[Voice] Generating speech...", flush=True)
    # Use Turbo's default sampling settings, including temperature=0.8.
    audio = model.generate(text)
    samples = audio.detach().cpu().float().reshape(-1)
    if not samples.numel() or not torch.isfinite(samples).all() or samples.abs().max().item() == 0:
        raise RuntimeError("Chatterbox returned empty, invalid or silent audio.")

    seconds = samples.numel() / model.sr
    print(f"[Voice] Generated {seconds:.1f}s of audio in {perf_counter() - start:.1f}s.", flush=True)
    samples = samples.numpy()
    if save_to is not None:
        sf.write(str(save_to), samples, model.sr)
        print(f"[Voice] Saved {save_to}", flush=True)

    print("[Voice] Playing...", flush=True)
    sd.play(samples, model.sr)
    status = sd.wait()  # Finish talking before we open the microphone.
    if status:
        print(f"[Voice] Audio device reported {status}", flush=True)
    print("[Voice] Playback finished.", flush=True)


if __name__ == "__main__":
    # Run this file directly to check two consecutive speak() calls.
    # Only the test writes files. Normal conversations stay in memory.
    from tempfile import mkdtemp

    folder = Path(mkdtemp(prefix="voice-test-", dir=base_dir))
    speak("Greetings, brother. This is the first line.", folder / "first.wav")
    speak("The second line ends with the word river.", folder / "second.wav")
    print("Both calls returned. Type end to quit.")
    while True:
        text = input("Enter speech: ")
        if text.strip().lower() == "end":
            break
        speak(text)
