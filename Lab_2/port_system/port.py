import math
from .interfaces import IPort

class Port(IPort):
    def __init__(self, ID: int, latitude: float, longitude: float):
        self._ID = ID
        self._latitude = float(latitude)
        self._longitude = float(longitude)
        self._containers = []
        self._history = []
        self._current = []

    @property
    def ID(self) -> int: return self._ID
    @property
    def latitude(self) -> float: return self._latitude
    @property
    def longitude(self) -> float: return self._longitude
    @property
    def containers(self) -> list: return self._containers
    @property
    def history(self) -> list: return self._history
    @property
    def current(self) -> list: return self._current

    def getDistance(self, other: 'Port') -> float:
        # Euclidean or geospatial distance
        return math.hypot(self._latitude - other.latitude, self._longitude - other.longitude)

    def incomingShip(self, s) -> None:
        if s not in self._current:
            self._current.append(s)

    def outgoingShip(self, s) -> None:
        if s in self._current:
            self._current.remove(s)
        if s not in self._history:
            self._history.append(s)
