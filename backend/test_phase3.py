import unittest
import json
from app import create_app

class Phase3BackendTestCase(unittest.TestCase):
    def setUp(self):
        self.app = create_app()
        self.app.config['TESTING'] = True
        self.client = self.app.test_client()

    def test_01_health_endpoint(self):
        """GET /api/health should return status ok with 200."""
        response = self.client.get('/api/health')
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertEqual(data.get('status'), 'ok')
        self.assertEqual(data.get('service'), 'code-optimiser-backend')
        self.assertEqual(data.get('version'), '1.0.0')

    def test_02_cors_headers(self):
        """CORS should allow requests originating from http://localhost:5173."""
        response = self.client.get(
            '/api/health',
            headers={'Origin': 'http://localhost:5173'}
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.headers.get('Access-Control-Allow-Origin'), 'http://localhost:5173')

    def test_03_valid_analyze_request(self):
        """POST /api/analyze with valid payload should return 200 and structured result."""
        payload = {
            "language": "python",
            "code": "def find_dup(arr):\n    return len(arr) != len(set(arr))"
        }
        response = self.client.post(
            '/api/analyze',
            data=json.dumps(payload),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertTrue(data.get('success'))
        self.assertIn('analysis_id', data)
        self.assertIn('result', data)
        result = data['result']
        self.assertIn('summary', result)
        self.assertIn('time_complexity', result)
        self.assertIn('space_complexity', result)
        self.assertIn('optimized_code', result)

    def test_04_empty_code_rejected(self):
        """POST /api/analyze with empty code should return 400 Bad Request."""
        payload = {
            "language": "python",
            "code": "   \n\t   "
        }
        response = self.client.post(
            '/api/analyze',
            data=json.dumps(payload),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 400)
        data = response.get_json()
        self.assertFalse(data.get('success'))
        self.assertEqual(data.get('error', {}).get('code'), 'EMPTY_CODE')

    def test_05_code_exceeding_8000_chars_rejected(self):
        """POST /api/analyze with code > 8000 chars should return 413 Payload Too Large."""
        large_code = "x = 1\n" * 1500  # ~9000 characters
        self.assertGreater(len(large_code), 8000)
        payload = {
            "language": "python",
            "code": large_code
        }
        response = self.client.post(
            '/api/analyze',
            data=json.dumps(payload),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 413)
        data = response.get_json()
        self.assertFalse(data.get('success'))
        self.assertEqual(data.get('error', {}).get('code'), 'CODE_TOO_LONG')

    def test_06_unsupported_language_rejected(self):
        """POST /api/analyze with unsupported language should return 400 Bad Request."""
        payload = {
            "language": "cobol",
            "code": "DISPLAY 'HELLO WORLD'"
        }
        response = self.client.post(
            '/api/analyze',
            data=json.dumps(payload),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 400)
        data = response.get_json()
        self.assertFalse(data.get('success'))
        self.assertEqual(data.get('error', {}).get('code'), 'UNSUPPORTED_LANGUAGE')

    def test_07_missing_json_body(self):
        """POST /api/analyze without json body should return 400 Bad Request."""
        response = self.client.post(
            '/api/analyze',
            data="not-a-json-string",
            content_type='text/plain'
        )
        self.assertEqual(response.status_code, 400)
        data = response.get_json()
        self.assertFalse(data.get('success'))

if __name__ == '__main__':
    unittest.main()
