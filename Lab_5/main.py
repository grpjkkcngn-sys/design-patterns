from atm_system.account import Account
from atm_system.controller import ATMController
from atm_system.customer import FullWithdrawalCustomer, ReserveCustomer
from atm_system.database import AccountDatabase
from atm_system.form import ATMForm


def main() -> None:
    acc1 = Account(balance=100)
    acc2 = Account(balance=500)
    db = AccountDatabase({"ACC-001": acc1, "ACC-002": acc2})

    controller = ATMController(db)
    form = ATMForm(controller)

    full_customer = FullWithdrawalCustomer(
        name="Олена",
        customer_id="C1",
        account_number="ACC-001",
        atm=controller,
    )
    reserve_customer = ReserveCustomer(
        name="Андрій",
        customer_id="C2",
        account_number="ACC-002",
        atm=controller,
        reserve=300,
        min_deposit=100,
    )

    print("--- 1. FullWithdrawalCustomer (авторизований) ---")
    if form.login("ACC-001"):
        acc1.attach(full_customer)
        print(f"Статус ATM: {form.display} | Баланс: {form.show_balance()}")
        acc1.deposit(250)
        print(f"Після зарахування 250 -> баланс: {acc1.getBalance()} (знято всю суму)")
        acc1.detach(full_customer)
        form.logout()

    print("\n--- 2. Зарахування після виходу (підписка неактивна) ---")
    acc1.deposit(400)
    print(f"Після зарахування 400 без авторизації -> баланс: {acc1.getBalance()}")

    print("\n--- 3. ReserveCustomer (резерв 300, мін. поповнення 100) ---")
    if form.login("ACC-002"):
        acc2.attach(reserve_customer)
        print(f"Початковий баланс: {form.show_balance()}")

        acc2.deposit(50)
        print(f"Після зарахування 50 (< 100) -> баланс: {acc2.getBalance()} (без зняття)")

        acc2.deposit(200)
        print(f"Після зарахування 200 -> баланс: {acc2.getBalance()} (залишено резерв 300)")
        print(f"Історія автоматичних знять: {reserve_customer.withdrawal_log}")

        acc2.detach(reserve_customer)
        form.logout()


if __name__ == "__main__":
    main()
