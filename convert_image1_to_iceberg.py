"""Convert the single-image SQLite subset (BR00148945_image1.sqlite) to an
Iceberg warehouse using CytoTable, joining it with the matching source images.

Deliberately points at the shrunk single-image SQLite file produced by
shrink_BR00148945_sqlite_for_testing.py, never the original ~62GB
BR00148945.sqlite, since running CytoTable's per-image joins against the
full plate would be extremely slow and is unnecessary for this pilot.
"""

import pathlib

import cytotable

SQLITE_FILE = pathlib.Path("BR00148945_image1.sqlite")
IMAGE_DIR = pathlib.Path("images_ImageNumber1")
WAREHOUSE_PATH = pathlib.Path("BR00148945_image1_iceberg_warehouse")

if __name__ == "__main__":
    # Required: CytoTable's image-crop export can use a ProcessPoolExecutor
    # with the "spawn" start method, which re-imports this file in each
    # worker process. Without this guard, every worker would re-run the
    # whole pipeline (including spawning its own process pool) instead of
    # just the crop function it was spawned for.
    if SQLITE_FILE.name == "BR00148945.sqlite":
        raise ValueError("Refusing to run against the full plate SQLite file.")
    if not SQLITE_FILE.exists():
        raise FileNotFoundError(f"{SQLITE_FILE} not found; run `make shrink` first.")
    if not IMAGE_DIR.exists():
        raise FileNotFoundError(f"{IMAGE_DIR} not found.")

    result = cytotable.convert(
        source_path=str(SQLITE_FILE),
        source_datatype="sqlite",
        dest_path=str(WAREHOUSE_PATH),
        dest_backend="iceberg",
        dest_datatype="parquet",
        preset="cellprofiler_sqlite",
        image_dir=str(IMAGE_DIR),
    )
    print(result)
    print(cytotable.list_tables(WAREHOUSE_PATH))
