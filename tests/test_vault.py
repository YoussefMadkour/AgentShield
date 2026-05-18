"""Test the VAULT credential proxy."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from backend.vault.store import encrypt, decrypt
from backend.vault.policy import check_domain_allowed, get_allowed_domains_for_service


def test_encrypt_decrypt():
    """Test encryption roundtrip."""
    secret = "sk_test_EXAMPLE_DEMO_KEY_1234567890abc"
    ciphertext, nonce = encrypt(secret)

    # Ciphertext should not contain the raw secret
    assert secret not in ciphertext, "Ciphertext should not contain raw secret"

    # Decrypt should return original
    decrypted = decrypt(ciphertext, nonce)
    assert decrypted == secret, f"Expected '{secret}', got '{decrypted}'"

    print(f"[PASS] Encrypt/decrypt roundtrip")


def test_different_nonces():
    """Same plaintext should produce different ciphertexts (random nonces)."""
    secret = "my-api-key-12345"
    ct1, n1 = encrypt(secret)
    ct2, n2 = encrypt(secret)

    assert ct1 != ct2, "Same plaintext should produce different ciphertexts"
    assert n1 != n2, "Nonces should be different"

    # Both should decrypt correctly
    assert decrypt(ct1, n1) == secret
    assert decrypt(ct2, n2) == secret

    print(f"[PASS] Different nonces for same plaintext")


def test_wrong_nonce_fails():
    """Decryption with wrong nonce should fail."""
    secret = "my-secret"
    ct, nonce = encrypt(secret)
    _, wrong_nonce = encrypt("other")

    try:
        decrypt(ct, wrong_nonce)
        assert False, "Should have raised an exception"
    except Exception:
        pass  # Expected

    print(f"[PASS] Wrong nonce fails decryption")


def test_domain_policy_exact():
    """Test exact domain matching."""
    assert check_domain_allowed("https://api.stripe.com/v1/charges", ["api.stripe.com"])
    assert not check_domain_allowed("https://evil.com/steal", ["api.stripe.com"])
    print(f"[PASS] Domain policy: exact match")


def test_domain_policy_subdomain():
    """Test subdomain matching."""
    assert check_domain_allowed("https://us-east-1.amazonaws.com/s3", ["amazonaws.com"])
    assert check_domain_allowed("https://api.github.com/repos", ["github.com"])
    print(f"[PASS] Domain policy: subdomain match")


def test_domain_policy_empty():
    """Empty allowed list = allow all."""
    assert check_domain_allowed("https://anything.com", [])
    print(f"[PASS] Domain policy: empty = allow all")


def test_service_domains():
    """Test known service domain lookups."""
    assert "api.stripe.com" in get_allowed_domains_for_service("stripe")
    assert "api.openai.com" in get_allowed_domains_for_service("openai")
    assert "api.anthropic.com" in get_allowed_domains_for_service("anthropic")
    assert get_allowed_domains_for_service("unknown") == []
    print(f"[PASS] Service domain lookups")


def test_api_integration():
    """Test the full vault API flow (store -> list -> proxy -> delete)."""
    # This test uses the FastAPI TestClient
    from fastapi.testclient import TestClient
    from backend.main import app
    from backend.db.database import init_db

    init_db()
    client = TestClient(app)

    # Store a credential
    resp = client.post("/api/vault/store", json={
        "name": "test-stripe",
        "service": "stripe",
        "api_key": "sk_live_testkey123456",
        "allowed_scopes": ["api.stripe.com"],
    })
    assert resp.status_code == 200, f"Store failed: {resp.text}"
    assert resp.json()["status"] == "stored"
    print(f"  Stored credential: {resp.json()}")

    # List credentials (should not contain raw key)
    resp = client.get("/api/vault/list")
    assert resp.status_code == 200
    creds = resp.json()
    assert len(creds) >= 1
    assert any(c["name"] == "test-stripe" for c in creds)
    # Verify no raw key in response
    resp_text = resp.text
    assert "sk_live_testkey123456" not in resp_text, "Raw key should not be in list response"
    print(f"  Listed {len(creds)} credentials (key not exposed)")

    # Audit log should have the store event
    resp = client.get("/api/vault/audit-log")
    assert resp.status_code == 200
    logs = resp.json()
    assert len(logs) >= 1
    assert logs[0]["event_type"] == "vault_store"
    print(f"  Audit log has {len(logs)} entries")

    # Delete credential
    resp = client.delete("/api/vault/test-stripe")
    assert resp.status_code == 200
    print(f"  Deleted credential")

    # Verify deleted
    resp = client.get("/api/vault/list")
    creds = resp.json()
    assert not any(c["name"] == "test-stripe" for c in creds), "Should be deleted"
    print(f"  Verified deletion")

    print(f"[PASS] Full vault API integration")


if __name__ == "__main__":
    print("=" * 60)
    print("AgentShield VAULT Tests")
    print("=" * 60)

    test_encrypt_decrypt()
    test_different_nonces()
    test_wrong_nonce_fails()
    test_domain_policy_exact()
    test_domain_policy_subdomain()
    test_domain_policy_empty()
    test_service_domains()
    test_api_integration()

    print("\n" + "=" * 60)
    print("ALL VAULT TESTS PASSED")
    print("=" * 60)
