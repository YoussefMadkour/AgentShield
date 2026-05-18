"""
Vault access policy engine — controls which agents can use which credentials.
"""
from __future__ import annotations

from urllib.parse import urlparse


def check_domain_allowed(target_url: str, allowed_domains: list[str]) -> bool:
    """Check if a target URL's domain is in the allowed list."""
    if not allowed_domains:
        return True  # No restrictions = allow all

    try:
        parsed = urlparse(target_url)
        host = parsed.hostname or ""
    except Exception:
        return False

    for domain in allowed_domains:
        # Exact match or subdomain match
        if host == domain or host.endswith(f".{domain}"):
            return True

    return False


def check_method_allowed(method: str, allowed_methods: list[str]) -> bool:
    """Check if the HTTP method is allowed."""
    if not allowed_methods:
        return True
    return method.upper() in [m.upper() for m in allowed_methods]


# Default domain mappings for known services
SERVICE_DOMAINS: dict[str, list[str]] = {
    "stripe": ["api.stripe.com"],
    "openai": ["api.openai.com"],
    "anthropic": ["api.anthropic.com"],
    "github": ["api.github.com"],
    "aws": ["amazonaws.com"],
    "google": ["googleapis.com", "generativelanguage.googleapis.com"],
    "slack": ["slack.com", "api.slack.com"],
    "twilio": ["api.twilio.com"],
    "sendgrid": ["api.sendgrid.com"],
    "supabase": ["supabase.co"],
    "firebase": ["firebaseio.com", "firebase.googleapis.com"],
}


def get_allowed_domains_for_service(service: str) -> list[str]:
    """Get allowed domains for a known service."""
    return SERVICE_DOMAINS.get(service.lower(), [])
