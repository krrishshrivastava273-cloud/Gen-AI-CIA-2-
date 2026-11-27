# Code Optimisation & Complexity Explanation Assistant
## API Documentation (BTIN337 Gen AI Applications, CIA-P)

This document provides formal REST API documentation for the **Code Optimisation and Complexity Explanation Assistant**. It enables external applications, scripts, and developers to programmatically analyze source code, evaluate algorithmic complexity, receive AI-optimised implementations, and subscribe to real-time webhook event notifications.

---

## 1. Base URL

| Environment | Base URL |
|---|---|
| **Local Development** | `http://localhost:5001` |
| **Production (Render)** | `https://code-optimiser-backend.onrender.com` |

All requests must use `HTTPS` in production and send/receive payloads in **JSON** (`Content-Type: application/json`).

---

## 2. Authentication

External API endpoints (`/api/v1/*`) are protected using structured **API Key Authentication** to prevent unauthorized access and resource abuse.

### 2.1 Authentication Header
Clients must include their assigned API key in the custom `X-API-Key` HTTP header:

```http
X-API-Key: YOUR_API_KEY
```

### 2.2 Security Architecture (Viva Note)
- **Constant-Time Verification:** Keys are verified using `hmac.compare_digest` in `backend/auth.py` to prevent side-channel timing attacks.
- **Frontend vs. External API Isolation:**
  - The browser frontend uses `/api/analyze` (protected by strict CORS origin policies and character limits). Browser code cannot securely hold private secrets.
  - External applications, CLI scripts, and server-to-server integrations call `/api/v1/analyze` and must supply an authorized `X-API-Key`.
- **Credential Storage:** Keys are stored exclusively in `backend/.env` under `API_KEYS` and are strictly excluded from Git.

---

## 3. API Endpoints Overview

| Method | Endpoint | Authentication | Description |
|---|---|---|---|
| `GET` | `/api/health` | None (Public) | Service health verification |
| `POST` | `/api/analyze` | None (CORS Restricted) | Interactive analysis for the React frontend |
| `POST` | `/api/v1/analyze` | `X-API-Key` | **Versioned analysis API (automatically fires webhooks)** |
| `POST` | `/api/v1/webhooks` | `X-API-Key` | **Register a webhook URL** |
| `GET` | `/api/v1/webhooks` | `X-API-Key` | **List registered webhooks** |
| `DELETE` | `/api/v1/webhooks/<id>` | `X-API-Key` | **Remove a registered webhook** |
| `POST` | `/api/v1/webhooks/test` | `X-API-Key` | **Dispatch a test event (`test.ping`)** |

---

## 4. Versioned Analysis Endpoint: `POST /api/v1/analyze`

### 4.1 Description
Submits source code in a supported programming language to the assistant. The backend validates the code and invokes Google's Gemini API to compute mathematical Big-O bounds, identify bottlenecks, and generate optimized code.

When analysis succeeds, the server **automatically dispatches** an `analysis.completed` event to any registered webhooks for the calling API key.

### 4.2 Request Headers
| Header | Value | Required | Description |
|---|---|---|---|
| `X-API-Key` | `YOUR_API_KEY` | **Yes** | Your assigned client authentication key |
| `Content-Type` | `application/json` | **Yes** | Specifies that the payload is JSON |
| `Accept` | `application/json` | Optional | Specifies expected JSON response |

### 4.3 Request Body Schema
The request body must be a JSON object containing the following fields:

| Field | Type | Required | Constraints | Description |
|---|---|---|---|---|
| `language` | `string` | **Yes** | Must be one of: `python`, `javascript`, `java`, `cpp`, `c` | The programming language of the snippet |
| `code` | `string` | **Yes** | Non-empty; Maximum 8,000 characters | The raw source code to analyze |

#### Request Example (JSON)
```json
{
  "language": "python",
  "code": "def has_duplicates(arr):\n    for i in range(len(arr)):\n        for j in range(i + 1, len(arr)):\n            if arr[i] == arr[j]:\n                return True\n    return False"
}
```

---

### 4.4 Successful Response (`200 OK`)

