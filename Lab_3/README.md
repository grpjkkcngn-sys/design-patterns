# Mini DBMS (v2 - Оновлена версія)

Міні-СУБД реалізована на Python відповідно до вимог лабораторної роботи.

## Патерни
- **Singleton**: `Database` (гарантує єдиний екземпляр бази для застосунку). Реалізовано перевірку зовнішніх ключів (FK) під час додавання таблиць.
- **Builder**: `TableBuilder` (покрокове створення таблиць за допомогою `.add_column()`).
- **Factory Method**: `TableFactory` (створення таблиць з декларативної JSON/словник схеми).

## Архітектура
- **DataType**: Реалізовано метод `validate(value)`, який повертає True/False.
- **Table**: Підтримує CRUD операції (insert, get_all, update, delete) і генерацію `id`.
- **SimpleQuery**: Ланцюжок методів `select()`, `where(col, op, val)`, `order_by()`, `execute()`.

## Розширені можливості
Реалізовані агрегатні функції (`COUNT`, `SUM`) у класі `SimpleQuery`.
