from collections import deque

class Buffer:
    def __init__(self, size):
        self.size = size
        self.buffer = deque(maxlen=self.size)

    def add(self, value):
        self.buffer.append(value)

    def aggregate(self):
        if len(self.buffer) < self.size:
            return None
        weights = [i + 1 for i in range(self.size)]
        weighted_sum = sum([value * weight for value, weight in zip(self.buffer, weights)])
        total_weight = sum(weights)
        return weighted_sum / total_weight