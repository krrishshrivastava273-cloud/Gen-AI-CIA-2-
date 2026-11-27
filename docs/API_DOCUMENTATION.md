# Code Optimisation & Complexity Explanation Assistant
## API Documentation (BTIN337 Gen AI Applications, CIA-P)

This document provides formal REST API documentation for the **Code Optimisation and Complexity Explanation Assistant**. It enables external applications, scripts, and developers to programmatically analyze source code, evaluate algorithmic complexity, and receive AI-optimised implementations.

---

## 1. Base URL

| Environment | Base URL |
|---|---|
| **Local Development** | `http://localhost:5001` |
| **Production (Render)** | `https://code-optimiser-backend.onrender.com` |

All requests must use `HTTPS` in production and send/receive payloads in **JSON** (`Content-Type: application/json`).

---

## 2. API Endpoints Overview

| Method | Endpoint | Access Level | Description |
|---|---|---|---|
| `GET` | `/api/health` | Public | Service health verification |
| `POST` | `/api/analyze` | Web App | Interactive analysis for the React frontend |
| `POST` | `/api/v1/analyze` | External Apps | **Versioned programmatic analysis API for external systems** |

---

## 3. Versioned Analysis Endpoint: `POST /api/v1/analyze`

### 3.1 Description
Submits source code in a supported programming language to the assistant. The backend validates the code and invokes Google's Gemini API to compute mathematical Big-O bounds, identify bottlenecks, and generate optimized code.

### 3.2 Request Headers
| Header | Value | Required | Description |
|---|---|---|---|
| `Content-Type` | `application/json` | **Yes** | Specifies that the payload is JSON |
| `Accept` | `application/json` | Optional | Specifies expected JSON response |

### 3.3 Request Body Schema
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

### 3.4 Successful Response (`200 OK`)

Returns a structured JSON object containing the analysis results:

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

## 4. Error Responses & HTTP Status Codes

The API uses standard HTTP response codes and a uniform JSON error layout:

```json
{
  "success": false,
  "error": {
    "code": "ERROR_CODE_IDENTIFIER",
    "message": "Human-readable description of what went wrong."
  }
}
```

### HTTP Status Codes Reference

| HTTP Code | Error Code (`code`) | Reason / Cause |
|---|---|---|
| `200 OK` | `None` | Analysis successfully completed. |
| `400 Bad Request` | `EMPTY_CODE` | The `code` field is missing or contains only whitespace. |
| `400 Bad Request` | `UNSUPPORTED_LANGUAGE` | The provided language is not in `[python, javascript, java, cpp, c]`. |
| `400 Bad Request` | `INVALID_JSON` | Malformed JSON request body. |
| `413 Payload Too Large` | `CODE_TOO_LONG` | Code exceeds the 8,000-character maximum limit. |
| `422 Unprocessable` | `UNPROCESSABLE_ENTITY`| AI generated output that failed validation. |
| `429 Too Many Requests`| `RATE_LIMIT_EXCEEDED` | Google Gemini free-tier rate limit reached. Retry in 60s. |
| `500 Server Error` | `CONFIG_ERROR` | Backend missing `GEMINI_API_KEY` configuration. |
| `502 Bad Gateway` | `AI_SERVICE_UNAVAILABLE`| Google Gemini API unreachable or returned an upstream error. |

#### Error Examples

**1. Empty Code (`400 Bad Request`):**
```json
{
  "success": false,
  "error": {
    "code": "EMPTY_CODE",
    "message": "The 'code' field cannot be empty or only whitespace."
  }
}
```

**2. Unsupported Language (`400 Bad Request`):**
```json
{
  "success": false,
  "error": {
    "code": "UNSUPPORTED_LANGUAGE",
    "message": "Language 'ruby' is not supported. Supported languages are: python, javascript, java, cpp, c."
  }
}
```

**3. Code Exceeds Limit (`413 Payload Too Large`):**
```json
{
  "success": false,
  "error": {
    "code": "CODE_TOO_LONG",
    "message": "Code length (9200 characters) exceeds the maximum limit of 8000 characters."
  }
}
```

---

## 5. Integration Code Examples

### 5.1 cURL
```bash
curl -X POST http://localhost:5001/api/v1/analyze \
  -H "Content-Type: application/json" \
  -d '{
    "language": "python",
    "code": "def double_val(arr):\n    return [x * 2 for x in arr]"
  }'
```

### 5.2 Python (`requests`)
```python
import requests

API_URL = "http://localhost:5001/api/v1/analyze"

payload = {
    "language": "python",
    "code": "def find_max(arr):\n    m = arr[0]\n    for x in arr:\n        if x > m:\n            m = x\n    return m"
}

response = requests.post(API_URL, json=payload)
data = response.json()

if response.status_code == 200:
    print(f"Summary: {data['result']['summary']}")
    print(f"Time Complexity: {data['result']['time_complexity']['notation']}")
    print(f"Space Complexity: {data['result']['space_complexity']['notation']}")
else:
    print(f"Error ({response.status_code}): {data['error']['message']}")
```

### 5.3 JavaScript (`fetch`)
```javascript
const response = await fetch('http://localhost:5001/api/v1/analyze', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    language: 'javascript',
    code: 'function isEven(n) { return n % 2 === 0; }'
  })
});

const data = await response.json();
console.log(data.result);
```
