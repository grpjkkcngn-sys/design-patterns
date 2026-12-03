from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Optional


class IAcct(ABC):
    @abstractmethod
    def getBalance(self) -> int:
        pass

    @abstractmethod
    def withdraw(self, amount: int) -> bool:
        pass

    @abstractmethod
    def deposit(self, amount: int) -> None:
        pass


class IObserver(ABC):
    @abstractmethod
    def update(self, account: IAcct, amount: int) -> None:
        pass


class ISubject(ABC):
    @abstractmethod
    def attach(self, observer: IObserver) -> None:
        pass

    @abstractmethod
    def detach(self, observer: IObserver) -> None:
        pass

    @abstractmethod
    def notify(self, amount: int) -> None:
        pass


class IDB(ABC):
    @abstractmethod
    def login(self, accountID: str) -> Optional[IAcct]:
        pass

    @abstractmethod
    def logout(self, a: IAcct) -> None:
        pass
