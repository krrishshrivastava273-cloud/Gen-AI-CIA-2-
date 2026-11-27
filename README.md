# Code Optimisation and Complexity Explanation Assistant

**Course:** Generative AI Applications (BTIN337) - CIA-P  
**Project Title:** Code Optimisation and Complexity Explanation Assistant  

---

## 1. Project Overview

The **Code Optimisation and Complexity Explanation Assistant** is a full-stack web application designed for students and developers. It enables users to paste source code in various programming languages, receive plain-English explanations of code behavior, estimate Big-O time and space complexities, identify algorithmic inefficiencies, and obtain an optimised version with side-by-side comparison.

In addition to the interactive web application, it provides:
- A secure external REST API (`/api/v1/analyze`) authenticated via API keys (`X-API-Key`).
- A functional webhook subscription system (`/api/v1/webhooks`) that dispatches HMAC-signed JSON notifications whenever an analysis completes.

---

## 2. Technology Stack

- **Frontend:** React (JavaScript) + Vite
- **Backend:** Python + Flask
- **AI Service:** Google Gemini API (Free tier)
- **Authentication:** Structured API Key header validation (`X-API-Key`)
- **Webhooks:** Outbound HTTP POST with HMAC-SHA256 signatures
- **Hosting / Deployment:**
  - Frontend: Vercel
  - Backend: Render

---

## 3. Project Directory Structure

```text
code-optimiser-assistant/
├── README.md                          # Project documentation and setup guide
├── .gitignore                         # Git exclusion rules (keeps .env and builds out of Git)
├── docs/                              # API documentation and Postman artifacts
│   ├── API_DOCUMENTATION.md
│   └── postman_collection.json
├── backend/                           # Flask backend service
│   ├── app.py                         # Application entrypoint and route handlers
│   ├── config.py                      # Environment configuration loader
│   ├── auth.py                        # API key authentication decorator
│   ├── gemini_service.py              # Gemini prompt engineering and JSON validation
│   ├── webhooks.py                    # Webhook registry and event dispatcher
│   ├── validators.py                  # Request payload validation logic
│   ├── requirements.txt               # Python dependencies
│   ├── .env.example                   # Template for backend secrets
│   └── data/                          # Runtime data directory (git-ignored)
└── frontend/                          # Vite + React frontend application
    ├── index.html
    ├── package.json
    ├── vite.config.js
    ├── .env.example
    └── src/
        ├── main.jsx
        ├── App.jsx
        ├── App.css
        └── components/
```

---

## 4. Setup Instructions (Local Development)

### Backend Setup
1. Open a terminal and navigate to `backend/`:
   ```bash
   cd backend
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```
2. Create `.env` from `.env.example`:
   ```bash
   cp .env.example .env
   # Add your GEMINI_API_KEY inside .env
   ```
3. Start the Flask server:
   ```bash
   python3 app.py
   ```
   The backend will run on `http://localhost:5000`.

### Frontend Setup
1. Open another terminal and navigate to `frontend/`:
   ```bash
   cd frontend
   npm install
   npm run dev
   ```
2. Open `http://localhost:5173` in your browser.

---

## 5. Faculty Review & Iteration Log

| Iteration | Date | Scope / Focus | Status |
|---|---|---|---|
| Phase 1 | 27 Nov 2026 | Project structure, Git configuration, and environment setup | Completed |
| Phase 2 | Upcoming | Frontend UI development | Pending |
| Phase 3 | Upcoming | Flask backend & basic endpoints | Pending |
| Phase 4 | Upcoming | Gemini API integration | Pending |
| Phase 5 | Upcoming | Code analysis and complexity explanation logic | Pending |
| Phase 6 | Upcoming | API export methods | Pending |
| Phase 7 | Upcoming | Webhook implementation with HMAC verification | Pending |
| Phase 8 | Upcoming | API key authentication | Pending |
| Phase 9 | Upcoming | API documentation & Postman testing collection | Pending |
| Phase 10 | Upcoming | Cloud deployment (Render & Vercel) | Pending |
| Phase 11 | Upcoming | Final testing, improvements, and viva preparation | Pending |
