from collections import deque

class Buffer:
    def __init__(self, size):
        self.size = size
        self.buffer = deque(maxlen=self.size)

    def _add(self, value):
        self.buffer.append(value)

    def check_for_alert(monkey_sensor_signal):
        # todo
        # do all the required analysis. return true of system is confident and wants to raise alert else return false
        pass
    # add more helper functions for analysis

BUFFER_SIZE = 10
def main():
    CAMERA_ID = int(config["GENERAL"]["CAMERA_ID"])
    camera_handler = CameraHandler(camera_id=0, resolution=(600, 480))
    buffer = Buffer(BUFFER_SIZE)
    while True:
        frame = camera_handler.get_frame()
        # Process the frame and get the confidence score and detection status
        output = monkey_sensor.process_one_frame(frame)

        # Add confidence value to the buffer and check if there's enough confidence
        buffer.add(output)
        if buffer.check_for_alert():
            print("raise alert")
            # ask human for feedback in separate thread and wait for 5 seconds. if he wishes to give any feedback, he will provide the feedback within 5 seconds, 
            # else we should assume that no one is there to provide feedback for this alert.
        # Question: How can we gather feedback for false negatives ?? and how to tune the performance of the system based on human feedback ?
        # how can we gather meaningful and quality data for model training ?