```json
{
  "success": true,
  "analysis_id": "8f1a2c3b",
  "language": "python",
  "disclaimer": "AI-generated complexity analysis may be an estimate and should be verified, especially for complex code.",
  "result": {
    "summary": "The function checks whether an array contains any duplicate elements by comparing every possible pair of elements.",
    "time_complexity": {
      "notation": "O(n^2)",
      "reasoning": "Uses two nested loops comparing every pair. Outer loop runs n times and inner loop runs up to n times, giving n*(n-1)/2 comparisons."
    },
    "space_complexity": {
      "notation": "O(1)",
      "reasoning": "Only scalar loop counter variables are maintained in memory; no auxiliary structures are allocated."
    },
    "inefficiencies": [
      "Using nested loops to compare every pair leads to quadratic O(n^2) runtime.",
      "Redundant checks on elements that have already been compared."
    ],
    "optimized_code": "def has_duplicates(arr):\n    seen = set()\n    for item in arr:\n        if item in seen:\n            return True\n        seen.add(item)\n    return False",
    "optimized_time_complexity": {
      "notation": "O(n)",
      "reasoning": "Single pass through array of size n with average O(1) hash set lookups and insertions."
    },
    "optimized_space_complexity": {
      "notation": "O(n)",
      "reasoning": "A hash set is created to store up to n elements, trading auxiliary memory to reduce runtime."
    },
    "optimization_explanation": [
      "Replaced the quadratic nested loops with a single pass using a hash set.",
      "Achieved a classic time-space trade-off: uses O(n) memory to reduce time from O(n^2) to O(n)."
    ],
    "already_optimal": false,
    "assumptions": [
      "Elements in the list are hashable."
    ],
    "confidence": "high"
  }
}
```

---

## 5. Webhook System Architecture

Webhooks enable **push notifications**: instead of polling the server repeatedly, external clients register a URL and receive instant HTTP POST notifications when an event occurs.

### 5.1 Webhook Management Endpoints

#### 1. Register Webhook: `POST /api/v1/webhooks`
- **Headers:** `X-API-Key: YOUR_API_KEY`, `Content-Type: application/json`
- **Body:**
  ```json
  {
    "url": "https://webhook.site/your-unique-uuid",
    "events": ["analysis.completed"]
  }
  ```
- **Response (`201 Created`):**
  ```json
  {
    "success": true,
    "message": "Webhook registered successfully.",
    "webhook": {
      "id": "wh_a1b2c3d4",
      "client_name": "client_demo",
      "url": "https://webhook.site/your-unique-uuid",
      "events": ["analysis.completed"],
      "secret": "whsec_9f8e7d6c5b4a3a2a1a0b...",
      "created_at": "2026-11-27T04:20:00.000Z"
    }
  }
  ```
  *(Note: The `secret` is displayed upon creation so you can store it on your receiver server for HMAC signature verification).*

#### 2. List Webhooks: `GET /api/v1/webhooks`
- **Headers:** `X-API-Key: YOUR_API_KEY`
- **Response (`200 OK`):**
  ```json
  {
    "success": true,
    "count": 1,
    "webhooks": [
      {
        "id": "wh_a1b2c3d4",
        "client_name": "client_demo",
        "url": "https://webhook.site/your-unique-uuid",
        "events": ["analysis.completed"],
        "secret": "whsec_9f8e****************",
        "created_at": "2026-11-27T04:20:00.000Z"
      }
    ]
  }
  ```

#### 3. Delete Webhook: `DELETE /api/v1/webhooks/<id>`
- **Headers:** `X-API-Key: YOUR_API_KEY`
- **Response (`200 OK`):**
  ```json
  {
    "success": true,
    "message": "Webhook 'wh_a1b2c3d4' has been removed successfully."
  }
  ```

#### 4. Test Webhook Ping: `POST /api/v1/webhooks/test`
- **Headers:** `X-API-Key: YOUR_API_KEY`
- **Response (`200 OK`):**
  ```json
  {
    "success": true,
    "message": "Test ping dispatched to 1 webhook target(s).",
    "deliveries": [
      {
        "webhook_id": "wh_a1b2c3d4",
        "url": "https://webhook.site/your-unique-uuid",
        "status": "delivered",
        "http_code": 200
      }
    ]
  }
  ```

