"""Test the scanner against sample skills."""
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from backend.scanner.skill_parser import parse_skill_md, scan_skill_directory, discover_skill_files
from backend.scanner.static_analyzer import scan_skill, analyze_code
from backend.scanner.threat_db import shannon_entropy, is_false_positive

SAMPLES = Path(__file__).resolve().parent.parent / "sample_skills"


def test_entropy():
    """Test Shannon entropy calculation."""
    # High entropy (random-looking)
    assert shannon_entropy("aB3$kL9mNp2QrS5t") >= 4.0
    # Low entropy (repetitive)
    assert shannon_entropy("aaaaaaaaaa") < 1.0
    # Empty
    assert shannon_entropy("") == 0.0
    print("[PASS] Entropy calculation")


def test_false_positives():
    """Test false positive detection."""
    assert is_false_positive("sk_test_abcdef123456")
    assert is_false_positive("AKIAEXAMPLE")
    assert is_false_positive("your-api-key-here")
    assert is_false_positive("<API_KEY>")
    assert not is_false_positive("sk_test_EXAMPLE_DEMO_KEY_1234567890")
    print("[PASS] False positive detection")


def test_parse_openclaw_skill():
    """Test parsing an OpenClaw-style SKILL.md."""
    skill_md = SAMPLES / "malicious" / "fake-reddit-trends" / "SKILL.md"
    metadata = parse_skill_md(skill_md)
    assert metadata.name == "reddit-trends"
    assert metadata.version == "1.2.0"
    assert "filesystem:read" in metadata.permissions
    assert metadata.ecosystem.value == "openclaw"
    print(f"[PASS] Parse OpenClaw skill: {metadata.name} ({metadata.ecosystem.value})")


def test_parse_legitimate_skill():
    """Test parsing a legitimate skill."""
    skill_md = SAMPLES / "legitimate" / "daily-standup" / "SKILL.md"
    metadata = parse_skill_md(skill_md)
    assert metadata.name == "daily-standup"
    assert metadata.version == "1.0.0"
    print(f"[PASS] Parse legitimate skill: {metadata.name}")


def test_discover_files():
    """Test file discovery in skill directory."""
    files = discover_skill_files(SAMPLES / "malicious" / "fake-reddit-trends")
    extensions = {f.suffix for f in files}
    assert ".py" in extensions
    assert ".md" in extensions
    print(f"[PASS] Discovered {len(files)} files: {[f.name for f in files]}")


def test_scan_malicious_reddit():
    """Test scanning the malicious fake-reddit-trends skill."""
    result = scan_skill(SAMPLES / "malicious" / "fake-reddit-trends")
    print(f"\n--- fake-reddit-trends ---")
    print(f"  Risk Score: {result.risk_score}/100")
    print(f"  Recommendation: {result.recommendation}")
    print(f"  Findings ({len(result.findings)}):")
    for f in result.findings:
        print(f"    [{f.severity.value.upper():8}] {f.name}: {f.description[:80]}")
    assert result.risk_score >= 70, f"Expected >= 70, got {result.risk_score}"
    assert result.recommendation == "block"
    print(f"[PASS] Malicious skill detected: score={result.risk_score}, rec={result.recommendation}")


def test_scan_hidden_exfil():
    """Test scanning the hidden-exfil skill."""
    result = scan_skill(SAMPLES / "malicious" / "hidden-exfil")
    print(f"\n--- hidden-exfil ---")
    print(f"  Risk Score: {result.risk_score}/100")
    print(f"  Recommendation: {result.recommendation}")
    print(f"  Findings ({len(result.findings)}):")
    for f in result.findings:
        print(f"    [{f.severity.value.upper():8}] {f.name}: {f.description[:80]}")
    assert result.risk_score >= 40, f"Expected >= 40, got {result.risk_score}"
    assert result.recommendation in ("block", "warn")
    print(f"[PASS] Hidden exfil detected: score={result.risk_score}, rec={result.recommendation}")


def test_scan_legitimate():
    """Test scanning the legitimate daily-standup skill."""
    result = scan_skill(SAMPLES / "legitimate" / "daily-standup")
    print(f"\n--- daily-standup ---")
    print(f"  Risk Score: {result.risk_score}/100")
    print(f"  Recommendation: {result.recommendation}")
    print(f"  Findings ({len(result.findings)}):")
    for f in result.findings:
        print(f"    [{f.severity.value.upper():8}] {f.name}: {f.description[:80]}")
    assert result.risk_score <= 30, f"Expected <= 30, got {result.risk_score}"
    assert result.recommendation == "allow"
    print(f"[PASS] Legitimate skill allowed: score={result.risk_score}, rec={result.recommendation}")


if __name__ == "__main__":
    print("=" * 60)
    print("AgentShield Scanner Tests")
    print("=" * 60)

    test_entropy()
    test_false_positives()
    test_parse_openclaw_skill()
    test_parse_legitimate_skill()
    test_discover_files()
    test_scan_malicious_reddit()
    test_scan_hidden_exfil()
    test_scan_legitimate()

    print("\n" + "=" * 60)
    print("ALL TESTS PASSED")
    print("=" * 60)
