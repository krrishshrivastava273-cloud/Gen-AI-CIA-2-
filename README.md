# Code Optimisation & Complexity Explanation Assistant

**Course:** Generative AI Applications (BTIN337) — CIA-P  
**Project Title:** Code Optimisation and Complexity Explanation Assistant  
**Developer:** Individual College Submission  

---

## 1. Project Overview

The **Code Optimisation and Complexity Explanation Assistant** is an end-to-end full-stack web application designed for computer science students and software developers. It accepts source code in multiple programming languages, estimates mathematical Big-O time and space complexities, pinpoints performance bottlenecks, and generates an optimized, functionally equivalent version accompanied by a side-by-side code comparison.

In addition to the interactive user interface, the application provides:
- A versioned, authenticated REST API (`POST /api/v1/analyze`) protected by custom `X-API-Key` headers.
- An automated **Webhook event delivery system** (`/api/v1/webhooks`) that dispatches cryptographic **HMAC-SHA256 signed** notifications to external systems upon analysis completion.

---

## 2. Key Features

- **Multi-Language Support:** Analyzes Python, JavaScript, Java, C++, and C code.
- **Plain-English Explanation:** Breaks down what the source code does without jargon.
- **Theoretical Big-O Complexity Estimation:** Derives worst-case Time and Space complexities step-by-step.
- **Inefficient Logic Detection:** Highlights redundant nested loops, unnecessary allocations, and quadratic patterns.
- **Intelligent Optimization:** Replaces slow routines with optimal data structures (e.g., hash tables, two-pointer methods).
- **"Already Optimal" Awareness:** Recognizes when submitted code is already asymptotically optimal, preventing hallucinated alterations.
- **Side-by-Side Comparison:** Interactive two-column code viewer with one-click copy buttons and visual complexity pills.
- **Security & Anti-Injection:** Isolates user code as untrusted data using XML delimiters and low temperature (`0.2`).
- **External Integration & Webhooks:** Allows external apps to trigger analysis and receive real-time push events with verification signatures.

---

## 3. Technology Stack

- **Frontend:** React 18, Vite 5, JavaScript (ES6+), Vanilla CSS Design System
- **Backend:** Python 3.10+, Flask 3.0.3, Gunicorn 22.0.0
- **AI Engine:** Google Gemini API (`gemini-3.5-flash-lite`) via `google-genai` SDK
- **Authentication:** Custom `X-API-Key` header with constant-time verification (`hmac.compare_digest`)
- **Webhooks:** Outbound HTTP POST with HMAC-SHA256 cryptographic signatures
- **API Testing:** Automated Python test suites (`unittest`) & Postman Collection v2.1.0
- **Hosting Targets:**
  - Frontend: Vercel
  - Backend: Render (Free Web Service)

---

## 4. Architecture Diagrams

### 4.1 System Overview Flow

```text
+-----------------------------------------------------------------------------------+
|                                 USER INTERFACES                                   |
|                                                                                   |
|  [ React Web App (Vercel) ]                    [ External Apps / Postman / CLI ]  |
|       http://localhost:5173                          Header: X-API-Key            |
+---------------------------+-----------------------------------+-------------------+
                            |                                   |
           POST /api/analyze|                 POST /api/v1/analyze
        (CORS / Size Limits)|                  (API Key Protected)
                            v                                   v
+-----------------------------------------------------------------------------------+
|                               FLASK BACKEND ENGINE                                |
|                               http://localhost:5001                               |
|                                                                                   |
|   1. CORS & Rate Limits         2. Auth Decorator           3. Input Validators   |
|      (flask-cors)                  (auth.py)                   (validators.py)    |
|                                                                                   |
|   4. Gemini AI Service (gemini_service.py)                                        |
|      - Prompt Engineering (System instructions + <code> data encapsulation)       |
|      - Low Temperature (0.2) + JSON Mode (response_mime_type: application/json)   |
|      - Output Schema Validation & Heuristic Big-O Verification                    |
+------------------------------------+----------------------------------------------+
                                     |
               HTTPS (google-genai)  v
                    +---------------------------------+
                    |     Google Gemini API Engine    |
                    |     (gemini-3.5-flash-lite)     |
                    +----------------+----------------+
                                     |
               Structured JSON Reply v
+------------------------------------+----------------------------------------------+
|   5. Webhook Dispatcher (webhooks.py)                                             |
|      - Triggers event: 'analysis.completed'                                       |
|      - Signs payload with HMAC-SHA256: 'X-Webhook-Signature'                      |
|      - Non-blocking: Delivers to registered webhook URLs (e.g. webhook.site)       |
+-----------------------------------------------------------------------------------+
```

### 4.2 Webhook Lifecycle & Signature Flow

