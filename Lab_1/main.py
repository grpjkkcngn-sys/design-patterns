from telecom.operator import Operator
from telecom.bill import Bill
from telecom.customer import Customer

class Main:
    def __init__(self):
        self.customers = []
        self.operators = []
        self.bills = []

    def run_simulation(self):
        print("--- Setting up Operators and Customers ---")
        
        mobitel = Operator(ID=0, talkingCharge=2.0, messageCost=1.0, networkCharge=0.05, discountRate=20)
        self.operators.append(mobitel)

        ana_bill = Bill(500.0)
        bogdan_bill = Bill(300.0)
        self.bills.extend([ana_bill, bogdan_bill])

        ana = Customer(ID=0, name="Ana", age=17, operators=mobitel, bills=ana_bill, limitingAmount=500.0)
        bogdan = Customer(ID=1, name="Bogdan", age=24, operators=mobitel, bills=bogdan_bill, limitingAmount=300.0)
        self.customers.extend([ana, bogdan])
        
        print("Setup complete. Initial limits: Ana=500, Bogdan=300")
        print("\n--- Sequence of Actions ---")
        
        print("1) Ana talks 30 min to Bogdan")
        ana.talk(30, bogdan)
        print(f"   Ana's debt: {ana.getBill().getCurrentDebt()}")

        print("2) Bogdan messages 10 times to Ana")
        bogdan.message(10, ana)
        print(f"   Bogdan's debt: {bogdan.getBill().getCurrentDebt()}")

        print("3) Ana connects 200 MB")
        ana.connection(200)
        print(f"   Ana's debt: {ana.getBill().getCurrentDebt()}")

        print("4) Ana pays 20.0")
        ana.getBill().pay(20.0)
        print(f"   Ana's debt: {ana.getBill().getCurrentDebt()}")

        print("5) Ana changes limit to 750.0")
        ana.getBill().changeTheLimit(750.0)
        print(f"   Ana's new limit: {ana.getBill().getLimitingAmount()}")
        
        print("\n--- Testing Early-Warning System (Bonus Task) ---")
        print("Ana connects heavily to trigger the >90% warning...")
        ana.connection(13000)
        print(f"   Ana's debt: {ana.getBill().getCurrentDebt()}")

if __name__ == "__main__":
    app = Main()
    app.run_simulation()
