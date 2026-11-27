import unittest
import json
import hmac
import hashlib
from unittest.mock import patch, MagicMock
from app import create_app
from webhooks import get_webhooks_file, generate_signature

class WebhookIntegrationTestCase(unittest.TestCase):
    def setUp(self):
        self.app = create_app()
        self.app.config['TESTING'] = True
        self.client = self.app.test_client()
        self.api_key = 'key_demo_secret123'
        self.headers = {
            'Content-Type': 'application/json',
            'X-API-Key': self.api_key
        }
        # Clean up webhooks file before test
        if get_webhooks_file().exists():
            get_webhooks_file().unlink()

    def tearDown(self):
        if get_webhooks_file().exists():
            get_webhooks_file().unlink()

    def test_01_webhook_requires_auth(self):
        """Endpoints under /api/v1/webhooks must reject requests without X-API-Key."""
        res = self.client.get('/api/v1/webhooks')
        self.assertEqual(res.status_code, 401)
        res2 = self.client.post('/api/v1/webhooks', json={'url': 'https://webhook.site/demo'})
        self.assertEqual(res2.status_code, 401)

    def test_02_register_invalid_url(self):
        """Reject invalid URLs or non-HTTP schemes with HTTP 400."""
        res = self.client.post(
            '/api/v1/webhooks',
            headers=self.headers,
            json={'url': 'not_a_valid_url'}
        )
        self.assertEqual(res.status_code, 400)
        data = res.get_json()
        self.assertFalse(data.get('success'))

        # Reject private cloud metadata SSRF attempts
        res_ssrf = self.client.post(
            '/api/v1/webhooks',
            headers=self.headers,
            json={'url': 'http://169.254.169.254/latest/meta-data'}
        )
        self.assertEqual(res_ssrf.status_code, 400)

    def test_03_register_and_list_webhook(self):
        """Register a valid HTTPS webhook and verify it appears in the listing."""
        register_payload = {
            "url": "https://webhook.site/test-uuid-1234",
            "events": ["analysis.completed"]
        }
        res = self.client.post(
            '/api/v1/webhooks',
            headers=self.headers,
            json=register_payload
        )
        self.assertEqual(res.status_code, 201)
        data = res.get_json()
        self.assertTrue(data.get('success'))
        webhook = data.get('webhook', {})
        self.assertTrue(webhook.get('id', '').startswith('wh_'))
        self.assertTrue(webhook.get('secret', '').startswith('whsec_'))
        self.assertEqual(webhook.get('url'), register_payload['url'])

        # Listing webhooks should mask secret
        list_res = self.client.get('/api/v1/webhooks', headers=self.headers)
        self.assertEqual(list_res.status_code, 200)
        list_data = list_res.get_json()
        self.assertEqual(list_data.get('count'), 1)
        first_wh = list_data['webhooks'][0]
        self.assertIn('****', first_wh.get('secret', ''))

    def test_04_delete_webhook(self):
        """Delete an existing webhook; deleting a non-existent one should return 404."""
        # 1. Register
        reg = self.client.post(
            '/api/v1/webhooks',
            headers=self.headers,
            json={'url': 'https://webhook.site/to-delete'}
        )
        wh_id = reg.get_json()['webhook']['id']

        # 2. Delete
        del_res = self.client.delete(f'/api/v1/webhooks/{wh_id}', headers=self.headers)
        self.assertEqual(del_res.status_code, 200)

        # 3. Delete again (should be 404)
        del_res_404 = self.client.delete(f'/api/v1/webhooks/{wh_id}', headers=self.headers)
        self.assertEqual(del_res_404.status_code, 404)

    @patch('webhooks.requests.post')
    def test_05_manual_test_event_dispatch(self, mock_post):
        """POST /api/v1/webhooks/test sends test.ping event with HMAC signature."""
        mock_post.return_value.status_code = 200

        # Register webhook first
        reg = self.client.post(
            '/api/v1/webhooks',
            headers=self.headers,
            json={'url': 'https://webhook.site/test-listener', 'events': ['test.ping']}
        )
        secret = reg.get_json()['webhook']['secret']

        # Send test ping
        test_res = self.client.post('/api/v1/webhooks/test', headers=self.headers)
        self.assertEqual(test_res.status_code, 200)
        self.assertTrue(mock_post.called)

        # Inspect headers and signature sent to the webhook receiver
        called_args, called_kwargs = mock_post.call_args
        sent_headers = called_kwargs.get('headers', {})
        sent_body = called_kwargs.get('data')

        self.assertIn('X-Webhook-Signature', sent_headers)
        self.assertEqual(sent_headers.get('X-Webhook-Event'), 'test.ping')

        # Verify HMAC-SHA256 signature verification
        expected_sig = f"sha256={generate_signature(secret, sent_body)}"
        self.assertEqual(sent_headers['X-Webhook-Signature'], expected_sig)

    @patch('webhooks.requests.post')
    def test_06_analysis_triggers_webhook(self, mock_post):
        """When /api/v1/analyze succeeds, it automatically dispatches analysis.completed event."""
        mock_post.return_value.status_code = 200

        # 1. Register webhook for analysis.completed
        reg = self.client.post(
            '/api/v1/webhooks',
            headers=self.headers,
            json={'url': 'https://webhook.site/analysis-listener', 'events': ['analysis.completed']}
        )
        self.assertEqual(reg.status_code, 201)

        # 2. Trigger analysis
        code_snippet = "def multiply(a, b):\n    return a * b"
        analyze_res = self.client.post(
            '/api/v1/analyze',
            headers=self.headers,
            json={'language': 'python', 'code': code_snippet}
        )
        self.assertEqual(analyze_res.status_code, 200)

        # Verify webhook was dispatched
        self.assertTrue(mock_post.called)
        called_args, called_kwargs = mock_post.call_args
        sent_headers = called_kwargs.get('headers', {})
        sent_data = json.loads(called_kwargs.get('data').decode('utf-8'))

        self.assertEqual(sent_data.get('event'), 'analysis.completed')
        self.assertEqual(sent_headers.get('X-Webhook-Event'), 'analysis.completed')
        self.assertIn('data', sent_data)
        self.assertEqual(sent_data['data'].get('language'), 'python')

    @patch('webhooks.requests.post')
    def test_07_webhook_failure_does_not_break_analysis(self, mock_post):
        """If webhook receiver is offline or times out, /api/v1/analyze still returns 200 OK."""
        mock_post.side_effect = Exception("Connection timed out to external webhook URL")

        # Register webhook
        self.client.post(
            '/api/v1/webhooks',
            headers=self.headers,
            json={'url': 'https://webhook.site/unreachable', 'events': ['analysis.completed']}
        )

        # Perform analysis
        res = self.client.post(
            '/api/v1/analyze',
            headers=self.headers,
            json={'language': 'python', 'code': 'def f(): return 1'}
        )
        # Main analysis must still succeed
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertTrue(data.get('success'))

if __name__ == '__main__':
    unittest.main()
