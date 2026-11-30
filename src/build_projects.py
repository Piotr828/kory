import json
import re
from pathlib import Path

PROJECTS_DIR = Path("../projects")
OUTPUT_FILE = Path("projects_data.js")
IMAGE_EXTS = {".avif", ".jpg", ".jpeg", ".png", ".webp"}


def natural_key(path: Path):
    return [int(part) if part.isdigit() else part.lower() for part in re.split(r"(\d+)", path.name)]


def parse_info(info_path: Path) -> dict:
    data = {"title": info_path.parent.name.upper(), "category": "", "description": "", "extra": ""}
    if not info_path.exists():
        return data
    current_key = None
    for line in info_path.read_text(encoding="utf-8").splitlines():
        if ":" in line:
            key, value = line.split(":", 1)
            key = key.strip().lower()
            if key in data:
                current_key = key
                data[key] = value.strip()
                continue
        if current_key and line.strip():
            data[current_key] = f"{data[current_key]} {line.strip()}".strip()
    return data


def build():
    projects = []
    if PROJECTS_DIR.exists():
        for folder in sorted(PROJECTS_DIR.iterdir(), key=natural_key):
            if not folder.is_dir():
                continue
            images = sorted(
                [f for f in folder.iterdir() if f.is_file() and f.suffix.lower() in IMAGE_EXTS],
                key=natural_key,
            )
            if not images:
                continue
            meta = parse_info(folder / "info.txt")
            projects.append({
                "id": folder.name,
                "title": meta["title"],
                "category": meta["category"],
                "description": meta["description"],
                "extra": meta["extra"],
                "images": [f"../projects/{folder.name}/{img.name}" for img in images],
            })

    OUTPUT_FILE.write_text(
        f"const PROJECTS = {json.dumps(projects, ensure_ascii=False, indent=2)};\n",
        encoding="utf-8",
    )


if __name__ == "__main__":
    build()
