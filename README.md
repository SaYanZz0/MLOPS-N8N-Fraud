# Bank Fraud Detection MLOps System

## Overview

This project is a complete MLOps system for real-time bank fraud detection. It includes:

- **ML Pipeline**: Feature engineering, PCA embedding, RandomForest classification.
- **Serving API**: FastAPI service for real-time predictions and feedback loop.
- **Web UI**: Streamlit application for transaction analysis.
- **Reporting**: Evidently AI dashboard for drift and performance monitoring.
- **AI Agent**: n8n workflow for automated customer support and human-in-the-loop feedback.

## Architecture

- `scripts/`: ML training and feature engineering.
- `serving/`: FastAPI application.
- `webapp/`: Streamlit application.
- `reporting/`: Evidently reporting service.
- `artifacts/`: Serialized models and scalers.
- `data/`: Reference and production data.

## Getting Started

### Prerequisites

- Docker & Docker Compose
- Python 3.10+ (for local development)

### Running the System

1. **Initialize Data & Models** (if not already done):

   ```bash
   # Already done during setup, but to re-run:
   python project/scripts/train.py
   ```

2. **Start Services**:
   Navigate to the `project` directory:

   ```bash
   cd project
   docker-compose up --build
   ```

3. **Access Interfaces**:
   - **Web UI**: http://localhost:8505
   - **Serving API Docs**: http://localhost:8005/docs
   - **Reporting Dashboard**: http://localhost:8006
   - **n8n Automation**: http://localhost:5679

### Workflow

1. Use the **Web UI** to simulate a transaction.
2. If High Risk, click **Notify Client**.
3. (Simulated) n8n Agent accepts the alert, sends email, and waits for feedback.
4. Feedback is sent to `POST /feedback` on the API (`http://localhost:8005/feedback`).
5. API appends to `prod_data.csv` and triggers retraining if threshold is met.
6. Check **Reporting Dashboard** (`http://localhost:8006`) for Data Drift.

## Monitoring

Reports are generated based on `data/ref_data.csv` vs `data/prod_data.csv`. The Reporting service automatically generates reports on startup or via scheduled scripts.
