import random
import sys


def station_name(index):
    return f"WeatherStation_{index:04d}"


def generate(rows, stations, seed=42, out_path=None):
    if stations < 1 or stations > rows:
        raise ValueError(f"stations must be between 1 and {rows}, got {stations}")

    names = [station_name(i) for i in range(stations)]
    rng = random.Random(seed)

    if out_path is None:
        out = sys.stdout
    else:
        out = open(out_path, "w", encoding="utf-8")

    try:
        for _ in range(rows):
            name = rng.choice(names)
            temp = rng.uniform(-50.0, 50.0)
            out.write(f"{name};{temp:.1f}\n")
    finally:
        if out_path is not None:
            out.close()


def main():
    if len(sys.argv) != 4:
        print(
            "Usage: python data_gen.py <rows> <stations> <output.txt>", file=sys.stderr
        )
        sys.exit(1)

    rows = int(sys.argv[1])
    stations = int(sys.argv[2])
    output = sys.argv[3]

    generate(rows, stations, out_path=output)
    print(f"Generated {rows} rows, {stations} stations -> {output}", file=sys.stderr)


if __name__ == "__main__":
    main()
