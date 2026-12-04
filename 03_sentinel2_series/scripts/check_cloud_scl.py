# Input: SCL (scene classification, 20 m) of each .SAFE in data/raw/, extent GeoPackages in project/.
# Output: number and % of cloud and cloud-shadow pixels inside each crop, and the crop's column and row offsets on the 20 m grid.

from pathlib import Path

import numpy as np
import pyogrio
import rasterio
from rasterio.windows import from_bounds

PROJECT = Path(__file__).parent.parent
RAW = PROJECT / "data" / "raw"
EXTENTS = PROJECT / "project"
TILES = {"01": "T18TXR", "02": "T17UQP", "09": "T18TXR"}
CLOUD_CLASSES = [3, 8, 9, 10]

for number, tile in TILES.items():
    scl_path = next(RAW.glob(f"*_{tile}_*.SAFE/GRANULE/*/IMG_DATA/R20m/*_SCL_20m.jp2"))
    extent_path = next(EXTENTS.glob(f"extent_{number}_*.gpkg"))
    bounds = pyogrio.read_info(extent_path)["total_bounds"]
    with rasterio.open(scl_path) as src:
        window = from_bounds(*bounds, transform=src.transform)
        scl = src.read(1, window=window)
    cloudy = np.isin(scl, CLOUD_CLASSES)
    percent = cloudy.mean() * 100
    print(f"{number} {tile}: {scl.size} px, {cloudy.sum()} cloud/shadow ({percent:.2f} %), col {window.col_off:g}, row {window.row_off:g}")
