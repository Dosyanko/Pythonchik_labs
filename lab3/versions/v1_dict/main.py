import sys
import os
import time

_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if _root not in sys.path:
    sys.path.insert(0, _root)

PHASE = os.environ.get("PHASE_TIMING") == "1"


def main() -> None:
    if len(sys.argv) != 2:
        print("Invalid parameters.", file=sys.stderr)
        sys.exit(1)

    filepath = sys.argv[1]
    stats = {}
    t_read = t_parse = t_agg = t_out = 0.0

    try:
        t0 = time.perf_counter()
        with open(filepath, "r", encoding="utf-8") as f:
            lines = f.readlines()
        t_read = time.perf_counter() - t0

        t0 = time.perf_counter()
        for line in lines:
            line = line.strip()
            if not line:
                continue

            parts = line.split(";")
            if len(parts) != 2:
                continue

            station = parts[0]
            temp_str = parts[1]

            temp_int = int(float(temp_str) * 10)
            t_parse += time.perf_counter() - t0

            t0 = time.perf_counter()
            st = stats.get(station)
            if st is None:
                stats[station] = [temp_int, temp_int, temp_int, 1]
            else:
                if temp_int < st[0]:
                    st[0] = temp_int
                if temp_int > st[1]:
                    st[1] = temp_int
                st[2] += temp_int
                st[3] += 1
            t_agg += time.perf_counter() - t0

            t0 = time.perf_counter()
    except (FileNotFoundError, IOError, PermissionError) as e:
        print(f"File opening error: {e}", file=sys.stderr)
        sys.exit(1)

    import math

    t0 = time.perf_counter()
    sorted_stations = sorted(stats.keys())

    output = []
    for station in sorted_stations:
        min_t, max_t, sum_t, count = stats[station]

        min_val = min_t / 10
        max_val = max_t / 10

        mean_val_tenths = sum_t / count
        rounded_tenths = math.floor(mean_val_tenths + 0.5)
        mean_val = rounded_tenths / 10

        output.append(f"{station};{min_val:.1f};{mean_val:.1f};{max_val:.1f}\n")

    sys.stdout.write("".join(output))
    t_out = time.perf_counter() - t0

    if PHASE:
        wall = t_read + t_parse + t_agg + t_out
        print(
            f"phase_read={t_read:.6f} phase_parse={t_parse:.6f} "
            f"phase_agg={t_agg:.6f} phase_out={t_out:.6f} wall={wall:.6f}",
            file=sys.stderr,
        )


if __name__ == "__main__":
    main()
