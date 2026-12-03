from .row import Row

class Table:
    def __init__(self, name, columns):
        self.name = name
        self.columns = {column.name: column for column in columns}
        self.rows = []
        self.next_id = 1
        self._pk_column = next((c.name for c in columns if c.primary_key), None)
        
    def __iter__(self):
        return iter(self.rows)

    def insert(self, row_data):
        # Валідація PK
        if self._pk_column and self._pk_column in row_data:
            pk_val = row_data[self._pk_column]
            if any(r[self._pk_column] == pk_val for r in self.rows):
                raise ValueError(f"Duplicate primary key {pk_val}")

        # Валідація даних
        for column_name, column in self.columns.items():
            value = row_data.get(column_name)
            if not column.validate(value):
                raise ValueError(f"Invalid value for column {column_name}: {value}")

        row = Row(row_data)
        row.id = self.next_id
        self.next_id += 1
        self.rows.append(row)
        return row

    def get_all(self):
        return self.rows
        
    def update(self, condition_func, new_data):
        for row in self.rows:
            if condition_func(row):
                for k, v in new_data.items():
                    if k in self.columns:
                        if not self.columns[k].validate(v):
                            raise ValueError(f"Invalid value {v} for {k}")
                        row.data[k] = v

    def delete(self, condition_func):
        self.rows = [r for r in self.rows if not condition_func(r)]
