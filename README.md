# 🔍 OpsDrishti

**AI-Powered CI/CD Observability and Failure Diagnosis Platform**

Built with **FastAPI + LangChain** (backend), **React + Vite** (frontend), and **Google Gemini** as the LLM engine.

![Status](https://img.shields.io/badge/Status-Production_Ready-brightgreen) ![Python](https://img.shields.io/badge/Python-3.12-blue) ![React](https://img.shields.io/badge/React-19-61DAFB) ![Gemini](https://img.shields.io/badge/LLM-Gemini_2.5_Flash-purple)

---

## ✨ Features

- **💬 Chat Assistant** — Conversational AI for DevOps queries with streaming responses
- **🔍 Build Log Analyzer** — AI-powered Jenkins log analysis with root cause detection and fix suggestions
- **⚙️ Pipeline Generator** — Generate production-ready Jenkinsfiles and Dockerfiles
- **📊 Dashboard** — Build stats, success rates, and recent build history
- **🔗 Jenkins Integration** — Connect to Jenkins for live build data (with demo mode fallback)

## 🏗️ Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | FastAPI + LangChain + Python 3.12 |
| Frontend | React 19 + Vite + Vanilla CSS |
| LLM | Google Gemini 2.5 Flash |
| CI/CD | Jenkins (Declarative Pipeline) |
| Containerization | Docker + Docker Compose |
| Cloud | AWS (EC2, ECS, S3) |

## 🚀 Quick Start

### Prerequisites
- Python 3.12+
- Node.js 20+
- Docker & Docker Compose (optional)
- Google Gemini API key from [Google AI Studio](https://aistudio.google.com/)

### 1. Clone & Setup

```bash
git clone https://github.com/Daksha009/OpsDrishti.git
cd OpsDrishti
```

### 2. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # macOS/Linux

# Install dependencies
pip install -r requirements.txt

# Configure environment
copy .env.example .env
# Edit .env and add your GOOGLE_API_KEY

# Start the backend
uvicorn app.main:app --reload --port 8000
```

### 3. Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Start the dev server
npm run dev
```

### 4. Open the Dashboard

Visit **http://localhost:5173** in your browser.

---

### 🐳 Docker Compose (Full Stack)

```bash
# Start everything (backend + frontend + Jenkins)
docker-compose up -d

# Access:
# Frontend: http://localhost:3000
# Backend API: http://localhost:8000/docs
# Jenkins: http://localhost:8080
```

## 📁 Project Structure

```
OpsDrishti/
├── backend/               # FastAPI + LangChain backend
│   ├── app/
│   │   ├── api/routes/    # API endpoints (chat, analyzer, generator, jenkins)
│   │   ├── chains/        # LangChain chains (chat agent, log analyzer, generators)
│   │   ├── prompts/       # Prompt templates for each feature
│   │   ├── services/      # Jenkins service client
│   │   ├── models/        # SQLAlchemy database models
│   │   ├── schemas/       # Pydantic request/response schemas
│   │   ├── config.py      # Pydantic settings
│   │   └── main.py        # FastAPI app entry point
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/              # React (Vite) dashboard
│   ├── src/
│   │   ├── features/      # Dashboard, Chat, Analyzer, Generator pages
│   │   ├── components/    # Shared UI components
│   │   ├── layouts/       # Main layout with sidebar + navbar
│   │   └── utils/         # API client utilities
│   └── Dockerfile
├── jenkins/               # Jenkins pipeline configurations
│   ├── Jenkinsfile        # CI/CD pipeline for this project
│   └── sample-pipelines/  # Example pipelines (Node.js, Python)
├── docker-compose.yml     # Production stack
└── docker-compose.dev.yml # Development overrides
```

## 🔌 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/health` | Health check |
| POST | `/api/chat/` | Send chat message |
| POST | `/api/chat/stream` | Stream chat response (SSE) |
| POST | `/api/analyze/log` | Analyze build log |
| POST | `/api/analyze/jenkins` | Analyze Jenkins build |
| POST | `/api/generate/jenkinsfile` | Generate Jenkinsfile |
| POST | `/api/generate/dockerfile` | Generate Dockerfile |
| GET | `/api/jenkins/jobs` | List Jenkins jobs |
| GET | `/api/jenkins/dashboard/stats` | Dashboard statistics |

Full API docs available at **http://localhost:8000/docs** (Swagger UI)

## 📝 License

MIT
