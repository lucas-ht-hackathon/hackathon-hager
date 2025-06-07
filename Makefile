.PHONY: all
all: down dev

.PHONY: dev
dev: down
	@echo "Starting Docker compose in development mode..."
	docker compose -f compose.yaml -f compose.dev.yaml up --build --watch

.PHONY: prod
prod: down
	@echo "Starting Docker compose in production mode..."
	docker compose -f compose.yaml up --build --detach

.PHONY: down
down:
	@echo "Stopping Docker compose..."
	docker compose -f compose.yaml -f compose.dev.yaml down --remove-orphans
