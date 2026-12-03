from abc import ABC, abstractmethod

class IPort(ABC):
    @abstractmethod
    def incomingShip(self, s) -> None:
        pass

    @abstractmethod
    def outgoingShip(self, s) -> None:
        pass

class IShip(ABC):
    @abstractmethod
    def sailTo(self, p) -> bool:
        pass

    @abstractmethod
    def reFuel(self, newFuel: float) -> None:
        pass

    @abstractmethod
    def load(self, cont) -> bool:
        pass

    @abstractmethod
    def unLoad(self, cont) -> bool:
        pass
