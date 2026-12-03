class Bill:
    def __init__(self, limitingAmount):
        self.limitingAmount = limitingAmount
        self.currentDebt = 0.0

    def check(self, amount):
        return (self.currentDebt + amount) <= self.limitingAmount

    def add(self, amount):
        # Bonus: Early-Warning System
        new_debt = self.currentDebt + amount
        if new_debt > (0.9 * self.limitingAmount) and new_debt <= self.limitingAmount:
            print(f"[WARNING] Action will push currentDebt ({new_debt}) above 90% of limitingAmount ({self.limitingAmount}).")
        
        self.currentDebt += amount

    def pay(self, amount):
        self.currentDebt -= amount
        if self.currentDebt < 0:
            self.currentDebt = 0.0

    def changeTheLimit(self, amount):
        self.limitingAmount = amount

    def getLimitingAmount(self):
        return self.limitingAmount

    def getCurrentDebt(self):
        return self.currentDebt
