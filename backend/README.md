# BioScan AI Backend

FastAPI backend for intelligent food ingredient analysis.

## Setup

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Copy environment template
cp .env.example .env

# Edit .env and add your ANTHROPIC_API_KEY
```

## Running

```bash
# Development mode with auto-reload
python -m app.main

# Or with uvicorn directly
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## API Documentation

Once running, visit:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Testing

```bash
pytest
```

## Project Structure

```
app/
├── api/           # REST endpoints
│   └── scan.py    # Scan analysis endpoints
├── core/          # Configuration
│   └── config.py  # Settings management
├── models/        # Pydantic models
│   └── scan.py    # Request/Response models
├── services/      # Business logic
│   ├── claude_service.py  # Claude API integration
│   ├── scan_service.py    # Scan orchestration
│   └── vector_store.py    # ChromaDB integration
└── utils/         # Helper functions
```

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `ANTHROPIC_API_KEY` | Required: Claude API key | - |
| `HOST` | Server host | `0.0.0.0` |
| `PORT` | Server port | `8000` |
| `DEBUG` | Debug mode | `false` |
| `LOG_LEVEL` | Logging level | `INFO` |