---

### 5.2 Outgoing Webhook Event Payload

When an analysis is completed, your registered webhook receives an `HTTP POST` request containing:

#### Headers:
- `Content-Type: application/json`
- `X-Webhook-Event: analysis.completed`
- `X-Webhook-Id: wh_a1b2c3d4`
- `X-Webhook-Signature: sha256=abcdef123456...`

#### Payload (`analysis.completed`):
```json
{
  "event": "analysis.completed",
  "event_id": "evt_91f8a20e",
  "timestamp": "2026-11-27T04:22:15.123456Z",
  "data": {
    "analysis_id": "8f1a2c3b",
    "language": "python",
    "summary": "The function checks whether an array contains duplicates using nested loops.",
    "time_complexity": "O(n^2)",
    "space_complexity": "O(1)",
    "optimized_time_complexity": "O(n)",
    "already_optimal": false
  }
}
```

---

### 5.3 HMAC-SHA256 Signature Verification

To guarantee that incoming webhook requests originate from the Code Optimiser Assistant and were not tampered with, receivers must verify the `X-Webhook-Signature` header.

#### Verification in Python
```python
import hmac
import hashlib

def verify_webhook_signature(payload_bytes: bytes, signature_header: str, secret: str) -> bool:
    """
    Verifies that the incoming webhook payload matches the HMAC-SHA256 signature.
    """
    if not signature_header or not signature_header.startswith("sha256="):
        return False

    received_hash = signature_header.split("sha256=")[1]
    expected_hash = hmac.new(secret.encode("utf-8"), payload_bytes, hashlib.sha256).hexdigest()
    
    # Constant-time comparison prevents timing attacks
    return hmac.compare_digest(received_hash, expected_hash)
```

#### Verification in Node.js / Express
```javascript
const crypto = require('crypto');

function verifyWebhook(req, secret) {
  const signatureHeader = req.headers['x-webhook-signature'];
  if (!signatureHeader || !signatureHeader.startsWith('sha256=')) return false;

  const receivedHash = signatureHeader.replace('sha256=', '');
  const expectedHash = crypto
    .createHmac('sha256', secret)
    .update(req.rawBody)
    .digest('hex');

  return crypto.timingSafeEqual(Buffer.from(receivedHash), Buffer.from(expectedHash));
}
```

---

### 5.4 Storage Architecture & Limitations (Viva Note)
- **File-Based JSON Storage (`backend/data/webhooks.json`):**
  Keeps the project lightweight and eliminates database setup (PostgreSQL/MongoDB) for college review.
- **Limitation on Free-Tier Hosting (Render):**
  Render free web services use ephemeral file systems. When the service sleeps or redeploys, files in local storage reset. For production deployment, you would replace JSON file storage with a managed database (e.g. SQLite, PostgreSQL). For faculty evaluation, register the webhook directly before testing.

---

## 6. How to Test Webhooks Live with `webhook.site`

1. Open **[webhook.site](https://webhook.site)** in your browser. Copy your unique HTTPS URL (e.g., `https://webhook.site/1234abcd-...`).
2. **Register the Webhook:**
   ```bash
   curl -X POST http://localhost:5001/api/v1/webhooks \
     -H "Content-Type: application/json" \
     -H "X-API-Key: key_demo_secret123" \
     -d '{"url": "YOUR_WEBHOOK_SITE_URL", "events": ["analysis.completed"]}'
   ```
3. **Trigger an Analysis:**
   ```bash
   curl -X POST http://localhost:5001/api/v1/analyze \
     -H "Content-Type: application/json" \
     -H "X-API-Key: key_demo_secret123" \
     -d '{"language": "python", "code": "def double(x): return x * 2"}'
   ```
4. Look at your **webhook.site** browser window. You will see the incoming POST request arrive live with the `X-Webhook-Signature` header and analysis details!
