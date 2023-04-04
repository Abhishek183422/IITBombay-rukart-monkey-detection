import configparser
from pathlib import Path
import logging

import logging
from logging.handlers import RotatingFileHandler

# Set up logging
logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

log_filename = "agritech.log"
file_handler = RotatingFileHandler(log_filename, maxBytes=10 * 1024 * 1024, backupCount=5)
file_handler.setLevel(logging.INFO)
formatter = logging.Formatter("%(asctime)s - %(levelname)s - %(module)s: - %(message)s")
file_handler.setFormatter(formatter)
logger.addHandler(file_handler)
console_handler = logging.StreamHandler()
console_handler.setLevel(logging.INFO)
formatter = logging.Formatter("%(asctime)s - %(levelname)s - %(module)s: - %(message)s")
console_handler.setFormatter(formatter)
logger.addHandler(console_handler)


def load_config():
    config = configparser.ConfigParser(inline_comment_prefixes="#")
    config_path = Path("./config.ini").resolve()
    if config_path.exists():
        config.read(config_path)
    else:
        logger.error(f"config file is not present at {config_path}. Exiting..")
        exit()
    return config

