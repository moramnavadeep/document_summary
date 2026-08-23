# DocMind Makefile
# ──────────────────────────────────────────────────────────────────────────────
# Usage:
#   make setup        — bootstrap the full dev environment
#   make dev          — start all local dev services
#   make build        — build all packages
#   make test         — run all tests
#   make lint         — run linters
#   make docker-up    — start Docker Compose stack
#   make docker-down  — tear down Docker Compose stack
#   make format       — auto-format code
#   make migrate      — run DB migrations
#   make train-s1a    — run Stage 1A training (continued pre-training)
#   make train-s1b    — run Stage 1B training (HLM + GC adapters)
#   make train-sft    — run SFT training
#   make train-dpo    — run DPO alignment
#   make infer-local  — start local vLLM inference server
#   make eval         — run evaluation suite
# ──────────────────────────────────────────────────────────────────────────────

SHELL := /bin/bash
.DEFAULT_GOAL := help

# ── Colours ───────────────────────────────────────────────────────────────────
RESET  := \033[0m
BOLD   := \033[1m
GREEN  := \033[32m
YELLOW := \033[33m
CYAN   := \033[36m
RED    := \033[31m

# ── Config ────────────────────────────────────────────────────────────────────
PYTHON         := python3
UV             := uv
PNPM           := pnpm
DOCKER_COMPOSE := docker compose
PROJECT_ROOT   := $(shell pwd)
AI_DIR         := $(PROJECT_ROOT)/ai
APPS_DIR       := $(PROJECT_ROOT)/apps
INFRA_DIR      := $(PROJECT_ROOT)/infrastructure

# Training config (override on CLI, e.g. make train-s1a MODEL=docmind-l)
MODEL          ?= docmind-m
GPUS           ?= 8
DS_CONFIG      ?= ai/training/configs/deepspeed_zero3.json

# ── Env file ──────────────────────────────────────────────────────────────────
ifneq (,$(wildcard .env))
    include .env
    export
endif

# ── Phony targets ─────────────────────────────────────────────────────────────
.PHONY: help setup dev build test lint docker-up docker-down format migrate \
        train-s1a train-s1b train-sft train-dpo infer-local eval \
        clean clean-pyc clean-build db-shell redis-cli qdrant-health \
        generate-secret check-env pre-commit

# ── Help ──────────────────────────────────────────────────────────────────────
help:
	@echo ""
	@printf "$(BOLD)$(CYAN)DocMind$(RESET) — Document Intelligence Platform\n"
	@echo "──────────────────────────────────────────────────────────"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | \
		awk 'BEGIN {FS = ":.*?## "}; {printf "  $(GREEN)%-20s$(RESET) %s\n", $$1, $$2}'
	@echo ""

# ── Setup ─────────────────────────────────────────────────────────────────────
setup: check-env ## Bootstrap the full development environment
	@printf "$(BOLD)$(YELLOW)▶ Setting up DocMind dev environment...$(RESET)\n"
	# Python environment
	$(UV) venv --python 3.11 .venv
	$(UV) pip install -e ".[dev,train]"
	# Node / frontend
	$(PNPM) install
	# Git hooks
	$(PNPM) exec husky install || true
	# Copy env template if .env doesn't exist
	@test -f .env || cp .env.example .env
	@printf "$(GREEN)✓ Setup complete. Run 'make docker-up' then 'make dev'$(RESET)\n"

check-env: ## Verify required tools are installed
	@command -v $(PYTHON) >/dev/null 2>&1 || { echo "$(RED)python3 not found$(RESET)"; exit 1; }
	@command -v $(UV)     >/dev/null 2>&1 || { echo "$(RED)uv not found — install: curl -LsSf https://astral.sh/uv/install.sh | sh$(RESET)"; exit 1; }
	@command -v $(PNPM)   >/dev/null 2>&1 || { echo "$(RED)pnpm not found — install: npm i -g pnpm$(RESET)"; exit 1; }
	@command -v docker    >/dev/null 2>&1 || { echo "$(RED)docker not found$(RESET)"; exit 1; }
	@printf "$(GREEN)✓ All required tools present$(RESET)\n"

# ── Docker stack ──────────────────────────────────────────────────────────────
docker-up: ## Start the full local Docker Compose stack
	@printf "$(BOLD)$(YELLOW)▶ Starting Docker Compose stack...$(RESET)\n"
	$(DOCKER_COMPOSE) up -d --build --remove-orphans
	@printf "$(GREEN)✓ Stack running. Services:\n"
	@printf "  • PostgreSQL:  localhost:5432\n"
	@printf "  • Redis:       localhost:6379\n"
	@printf "  • Qdrant:      localhost:6333\n"
	@printf "  • Neo4j:       localhost:7474\n"
	@printf "  • MinIO:       localhost:9000 (console: 9001)\n"
	@printf "  • MLflow:      localhost:5000\n"
	@printf "  • Grafana:     localhost:3001\n"
	@printf "  • Prometheus:  localhost:9090\n$(RESET)"

docker-down: ## Tear down the Docker Compose stack (preserves volumes)
	@printf "$(BOLD)$(YELLOW)▶ Stopping Docker Compose stack...$(RESET)\n"
	$(DOCKER_COMPOSE) down
	@printf "$(GREEN)✓ Stack stopped$(RESET)\n"

docker-down-volumes: ## Tear down the Docker Compose stack AND delete all volumes
	@printf "$(BOLD)$(RED)▶ Stopping stack and removing volumes...$(RESET)\n"
	$(DOCKER_COMPOSE) down -v --remove-orphans
	@printf "$(GREEN)✓ Stack and volumes removed$(RESET)\n"

# ── Development ───────────────────────────────────────────────────────────────
dev: ## Start all dev servers (API + worker + frontend) in parallel
	@printf "$(BOLD)$(YELLOW)▶ Starting dev servers...$(RESET)\n"
	$(PNPM) dev

dev-api: ## Start only the FastAPI server with hot-reload
	$(UV) run uvicorn apps.api.app.main:app \
		--host 0.0.0.0 \
		--port 8000 \
		--reload \
		--reload-dir apps/api \
		--log-level debug

dev-worker: ## Start only the Celery worker
	$(UV) run celery -A apps.worker.celery_app worker \
		--loglevel=info \
		--concurrency=4 \
		-Q default,documents,embeddings

dev-frontend: ## Start only the Next.js dev server
	cd apps/web && $(PNPM) dev

# ── Build ─────────────────────────────────────────────────────────────────────
build: ## Build all packages (Python wheel + Next.js)
	@printf "$(BOLD)$(YELLOW)▶ Building all packages...$(RESET)\n"
	$(PNPM) build
	$(UV) build
	@printf "$(GREEN)✓ Build complete$(RESET)\n"

build-docker: ## Build all Docker images
	docker build -f infrastructure/docker/Dockerfile.api    -t docmind/api:latest    .
	docker build -f infrastructure/docker/Dockerfile.worker -t docmind/worker:latest .
	docker build -f infrastructure/docker/Dockerfile.docmind -t docmind/model:latest  .

# ── Test ──────────────────────────────────────────────────────────────────────
test: ## Run the full test suite
	@printf "$(BOLD)$(YELLOW)▶ Running tests...$(RESET)\n"
	$(UV) run pytest -x --tb=short
	@printf "$(GREEN)✓ Tests passed$(RESET)\n"

test-unit: ## Run only unit tests (fast, no external deps)
	$(UV) run pytest -x -m unit --tb=short -q

test-integration: ## Run integration tests (requires Docker stack)
	$(UV) run pytest -x -m integration --tb=short

test-e2e: ## Run end-to-end tests
	$(UV) run pytest -x -m e2e --tb=short -s

test-cov: ## Run tests with full coverage report
	$(UV) run pytest --cov=apps --cov=ai \
		--cov-report=html:coverage/html \
		--cov-report=term-missing

# ── Lint ──────────────────────────────────────────────────────────────────────
lint: ## Run all linters (ruff + mypy + eslint)
	@printf "$(BOLD)$(YELLOW)▶ Running linters...$(RESET)\n"
	$(UV) run ruff check apps/ ai/ infrastructure/
	$(UV) run mypy apps/ ai/ --ignore-missing-imports
	$(PNPM) lint
	@printf "$(GREEN)✓ Lint passed$(RESET)\n"

lint-python: ## Run Python linters only
	$(UV) run ruff check apps/ ai/ infrastructure/
	$(UV) run mypy apps/ ai/ --ignore-missing-imports

lint-frontend: ## Run frontend linters only
	$(PNPM) lint

# ── Format ────────────────────────────────────────────────────────────────────
format: ## Auto-format all code (ruff + prettier)
	@printf "$(BOLD)$(YELLOW)▶ Formatting code...$(RESET)\n"
	$(UV) run ruff format apps/ ai/ infrastructure/
	$(UV) run ruff check --fix apps/ ai/ infrastructure/
	$(PNPM) exec prettier --write "apps/web/**/*.{ts,tsx,json,css}" || true
	@printf "$(GREEN)✓ Format complete$(RESET)\n"

# ── Database ──────────────────────────────────────────────────────────────────
migrate: ## Run all pending Alembic database migrations
	@printf "$(BOLD)$(YELLOW)▶ Running migrations...$(RESET)\n"
	$(UV) run alembic upgrade head
	@printf "$(GREEN)✓ Migrations applied$(RESET)\n"

migrate-rollback: ## Roll back the last migration
	$(UV) run alembic downgrade -1

migrate-history: ## Show migration history
	$(UV) run alembic history --verbose

migrate-new: ## Create a new migration (MSG="description")
	@test -n "$(MSG)" || { echo "$(RED)Usage: make migrate-new MSG='your description'$(RESET)"; exit 1; }
	$(UV) run alembic revision --autogenerate -m "$(MSG)"

db-shell: ## Open a PostgreSQL shell
	$(DOCKER_COMPOSE) exec postgres psql -U docmind -d docmind

redis-cli: ## Open a Redis CLI
	$(DOCKER_COMPOSE) exec redis redis-cli

qdrant-health: ## Check Qdrant health
	@curl -s http://localhost:6333/healthz | python3 -m json.tool

init-infra: migrate ## Initialize all infrastructure (run migrations + Qdrant collections + Neo4j schema)
	@printf "$(BOLD)$(YELLOW)▶ Initializing Qdrant collections...$(RESET)\n"
	$(UV) run python infrastructure/qdrant/collections.py
	@printf "$(BOLD)$(YELLOW)▶ Applying Neo4j schema...$(RESET)\n"
	$(DOCKER_COMPOSE) exec neo4j cypher-shell -u neo4j -p "" < infrastructure/neo4j/schema.cypher || true
	@printf "$(GREEN)✓ Infrastructure initialized$(RESET)\n"

# ── Training ──────────────────────────────────────────────────────────────────
train-s1a: ## Stage 1A: Continued pre-training on domain corpus (ZeRO-3)
	@printf "$(BOLD)$(CYAN)▶ Launching Stage 1A training (MODEL=$(MODEL), GPUS=$(GPUS))...$(RESET)\n"
	$(UV) run torchrun \
		--nproc_per_node=$(GPUS) \
		--master_port=29500 \
		ai/training/stage1a_pretrain.py \
		--model $(MODEL) \
		--deepspeed $(DS_CONFIG) \
		--output_dir checkpoints/s1a-$(MODEL) \
		$(EXTRA_ARGS)

train-s1b: ## Stage 1B: HLM architecture + GC adapter warm-up
	@printf "$(BOLD)$(CYAN)▶ Launching Stage 1B training (MODEL=$(MODEL), GPUS=$(GPUS))...$(RESET)\n"
	$(UV) run torchrun \
		--nproc_per_node=$(GPUS) \
		--master_port=29501 \
		ai/training/stage1b_hlm.py \
		--model $(MODEL) \
		--deepspeed $(DS_CONFIG) \
		--output_dir checkpoints/s1b-$(MODEL) \
		$(EXTRA_ARGS)

train-sft: ## Stage 2: Supervised fine-tuning
	@printf "$(BOLD)$(CYAN)▶ Launching SFT training (MODEL=$(MODEL), GPUS=$(GPUS))...$(RESET)\n"
	$(UV) run torchrun \
		--nproc_per_node=$(GPUS) \
		--master_port=29502 \
		ai/training/stage2_sft.py \
		--model $(MODEL) \
		--deepspeed $(DS_CONFIG) \
		--output_dir checkpoints/sft-$(MODEL) \
		$(EXTRA_ARGS)

train-dpo: ## Stage 3: DPO alignment training
	@printf "$(BOLD)$(CYAN)▶ Launching DPO alignment (MODEL=$(MODEL), GPUS=$(GPUS))...$(RESET)\n"
	$(UV) run torchrun \
		--nproc_per_node=$(GPUS) \
		--master_port=29503 \
		ai/training/stage3_dpo.py \
		--model $(MODEL) \
		--deepspeed $(DS_CONFIG) \
		--output_dir checkpoints/dpo-$(MODEL) \
		$(EXTRA_ARGS)

# ── Inference ─────────────────────────────────────────────────────────────────
infer-local: ## Start local vLLM inference server
	@printf "$(BOLD)$(CYAN)▶ Starting vLLM inference server (MODEL=$(MODEL))...$(RESET)\n"
	$(UV) run python -m inference.serving.vllm_server \
		--model checkpoints/dpo-$(MODEL) \
		--host 0.0.0.0 \
		--port 8001 \
		--tensor-parallel-size $(GPUS) \
		--max-model-len 131072 \
		--gpu-memory-utilization 0.9 \
		--enable-prefix-caching

# ── Evaluation ────────────────────────────────────────────────────────────────
eval: ## Run full evaluation suite on all benchmarks
	@printf "$(BOLD)$(CYAN)▶ Running evaluation suite...$(RESET)\n"
	$(UV) run python ai/evaluation/run_evals.py \
		--model $(MODEL) \
		--checkpoint checkpoints/dpo-$(MODEL) \
		--benchmarks docvqa,infovqa,chartqa,docnli,contract_nli \
		--output results/eval-$(MODEL)-$(shell date +%Y%m%d-%H%M%S).json
	@printf "$(GREEN)✓ Evaluation complete. Check results/$(RESET)\n"

eval-docvqa: ## Run DocVQA evaluation only
	$(UV) run python ai/evaluation/run_evals.py \
		--model $(MODEL) \
		--checkpoint checkpoints/dpo-$(MODEL) \
		--benchmarks docvqa

# ── Security ──────────────────────────────────────────────────────────────────
generate-secret: ## Generate a secure random secret key
	@python3 -c "import secrets; print(secrets.token_urlsafe(64))"

security-scan: ## Run security scans (bandit + pip-audit)
	$(UV) run bandit -r apps/ ai/ -ll
	$(UV) run pip-audit

# ── Clean ─────────────────────────────────────────────────────────────────────
clean: clean-pyc clean-build ## Remove all build artifacts and caches
	@printf "$(GREEN)✓ Clean complete$(RESET)\n"

clean-pyc: ## Remove Python cache files
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".mypy_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".ruff_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true

clean-build: ## Remove build/dist directories
	rm -rf dist/ build/ *.egg-info/ coverage/ .next/

pre-commit: ## Run pre-commit checks manually
	$(UV) run ruff check apps/ ai/
	$(UV) run ruff format --check apps/ ai/
	$(UV) run mypy apps/ ai/ --ignore-missing-imports

# ── Docs ──────────────────────────────────────────────────────────────────────
docs-serve: ## Serve documentation locally
	$(UV) run mkdocs serve

docs-build: ## Build documentation
	$(UV) run mkdocs build
