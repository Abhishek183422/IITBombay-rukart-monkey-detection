import cv2
import tflite_runtime.interpreter as tflite
import logging
import sys
import numpy as np

logger = logging.getLogger(__name__)

import configparser
config = configparser.ConfigParser()
config.read("../config.ini")
MODEL_PATH = config["GENERAL"]["MODEL_PATH"]

class ModelHandler:
    def __init__(self, model_path=MODEL_PATH):
        try:
            self.interpreter = tflite.Interpreter(model_path=model_path)
            if self.interpreter is None:
                raise ValueError(f"Cannot load model from {model_path}")
        except Exception as e:
            logger.error(f"Error loading model: {e}")
            sys.exit(1)
        self.interpreter.allocate_tensors()

        self.input_details = self.interpreter.get_input_details()
        self.output_details = self.interpreter.get_output_details()

    def preprocess(self, frame):
        input_shape = self.input_details[0]['shape']
        preprocessed_frame = cv2.resize(frame, (input_shape[2], input_shape[1]))
        preprocessed_frame = preprocessed_frame.astype("float32")
        preprocessed_frame = (preprocessed_frame / 255.0) - 0.5  # Assuming the model expects input in the range [-0.5, 0.5]
        preprocessed_frame = preprocessed_frame[np.newaxis, :, :, :]
        return preprocessed_frame

    def postprocess(self, output_data):
        confidence = np.max(output_data[0])
        label = np.argmax(output_data[0])
        return confidence, label


    def run_inference(self, frame):
        preprocessed_frame = self.preprocess(frame)
        self.interpreter.set_tensor(self.input_details[0]['index'], preprocessed_frame)
        self.interpreter.invoke()
        output_data = self.interpreter.get_tensor(self.output_details[0]['index'])
        return self.postprocess(output_data)
