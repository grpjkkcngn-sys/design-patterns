from abc import ABC, abstractmethod

class Container(ABC):
    def __init__(self, ID: int, weight: int):
        self._ID = ID
        self._weight = weight

    @property
    def ID(self) -> int:
        return self._ID

    @property
    def weight(self) -> int:
        return self._weight

    @abstractmethod
    def consumption(self) -> float:
        pass

    def equals(self, other) -> bool:
        if not isinstance(other, Container):
            return False
        return (type(self) is type(other) and 
                self._ID == other.ID and 
                self._weight == other.weight)

class BasicContainer(Container):
    def __init__(self, ID: int, weight: int):
        super().__init__(ID, weight)

    def consumption(self) -> float:
        return 2.50 * self._weight

class HeavyContainer(Container):
    def __init__(self, ID: int, weight: int):
        super().__init__(ID, weight)

    def consumption(self) -> float:
        return 3.00 * self._weight

class RefrigeratedContainer(HeavyContainer):
    def __init__(self, ID: int, weight: int):
        super().__init__(ID, weight)

    def consumption(self) -> float:
        return 5.00 * self._weight

class LiquidContainer(HeavyContainer):
    def __init__(self, ID: int, weight: int):
        super().__init__(ID, weight)

    def consumption(self) -> float:
        return 4.00 * self._weight

class ContainerFactory:
    @staticmethod
    def create_container(ID: int, weight: int, special_type: str = None) -> Container:
        if special_type == "R":
            return RefrigeratedContainer(ID, weight)
        elif special_type == "L":
            return LiquidContainer(ID, weight)
        elif weight <= 3000:
            return BasicContainer(ID, weight)
        else:
            return HeavyContainer(ID, weight)
