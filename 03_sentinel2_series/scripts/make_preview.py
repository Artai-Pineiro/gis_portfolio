# Input: 700x580 PNG cards in deliverables/.
# Output: maps/sentinel2_series_preview.png, a contact sheet (one row per site).

from pathlib import Path

from PIL import Image

PROJECT = Path(__file__).parent.parent
DELIVERABLES = PROJECT / "deliverables"
OUTPUT = PROJECT / "maps" / "sentinel2_series_preview.png"
CARDS = ["01_agriculture_monteregie_20250822", "02_mining_malartic_20250917"]
TREATMENTS = ["true_color", "false_color", "ndvi", "duotone"]
THUMB_WIDTH = 350
THUMB_HEIGHT = 290
GAP = 10

width = len(TREATMENTS) * THUMB_WIDTH + (len(TREATMENTS) - 1) * GAP
height = len(CARDS) * THUMB_HEIGHT + (len(CARDS) - 1) * GAP
sheet = Image.new("RGB", (width, height), "white")

for row, card in enumerate(CARDS):
    for column, treatment in enumerate(TREATMENTS):
        path = DELIVERABLES / f"{card}_{treatment}_700x580.png"
        with Image.open(path) as image:
            thumb = image.convert("RGB").resize(
                (THUMB_WIDTH, THUMB_HEIGHT), Image.Resampling.LANCZOS
            )
        x = column * (THUMB_WIDTH + GAP)
        y = row * (THUMB_HEIGHT + GAP)
        sheet.paste(thumb, (x, y))

sheet.save(OUTPUT)
print(f"✅ {OUTPUT.name}: {sheet.size[0]}x{sheet.size[1]}")