```text
External Client                         Flask Backend                   Webhook Receiver
      |                                       |                         (e.g. webhook.site)
      |-- 1. POST /api/v1/webhooks ---------->|                                  |
      |      (Registers URL + Secret)         |                                  |
      |<-- 201 Created (wh_id, secret) -------|                                  |
      |                                       |                                  |
      |-- 2. POST /api/v1/analyze ----------->|                                  |
      |      (X-API-Key: key_xxx)             |-- 3. Calls Gemini API            |
      |                                       |<-- Gemini returns JSON           |
      |                                       |                                  |
      |                                       |-- 4. POST event payload -------->|
      |                                       |      X-Webhook-Signature: sha256 |
      |<-- 5. 200 OK (Analysis Results) ------|                                  |
```

---

## 5. Project Directory Structure

```text
gen-ai-cia/
├── README.md                          # Project documentation and presentation guide
├── .gitignore                         # Strict exclusion rules (.env, venv, node_modules)
├── CIA-P_Development_Blueprint.md     # Approved development blueprint and timeline
├── docs/                              # API specifications and Postman assets
│   ├── API_DOCUMENTATION.md           # Formal endpoint specification and curl examples
│   └── postman_collection.json        # Importable Postman v2.1.0 test collection
├── backend/                           # Python Flask backend service
│   ├── app.py                         # Application factory and route handlers
│   ├── config.py                      # Environment configuration loader
│   ├── auth.py                        # API Key authentication decorator
│   ├── gemini_service.py              # Gemini client, system prompts, JSON parsing
│   ├── validators.py                  # Input validation (size limits, language rules)
│   ├── webhooks.py                    # Webhook registry, HMAC signatures, dispatcher
│   ├── requirements.txt               # Backend dependencies
│   ├── .env.example                   # Safe template for environment variables
│   ├── .env                           # Local secret keys (Git-ignored)
│   ├── data/                          # Webhook JSON storage (Git-ignored)
│   │   └── webhooks.json              # Local runtime webhooks database
│   ├── test_phase3.py                 # Backend baseline and validator tests
│   ├── test_phase4.py                 # Gemini AI integration tests
│   ├── test_api_v1.py                 # Versioned export API tests
│   ├── test_auth.py                   # API Key authentication tests
│   └── test_webhooks.py               # Webhook lifecycle and HMAC signature tests
└── frontend/                          # Vite + React single-page frontend
    ├── index.html                     # HTML root shell
    ├── package.json                   # Frontend dependencies
    ├── vite.config.js                 # Vite build and port configuration
    ├── .env.example                   # Frontend environment template
    ├── .env                           # VITE_API_BASE_URL (Git-ignored)
    └── src/
        ├── main.jsx                   # React DOM root entry point
        ├── App.jsx                    # Main application state and UI coordinator
        ├── App.css                    # Professional responsive stylesheet
        ├── api.js                     # HTTP service communicating with Flask
        └── components/
            ├── CodeInput.jsx          # Editor, language selector, example loader, counter
            ├── ResultView.jsx         # Summary, complexity badges, explanations
            ├── CodeComparison.jsx     # Side-by-side original vs optimized viewer
            └── ErrorBanner.jsx        # Alert notification component
```

---

## 6. Environment Variables Configuration

Sensitive credentials are kept in `.env` files and **never committed to Git**.

### Backend (`backend/.env`)
```ini
# Google Gemini API Key (From https://aistudio.google.com)
GEMINI_API_KEY=your_gemini_api_key_here
GEMINI_MODEL=gemini-3.5-flash-lite

# API Security: Authorized client keys (client_name:key_secret)
API_KEYS=client_demo:key_demo_secret123,external_app:key_external_abc789

# Allowed Origins for CORS
ALLOWED_ORIGIN=http://localhost:5173

# Constraints
# Note: macOS AirPlay uses port 5000 by default, so we use port 5001
MAX_CODE_CHARS=8000
PORT=5001
FLASK_DEBUG=True
```

### Frontend (`frontend/.env`)
```ini
# Points to the Flask backend server
VITE_API_BASE_URL=http://localhost:5001
```

---

## 7. Setup & Running Instructions

### 7.1 Backend Setup
1. Open a terminal and navigate to `backend/`:
   ```bash
   cd "/Users/apple/Desktop/gen ai cia/backend"
   ```
2. Activate the Python virtual environment:
   ```bash
   source venv/bin/activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Start the server:
   ```bash
   python3 app.py
   ```
   *The backend will be running at `http://localhost:5001`.*

### 7.2 Frontend Setup
1. Open a second terminal and navigate to `frontend/`:
   ```bash
   cd "/Users/apple/Desktop/gen ai cia/frontend"
   ```
2. Install frontend packages:
   ```bash
   npm install
   ```
3. Start the development server:
   ```bash
   npm run dev
   ```
   *Open `http://localhost:5173` in your browser.*

---

## 8. API Endpoints Quick Reference

