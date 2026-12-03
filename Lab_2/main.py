import json
import sys
from port_system.port import Port
from port_system.ship import Ship
from port_system.container import (
    ContainerFactory, BasicContainer, HeavyContainer,
    RefrigeratedContainer, LiquidContainer
)

def categorize_containers(containers):
    basic, heavy, refrig, liquid = [], [], [], []
    for c in sorted(containers, key=lambda x: x.ID):
        if isinstance(c, RefrigeratedContainer):
            refrig.append(c.ID)
        elif isinstance(c, LiquidContainer):
            liquid.append(c.ID)
        elif isinstance(c, HeavyContainer):
            heavy.append(c.ID)
        elif isinstance(c, BasicContainer):
            basic.append(c.ID)
    return {
        "basic_container": basic,
        "heavy_container": heavy,
        "refrigerated_container": refrig,
        "liquid_container": liquid
    }

def main(input_path="input.json", output_path="output.json"):
    with open(input_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    ports = {}
    ships = {}
    containers = {}

    for item in data.get("actions", []):
        act = item.get("action")
        if act == "create_port":
            pid = item["id"]
            ports[pid] = Port(pid, item["lat"], item["lon"])
        elif act == "create_container":
            cid = item["id"]
            c = ContainerFactory.create_container(cid, item["weight"], item.get("type"))
            containers[cid] = c
            if "port_id" in item and item["port_id"] in ports:
                ports[item["port_id"]].containers.append(c)
        elif act == "create_ship":
            sid = item["id"]
            port = ports[item["port_id"]]
            ships[sid] = Ship(
                sid, port,
                item["totalWeightCapacity"],
                item["maxNumberOfAllContainers"],
                item["maxNumberOfHeavyContainers"],
                item["maxNumberOfRefrigeratedContainers"],
                item["maxNumberOfLiquidContainers"],
                item["fuelConsumptionPerKM"],
                item.get("fuel", 0.0)
            )
        elif act == "load":
            ship = ships.get(item["ship_id"])
            cont = containers.get(item["container_id"])
            if ship and cont:
                ship.load(cont)
        elif act == "unload":
            ship = ships.get(item["ship_id"])
            cont = containers.get(item["container_id"])
            if ship and cont:
                ship.unLoad(cont)
        elif act == "refuel":
            ship = ships.get(item["ship_id"])
            if ship:
                ship.reFuel(item["fuel"])
        elif act == "sail":
            ship = ships.get(item["ship_id"])
            dest = ports.get(item["port_id"])
            if ship and dest:
                if not ship.sailTo(dest):
                    closest = ship.findClosestPortToRefuel(list(ports.values()))
                    print(f"[INFO] Ship {ship.ID} lacks fuel to reach Port {dest.ID}. Closest port to refuel: {closest.ID if closest else 'None'}")

    output_data = {}
    for pid in sorted(ports.keys()):
        p = ports[pid]
        port_entry = {
            "lat": round(p.latitude, 2),
            "lon": round(p.longitude, 2),
            **categorize_containers(p.containers)
        }
        for s in sorted(p.current, key=lambda x: x.ID):
            port_entry[f"ship_{s.ID}"] = {
                "fuel_left": round(s.fuel, 2),
                **categorize_containers(s.getCurrentContainers())
            }
        output_data[f"Port {pid}"] = port_entry

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(output_data, f, indent=2)

    print("--- Simulation Completed. Output JSON: ---")
    print(json.dumps(output_data, indent=2))

if __name__ == "__main__":
    in_file = sys.argv[1] if len(sys.argv) > 1 else "input.json"
    main(in_file)
