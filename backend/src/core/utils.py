from pathlib import Path


def cleanup_tmp_file(filename: Path):
    if filename.exists():
        filename.unlink()
