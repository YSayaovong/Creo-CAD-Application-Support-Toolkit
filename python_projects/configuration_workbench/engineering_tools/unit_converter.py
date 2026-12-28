"""01 | Learn dictionaries, functions and command-line arguments."""
import argparse
import math

# Each factor converts a value to the base unit for its dimension.
UNITS = {
    "length": {"in": 25.4, "mm": 1, "cm": 10, "ft": 304.8, "m": 1000},
    "mass": {"kg": 1, "g": 0.001, "lb": 0.45359237},
    "pressure": {"Pa": 1, "kPa": 1000, "MPa": 1e6, "psi": 6894.757293168},
}


def convert(value: float, source: str, target: str) -> float:
    """Convert between compatible units, rejecting invalid values."""
    if not math.isfinite(value):
        raise ValueError("Enter a finite numeric value.")
    for group in UNITS.values():
        if source in group and target in group:
            result = value * group[source] / group[target]
            if not math.isfinite(result):
                raise ValueError("Converted value is too large.")
            return result
    raise ValueError("Units must belong to the same dimension; use --units.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("value", nargs="?", type=float)
    parser.add_argument("source", nargs="?")
    parser.add_argument("target", nargs="?")
    parser.add_argument("--units", action="store_true")
    args = parser.parse_args()
    if args.units:
        for dimension, group in UNITS.items():
            print(f"{dimension}: {', '.join(group)}")
        return
    try:
        if args.value is None or not args.source or not args.target:
            parser.error("Provide value, source and target, or --units.")
        print(f"{convert(args.value, args.source, args.target):.10g} {args.target}")
    except ValueError as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
