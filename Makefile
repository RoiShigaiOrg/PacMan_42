UV_PYTHON = uv run
MAIN = pac-man.py
CONFIG = config.json
SCRIPT = pacman.spec
RELEASE_DIR = release
PACKAGE_DIR = $(RELEASE_DIR)/PacMan_42

all: install run

run:
	$(UV_PYTHON) $(MAIN) $(CONFIG)

install:
	uv sync

lint:
	$(UV_PYTHON) flake8 Engine Game $(MAIN)
	$(UV_PYTHON) mypy Engine Game $(MAIN)

lint-strict:
	$(UV_PYTHON) flake8 Engine Game $(MAIN)
	$(UV_PYTHON) mypy Engine Game $(MAIN) --strict

release:
	rm -rf "$(PACKAGE_DIR)"
	$(UV_PYTHON) pyinstaller --noconfirm --distpath "$(RELEASE_DIR)" $(SCRIPT)
	cp -R assets score "$(PACKAGE_DIR)/"
	cp config.json "$(PACKAGE_DIR)/config.json"

debug:
	$(UV_PYTHON) pdb src

test:
	$(UV_PYTHON) pytest tests

clean:
	find . -type f -name '*.py[co]' -delete -o -type d -name __pycache__ -delete
	rm -rf .mypy_cache .pytest_cache build dist *.egg-info

fclean: clean
	rm -rf $(RELEASE_DIR) build
