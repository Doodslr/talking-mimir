@echo off
setlocal
cd /d "%~dp0"
echo Windows 11 voice development dependencies. Internet required for downloads.
echo Uses WinGet for missing Python 3.12 and Ollama, with optional model downloads.
where winget >nul 2>nul || (echo Update App Installer in Microsoft Store and retry. & goto fail)
if not exist "%SystemRoot%\System32\msvcp140.dll" winget install --id Microsoft.VCRedist.2015+.x64 --exact --source winget
call :python
if not defined PYEXE (
 winget install --id Python.Python.3.12 --exact --source winget --scope user
 call :python
)
if not defined PYEXE (echo Python 3.12 missing. Reopen this installer after installing Python. & goto fail)
if not exist ".venv\Scripts\python.exe" "%PYEXE%" -m venv .venv
set "P=.venv\Scripts\python.exe"
"%P%" -m pip install --only-binary=:all: --no-cache-dir -r windows.lock || goto fail
"%P%" -m pip check || goto fail
"%P%" -c "import faster_whisper, libzim, bs4, sounddevice, piper_tts, sherpa_onnx, av, numpy" || goto fail
set "PATH=%LOCALAPPDATA%\Programs\Ollama;%PATH%"
where ollama >nul 2>nul || winget install --id Ollama.Ollama --exact --source winget
where ollama >nul 2>nul || (echo Restart this installer once Ollama is installed. & goto fail)
choice /C YN /M "Download Whisper base.en, Piper VCTK and Pocket TTS models now"
if errorlevel 2 goto llm
"%P%" download.py || goto fail
:llm
choice /C YN /M "Download Qwen3 4B through Ollama now (about 2.5 GB)"
if errorlevel 2 goto done
set "OLLAMA_HOST=127.0.0.1:11434"
ollama list >nul 2>nul
if errorlevel 1 (
 start "Local Ollama" /min ollama serve
 timeout /t 5 /nobreak >nul
)
ollama pull qwen3:4b || goto fail
:done
echo Dependencies ready. Select .venv\Scripts\python.exe in your editor.
pause
exit /b 0
:python
set "PYEXE="
for %%F in ("%LOCALAPPDATA%\Programs\Python\Python312\python.exe" "%ProgramFiles%\Python312\python.exe") do if exist "%%~F" set "PYEXE=%%~F"
if not defined PYEXE for /f "delims=" %%F in ('py -3.12 -c "import sys;print(sys.executable)" 2^>nul') do set "PYEXE=%%F"
exit /b 0
:fail
echo Setup incomplete. See the error above. Rerun Install.cmd to resume.
pause
exit /b 1
