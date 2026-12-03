import unittest
from dbms.builder import TableBuilder
from dbms.database import Database
from dbms.data_types import IntegerType

class TestKeys(unittest.TestCase):
    def setUp(self):
        self.db = Database()
        self.db.tables = {} # reset singleton state

    def test_duplicate_pk(self):
        table = TableBuilder("test").add_column("id", IntegerType(), primary_key=True).build()
        table.insert({"id": 1})
        with self.assertRaises(ValueError):
            table.insert({"id": 1})

    def test_invalid_fk(self):
        table = TableBuilder("orders").add_column("user_id", IntegerType(), foreign_key=("users", "id")).build()
        with self.assertRaises(ValueError):
            self.db.create_table_with_builder(table)
