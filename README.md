# BioScan AI

**Decoding the chemistry of your food into the language of your body.**

BioScan AI is an intelligent health-tech mobile application that combines OCR, barcode scanning, and AI-powered analysis to provide personalized health impact assessments for food products.

## Project Structure

```
bioscan-ai/
├── backend/                 # FastAPI backend
│   ├── app/
│   │   ├── api/            # REST API endpoints
│   │   ├── core/           # Configuration and settings
│   │   ├── models/         # Pydantic data models
│   │   ├── services/       # Business logic (Claude API, Vector DB)
│   │   └── utils/          # Utility functions
│   ├── data/               # Seed data and database files
│   ├── tests/              # Pytest test suites
│   ├── requirements.txt    # Python dependencies
│   └── .env.example        # Environment template
│
├── frontend/               # Flutter mobile app
│   ├── lib/
│   │   ├── config/        # App constants and theme
│   │   ├── models/        # Dart data models
│   │   ├── services/      # API and scan services
│   │   ├── presentation/  # UI screens and widgets
│   │   │   ├── screens/
│   │   │   └── widgets/
│   │   └── main.dart      # App entry point
│   ├── assets/            # Images, fonts, animations
│   ├── pubspec.yaml       # Flutter dependencies
│   └── test/              # Flutter tests
│
└── shared/                # Shared documentation and scripts
    ├── docs/
    └── scripts/
```

## Features

### Core Capabilities
- **Deep-Scan Engine**: Barcode + OCR scanning with ML Kit
- **Personalized Threat Detection**: Health profile-based alerts
- **Bio-Impact Visualizer**: Interactive body map showing ingredient effects
- **Alternative Recommendations**: Cleaner product suggestions
- **Historical Tracking**: Cumulative dietary impact over time

### Technical Highlights
- **RAG-Powered Analysis**: Vector database + Claude API for accurate ingredient analysis
- **Real-time Processing**: < 5 second scan-to-results latency
- **Offline Support**: Last 20 scans accessible without connectivity
- **Privacy-First**: Health data never sold or shared

## Quick Start

### Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with your ANTHROPIC_API_KEY

# Run the server
python -m app.main
```

Backend will be available at `http://localhost:8000`
API docs at `http://localhost:8000/docs`

### Frontend Setup

```bash
cd frontend

# Install dependencies
flutter pub get

# Configure environment
cp .env.example .env

# Run the app
flutter run
```

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/health` | GET | Health check |
| `/api/v1/scan/analyze` | POST | Analyze a single product |
| `/api/v1/scan/batch` | POST | Analyze multiple products (max 20) |

## Configuration

### Environment Variables

**Backend (.env)**
```
ANTHROPIC_API_KEY=your_api_key
HOST=0.0.0.0
PORT=8000
DEBUG=false
DATABASE_URL=sqlite+aiosqlite:///./data/bioscan.db
VECTOR_DB_PATH=./data/vector_db
```

**Frontend (.env)**
```
API_BASE_URL=http://localhost:8000
ENVIRONMENT=development
```

## Development

### Running Tests

```bash
# Backend
cd backend
pytest

# Frontend
cd frontend
flutter test
```

### Code Generation

```bash
# Flutter models (JSON serialization)
cd frontend
flutter pub run build_runner build --delete-conflicting-outputs
```

## Tech Stack

### Backend
- **Framework**: FastAPI (Python)
- **AI**: Anthropic Claude API
- **Vector DB**: ChromaDB
- **Logging**: Loguru

### Frontend
- **Framework**: Flutter 3.x
- **State Management**: Riverpod
- **Camera/OCR**: camera, google_mlkit_text_recognition
- **Charts**: fl_chart
- **Navigation**: go_router

## License

Confidential - Internal Use Only

---

*BioScan AI provides educational information about food ingredients. It is not a medical device and does not provide medical diagnosis, treatment, or advice.*
