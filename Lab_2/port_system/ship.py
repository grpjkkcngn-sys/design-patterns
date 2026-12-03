from dataclasses import dataclass
from .interfaces import IShip
from .container import Container, BasicContainer, HeavyContainer, RefrigeratedContainer, LiquidContainer

@dataclass
class ShipConfig:
    totalWeightCapacity: int
    maxNumberOfAllContainers: int
    maxNumberOfHeavyContainers: int
    maxNumberOfRefrigeratedContainers: int
    maxNumberOfLiquidContainers: int
    fuelConsumptionPerKM: float

class Ship(IShip):
    def __init__(self, ID: int, currentPort, totalWeightCapacity: int,
                 maxNumberOfAllContainers: int, maxNumberOfHeavyContainers: int,
                 maxNumberOfRefrigeratedContainers: int, maxNumberOfLiquidContainers: int,
                 fuelConsumptionPerKM: float, fuel: float = 0.0):
        self._ID = ID
        self._fuel = float(fuel)
        self._currentPort = currentPort
        self._config = ShipConfig(
            totalWeightCapacity, maxNumberOfAllContainers,
            maxNumberOfHeavyContainers, maxNumberOfRefrigeratedContainers,
            maxNumberOfLiquidContainers, float(fuelConsumptionPerKM)
        )
        # Keep exact field names accessible as properties
        self._containers = []
        if self._currentPort is not None:
            self._currentPort.incomingShip(self)

    @property
    def ID(self) -> int: return self._ID
    @property
    def fuel(self) -> float: return self._fuel
    @fuel.setter
    def fuel(self, val: float): self._fuel = float(val)
    @property
    def currentPort(self): return self._currentPort
    @property
    def totalWeightCapacity(self) -> int: return self._config.totalWeightCapacity
    @property
    def maxNumberOfAllContainers(self) -> int: return self._config.maxNumberOfAllContainers
    @property
    def maxNumberOfHeavyContainers(self) -> int: return self._config.maxNumberOfHeavyContainers
    @property
    def maxNumberOfRefrigeratedContainers(self) -> int: return self._config.maxNumberOfRefrigeratedContainers
    @property
    def maxNumberOfLiquidContainers(self) -> int: return self._config.maxNumberOfLiquidContainers
    @property
    def fuelConsumptionPerKM(self) -> float: return self._config.fuelConsumptionPerKM

    def getCurrentContainers(self) -> list:
        return sorted(self._containers, key=lambda c: c.ID)

    def reFuel(self, newFuel: float) -> None:
        if newFuel > 0:
            self._fuel += newFuel

    def load(self, cont: Container) -> bool:
        if cont not in self._currentPort.containers:
            return False

        # Check all constraints
        if len(self._containers) + 1 > self.maxNumberOfAllContainers:
            return False

        current_weight = sum(c.weight for c in self._containers)
        if current_weight + cont.weight > self.totalWeightCapacity:
            return False

        if isinstance(cont, HeavyContainer):
            heavy_count = sum(1 for c in self._containers if isinstance(c, HeavyContainer))
            if heavy_count + 1 > self.maxNumberOfHeavyContainers:
                return False

        if isinstance(cont, RefrigeratedContainer):
            refrig_count = sum(1 for c in self._containers if isinstance(c, RefrigeratedContainer))
            if refrig_count + 1 > self.maxNumberOfRefrigeratedContainers:
                return False

        if isinstance(cont, LiquidContainer):
            liquid_count = sum(1 for c in self._containers if isinstance(c, LiquidContainer))
            if liquid_count + 1 > self.maxNumberOfLiquidContainers:
                return False

        self._currentPort.containers.remove(cont)
        self._containers.append(cont)
        return True

    def unLoad(self, cont: Container) -> bool:
        if cont not in self._containers:
            return False
        self._containers.remove(cont)
        self._currentPort.containers.append(cont)
        return True

    def get_total_fuel_consumption_per_km(self) -> float:
        # Base consumption + container consumption (note: in standard interpretation, 
        # container consumption is total or per km depending on spec; usually per km is base + sum(c.consumption()) / distance or per km directly.
        # Let's check typical assignment 2: total_fuel_per_km = fuelConsumptionPerKM + sum(c.consumption() for c in containers)
        return self.fuelConsumptionPerKM + sum(c.consumption() for c in self._containers)

    def sailTo(self, p) -> bool:
        if p == self._currentPort:
            return True
        distance = self._currentPort.getDistance(p)
        required_fuel = distance * self.get_total_fuel_consumption_per_km()
        if self._fuel >= required_fuel:
            self._fuel -= required_fuel
            self._currentPort.outgoingShip(self)
            self._currentPort = p
            p.incomingShip(self)
            return True
        return False

    def findClosestPortToRefuel(self, all_ports: list):
        other_ports = [p for p in all_ports if p != self._currentPort]
        if not other_ports:
            return None
        return min(other_ports, key=lambda p: self._currentPort.getDistance(p))
