from pathlib import Path
import hashlib
from urllib.request import urlopen
import shutil

def digest(p):
    with p.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()

for line in Path('models.sha256').read_text().splitlines():
    expected, name = line.split()
    dest = Path(name)
    if dest.exists() and digest(dest) == expected:
        continue
    repo = ('Systran/faster-whisper-base.en/resolve/main/' if dest.parent.name == 'base.en'
            else 'rhasspy/piper-voices/resolve/main/en/en_GB/vctk/medium/')
    dest.parent.mkdir(parents=True, exist_ok=True)
    part = dest.with_suffix(dest.suffix + '.part')
    print('Downloading', dest.name, flush=True)
    with urlopen('https://huggingface.co/' + repo + dest.name, timeout=120) as r, part.open('wb') as out:
        shutil.copyfileobj(r, out)
    if digest(part) != expected:
        raise RuntimeError(f'{dest} failed checksum. Check model version and network.')
    part.replace(dest)

import tarfile
pocket = 'sherpa-onnx-pocket-tts-int8-2026-01-26'
marker = Path('models') / pocket / '.ready'
if not marker.exists():
    print('Downloading Pocket TTS for custom voices...', flush=True)
    part = Path('models/pocket.tar.bz2')
    with urlopen('https://github.com/k2-fsa/sherpa-onnx/releases/download/tts-models/' + pocket + '.tar.bz2', timeout=120) as r, part.open('wb') as out:
        shutil.copyfileobj(r, out)
    if digest(part) != 'f4da7c7bd465f7b91e89191487fe90504396a51d6f0bcf94d0787633e2657293':
        raise RuntimeError('Pocket TTS failed checksum. Rerun setup.')
    with tarfile.open(part) as archive:
        for member in archive:
            if member.isfile() and member.name.endswith(('.onnx', '.json')):
                archive.extract(member, 'models', filter='data')
    marker.touch()
    part.unlink()
