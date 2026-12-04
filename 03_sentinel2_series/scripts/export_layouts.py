# Input: sentinel2_series.qgz open in QGIS (layouts and map themes).
# Output: the PNG images in deliverables/, exported at 25.4 dpi (1 mm = 1 px).
# Run from the QGIS Python Console: the layout dialog can only store whole dpi values.

from pathlib import Path

from qgis.core import QgsLayoutExporter, QgsProject

DPI = 25.4
FOLDER_NAME = "deliverables"
EXPORTS = [
    ("01_agriculture_monteregie_20250822_true_color_700x580", "card_700x580", "01_true_color"),
    ("01_agriculture_monteregie_20250822_false_color_700x580", "card_700x580", "01_false_color"),
    ("01_agriculture_monteregie_20250822_ndvi_700x580", "card_700x580", "01_ndvi"),
    ("01_agriculture_monteregie_20250822_duotone_700x580", "card_700x580", "01_duotone"),
    ("02_mining_malartic_20250917_true_color_700x580", "card_700x580_malartic", "02_true_color"),
    ("02_mining_malartic_20250917_false_color_700x580", "card_700x580_malartic", "02_false_color"),
    ("02_mining_malartic_20250917_ndvi_700x580", "card_700x580_malartic", "02_ndvi"),
    ("02_mining_malartic_20250917_duotone_700x580", "card_700x580_malartic", "02_duotone"),
    ("09_hero_mont_saint_hilaire_20250822_true_color_1000x1000", "hero_1000x1000", "01_true_color"),
    ("09_hero_mont_saint_hilaire_20250822_duotone_1000x1000", "hero_1000x1000", "09_duotone"),
]

project = QgsProject.instance()
output_folder = Path(project.homePath()).parent / FOLDER_NAME
output_folder.mkdir(exist_ok=True)

for file_stem, layout_name, theme in EXPORTS:
    layout = project.layoutManager().layoutByName(layout_name)
    map_item = layout.referenceMap()
    map_item.setFollowVisibilityPreset(True)
    map_item.setFollowVisibilityPresetName(theme)
    settings = QgsLayoutExporter.ImageExportSettings()
    settings.dpi = DPI
    output = output_folder / f"{file_stem}.png"
    result = QgsLayoutExporter(layout).exportToImage(str(output), settings)
    status = "✅" if result == QgsLayoutExporter.Success else "❌"
    print(f"{status} {output.name}")
