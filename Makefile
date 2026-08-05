UV := $(shell command -v uv 2>/dev/null)

.PHONY: install-uv install shrink convert clean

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

clean:
	rm -f BR00148945_image1.sqlite
	rm -rf BR00148945_image1_iceberg_warehouse
