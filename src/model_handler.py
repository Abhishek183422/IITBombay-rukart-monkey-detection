import cv2
import numpy as np
import tflite_runtime.interpreter as tflite
from utils import load_config, logger
config = load_config()

MODEL_PATH = config["GENERAL"]["MODEL_PATH"]
MONKEY_INDEX = config["GENERAL"].getint("MONKEY_INDEX")

class ModelHandler:
    def __init__(self, model_path=MODEL_PATH, monkey_index = 1):
        self.model_path = model_path
        self.monkey_index = monkey_index
        self.interpreter = None
        self.input_details = None
        self.output_details = None

        try:
            self.interpreter = tflite.Interpreter(model_path=self.model_path)
            self.interpreter.allocate_tensors()
            self.input_details = self.interpreter.get_input_details()
            self.output_details = self.interpreter.get_output_details()
        except Exception as e:
            logger.exception(f"Failed to initialize the model: {e}")

    def _preprocess(self, frame):
        try:
            # frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            NEW_SIZE = 640
            img = cv2.resize(frame, (NEW_SIZE,NEW_SIZE))
            img = img / 255.
            img = np.expand_dims(img, axis=0).astype(np.float32)
            img = np.transpose(img, [0, 3, 1, 2]) # Transpose the input tensor to (1, 3, 640, 640) 
            return img
        except Exception as e:
            logger.exception(f"Failed to preprocess the frame: {e}")
            return None
    
    def run_inference(self, frame):
        try:
            input_data = self._preprocess(frame)
            if input_data is None:
                return 0.0, None
            self.interpreter.set_tensor(self.input_details[0]['index'], input_data)
            self.interpreter.invoke()
            # Get the boxes, objectness, and class scores from the output data
            output_data = self.interpreter.get_tensor(self.output_details[0]['index'])
            # Process the model's output
            best_confidence = 0.0
            best_label = None

            for i, (batch_id, x0, y0, x1, y1, cls_id, score) in enumerate(output_data):
                # Check if the label is 1 (monkey) and confidence is higher than the best seen so far
                if cls_id == self.monkey_index and score > best_confidence:
                    best_confidence = score
                    best_label = cls_id
            return best_confidence, best_label

        except Exception as e:
            logger.exception(f"Failed to run inference on the frame: {e}")
            return 0.0, None