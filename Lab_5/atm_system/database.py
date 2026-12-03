from __future__ import annotations

from typing import Dict, Optional

from .account import Account
from .interfaces import IAcct, IDB


class AccountDatabase(IDB):
    """Сховище рахунків банку, що реалізує інтерфейс IDB."""

    def __init__(self, accounts: Optional[Dict[str, Account]] = None) -> None:
        self.allAccounts: Dict[str, Account] = accounts if accounts is not None else {}

    def login(self, accountID: str) -> Optional[IAcct]:
        return self.allAccounts.get(accountID)

    def logout(self, a: IAcct) -> None:
        pass
