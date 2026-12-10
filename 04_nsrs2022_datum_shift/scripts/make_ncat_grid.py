# Input: none. The grid limits come from the North Carolina outline in the Census file cb_2023_us_state_20m.
# Output: data/raw/ncat_input_nc_grid.csv, the upload file for NCAT Multipoint Conversion.

from pathlib import Path

import numpy as np
import pandas as pd

PROJECT = Path(__file__).parent.parent
OUTPUT = PROJECT / "data" / "raw" / "ncat_input_nc_grid.csv"
STEP = 0.25

# Box around North Carolina (33.85 to 36.59 N, 84.32 to 75.46 W), rounded out to the step.
lats = np.arange(33.75, 37.0, STEP)
lons = np.arange(-84.5, -75.0, STEP)

# Every combination of latitude and longitude, flattened to one point per row.
lon_grid, lat_grid = np.meshgrid(lons, lats)
points = pd.DataFrame({
    "id": [f"nc_{i:04d}" for i in range(lat_grid.size)],
    "lat": lat_grid.ravel(),
    "lon": lon_grid.ravel(),
})

points.to_csv(OUTPUT, header=False, index=False)
print(f"lat {lats.min()} to {lats.max()} ({len(lats)} rows), lon {lons.min()} to {lons.max()} ({len(lons)} columns)")
print(points.head())
print(f"✅ {OUTPUT.name}: {len(points)} points, {OUTPUT.stat().st_size / 1000:.1f} KB")
