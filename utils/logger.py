import logging
from logging.handlers import RotatingFileHandler

from config.settings import ROOT


def log_failure(operation, error):
    logger = logging.getLogger("traffic_monitor")
    if not logger.handlers:
        folder = ROOT / "logs"
        folder.mkdir(exist_ok=True)
        handler = RotatingFileHandler(folder / "monitor.log", maxBytes=1_000_000, backupCount=2)
        handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
        logger.addHandler(handler)
        logger.propagate = False
    logger.error("%s failed: %s", operation, type(error).__name__)
