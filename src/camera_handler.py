import cv2
import logging
import threading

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

    def _initialize_camera(self):
        try:
            self.cap = cv2.VideoCapture(self.camera_id)
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.resolution[0])
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.resolution[1])
            if not self.cap.isOpened():
                raise ValueError(f"Cannot open camera {self.camera_id}")
        except Exception as e:
            logging.error(f"Failed to initialize the camera: {e}")

    def _capture_loop(self):
        try:
            while self.running:
                if not self.cap:
                    logging.error("Camera not initialized, reinitializing...")
                    self._initialize_camera()

                ret, frame = self.cap.read()

                if not ret:
                    logging.error("Failed to capture frame, reinitializing camera...")
                    self._initialize_camera()
                else:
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
