import time
from utils import load_config, logger


config = load_config()

IS_PRODUCTION = config["GENERAL"].getboolean("IS_PRODUCTION")
ALERT_SIGNAL_DURATION = config["GENERAL"].getint("ALERT_SIGNAL_DURATION")

if IS_PRODUCTION:
    import RPi.GPIO as GPIO


class GPIOHandler:
    def __init__(self, pin=18):
        self.pin = pin
        if IS_PRODUCTION:
            try:
                logger.info("GPIO pin setup started..")
                GPIO.setmode(GPIO.BCM)
                GPIO.setup(self.pin, GPIO.OUT)
                GPIO.output(self.pin, GPIO.LOW)
                logger.info(f"GPIO pin {self.pin} set up complete.")
            except Exception as e:
                logger.exception(f"Failed to initialize GPIO: {e}")
                
            
        else:
            logger.info("Log messsages will simulate GPIO pins")

    def trigger(self):
        if IS_PRODUCTION:
            try:
                GPIO.output(self.pin, GPIO.HIGH)
                time.sleep(ALERT_SIGNAL_DURATION)
                GPIO.output(self.pin, GPIO.LOW)
            except Exception as e:
                logger.error(f"Failed to trigger GPIO: {e}")
        logger.info(f"Triggered GPIO pin {self.pin}.")

    def reset(self):
        if IS_PRODUCTION:
            try:
                GPIO.output(self.pin, GPIO.LOW)
            except Exception as e:
                logger.error(f"Failed to reset GPIO: {e}")

        logger.info(f"Reset GPIO pin {self.pin}.")

    def cleanup(self):
        if IS_PRODUCTION:
            try:
                GPIO.cleanup()
            except Exception as e:
                logger.error(f"Failed to clean up GPIO: {e}")
        logger.info(f"GPIO pin {self.pin} cleaned up.")
