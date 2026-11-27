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

DATA_DIR = Path(__file__).resolve().parent / 'data'
DATA_DIR.mkdir(exist_ok=True)
WEBHOOKS_FILE = DATA_DIR / 'webhooks.json'

logger = logging.getLogger(__name__)

SUPPORTED_EVENTS = ['analysis.completed', 'test.ping']

def _load_webhooks():
    """Loads webhooks from local JSON storage."""
    if not WEBHOOKS_FILE.exists():
        return {}
    try:
        with open(WEBHOOKS_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        logger.error(f"Failed to read webhooks file: {e}")
        return {}

def _save_webhooks(data):
    """Saves webhooks dictionary to local JSON storage."""
    try:
        with open(WEBHOOKS_FILE, 'w', encoding='utf-8') as f:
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
