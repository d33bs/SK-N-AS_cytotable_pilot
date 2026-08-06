"""Convert the single-image SQLite subset (BR00148945_image1.sqlite) to a
compartments-only Parquet file using CytoTable, with no image export.

Used as a timing baseline against convert_image1_to_iceberg.py: this measures
just the compartment join (Per_Cells/Per_Nuclei/Per_Cytoplasm/Per_Image), with
none of the image-crop/OME-Arrow cost.
"""

import pathlib

import cytotable

SQLITE_FILE = pathlib.Path("BR00148945_image1.sqlite")
DEST_PATH = pathlib.Path("BR00148945_image1.parquet")

if __name__ == "__main__":
    if SQLITE_FILE.name == "BR00148945.sqlite":
        raise ValueError("Refusing to run against the full plate SQLite file.")
    if not SQLITE_FILE.exists():
        raise FileNotFoundError(f"{SQLITE_FILE} not found; run `make shrink` first.")

    result = cytotable.convert(
        source_path=str(SQLITE_FILE),
        source_datatype="sqlite",
        dest_path=str(DEST_PATH),
        dest_datatype="parquet",
        preset="cellprofiler_sqlite",
    )
    print(result)
