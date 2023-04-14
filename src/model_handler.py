import cv2
import numpy as np
from PIL import Image
import time
from typing import Tuple, Union

from utils import logger




# model_handler.py
import abc

# Add a function to create the appropriate ModelHandler based on the ML_MODEL_TYPE value
def create_model_handler(model_type, model_path, monkey_index):
    if model_type == "tflite":
        return TFLiteModelHandler(model_path, monkey_index)
    elif model_type == "automl_tflite":
        return AutoMLTFLiteModelHandler(model_path, monkey_index)
    # elif model_type == "onnx":
    #     return ONNXModelHandler(model_path, monkey_index)
    else:
        raise ValueError(f"Unsupported model type: {model_type}")

class ModelHandler(abc.ABC):
    def __init__(self, model_path: str, monkey_index: int):
        self.model_path = model_path
        self.monkey_index = monkey_index
        self.start_time = None
        self.frame_count = 0

    @abc.abstractmethod
    def _preprocess(self, frame: np.ndarray) -> np.ndarray:
        pass

    @abc.abstractmethod
    def run_inference(self, frame: np.ndarray) -> Tuple[float, Union[int, None], Union[Tuple[float, float, float, float], None] ]:
        pass

    def log_fps(self):
        if self.start_time is None:
            self.start_time = time.time()
        self.frame_count += 1
        elapsed_time = time.time() - self.start_time
        if elapsed_time >= 1.0:  # Log FPS every second
            fps = self.frame_count / elapsed_time
            logger.info(f"FPS: {fps:.2f}")
            self.start_time = time.time()
            self.frame_count = 0

class TFLiteModelHandler(ModelHandler):
    def __init__(self, model_path, monkey_index):
        super().__init__(model_path, monkey_index)
        self.interpreter = None
        self.input_details = None
        self.output_details = None
        self.model_input_size = 640  # 640 x 640
        import tflite_runtime.interpreter as tflite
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
            
            img = cv2.resize(frame, ( self.model_input_size, self.model_input_size))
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
                    best_box = (x0, y0, x1, y1)
            return best_confidence, best_label, best_box

        except Exception as e:
            logger.exception(f"Failed to run inference on the frame: {e}")
            return 0.0, None, None


class AutoMLTFLiteModelHandler(ModelHandler):
    def __init__(self, model_path, monkey_index):
        super().__init__(model_path, monkey_index)
        self.interpreter = None
        self.input_details = None
        self.output_details = None
        self.model_input_size = 640  # 640 x 640
        import tflite_runtime.interpreter as tflite
        try:
            self.interpreter = tflite.Interpreter(model_path=self.model_path)
            self.interpreter.allocate_tensors()
            
            self.input_details = self.interpreter.get_input_details()
            self.output_details = self.interpreter.get_output_details()
            
            _, input_height, input_width, _ = self.input_details[0]['shape']
            self.input_size = (input_height, input_width)
            
        except Exception as e:
            logger.exception(f"Failed to initialize the model: {e}")


    def _preprocess(self, frame):
        try:
            frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            img = Image.fromarray(frame)
            img = img.resize(self.input_size, Image.ANTIALIAS)
            resized_img = np.array(img, dtype=np.uint8)
            resized_img = np.expand_dims(resized_img, axis=0)

            return resized_img
        except Exception as e:
            logger.exception(f"Failed to preprocess the frame: {e}")
            return None


    def set_input_tensor(self, image):
        """Set the input tensor."""
        tensor_index = self.interpreter.get_input_details()[0]['index']
        input_tensor = self.interpreter.tensor(tensor_index)()[0]
        input_tensor[:, :] = image

    def get_output_tensor(self, index):
        """Retur the output tensor at the given index."""
        output_details = self.interpreter.get_output_details()[index]
        tensor = np.squeeze(
            self.interpreter.get_tensor(output_details['index']))
        return tensor
    
    def run_inference(self, frame):
        try:
            input_data = self._preprocess(frame)
            if input_data is None:
                return 0.0, None
            self.set_input_tensor(input_data)
            self.interpreter.invoke()
            # Get the boxes, objectness, and class scores from the output data
            boxes = self.get_output_tensor(0)
            classes = self.get_output_tensor(1)
            scores = self.get_output_tensor(2)
            count = int(self.get_output_tensor(3))
            
            output_data = zip(boxes,classes,scores)
            # Process the model's output
            best_confidence = 0.0
            best_label = None

            for i, ( (x0, y0, x1, y1), cls_id, score) in enumerate(output_data):
                # Check if the label is 1 (monkey) and confidence is higher than the best seen so far
                if cls_id == self.monkey_index and score > best_confidence:
                    best_confidence = score
                    best_label = cls_id
                    best_box =  (x0, y0, x1, y1)
            return best_confidence, best_label, best_box

        except Exception as e:
            logger.exception(f"Failed to run inference on the frame: {e}")
            return 0.0, None, None
