"""Verify that the Iceberg warehouse's joined_profiles table correctly
reflects the single-cell objects in the source SQLite subset.

Checks:
  - joined_profiles row count matches Per_Cytoplasm row count in the SQLite
    (Cytoplasm is CellProfiler's tertiary object, one row per single cell).
  - No duplicate Metadata_ObjectID values (the join didn't fan out rows).
  - No duplicate (Metadata_ImageNumber, Cytoplasm_Number_Object_Number)
    combinations (each single-cell object appears exactly once).
"""

import argparse
import pathlib
import sqlite3
import sys

import cytotable

DEFAULT_SQLITE_FILE = pathlib.Path("BR00148945_image1.sqlite")
DEFAULT_WAREHOUSE_PATH = pathlib.Path("BR00148945_image1_iceberg_warehouse")


def verify(sqlite_file: pathlib.Path, warehouse_path: pathlib.Path) -> bool:
    with sqlite3.connect(f"file:{sqlite_file}?mode=ro", uri=True) as con:
        expected_count = con.execute("SELECT COUNT(*) FROM Per_Cytoplasm").fetchone()[0]

    table = cytotable.read_table(str(warehouse_path), "joined_profiles")
    actual_count = len(table)

    duplicate_object_ids = 0
    if "Metadata_ObjectID" in table.columns:
        duplicate_object_ids = int(table["Metadata_ObjectID"].duplicated().sum())

    key_columns = [
        column
        for column in ("Metadata_ImageNumber", "Cytoplasm_Number_Object_Number")
        if column in table.columns
    ]
    duplicate_keys = (
        int(table.duplicated(subset=key_columns).sum()) if key_columns else None
    )

    checks = [
        (
            "row count matches Per_Cytoplasm",
            actual_count == expected_count,
            f"joined_profiles={actual_count}, Per_Cytoplasm={expected_count}",
        ),
        (
            "no duplicate Metadata_ObjectID",
            duplicate_object_ids == 0,
            f"{duplicate_object_ids} duplicates",
        ),
        (
            "no duplicate (ImageNumber, Cytoplasm_Number_Object_Number)",
            duplicate_keys in (0, None),
            f"{duplicate_keys} duplicates" if duplicate_keys is not None else "key columns not present",
        ),
    ]

    passed = True
    for name, ok, detail in checks:
        print(f"[{'PASS' if ok else 'FAIL'}] {name} ({detail})")
        passed = passed and ok

    return passed


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sqlite-file", type=pathlib.Path, default=DEFAULT_SQLITE_FILE)
    parser.add_argument("--warehouse-path", type=pathlib.Path, default=DEFAULT_WAREHOUSE_PATH)
    args = parser.parse_args()

    ok = verify(args.sqlite_file, args.warehouse_path)
    sys.exit(0 if ok else 1)
