from __future__ import annotations

from typing import List

from .controller import ATMController


class ATMForm:
    """Простий інтерфейс взаємодії користувача з банкоматом."""

    def __init__(self, controller: ATMController) -> None:
        self.controller: ATMController = controller
        self._display: str = ""
        self._keypad: List[str] = ["0", "1", "2", "3", "4", "5", "6", "7", "8", "9", "OK", "CANCEL"]

    def login(self, account_id: str) -> bool:
        ok = self.controller.handleLogin(account_id)
        self._display = f"Logged in: {account_id}" if ok else f"Login failed: {account_id}"
        return ok

    def show_balance(self) -> int:
        balance = self.controller.handleBalanceRequest()
        self._display = f"Balance: {balance}"
        return balance

    def logout(self) -> None:
        self.controller.handleLogout()
        self._display = "Logged out"

    @property
    def display(self) -> str:
        return self._display
