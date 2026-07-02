SHELL := /bin/bash

.PHONY: setup api ui

setup:
	python -m pip install -r backend/requirements.txt

api:
	cd backend && uvicorn app.main:app --reload

ui:
	cd frontend && npm install && npm run dev
