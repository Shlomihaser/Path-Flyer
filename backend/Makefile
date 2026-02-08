.PHONY: run db-up db-down db-reset install

run:
	./venv/Scripts/python main.py

db-up:
	cd .. && docker-compose up -d

db-down:
	cd .. && docker-compose down

db-reset:
	cd .. && docker-compose down -v && docker-compose up -d

install:
	pip install -r requirements.txt
