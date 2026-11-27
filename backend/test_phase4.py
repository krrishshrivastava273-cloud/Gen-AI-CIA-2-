import unittest
import json
from unittest.mock import patch
from app import create_app
from config import Config

class Phase4GeminiIntegrationTestCase(unittest.TestCase):
    def setUp(self):
        self.app = create_app()
        self.app.config['TESTING'] = True
        self.client = self.app.test_client()

    def test_01_health_check(self):
        """GET /api/health returns HTTP 200."""
        res = self.client.get('/api/health')
        self.assertEqual(res.status_code, 200)

    def test_02_validation_empty_code(self):
        """POST /api/analyze rejects empty code with HTTP 400."""
        res = self.client.post('/api/analyze', json={'language': 'python', 'code': '  '})
        self.assertEqual(res.status_code, 400)
        data = res.get_json()
        self.assertEqual(data['error']['code'], 'EMPTY_CODE')

    def test_03_validation_unsupported_language(self):
        """POST /api/analyze rejects unsupported language with HTTP 400."""
        res = self.client.post('/api/analyze', json={'language': 'fortran', 'code': 'PRINT *'})
        self.assertEqual(res.status_code, 400)
        data = res.get_json()
        self.assertEqual(data['error']['code'], 'UNSUPPORTED_LANGUAGE')

    def test_04_missing_api_key_handled(self):
        """If GEMINI_API_KEY is missing, endpoint returns HTTP 500 with friendly message."""
        with patch.object(Config, 'GEMINI_API_KEY', ''):
            res = self.client.post(
                '/api/analyze',
                json={'language': 'python', 'code': 'def foo(): pass'}
            )
            self.assertEqual(res.status_code, 500)
            data = res.get_json()
            self.assertEqual(data['error']['code'], 'CONFIG_ERROR')

    def test_05_live_gemini_analysis_schema(self):
        """POST /api/analyze connects to Gemini and returns schema matching frontend requirements."""
        payload = {
            "language": "python",
            "code": "def find_first_dup(arr):\n    for i in range(len(arr)):\n        for j in range(i+1, len(arr)):\n            if arr[i] == arr[j]:\n                return arr[i]\n    return None"
        }
        res = self.client.post('/api/analyze', json=payload)
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertTrue(data.get('success'))
        self.assertIn('analysis_id', data)
        self.assertEqual(data.get('language'), 'python')

        result = data.get('result', {})
        self.assertIn('summary', result)
        self.assertIn('time_complexity', result)
        self.assertIn('space_complexity', result)
        self.assertIn('notation', result['time_complexity'])
        self.assertIn('reasoning', result['time_complexity'])
        self.assertIn('notation', result['space_complexity'])
        self.assertIn('reasoning', result['space_complexity'])
        self.assertIn('inefficiencies', result)
        self.assertIn('optimized_code', result)
        self.assertIn('already_optimal', result)
        self.assertIn('disclaimer', data)

if __name__ == '__main__':
    unittest.main()
