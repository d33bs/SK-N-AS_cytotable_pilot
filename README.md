# SK-N-AS_cytotable_pilot

A pilot for running [CytoTable](https://github.com/cytomining/CytoTable) against SK-N-AS
Cell Painting data. `BR00148945.sqlite` (the full-plate CellProfiler SQLite export, ~62GB)
is too large to iterate on directly, so this repo works against a single-image subset:
all `Per_Image`/`Per_Cells`/`Per_Nuclei`/`Per_Cytoplasm`/`Per_Relationships` rows for one
image (well A01, site 1; 632 joined cell/nuclei/cytoplasm objects), plus that image's 6
matching source-channel TIFFs.

## Setup

Requires [uv](https://docs.astral.sh/uv/) (the `Makefile` installs it automatically if
it's missing).

```sh
make shrink   # build BR00148945_image1.sqlite from BR00148945.sqlite
make convert  # convert it to an Iceberg warehouse via CytoTable
```

## Benchmark results

Timings for converting the single-image dataset (632 objects, 6 source TIFFs) with
CytoTable, run on a 16-core / 62GB machine:

| Conversion | Output | Time |
|---|---|---|
| Compartments only | Parquet | **21s** |
| Compartments + image crops | Iceberg (serial image export) | **54m48s** |
| Compartments + image crops | Iceberg (parallel image export, [CytoTable PR #495](https://github.com/cytomining/CytoTable/pull/495)) | **9m44s** |

The compartments-only conversion (joining `Per_Cells`/`Per_Nuclei`/`Per_Cytoplasm`/
`Per_Image` into a single measurement table, no image data) is fast — it's a DuckDB join
over a few thousand rows. Nearly all the cost of the Iceberg conversion is in image
export: cropping each of the 632 objects out of its source TIFF and encoding it as an
OME-Arrow record. Parallelizing that crop work across worker processes (PR #495) cuts
that cost by roughly 5.6x.

Output row/column counts were verified identical between the serial and parallel image
export paths.
