class Operator:
    def __init__(self, ID, talkingCharge, messageCost, networkCharge, discountRate):
        self.ID = ID
        self.talkingCharge = talkingCharge
        self.messageCost = messageCost
        self.networkCharge = networkCharge
        self.discountRate = discountRate

    def calculateTalkingCost(self, minute, customer):
        cost = minute * self.talkingCharge
        age = customer.getAge()
        if age < 18 or age > 65:
            cost *= (1.0 - self.discountRate / 100.0)
        return cost

    def calculateMessageCost(self, quantity, customer, other):
        cost = quantity * self.messageCost
        if customer.getOperator() and other.getOperator() and customer.getOperator().ID == other.getOperator().ID:
            cost *= (1.0 - self.discountRate / 100.0)
        return cost

    def calculateNetworkCost(self, amount):
        return amount * self.networkCharge

    # Getters and Setters
    def getTalkingCharge(self): return self.talkingCharge
    def setTalkingCharge(self, val): self.talkingCharge = val
    def getMessageCost(self): return self.messageCost
    def setMessageCost(self, val): self.messageCost = val
    def getNetworkCharge(self): return self.networkCharge
    def setNetworkCharge(self, val): self.networkCharge = val
    def getDiscountRate(self): return self.discountRate
    def setDiscountRate(self, val): self.discountRate = val
