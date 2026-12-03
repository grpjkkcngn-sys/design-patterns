from dbms.database import Database
from dbms.builder import TableBuilder
from dbms.data_types import IntegerType, StringType
from dbms.query import SimpleQuery

def main():
    db = Database("mydb")
    
    print("--- Патерн Builder ---")
    users = (TableBuilder("users")
             .add_column("id", IntegerType(), primary_key=True, nullable=False)
             .add_column("name", StringType(50), nullable=False)
             .build(db=db))
    db.create_table_with_builder(users)
    
    # Insert data
    users.insert({"id": 1, "name": "Vitaliy"})
    users.insert({"id": 2, "name": "Ivan"})
    print("Користувачі додані успішно.")
    
    print("\n--- Патерн Factory Method ---")
    orders_schema = {
        "columns": [
            {"name": "id", "type": "int", "nullable": False, "primary_key": True},
            {"name": "user_id", "type": "int", "nullable": False, "foreign_key": ("users", "id")},
            {"name": "product", "type": "string", "nullable": False, "max_length": 100},
            {"name": "price", "type": "int", "nullable": False}
        ]
    }
    orders = db.create_table_with_factory("orders", orders_schema)
    
    # Insert data
    orders.insert({"id": 101, "user_id": 1, "product": "Laptop", "price": 1000})
    orders.insert({"id": 102, "user_id": 1, "product": "Mouse", "price": 50})
    orders.insert({"id": 103, "user_id": 2, "product": "Keyboard", "price": 100})
    print("Замовлення додані успішно.")
    
    print("\n--- Демонстрація SimpleQuery ---")
    # Вибірка з фільтром та сортуванням
    q = SimpleQuery(orders).where("price", ">", 60).order_by("price", ascending=False)
    results = q.execute()
    print("Замовлення дорожчі за 60 (відсортовані за спаданням ціни):")
    for r in results:
        print(f" - {r}")
        
    print("\n--- Агрегатні функції ---")
    q_all = SimpleQuery(orders)
    print(f"Загальна кількість замовлень (COUNT): {q_all.count()}")
    print(f"Загальна сума всіх замовлень (SUM): {q_all.sum('price')}")

if __name__ == "__main__":
    main()
