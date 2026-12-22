"""Install Chatterbox in .venv-chatterbox on Windows. Run from Project mimir."""
from pathlib import Path
import os
import shutil
import subprocess
import sys
import venv

ROOT = Path(__file__).resolve().parent
ENV = ROOT / ".venv-chatterbox"
PY = ENV / "Scripts" / "python.exe"
TORCH = ["torch==2.6.0+cu124", "torchaudio==2.6.0+cu124"]

def step(label, *args):
    print(f"\n--- {label} ---", flush=True)
    subprocess.run([str(PY), "-I", *args], cwd=ROOT, check=True)

def install():
    if sys.platform != "win32" or sys.version_info[:2] != (3, 12) or sys.maxsize < 2**32:
        sys.exit("Run this with Windows 64-bit Python 3.12 from your Project mimir folder.")
    if not ((ROOT / "main.py").is_file() or (ROOT / "VoiceDeps").is_dir()):
        sys.exit("Move setup_chatterbox.py next to main.py in Project mimir and run it there.")
    if ENV.is_symlink() or ENV.is_junction() or (ENV.exists() and not (ENV / 'pyvenv.cfg').is_file()):
        sys.exit("Expected a regular virtual environment at .venv-chatterbox. Nothing was removed.")
    print("Chatterbox setup in", ENV)
    print(f"Free on the project drive: {shutil.disk_usage(ROOT).free/2**30:.1f} GiB")
    if not PY.exists():
        print("Creating an isolated environment...")
        venv.create(ENV, with_pip=True)
    else:
        print("Reusing the existing environment. Completed packages can be reused.")
    step("Check Python", "-c",
         "import sys, pathlib; print(sys.executable); "
         "sys.exit(0 if sys.version_info[:2]==(3,12) and sys.prefix != sys.base_prefix "
         "and pathlib.Path(sys.prefix).resolve()==pathlib.Path('.venv-chatterbox').resolve() "
         "else 'Expected Python 3.12 inside .venv-chatterbox.')")
    if subprocess.run([str(PY), "-I", "-m", "pip", "--version"]).returncode:
        step("Restore pip", "-m", "ensurepip", "--upgrade")
    pip = ["-m","pip","--isolated","install","--timeout","120","--retries","6","--only-binary=:all:"]
    step("Update pip", *pip, "--upgrade", "pip")
    step("Install GPU PyTorch and TorchAudio", *pip, "--resume-retries", "8",
         "--index-url", "https://download.pytorch.org/whl/cu124", *TORCH)
    step("Install Chatterbox and audio support", *pip, "--resume-retries", "8",
         "chatterbox-tts==0.1.7", "sounddevice", "setuptools<81", *TORCH)
    step("Check package dependencies", "-m", "pip", "check")
    step("Check imports and run a CUDA operation", "-c", CHECK)
    print("\nChatterbox installed. GPU check passed.")
    if input("Download Turbo weights (about 4 GB) and create a stock voice test? [Y/n] ").strip().lower() in ("", "y", "yes"):
        step("Download or reuse Turbo and generate a sample", "-c", TEST)
    else:
        print("Skipped the optional model download and voice test.")
    print("Done. Your main assistant environment is unchanged.")

CHECK = """
import torch, torchaudio, sounddevice
from chatterbox.tts_turbo import ChatterboxTurboTTS
print('PyTorch', torch.__version__, 'CUDA runtime', torch.version.cuda)
if not torch.cuda.is_available():
    raise SystemExit('CUDA is unavailable. Check nvidia-smi and your NVIDIA driver.')
print('GPU:',torch.cuda.get_device_name(0))
print('Free GPU memory: %.2f GiB' % (torch.cuda.mem_get_info()[0]/2**30))
print('GPU test result:', torch.ones(1, device='cuda').item())
"""

TEST = """
import torch
import soundfile as sf
from pathlib import Path
from datetime import datetime
from chatterbox.tts_turbo import ChatterboxTurboTTS
print('Loading Chatterbox Turbo. First run downloads weights from Hugging Face.', flush=True)
model = ChatterboxTurboTTS.from_pretrained(device='cuda')
with torch.inference_mode():
    samples = model.generate('Good evening. Your voice test is working.').detach().cpu().reshape(-1)
if samples.numel() == 0 or not torch.isfinite(samples).all() or samples.abs().max().item() == 0:
    raise RuntimeError('No usable audio was generated.')
out = Path.cwd() / datetime.now().strftime('Chatterbox-test-%Y%m%d-%H%M%S-%f.wav')
sf.write(str(out), samples.numpy(), model.sr)
print('Test passed. Play this file:', out)
"""
if __name__ == "__main__":
    try:
        install()
    except subprocess.CalledProcessError:
        sys.exit("This step failed. Keep the error just above this message. You can rerun this script.")
    except KeyboardInterrupt:
        sys.exit("Setup stopped. Rerun to continue.")
