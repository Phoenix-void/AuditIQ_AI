import os
import tomllib
from pathlib import Path

# Project root is 3 levels up from this file:
# tests/unit/test_security_config.py -> tests/unit -> tests -> backend -> apps -> root
PROJECT_ROOT = Path(__file__).resolve().parents[4]


def test_gitleaks_config_exists_and_valid() -> None:
    config_path = PROJECT_ROOT / ".gitleaks.toml"
    assert config_path.exists(), "Gitleaks config file must exist"

    with open(config_path, "rb") as f:
        config = tomllib.load(f)

    # Verify custom rules are defined
    assert "rules" in config
    rule_ids = [rule["id"] for rule in config["rules"]]
    assert "auditiq-supabase-key" in rule_ids
    assert "auditiq-stripe-key" in rule_ids
    assert "auditiq-openai-key" in rule_ids


def test_security_scan_script_exists() -> None:
    script_path = PROJECT_ROOT / "scripts" / "security-scan.ps1"
    assert script_path.exists(), "Security scan script must exist"


def test_ci_workflow_exists() -> None:
    workflow_path = PROJECT_ROOT / ".github" / "workflows" / "security.yml"
    assert workflow_path.exists(), "Security CI workflow must exist"
