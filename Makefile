dev-backend:
	python -m uvicorn backend.main:app --reload --port 8000

dev-frontend:
	cd frontend && npm run dev

build:
	cd frontend && npm install && npm run build

start:
	cd frontend && npm run build && cd .. && python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000
