#!/usr/bin/env python3

from pathlib import Path
import json
import yaml
from jinja2 import Environment, FileSystemLoader

# Paths
REGISTRY_FILE = Path(".flight_registry")
OUTPUT_DIR = Path("./outputs")
FLEET_FILE = Path("fleet.yaml")
TEMPLATE_FILE = Path("flight_plan.txt.j2")

# Load flight registry
registry = {}
if REGISTRY_FILE.exists():
    registry = json.loads(REGISTRY_FILE.read_text())

# Load fleet status
with FLEET_FILE.open("r") as f:
    fleet = yaml.safe_load(f)

# Setup Jinja2
env = Environment(loader=FileSystemLoader(TEMPLATE_FILE.parent))
template = env.get_template(TEMPLATE_FILE.name)

for drone_id, drone_data in fleet["drones"].items():
    if drone_data.get("status") != "IN-FLIGHT":
        continue

    flight_number = registry.get(drone_id, 0) + 1
    registry[drone_id] = flight_number

    # Create flight folder
    flight_dir = OUTPUT_DIR / f"{drone_id}-flight-{flight_number:03d}"
    flight_dir.mkdir(parents=True, exist_ok=True)
    output_path = flight_dir / "flight_plan.txt"

    # Render flight plan
    rendered = template.render(
        drone_id=drone_id,
        drone=drone_data,
        flight_number=flight_number
    )
    output_path.write_text(rendered)

    print(f"   Flight detected for {drone_id}")
    print(f"   Flight Number: {flight_number}")
    print(f"   Output Path: {output_path}")

# Save updated registry
REGISTRY_FILE.write_text(json.dumps(registry, indent=2))