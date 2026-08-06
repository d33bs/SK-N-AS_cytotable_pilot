UV := $(shell command -v uv 2>/dev/null)

.PHONY: install-uv install shrink convert convert-parquet verify clean

# Installs uv (https://astral.sh/uv) if it isn't already on PATH.
install-uv:
ifeq ($(UV),)
	@echo "uv not found, installing..."
	curl -LsSf https://astral.sh/uv/install.sh | sh
else
	@echo "uv already installed at $(UV)"
endif

# Syncs the project's Python environment/deps per pyproject.toml.
install: install-uv
	uv sync

# Builds BR00148945_image1.sqlite, a single-image subset of BR00148945.sqlite.
shrink: install
	uv run python shrink_BR00148945_sqlite_for_testing.py

# Converts BR00148945_image1.sqlite + images_ImageNumber1/ into an Iceberg
# warehouse via CytoTable. Never touches the original full-plate sqlite.
convert: install shrink
	uv run python convert_image1_to_iceberg.py

# Converts BR00148945_image1.sqlite into a compartments-only Parquet file
# via CytoTable (no image export) -- a timing baseline against `convert`.
convert-parquet: install shrink
	uv run python convert_image1_to_parquet.py

# Verifies joined_profiles in the Iceberg warehouse matches the single-cell
# object count in the source SQLite (see verify_warehouse.py).
verify: install
	uv run python verify_warehouse.py

clean:
	rm -f BR00148945_image1.sqlite
	rm -f BR00148945_image1.parquet
	rm -rf BR00148945_image1_iceberg_warehouse
