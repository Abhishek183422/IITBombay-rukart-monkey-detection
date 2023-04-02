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
        return sum(self.buffer) / len(self.buffer)
