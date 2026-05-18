"""
Credential proxy — makes API calls on behalf of agents without exposing raw keys.
"""
from __future__ import annotations

import json
from datetime import datetime

import httpx

from backend.vault.store import decrypt
from backend.vault.policy import check_domain_allowed, get_allowed_domains_for_service


async def proxy_request(
    target_url: str,
    method: str,
    headers: dict[str, str],
    body: str | None,
    credential_key: str,
    credential_nonce: str,
    service: str,
    allowed_domains: list[str] | None = None,
) -> dict:
    """
    Make an API request with injected credentials.
    The agent never sees the raw credential — it's injected at the proxy boundary.
    """
    # Determine allowed domains
    domains = allowed_domains or get_allowed_domains_for_service(service)

    # Policy check
    if domains and not check_domain_allowed(target_url, domains):
        return {
            "status": 403,
            "error": f"Domain not allowed for service '{service}'. Allowed: {domains}",
            "proxied": False,
        }

    # Decrypt the credential
    try:
        raw_key = decrypt(credential_key, credential_nonce)
    except Exception as e:
        return {
            "status": 500,
            "error": "Failed to decrypt credential",
            "proxied": False,
        }

    # Inject credential based on service type
    auth_headers = _build_auth_headers(service, raw_key)
    merged_headers = {**headers, **auth_headers}

    # Remove any agent-supplied auth (the proxy is the auth source)
    for key in list(merged_headers.keys()):
        if key.lower() in ("authorization", "x-api-key") and key not in auth_headers:
            del merged_headers[key]

    # Make the request
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.request(
                method=method.upper(),
                url=target_url,
                headers=merged_headers,
                content=body.encode() if body else None,
            )

            return {
                "status": response.status_code,
                "headers": dict(response.headers),
                "body": response.text[:10000],  # Cap response size
                "proxied": True,
                "proxied_at": datetime.utcnow().isoformat(),
            }
    except httpx.TimeoutException:
        return {"status": 504, "error": "Upstream request timed out", "proxied": False}
    except Exception as e:
        return {"status": 502, "error": f"Proxy error: {str(e)[:200]}", "proxied": False}


def _build_auth_headers(service: str, api_key: str) -> dict[str, str]:
    """Build authentication headers based on service type."""
    service_lower = service.lower()

    # Bearer token services
    if service_lower in ("openai", "anthropic", "github", "slack", "supabase"):
        if service_lower == "anthropic":
            return {"x-api-key": api_key, "anthropic-version": "2023-06-01"}
        return {"Authorization": f"Bearer {api_key}"}

    # API key header services
    if service_lower in ("sendgrid",):
        return {"Authorization": f"Bearer {api_key}"}

    if service_lower in ("stripe",):
        return {"Authorization": f"Bearer {api_key}"}

    if service_lower in ("google",):
        return {"x-goog-api-key": api_key}

    # Default: Bearer token
    return {"Authorization": f"Bearer {api_key}"}
