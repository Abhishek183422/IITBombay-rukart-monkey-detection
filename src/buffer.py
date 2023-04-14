from collections import deque
from utils import logger

#TODO: add frames and predictions boxes as well. so that best frame could be saved with annotations
class Buffer:
    def __init__(self, size):
        self.size = size
        self.buffer = deque(maxlen=self.size)

    def add(self, value):
        self.buffer.append(value)


    def aggregate(self):
        if len(self.buffer) < self.size:
            return -1
        weights = [i + 1 for i in range(self.size)]
        weighted_sum = sum([value * weight for value, weight in zip(self.buffer, weights)])
        total_weight = sum(weights)
        # print(f"buffer: {self.buffer}")
        return weighted_sum / total_weight