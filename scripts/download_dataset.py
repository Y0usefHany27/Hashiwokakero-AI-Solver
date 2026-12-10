"""Download the complete Hashi dataset from its upstream repository."""

from __future__ import annotations

import json
from pathlib import Path
from urllib.request import urlopen

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
OUTPUT_DIR = REPOSITORY_ROOT / "data" / "source" / "raw"
BASE_URL = (
    "https://raw.githubusercontent.com/SmilingWayne/"
    "puzzlekit-dataset/main/assets/data/Hashi"
)
SHARD_NAMES = [
    "Hashi_dataset_000.json",
    "Hashi_dataset_001.json",
    "Hashi_dataset_002.json",
    "Hashi_dataset_003.json",
    "Hashi_dataset_004.json",
    "Hashi_dataset_005.json",
]


def download_shard(filename: str) -> None:
    url = f"{BASE_URL}/{filename}"
    destination = OUTPUT_DIR / filename
    print(f"Downloading {filename} ...")

    with urlopen(url, timeout=60) as response:
        payload = response.read()

    # Fail early if upstream content is not valid JSON.
    parsed = json.loads(payload.decode("utf-8"))
    if not isinstance(parsed, dict) or not isinstance(parsed.get("data"), dict):
        raise ValueError(f"Unexpected dataset structure in {filename}")

    destination.write_bytes(payload)
    print(f"Saved {destination.relative_to(REPOSITORY_ROOT)}")


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    for shard_name in SHARD_NAMES:
        download_shard(shard_name)

    print(f"Downloaded {len(SHARD_NAMES)} upstream Hashi shards.")
    print("No subset selection or puzzle transformation was performed.")


if __name__ == "__main__":
    main()
