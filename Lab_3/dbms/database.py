from .factory import TableFactory

class Database:
    _instance = None
    
    def __new__(cls, name="default"):
        if cls._instance is None:
            cls._instance = super(Database, cls).__new__(cls)
            cls._instance.tables = {}
            cls._instance.name = name
        return cls._instance
        
    def check_foreign_keys(self, columns):
        for col in columns:
            if col.foreign_key:
                ref_table, ref_col = col.foreign_key
                if ref_table not in self.tables:
                    raise ValueError(f"Foreign key reference to non-existent table '{ref_table}'")
                if ref_col not in self.tables[ref_table].columns:
                    raise ValueError(f"Foreign key reference to non-existent column '{ref_col}' in '{ref_table}'")
                    
    def create_table_with_builder(self, table):
        self.check_foreign_keys(table.columns.values())
        self.tables[table.name] = table
        return table
        
    def create_table_with_factory(self, name, schema):
        table = TableFactory.create_table_from_schema(name, schema)
        self.check_foreign_keys(table.columns.values())
        self.tables[table.name] = table
        return table
