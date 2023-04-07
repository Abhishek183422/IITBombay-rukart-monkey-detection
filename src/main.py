import threading
import time
from datetime import datetime
import os
from pathlib import Path
import cv2
from utils import load_config, logger, get_start_message, format_dict, draw_bbox
# Constants
config = load_config()
logger.info(get_start_message(format_dict(config)))

from buffer import Buffer
from camera_handler import CameraHandler
from gpio_handler import GPIOHandler
from model_handler import create_model_handler
from monitor_health import monitor_system_health




try:
    IS_PRODUCTION = config.getboolean("GENERAL", "IS_PRODUCTION")
    print(f"Type of production flag: {type(IS_PRODUCTION)} and value: {IS_PRODUCTION}")
except ValueError:
    logger.error("Unable to read IS_PRODUCTION from the configuration file")
    exit(1)

# Constants
try:
    CONFIDENCE_THRESHOLD = float(config["GENERAL"]["CONFIDENCE_THRESHOLD"])
    COOLDOWN_TIME = int(config["GENERAL"]["COOLDOWN_TIME"])
    BUFFER_SIZE = int(config["GENERAL"]["BUFFER_SIZE"])
    CAMERA_RESOLUTION_WIDTH = int(config["GENERAL"]["CAMERA_RESOLUTION_WIDTH"])
    CAMERA_RESOLUTION_HEIGHT = int(config["GENERAL"]["CAMERA_RESOLUTION_HEIGHT"])
    GPIO_PIN = int(config["GENERAL"]["GPIO_PIN"])
    MONKEY_INDEX = config["GENERAL"].getint("MONKEY_INDEX")
    MODEL_PATH = config["GENERAL"]["MODEL_PATH"]
    ML_MODEL_TYPE = config["GENERAL"]["ML_MODEL_TYPE"]
    SAVE_ALERT = config.getboolean("GENERAL", "SAVE_ALERT")
    SAVE_DETECTED_FRAME = config.getboolean("GENERAL", "SAVE_DETECTED_FRAME")
    
    if IS_PRODUCTION:
        CAMERA_ID = int(config["GENERAL"]["CAMERA_ID"])
        CAMERA_SOURCE = CAMERA_ID
        logger.info(f"Camera source : {CAMERA_SOURCE}")
    else:
        VIDEO_PATH = str(config["GENERAL"]["VIDEO_PATH"])
        CAMERA_SOURCE = VIDEO_PATH

except ValueError:
    logger.error(
        "Failed to load required constants from the configuration file")
    exit(1)
except:
    logger.exception("unable to load values from config")


def trigger_hardware(gpio_handler):
    gpio_handler.trigger()
    time.sleep(COOLDOWN_TIME)
    gpio_handler.reset()

def save_alert(frame):
    fname = f'alert_{Path(str(CAMERA_SOURCE)).name}_{datetime.now().strftime("%d_%m_%y_%H_%M_%S")}.jpg'
    fpath = Path(f"data/alert/{fname}")
    if not fpath.parent.exists():
        fpath.mkdir(exist_ok=True, parents=True)
        print(fpath.resolve())
    cv2.imwrite(str(fpath),frame)

def process_frame(frame, model_handler):
    if frame is None:
        logger.warning("Unable to read frame from the camera")
        return 0.0
    confidence, label, box = model_handler.run_inference(frame)
    model_handler.log_fps()
    if SAVE_DETECTED_FRAME and label == MONKEY_INDEX:
        draw_bbox(frame, box, "Monkey", confidence)
        fname = f'{Path(str(CAMERA_SOURCE)).name}_{datetime.now().strftime("%d_%m_%y_%H_%M_%S")}_conf_{confidence}_lbl_{label}.jpg'
        fpath = Path(f"data/images/{fname}")
        if not fpath.parent.exists():
            fpath.mkdir(exist_ok=True, parents=True)
            print(fpath.resolve())
        cv2.imwrite(str(fpath),frame)
    print(f"process frame: C:{confidence} LBL{label} and monkey index: {MONKEY_INDEX}")
    return confidence if label == MONKEY_INDEX else 0.0



def restart_system():
    os.system("sudo reboot")

def main():
    # Initialize handlers
    gpio_handler = GPIOHandler(pin=GPIO_PIN)
    model_handler = create_model_handler(ML_MODEL_TYPE, MODEL_PATH, MONKEY_INDEX) #ModelHandler()
    buffer = Buffer(BUFFER_SIZE)

    last_trigger_time = 0
    with CameraHandler(camera_id=CAMERA_SOURCE, resolution=(CAMERA_RESOLUTION_WIDTH, CAMERA_RESOLUTION_HEIGHT)) as camera_handler:
        should_restart = False
        while True:
            system_health_status = monitor_system_health()
            if system_health_status == "warning":
                logger.warning("System under stress , slowing down the processing loop...")
                time.sleep(1)  # Introduce a delay to slow down the processing
            elif system_health_status == "critical":
                logger.critical("Critical system condition, attempting to restart the application...")
                should_restart = True
                break
            
            try:
                # Capture a frame from the camera
                frame = camera_handler.get_frame()
            except Exception as e:
                logger.exception(f"Unable to get a frame from the camera: {e}")
                continue

            if frame is None:
                time.sleep(0.1)
                continue

            # Process the frame and get the confidence score and detection status
            confidence = process_frame(frame, model_handler)

            # Add confidence value to the buffer and check if there's enough confidence
            buffer.add(confidence)
            print(f"buffer agreegate: {buffer.aggregate()} and self.buffer: {buffer.buffer} conf: {confidence}")
            if buffer.aggregate() > CONFIDENCE_THRESHOLD:
                current_time = time.time()
                if current_time - last_trigger_time > COOLDOWN_TIME:
                    # Trigger the custom hardware using an event-driven mechanism
                    trigger_thread = threading.Thread(target=trigger_hardware, args=(gpio_handler,))
                    trigger_thread.start()
                    logger.info(f"Triggered at {current_time}, confidence: {confidence}")
                    # save alert
                    if SAVE_ALERT:
                        trigger_save_alert = threading.Thread(target=save_alert, args=(frame,))
                        trigger_save_alert.start()
                       
                    #update last trigger time
                    last_trigger_time = current_time

            # Sleep for a short duration to avoid excessive CPU usage
            time.sleep(0.1)

        # Outside the main loop
        if should_restart:
            # Perform any necessary cleanup operations here
            restart_system()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        logger.info("Interrupted, exiting...")
    except Exception as e:
        logger.exception(f"An error occurred while calling main function: {e}")

#TODOs:
"""
1. add more robustness in agreegate logic using standard deviation, sensiticity and specifity as input, clipping, smoothening etc
2. save frame whenever there is an alert if appropriate flag is set
3. save frame every 1 seconds only durng develoment to collect training data from  onsite
4. Use human feedback to auto-tune the hyper parameters (sensitivity, specificity)
5. A health and alert dashboard
7. A green and red led signal for system/software health
8. remote model upgrade
9. send whatsapp alert with image snapshot or atleast save it (last 30 days)
"""


        
