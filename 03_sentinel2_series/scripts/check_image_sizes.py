# Input: PNG cards in deliverables/.
# Output: size check against the file name and % of clipped pixels per channel.

from pathlib import Path

import numpy as np
from PIL import Image

DELIVERABLES = Path(__file__).parent.parent / "deliverables"
MAX_CLIPPED_PERCENT = 5

for image_path in sorted(DELIVERABLES.glob("*.png")):
    expected = image_path.stem.split("_")[-1]
    with Image.open(image_path) as image:
        width, height = image.size
        pixels = np.asarray(image.convert("RGB"))
    actual = f"{width}x{height}"
    if actual == expected:
        print(f"✅ {image_path.name}: {actual}")
    else:
        print(f"❌ {image_path.name}: {actual}, expected {expected}")

    for index, channel in enumerate("RGB"):
        values = pixels[:, :, index]
        low = (values == values.min()).mean() * 100
        high = (values == values.max()).mean() * 100
        if low <= MAX_CLIPPED_PERCENT and high <= MAX_CLIPPED_PERCENT:
            print(f"    ✅ {channel}: {low:.1f} % at min, {high:.1f} % at max")
        else:
            print(f"    ❌ {channel}: {low:.1f} % at min, {high:.1f} % at max")


