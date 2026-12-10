# Input: data/raw/ncat_output_<name>.csv, downloaded from NCAT Multipoint Conversion.
# Output: data/processed/shift_<name>.csv, horizontal shift of each point from NAD83(2011) to NATRF2022.

from pathlib import Path

import numpy as np
import pandas as pd
from pyproj import Geod

PROJECT = Path(__file__).parent.parent
NAMES = ["test", "nc_grid"]
INPUT_DATUM = "NAD83(2011) epoch 2010.00"
OUTPUT_DATUM = "NATRF2022 epoch 2020.00"
TOLERANCE_MM = 0.51


def compute_shift(name):
    ncat_output = PROJECT / "data" / "raw" / f"ncat_output_{name}.csv"
    shift_path = PROJECT / "data" / "processed" / f"shift_{name}.csv"
    ncat = pd.read_csv(ncat_output, thousands=",")

    # Stop if any point was not transformed between the two frames we expect.
    wrong = ncat[(ncat["Input_datum"] != INPUT_DATUM) | (ncat["Output_Datum"] != OUTPUT_DATUM)]
    if len(wrong) > 0:
        raise ValueError(f"{len(wrong)} points not transformed from {INPUT_DATUM} to {OUTPUT_DATUM}")

    # Distance and direction from the old position to the new one, on the GRS80 ellipsoid.
    geod = Geod(ellps="GRS80")
    azimuth, _, distance = geod.inv(
        ncat["Input_Lon(DD)"], ncat["Input_Lat(DD)"], ncat["Output_Lon(DD)"], ncat["Output_Lat(DD)"]
    )

    shift = pd.DataFrame({
        "id": ncat["RowID"],
        "lat": ncat["Input_Lat(DD)"],
        "lon": ncat["Input_Lon(DD)"],
        "distance_m": distance,
        "azimuth_deg": azimuth % 360,
        "north_m": distance * np.cos(np.radians(azimuth)),
        "east_m": distance * np.sin(np.radians(azimuth)),
    })

    # Compare our north and east parts with the changes NCAT reports, in millimetres.
    shift["north_diff_mm"] = (shift["north_m"] - ncat["Lat_Change(m)"]) * 1000
    shift["east_diff_mm"] = (shift["east_m"] - ncat["Lon_Change(m)"]) * 1000

    # Stop if our result differs from NCAT by more than NCAT's own rounding.
    worst_mm = shift[["north_diff_mm", "east_diff_mm"]].abs().max().max()
    if worst_mm > TOLERANCE_MM:
        raise ValueError(f"{name}: shift differs from NCAT by {worst_mm:.3f} mm")

    shift.round(4).to_csv(shift_path, index=False)
    print(shift[["distance_m", "azimuth_deg"]].describe().round(3).to_string())
    print(f"✅ {shift_path.name}: {len(shift)} points, worst difference with NCAT {worst_mm:.3f} mm")


for name in NAMES:
    compute_shift(name)
