import unittest
from port_system.port import Port
from port_system.ship import Ship
from port_system.container import ContainerFactory, BasicContainer, HeavyContainer, RefrigeratedContainer, LiquidContainer

class TestPortSystem(unittest.TestCase):
    def setUp(self):
        self.p0 = Port(0, 0.0, 0.0)
        self.p1 = Port(1, 3.0, 4.0) # distance = 5.0
        self.ship = Ship(0, self.p0, totalWeightCapacity=10000,
                         maxNumberOfAllContainers=4, maxNumberOfHeavyContainers=2,
                         maxNumberOfRefrigeratedContainers=1, maxNumberOfLiquidContainers=1,
                         fuelConsumptionPerKM=2.0, fuel=100.0)

    def test_container_creation_and_equals(self):
        c1 = ContainerFactory.create_container(1, 2500)
        c2 = ContainerFactory.create_container(1, 2500)
        c3 = ContainerFactory.create_container(2, 2500, "R")
        self.assertIsInstance(c1, BasicContainer)
        self.assertIsInstance(c3, RefrigeratedContainer)
        self.assertTrue(c1.equals(c2))
        self.assertFalse(c1.equals(c3))

    def test_load_and_unload_constraints(self):
        c_refrig1 = ContainerFactory.create_container(1, 2000, "R")
        c_refrig2 = ContainerFactory.create_container(2, 2000, "R")
        self.p0.containers.extend([c_refrig1, c_refrig2])

        self.assertTrue(self.ship.load(c_refrig1))
        # Exceeds maxNumberOfRefrigeratedContainers (1)
        self.assertFalse(self.ship.load(c_refrig2))
        self.assertTrue(self.ship.unLoad(c_refrig1))
        self.assertIn(c_refrig1, self.p0.containers)

    def test_sail_and_port_history(self):
        # No containers: consumption = 2.0/km, distance = 5.0 -> 10.0 fuel needed
        self.assertTrue(self.ship.sailTo(self.p1))
        self.assertAlmostEqual(self.ship.fuel, 90.0)
        self.assertIn(self.ship, self.p0.history)
        self.assertIn(self.ship, self.p1.current)
        # Re-visiting p0 shouldn't duplicate history in p0 when leaving again
        self.ship.sailTo(self.p0)
        self.ship.sailTo(self.p1)
        self.assertEqual(len(self.p0.history), 1)
