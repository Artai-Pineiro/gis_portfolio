# Input: .SAFE folders in data/raw/, extent GeoPackages in project/, PNGs in deliverables/.
# Output: deliverables/metadata.csv, one row per delivered image.

from pathlib import Path

import pandas as pd
import pyogrio
from pyproj import Transformer

PROJECT = Path(__file__).parent.parent
DELIVERABLES = PROJECT / "deliverables"
RAW = PROJECT / "data" / "raw"
EXTENTS = PROJECT / "project"
OUTPUT = DELIVERABLES / "metadata.csv"

SITES = {
    "01": {"area": "Montérégie, Quebec, Canada", "tile": "T18TXR"},
    "02": {"area": "Malartic, Quebec, Canada", "tile": "T17UQP"},
    "09": {"area": "Mont Saint-Hilaire, Quebec, Canada", "tile": "T18TXR"},
}

for number, site in SITES.items():
    safe_folder = next(RAW.glob(f"*_{site['tile']}_*.SAFE"))
    product_id = safe_folder.stem
    extent_path = next(EXTENTS.glob(f"extent_{number}_*.gpkg"))
    info = pyogrio.read_info(extent_path)
    xmin, ymin, xmax, ymax = info["total_bounds"]
    to_wgs84 = Transformer.from_crs(info["crs"], "EPSG:4326", always_xy=True)
    lon, lat = to_wgs84.transform((xmin + xmax) / 2, (ymin + ymax) / 2)
    site["product_id"] = product_id
    site["crs"] = info["crs"]
    site["center_lat"] = round(lat, 4)
    site["center_lon"] = round(lon, 4)

rows = []
for image_path in sorted(DELIVERABLES.glob("*.png")):
    parts = image_path.stem.split("_")
    site = SITES[parts[0]]
    date = site["product_id"].split("_")[2][:8]
    treatment = "_".join(parts[parts.index(date) + 1 : -1])
    rows.append(
        {
            "file_name": image_path.name,
            "sector": parts[1],
            "area": site["area"],
            "center_lat": site["center_lat"],
            "center_lon": site["center_lon"],
            "satellite": f"Sentinel-{site['product_id'][1:3]}",
            "scene_date": f"{date[:4]}-{date[4:6]}-{date[6:]}",
            "product_id": site["product_id"],
            "tile": site["tile"],
            "crs": site["crs"],
            "treatment": treatment,
            "size_px": parts[-1],
            "source": "Copernicus Sentinel-2 L2A (ESA)",
        }
    )

table = pd.DataFrame(rows)
table.to_csv(OUTPUT, index=False, encoding="utf-8-sig")
print(table[["file_name", "treatment", "center_lat", "center_lon"]])
print(f"✅ {OUTPUT.name}: {len(table)} rows")
