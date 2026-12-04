# Подъём стенда: make up. Остановка: make down. База и картинки остаются.
# make up после старта показывает логи. Ctrl+C прерывает только вывод.
# Нужен заполненный .env. Сайт: https://127.0.0.1:8000/
# Остальные команды: make help

VENV=env/bookmarks
PY=$(VENV)/bin/python
PIP=$(VENV)/bin/pip
COMPOSE=docker compose

.PHONY: up down seed help install lint test logs migrate

up:
	$(COMPOSE) up --build -d && $(COMPOSE) logs -f

down:
	$(COMPOSE) down

seed:
	$(COMPOSE) exec -T web python bookmarks/manage.py seed

help:
	@echo "Команды:"
	@echo "  make install   — создать env/bookmarks и поставить зависимости"
	@echo "  make lint      — flake8"
	@echo "  make test      — pytest (нужна запущенная PostgreSQL)"
	@echo "  make up        — собрать и поднять сайт, базу и Redis, затем логи"
	@echo "  make down      — остановить контейнеры, база и картинки остаются"
	@echo "  make logs      — логи стенда"
	@echo "  make migrate   — миграции с хоста (нужна запущенная PostgreSQL)"
	@echo "  make seed      — тестовые люди в уже запущенном сайте, счётчики не затирает"

install:
	python3 -m venv $(VENV)
	$(PIP) install -r requirements.txt

lint:
	$(VENV)/bin/flake8

test:
	$(PY) -m pytest

logs:
	$(COMPOSE) logs -f

migrate:
	$(PY) bookmarks/manage.py migrate --noinput
