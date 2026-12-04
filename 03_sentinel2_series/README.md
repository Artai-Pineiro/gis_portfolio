# Sentinel-2 Image Series

Web-ready satellite images of industry sites from free Copernicus Sentinel-2 data, in four treatments (true colour, false colour, NDVI and a two-colour duotone) at fixed sizes for website cards, with a metadata table that traces every image to its source scene.

![Contact sheet: Montérégie (agriculture, top) and Malartic (mining, bottom) in true colour, false colour, NDVI and duotone](maps/sentinel2_series_preview.png)

## Problem

Websites and reports for land-based industries (agriculture, mining, energy) illustrate each sector with a satellite image. Stock images are rarely dated or located, and commercial imagery is expensive. Sentinel-2 is free, with 10 m pixels and a new image every few days, but it comes as 110 × 110 km tiles of surface reflectance in 12 spectral bands: it can't be dropped into a web page as it is.

This project, modelled on a real client brief, turns Sentinel-2 L2A scenes into a consistent image series: one crop per site, the same four colour treatments, exact pixel sizes (700 × 580 px cards, 1000 × 1000 px hero) and no text on the image. A CSV table gives the scene, date, location and treatment of every file.

## Data

| Dataset | Source | Licence |
| --- | --- | --- |
| Sentinel-2C L2A, tile T18TXR, 22 Aug 2025 15:49 UTC (Montérégie and Mont Saint-Hilaire) | Copernicus Data Space Ecosystem | Free and open, attribution required |
| Sentinel-2C L2A, tile T17UQP, 17 Sep 2025 16:09 UTC (Malartic) | Copernicus Data Space Ecosystem | Free and open, attribution required |

