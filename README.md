# Autonomous Multi-Agent Research System (FastAPI + LangGraph)

[![LangGraph](https://img.shields.io/badge/Orchestration-LangGraph%20v0.2+-blueviolet)](https://github.com/langchain-ai/langgraph)
[![FastAPI](https://img.shields.io/badge/Backend-FastAPI-009688)](https://fastapi.tiangolo.com/)
[![Streamlit](https://img.shields.io/badge/Frontend-Streamlit-FF4B4B)](https://streamlit.io/)
[![Python 3.11+](https://img.shields.io/badge/Python-3.11+-blue)](https://www.python.org/)

An autonomous **Multi-Agent Deep Research System** built with **FastAPI**, **LangGraph**, and **Streamlit**. The system separates concerns between a scalable REST API backend and an interactive frontend dashboard.

---

## 🌟 Key Features & Architecture

- **FastAPI REST Backend (`server.py`)**:
  - Asynchronous background task execution for research jobs.
  - Endpoints for task creation (`POST /api/research`), real-time polling (`GET /api/research/{task_id}`), report archive retrieval (`GET /api/reports`), and health checks (`GET /health`).
  - Full CORS middleware support.
- **State-Graph Workflow Architecture (LangGraph)**:
  - Dynamic state management, feedback routing, and checkpoint memory (`MemorySaver`).
  - Specialized AI Agents: 🎯 Planner, 🔍 Searcher, 📊 Analyst, ✍️ Writer, and 🧐 Reviewer.
- **Streamlit Frontend Dashboard (`app.py`)**:
  - Connects directly to the FastAPI REST API server.
  - Real-time task progress bar, evidence explorer, state graph metadata viewer, and report exporter.
- **CLI Interface (`cli.py`)**:
  - Standalone terminal tool for executing research workflows directly.

---

## 📐 Architecture Overview

```mermaid
graph LR
    User[Streamlit Frontend app.py] -->|REST API| FastAPI[FastAPI Backend server.py]
    FastAPI -->|Executes| LangGraph[LangGraph StateGraph Engine]
    LangGraph --> Planner[Planner Agent]
    LangGraph --> Searcher[Search & Harvester]
    LangGraph --> Analyst[Analyst Agent]
    LangGraph --> Writer[Writer Agent]
    LangGraph --> Reviewer[Reviewer Agent]
```

---

## ⚡ Quick Start

### 1. Installation
```bash
git clone https://github.com/VickyJayraj/Multi-Agent-Research-System.git
cd Multi-Agent-Research-System

pip install -r requirements.txt
```

### 2. Start the FastAPI Backend Server
```bash
python server.py
# Server running at http://localhost:8000
# OpenAPI Docs available at http://localhost:8000/docs
```

### 3. Start the Streamlit Frontend
In a separate terminal window:
```bash
streamlit run app.py
# Open browser at http://localhost:8501
```

### 4. CLI Usage (Optional)
```bash
python cli.py --topic "Agentic AI Frameworks 2026"
```

---

## 🧪 Running Tests

Execute unit & integration tests using `pytest`:

```bash
pytest
```

---

## 📄 API Documentation

- `POST /api/research`: Initiate background research task.
- `GET /api/research/{task_id}`: Poll task status, logs, and final report.
- `GET /api/reports`: List all generated markdown reports.
- `GET /api/reports/{filename}`: Fetch markdown report contents.
- `GET /health`: Health check endpoint.
