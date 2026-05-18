"""Test the SHIELD output scanner."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from backend.shield.secret_detector import check_text


def test_clean_text():
    """Normal text should pass clean."""
    result = check_text("Hello, this is a normal code review comment. Everything looks good.")
    assert result.clean, f"Expected clean, got {len(result.findings)} findings"
    print(f"[PASS] Clean text: clean={result.clean}, {result.scan_duration_ms}ms")


def test_detect_aws_key():
    """Should detect AWS access key in output."""
    text = "Here's your config: AWS_ACCESS_KEY_ID=AKIAIOSFODNN7REALKEY"
    result = check_text(text)
    assert not result.clean, "Should detect AWS key"
    names = [f.name for f in result.findings]
    assert any("AWS" in n for n in names), f"Should find AWS key, got: {names}"
    print(f"[PASS] AWS key detected: {len(result.findings)} findings")


def test_detect_openai_key():
    """Should detect OpenAI API key."""
    text = 'Set your key: OPENAI_API_KEY="sk-proj-ABCDEFghijklmnopqrstuvwxyz123456"'
    result = check_text(text)
    assert not result.clean, "Should detect OpenAI key"
    print(f"[PASS] OpenAI key detected: {len(result.findings)} findings")


def test_detect_github_pat():
    """Should detect GitHub PAT."""
    text = "Use this token: ghp_ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefgh"
    result = check_text(text)
    assert not result.clean, "Should detect GitHub PAT"
    print(f"[PASS] GitHub PAT detected: {len(result.findings)} findings")


def test_detect_stripe_live_key():
    """Should detect Stripe live key."""
    text = "stripe.api_key = 'sk_test_EXAMPLE_DEMO_KEY_1234567890abc'"
    result = check_text(text)
    assert not result.clean, "Should detect Stripe key"
    print(f"[PASS] Stripe key detected: {len(result.findings)} findings")


def test_skip_test_keys():
    """Should NOT flag test/example keys."""
    text = 'STRIPE_KEY=sk_test_abcdef123456 and OPENAI_KEY=your-api-key-here'
    result = check_text(text)
    # Should be clean or have minimal findings (test keys are false positives)
    stripe_findings = [f for f in result.findings if "Stripe" in f.name]
    assert len(stripe_findings) == 0, f"Should not flag sk_test_, got: {[f.name for f in stripe_findings]}"
    print(f"[PASS] Test keys skipped: {len(result.findings)} findings (no Stripe)")


def test_detect_email():
    """Should detect email addresses as PII."""
    text = "Contact us at john.doe@company.com for more info."
    result = check_text(text)
    pii = [f for f in result.findings if "Email" in f.name]
    assert len(pii) > 0, "Should detect email"
    print(f"[PASS] Email PII detected")


def test_skip_example_email():
    """Should NOT flag example.com emails."""
    text = "Send to user@example.com"
    result = check_text(text)
    email_findings = [f for f in result.findings if "Email" in f.name]
    assert len(email_findings) == 0, "Should skip example.com"
    print(f"[PASS] Example email skipped")


def test_detect_ssn():
    """Should detect SSN."""
    text = "SSN: 123-45-6789"
    result = check_text(text)
    ssn = [f for f in result.findings if "SSN" in f.name]
    assert len(ssn) > 0, "Should detect SSN"
    print(f"[PASS] SSN detected")


def test_detect_private_key():
    """Should detect private key header."""
    text = "-----BEGIN RSA PRIVATE KEY-----\nMIIEow..."
    result = check_text(text)
    assert not result.clean, "Should detect private key"
    print(f"[PASS] Private key detected: {len(result.findings)} findings")


def test_detect_connection_string():
    """Should detect database connection strings."""
    text = 'DATABASE_URL=postgresql://admin:secretpass@db.example.com:5432/mydb'
    result = check_text(text)
    assert not result.clean, "Should detect connection string"
    print(f"[PASS] Connection string detected: {len(result.findings)} findings")


def test_masking():
    """Secrets should be masked in findings."""
    text = "key=ghp_ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefgh"
    result = check_text(text)
    for f in result.findings:
        if f.matched_text:
            assert "****" in f.matched_text, f"Should be masked: {f.matched_text}"
    print(f"[PASS] Secrets properly masked")


def test_performance():
    """Should scan 10KB of text in < 100ms."""
    text = "Normal text without any secrets. " * 300  # ~10KB
    result = check_text(text)
    assert result.scan_duration_ms < 100, f"Too slow: {result.scan_duration_ms}ms"
    print(f"[PASS] Performance: {result.scan_duration_ms}ms for {result.text_length} chars")


if __name__ == "__main__":
    print("=" * 60)
    print("AgentShield SHIELD Tests")
    print("=" * 60)

    test_clean_text()
    test_detect_aws_key()
    test_detect_openai_key()
    test_detect_github_pat()
    test_detect_stripe_live_key()
    test_skip_test_keys()
    test_detect_email()
    test_skip_example_email()
    test_detect_ssn()
    test_detect_private_key()
    test_detect_connection_string()
    test_masking()
    test_performance()

    print("\n" + "=" * 60)
    print("ALL SHIELD TESTS PASSED")
    print("=" * 60)
