# Input: NDVI GeoTIFFs in data/processed/, clipped to each card extent.
# Output: maps/ndvi_histograms.png.

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import rasterio

PROJECT = Path(__file__).parent.parent
PROCESSED = PROJECT / "data" / "processed"
OUTPUT = PROJECT / "maps" / "ndvi_histograms.png"
BINS = np.linspace(-1, 1, 101)
SCENES = {
    "Montérégie (agriculture)": "monteregie_20250822_ndvi_32618.tif",
    "Malartic (mining)": "abitibi_20250917_ndvi_32617.tif",
}

ndvi = {}
for label, file_name in SCENES.items():
    with rasterio.open(PROCESSED / file_name) as src:
        values = src.read(1)
        nodata = src.nodata
    values = values[values != nodata]
    ndvi[label] = values
    below = (values < 0.3).mean() * 100
    print(f"{label}: {values.size} px, median {np.median(values):.3f}, {below:.1f} % < 0.3")

# HISTOGRAM FOR NDVI IMAGE
fig, ax = plt.subplots(figsize=(8, 4.5))
for label, values in ndvi.items():
    weights = np.full(values.size, 100 / values.size)
    ax.hist(values, bins=BINS, weights=weights, histtype="step", linewidth=1.5, label=label)

ax.set_xlim(-0.4, 1)
ax.set_xlabel("NDVI")
ax.set_xlabel("NDVI")
ax.set_ylabel("% of pixels")
ax.set_title("NDVI distribution per card, Sentinel-2 L2A")
ax.legend()
fig.savefig(OUTPUT, dpi=150, bbox_inches="tight")
print(f"✅ {OUTPUT.name}")
