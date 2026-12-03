from __future__ import annotations

from abc import ABC, abstractmethod
from typing import List, final

from .controller import ATMController
from .interfaces import IAcct, IObserver


class Customer(IObserver, ABC):
    """Абстрактний клієнт: Observer + Template Method для автоматичного зняття коштів."""

    def __init__(
        self,
        name: str,
        customer_id: str,
        account_number: str,
        atm: ATMController,
    ) -> None:
        self.name: str = name
        self.id: str = customer_id
        self.account_number: str = account_number
        self._atm: ATMController = atm

    @final
    def update(self, account: IAcct, amount: int) -> None:
        """Шаблонний метод із фіксованим порядком кроків."""
        if not self._should_withdraw(amount):
            return
        to_withdraw = self._calc_withdraw_amount(account.getBalance())
        if to_withdraw <= 0:
            return
        balance_before = account.getBalance()
        self.withdraw(to_withdraw)
        withdrawn = balance_before - account.getBalance()
        self._after_withdraw(withdrawn)

    def withdraw(self, amount: int) -> None:
        """Незмінний крок зняття через ATMController."""
        self._atm.handleWithdrawal(amount)

    def _should_withdraw(self, amount: int) -> bool:
        """Hook-метод: чи потрібно реагувати на зарахування."""
        return True

    @abstractmethod
    def _calc_withdraw_amount(self, balance: int) -> int:
        """Абстрактний крок обчислення суми до зняття."""
        pass

    def _after_withdraw(self, withdrawn: int) -> None:
        """Hook-метод після зняття коштів."""
        pass


class FullWithdrawalCustomer(Customer):
    """Клієнт, який автоматично знімає весь доступний баланс."""

    def _calc_withdraw_amount(self, balance: int) -> int:
        return balance


class ReserveCustomer(Customer):
    """Клієнт, який залишає фіксований резерв на рахунку та фіксує історію знять."""

    def __init__(
        self,
        name: str,
        customer_id: str,
        account_number: str,
        atm: ATMController,
        reserve: int,
        min_deposit: int = 1,
    ) -> None:
        super().__init__(name, customer_id, account_number, atm)
        self.reserve: int = reserve
        self.min_deposit: int = min_deposit
        self.withdrawal_log: List[int] = []

    def _should_withdraw(self, amount: int) -> bool:
        return amount >= self.min_deposit

    def _calc_withdraw_amount(self, balance: int) -> int:
        return max(0, balance - self.reserve)

    def _after_withdraw(self, withdrawn: int) -> None:
        if withdrawn > 0:
            self.withdrawal_log.append(withdrawn)
