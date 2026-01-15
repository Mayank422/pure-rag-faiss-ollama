class Memory:
    def __init__(self):
        self.history = []

    def add(self, q, a):
        self.history.append({"q": q, "a": a})

    def last(self):
        return self.history[-1] if self.history else None
