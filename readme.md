# Resume Translator - Gunicorn Deployment Guide

## Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Set Up Environment Variables

Your `.env` file should contain:
```
ANTHROPIC_API_KEY=sk-ant-your-actual-key-here
```

### 3. Run with Gunicorn

**Use the start command**
```bash
gunicorn -c gunicorn_config.py app:app
```

**Option:2**
```bash
gunicorn --bind 0.0.0.0:8000 --workers 4 --timeout 120 app:app
```

The app will be available at `http://localhost:8000`