| Method | Endpoint | Authentication | Purpose |
|---|---|---|---|
| `GET` | `/api/health` | None | Health check |
| `POST` | `/api/analyze` | None (CORS Restricted) | Used by React web frontend |
| `POST` | `/api/v1/analyze` | `X-API-Key` | External versioned analysis API |
| `POST` | `/api/v1/webhooks` | `X-API-Key` | Register a webhook URL |
| `GET` | `/api/v1/webhooks` | `X-API-Key` | List registered webhooks |
| `DELETE` | `/api/v1/webhooks/<id>` | `X-API-Key` | Delete a webhook |
| `POST` | `/api/v1/webhooks/test` | `X-API-Key` | Dispatch a manual test ping |

Detailed documentation with request and response payloads is available in [docs/API_DOCUMENTATION.md](file:///Users/apple/Desktop/gen%20ai%20cia/docs/API_DOCUMENTATION.md).

---

## 9. Testing & Quality Assurance

### 9.1 Automated Backend Test Suites
Run all 31 tests in `backend/`:
```bash
cd backend
source venv/bin/activate
python3 -m unittest discover -p "test_*.py"
```
*Result:* **31 / 31 tests passed** (Health check, input validators, live Gemini calls, auth rejections, and webhook lifecycle).

### 9.2 Postman Collection Testing
1. Open **Postman**.
2. Click **Import** $\rightarrow$ select [docs/postman_collection.json](file:///Users/apple/Desktop/gen%20ai%20cia/docs/postman_collection.json).
3. The collection includes 11 pre-built requests with automated assertions:
   - System Health
   - Website Analyze (Valid & Empty inputs)
   - External API v1 (Success, Missing Key 401, Invalid Key 401, Unsupported Lang 400)
   - Webhook Lifecycle (Register 201, List 200, Test Ping 200, Delete 200, Delete 404)
4. Click **Run Collection** to execute all tests automatically in sequence!

### 9.3 Live Webhook Testing with `webhook.site`
1. Open **[webhook.site](https://webhook.site)** in your browser and copy your unique HTTPS URL.
2. In Postman or terminal, register your URL via `POST /api/v1/webhooks`.
3. Submit code to `POST /api/v1/analyze`.
4. Switch to your `webhook.site` window to observe the real-time `analysis.completed` JSON payload and verify the `X-Webhook-Signature` header!

---

## 10. Viva Preparation & Limitations (Faculty Discussion)

1. **Why is the Web App unauthenticated while `/api/v1/*` requires an API Key?**
   Browser JavaScript is client-side code; any secret embedded in React would be visible to anyone using browser Developer Tools. Therefore, the web app is protected via **CORS origin restrictions** and size limits, while API keys are reserved for secure external backend clients calling `/api/v1/*`.
2. **Why use `hmac.compare_digest`?**
   Standard equality (`==`) terminates early upon finding the first mismatch, leaving the system vulnerable to timing attacks. `hmac.compare_digest` runs in **constant time**.
3. **What are the limitations of file-based storage (`webhooks.json`)?**
   Free hosting platforms like Render utilize **ephemeral file systems** that reset upon redeployment or cold restarts. In an enterprise production application, this JSON file would be replaced by a managed relational database (such as PostgreSQL) with a background worker queue (such as Celery/Redis).
4. **Is AI Big-O estimation guaranteed?**
   For non-trivial, dynamic, or highly recursive algorithms, AI estimations should be treated as heuristic upper bounds. The application transparently displays a disclaimer advising manual verification.

---

## 11. Iteration & Faculty Review Log

| Phase | Milestone / Scope | Status | Date |
|---|---|---|---|
| Phase 1 | Project structure, Monorepo layout, Git & `.gitignore` credential security | Completed | 27 Nov 2026 |
| Phase 2 | React + Vite UI (Monospace editor, char counter, comparison view, copy buttons) | Completed | 27 Nov 2026 |
| Phase 3 | Flask backend skeleton, CORS handling, port 5001 macOS fix, input validators | Completed | 27 Nov 2026 |
| Phase 4 | Google Gemini API integration (`gemini-3.5-flash-lite`), prompt injection defense | Completed | 27 Nov 2026 |
| Phase 6 | API Export Methods (`POST /api/v1/analyze`) for programmatic external access | Completed | 27 Nov 2026 |
| Phase 8 | Structured API Key Authentication (`X-API-Key`, constant-time validation) | Completed | 27 Nov 2026 |
| Phase 7 | Functional Webhooks (`/api/v1/webhooks`, HMAC-SHA256 signatures, SSRF protection) | Completed | 27 Nov 2026 |
| Phase 9 | Postman Collection v2.1.0, comprehensive architecture diagrams & documentation | Completed | 27 Nov 2026 |
| Phase 10 | Cloud Deployment (Render backend + Vercel frontend) | Pending Approval | — |
