import numpy as np

class Buffer:
    def __init__(self, size, alert_threshold, sensitivity):
        self.size = size
        self.alert_threshold = alert_threshold
        self.sensitivity = sensitivity
        self.buffer = []

    def add_detections(self, detections):
        if len(self.buffer) >= self.size:
            self.buffer.pop(0)
        
        # Calculate the average confidence score for detected monkeys
        avg_confidence = np.mean([detection['confidence'] for detection in detections if detection['class'] == 'monkey'])
        self.buffer.append(avg_confidence)

    def aggregate(self):
        if len(self.buffer) < self.size:
            return False

        moving_average = np.mean(self.buffer)
        std_dev = np.std(self.buffer)
        threshold = moving_average + self.sensitivity * std_dev

        return self.buffer[-1] > threshold

    def check_alert(self, detections):
        self.add_detections(detections)
        return self.aggregate()
