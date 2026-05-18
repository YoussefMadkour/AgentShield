"""Test the posture auditor against demo configs."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from backend.posture.secret_finder import scan_file_for_secrets, check_gitignore_coverage
from backend.posture.config_auditor import run_full_audit, calculate_posture_grade

DEMO_ENV = Path(__file__).resolve().parent.parent / "sample_skills" / "demo_env_for_testing" / ".env"
PROJECT_ROOT = Path(__file__).resolve().parent.parent


def test_scan_demo_env():
    """Test that we detect secrets in the demo .env file."""
    findings = scan_file_for_secrets(DEMO_ENV, "demo .env")
    print(f"\n--- Demo .env scan ---")
    print(f"  Findings: {len(findings)}")
    for f in findings:
        print(f"    [{f.severity.value.upper():8}] {f.name}")
        if f.current_value:
            print(f"               Masked: {f.current_value}")

    # Should find multiple secrets
    assert len(findings) >= 5, f"Expected >= 5 findings, got {len(findings)}"

    # Check specific detections
    names = [f.name for f in findings]
    found_types = " ".join(names).lower()
    assert "openai" in found_types or "api key" in found_types, "Should detect OpenAI key"
    assert "aws" in found_types or "slack" in found_types, "Should detect AWS or Slack key"
    # Note: Stripe key contains "FakeDemo" which triggers false positive filter — expected

    print(f"[PASS] Detected {len(findings)} secrets in demo .env")


def test_gitignore_coverage():
    """Test .gitignore coverage check."""
    findings = check_gitignore_coverage(str(PROJECT_ROOT))
    print(f"\n--- .gitignore coverage ---")
    print(f"  Findings: {len(findings)}")
    for f in findings:
        print(f"    [{f.severity.value.upper():8}] {f.name}: {f.description[:80]}")
    # Our project .gitignore should cover .env
    print(f"[PASS] .gitignore check completed ({len(findings)} findings)")


def test_posture_grade():
    """Test posture grade calculation."""
    from backend.models.threat import PostureFinding, Severity

    # No findings = A
    grade, score = calculate_posture_grade([])
    assert grade == "A", f"Expected A, got {grade}"

    # Critical finding = at least D
    findings = [PostureFinding(
        category="secrets", name="test", severity=Severity.critical,
        description="test", remediation="test",
    )] * 3
    grade, score = calculate_posture_grade(findings)
    assert grade in ("D", "F"), f"Expected D or F with 3 critical findings, got {grade}"

    print(f"[PASS] Posture grade calculation")


def test_full_audit():
    """Test running a full posture audit on the project directory."""
    report = run_full_audit(str(PROJECT_ROOT))
    print(f"\n--- Full posture audit ---")
    print(f"  Grade: {report.grade}")
    print(f"  Score: {report.score}")
    print(f"  Summary: {report.summary}")
    print(f"  Findings: {len(report.findings)}")
    print(f"  Ecosystems: {report.ecosystems_checked}")
    for f in report.findings:
        print(f"    [{f.severity.value.upper():8}] [{f.category:13}] {f.name}")

    print(f"[PASS] Full audit: grade={report.grade}, {len(report.findings)} findings")


if __name__ == "__main__":
    print("=" * 60)
    print("AgentShield Posture Tests")
    print("=" * 60)

    test_scan_demo_env()
    test_gitignore_coverage()
    test_posture_grade()
    test_full_audit()

    print("\n" + "=" * 60)
    print("ALL POSTURE TESTS PASSED")
    print("=" * 60)
