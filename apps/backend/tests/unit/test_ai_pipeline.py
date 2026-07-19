"""Unit tests for the AI pipeline (provider abstraction, prompt, validation)."""
from __future__ import annotations

from unittest.mock import MagicMock, patch

import app.ai_pipeline as ai_pipeline
from app.ai_pipeline import AIProvider, AuditAnalysis, compile_prompt, generate_audit_analysis


VALID_JSON = """
{
  "executive_summary": "The business should automate invoice reconciliation.",
  "ai_readiness_score": 72,
  "automation_opportunities": ["Automate data entry", "Use RPA for reconciliation"],
  "estimated_savings_low": 40000,
  "estimated_savings_high": 90000,
  "roadmap_30_days": ["Map current process"],
  "roadmap_90_days": ["Pilot RPA bot"],
  "roadmap_180_days": ["Scale to all regions"],
  "roadmap_360_days": ["Full automation"],
  "priority_matrix": [{"name": "Reconciliation", "impact": "high", "effort": "medium", "score": 8}]
}
"""


def test_compile_prompt_includes_context() -> None:
    prompt = compile_prompt(
        business_objective="Reduce manual entry",
        primary_bottleneck="Invoices are manual",
        industry="retail",
        tools_used=["Excel"],
    )
    assert "Reduce manual entry" in prompt
    assert "Invoices are manual" in prompt
    assert "retail" in prompt
    assert "Excel" in prompt


def test_generate_audit_analysis_primary_success() -> None:
    fake_resp = MagicMock()
    fake_resp.choices = [MagicMock()]
    fake_resp.choices[0].message.content = VALID_JSON
    fake_resp.usage.prompt_tokens = 100
    fake_resp.usage.completion_tokens = 200

    with patch.object(ai_pipeline, "_call_provider", return_value=(VALID_JSON, 100, 200)) as mock_call:
        result = generate_audit_analysis("obj", "bottleneck")
        assert isinstance(result, AuditAnalysis)
        assert result.ai_readiness_score == 72
        assert len(result.automation_opportunities) == 2
        mock_call.assert_called_once()


def test_generate_audit_analysis_falls_back_on_provider_error() -> None:
    call_count = {"n": 0}

    def side_effect(provider, prompt):
        call_count["n"] += 1
        if provider == AIProvider.OPENAI:
            raise ai_pipeline.AIError(ai_pipeline.AIErrorType.RATE_LIMIT, "rate limited", provider)
        return VALID_JSON, 50, 80

    with patch.object(ai_pipeline, "_call_provider", side_effect=side_effect):
        result = generate_audit_analysis("obj", "bottleneck")
        assert isinstance(result, AuditAnalysis)
        # Primary retried (rate-limit is retryable) then fallback succeeded.
        # 3 retries on primary + 1 fallback call = 4 total.
        assert call_count["n"] == 4


def test_generate_audit_analysis_raises_on_invalid_response() -> None:
    bad_json = '{"executive_summary": "x"}'  # missing required fields
    with patch.object(ai_pipeline, "_call_provider", return_value=(bad_json, 10, 10)):
        try:
            generate_audit_analysis("obj", "bottleneck")
            assert False, "Expected AIError"
        except ai_pipeline.AIError as exc:
            assert exc.error_type == ai_pipeline.AIErrorType.INVALID_RESPONSE
