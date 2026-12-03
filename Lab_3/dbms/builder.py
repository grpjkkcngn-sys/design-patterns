from .table import Table
from .column import Column

class TableBuilder:
    def __init__(self, name):
        self.name = name
        self.columns = []
        
    def add_column(self, name, data_type, **kwargs):
        self.columns.append(Column(name, data_type, **kwargs))
        return self
        
    def build(self, db=None):
        table = Table(self.name, self.columns)
        return table
