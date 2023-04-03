import cv2
import time
import threading
from utils import logger, load_config

config = load_config()

IS_PRODUCTION = config["GENERAL"].getboolean("IS_PRODUCTION")


class CameraHandler:
    def __init__(self, camera_id=0, resolution=(640, 480)):
        self.camera_id = camera_id
        self.resolution = resolution
        self.cap = None
        self.frame = None
        self.lock = threading.Lock()
        self.running = False

        self._initialize_camera()
        self.start_capture()
    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        self.release()


    def _initialize_camera(self):
        try:
            self.cap = cv2.VideoCapture(self.camera_id)
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.resolution[0])
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.resolution[1])
            if not self.cap.isOpened():
                raise ValueError(f"Cannot open camera {self.camera_id}")
        except Exception as e:
            logger.exception(f"Failed to initialize the camera: {e}")

    def _capture_loop(self):
        try:
            while self.running:
                if not self.cap:
                    logger.error("Camera not initialized, reinitializing...")
                    self._initialize_camera()

                ret, frame = self.cap.read()
                if not ret:
                    logger.error("Failed to capture frame, waiting for 1 seconds and then reinitializing camera...")
                    time.sleep(1)
                    self._initialize_camera()
                else:
                    if not IS_PRODUCTION:
                        FPS = 30
                        sleep_time = 1/FPS 
                        time.sleep(sleep_time) #30 FPS
                    with self.lock:
                        self.frame = frame
        finally:
            if self.cap:
                self.cap.release()
                self.cap = None


    def start_capture(self):
        self.running = True
        self.capture_thread = threading.Thread(target=self._capture_loop)
        self.capture_thread.start()

    def get_frame(self):
        with self.lock:
            return self.frame.copy() if self.frame is not None else None

    def stop_capture(self):
        self.running = False
        if self.capture_thread:
            self.capture_thread.join()

    def release(self):
        self.stop_capture()
        if self.cap:
            self.cap.release()
            self.cap = None
