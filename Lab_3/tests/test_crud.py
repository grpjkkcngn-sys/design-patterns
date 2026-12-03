import unittest
from dbms.builder import TableBuilder
from dbms.data_types import IntegerType, StringType
from dbms.query import SimpleQuery

class TestCRUD(unittest.TestCase):
    def setUp(self):
        self.table = (TableBuilder("users")
            .add_column("id", IntegerType(), primary_key=True)
            .add_column("name", StringType())
            .build())

    def test_insert_and_select(self):
        self.table.insert({"id": 1, "name": "Vitaliy"})
        results = SimpleQuery(self.table).where("id", "=", 1).execute()
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]["name"], "Vitaliy")
        
    def test_update(self):
        self.table.insert({"id": 1, "name": "Old"})
        self.table.update(lambda r: r["id"] == 1, {"name": "New"})
        results = SimpleQuery(self.table).where("id", "=", 1).execute()
        self.assertEqual(results[0]["name"], "New")
