from __future__ import annotations

from typing import Optional

from .interfaces import IAcct, IDB


class ATMController:
    """Контролер банкомата: працює лише з IDB та IAcct (без залежності від підписки)."""

    def __init__(self, database: IDB) -> None:
        self.database: IDB = database
        self.myAccount: Optional[IAcct] = None

    def handleLogin(self, accountID: str) -> bool:
        account = self.database.login(accountID)
        if account is None:
            return False
        self.myAccount = account
        return True

    def handleLogout(self) -> None:
        if self.myAccount is not None:
            self.database.logout(self.myAccount)
            self.myAccount = None

    def handleBalanceRequest(self) -> int:
        if self.myAccount is None:
            raise RuntimeError("No active account session")
        return self.myAccount.getBalance()

    def handleWithdrawal(self, amount: int) -> bool:
        if self.myAccount is None:
            return False
        return self.myAccount.withdraw(amount)
