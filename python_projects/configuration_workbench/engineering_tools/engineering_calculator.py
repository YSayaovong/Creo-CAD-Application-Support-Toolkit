"""02 | Basic geometry, estimated material mass and idealized DC current."""
import argparse
import math

# Approximate demonstration densities in kg/m³. Use approved values for real work.
DENSITIES = {"steel": 7850, "aluminum": 2700, "copper": 8960}


def positive(*values):
    if any(not math.isfinite(v) or v <= 0 for v in values):
        raise ValueError("All inputs must be positive finite numbers.")


def plate_mass(length_mm, width_mm, thickness_mm, density_kg_m3):
    positive(length_mm, width_mm, thickness_mm, density_kg_m3)
    return (length_mm / 1000) * (width_mm / 1000) * (thickness_mm / 1000) * density_kg_m3


def cylinder_mass(diameter_mm, length_mm, density_kg_m3):
    positive(diameter_mm, length_mm, density_kg_m3)
    return math.pi * (diameter_mm / 2000) ** 2 * (length_mm / 1000) * density_kg_m3


def dc_current(power_w, voltage_v):
    positive(power_w, voltage_v)
    # P = V I for idealized DC power. Not conductor sizing or equipment approval.
    return power_w / voltage_v


def rectangle_area(length_mm, width_mm):
    positive(length_mm, width_mm)
    return length_mm * width_mm


def main():
    p = argparse.ArgumentParser(description=__doc__)
    commands = p.add_subparsers(dest="command", required=True)
    for name, fields in {
        "plate": ("length_mm", "width_mm", "thickness_mm", "material"),
        "cylinder": ("diameter_mm", "length_mm", "material"),
        "dc": ("power_w", "voltage_v"),
        "area": ("length_mm", "width_mm"),
    }.items():
        sub = commands.add_parser(name)
        for field in fields:
            if field == "material":
                sub.add_argument(field, choices=DENSITIES)
            else:
                sub.add_argument(field, type=float)
    a = p.parse_args()
    try:
        if a.command == "plate":
            result, unit = plate_mass(a.length_mm, a.width_mm, a.thickness_mm, DENSITIES[a.material]), "kg"
        elif a.command == "cylinder":
            result, unit = cylinder_mass(a.diameter_mm, a.length_mm, DENSITIES[a.material]), "kg"
        elif a.command == "dc":
            result, unit = dc_current(a.power_w, a.voltage_v), "A"
        else:
            result, unit = rectangle_area(a.length_mm, a.width_mm), "mm²"
        if not math.isfinite(result):
            raise ValueError("Result is out of range.")
        print(f"{result:.8g} {unit} (illustrative)")
    except (ValueError, OverflowError) as exc:
        p.error(str(exc))


if __name__ == "__main__":
    main()
