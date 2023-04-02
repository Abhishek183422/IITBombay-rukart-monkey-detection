import configparser
config = configparser.ConfigParser()
config.read("../config.ini")
IS_PRODUCTION = config["GENERAL"].getboolean("IS_PRODUCTION")

import time
import logging


logger = logging.getLogger(__name__)

if IS_PRODUCTION:
    import RPi.GPIO as GPIO


class GPIOHandler:
    def __init__(self, pin=18):
        self.pin = pin
        if IS_PRODUCTION:
            GPIO.setmode(GPIO.BCM)
            GPIO.setup(self.pin, GPIO.OUT)
            GPIO.output(self.pin, GPIO.LOW)
        logger.info(f"GPIO pin {self.pin} set up.")

    def trigger(self):
        if IS_PRODUCTION:
            GPIO.output(self.pin, GPIO.HIGH)
            time.sleep(1)
            GPIO.output(self.pin, GPIO.LOW)
        logger.info(f"Triggered GPIO pin {self.pin}.")

    def reset(self):
        if IS_PRODUCTION:
            GPIO.output(self.pin, GPIO.LOW)
        logger.info(f"Reset GPIO pin {self.pin}.")

    def cleanup(self):
        if IS_PRODUCTION:
            GPIO.cleanup()
        logger.info(f"GPIO pin {self.pin} cleaned up.")
