COMPOSE = docker compose -f docker/docker-compose.yml $(if $(wildcard .env),--env-file .env,)

.PHONY: help up down logs shell test dev eval

help: ## Komutları listele
	@grep -E '^[a-z]+:.*##' Makefile | awk -F':.*## ' '{printf "  make %-8s %s\n", $$1, $$2}'

up: ## Sanal cihazı başlat (http://localhost)
	$(COMPOSE) up --build

down: ## Sanal cihazı durdur
	$(COMPOSE) down

logs: ## Uygulama günlüklerini izle
	$(COMPOSE) logs -f app

shell: ## Çalışan konteynere kabuk aç
	$(COMPOSE) exec app bash

test: ## Testleri konteynerde çalıştır
	$(COMPOSE) run --rm app pytest -q app/tests

dev: ## Docker'sız yerel sunucu (http://localhost:8000)
	HW_MODE=sim CONTENT_DIR=content uvicorn app.main:app --reload --port 8000

eval: ## 100 komutluk ölçümü çalıştır (sanal cihaz açıkken)
	python3 eval/olcum.py --adres http://localhost
