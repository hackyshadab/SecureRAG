from security.sensitive_data import SensitiveDataScanner


def test_detects_common_sensitive_categories_without_returning_values():
    scanner = SensitiveDataScanner()
    finding = scanner.scan("Contact dev@example.com; password=correct-horse; token: ghp_abcdefghijklmnopqrstuvwxyz123456")
    assert finding.detected
    assert "email" in finding.categories
    assert "password_assignment" in finding.categories
    assert "github_token" in finding.categories
    assert "correct-horse" not in str(finding)


def test_redacts_detected_values():
    scanner = SensitiveDataScanner()
    source = "Email me at dev@example.com; password=correct-horse"
    result = scanner.redact(source)
    assert "dev@example.com" not in result
    assert "correct-horse" not in result
    assert "[REDACTED:EMAIL]" in result
    assert "[REDACTED:PASSWORD_ASSIGNMENT]" in result


def test_can_scan_custom_identifiers():
    scanner = SensitiveDataScanner({"employee_id": r"EMP-[0-9]{6}"})
    assert "employee_id" in scanner.scan("EMP-123456").categories
