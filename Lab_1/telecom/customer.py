class Customer:
    def __init__(self, ID, name, age, operators, bills, limitingAmount):
        self.ID = ID
        self.name = name
        self.age = age
        self.operators = operators
        self.bills = bills
        
        if self.bills is None and limitingAmount is not None:
            from telecom.bill import Bill
            self.bills = Bill(limitingAmount)

    def talk(self, minute, other):
        cost = self.operators.calculateTalkingCost(minute, self)
        if self.bills.check(cost):
            self.bills.add(cost)
        else:
            print(f"[{self.name}] Action blocked: Talking exceeds bill limit.")

    def message(self, quantity, other):
        cost = self.operators.calculateMessageCost(quantity, self, other)
        if self.bills.check(cost):
            self.bills.add(cost)
        else:
            print(f"[{self.name}] Action blocked: Messaging exceeds bill limit.")

    def connection(self, amount):
        cost = self.operators.calculateNetworkCost(amount)
        if self.bills.check(cost):
            self.bills.add(cost)
        else:
            print(f"[{self.name}] Action blocked: Network connection exceeds bill limit.")

    # Getters and Setters
    def getAge(self): return self.age
    def setAge(self, age): self.age = age
    def getOperator(self): return self.operators
    def setOperator(self, operators): self.operators = operators
    def getBill(self): return self.bills
    def setBill(self, bills): self.bills = bills