- **Found with** the [Copernicus Browser](https://browser.dataspace.copernicus.eu): Sentinel-2 L2A, summer and early autumn 2025, scenes checked visually for cloud over each site. Full product IDs are in [`deliverables/metadata.csv`](deliverables/metadata.csv).
- **Cloud cover** (whole scene, from `MTD_MSIL2A.xml`): 0.97 % for T18TXR and under 0.01 % for T17UQP. Cloud inside each crop is measured in *Validation*.
- **Bands used:** B02 (blue), B03 (green), B04 (red) and B08 (near infrared), all at 10 m.
- **Values:** processing baseline 05.11, so pixel values carry an offset: reflectance = (DN − 1000) / 10000 (`BOA_ADD_OFFSET` = −1000, `BOA_QUANTIFICATION_VALUE` = 10000).
- **CRS:** WGS 84 / UTM zone 18N (EPSG:32618) for T18TXR and zone 17N (EPSG:32617) for T17UQP, as delivered. Each crop stays in its own zone, so no image is resampled.
- **Attribution:** Contains modified Copernicus Sentinel data 2025.

## Method and decisions

Processed in QGIS 3.44 (GDAL tools, Raster Calculator, print layouts) and Python 3.12 (environment in [`environment.yml`](../environment.yml) at the repository root). Scripts are in [`scripts/`](scripts/).

1. **Download and unzip**: each scene as a `.SAFE.zip` from the Copernicus Browser, extracted with `scripts/unzip_scene.py`, which skips scenes already extracted.
2. **Band stack**: *Build Virtual Raster* with *Place each input file into a separate band*, one VRT per scene with B02, B03, B04 and B08 (10 m JPEG 2000) in that order, so band 4 is near infrared. A VRT only points to the original files, so nothing is copied or resampled.
3. **Crops**: one extent GeoPackage per image in `project/`, in the CRS of its tile.
    - Every edge is a multiple of 10 m on the tile grid, so each output pixel is exactly one Sentinel-2 pixel.
    - Cards are 7.0 × 5.8 km (700 × 580 px at 10 m); the hero is 10 × 10 km (1000 × 1000 px).

    | Image | CRS | Easting (m) | Northing (m) |
    | --- | --- | --- | --- |
    | 01 Montérégie, agriculture | EPSG:32618 | 657,800 – 664,800 | 5,044,100 – 5,049,900 |
    | 02 Malartic, mining | EPSG:32617 | 712,500 – 719,500 | 5,331,300 – 5,337,100 |
    | 09 Mont Saint-Hilaire, hero | EPSG:32618 | 639,000 – 649,000 | 5,041,000 – 5,051,000 |

4. **NDVI**: Raster Calculator on the VRT with the offset removed from each band, NDVI = ((B08 − 1000) − (B04 − 1000)) / ((B08 − 1000) + (B04 − 1000)), output clipped to the card extent as a 32-bit float GeoTIFF.

5. **Colour treatments**, saved as QGIS styles (`project/style_*.qml`) and applied to every site:

    | Treatment | Bands (R, G, B) | Stretch |
    | --- | --- | --- |
    | True colour | B04, B03, B02 | Fixed 1000–3500 on all bands (reflectance 0–0.25) |
    | False colour | B08, B04, B03 | Fixed: B08 1000–6500, B04 and B03 1000–3500 |
    | NDVI | NDVI | Fixed 0–1, red-yellow-green ramp |
    | Duotone | B08 | 2–98 % percentiles of each crop, ramp `#0A1F33` → `#00C2A8` |

    - **Fixed stretches** keep sites comparable: the same reflectance gives the same colour everywhere, so a site with less vegetation (Malartic) looks duller in false colour and NDVI, as it should.
    - **Duotone** is a graphic treatment, so it is stretched per image to use the full ramp. Percentiles: 2333–6060 (card 01) and 1272–5934 (hero 09), computed by QGIS on the visible canvas; 1108–4444 (card 02), computed on the crop and typed in.

6. **Layouts and export**: one print layout per crop, its map in the CRS of the tile, with the page in millimetres equal to the output in pixels (700 × 580 mm, 1000 × 1000 mm), a map item filling the page with the exact crop extent, and PNG export at 25.4 dpi. One millimetre is one pixel and one pixel is 10 m, so the export does not resample. No text, frame or north arrow, as the brief asks.
7. **Metadata and preview**: [`deliverables/metadata.csv`](deliverables/metadata.csv) is built by `scripts/make_metadata_table.py` from the scene folders, the extent GeoPackages and the file names (centres converted to WGS 84 with pyproj). The contact sheet above is built by `scripts/make_preview.py`.

## Validation

1. **Sizes and clipping** (`scripts/check_image_sizes.py`): all 10 PNGs have exactly the size in their file name, and no channel has more than 5 % of its pixels at its minimum or maximum value. The highest is 4.1 % (red channel of the Malartic duotone at its maximum).
2. **Cloud inside each crop** (`scripts/check_cloud_scl.py`), from the Sentinel-2 Scene Classification Layer (20 m), classes 3, 8, 9 and 10 (cloud shadow, cloud medium and high probability, thin cirrus):
    - Card 01 and hero 09: 0 pixels.
    - Card 02: 22 of 101,500 pixels (0.02 %) labelled medium-probability cloud, on a scene with under 0.01 % cloud. They are bright, unvegetated surfaces (visible reflectance 0.11–0.18, NDVI ≈ 0.02), misclassified as cloud; no cloud is visible in the image.
3. **NDVI distribution** (`scripts/plot_ndvi_histograms.py`): the two cards show the land cover they are meant to illustrate.
    - Montérégie: median 0.844, 7.5 % of pixels below 0.3. One peak near 0.87: summer crops covering the ground.
    - Malartic: median 0.481, 46.1 % below 0.3. Two peaks, near 0.03 (open pit, waste rock and tailings) and 0.83 (boreal forest).

    ![NDVI histograms of the Montérégie and Malartic cards](maps/ndvi_histograms.png)

4. **Pixel grid** (`scripts/check_cloud_scl.py`): each crop's window on the 20 m SCL, from `rasterio.windows.from_bounds`, starts at whole-number column and row offsets (2890, 2505 for card 01; 627, 3145 for card 02; 1950, 2450 for hero 09), which confirms the crop edges lie on the tile grid.

## Result

- [`deliverables/`](deliverables/): the 10 images, named `id_sector_site_date_treatment_size.png`:
  - Card 01, Montérégie (agriculture): true colour, false colour, NDVI and duotone, 700 × 580 px.
  - Card 02, Malartic (mining): the same four treatments, 700 × 580 px.
  - Hero 09, Mont Saint-Hilaire: true colour and duotone, 1000 × 1000 px.
- [`deliverables/metadata.csv`](deliverables/metadata.csv): one row per image (sector, area, centre in WGS 84, satellite, scene date, product ID, tile, CRS, treatment, size and source), saved as UTF-8 with BOM so Excel shows accents correctly.
- [`maps/`](maps/): the contact sheet and the NDVI histograms.
- [`project/`](project/): the QGIS project `sentinel2_series.qgz` (three print layouts and nine map themes), the four layer styles (`.qml`) and the three crop extents (`.gpkg`).

## How to reproduce

1. **Environment**: install QGIS 3.44, then create the Python environment from the repository root with `conda env create -f environment.yml` and activate it with `conda activate gis`.
2. **Data**: `data/` is not in the repository (the two scenes take about 2 GB). Download both scenes from the [Copernicus Browser](https://browser.dataspace.copernicus.eu) using the product IDs in `deliverables/metadata.csv`, save the `.SAFE.zip` files in `data/raw/` and extract them with `python scripts/unzip_scene.py`.
3. **Band stacks and NDVI**: build the two VRTs and the two NDVI GeoTIFFs in `data/processed/` as in *Method* (steps 2 and 4), with these exact names, because the QGIS project looks for them there:
    - `monteregie_20250822_b02_b03_b04_b08_32618.vrt` and `monteregie_20250822_ndvi_32618.tif`
    - `abitibi_20250917_b02_b03_b04_b08_32617.vrt` and `abitibi_20250917_ndvi_32617.tif`
4. **Export**: open `project/sentinel2_series.qgz` in QGIS, open the Python Console (*Plugins* → *Python Console*) and run `scripts/export_layouts.py` from its editor. It writes the 10 PNGs to `deliverables/` at 25.4 dpi. Exporting from the layout dialog gives 688 × 570 px cards instead of 700 × 580, because the dialog only stores whole dpi values.
5. **Table, preview and checks**: with the `gis` environment active, from this folder:
    - `python scripts/make_metadata_table.py` and `python scripts/make_preview.py` rebuild `deliverables/metadata.csv` and the contact sheet.
    - `python scripts/check_image_sizes.py`, `python scripts/check_cloud_scl.py` and `python scripts/plot_ndvi_histograms.py` repeat the checks in *Validation*.

With QGIS 3.44 on macOS, re-running the export gave PNGs identical pixel by pixel to the delivered ones, and the checks give the figures in *Validation*.

## Limitations

- **Water in NDVI**: the ramp starts at 0, so water (NDVI below 0) shows in the same red as bare soil. A website card does not need to tell them apart; an analysis map would need its own colour for negative values.
- **Duotone stretch**: card 01 and hero 09 were stretched on the visible canvas, card 02 on the crop. Computed on the crop, 01 and 09 would be 2598–6096 and 1633–5896 instead of 2333–6060 and 1272–5934. The values are stored in the QGIS project, so the export is still reproducible; only the method differs.
- **No georeference in the PNGs**: they are web images without a world file. The location of each one is in `deliverables/metadata.csv` and in the extent GeoPackages.
- **Absolute paths in the VRTs**: *Build Virtual Raster* stored the full path of each band file, so the VRTs only work on the computer that built them. That is why *How to reproduce* rebuilds them instead of sharing them.
- **Scope**: three sites and ten images of the series. Other sites follow the same steps: a scene, a VRT, an extent GeoPackage and a print layout.

## AI-assisted workflow

I used an AI assistant (Claude) as a tutor: it explained and sometimes demonstrated each step, and I repeated and ran every step myself. I log the assistant's mistakes and how they were caught. Three from this project:

- It wrote that Sentinel-2 L2A comes in 13 bands. Listing the band files in the downloaded scene gave 12: B10 (cirrus) is not in L2A. Lesson: take every figure in a README from the data files.
- It described the project as one print layout per image size. The saved project has three: the two cards share a size but not a layout, because the Malartic map is in UTM zone 17. Lesson: check documentation against the saved project, not against memory.
- It documented the PNG export at 25.4 dpi as a layout setting. The saved layouts stored 300 dpi, and the layout panel only stores whole numbers (25.4 becomes 25 and gives 688 × 570 px). Now `scripts/export_layouts.py` sets 25.4 dpi, and its output is identical pixel by pixel to the deliverables. Lesson: a result that depends on a manual step is not saved in the project; keep settings in files.
