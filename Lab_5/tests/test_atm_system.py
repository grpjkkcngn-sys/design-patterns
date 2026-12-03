import unittest
from typing import List

from atm_system.account import Account
from atm_system.controller import ATMController
from atm_system.customer import Customer, FullWithdrawalCustomer, ReserveCustomer
from atm_system.database import AccountDatabase
from atm_system.form import ATMForm
from atm_system.interfaces import IAcct, IObserver


class CountingObserver(IObserver):
    def __init__(self) -> None:
        self.events: List[int] = []

    def update(self, account: IAcct, amount: int) -> None:
        self.events.append(amount)


class DetachingObserver(IObserver):
    def __init__(self, subject: Account) -> None:
        self.subject = subject
        self.called = 0

    def update(self, account: IAcct, amount: int) -> None:
        self.called += 1
        self.subject.detach(self)


class TestATMObserverAndTemplateMethod(unittest.TestCase):
    def setUp(self) -> None:
        self.acc1 = Account(balance=100)
        self.acc2 = Account(balance=200)
        self.db = AccountDatabase({"A1": self.acc1, "A2": self.acc2})
        self.controller = ATMController(self.db)
        self.form = ATMForm(self.controller)

    def test_full_withdrawal_customer_when_authorized(self) -> None:
        customer = FullWithdrawalCustomer("Olena", "C1", "A1", self.controller)
        self.assertTrue(self.form.login("A1"))
        self.acc1.attach(customer)

        self.acc1.deposit(300)
        self.assertEqual(self.acc1.getBalance(), 0)

        self.acc1.detach(customer)
        self.form.logout()

        # Після відписки кошти не знімаються
        self.acc1.deposit(150)
        self.assertEqual(self.acc1.getBalance(), 150)

    def test_reserve_customer_hooks_and_policy(self) -> None:
        customer = ReserveCustomer("Andriy", "C2", "A2", self.controller, reserve=250, min_deposit=100)
        self.assertTrue(self.form.login("A2"))
        self.acc2.attach(customer)

        # Менше за min_deposit -> _should_withdraw повертає False
        self.acc2.deposit(50)
        self.assertEqual(self.acc2.getBalance(), 250)
        self.assertEqual(customer.withdrawal_log, [])

        # Поповнення >= 100 -> знімає все понад резерв 250
        self.acc2.deposit(300)
        self.assertEqual(self.acc2.getBalance(), 250)
        self.assertEqual(customer.withdrawal_log, [300])

    def test_duplicate_attach_and_unknown_detach(self) -> None:
        observer = CountingObserver()
        self.acc1.attach(observer)
        self.acc1.attach(observer)

        self.acc1.deposit(50)
        self.assertEqual(observer.events, [50])

        # Відписка невідомого спостерігача не кидає виняток
        self.acc1.detach(CountingObserver())
        self.acc1.detach(observer)
        self.acc1.deposit(50)
        self.assertEqual(observer.events, [50])

    def test_detach_during_notify_does_not_break_broadcast(self) -> None:
        first = DetachingObserver(self.acc1)
        second = CountingObserver()
        self.acc1.attach(first)
        self.acc1.attach(second)

        self.acc1.deposit(75)
        self.assertEqual(first.called, 1)
        self.assertEqual(second.events, [75])

        # Перший уже відписався, другий продовжує отримувати сповіщення
        self.acc1.deposit(25)
        self.assertEqual(first.called, 1)
        self.assertEqual(second.events, [75, 25])

    def test_withdraw_does_not_trigger_notification(self) -> None:
        observer = CountingObserver()
        self.acc1.attach(observer)

        self.assertTrue(self.acc1.withdraw(40))
        self.assertEqual(self.acc1.getBalance(), 60)
        self.assertEqual(observer.events, [])

    def test_customer_is_abstract_and_form_balance_works(self) -> None:
        with self.assertRaises(TypeError):
            Customer("Abstract", "C0", "A1", self.controller)  # type: ignore[abstract]

        self.assertTrue(self.form.login("A1"))
        self.assertEqual(self.form.show_balance(), 100)
        self.assertEqual(self.form.display, "Balance: 100")


if __name__ == "__main__":
    unittest.main()
