import logging
import sys
from typing import Final

INFO: Final[int] = logging.INFO
WARN: Final[int] = logging.WARNING
ERROR: Final[int] = logging.ERROR
AUDIT: Final[int] = 25
SECURITY: Final[int] = 21
AI: Final[int] = 23


class AuditIQFilter(logging.Filter):
    def filter(self, record: logging.LogRecord) -> bool:
        return True


def setup_logging() -> None:
    logging.addLevelName(AUDIT, "AUDIT")
    logging.addLevelName(SECURITY, "SECURITY")
    logging.addLevelName(AI, "AI")

    root_logger = logging.getLogger()
    if root_logger.handlers:
        for handler in list(root_logger.handlers):
            root_logger.removeHandler(handler)
            handler.close()

    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(name)s %(message)s"))
    handler.addFilter(AuditIQFilter())

    root_logger.setLevel(INFO)
    root_logger.addHandler(handler)

    logging.getLogger("uvicorn").setLevel(INFO)
    logging.getLogger("uvicorn.access").setLevel(INFO)
    logging.getLogger("auditiq.audit").setLevel(AUDIT)
    logging.getLogger("auditiq.security").setLevel(SECURITY)
    logging.getLogger("auditiq.ai").setLevel(AI)


# Dedicated loggers for each custom level
audit_logger = logging.getLogger("auditiq.audit")
security_logger = logging.getLogger("auditiq.security")
ai_logger = logging.getLogger("auditiq.ai")
