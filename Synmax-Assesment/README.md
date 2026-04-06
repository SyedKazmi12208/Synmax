# Well Data API

This project extracts well data from the New Mexico OCD website, stores it in a SQLite database, and exposes it via a REST API using FastAPI.

---

## Setup Instructions

### 1. Clone the repository

```
git clone <your-repo-url>
cd <your-repo-folder>
````

---

### 2. Install dependencies

Using `uv` (recommended):

```bash

## Run following commands

uv venv

uv sync 

```

Or using pip:

```bash
pip install -r requirements.txt
```

---



## 🗄️ Step 1: Populate the Database

Run the scraper:

```bash
uv run python main.py
```

What this does:

* Reads API numbers from CSV
* Scrapes well data
* Stores results in `wells.db`

---

## 🌐 Step 2: Run the API

Start the FastAPI server:

```bash
uv run uvicorn api_app:app --reload
```

API will be available at:

```bash
http://127.0.0.1:8000
```

Swagger UI:

```bash
http://127.0.0.1:8000/docs
```

## Important Note

This scraper uses session cookies to bypass Cloudflare Turnstile.

A valid `session_cookies.json` file is required.
- Update cookies manually from browser extension (EditThisCookie)