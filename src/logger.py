import logging
import os
from datetime import datetime

def setup_logger():
    # Ensure logs directory exists
    log_dir = "logs"
    if not os.path.exists(log_dir):
        os.makedirs(log_dir)

    # Generate log filename with current date metadata
    current_date = datetime.now().strftime("%Y%m%d")
    log_filename = os.path.join(log_dir, f"pitch_{current_date}.log")

    # Configure root logger
    logger = logging.getLogger("PitchCLI")
    logger.setLevel(logging.DEBUG)

    # File handler for all logs
    file_handler = logging.FileHandler(log_filename, encoding='utf-8')
    file_handler.setLevel(logging.DEBUG)

    # Formatter
    formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    file_handler.setFormatter(formatter)

    # Avoid adding multiple handlers if setup_logger is called multiple times
    if not logger.handlers:
        logger.addHandler(file_handler)

    return logger

# Create a default logger instance
logger = setup_logger()
logger.info("Session started")
