# Code Optimisation & Complexity Explanation Assistant

**Course:** Generative AI Applications (BTIN337) — CIA-P  
**Project Title:** Code Optimisation and Complexity Explanation Assistant  
**Developer:** Individual College Submission  
**Live Backend:** [https://code-optimiser-api.vercel.app](https://code-optimiser-api.vercel.app)  

---

## 1. Project Overview

The **Code Optimisation and Complexity Explanation Assistant** is a full-stack developer assistant that evaluates source code across multiple languages, calculates Big-O time and space complexity, identifies algorithmic bottlenecks, and generates functionally equivalent optimized versions.

In addition to the React web interface, the system provides:
- A versioned REST API (`POST /api/v1/analyze`) secured with `X-API-Key` authentication.
- An outbound **Webhook delivery engine** (`/api/v1/webhooks`) that pushes **HMAC-SHA256 signed** notifications (`analysis.completed`) to third-party endpoints.
- Serverless-compatible in-memory rate limiting and read-only filesystem guards for Vercel.

---

## 2. Key Features

- **Multi-Language Support:** Python, JavaScript, Java, C++, and C.
- **Complexity Breakdown:** Worst-case Big-O notation (`O(1)`, `O(n)`, `O(n log n)`, `O(n^2)`, etc.) with step-by-step mathematical reasoning.
- **Bottleneck Detection:** Identifies quadratic iterations, unnecessary memory buffers, and early-exit opportunities.
- **Already-Optimal Recognition:** Detects when code is already optimal and avoids hallucinating changes.
- **Structured Error Handling:** Consistent JSON error contracts across all status codes (400, 401, 403, 404, 405, 413, 422, 429, 500, 502).
- **Prompt Injection Protection:** Code is isolated inside explicit `<code>...</code>` XML blocks and analyzed with temperature 0.2 in JSON mode.
- **SSRF-Protected Webhooks:** Blocks private/cloud-metadata IP ranges, requiring HTTPS for outbound webhook destinations.
- **In-Memory Rate Limiting:** Sliding-window per-instance rate limiter (30 requests/minute per IP) with `Retry-After` header.

---

## 3. Environment Variables Reference

| Variable | Required | Default | Description |
|---|---|---|---|
| `GEMINI_API_KEY` | **Yes** | `""` | Google Gemini API Key from Google AI Studio |
| `GEMINI_MODEL` | No | `gemini-3.5-flash-lite` | Gemini model identifier |
| `GEMINI_TIMEOUT` | No | `25` | Maximum seconds to wait for Gemini API |
| `API_KEYS` | **Yes** | `client_demo:key_demo_secret123` | Comma-separated `client_name:key` pairs for `/api/v1/*` |
| `ALLOWED_ORIGIN` | No | `http://localhost:5173,http://localhost:5174` | Allowed CORS origins (or `*` for public access) |
| `MAX_CODE_CHARS` | No | `8000` | Max character length allowed for submitted code |
| `PORT` | No | `5001` | Local Flask server port (5001 avoids macOS AirPlay) |
| `FLASK_DEBUG` | No | `False` | Enables Flask debug mode (keep False in production) |
| `RATE_LIMIT_REQUESTS`| No | `30` | Max requests allowed in sliding time window |
| `RATE_LIMIT_WINDOW`  | No | `60` | Duration of sliding window in seconds |

---

## 4. How to Run Locally

### 4.1 Backend Setup (Flask)
```bash
# 1. Navigate to backend directory
cd backend

# 2. Create and activate a Python 3.12+ virtual environment
python3 -m venv venv
source venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure local environment
cp .env.example .env
# Edit backend/.env and insert your real GEMINI_API_KEY

# 5. Start the backend server
python3 app.py
# Server starts on http://localhost:5001
```

### 4.2 Frontend Setup (React + Vite)
```bash
# 1. Navigate to frontend directory
cd frontend

# 2. Install Node dependencies
npm install

# 3. Start development server
npm run dev
# Open http://localhost:5173 in your browser
```

---

## 5. How to Run Automated Tests

The test suite contains 46 automated unit tests with mocks for Gemini (except one live connectivity test).

```bash
cd backend
source venv/bin/activate
python -m unittest discover -p "test_*.py" -v
```

### Testing with `curl` (No Postman required)

```bash
# Health Check
curl -X GET https://code-optimiser-api.vercel.app/api/health

# API Docs Discovery
curl -X GET https://code-optimiser-api.vercel.app/api/docs

# Website Analysis
curl -X POST https://code-optimiser-api.vercel.app/api/analyze \
  -H "Content-Type: application/json" \
  -d '{"language":"python","code":"def add(a,b): return a+b"}'

# Authenticated External API Analysis
curl -X POST https://code-optimiser-api.vercel.app/api/v1/analyze \
  -H "Content-Type: application/json" \
  -H "X-API-Key: YOUR_API_KEY" \
  -d '{"language":"python","code":"def add(a,b): return a+b"}'
```

---

## 6. How to Deploy

### 6.1 Backend on Vercel (Serverless Python)
1. Fork or push the repo to GitHub.
2. In Vercel, click **New Project** and select this repository.
3. Set **Root Directory** to `backend`.
4. Configure Environment Variables in the Vercel Dashboard:
   - `GEMINI_API_KEY`
   - `GEMINI_MODEL`: `gemini-3.5-flash-lite`
   - `API_KEYS`: `client_demo:YOUR_SECRET_KEY`
   - `ALLOWED_ORIGIN`: `*` (or your frontend Vercel domain)
   - `FLASK_DEBUG`: `False`
5. Deploy.

### 6.2 Frontend on Vercel
1. Import repository and set **Root Directory** to `frontend`.
2. Framework Preset: **Vite**.
3. Set Environment Variable:
   - `VITE_API_BASE_URL`: `https://code-optimiser-api.vercel.app`
4. Deploy.
