import os
import json
import uuid
import hmac
import hashlib
import secrets
import logging
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse
import requests

logger = logging.getLogger(__name__)

def _get_webhooks_file() -> Path:
    """
    Returns the path to webhooks.json.
    On Vercel the project directory is read-only, so we use /tmp instead.
    Locally we keep using backend/data/ so nothing changes for development.
    The directory is NOT created here — it is created lazily only when writing.
    """
    if os.environ.get('VERCEL'):
        return Path('/tmp/data/webhooks.json')
    return Path(__file__).resolve().parent / 'data' / 'webhooks.json'

# Public alias used by tests to locate the storage file for cleanup
get_webhooks_file = _get_webhooks_file

SUPPORTED_EVENTS = ['analysis.completed', 'test.ping']

def _load_webhooks():
    """Loads webhooks from JSON storage. Returns empty dict if file is missing, empty, or unreadable."""
    webhooks_file = _get_webhooks_file()
    if not webhooks_file.exists():
        return {}
    try:
        with open(webhooks_file, 'r', encoding='utf-8') as f:
            content = f.read().strip()
            if not content:
                return {}
            return json.loads(content)
    except Exception as e:
        logger.error(f"Failed to read webhooks file: {e}")
        return {}

def _save_webhooks(data):
    """
    Saves webhooks dictionary to JSON storage.
    Creates the directory lazily here (not at import time) so Vercel's
    read-only /var/task is never touched — only /tmp is written to.
    """
    webhooks_file = _get_webhooks_file()
    try:
        webhooks_file.parent.mkdir(parents=True, exist_ok=True)
        with open(webhooks_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2)
    except Exception as e:
        logger.error(f"Failed to save webhooks file: {e}")

def validate_webhook_url(url: str) -> tuple[bool, str]:
    """
    Validates webhook URL format and guards against SSRF (Server-Side Request Forgery).
    Allows https for production, and allows http for localhost/127.0.0.1 in development.
    """
    if not url or not isinstance(url, str):
        return False, "URL must be a non-empty string."

    try:
        parsed = urlparse(url.strip())
    except Exception:
        return False, "Malformed URL format."

    if parsed.scheme not in ('https', 'http'):
        return False, "Webhook URL must use HTTP or HTTPS protocol."

    hostname = parsed.hostname or ''
    if not hostname:
        return False, "Webhook URL is missing a valid hostname."

    # Prevent internal cloud metadata scraping (SSRF protection)
    if hostname in ('169.254.169.254', 'metadata.google.internal'):
        return False, "Targeting internal cloud metadata endpoints is prohibited."

    # Enforce HTTPS unless running on localhost in development
    is_localhost = hostname in ('localhost', '127.0.0.1')
    if parsed.scheme != 'https' and not is_localhost:
        return False, "External webhook URLs must use HTTPS."

    return True, ""

def generate_signature(secret: str, payload_bytes: bytes) -> str:
    """Computes HMAC-SHA256 signature for outgoing webhook payload."""
    return hmac.new(secret.encode('utf-8'), payload_bytes, hashlib.sha256).hexdigest()

def register_webhook(client_name: str, url: str, events: list = None) -> tuple[dict | None, str | None]:
    """
    Registers a new webhook URL for the authenticated client.
    Returns:
        (webhook_data, error_message)
    """
    is_valid, err_msg = validate_webhook_url(url)
    if not is_valid:
        return None, err_msg

    valid_events = []
    if events and isinstance(events, list):
        for ev in events:
            if ev in SUPPORTED_EVENTS:
                valid_events.append(ev)
    if not valid_events:
        valid_events = ['analysis.completed']

    webhooks = _load_webhooks()
    webhook_id = f"wh_{uuid.uuid4().hex[:8]}"
    secret = f"whsec_{secrets.token_hex(24)}"
    now_iso = datetime.now(timezone.utc).isoformat()

    webhook_record = {
        "id": webhook_id,
        "client_name": client_name,
        "url": url.strip(),
        "events": valid_events,
        "secret": secret,
        "created_at": now_iso
    }

    webhooks[webhook_id] = webhook_record
    _save_webhooks(webhooks)

    logger.info(f"Registered webhook {webhook_id} for client '{client_name}' -> {url}")
    return webhook_record, None

def list_webhooks(client_name: str) -> list[dict]:
    """
    Returns registered webhooks belonging to the authenticated client.
    Masks the secret key for security.
    """
    webhooks = _load_webhooks()
    client_hooks = []
    for wh in webhooks.values():
        if wh.get('client_name') == client_name:
            wh_copy = wh.copy()
            # Mask secret in listings
            wh_copy['secret'] = wh_copy['secret'][:10] + '****************'
            client_hooks.append(wh_copy)
    return client_hooks

def delete_webhook(client_name: str, webhook_id: str) -> bool:
    """Deletes a webhook if it belongs to the authenticated client."""
    webhooks = _load_webhooks()
    if webhook_id in webhooks:
        if webhooks[webhook_id].get('client_name') == client_name:
            del webhooks[webhook_id]
            _save_webhooks(webhooks)
            logger.info(f"Deleted webhook {webhook_id} for client '{client_name}'")
            return True
    return False

def dispatch_webhook_event(event_name: str, data: dict, client_name: str = None) -> list[dict]:
    """
    Dispatches a webhook event to registered URLs with HMAC-SHA256 signatures.
    Fault-tolerant: delivery errors do not disrupt the caller.
    """
    webhooks = _load_webhooks()
    deliveries = []

    # Find matching webhooks
    targets = []
    for wh in webhooks.values():
        if client_name and wh.get('client_name') != client_name:
            continue
        if event_name in wh.get('events', []):
            targets.append(wh)

    if not targets:
        return deliveries

    event_id = f"evt_{uuid.uuid4().hex[:8]}"
    timestamp = datetime.now(timezone.utc).isoformat()

    payload_dict = {
        "event": event_name,
        "event_id": event_id,
        "timestamp": timestamp,
        "data": data
    }
    payload_bytes = json.dumps(payload_dict).encode('utf-8')

    for wh in targets:
        url = wh['url']
        secret = wh.get('secret', '')
        signature = generate_signature(secret, payload_bytes)

        headers = {
            "Content-Type": "application/json",
            "X-Webhook-Signature": f"sha256={signature}",
            "X-Webhook-Event": event_name,
            "X-Webhook-Id": wh['id'],
            "User-Agent": "CodeOptimiser-Webhook/1.0"
        }

        try:
            logger.info(f"Dispatching event '{event_name}' to {url}...")
            resp = requests.post(url, data=payload_bytes, headers=headers, timeout=5.0)
            deliveries.append({
                "webhook_id": wh['id'],
                "url": url,
                "status": "delivered" if 200 <= resp.status_code < 300 else "failed",
                "http_code": resp.status_code
            })
        except Exception as e:
            logger.warning(f"Failed to deliver webhook to {url}: {e}")
            deliveries.append({
                "webhook_id": wh['id'],
                "url": url,
                "status": "failed",
                "error": str(e)
            })

    return deliveries
