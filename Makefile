# ⚙️ Environment variables
APP_PROD_MODE ?= prod

# 📂 Paths
PY_IMPORT_APP_PATH      ?= .
PY_IMPORT_SUB_APP_PATH  ?= src/apps
APP_ENTRY_POINT         ?= src/main.py
SUB_APP_ENTRY_POINT     ?= $(PY_IMPORT_SUB_APP_PATH)/$(SUB_APP)/app.py
CACHE_DIR               ?= ./.cache

# 📚 Documentation
.PHONY: help
help:
	@echo "Usage:"
	@echo "  make [command]\n"
	@echo "Available Commands:"
	@echo "  clean-pycache       - 🗑️ remove __pycache__ directories"
	@echo "  check-format        - 🔎 check code format"
	@echo "  check               - 🔎 check code format and detect linters rules violations"
	@echo "  check-fix           - 🔎 fix code format and auto-fixable linters rules violations"
	@echo "  all-tests           - 🧪 run all python tests"
	@echo "  run-app-dev         - 🚀 run sub-app specified by SUB_APP environment variable (e.g. tic_tac_toe) in development mode"
	@echo "  run-app-dev-reload  - 🚀 run sub-app specified by SUB_APP environment variable in development mode with auto-reloading"
	@echo "  run-app-prod        - 🚀 run sub-app specified by SUB_APP environment variable in production mode"
	@echo "  run-apps-dev        - 🚀 run App Hub Backend with sub-apps in development mode"
	@echo "  run-apps-dev-reload - 🚀 run App Hub Backend with sub-apps in development mode with auto-reloading"
	@echo "  run-apps-prod       - 🚀 run App Hub Backend with sub-apps in production mode"
	@echo "  all-up              - ⬆️ start all services related to the App Hub Backend using docker compose"
	@echo "  all-build-up        - 🔄 rebuild and start all services related to the App Hub Backend using docker compose"
	@echo "  all-down            - ⬇️ stop all services related to the App Hub Backend using docker compose"
	@echo "  db-up               - 💾 start database service using docker compose"
	@echo "\nUse \"make help\" for more information about available commands."

# 🗑️ Cleaners
.PHONY: clean-pycache
clean-pycache:
	@find . -type d -name __pycache__ -exec rm -rf {} +

# 🔎 Code Quality
.PHONY: check check-format check-fix
check-format:
	@uv run ruff format --diff .

check: check-format
	@uv run ruff check .

check-fix:
	@uv run ruff format . \
		&& uv run ruff check --fix .

# 🧪 Tests execution
.PHONY: all-tests
all-tests:
	@uv run pytest

# 🚀 Launch specific sub-app
.PHONY: run-apps-dev run-apps-dev-reload run-apps-prod
run-app-dev:
	@PYTHONPATH=$(PY_IMPORT_SUB_APP_PATH) \
		uv run $(SUB_APP_ENTRY_POINT)

run-app-dev-reload:
	@PYTHONPATH=$(PY_IMPORT_SUB_APP_PATH) \
		uv run watchfiles \
			src.app.$(SUB_APP).app.main \
			$(PY_IMPORT_SUB_APP_PATH)/$(SUB_APP) \
			--target-type function \
			--verbosity info

run-app-prod:
	@APP_MODE=$(APP_PROD_MODE) PYTHONPATH=$(PY_IMPORT_SUB_APP_PATH) \
		uv run python -OO -q -X no_debug_ranges $(SUB_APP_ENTRY_POINT)

# 🚀 Launch App Hub Backend (with all sub-apps)
.PHONY: run-apps-dev run-apps-dev-reload run-apps-prod
run-apps-dev:
	@PYTHONPATH=$(PY_IMPORT_APP_PATH) \
		uv run $(APP_ENTRY_POINT)

run-apps-dev-reload:
	@PYTHONPATH=$(PY_IMPORT_APP_PATH) \
		uv run watchfiles \
			src.main.main \
			src/ \
			--target-type function \
			--verbosity info

run-apps-prod:
	@APP_MODE=$(APP_PROD_MODE) PYTHONPATH=$(PY_IMPORT_APP_PATH) \
		uv run python -OO -q -X no_debug_ranges $(APP_ENTRY_POINT)

# 🚀 Launch App Hub Backend services in Docker containers
.PHONY: all-up all-up-build all-down db-up
all-up:
	@docker compose --file=docker/docker-compose.yaml up --detach

all-build-up:
	@docker compose --file=docker/docker-compose.yaml up --detach --build

all-down:
	@docker compose --file=docker/docker-compose.yaml down

db-up:
	@docker compose --file=docker/docker-compose.yaml up --detach database
