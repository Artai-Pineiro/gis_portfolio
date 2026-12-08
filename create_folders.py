from pathlib import Path

project = "04_nsrs2022_datum_shift"
base = Path(__file__).parent / project
print(base)

# Create the project folder inside gis_portfolio.
# Change the value of project above for each new project.
base.mkdir(parents=True, exist_ok=True)
subfolders = ["data/raw", "data/processed", "deliverables", "maps", "project", "scripts"]

# Create each subfolder and confirm that it exists.
for folder in subfolders:
    (base/folder).mkdir(parents=True, exist_ok=True)
    if (base/folder).exists():
        print(f"✅ {folder}")
    else:
        print(f"❌ {folder}")
