# Input: none (the test points are defined in this script).
# Output: data/raw/ncat_input_test.csv, the upload file for NCAT Multipoint Conversion.

from pathlib import Path

import pandas as pd

PROJECT = Path(__file__).parent.parent
OUTPUT = PROJECT / "data" / "raw" / "ncat_input_test.csv"

points = pd.DataFrame({
    "id": ["raleigh", "san_francisco"],
    "lat": [35.7804, 37.7432],
    "lon": [-78.6391, -122.4146],
})
points.to_csv(OUTPUT, header=False, index=False)
print(points)
print(f"✅ {OUTPUT.name}: {len(points)} points")
