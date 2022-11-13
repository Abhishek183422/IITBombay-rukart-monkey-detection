#import tflite_runtime.interpreter as tflite
import tensorflow as tf
import numpy as np
import cv2

class ObjectLocator:
    def __init__(self, cfg) -> None:
        self.model_path = cfg["model_path"]
        self.classes = cfg["class_names"]
        self.interpreter = tf.lite.Interpreter(model_path=self.model_path)
        self.interpreter.allocate_tensors()
        # print(f"Debug: input type: {self.interpreter.get_input_details()}")
        _, input_height, input_width, _ = self.interpreter.get_input_details()[
            0]['shape']
        self.input_size = (input_height, input_width)
        print(f"self.input_size is {self.input_size}")
        self.COLORS = np.random.randint(
            100, 255, size=(len(self.classes), 3), dtype=np.uint8)

    def preprocess_image(self, image_path):
        """Preprocess the input image to feed to the TFLite model"""
        # img = tf.io.read_file(image_path)
        # img = tf.io.decode_image(img, channels=3)
        img_rgb = cv2.cvtColor(image_path,cv2.COLOR_BGR2RGB)
        img_tensor = tf.convert_to_tensor(img_rgb, dtype=tf.float32)
        img = tf.image.convert_image_dtype(img_tensor, tf.uint8)
        
        original_image = img
        resized_img = tf.image.resize(img, self.input_size)
        resized_img = resized_img[tf.newaxis, :]
        return resized_img, original_image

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

    def detect_objects(self, image, threshold):
        """Returns a list of detection results, each a dictionary of object info."""
        # Feed the input image to the model
        self.set_input_tensor(image)
        self.interpreter.invoke()
        # Get all outputs from the model
        boxes = self.get_output_tensor(0)
        classes = self.get_output_tensor(1)
        scores = self.get_output_tensor(2)
        count = int(self.get_output_tensor(3))
        results = []
        for i in range(count):
            # print(f"Type of Score:{scores[i]}, boxes: {boxes[i]}, classes: {classes[i]}")
            if scores[i] >= threshold:
                result = {
                    'bounding_box': boxes[i],
                    'class_id': classes[i],
                    'score': scores[i]
                }
                results.append(result)
        return results

    def run_odt_and_draw_results(self, image_path, threshold=0.5, is_draw=True):
        """Run object detection on the input image and draw the detection results"""
        # Load the input image and preprocess it
        preprocessed_image, original_image = self.preprocess_image(image_path)
        # Run object detection on the input image
        results = self.detect_objects(preprocessed_image, threshold=threshold)
        # Plot the detection results on the input image
        original_image_np = original_image.numpy().astype(np.uint8)
        object_results = {}
        
        #initialize result object with empty list for each classes
        for i in range(len(self.classes)):
            object_results[self.classes[i]] = []
        
        for obj in results:
            # Convert the object bounding box from relative coordinates to absolute
            # coordinates based on the original image resolution
            ymin, xmin, ymax, xmax = obj['bounding_box']
            xmin = int(xmin * original_image_np.shape[1])
            xmax = int(xmax * original_image_np.shape[1])
            ymin = int(ymin * original_image_np.shape[0])
            ymax = int(ymax * original_image_np.shape[0])
            class_id = int(obj['class_id'])
            object_results[self.classes[class_id]].append([xmin,xmax,ymin,ymax])
            if is_draw:             
              # Draw the bounding box and label on the image
              color = [int(c) for c in self.COLORS[class_id]]
              cv2.rectangle(original_image_np, (xmin, ymin),(xmax, ymax), color, 5)
              # Make adjustments to make the label visible for all objects
              y = ymin - 15 if ymin - 15 > 15 else ymin + 15
              label = "{}: {:.0f}%".format(self.classes[class_id], obj['score'] * 100)
              cv2.putText(original_image_np, label, (xmin, y),cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)
        # Return the final image
        original_uint8 = original_image_np.astype(np.uint8)
        return object_results, original_uint8
