import configparser
import logging
import threading
import time

from buffer import Buffer
from camera_handler import CameraHandler
from gpio_handler import GPIOHandler
from model_handler import ModelHandler

# Set up logging
logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

console_handler = logging.StreamHandler()
console_handler.setLevel(logging.INFO)
formatter = logging.Formatter("%(asctime)s - %(levelname)s - %(message)s")
console_handler.setFormatter(formatter)
logger.addHandler(console_handler)

# Constants
config = configparser.ConfigParser()
config.read("../config.ini")

try:
    IS_PRODUCTION = config.getboolean("GENERAL", "IS_PRODUCTION")
except ValueError:
    logger.error("Unable to read IS_PRODUCTION from the configuration file")
    exit(1)

# Constants
try:
    CONFIDENCE_THRESHOLD = float(config["GENERAL"]["CONFIDENCE_THRESHOLD"])
    COOLDOWN_TIME = int(config["GENERAL"]["COOLDOWN_TIME"])
    BUFFER_SIZE = int(config["GENERAL"]["BUFFER_SIZE"])
    CAMERA_RESOLUTION_WIDTH = int(config["GENERAL"]["CAMERA_RESOLUTION_WIDTH"])
    CAMERA_RESOLUTION_HEIGHT = int(
        config["GENERAL"]["CAMERA_RESOLUTION_HIGHT"])
    GPIO_PIN = int(config["GENERAL"]["GPIO_PIN"])
except ValueError:
    logger.error(
        "Failed to load required constants from the configuration file")
    exit(1)


def trigger_hardware(gpio_handler):
    gpio_handler.trigger()
    time.sleep(COOLDOWN_TIME)
    gpio_handler.reset()


def process_frame(frame, model_handler):
    if frame is None:
        logger.warning("Unable to read frame from the camera")
        return 0.0
    confidence, label = model_handler.run_inference(frame)
    return confidence if label == 1 else 0.0


def main():

    # Initialize handlers
    gpio_handler = GPIOHandler(pin=GPIO_PIN)
    if IS_PRODUCTION:
        CAMERA_ID = int(config["GENERAL"]["CAMERA_ID"])
        camera_handler = CameraHandler(camera_id=CAMERA_ID, resolution=(CAMERA_RESOLUTION_WIDTH, CAMERA_RESOLUTION_HEIGHT))
    else:
        VIDEO_PATH = str(config["GENERAL"]["VIDEO_PATH"])
        camera_handler = CameraHandler(camera_id=VIDEO_PATH, resolution=(CAMERA_RESOLUTION_WIDTH, CAMERA_RESOLUTION_HEIGHT))

    model_handler = ModelHandler()
    buffer = Buffer(BUFFER_SIZE)

    last_trigger_time = 0
    while True:
        try:
            # Capture a frame from the camera
            frame = camera_handler.get_frame()
        except Exception as e:
            logger.error(f"Unable to get a frame from the camera: {e}")
            continue

        if frame is None:
            time.sleep(0.1)
            continue

        # Process the frame and get the confidence score and detection status
        confidence = process_frame(frame, model_handler)

        # Add confidence value to the buffer and check if there's enough confidence
        buffer.add(confidence)
        if buffer.aggregate() > CONFIDENCE_THRESHOLD:
            current_time = time.time()
            if current_time - last_trigger_time > COOLDOWN_TIME:
                # Trigger the custom hardware using an event-driven mechanism
                trigger_thread = threading.Thread(
                    target=trigger_hardware, args=(gpio_handler,))
                trigger_thread.start()
                logging.info(
                    f"Triggered at {current_time}, confidence: {confidence}")
                last_trigger_time = current_time

        # Sleep for a short duration to avoid excessive CPU usage
        time.sleep(0.1)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        logging.info("Interrupted, exiting...")
    except Exception as e:
        logging.error(f"An error occurred: {e}")


        
