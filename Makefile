# breaking-lab — the everyday boot.
.DEFAULT_GOAL := help

help: ## show this help
	@grep -E '^[a-z-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN{FS=":.*?## "}{printf "  \033[36m%-10s\033[0m %s\n", $$1, $$2}'

boot: ## first-time / refresh: install the lightweight daily env
	uv sync

dev: ## edit the notebook locally with live reload (no agent pairing)
	uv run marimo edit notebook.py --watch

pair: ## ☀️  EVERYDAY: open the GUI with the MCP server on so the agent pairs live
	uv run marimo edit notebook.py --mcp --no-token -p 2718

dash: ## serve the notebook as a read-only data dashboard
	uv run marimo run notebook.py

fetch: ## download + compact BRACE keypoints into data/keypoints/*.parquet
	uv run python scripts/fetch_brace.py

ml: ## add the heavy ML deps (torch) — for training locally or before pushing to molab
	uv sync --extra ml

video: ## add yt-dlp (only if you ever need raw BRACE video for pixel overlays)
	uv sync --extra video

.PHONY: help boot dev pair dash fetch ml video
