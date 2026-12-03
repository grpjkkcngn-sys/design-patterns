class DataType:
    def validate(self, value):
        return True

class IntegerType(DataType):
    def validate(self, value):
        if value is None: return True
        return isinstance(value, int)

class StringType(DataType):
    def __init__(self, max_length=255):
        self.max_length = max_length
        
    def validate(self, value):
        if value is None: return True
        if not isinstance(value, str): return False
        return len(value) <= self.max_length

class BooleanType(DataType):
    def validate(self, value):
        if value is None: return True
        return isinstance(value, bool)

class DateType(DataType):
    def validate(self, value):
        return True # спрощено для прикладу
