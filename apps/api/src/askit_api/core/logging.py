import logging


def configure_logging() -> None:
    """Sends the app's own logs to stderr next to uvicorn's.

    What goes in a log: ids, codes, counts and timings. Never question text,
    document content, names, emails or IPs (rules, 16).
    """
    logger = logging.getLogger("askit_api")
    if logger.handlers:
        return
    handler = logging.StreamHandler()
    handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(name)s %(message)s"))
    logger.addHandler(handler)
    logger.setLevel(logging.INFO)
