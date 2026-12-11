# Hashi dataset source

The original dataset is maintained by [SmilingWayne/puzzlekit-dataset](https://github.com/SmilingWayne/puzzlekit-dataset), in [assets/data/Hashi](https://github.com/SmilingWayne/puzzlekit-dataset/tree/main/assets/data/Hashi).

Run the downloader from the project root:

```bash
python scripts/download_dataset.py
```

The complete upstream shard collection is stored in `data/source/raw/`. The downloader preserves the upstream JSON files and does not select, filter, or rewrite puzzle records.

See [../../docs/dataset.md](../../docs/dataset.md) for the documented schema and project usage notes. Check upstream license and attribution terms before redistributing downloaded files.
