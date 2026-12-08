# Input: data/raw/ncat_output_test.csv, downloaded from NCAT Multipoint Conversion.
# Output: data/processed/shift_test.csv, horizontal shift of each point from NAD83(2011) to NATRF2022.

from pathlib import Path

import numpy as np
import pandas as pd
from pyproj import Geod

PROJECT = Path(__file__).parent.parent
NCAT_OUTPUT = PROJECT / "data" / "raw" / "ncat_output_test.csv"
SHIFT = PROJECT / "data" / "processed" / "shift_test.csv"
INPUT_DATUM = "NAD83(2011) epoch 2010.00"
OUTPUT_DATUM = "NATRF2022 epoch 2020.00"

ncat = pd.read_csv(NCAT_OUTPUT, thousands=",")

# Stop if any point was not transformed between the two frames we expect.
wrong = ncat[(ncat["Input_datum"] != INPUT_DATUM) | (ncat["Output_Datum"] != OUTPUT_DATUM)]
if len(wrong) > 0:
    raise ValueError(f"{len(wrong)} points not transformed from {INPUT_DATUM} to {OUTPUT_DATUM}")

print(ncat[["RowID", "Input_datum", "Output_Datum", "Lat_Change(m)", "Lon_Change(m)"]].to_string(index=False))
print(f"✅ {NCAT_OUTPUT.name}: {len(ncat)} points transformed")

# Distance and direction from the old position to the new one, on the GRS80 ellipsoid.
geod = Geod(ellps="GRS80")
azimuth, _, distance = geod.inv(
    ncat["Input_Lon(DD)"], ncat["Input_Lat(DD)"], ncat["Output_Lon(DD)"], ncat["Output_Lat(DD)"]
)

shift = pd.DataFrame({
    "id": ncat["RowID"],
    "distance_m": distance,
    "azimuth_deg": azimuth % 360,
    "north_m": distance * np.cos(np.radians(azimuth)),
    "east_m": distance * np.sin(np.radians(azimuth)),
})

# Compare our north and east parts with the changes NCAT reports, in millimetres.
shift["north_diff_mm"] = (shift["north_m"] - ncat["Lat_Change(m)"]) * 1000
shift["east_diff_mm"] = (shift["east_m"] - ncat["Lon_Change(m)"]) * 1000

shift.round(4).to_csv(SHIFT, index=False)
print(shift.round(3).to_string(index=False))
print(f"✅ {SHIFT.name}: {len(shift)} points")
