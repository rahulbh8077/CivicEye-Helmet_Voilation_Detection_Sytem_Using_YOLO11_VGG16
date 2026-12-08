from pathlib import Path
from tempfile import NamedTemporaryFile

from config.settings import ROOT


def stage(upload):
    suffix = Path(upload.name).suffix.lower()
    if suffix not in {".mp4", ".avi", ".mov", ".mkv"}:
        raise ValueError("Unsupported video extension.")
    directory = ROOT / "data/temp"
    directory.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=directory, suffix=suffix, delete=False) as file:
        file.write(upload.getbuffer())
        return Path(file.name)
