import logging
from logging.handlers import RotatingFileHandler

def configure_logging(paths):
    paths.logs.mkdir(parents=True,exist_ok=True)
    logger=logging.getLogger("potato")
    if logger.handlers: return logger
    logger.setLevel(logging.INFO)
    fmt=logging.Formatter("%(asctime)s | %(levelname)s | %(name)s | %(message)s")
    file=RotatingFileHandler(paths.logs/"potato.log",maxBytes=2_000_000,backupCount=4,encoding="utf-8")
    file.setFormatter(fmt)
    console=logging.StreamHandler()
    console.setFormatter(fmt)
    logger.addHandler(file)
    logger.addHandler(console)
    return logger
