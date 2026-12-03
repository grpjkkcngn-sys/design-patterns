# ATM System — Observer & Template Method (Лабораторна робота № 5)

Реалізація системи банкомата з використанням поведінкових шаблонів проєктування **Observer** та **Template Method**.

## Структура проєкту
- `atm_system/interfaces.py` — інтерфейси `IAcct`, `ISubject`, `IObserver`, `IDB`.
- `atm_system/account.py` — клас `Account(IAcct, ISubject)`: підтримує `deposit`, `withdraw`, `getBalance` та безпечну розсилку сповіщень (`attach`, `detach`, `notify`).
- `atm_system/database.py` — клас `AccountDatabase(IDB)` для зберігання та пошуку рахунків.
- `atm_system/controller.py` — клас `ATMController`, який працює лише з `IDB` та `IAcct`.
- `atm_system/form.py` — клас `ATMForm` для взаємодії з `ATMController`.
- `atm_system/customer.py` — абстрактний клас `Customer(IObserver)` із шаблонним методом `@final update()` та підкласами `FullWithdrawalCustomer` і `ReserveCustomer`.
- `main.py` — демонстрація роботи обох шаблонів без циклічних імпортів.
- `tests/test_atm_system.py` — модульні тести (`unittest`).

## Відповіді на контрольні питання
- **Observer — ISP**: додавання методів підписки до `IAcct` порушує принцип розділення інтерфейсів (ISP), оскільки `ATMController` використовує лише `getBalance` і `withdraw` та не повинен залежати від механізму підписки.
- **Observer — DIP**: `Account` не повинен залежати від конкретного `Customer`, бо це створює жорстку зв'язність і порушує принцип інверсії залежностей (DIP); залежність від `IObserver` дозволяє підключати будь-яких спостерігачів без зміни `Account`.
- **Модель оновлення**: використано гібридну модель (push + pull) — у `update(account, amount)` передається сума зарахування `amount` (push) для перевірки `_should_withdraw(amount)` та посилання на `account: IAcct` (pull) для отримання актуального балансу через `account.getBalance()`.
- **Template Method vs Strategy**: наслідування використано тому, що скелет алгоритму реакції (`update`) фіксований і відрізняється лише крок обчислення суми та опційні hook-методи; шаблон Strategy підійшов би краще, якби політику зняття потрібно було динамічно змінювати під час виконання для того самого об'єкта клієнта або повторно використовувати в різних ієрархіях класів.

## Запуск
```bash
python3 -m unittest discover -s tests
python3 main.py
```
