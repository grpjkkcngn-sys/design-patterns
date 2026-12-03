from __future__ import annotations

from typing import List

from .interfaces import IAcct, IObserver, ISubject


class Account(IAcct, ISubject):
    """Рахунок користувача: реалізує IAcct та ISubject (шаблон Observer)."""

    def __init__(self, balance: int = 0) -> None:
        self._balance: int = balance
        self._observers: List[IObserver] = []

    def getBalance(self) -> int:
        return self._balance

    def withdraw(self, amount: int) -> bool:
        if amount <= 0 or amount > self._balance:
            return False
        self._balance -= amount
        return True

    def deposit(self, amount: int) -> None:
        if amount <= 0:
            raise ValueError("Deposit amount must be positive")
        self._balance += amount
        self.notify(amount)

    def attach(self, observer: IObserver) -> None:
        if observer not in self._observers:
            self._observers.append(observer)

    def detach(self, observer: IObserver) -> None:
        if observer in self._observers:
            self._observers.remove(observer)

    def notify(self, amount: int) -> None:
        # Ітеруємо по копії, щоб відписка під час розсилки не зламала цикл
        for observer in list(self._observers):
            observer.update(self, amount)
