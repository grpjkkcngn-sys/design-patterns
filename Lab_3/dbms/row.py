class Row:
    def __init__(self, data):
        self.id = None
        self.data = data
        
    def __getitem__(self, item):
        return self.data.get(item)
        
    def keys(self):
        return self.data.keys()
        
    def __repr__(self):
        return str(self.data)
