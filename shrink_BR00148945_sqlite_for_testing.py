"""Create a minimal single-image test database from BR00148945.sqlite.

BR00148945.sqlite is ~62GB, so a naive shutil.copy() + DELETE + VACUUM
(as in CytoTable's shrink_*.py reference) would require reading and
writing the full 62GB multiple times. Instead, this script ATTACHes the
source database read-only and INSERTs only the rows for one ImageNumber
directly into a freshly-created destination database. Since ImageNumber
is the leading column of the primary key on Per_Cells/Per_Nuclei/
Per_Cytoplasm (and is indexed on Per_Relationships), SQLite seeks
straight to the matching rows via those indexes rather than scanning
the full tables.
"""

import os
import sqlite3

SRC = "BR00148945.sqlite"
DST = "BR00148945_image1.sqlite"
IMAGE_NUMBER = 1

IMAGE_FILTERED_TABLES = ["Per_Cells", "Per_Nuclei", "Per_Cytoplasm"]
FULL_COPY_TABLES = ["Per_RelationshipTypes", "Experiment", "Experiment_Properties", "Per_Experiment"]

if os.path.exists(DST):
    os.remove(DST)

con = sqlite3.connect(DST, uri=True)
cur = con.cursor()
cur.execute(f"ATTACH DATABASE 'file:{SRC}?mode=ro' AS src")

# Recreate the full source schema (tables/indexes first, views last) so the
# destination is structurally identical to the source.
objects = cur.execute(
    """
    SELECT type, name, sql FROM src.sqlite_master
    WHERE sql IS NOT NULL AND name NOT LIKE 'sqlite_%'
    ORDER BY CASE type WHEN 'table' THEN 0 WHEN 'index' THEN 1 WHEN 'view' THEN 2 ELSE 3 END
    """
).fetchall()

for type_, name, sql in objects:
    if type_ != "view":
        cur.execute(sql)

cur.execute("INSERT INTO Per_Image SELECT * FROM src.Per_Image WHERE ImageNumber = ?", (IMAGE_NUMBER,))

for table in IMAGE_FILTERED_TABLES:
    cur.execute(f"INSERT INTO {table} SELECT * FROM src.{table} WHERE ImageNumber = ?", (IMAGE_NUMBER,))

cur.execute(
    "INSERT INTO Per_Relationships SELECT * FROM src.Per_Relationships WHERE image_number1 = ? OR image_number2 = ?",
    (IMAGE_NUMBER, IMAGE_NUMBER),
)

for table in FULL_COPY_TABLES:
    cur.execute(f"INSERT INTO {table} SELECT * FROM src.{table}")

for type_, name, sql in objects:
    if type_ == "view":
        cur.execute(sql)

con.commit()
cur.execute("DETACH DATABASE src")
con.execute("VACUUM")
con.commit()
con.close()

print(f"Wrote {DST}")
