Windows 11 x64 | Voice development dependencies

Extract to a new folder you intend to keep. Double-click Install.cmd.
Internet and WinGet are required. Review any installation prompts.
No assistant, microphone capture, application launcher or Wikipedia dump is included.

WinGet checks for Python 3.12, Microsoft Visual C++ runtime and Ollama.
Python libraries go in .venv here. Select .venv\Scripts\python.exe in your
editor, or open Command Prompt in this folder and run .venv\Scripts\activate.bat
The pinned Windows packages are in windows.lock. requirements.txt lists the
direct dependencies for reference. Setup checks package imports.
GPU acceleration for Whisper requires separate CUDA libraries.

Answer N to both model prompts for a dependencies-only install.
You can rerun Install.cmd to add models later. Speech weights are stored
under models here. Qwen3 4B uses Ollama's own model directory. Downloading
Qwen may start a local Ollama server that stays running after setup.
download.py is only a model download and checksum verification helper.

Wikipedia archives for libzim are available separately from https://library.kiwix.org/
Choose English Wikipedia without pictures and save to your external drive.

   https://huggingface.co/Systran/faster-whisper-base.en
   https://ollama.com/library/qwen3:4b
   https://huggingface.co/rhasspy/piper-voices/tree/main/en/en_GB/vctk/medium
   VCTK 0.92, Veaux, Yamagishi and MacDonald, University of Edinburgh.
   https://datashare.ed.ac.uk/handle/10283/3443
   Pocket TTS by Kyutai, ONNX export KevinAHM, int8 via sherpa-onnx.
   https://github.com/k2-fsa/sherpa-onnx/releases/tag/tts-models
   VCTK and Pocket TTS model attribution per their model cards, CC BY 4.0
   https://creativecommons.org/licenses/by/4.0/
   Wikipedia articles by Wikipedia contributors, via Kiwix archives.
   https://en.wikipedia.org/wiki/Wikipedia:Copyrights
