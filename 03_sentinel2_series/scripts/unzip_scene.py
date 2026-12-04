# Input: Sentinel-2 L2A .SAFE.zip files downloaded to data/raw/.
# Output: extracted .SAFE folders in data/raw/ (skips scenes already extracted).

import zipfile
from pathlib import Path

RAW = Path(__file__).parent.parent / "data" / "raw"

for zip_path in RAW.glob("*.zip"):
    size_mb = zip_path.stat().st_size / 1024 / 1024
    print(f"{zip_path.name}: {size_mb:.0f} MB")
    safe_folder = RAW / zip_path.stem
    if safe_folder.exists():
        print("⏭️ Already extracted, skipping zip folder...")
        continue

    with zipfile.ZipFile(zip_path) as archive:
        bad_file = archive.testzip()
        if bad_file is None:
            print("✅ zip OK, extracting...")
            archive.extractall(RAW)
        else:
            print(f"❌ damaged file inside: {bad_file}")

jp2_files = list(RAW.rglob("*.jp2"))
print(f"{len(jp2_files)} .jp2 files in raw")
