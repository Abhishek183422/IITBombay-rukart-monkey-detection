import configparser
from pathlib import Path
import logging
import cv2

import logging
from logging.handlers import RotatingFileHandler

import datetime

def get_start_message(data):
    now = datetime.datetime.now()
    text = 'MONKEY DETECTOR'
    border = '#' * 63
    empty = '#'+' ' * 61+'#'
    middle = '#'+' ' * ((62 - len(text)) // 2) + text + ' ' * ((62 - len(text)) // 2 - (63 - len(text)) % 2)+'#'
    date = 'Start Date: ' + now.strftime('%Y-%m-%d %H:%M:%S')
    date_middle = '#'+' ' * ((62 - len(date)) // 2) + date + ' ' * ((62 - len(date)) // 2 - (63 - len(date)) % 2)+'#'

    pattern = f"""
    {border}
    {empty}
    {empty}
    {empty}
    {middle}
    {date_middle}
    {empty}
    {empty}
    {empty}
    {border}

    CONFIGURATION:

    {data}

    {'-' * 100}
    """
    return pattern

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


def format_dict(data):
    # Get the maximum length of the keys and values
    max_key_length = max(len(str(key)) for key in data.keys())*3
    max_value_length = max(len(str(value)) for value in data.values())*5
    # Print the table headers
    msg = f"\n"

    # Print each key-value pair in a row
    for section in data.sections():
        msg = msg + f"[ {section} ]\n"
        for key, value in data[section].items():
            msg = msg + f"{str(key):<{max_key_length}}  {str(value):>{max_value_length}}\n"
    
    # msg = msg + f"\n{'-'*63}\n\n"
    return msg


def draw_bbox(frame, box, label, confidence):
    x0, y0, x1, y1 = box
    cv2.rectangle(frame, (int(x0), int(y0)), (int(x1), int(y1)), (255, 0, 0), 2)
    text = f"{label}: {confidence:.2f}"
    cv2.putText(frame, text, (int(x0), int(y0 - 5)), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 0, 0), 2)


