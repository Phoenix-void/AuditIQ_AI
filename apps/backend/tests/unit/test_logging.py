import logging

from app.logging import AUDIT, AI, SECURITY, setup_logging


def test_setup_logging_registers_expected_handlers_and_levels() -> None:
    setup_logging()

    root_logger = logging.getLogger()
    assert root_logger.handlers

    audit_logger = logging.getLogger("auditiq.audit")
    assert audit_logger.level <= AUDIT
    assert logging.getLogger("auditiq.security").level <= SECURITY
    assert logging.getLogger("auditiq.ai").level <= AI
